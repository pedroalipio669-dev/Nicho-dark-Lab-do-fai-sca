"""Legenda em balão de fala (`legenda_estilo = "balao"`), o estilo do Lab do Faísca.

A frase inteira aparece num balão branco de contorno escuro, com o rabinho apontando para o rosto do
mascote, em até duas linhas, com as palavras-chave em cor (`destaques` de cada cena do roteiro). O
desenho segue o kit de design do canal: fonte Fredoka, contorno e sombra dura em #1E1B2E.

As medidas do config.toml (`[video.balao]`) são em pixels de um vídeo de 1080x1920 e valem para o
mascote à direita; com o mascote à esquerda, o balão vai para o outro lado, espelhado.
"""
from __future__ import annotations

import math
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import ASSETS

CORES_PADRAO = {
    "vermelho": "#FD5332", "verde": "#18A05F", "azul": "#2C98ED", "roxo": "#7A5AFD",
    "laranja": "#F08400", "cinza": "#54627C",
}
CONTORNO = "#1E1B2E"
FORTE = (".", "!", "?", "…", ";", ":")          # sempre fecha um balão
PONTUACAO = FORTE + (",",)
LIMITE = 46            # caracteres de um balão (duas linhas); frases maiores viram balões equilibrados
SEGURA = 0.75          # pausa menor que esta entre dois balões: o primeiro fica até o segundo entrar
SS = 2                 # desenha no dobro do tamanho e reduz, para as bordas ficarem lisas
CURTAS = {"a", "o", "e", "é", "de", "da", "do", "na", "no", "em", "um", "uma", "que", "se", "pra", "pro",
          "por", "com", "as", "os", "às", "ao", "the", "of", "to", "in", "and", "el", "la", "en", "y"}


def _cfg(cfg_video: dict) -> dict:
    return cfg_video.get("balao") or {}


def escala(cfg_video: dict) -> float:
    return cfg_video["largura"] / 1080


def cores(cfg_video: dict) -> dict[str, str]:
    return {**CORES_PADRAO, **(_cfg(cfg_video).get("cores") or {})}


def cor(nome: str | None, cfg_video: dict) -> str:
    """'#RRGGBB' de uma cor pelo nome (as de `[video.balao.cores]`) ou já em hexadecimal."""
    nome = nome or _cfg(cfg_video).get("destaque", "laranja")
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(nome)):
        return str(nome)
    return cores(cfg_video)[str(nome)]


def cor_valida(nome: str, cfg_video: dict) -> bool:
    return bool(re.fullmatch(r"#[0-9A-Fa-f]{6}", str(nome))) or str(nome) in cores(cfg_video)


def normal(palavra: str) -> str:
    """A palavra sem maiúsculas e sem a pontuação das pontas (para achar os destaques)."""
    return palavra.lower().strip(" .,!?…;:\"'“”‘’()[]«»-—")


def destaques(roteiro: dict) -> list[tuple[list[str], str | None]]:
    """[(palavras do destaque, cor)] de todas as cenas, os mais longos primeiro.

    Cada cena pode ter `destaques`: uma lista de trechos da narração (na cor padrão) ou um objeto
    {"trecho": "cor"}, com as cores de `[video.balao.cores]` (vermelho, verde, azul, roxo, laranja, cinza).
    """
    saida = []
    for c in roteiro.get("cenas", []):
        d = c.get("destaques") or {}
        itens = d.items() if isinstance(d, dict) else ((t, None) for t in d)
        for trecho, nome in itens:
            toks = [normal(p) for p in str(trecho).split() if normal(p)]
            if toks:
                saida.append((toks, nome))
    return sorted(saida, key=lambda x: -len(x[0]))


# ---------------------------------------------------------------- fontes
def arquivo_fonte(cfg_video: dict) -> Path:
    return ASSETS / "fontes" / _cfg(cfg_video).get("fonte", "Fredoka-Variable.ttf")


