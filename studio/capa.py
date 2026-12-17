"""Capa do vídeo: a imagem de uma cena, escurecida, com o título em letras grandes.

A capa entra como cartão nos últimos instantes do vídeo (`[video].capa_seg`), e o Buffer manda o
TikTok e o Instagram usarem esse quadro como capa. No YouTube, o Buffer não troca a capa: o dono pode
subir o `capa.png` no YouTube Studio.

O texto fica no meio da imagem, onde sobrevive ao recorte das grades de perfil (3:4 e 1:1). Com o
mascote na capa (`[video.mascote].pose_capa`), ele fica no mesmo lugar do vídeo e o texto sobe para não
cobri-lo. A letra é a de `fonte_titulo` (no Lab do Faísca, a Luckiest Guy do kit de design), com o
contorno em `cor_contorno` e, com `sombra_titulo = "dura"`, a sombra deslocada sem desfoque do kit.
"""
from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import ASSETS
from .mapas import FONTE

MAX_LINHAS = 5
CARACTERES_IDEAL = 55  # acima disso a letra da capa fica pequena


def texto(roteiro: dict) -> str:
    """O texto da capa: `capa.texto` do roteiro ou, sem ele, o título."""
    return str((roteiro.get("capa") or {}).get("texto") or roteiro["titulo"]).strip()


def partes(texto: str) -> list[tuple[str, bool]]:
    """Palavras e se cada uma vai em destaque (amarelo).

    `*assim*` marca o destaque. Sem marca, ficam em destaque os números com a palavra seguinte
    ("4 fusos") ou, se não houver número, a última palavra (e a penúltima, se não for curta).
    """
    if "*" in texto:
        saida, dentro, colado = [], False, False
        for pedaco in re.split(r"(\*)", texto):
            if pedaco == "*":
                dentro = not dentro
                continue
            novas = [(p, dentro) for p in pedaco.split()]
            # "*economiza*?": a pontuação colada na marca fica junto da palavra (e não sozinha numa linha)
            if novas and saida and colado and not (pedaco[:1].isspace() or pedaco[:1].isalnum()):
                saida[-1] = (saida[-1][0] + novas[0][0], saida[-1][1])
                novas = novas[1:]
            saida += novas
            colado = bool(pedaco) and not pedaco[-1:].isspace()
        return saida
    palavras = texto.split()
    if not palavras:
        return []
    marca = [False] * len(palavras)
    for i, p in enumerate(palavras):
        if re.search(r"\d", p):
            marca[i] = True
            if i + 1 < len(palavras):
                marca[i + 1] = True
    if not any(marca):
        marca[-1] = True
        if len(palavras) > 2 and len(re.sub(r"\W", "", palavras[-2])) > 3:
            marca[-2] = True
    return list(zip(palavras, marca))


CURTA = 10.0       # penalidade (em em²) de linha que termina em palavra curta ("O", "DO", "NO")
SEPARA = 15.0      # penalidade de quebrar no meio de um destaque ("4 | FUSOS")


def _custo_quebra(anterior: tuple[str, bool], seguinte: tuple[str, bool]) -> float:
    """Penalidade de quebrar a linha entre duas palavras."""
    custo = 0.0
    if len(re.sub(r"\W", "", anterior[0])) <= 2 and not re.search(r"\d", anterior[0]):
        custo += CURTA
    if anterior[1] and seguinte[1]:
        custo += SEPARA
    return custo


def penalidade(linhas: list[list[tuple[str, bool]]]) -> float:
    """Soma das penalidades das quebras de linha (0 = nenhuma quebra ruim)."""
    return sum(_custo_quebra(a[-1], b[0]) for a, b in zip(linhas, linhas[1:]))


