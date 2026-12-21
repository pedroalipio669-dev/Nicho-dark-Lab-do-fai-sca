"""A camada do canal por cima das cenas: a faixa escura embaixo, o balão de fala e o mascote animado.

Desenhada quadro a quadro com o Pillow e entregue ao ffmpeg da montagem, que a põe por cima das cenas.
O mascote segue o kit de design do Lab do Faísca: uma pose por cena (ou mais), balança de leve o tempo
todo e dá um pulinho a cada troca de pose. Tudo some no cartão da capa, que tem o próprio desenho.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image

from .util import ErroAPI

CONTORNO = (30, 27, 46)
FASES = 4               # posições de meio pixel do balanço (fica liso sem refazer a imagem a cada quadro)
BALANCO = (3.7, 1.36)   # px (num vídeo de 1080 de largura) e segundos por ida e volta, como no kit
PULO = (0.07, 0.22)     # o mascote cresce 7% e volta, em 0,22 s, a cada troca de pose
# Sem pose no roteiro, a escolha segue o kit do Lab do Faísca (se o mascote tiver poses com esses nomes).
POSE_ABERTURA, POSE_PERGUNTA, POSE_RESPOSTA, POSE_FIM = "apontando", "pensando", "surpreso", "acenando"
POSES_EXPLICACAO = ("explicando", "apontando")


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def ease_out_back(u: float, s: float = 1.70158) -> float:
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def ease_out_cubic(u: float) -> float:
    return 1 - (1 - clamp(u)) ** 3


# ---------------------------------------------------------------- mascote
def lado(cfg_video: dict) -> str:
    valor = (cfg_video.get("mascote") or {}).get("lado", "esquerda")
    if valor not in ("esquerda", "direita"):
        raise ErroAPI(f"[video.mascote] lado = \"{valor}\" no config.toml: use \"esquerda\" ou \"direita\".")
    return valor


def geometria_mascote(tamanho: tuple[int, int], cfg_video: dict) -> tuple[float, float, float]:
    """(escala, x, y): quanto a imagem da pose cresce e onde fica o canto de cima à esquerda dela no vídeo.

    `altura`: altura da imagem, em fração da altura do vídeo. `base`: onde fica a base da imagem (fração
    da altura; acima de 1, o corpo continua para fora do vídeo); sem ela, os pés ficam logo acima da faixa
    das legendas (cabem duas linhas embaixo). `margem`: distância da borda do lado escolhido, em fração
    da largura (negativa: a imagem passa da borda).
    """
    m = cfg_video.get("mascote") or {}
    w, h = cfg_video["largura"], cfg_video["altura"]
    lado(cfg_video)
    k = h * float(m.get("altura", 0.24)) / tamanho[1]
    if m.get("base") is not None:
        base = h * float(m["base"])
    else:
        base = h - cfg_video.get("margem_inferior_legenda", 600) - round(2.6 * cfg_video.get("tamanho_legenda", 88))
    margem = w * float(m.get("margem", 0.03))
    largura = tamanho[0] * k
    x = w - margem - largura if lado(cfg_video) == "direita" else margem
    return k, x, base - tamanho[1] * k


def nome_da_pose(arquivo: Path | str) -> str:
    return Path(arquivo).stem


def poses_das_cenas(cenas: list[dict], nomes: list[str]) -> list[list[str]]:
    """As poses de cada cena: as do roteiro (`pose`, uma ou uma lista) ou, sem elas, a escolha do kit:
    apontando na abertura, pensando na pergunta, surpreso na resposta, explicando e apontando no meio e
    acenando no fim. Mascote com outras poses: uma por cena, em rodízio."""
    if not nomes:
        return [[] for _ in cenas]
    kit = {POSE_ABERTURA, POSE_PERGUNTA, POSE_RESPOSTA, POSE_FIM, *POSES_EXPLICACAO} <= set(nomes)
    saida = []
    for i, c in enumerate(cenas):
        pose = c.get("pose")
        if pose:  # "nome@palavra" (troca na palavra) é do modo animação; aqui a cena se divide em partes iguais
            saida.append([str(p).partition("@")[0].strip() for p in ([pose] if isinstance(pose, str) else pose)])
            continue
        if not kit:
            saida.append([nomes[i % len(nomes)]])
            continue
        texto = str(c.get("narracao", "")).strip()
        anterior = str(cenas[i - 1].get("narracao", "")).strip() if i else ""
        if i == 0:
            p = POSE_ABERTURA
        elif i == len(cenas) - 1:
            p = POSE_FIM
        elif texto.endswith("?"):
            p = POSE_PERGUNTA
        elif anterior.endswith("?"):
            p = POSE_RESPOSTA
        else:
            p = POSES_EXPLICACAO[i % 2]
        saida.append([p])
    return saida


def linha_do_tempo(poses_por_cena: list[list[str]], tempos: list[tuple[float, float]], desde: float = 0.0
                   ) -> list[tuple[float, float, str]]:
    """[(início, fim, pose)]: a cena com mais de uma pose divide o tempo dela em partes iguais. `desde`:
    o mascote só entra nesse instante (com o gancho na tela, quando o gancho sai)."""
    saida = []
    for poses, (ini, fim) in zip(poses_por_cena, tempos):
        for j, p in enumerate(poses):
            a = ini + (fim - ini) * j / len(poses)
            b = ini + (fim - ini) * (j + 1) / len(poses)
            if saida and saida[-1][2] == p and abs(saida[-1][1] - a) < 1e-6:
                saida[-1] = (saida[-1][0], b, p)  # a mesma pose seguida não pula
            else:
                saida.append((a, b, p))
    return [(max(a, desde), b, p) for a, b, p in saida if b > desde]


def carregar_pose(arquivo: Path, cfg_video: dict) -> Image.Image:
    """A pose em RGBA, virada se o mascote fica à esquerda (para olhar para o meio da tela)."""
    with Image.open(arquivo) as img:
        pose = img.convert("RGBA")
    return pose.transpose(Image.FLIP_LEFT_RIGHT) if lado(cfg_video) == "esquerda" else pose


def _transformar(img_pm: Image.Image, k: float, x: float, y: float, caixa: tuple[int, int, int, int]
                 ) -> tuple[Image.Image, tuple[int, int]] | None:
    """A imagem (já pré-multiplicada, RGBa) com escala `k` e canto em (x, y), recortada na `caixa` do
    quadro; devolve (RGBA, posição inteira dentro da caixa)."""
    x0, y0, x1, y1 = caixa
    ix, iy = max(int(math.floor(x)), x0), max(int(math.floor(y)), y0)
    fx = min(int(math.ceil(x + img_pm.width * k)) + 1, x1)
    fy = min(int(math.ceil(y + img_pm.height * k)) + 1, y1)
    if fx <= ix or fy <= iy:
        return None
    inv = (1 / k, 0, (ix - x) / k, 0, 1 / k, (iy - y) / k)
    parte = img_pm.transform((fx - ix, fy - iy), Image.AFFINE, inv, resample=Image.BICUBIC)
    return parte.convert("RGBA"), (ix - x0, iy - y0)


class Mascote:
    """As poses do mascote prontas para o desenho rápido: na escala do vídeo, em 4 posições de meio pixel
    (o balanço fica liso sem refazer a imagem a cada quadro; só o pulinho refaz)."""

    def __init__(self, arquivos: dict[str, Path], cfg_video: dict):
        m = cfg_video.get("mascote") or {}
        self.balanco = BALANCO[0] * cfg_video["largura"] / 1080 if m.get("balanco", True) else 0.0
        self.pulo = m.get("pulinho", True)
        self.altura_video = cfg_video["altura"]
        self.poses, self.geo, self.prontas, self.caixa = {}, {}, {}, None
        for nome, arq in arquivos.items():
            img = carregar_pose(arq, cfg_video)
            self.poses[nome] = img.convert("RGBa")  # pré-multiplicada: as bordas não escurecem na escala
            self.geo[nome] = geometria_mascote(img.size, cfg_video)

    def _pivo(self, nome: str) -> tuple[float, float]:
        """O meio da base que aparece no vídeo (os pés ou a borda de baixo): o pulinho cresce a partir dele."""
        k, x, y = self.geo[nome]
        img = self.poses[nome]
        return x + img.width * k / 2, min(y + img.height * k, self.altura_video)

    def topo(self) -> float:
        """O ponto mais alto que a imagem do mascote alcança (no pulinho e no balanço)."""
        saida = math.inf
        for nome, (k, x, y) in self.geo.items():
            _, pivo_y = self._pivo(nome)
            saida = min(saida, pivo_y - (pivo_y - y) * (1 + PULO[0]) - self.balanco)
        return saida

    def preparar(self, caixa: tuple[int, int, int, int]) -> None:
        """Deixa as poses prontas, recortadas na `caixa` (x0, y0, x1, y1) do vídeo."""
        self.caixa = caixa
        for nome, pm in self.poses.items():
            k, x, y = self.geo[nome]
            self.prontas[nome] = [_transformar(pm, k, x, y + f / FASES, caixa) for f in range(FASES)]

    def quadro(self, pose: str, t: float, desde_troca: float | None) -> tuple[Image.Image, tuple[int, int]] | None:
        """A pose no instante `t` e a posição dela dentro da caixa (pode ser negativa: quem cola recorta)."""
        k, x, y = self.geo[pose]
        dy = self.balanco * math.sin(2 * math.pi * t / BALANCO[1] + 0.4)
        if self.pulo and desde_troca is not None and 0 < desde_troca < PULO[1]:
            p = 1 + PULO[0] * math.sin(math.pi * desde_troca / PULO[1])
            px, py = self._pivo(pose)
            return _transformar(self.poses[pose], k * p, px - (px - x) * p, py - (py - y) * p + dy, self.caixa)
        inteiro = math.floor(dy)
        fase = int(round((dy - inteiro) * FASES))
        if fase == FASES:
            inteiro, fase = inteiro + 1, 0
        pronta = self.prontas[pose][fase]
        if pronta is None:
            return None
        img, (px, py) = pronta
        return img, (px, py + inteiro)


# ---------------------------------------------------------------- a camada inteira
class Camada:
    """Faixa escura + balões + mascote, desenhados quadro a quadro na faixa de baixo do vídeo.

    `poses`: {nome: arquivo}; `linha_poses`: [(início, fim, pose)]; `baloes`: [(imagem, (x, y), ponta,
    entra, sai, emenda, pula)]; `esconder`: (início, fim) em que a camada some (o cartão da capa).
    `inteira`: a camada cobre o quadro inteiro (o modo animação desenha por cima de cada quadro com `desenhar`).
    """

    def __init__(self, cfg_video: dict, total: float, poses: dict[str, Path] | None = None,
                 linha_poses: list[tuple[float, float, str]] = (), baloes: list = (),
                 esconder: tuple[float, float] | None = None, inteira: bool = False):
        self.w, self.h, self.fps = cfg_video["largura"], cfg_video["altura"], cfg_video["fps"]
        self.total, self.esconder = total, esconder
        self.linha_poses, self.baloes = list(linha_poses), list(baloes)
        self.faixa = float(cfg_video.get("faixa_escura", 0) or 0)
        topos = []
        if self.faixa > 0:
            topos.append(self.h * 1500 / 1920)
        for img, (x, y), ponta, *_ in self.baloes:
            topos.append(ponta[1] - (ponta[1] - y) * 1.11)  # o pulinho de entrada passa 10% do tamanho final
        self.mascote = Mascote(poses, cfg_video) if poses and self.linha_poses else None
        if self.mascote:
            topos.append(self.mascote.topo())
        # a camada cobre só a faixa de baixo do vídeo, do ponto mais alto que algo dela alcança até a base
        self.y0 = 0 if inteira else max(int(math.floor(min(topos, default=self.h) - 4)) // 2 * 2, 0)
        self.altura = self.h - self.y0
        if self.mascote:
            self.mascote.preparar((0, self.y0, self.w, self.h))
        self.fundo = self._faixa_escura()

    def vazia(self) -> bool:
        return self.altura <= 0 or not (self.faixa > 0 or self.baloes or self.mascote)

    def _faixa_escura(self) -> Image.Image:
        """A faixa escura de baixo (1500 a 1920 num vídeo de 1920), como no kit: ajuda a ler o título e o
        nome do canal que as redes escrevem por cima do vídeo."""
        fundo = Image.new("RGBA", (self.w, max(self.altura, 1)), CONTORNO + (0,))
        if self.faixa <= 0:
            return fundo
        alfa = Image.new("L", (1, max(self.altura, 1)), 0)
        ini = self.h * 1500 / 1920
        for yy in range(self.altura):
            u = clamp((self.y0 + yy - ini) / (self.h - ini))
            alfa.putpixel((0, yy), int(255 * self.faixa * u ** 1.4))
        fundo.putalpha(alfa.resize((self.w, self.altura)))
        return fundo

    def _pose(self, t: float) -> tuple[str, float | None] | None:
        for k, (a, b, p) in enumerate(self.linha_poses):
            if a <= t < b or (k == len(self.linha_poses) - 1 and t >= a):
                troca = t - a if k > 0 and self.linha_poses[k - 1][2] != p else None
                return p, troca
        return None

    def _balao(self, quadro: Image.Image, t: float) -> None:
        for img, (x, y), ponta, entra, sai, emenda, pula in self.baloes:
            if not entra <= t < sai:
                continue
            escala, alfa = 1.0, 1.0
            if pula and t - entra < 0.22:
                escala = 0.35 + 0.65 * ease_out_back((t - entra) / 0.22, 2.2)
            elif not pula and t - entra < 0.12:
                escala = 0.94 + 0.06 * ease_out_cubic((t - entra) / 0.12)
            if not emenda and sai - t < 0.12:
                u = 1 - (sai - t) / 0.12
                escala *= 1 - 0.45 * u
                alfa = 1 - u
            if abs(escala - 1) > 1e-3:
                nw, nh = max(int(img.width * escala), 1), max(int(img.height * escala), 1)
                img = img.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA")
                x = ponta[0] - (ponta[0] - x) * escala
                y = ponta[1] - (ponta[1] - y) * escala
            if alfa < 0.999:
                img = img.copy()
                img.putalpha(img.getchannel("A").point(lambda v: int(v * max(alfa, 0.0))))
            ix, iy = int(round(x)), int(round(y)) - self.y0
            if ix < 0 or iy < 0:  # o Pillow só cola com o canto dentro do quadro
                img = img.crop((max(-ix, 0), max(-iy, 0), img.width, img.height))
                ix, iy = max(ix, 0), max(iy, 0)
            quadro.alpha_composite(img, (ix, iy))
            return

    def n_quadros(self) -> int:
        return max(int(round(self.total * self.fps)), 1)

    def desenhar(self, quadro: Image.Image, t: float) -> None:
        """O balão e o mascote do instante t por cima de `quadro` (a faixa da camada, ou o quadro inteiro com
        `inteira`). Antes do começo (t negativo, na emenda do loop): o primeiro balão e a primeira pose."""
        self._balao(quadro, max(t, 0.0))
        if self.mascote:
            atual = self._pose(max(t, 0.0))
            if atual:
                parte = self.mascote.quadro(atual[0], t, atual[1] if t >= 0 else None)
                if parte:
                    img, (px, py) = parte
                    if py < 0:
                        img, py = img.crop((0, -py, img.width, img.height)), 0
                    if px < 0:
                        img, px = img.crop((-px, 0, img.width, img.height)), 0
                    quadro.alpha_composite(img, (px, py))

    def quadros(self):
        """Os quadros da camada, em bytes RGBA (largura x altura da faixa), do primeiro ao último."""
        vazio = bytes(self.w * self.altura * 4)
        for i in range(self.n_quadros()):
            t = i / self.fps
            if self.esconder and self.esconder[0] <= t:
                yield vazio
                continue
            quadro = self.fundo.copy()
            self.desenhar(quadro, t)
            yield quadro.tobytes()