@lru_cache(maxsize=64)
def _fonte(caminho: str, tamanho: int, peso: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(caminho, tamanho)
    try:  # fonte variável (a Fredoka): peso primeiro, largura normal
        f.set_variation_by_axes([peso, 100])
    except (OSError, ValueError, AttributeError):
        pass
    return f


def fontes(cfg_video: dict, tamanho: float) -> tuple[ImageFont.FreeTypeFont, ImageFont.FreeTypeFont]:
    """(normal, destaque): Fredoka 600 e 700, como no kit."""
    caminho, t = str(arquivo_fonte(cfg_video)), max(int(round(tamanho)), 1)
    return _fonte(caminho, t, 600), _fonte(caminho, t, 700)


# ---------------------------------------------------------------- trechos (um por balão)
def _texto(ws: list[dict]) -> str:
    return " ".join(w["palavra"] for w in ws)


def _custo_fim(palavra: str) -> float:
    """Penalidade de um balão (ou linha) terminar nesta palavra."""
    p = palavra.lower().strip()
    if p.endswith(FORTE):
        return -3.0
    if p.endswith(","):
        return -1.5
    return 2.0 if normal(p) in CURTAS else 0.0


def _dividir(grupo: list[dict], limite: int) -> list[list[dict]]:
    """Uma frase longa em partes de tamanho parecido, cortando de preferência na pontuação."""
    total = len(_texto(grupo))
    if total <= limite or len(grupo) < 2:
        return [grupo]
    partes = math.ceil(total / limite)
    alvo = total / partes
    melhor, pos = None, 0
    for i in range(1, len(grupo)):  # corte depois da palavra i-1
        pos = len(_texto(grupo[:i]))
        custo = abs(pos - alvo) / 4 + _custo_fim(grupo[i - 1]["palavra"])
        if len(_texto(grupo[i:])) < 6 or pos < 6:
            custo += 10
        if melhor is None or custo < melhor[0]:
            melhor = (custo, i)
    i = melhor[1]
    return [grupo[:i]] + _dividir(grupo[i:], limite)


def agrupar(palavras: list[dict], limite: int = LIMITE, pausa: float = 0.4) -> list[list[dict]]:
    """As palavras em balões: cada frase num balão, cortando na pontuação forte, na vírgula de uma frase
    já comprida e nas pausas longas; frase maior que `limite` caracteres vira balões equilibrados. Um
    pedaço muito curto ("Não:") vai junto com a frase seguinte."""
    grupos, atual = [], []
    for i, w in enumerate(palavras):
        atual.append(w)
        prox = palavras[i + 1] if i + 1 < len(palavras) else None
        n = len(_texto(atual))
        if (prox is None or (w["palavra"].endswith(FORTE) and n >= 10) or (w["palavra"].endswith(",") and n >= 16)
                or (prox["inicio"] - w["fim"] >= pausa and n >= 10)):
            grupos.append(atual)
            atual = []
    saida = []
    for g in grupos:
        saida += _dividir(g, limite)
    return saida


def _medir(palavras: list[tuple[str, str | None]], f_normal, f_destaque) -> float:
    espaco = f_normal.getlength(" ")
    return sum((f_destaque if c else f_normal).getlength(p) for p, c in palavras) + espaco * (len(palavras) - 1)


def linhas(palavras: list[tuple[str, str | None]], cfg_video: dict) -> list[list[tuple[str, str | None]]]:
    """Uma linha para frase curta; duas, do mesmo tamanho, para as outras (como nos balões do kit)."""
    s = escala(cfg_video)
    b = _cfg(cfg_video)
    f_n, f_d = fontes(cfg_video, b.get("tamanho", 42) * s)
    util = (b.get("largura_max", 578) - 60) * s
    largura = _medir(palavras, f_n, f_d)
    if len(palavras) < 2 or largura <= util * 0.75:  # até umas 18 letras
        return [palavras]
    melhor = None
    for i in range(1, len(palavras)):
        a, z = _medir(palavras[:i], f_n, f_d), _medir(palavras[i:], f_n, f_d)
        custo = max(a, z) + abs(a - z) * 0.15 + _custo_fim(palavras[i - 1][0]) * f_n.size
        if melhor is None or custo < melhor[0]:
            melhor = (custo, i)
    i = melhor[1]
    return [palavras[:i], palavras[i:]]


def trechos(palavras: list[dict], cfg_video: dict, marcas: list[tuple[list[str], str | None]] = ()) -> list[dict]:
    """Os balões do vídeo: [{"linhas": [[(palavra, cor ou None), ...], ...], "inicio", "fim"}].

    Frase cortada no meio ganha reticências no fim de um balão e no começo do seguinte."""
    grupos = agrupar(palavras)
    saida = []
    for k, g in enumerate(grupos):
        textos = [w["palavra"] for w in g]
        if k and not grupos[k - 1][-1]["palavra"].endswith(PONTUACAO):
            textos[0] = "..." + textos[0]
        if k + 1 < len(grupos) and not textos[-1].endswith(PONTUACAO):
            textos[-1] += "..."
        toks = [normal(w["palavra"]) for w in g]
        marcadas: list[str | None] = [None] * len(g)
        achou = [False] * len(g)
        for frase, nome in marcas:
            n = len(frase)
            for i in range(len(toks) - n + 1):
                if toks[i:i + n] == frase and not any(achou[i:i + n]):
                    for j in range(i, i + n):
                        marcadas[j], achou[j] = cor(nome, cfg_video), True
        palavras_cor = list(zip(textos, marcadas))
        saida.append({"linhas": linhas(palavras_cor, cfg_video), "inicio": g[0]["inicio"], "fim": g[-1]["fim"]})
    return saida


def janelas(trechos_: list[dict], fim_video: float) -> list[tuple[float, float, bool, bool]]:
    """(entra, sai, emenda, pula) de cada balão.

    Como no kit: o balão fica até o seguinte entrar, se a pausa entre eles for curta (`emenda`); senão,
    sai 0,3 s depois da última palavra. `pula`: entra com um pulinho (depois de um momento sem balão)."""
    saida = []
    for k, c in enumerate(trechos_):
        entra = max(c["inicio"] - 0.04, 0.0)
        prox = trechos_[k + 1]["inicio"] if k + 1 < len(trechos_) else None
        if prox is not None and prox - c["fim"] < SEGURA:
            sai, emenda = prox - 0.04, True
        else:
            sai, emenda = c["fim"] + 0.30, False
        sai = min(sai, fim_video)
        pula = not (k and saida[-1][2]) and entra > 0.05
        saida.append((entra, max(sai, entra + 0.05), emenda, pula))
    return saida


# ---------------------------------------------------------------- desenho
def geometria(cfg_video: dict, lado: str) -> tuple[float, float, tuple[float, float], int]:
    """(borda do balão do lado do mascote, base, ponta do rabinho, direção), em pixels do vídeo."""
    s, w = escala(cfg_video), cfg_video["largura"]
    b = _cfg(cfg_video)
    borda, base = b.get("borda", 612) * s, b.get("base", 1440) * s
    px, py = (v * s for v in b.get("ponta", [735, 1515]))
    if lado == "esquerda":
        return w - borda, base, (w - px, py), -1
    return borda, base, (px, py), 1


def desenhar(linhas_: list[list[tuple[str, str | None]]], cfg_video: dict, lado: str = "direita"
             ) -> tuple[Image.Image, tuple[int, int], tuple[float, float]]:
    """O balão (RGBA), o canto de cima à esquerda dele no vídeo e a ponta do rabinho (o centro do pulinho)."""
    s = escala(cfg_video)
    b = _cfg(cfg_video)
    contorno = b.get("cor_texto", CONTORNO)
    largura_max = b.get("largura_max", 578) * s
    tam, tam_min = b.get("tamanho", 42) * s, b.get("tamanho_min", 30) * s
    while True:  # a letra diminui até a linha mais larga caber
        f_n, f_d = fontes(cfg_video, tam * SS)
        larguras = [_medir(l, f_n, f_d) / SS for l in linhas_]
        if max(larguras) + 60 * s <= largura_max or tam <= tam_min:
            break
        tam -= max(s, 0.5)
    pad_x, pad_y, lh = 30 * s, 16 * s, tam * 1.24
    w = max(larguras) + 2 * pad_x
    h = len(linhas_) * lh + 2 * pad_y + 4 * s
    borda, base, ponta, d = geometria(cfg_video, lado)
    x_l = borda - w if d > 0 else borda
    x_r = x_l + w
    y_t = base - h
    sw, sombra = 6 * s, (6 * s, 7 * s)
    cx0 = int(math.floor(min(x_l, ponta[0]) - 22 * s))
    cy0 = int(math.floor(y_t - 16 * s))
    cx1 = int(math.ceil(max(x_r, ponta[0]) + 22 * s + sombra[0]))
    cy1 = int(math.ceil(max(base, ponta[1]) + 22 * s + sombra[1]))
    img = Image.new("RGBA", ((cx1 - cx0) * SS, (cy1 - cy0) * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    def P(x, y):
        return ((x - cx0) * SS, (y - cy0) * SS)

    # o rabinho sai da lateral do balão, perto da base, em curva até a ponta
    lateral = x_r if d > 0 else x_l
    b1 = (lateral - d * 18 * s, base - min(72 * s, h - 20 * s))
    b2 = (lateral - d * 18 * s, base - 22 * s)

    def curva(p0, c, p1, n=14):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
                for t in (i / (n - 1) for i in range(n))]

    rabo = curva(b1, (lateral + d * 52 * s, b1[1] + 14 * s), ponta) \
        + curva(ponta, (lateral + d * 40 * s, b2[1] - 2 * s), b2)[1:]
    raio = min(34 * s, h / 2)

    def formas(cresce, cor_, desloca=(0.0, 0.0)):
        ox, oy = desloca
        dr.rounded_rectangle([P(x_l - cresce + ox, y_t - cresce + oy), P(x_r + cresce + ox, base + cresce + oy)],
                             radius=(raio + cresce) * SS, fill=cor_)
        pts = [P(x + ox, y + oy) for x, y in rabo]
        dr.polygon(pts, fill=cor_)
        if cresce:
            dr.line(pts + [pts[0]], fill=cor_, width=max(int(2 * cresce * SS), 1), joint="curve")

    formas(sw, contorno, sombra)       # sombra dura deslocada
    formas(sw, contorno)               # contorno
    formas(0, "#FFFFFF")               # o balão
    y = y_t + pad_y + 2 * s
    espaco = f_n.getlength(" ") / SS
    for linha, larg in zip(linhas_, larguras):
        x = (x_l + x_r) / 2 - larg / 2
        for palavra, c in linha:
            f = f_d if c else f_n
            dr.text(P(x, y), palavra, font=f, fill=c or contorno, anchor="la")
            x += f.getlength(palavra) / SS + espaco
        y += lh
    img = img.resize((cx1 - cx0, cy1 - cy0), Image.LANCZOS)
    return img, (cx0, cy0), ponta