def quebrar(palavras: list[tuple[str, bool]], fonte: ImageFont.FreeTypeFont,
            largura_max: float) -> list[list[tuple[str, bool]]] | None:
    """Linhas que cabem na largura, no menor número possível de linhas.

    Entre as quebras possíveis, fica a de linhas mais parecidas em largura, sem linha terminando em
    palavra curta e sem separar as palavras de um destaque. Devolve None se uma palavra sozinha não couber.
    """
    espaco = fonte.getlength(" ")
    larguras = [fonte.getlength(p) for p, _ in palavras]
    if not larguras or max(larguras) > largura_max:
        return None
    m, em = len(palavras), float(fonte.size)

    def largura(i: int, j: int) -> float:  # palavras i..j-1 numa linha
        return sum(larguras[i:j]) + espaco * (j - i - 1)

    # menor número de linhas: o da quebra gulosa
    n, atual = 1, 0.0
    for k, lp in enumerate(larguras):
        nova = lp if k == 0 else atual + espaco + lp
        if k and nova > largura_max:
            n, atual = n + 1, lp
        else:
            atual = nova
    # programação dinâmica: melhor[k][j] = (custo, quebra anterior) de j palavras em k linhas
    inf = float("inf")
    melhor = [[(inf, -1)] * (m + 1) for _ in range(n + 1)]
    melhor[0][0] = (0.0, -1)
    for k in range(1, n + 1):
        for j in range(1, m + 1):
            for i in range(k - 1, j):
                if melhor[k - 1][i][0] == inf or largura(i, j) > largura_max:
                    continue
                custo = (melhor[k - 1][i][0] + (largura(i, j) / em) ** 2
                         + (_custo_quebra(palavras[i - 1], palavras[i]) if i else 0.0))
                if custo < melhor[k][j][0]:
                    melhor[k][j] = (custo, i)
    linhas, j = [], m
    for k in range(n, 0, -1):
        i = melhor[k][j][1]
        linhas.insert(0, palavras[i:j])
        j = i
    return linhas


def _fundo(fundo: Path, w: int, h: int) -> Image.Image:
    """A imagem da cena recortada no formato do vídeo, um pouco desfocada e escurecida no meio."""
    img = Image.open(fundo).convert("RGB")
    escala = max(w / img.width, h / img.height)
    img = img.resize((max(round(img.width * escala), w), max(round(img.height * escala), h)), Image.LANCZOS)
    x0, y0 = (img.width - w) // 2, (img.height - h) // 2
    img = img.crop((x0, y0, x0 + w, y0 + h)).filter(ImageFilter.GaussianBlur(4 * w / 1080))
    # escurece mais no meio, atrás do texto, e menos nas pontas, onde a imagem ainda aparece
    coluna = Image.new("L", (1, h))
    for y in range(h):
        d = min(abs(y - h / 2) / (h / 2) / 0.75, 1)
        coluna.putpixel((0, y), round(255 * (0.62 - 0.32 * d ** 1.5)))
    img.paste((0, 0, 0), (0, 0, w, h), coluna.resize((w, h)))
    return img


def fonte_titulo(cfg_video: dict) -> Path:
    """O arquivo da letra da capa e do gancho: `fonte_titulo` (em assets/fontes) ou a Inter Display Black."""
    nome = cfg_video.get("fonte_titulo")
    return ASSETS / "fontes" / nome if nome else FONTE


def _palavras(texto: str, cfg_video: dict) -> list[tuple[str, bool]]:
    if cfg_video.get("legenda_maiusculas", True):
        texto = texto.upper()
    return partes(texto)


def _compor(palavras: list[tuple[str, bool]], texto: str, w: int, largura_max: float, altura_max: float,
            tam_max: int, tam_min: int, max_linhas: int, arquivo_fonte: Path = FONTE
            ) -> tuple[int, ImageFont.FreeTypeFont, list]:
    """(tamanho, fonte, linhas): a maior letra em que o texto cabe; até 15% menor, se assim as linhas
    quebram melhor."""
    passo_tamanho = max(w // 270, 1)
    cabem, menor = [], None
    for tamanho in range(tam_max, tam_min, -passo_tamanho):
        if cabem and tamanho < cabem[0][0] * 0.85:
            break
        fonte = ImageFont.truetype(str(arquivo_fonte), tamanho)
        linhas = quebrar(palavras, fonte, largura_max)
        if linhas is None:
            continue
        menor = (tamanho, fonte, linhas)
        if len(linhas) <= max_linhas and len(linhas) * tamanho * 1.08 <= altura_max:
            cabem.append(menor)
    if not cabem and menor is None:  # nem a menor letra coube: palavra comprida demais
        raise ValueError(f"O texto da capa tem uma palavra comprida demais: {texto!r}")
    return min(cabem, key=lambda o: (penalidade(o[2]), -o[0])) if cabem else menor


def _camada(linhas: list, fonte: ImageFont.FreeTypeFont, tamanho: int, cfg_video: dict) -> tuple[Image.Image, Image.Image]:
    """O texto (RGBA) e a sombra dele (L), do tamanho do vídeo, com a primeira linha no alto.

    Quem chama desloca as duas camadas para o lugar certo, pela área de fato desenhada (`getbbox`)."""
    w, h = cfg_video["largura"], cfg_video["altura"]
    cor = cfg_video.get("cor_legenda", "#FFFFFF")
    destaque = cfg_video.get("cor_destaque", "#FFD400")
    cor_contorno = cfg_video.get("cor_contorno", "#000000")
    dura = cfg_video.get("sombra_titulo") == "dura"
    texto_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sombra = Image.new("L", (w, h), 0)
    dt, ds = ImageDraw.Draw(texto_img), ImageDraw.Draw(sombra)
    espaco = fonte.getlength(" ")
    contorno = max(round(tamanho * 0.06), 2)
    passo = round(tamanho * 1.08)
    posicoes = []
    for k, linha in enumerate(linhas):
        largura = sum(fonte.getlength(p) for p, _ in linha) + espaco * (len(linha) - 1)
        x, y = (w - largura) / 2, k * passo + contorno
        for p, d in linha:
            posicoes.append((x, y, p, d))
            x += fonte.getlength(p) + espaco
    if dura:  # a sombra do kit: o texto em cor de contorno, deslocado para baixo, sem desfoque
        dx, dy = tamanho * 0.02, tamanho * 0.06
        for x, y, p, _ in posicoes:
            dt.text((x + dx, y + dy), p, font=fonte, fill=cor_contorno, stroke_width=contorno + 1,
                    stroke_fill=cor_contorno)
    for x, y, p, d in posicoes:
        dt.text((x, y), p, font=fonte, fill=destaque if d else cor, stroke_width=contorno, stroke_fill=cor_contorno)
        if not dura:
            ds.text((x, y + tamanho * 0.06), p, font=fonte, fill=210, stroke_width=contorno, stroke_fill=210)
    return texto_img, sombra


def _mascote(arquivo: Path, cfg_video: dict) -> tuple[Image.Image, tuple[int, int], int]:
    """A pose do mascote na escala e no lugar do vídeo: (imagem, canto no vídeo, onde o desenho começa)."""
    from . import camada  # aqui dentro: a camada não depende da capa, e assim a capa não pesa no resto
    pose = camada.carregar_pose(arquivo, cfg_video)
    k, x, y = camada.geometria_mascote(pose.size, cfg_video)
    pose = pose.resize((max(round(pose.width * k), 1), max(round(pose.height * k), 1)), Image.LANCZOS)
    topo_desenho = (pose.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox() or (0, 0, 0, 0))[1]
    return pose, (round(x), round(y)), round(y) + topo_desenho


def desenhar(fundo: Path, texto: str, cfg_video: dict, destino: Path, mascote: Path | None = None) -> Path:
    """Desenha a capa (do tamanho do vídeo) e salva em `destino`; `mascote`: a pose que aparece nela."""
    w, h = cfg_video["largura"], cfg_video["altura"]
    palavras = _palavras(texto, cfg_video)
    if not palavras:
        raise ValueError("A capa está sem texto.")
    centro, altura_max = h / 2, w * 0.86
    pose = _mascote(mascote, cfg_video) if mascote else None
    if pose:  # o texto fica entre o recorte quadrado das grades (de 22% da altura para baixo) e o mascote
        limite = pose[2] - h * 0.02
        if centro + altura_max / 2 > limite:
            altura_max = min(altura_max, limite - h * 0.219)
            centro = (h * 0.219 + limite) / 2
    tamanho, fonte, linhas = _compor(palavras, texto, w, w * 0.83, altura_max, round(w * 0.15), round(w * 0.06),
                                     MAX_LINHAS, fonte_titulo(cfg_video))
    texto_img, sombra = _camada(linhas, fonte, tamanho, cfg_video)
    caixa = texto_img.getbbox()
    deslocamento = round(centro - (caixa[1] + caixa[3]) / 2)
    img = _fundo(fundo, w, h)
    sombra = sombra.filter(ImageFilter.GaussianBlur(tamanho * 0.12))
    img.paste((0, 0, 0), (0, deslocamento), sombra)
    img.paste(texto_img, (0, deslocamento), texto_img)
    if pose:
        figura, (x, y), _ = pose
        quadro = img.convert("RGBA")
        camada_mascote = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        camada_mascote.paste(figura, (x, y))  # o que passa da borda do vídeo é cortado
        img = Image.alpha_composite(quadro, camada_mascote).convert("RGB")
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino)
    return destino


GANCHO_CENTRO = 0.38  # altura do meio do texto do gancho, em fração da altura do vídeo
GANCHO_LINHAS = 4
GANCHO_VEU = 0.45     # opacidade do véu escuro atrás do texto do gancho


def _deslocar(img: Image.Image, dy: int) -> Image.Image:
    """A mesma camada, `dy` pixels mais abaixo (o que sai do quadro é cortado)."""
    saida = Image.new(img.mode, img.size, 0)
    saida.paste(img, (0, dy))
    return saida


def _gancho(texto: str, cfg_video: dict) -> Image.Image:
    """O gancho (RGBA, do tamanho do vídeo): veja `desenhar_gancho`."""
    w, h = cfg_video["largura"], cfg_video["altura"]
    palavras = _palavras(texto, cfg_video)
    if not palavras:
        raise ValueError("O gancho está sem texto.")
    tamanho, fonte, linhas = _compor(palavras, texto, w, w * 0.76, h * 0.27, round(w * 0.105),
                                     round(w * 0.055), GANCHO_LINHAS, fonte_titulo(cfg_video))
    texto_img, sombra = _camada(linhas, fonte, tamanho, cfg_video)
    caixa = texto_img.getbbox()
    dy = round(h * GANCHO_CENTRO - (caixa[1] + caixa[3]) / 2)
    veu = Image.new("L", (w, h), 0)
    folga_x, folga_y = tamanho * 0.5, tamanho * 0.4
    ImageDraw.Draw(veu).rounded_rectangle(
        (caixa[0] - folga_x, caixa[1] + dy - folga_y, caixa[2] + folga_x, caixa[3] + dy + folga_y),
        radius=round(tamanho * 0.5), fill=round(255 * GANCHO_VEU))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for alfa in (veu.filter(ImageFilter.GaussianBlur(tamanho * 0.45)),
                 _deslocar(sombra, dy).filter(ImageFilter.GaussianBlur(tamanho * 0.12))):
        preto = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        preto.putalpha(alfa)
        img = Image.alpha_composite(img, preto)
    return Image.alpha_composite(img, _deslocar(texto_img, dy))


def desenhar_gancho(texto: str, cfg_video: dict, destino: Path) -> Path:
    """A pergunta do título para os primeiros segundos do vídeo: só o texto, sobre fundo transparente.

    No feed, muita gente vê sem som e decide em um segundo se fica; com o gancho, a pergunta inteira já
    está na tela no primeiro quadro, nas cores da capa. O texto fica acima do meio da tela, longe do que
    as redes põem por cima do vídeo (o texto embaixo e os botões à direita), com um véu escuro e suave
    atrás, para ser lido também sobre imagem clara.
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    _gancho(texto, cfg_video).save(destino)
    return destino


def area_do_gancho(texto: str, cfg_video: dict) -> tuple[int, int, int, int]:
    """(x0, y0, x1, y1), em pixels do vídeo: onde o gancho cobre a imagem (o texto e o véu mais escuro).

    Os nomes do mapa da cena 1 desviam dessa área."""
    alfa = _gancho(texto, cfg_video).getchannel("A")
    return alfa.point(lambda a: 255 if a > 60 else 0).getbbox()
