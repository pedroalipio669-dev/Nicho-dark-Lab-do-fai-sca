"""Modo animação: o design original do Lab do Faísca (o do kit do dono), desenhado em código.

Com `[video] modo = "animacao"` no config.toml do canal, o vídeo não usa imagens geradas por IA nem
música: cada quadro é desenhado aqui, como nos vídeos que o canal já publicou.

- O fundo claro e os desenhos do meio da tela são de cada vídeo: ficam num módulo Python ao lado do
  roteiro (`data/rascunhos/<id>.py`), em SVG e com o Pillow, como no kit.
- O resto é igual em todo vídeo e sai do campo `tela` do roteiro: o gancho (pílula, pergunta grande e
  pílula "NO FINAL"), as pílulas numeradas dos passos no topo, o cabeçalho e a descrição de cada passo,
  os selos e os rótulos, a enquete SIM/NÃO e o CTA.
- Transições de varredura e de íris entre os passos; o fim emenda no começo (loop).
- O Faísca embaixo à direita e a legenda em balão (studio/camada.py e studio/balao.py).
- Efeitos sonoros sintetizados (studio/efeitos.py), sem música.

Medidas em pixels de um vídeo de 1080x1920, como no kit. O que o módulo do vídeo pode usar está em
`Video._api` (e explicado na skill canal-roteiro).
"""
from __future__ import annotations

import hashlib
import math
import multiprocessing
import os
import random
import re
import shutil
import subprocess
import sys
import traceback
import unicodedata
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import balao, camada, efeitos
from .config import ASSETS, PASTA_CANAL, PRODUCAO
from .util import ErroAPI

VERSAO = "1"                      # muda quando o desenho dos cartões muda (refaz o cache de SVG)
W, H = 1080, 1920
OUT = "#1E1B2E"                   # contorno e sombra de tudo
OUTC = (30, 27, 46)
CORES = {"laranja": "#F7A11A", "azul": "#2C98ED", "roxo": "#7A5AFD", "vermelho": "#FD5332",
         "cinza": "#5E6B82", "verde": "#1EB069", "amarelo": "#FFD84A"}
ORDEM_CORES = ("roxo", "azul", "vermelho", "verde", "cinza")   # cor de cada passo, se o roteiro não disser
PY = 212                          # linha das pílulas dos passos
TOPO_CABECALHO, TOPO_DESCRICAO = 286, 390
CENTRO_SELO = (470, 1225)
POS_ROTULO = (40, 1176)
CENTRO_IRIS = (540, 860)
TITULO_FIM, SELO_FIM = "MANDA ESSE VÍDEO!", "SEGUE O CANAL!"
PASSOS_MIN, PASSOS_MAX = 2, 5
LARGURA_DESCRICAO = 860           # px da linha mais larga da descrição (o cartão tem 880)
CANTO_ESCURO = 1500               # a faixa escura embaixo começa aqui


# ---------------------------------------------------------------- tempo e movimento
def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def ease_out_back(u: float, s: float = 1.70158) -> float:
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def ease_out_cubic(u: float) -> float:
    return 1 - (1 - clamp(u)) ** 3


def ease_in_out(u: float) -> float:
    u = clamp(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def ease_in(u: float) -> float:
    return clamp(u) ** 2


def ease_in_out_sine(u: float) -> float:
    return -(math.cos(math.pi * clamp(u)) - 1) / 2


def pop(t: float, t0: float, dur: float = 0.30, s: float = 2.0) -> float:
    """Escala de algo que entra com um pulinho em t0 (0 antes, passa um pouco de 1 e volta)."""
    return 0.0 if t < t0 else ease_out_back((t - t0) / dur, s)


def popout(t: float, t0: float, t1: float, dur: float = 0.18) -> float:
    """Escala de algo que entra com um pulinho em t0 e encolhe até sumir a partir de t1."""
    if t < t0 or t >= t1 + dur:
        return 0.0
    if t >= t1:
        return 1 - ease_in((t - t1) / dur)
    return ease_out_back((t - t0) / 0.30, 2.0)


def janela(t: float, a: float, b: float, fi: float = 0.25, fo: float = 0.25) -> float:
    """0 a 1: aparece em a (em fi segundos) e some em b (em fo segundos)."""
    return clamp((t - a) / fi) * (1 - clamp((t - b) / fo))


def tremida(t: float, t0: float, k: float = 9, dec: float = 3) -> float:
    """Graus de uma tremidinha que começa em t0 e para sozinha (o selo entra assim)."""
    if t < t0:
        return 0.0
    return 3 * math.sin((t - t0) * k) * math.exp(-(t - t0) * dec)


# ---------------------------------------------------------------- imagens
def rgb(cor: str | tuple) -> tuple[int, int, int]:
    """'#RRGGBB' ou um nome de CORES em (r, g, b)."""
    if isinstance(cor, tuple):
        return cor[:3]
    h = CORES.get(cor, cor).lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _compor(q: Image.Image, im: Image.Image, x: int, y: int) -> None:
    """Cola `im` com o canto em (x, y), mesmo que parte dele fique fora do quadro."""
    if x < 0 or y < 0:
        im = im.crop((max(0, -x), max(0, -y), im.width, im.height))
        x, y = max(x, 0), max(y, 0)
    if im.width <= 0 or im.height <= 0 or x >= q.width or y >= q.height:
        return
    q.alpha_composite(im, (x, y))


def com_alfa(img: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return img
    arr = np.asarray(img).copy()
    arr[..., 3] = (arr[..., 3] * max(0.0, a)).astype(np.uint8)
    return Image.fromarray(arr)


def colar(q: Image.Image, img: Image.Image, cx: float, cy: float, escala: float = 1.0, rot: float = 0.0,
          alfa: float = 1.0) -> None:
    """Cola `img` com o centro em (cx, cy), na escala, girada `rot` graus e com transparência `alfa`."""
    if alfa <= 0.01 or escala <= 0.01:
        return
    w, h = max(1, int(img.width * escala)), max(1, int(img.height * escala))
    im = img.resize((w, h), Image.LANCZOS) if (w, h) != img.size else img
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alfa < 0.999:
        im = com_alfa(im, alfa)
    _compor(q, im, int(round(cx - im.width / 2)), int(round(cy - im.height / 2)))


def misturar(a: Image.Image, b: Image.Image, u: float) -> Image.Image:
    if u <= 0.001:
        return a
    if u >= 0.999:
        return b
    return Image.blend(a, b, u)


def blit(q: Image.Image, img: Image.Image, ax: float, ay: float, sx: float, sy: float, s: float,
         alfa: float = 1.0) -> None:
    """Cola `img` na escala `s` com o ponto (ax, ay) da imagem em (sx, sy) do quadro (só a parte visível)."""
    w_, h_ = img.size
    x0, y0 = max(0.0, ax - sx / s), max(0.0, ay - sy / s)
    x1, y1 = min(w_, ax + (q.width - sx) / s), min(h_, ay + (q.height - sy) / s)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    tw, th = max(1, int(round((x1 - x0) * s))), max(1, int(round((y1 - y0) * s)))
    parte = img.resize((tw, th), Image.BICUBIC, box=(x0, y0, x1, y1))
    if alfa < 0.999:
        parte = com_alfa(parte, alfa)
    _compor(q, parte, int(round(sx + (x0 - ax) * s)), int(round(sy + (y0 - ay) * s)))


@contextmanager
def sobre(q: Image.Image):
    """`with sobre(q) as d:` desenha com o ImageDraw numa camada transparente e cola por cima de q."""
    ov = Image.new("RGBA", q.size, (0, 0, 0, 0))
    yield ImageDraw.Draw(ov)
    q.alpha_composite(ov)


def _seta(d: ImageDraw.ImageDraw, p0, p1, w: float, cor, s: int = 2, ponta: float | None = None) -> None:
    x0, y0 = p0
    x1, y1 = p1
    comp = math.hypot(x1 - x0, y1 - y0)
    if comp < 2:
        return
    ux, uy = (x1 - x0) / comp, (y1 - y0) / comp
    nx, ny = -uy, ux
    hl = ponta or min(comp * 0.55, w * 1.6)
    hw = w * 1.1
    bx, by = x1 - ux * hl, y1 - uy * hl

    def poly(g):
        return [((x0 - ux * g + nx * (w / 2 + g)) * s, (y0 - uy * g + ny * (w / 2 + g)) * s),
                ((bx + nx * (w / 2 + g)) * s, (by + ny * (w / 2 + g)) * s),
                ((bx + nx * (hw + g * 1.6)) * s, (by + ny * (hw + g * 1.6)) * s),
                ((x1 + ux * g * 1.8) * s, (y1 + uy * g * 1.8) * s),
                ((bx - nx * (hw + g * 1.6)) * s, (by - ny * (hw + g * 1.6)) * s),
                ((bx - nx * (w / 2 + g)) * s, (by - ny * (w / 2 + g)) * s),
                ((x0 - ux * g - nx * (w / 2 + g)) * s, (y0 - uy * g - ny * (w / 2 + g)) * s)]

    d.polygon(poly(6), fill=OUTC + (255,))
    d.polygon(poly(0), fill=rgb(cor) + (255,))


def setas(q: Image.Image, itens: list, alfa: float = 1.0) -> None:
    """Setas grossas de contorno escuro: itens = [(origem, destino, grossura, cor, ponta ou None)]."""
    if not itens:
        return
    ov = Image.new("RGBA", (q.width * 2, q.height * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for p0, p1, w, cor, ponta in itens:
        _seta(d, p0, p1, w, cor, ponta=ponta)
    q.alpha_composite(com_alfa(ov.resize(q.size, Image.LANCZOS), alfa))


def nuvens(q: Image.Image, t: float, itens: list) -> None:
    """Nuvens que andam e voltam pela outra borda: itens = [(imagem, x, y, velocidade px/s, escala)]."""
    for img, x, y, vel, esc_ in itens:
        colar(q, img, (x + vel * t) % 1500 - 300, y, escala=esc_)


@lru_cache(maxsize=None)
def fredoka(tam: int, peso: int = 700) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(ASSETS / "fontes" / "Fredoka-Variable.ttf"), max(int(tam), 1))
    f.set_variation_by_axes([peso, 100])
    return f


@lru_cache(maxsize=None)
def luckiest(tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(ASSETS / "fontes" / "LuckiestGuy-Regular.ttf"), max(int(tam), 1))


_c = np.zeros((H - CANTO_ESCURO, W, 4), np.uint8)
_c[..., :3] = OUTC
_c[..., 3] = (np.clip(np.arange(CANTO_ESCURO, H) - CANTO_ESCURO, 0, None) / (H - CANTO_ESCURO)) [:, None] ** 1.4 * 0.42 * 255
ESCURO = Image.fromarray(_c)       # a faixa escura de baixo (de y 1500 até a base)
VEU = Image.new("RGBA", (W, H), (255, 255, 255, 70))  # véu branco que clareia o fundo nos passos
del _c


# ---------------------------------------------------------------- SVG (o desenho dos cartões do kit)
def esc(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w: float, h: float, corpo: str, defs: str = "", sc: float = 1) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * sc}" '
            f'height="{h * sc}"><defs>{defs}</defs>{corpo}</svg>')


def tela_svg(corpo: str, defs: str = "") -> str:
    """Um SVG do tamanho do vídeo (1080x1920)."""
    return svg(W, H, corpo, defs)


def svg_pilula(texto: str, top: float = 160, fs: int = 44):
    w = fredoka(fs, 700).getlength(texto) + 2 * 34
    h = 74
    x = 540 - w / 2
    s = (f'<rect x="{x + 7}" y="{top + 7}" width="{w}" height="{h}" rx="{h / 2}" fill="{CORES["laranja"]}"/>'
         f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="{h / 2}" fill="{OUT}"/>'
         f'<text x="540" y="{top + h / 2 + 15.5}" text-anchor="middle" font-family="Fredoka" font-weight="700" '
         f'font-size="{fs}" fill="#FFFFFF">{esc(texto)}</text>')
    return tela_svg(s), [x, top, w, h]


def svg_grande(texto: str, top: float = 246, fs: int = 118, c0: str = "#FFC160", c1: str = "#F7941D"):
    w = luckiest(fs).getlength(texto) + 2 * 46
    h = 172
    x = 540 - w / 2
    s = (f'<rect x="{x + 9}" y="{top + 12}" width="{w}" height="{h}" rx="28" fill="{OUT}"/>'
         f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="28" fill="url(#cg)" stroke="{OUT}" stroke-width="8"/>'
         f'<rect x="{x + 16}" y="{top + 12}" width="{w - 32}" height="{h * 0.36}" rx="18" fill="#FFFFFF" opacity="0.18"/>'
         f'<text x="542" y="{top + h / 2 + fs * 0.39 + 7}" text-anchor="middle" font-family="Luckiest Guy" '
         f'font-size="{fs}" fill="{OUT}" stroke="{OUT}" stroke-width="16" stroke-linejoin="round">{esc(texto)}</text>'
         f'<text x="540" y="{top + h / 2 + fs * 0.39}" text-anchor="middle" font-family="Luckiest Guy" '
         f'font-size="{fs}" fill="#FFFFFF" stroke="{OUT}" stroke-width="15" stroke-linejoin="round" '
         f'paint-order="stroke">{esc(texto)}</text>')
    dd = (f'<linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}"/>'
          f'<stop offset="1" stop-color="{c1}"/></linearGradient>')
    return tela_svg(s, dd), [x, top, w, h]


def svg_cabecalho(num: str | None, texto: str, cor: str, top: float = 112):
    fs = 64
    tw = luckiest(fs).getlength(texto)
    h = 84
    circ = 52 if num else 0
    w = tw + 2 * 34 + (circ + 14 if num else 0)
    x = 540 - w / 2
    numsvg, tx = "", x + 34
    if num:
        numsvg = (f'<circle cx="{x + 30 + circ / 2 - 4}" cy="{top + h / 2}" r="{circ / 2}" fill="#FFFFFF" '
                  f'stroke="{OUT}" stroke-width="5"/><text x="{x + 30 + circ / 2 - 4}" y="{top + h / 2 + 13}" '
                  f'text-anchor="middle" font-family="Fredoka" font-weight="700" font-size="38" fill="{cor}">{num}</text>')
        tx = x + 30 + circ + 14
    s = (f'<rect x="{x + 7}" y="{top + 9}" width="{w}" height="{h}" rx="{h / 2}" fill="{OUT}"/>'
         f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="{h / 2}" fill="{cor}" stroke="{OUT}" stroke-width="7"/>'
         f'<rect x="{x + 18}" y="{top + 9}" width="{w - 36}" height="{h * 0.32}" rx="14" fill="#FFFFFF" opacity="0.2"/>'
         f'{numsvg}<text x="{tx + tw / 2}" y="{top + h / 2 + 24}" text-anchor="middle" font-family="Luckiest Guy" '
         f'font-size="{fs}" fill="#FFFFFF" stroke="{OUT}" stroke-width="10" stroke-linejoin="round" '
         f'paint-order="stroke">{esc(texto)}</text>')
    return tela_svg(s), [x, top, w, h]


def _trechos_destacados(linha: str) -> list[tuple[str, bool]]:
    return [(p, j % 2 == 1) for j, p in enumerate(linha.split("*")) if p]


def svg_descricao(linhas: list[str], cor: str, top: float = 216):
    fs = 34
    x0, x1 = 100, 980
    h = 118
    corpo = ""
    base = top + 50 + (23 if len(linhas) == 1 else 0)
    for k, linha in enumerate(linhas):
        spans = "".join(f'<tspan fill="{cor}" font-weight="700">{esc(p)}</tspan>' if d else f"<tspan>{esc(p)}</tspan>"
                        for p, d in _trechos_destacados(linha))
        corpo += (f'<text xml:space="preserve" x="540" y="{base + k * 46}" text-anchor="middle" font-family="Fredoka" '
                  f'font-weight="600" font-size="{fs}" fill="{OUT}">{spans}</text>')
    s = (f'<rect x="{x0 + 6}" y="{top + 7}" width="{x1 - x0}" height="{h}" rx="24" fill="{OUT}"/>'
         f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{h}" rx="24" fill="#FFFFFF" stroke="{OUT}" '
         f'stroke-width="6"/>{corpo}')
    return tela_svg(s), [x0, top, x1 - x0, h]


def svg_rotulo(texto: str, fs: int = 32):
    w = fredoka(fs, 600).getlength(texto) + 2 * 22
    h = 52
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 12} {h + 12}" width="{int(w + 12)}" '
         f'height="{int(h + 12)}"><rect x="7" y="8" width="{w - 2}" height="{h - 4}" rx="14" fill="{OUT}"/>'
         f'<rect x="3" y="3" width="{w - 2}" height="{h - 4}" rx="14" fill="#FFFFFF" stroke="{OUT}" stroke-width="5"/>'
         f'<text x="{3 + (w - 2) / 2}" y="{3 + (h - 4) / 2 + 11}" text-anchor="middle" font-family="Fredoka" '
         f'font-weight="600" font-size="{fs}" fill="{OUT}">{esc(texto)}</text></svg>')
    return s, [w + 12, h + 12]


def svg_selo(texto: str, cor: str, fs: int = 52):
    w = luckiest(fs).getlength(texto) + 2 * 30
    h = 84
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 16} {h + 18}" width="{int(w + 16)}" '
         f'height="{int(h + 18)}"><rect x="9" y="12" width="{w}" height="{h}" rx="20" fill="{OUT}"/>'
         f'<rect x="4" y="4" width="{w}" height="{h}" rx="20" fill="{cor}" stroke="{OUT}" stroke-width="7"/>'
         f'<text x="{4 + w / 2}" y="{4 + h / 2 + 19}" text-anchor="middle" font-family="Luckiest Guy" '
         f'font-size="{fs}" fill="#FFFFFF" stroke="{OUT}" stroke-width="9" stroke-linejoin="round" '
         f'paint-order="stroke">{esc(texto)}</text></svg>')
    return s, [w + 16, h + 18]


def svg_pilulas(nomes: list[str], xs: list[float], ws: list[float], cores: list[str], ativa: int,
                so: int | None = None, fs_p: int = 24, y: float = PY) -> str:
    s = ""
    for i, t in enumerate(nomes):
        if so is not None and i != so:
            continue
        x, h, c, on = xs[i], 48, cores[i], i == ativa
        s += (f'<rect x="{x:.1f}" y="{y}" width="{ws[i]:.1f}" height="{h}" rx="24" '
              f'fill="{c if on else "#FFFFFF"}" stroke="{OUT}" stroke-width="5"/>'
              f'<circle cx="{x + 27:.1f}" cy="{y + h / 2}" r="16" fill="{"#FFFFFF" if on else c}" stroke="{OUT}" '
              f'stroke-width="3.5"/><text x="{x + 27:.1f}" y="{y + h / 2 + 8}" text-anchor="middle" '
              f'font-family="Fredoka" font-weight="700" font-size="22" fill="{c if on else "#FFFFFF"}">{i + 1}</text>'
              f'<text x="{x + 52:.1f}" y="{y + h / 2 + 8.5}" font-family="Fredoka" font-weight="700" '
              f'font-size="{fs_p}" fill="{"#FFFFFF" if on else OUT}">{esc(t)}</text>')
    return tela_svg(s)


# ---------------------------------------------------------------- medidas (o texto cabe?)
def tamanho_pilula(texto: str, fs: int = 44, largura: float = 1000) -> int:
    while fredoka(fs, 700).getlength(texto) + 90 > largura and fs > 24:
        fs -= 2
    return fs


def tamanho_grande(texto: str, fs: int = 124) -> int:
    while luckiest(fs).getlength(texto) + 92 > 985 and fs > 40:
        fs -= 2
    return fs


def tamanho_selo(texto: str, fs: int = 56, largura: float = 640) -> int:
    while luckiest(fs).getlength(texto) + 76 > largura and fs > 30:
        fs -= 2
    return fs


def largura_cabecalho(texto: str, numerado: bool = True) -> float:
    return luckiest(64).getlength(texto) + 68 + (66 if numerado else 0)


def largura_descricao(linha: str) -> float:
    return sum((fredoka(34, 700) if d else fredoka(34, 600)).getlength(p) for p, d in _trechos_destacados(linha))


def tamanho_enquete(texto: str, fs: int = 36) -> int:
    while fredoka(fs, 700).getlength(texto) > 690 and fs > 24:
        fs -= 1
    return fs


def layout_pilulas(nomes: list[str]) -> tuple[int, list[float], list[float]]:
    """(tamanho da letra, x e largura de cada pílula): a fila vai de x 40 a 1040, como no kit."""
    fs = 26
    while True:
        ws = [fredoka(fs, 700).getlength(t) + 74 for t in nomes]
        vao = (1000 - sum(ws)) / max(len(nomes) - 1, 1)
        if vao >= 12 or fs <= 16:
            break
        fs -= 1
    xs, x = [], 40.0
    for w in ws:
        xs.append(x)
        x += w + vao
    return fs, xs, ws


# ---------------------------------------------------------------- SVG em PNG
def _comando_svg() -> str:
    if shutil.which("rsvg-convert"):
        return "rsvg"
    if shutil.which("ffmpeg"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-decoders"], capture_output=True, text=True)
        if re.search(r"\bsvg\b", r.stdout):
            return "ffmpeg"
    raise ErroAPI("O modo animação desenha em SVG e precisa do rsvg-convert (pacote librsvg2-bin) ou de um "
                  "ffmpeg com librsvg (no Windows, a versão \"full\" do ffmpeg). Instale um deles.")


class Rasterizador:
    """Transforma SVG em PNG (com as fontes do projeto) e guarda o resultado: o mesmo SVG não é refeito."""

    def __init__(self, pasta: Path):
        self.pasta = Path(pasta)
        self.pasta.mkdir(parents=True, exist_ok=True)
        conf = self.pasta / "fonts.conf"
        texto = ('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                 '<include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                 f'<dir>{esc((ASSETS / "fontes").resolve())}</dir><cachedir>{esc((self.pasta / "fc").resolve())}</cachedir>'
                 '</fontconfig>')
        if not conf.exists() or conf.read_text(encoding="utf-8") != texto:
            conf.write_text(texto, encoding="utf-8")
        self.env = {**os.environ, "FONTCONFIG_FILE": str(conf.resolve())}
        self._comando = None

    def png(self, codigo: str) -> Image.Image:
        nome = hashlib.sha1((VERSAO + codigo).encode()).hexdigest()[:16]
        arq = self.pasta / f"{nome}.png"
        if not arq.exists():
            self._desenhar(codigo, nome, arq)
        with Image.open(arq) as im:
            return im.convert("RGBA")

    def _desenhar(self, codigo: str, nome: str, arq: Path) -> None:
        self._comando = self._comando or _comando_svg()
        fonte = self.pasta / f"{nome}.svg"
        fonte.write_text(codigo, encoding="utf-8")
        tmp = self.pasta / f"{nome}.{os.getpid()}.png"
        cmd = (["rsvg-convert", str(fonte), "-o", str(tmp)] if self._comando == "rsvg"
               else ["ffmpeg", "-v", "error", "-y", "-i", str(fonte), "-frames:v", "1", "-pix_fmt", "rgba", str(tmp)])
        r = subprocess.run(cmd, capture_output=True, text=True, env=self.env)
        if r.returncode != 0 or not tmp.exists():
            raise ErroAPI(f"O SVG {fonte.name} não foi desenhado:\n{r.stderr[-800:]}")
        if self._comando == "ffmpeg":  # o ffmpeg entrega a transparência pré-multiplicada: desfaz
            with Image.open(tmp) as im:
                a = np.asarray(im.convert("RGBA")).astype(np.float32)
            alfa = a[..., 3:4]
            a[..., :3] = np.where(alfa > 0, np.clip(a[..., :3] * 255.0 / np.maximum(alfa, 1.0), 0, 255), 0)
            Image.fromarray(a.round().astype(np.uint8), "RGBA").save(tmp)
        os.replace(tmp, arq)


class Cartao:
    """Um cartão desenhado no quadro inteiro (pílula, pergunta, cabeçalho, descrição), recortado em volta."""

    def __init__(self, img: Image.Image, geo: list[float]):
        x, y, w, h = geo
        self.geo = geo
        self.caixa = (int(x) - 30, int(y) - 30, int(x + w) + 42, int(y + h) + 44)
        self.img = img.crop(self.caixa)
        self.centro = (x + w / 2, y + h / 2)

    def desenhar(self, q: Image.Image, sc: float, rot: float = 0.0) -> None:
        """Na escala `sc` em volta do centro (1 = no lugar exato do desenho)."""
        if sc <= 0.01:
            return
        if abs(sc - 1) < 1e-4 and not rot:
            _compor(q, self.img, self.caixa[0], self.caixa[1])
            return
        im = self.img.resize((max(1, int(self.img.width * sc)), max(1, int(self.img.height * sc))), Image.LANCZOS)
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        cx, cy = self.centro
        _compor(q, im, int(cx - im.width / 2 + 6 * sc), int(cy - im.height / 2 + 7 * sc))


def rotulo_em(q: Image.Image, img: Image.Image, t: float, t0: float, pos, alvo=None, t_out: float | None = None) -> None:
    """Um rótulo que entra com pulinho em t0 em `pos` (canto de cima à esquerda), com uma linha até `alvo`
    se tiver, e some em 0,2 s a partir de t_out."""
    if t < t0:
        return
    a = 1.0
    if t_out is not None and t >= t_out:
        a = 1 - clamp((t - t_out) / 0.2)
        if a <= 0:
            return
    sc = ease_out_back((t - t0) / 0.25, 2.0)
    img = com_alfa(img, a)
    w, h = img.size
    if alvo is not None and sc > 0.6:
        with sobre(q) as d:
            sx = min(max(alvo[0], pos[0]), pos[0] + w - 12)
            sy = min(max(alvo[1], pos[1]), pos[1] + h - 12)
            d.line([(sx, sy), tuple(alvo)], fill=OUTC + (int(255 * a),), width=5)
            d.ellipse([alvo[0] - 8, alvo[1] - 8, alvo[0] + 8, alvo[1] + 8], fill=(255, 255, 255, int(255 * a)),
                      outline=OUTC + (int(255 * a),), width=4)
    colar(q, img, pos[0] + w / 2, pos[1] + h / 2, escala=max(0.01, sc))


def selo_em(q: Image.Image, img: Image.Image, cx: float, cy: float, t: float, t0: float, t1: float = 1e9,
            rot: float = 0.0) -> None:
    """Um selo que entra com pulinho em t0 e encolhe até sumir em t1."""
    sc = popout(t, t0, t1)
    if sc > 0.01:
        colar(q, img, cx, cy, escala=sc, rot=rot)


def varredura(t: float, velha: Image.Image, nova: Image.Image, t0: float, t1: float) -> Image.Image:
    """Transição do kit: uma linha de luz desce de y 100 a 1720 entre t0 e t1; acima dela, a cena nova."""
    ys = 100 + (1720 - 100) * ease_in_out_sine(clamp((t - t0) / (t1 - t0)))
    a = np.asarray(nova).copy()
    b = np.asarray(velha)
    yi = int(min(H, max(0, ys)))
    a[yi:] = b[yi:]
    banda = 1.0 if t < t1 else clamp(1 - (t - t1) / 0.22)
    yy = np.arange(H, dtype=np.float32)[:, None]
    nucleo = (np.exp(-((yy - ys) / 5.0) ** 2) * 0.95 * banda)[:, :, None]
    brilho = ((np.exp(-((yy - ys) / 42.0) ** 2) * 0.55
               + np.where(yy < ys, 0.16 * np.exp(-(ys - yy) / 150.0), 0.0)) * banda)[:, :, None]
    ff = a[..., :3].astype(np.float32)
    ff = ff * (1 - brilho) + np.array([64, 214, 255], np.float32) * brilho
    ff = ff * (1 - nucleo) + np.array([235, 252, 255], np.float32) * nucleo
    a[..., :3] = np.clip(ff, 0, 255).astype(np.uint8)
    return Image.fromarray(a)


def iris(velha: Image.Image, nova: Image.Image, t: float, t0: float, t1: float, c=CENTRO_IRIS) -> Image.Image:
    """Transição do kit: um círculo com borda escura e branca cresce a partir de `c` mostrando a cena nova."""
    u = ease_in_out(clamp((t - t0) / (t1 - t0)))
    r = 2300 * u
    if r < 8:
        return velha
    if r > 2290:
        return nova
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
    out = velha.copy()
    out.paste(nova, (0, 0), m)
    with sobre(out) as d:
        d.ellipse([c[0] - r - 6, c[1] - r - 6, c[0] + r + 6, c[1] + r + 6], outline=OUTC + (255,), width=12)
        d.ellipse([c[0] - r + 3, c[1] - r + 3, c[0] + r - 3, c[1] + r - 3], outline=(255, 255, 255, 255), width=6)
    return out


# ---------------------------------------------------------------- palavras e tempos
def chave(palavra: str) -> str:
    """A palavra sem acento, sem maiúsculas e sem a pontuação das pontas (como nas marcas de tempo)."""
    p = unicodedata.normalize("NFD", str(palavra).lower())
    p = "".join(c for c in p if not unicodedata.combining(c))
    return p.strip(" .,!?…;:\"'“”‘’()[]«»—–-")


EXPR = re.compile(r"(?P<palavra>[^\s#+]+?)(?:#(?P<n>\d+))?\s*(?:(?P<sinal>[+-])\s*(?P<num>\d+(?:[.,]\d+)?))?")


class Linha:
    """Os tempos do vídeo, achados nas palavras da narração: onde começa cada cena e cada passo, e o
    instante de cada palavra-chave (as animações, os selos e as poses disparam nelas)."""

    def __init__(self, palavras: list[dict], cenas: list[dict]):
        self.palavras = palavras
        self.chaves = [chave(p["palavra"]) for p in palavras]
        self.faixas, i = [], 0
        for c in cenas:
            n = len(str(c.get("narracao", "")).split())
            self.faixas.append((i, i + n))
            i += n
        if i != len(palavras):
            raise ErroAPI(f"A narração do roteiro tem {i} palavras, mas os tempos têm {len(palavras)}.")
        self.passo_cena = [passo_da_cena(c) for c in cenas]
        self.n_passos = max([p for p in self.passo_cena if isinstance(p, int)] + [0])
        self.faixa_passo = {}
        for k in [0, *range(1, self.n_passos + 1), "fim"]:
            idx = [j for j, p in enumerate(self.passo_cena) if p == k]
            if idx:
                self.faixa_passo[k] = (self.faixas[idx[0]][0], self.faixas[idx[-1]][1])
        self.inicio_cena = [0.0 if j == 0 else palavras[a]["inicio"] for j, (a, b) in enumerate(self.faixas)]
        self.S = {k: palavras[f[0]]["inicio"] for k, f in self.faixa_passo.items() if k != 0}
        self.fim_fala = palavras[-1]["fim"] if palavras else 0.0
        self.END = self.fim_fala + 0.35

    def fim_cena(self, j: int) -> float:
        return self.inicio_cena[j + 1] if j + 1 < len(self.inicio_cena) else self.END

    def proximo(self, k) -> float:
        """Onde termina o passo k (começa o seguinte, ou o CTA)."""
        if k == "fim":
            return self.END
        return self.S.get(k + 1, self.S.get("fim", self.END)) if isinstance(k, int) else self.END

    def achar(self, expr: str, faixa: tuple[int, int] | None = None, fim: bool = False) -> float:
        """O instante de uma palavra-chave: "gasta", "engatado#2" (a segunda vez), "queimando+0.5"
        (meio segundo depois), dentro da `faixa` de palavras (um passo, uma cena) ou do vídeo todo."""
        m = EXPR.fullmatch(str(expr).strip())
        if not m:
            raise ErroAPI(f'Marca de tempo "{expr}" inválida. Use a palavra da narração, ex.: "gasta", '
                          '"engatado#2" ou "queimando+0.5".')
        alvo, n = chave(m["palavra"]), int(m["n"] or 1)
        a, b = faixa or (0, len(self.chaves))
        achados = [j for j in range(a, b) if self.chaves[j] == alvo]
        if len(achados) < n:
            onde = "nesse trecho da narração" if faixa else "na narração"
            vezes = f" {n} vezes" if n > 1 else ""
            raise ErroAPI(f'A palavra "{m["palavra"]}" não aparece{vezes} {onde} (marca de tempo "{expr}").')
        p = self.palavras[achados[n - 1]]
        t = p["fim"] if fim else p["inicio"]
        if m["num"]:
            t += float(m["num"].replace(",", ".")) * (1 if m["sinal"] == "+" else -1)
        return t


def passo_da_cena(c: dict):
    p = c.get("passo")
    return "fim" if p == "fim" else p


class Marcas:
    """O `T` do módulo do vídeo: T("gasta") ou T["gasta"] é o segundo em que a palavra começa;
    T.fim("gasta"), quando termina. `c.t(...)` dentro de um passo procura só nas falas dele."""

    def __init__(self, linha: Linha, faixa: tuple[int, int] | None = None):
        self._linha, self._faixa = linha, faixa

    def __call__(self, expr: str) -> float:
        return self._linha.achar(expr, self._faixa)

    __getitem__ = __call__

    def fim(self, expr: str) -> float:
        return self._linha.achar(expr, self._faixa, fim=True)


class Passo:
    """O que a função de cada passo recebe como `c`: o número `k`, o início `ini` e o fim `fim` do passo
    (em segundos), a cor dele e `c.t("palavra")`, o instante de uma palavra da fala do passo."""

    def __init__(self, linha: Linha, k, cor: str):
        self.k, self.cor = k, cor
        self.faixa = linha.faixa_passo.get(k)
        self.ini = 0.0 if k == 0 else linha.S[k]
        self.fim = linha.S.get(1, linha.END) if k == 0 else linha.proximo(k)
        self.t = Marcas(linha, self.faixa)


def palavras_estimadas(roteiro: dict, por_segundo: float = 2.6) -> list[dict]:
    """Tempos aproximados de cada palavra, sem áudio (para validar e para a prévia antes da narração)."""
    saida, t = [], 0.0
    for c in roteiro.get("cenas", []):
        for w in str(c.get("narracao", "")).split():
            d = max(0.14, len(chave(w)) / (por_segundo * 5.2))
            saida.append({"palavra": w, "inicio": round(t, 3), "fim": round(t + d, 3)})
            t += d + 0.04
            if w.endswith((".", "!", "?", "…")):
                t += 0.35
            elif w.endswith((",", ":", ";")):
                t += 0.15
        t += 0.25
    return saida


# ---------------------------------------------------------------- poses
def _entradas_pose(pose) -> list[tuple[str, str | None]]:
    lista = [pose] if isinstance(pose, str) else list(pose or [])
    saida = []
    for p in lista:
        nome, _, quando = str(p).partition("@")
        saida.append((nome.strip(), quando.strip() or None))
    return saida


def _entradas_das_cenas(roteiro: dict, nomes: list[str]) -> list[list[tuple[str, str | None]]]:
    """As poses de cada cena, com a palavra em que cada uma entra: as do roteiro ou, sem `pose`, a escolha do
    kit (e "pensando" na enquete)."""
    cenas = roteiro["cenas"]
    padrao = camada.poses_das_cenas(cenas, nomes)
    saida = []
    for j, c in enumerate(cenas):
        if c.get("pose"):
            saida.append(_entradas_pose(c["pose"]))
        elif c.get("enquete") and "pensando" in nomes:
            saida.append([("pensando", None)])
        else:
            saida.append([(p, None) for p in padrao[j]])
    return saida


def poses_por_cena(roteiro: dict, nomes: list[str]) -> list[list[str]]:
    """As poses de cada cena em texto, para a revisão do dono (ex.: "pensando (em “economiza”)")."""
    return [[f"{n} (em “{q}”)" if q else n for n, q in entradas] for entradas in _entradas_das_cenas(roteiro, nomes)]


def linha_de_poses(roteiro: dict, linha: Linha, nomes: list[str]) -> list[tuple[float, float, str]]:
    """[(início, fim, pose)] do vídeo inteiro. Cada cena tem `pose`: um nome, ou uma lista em que cada
    pose depois da primeira pode ter "@palavra" (troca quando a palavra começa); sem "@", a cena se divide
    em partes iguais. Sem `pose`, a escolha do kit (e "pensando" na enquete)."""
    saida = []
    for j, entradas in enumerate(_entradas_das_cenas(roteiro, nomes)):
        ini, fim = linha.inicio_cena[j], linha.fim_cena(j)
        n = len(entradas)
        inicios = []
        for i, (nome, quando) in enumerate(entradas):
            if quando and i > 0:
                inicios.append(linha.achar(quando, linha.faixas[j]))
            else:
                inicios.append(ini + (fim - ini) * i / n)
        for i, (nome, _) in enumerate(entradas):
            a = inicios[i]
            b = inicios[i + 1] if i + 1 < n else fim
            if b < a - 1e-6:
                raise ErroAPI(f"Cena {j + 1}: as poses {entradas[i][0]} e {entradas[i + 1][0]} estão fora de ordem "
                              "(a palavra da segunda vem antes).")
            if saida and saida[-1][2] == nome:
                saida[-1] = (saida[-1][0], b, nome)
            else:
                saida.append((a, b, nome))
    return saida


# ---------------------------------------------------------------- o vídeo
def arquivo_modulo(caminho: Path, roteiro: dict) -> Path:
    """O módulo com os desenhos do vídeo: o campo `animacao` do roteiro ou `<nome do roteiro>.py` ao lado dele."""
    caminho = Path(caminho)
    if roteiro.get("animacao"):
        p = Path(roteiro["animacao"])
        return p if p.is_absolute() else caminho.parent / p
    return caminho.with_suffix(".py")


def pasta_icones() -> Path:
    return PASTA_CANAL / "marca" / "icones"


@lru_cache(maxsize=4)
def _icones(pasta: str) -> dict[str, Image.Image]:
    saida = {}
    for p in sorted(Path(pasta).glob("*.png")):
        with Image.open(p) as im:
            saida[p.stem] = im.convert("RGBA")
    return saida


def _resumo_erro(arq: Path) -> str:
    """As linhas do erro que apontam para o módulo do vídeo (onde corrigir)."""
    tb = traceback.extract_tb(sys.exc_info()[2])
    linhas = [f"  {Path(f.filename).name}, linha {f.lineno}: {f.line}" for f in tb if Path(f.filename) == arq]
    return "\n".join(linhas[-3:] + [f"  {sys.exc_info()[0].__name__}: {sys.exc_info()[1]}"])


class Video:
    """Um vídeo do modo animação: monta tudo a partir do roteiro, dos tempos das palavras e do módulo do
    vídeo, e desenha qualquer quadro com `quadro(t)`."""

    def __init__(self, roteiro: dict, caminho: Path, cfg: dict, palavras: list[dict], pasta: Path,
                 poses: dict[str, Path] | None = None, fps: int | None = None):
        v = cfg["video"]
        if (v.get("largura"), v.get("altura")) != (W, H):
            raise ErroAPI("O modo animação desenha vídeos de 1080x1920: ajuste largura e altura no config.toml.")
        self.cfg, self.cfg_video = cfg, v
        self.anim = v.get("animacao") or {}
        self.fps = int(fps or v.get("fps", 30))
        self.roteiro, self.caminho = roteiro, Path(caminho)
        self.pasta = Path(pasta)
        self.tela = roteiro.get("tela") or {}
        self.palavras = palavras
        self.linha = L = Linha(palavras, roteiro["cenas"])
        self.N = L.n_passos
        if self.N < 1 or "fim" not in L.S:
            raise ErroAPI('O roteiro do modo animação precisa de cenas com "passo" de 1 em diante e da cena do '
                          'fim ("passo": "fim").')
        self.S, self.END = L.S, L.END
        self.LOOP0 = self.END - 0.35
        self.n_quadros = max(int(round(self.END * self.fps)), 1)
        self.ras = Rasterizador(PRODUCAO / "_svg")  # um cache só para os vídeos do canal (o mesmo SVG, o mesmo PNG)
        self.icones = dict(_icones(str(pasta_icones())))
        self.poses = dict(poses or {})
        passos = self.tela.get("passos") or []
        self.cores = [CORES.get(p.get("cor") or ORDEM_CORES[(k - 1) % len(ORDEM_CORES)], p.get("cor"))
                      for k, p in enumerate(passos, 1)]
        self.ctx = {0: Passo(L, 0, CORES["laranja"]), "fim": Passo(L, "fim", CORES["laranja"])}
        for k in range(1, self.N + 1):
            self.ctx[k] = Passo(L, k, self.cores[k - 1] if k - 1 < len(self.cores) else CORES["laranja"])
        self._preparar_tela()
        self.mod = self._carregar_modulo()
        fundo = self.mod["FUNDO"]
        fundo = self.ras.png(fundo) if isinstance(fundo, str) else fundo
        if not isinstance(fundo, Image.Image) or fundo.size != (W, H):
            raise ErroAPI("FUNDO, no módulo do vídeo, deve ser um SVG do tamanho do vídeo (tela_svg) ou uma imagem "
                          "de 1080x1920.")
        self.fundo = fundo.convert("RGBA")
        self.personagem = self._personagem()
        self.transicoes = self._transicoes()

    # ---------------------------------------------------------- textos da tela
    def _cartao(self, desenho) -> Cartao:
        codigo, geo = desenho
        return Cartao(self.ras.png(codigo), geo)

    def _quando(self, valor, k, padrao: float) -> float:
        """Um instante dentro do passo k: palavra-chave (texto), segundos depois do início (número) ou o padrão."""
        if valor is None:
            return padrao
        if isinstance(valor, (int, float)) and not isinstance(valor, bool):
            return self.ctx[k].ini + float(valor)
        return self.linha.achar(str(valor), self.ctx[k].faixa)

    def _preparar_tela(self) -> None:
        t, L = self.tela, self.linha
        g = t.get("gancho") or {}
        self.c_gancho = []
        if g.get("pergunta"):
            self.c_gancho.append(self._cartao(svg_grande(g["pergunta"], 316, tamanho_grande(g["pergunta"]))))
        if g.get("pilula"):
            self.c_gancho.append(self._cartao(svg_pilula(g["pilula"], 230, tamanho_pilula(g["pilula"], 44))))
        if g.get("no_final"):
            self.c_gancho.append(self._cartao(svg_pilula(g["no_final"], 516, tamanho_pilula(g["no_final"], 40))))
        passos = t.get("passos") or []
        self.cabecalhos, self.descricoes = {}, {}
        for k, p in enumerate(passos, 1):
            cor = self.cores[k - 1]
            self.cabecalhos[k] = self._cartao(svg_cabecalho(str(k), p["titulo"], cor, TOPO_CABECALHO))
            self.descricoes[k] = self._cartao(svg_descricao(list(p["descricao"]), cor, TOPO_DESCRICAO))
        fim = t.get("fim") or {}
        self.cabecalhos["fim"] = self._cartao(svg_cabecalho(None, fim.get("titulo") or self.anim.get(
            "titulo_fim", TITULO_FIM), CORES["laranja"], TOPO_CABECALHO))
        self.descricoes["fim"] = self._cartao(svg_descricao(list(fim.get("descricao") or []), CORES["laranja"],
                                                            TOPO_DESCRICAO))
        nomes = [p["pilula"] for p in passos]
        fs_p, self.px, self.pw = layout_pilulas(nomes)
        self.pilulas = {}
        for ativa in range(-1, len(nomes)):
            img = self.ras.png(svg_pilulas(nomes, self.px, self.pw, self.cores, ativa, fs_p=fs_p))
            self.pilulas[ativa] = img.crop((0, PY - 10, W, PY + 58))
        self.pilula_so = []
        for i in range(len(nomes)):
            img = self.ras.png(svg_pilulas(nomes, self.px, self.pw, self.cores, -1, so=i, fs_p=fs_p))
            x, w = self.px[i], self.pw[i]
            self.pilula_so.append(img.crop((int(x) - 10, PY - 10, int(x + w) + 10, PY + 58)))
        # selos: um por passo (opcional) e o do CTA
        self.selos = {}
        for k, p in enumerate(passos, 1):
            s = p.get("selo")
            if not s:
                continue
            s = {"texto": s} if isinstance(s, str) else s
            ini, fim_ = self.ctx[k].ini, L.proximo(k)
            t0 = self._quando(s.get("quando"), k, ini + 0.4 * (fim_ - ini)) + 0.05
            t1 = self._quando(s.get("ate"), k, fim_) - 0.1
            cor = CORES.get(s.get("cor") or "vermelho", s.get("cor"))
            fs = int(s.get("tamanho") or tamanho_selo(s["texto"]))
            self.selos[k] = (self.ras.png(svg_selo(s["texto"], cor, fs)[0]), t0, t1)
        texto_selo = fim.get("selo") or self.anim.get("selo_fim", SELO_FIM)
        sf = fim.get("selo_tamanho") or tamanho_selo(texto_selo, 50)
        self.selos["fim"] = (self.ras.png(svg_selo(texto_selo, CORES["laranja"], int(sf))[0]),
                             self.S["fim"] + 0.08, self.END - 0.3)
        # rótulos: textos pequenos que apontam partes do desenho
        self.rotulos = {}
        for k, p in enumerate(passos, 1):
            for r in p.get("rotulos") or []:
                r = {"texto": r} if isinstance(r, str) else r
                t0 = self._quando(r.get("quando"), k, self.ctx[k].ini + 0.8)
                t_out = self._quando(r["ate"], k, 0) if r.get("ate") is not None else None
                img = self.ras.png(svg_rotulo(r["texto"], int(r.get("tamanho", 32)))[0])
                self.rotulos.setdefault(k, []).append(
                    (img, t0, t_out, tuple(r.get("pos") or POS_ROTULO), tuple(r["alvo"]) if r.get("alvo") else None))
        # enquete: do começo da cena marcada até 0,1 s antes do CTA, no último passo
        self.enquete = None
        if t.get("enquete"):
            cenas = [j for j, c in enumerate(self.roteiro["cenas"]) if c.get("enquete")]
            t0 = L.inicio_cena[cenas[0]] if cenas else self.S[self.N]
            self.enquete = (str(t["enquete"]), tamanho_enquete(str(t["enquete"])), t0, self.S["fim"] - 0.1)

    # ---------------------------------------------------------- o módulo do vídeo
    def _api(self) -> dict:
        """O que o módulo do vídeo enxerga (além do Python): medidas, cores, tempos e as ferramentas do kit."""
        L = self.linha
        api = {
            "W": W, "H": H, "FPS": self.fps, "OUT": OUT, "OUTC": OUTC, "CORES": dict(CORES), "rgb": rgb,
            "LARANJA": CORES["laranja"], "AZUL": CORES["azul"], "ROXO": CORES["roxo"], "VERMELHO": CORES["vermelho"],
            "CINZA": CORES["cinza"], "VERDE": CORES["verde"], "AMARELO": CORES["amarelo"],
            "T": Marcas(L), "S": dict(L.S), "FIM": self.END, "PASSOS": self.N, "PASSO": dict(self.ctx),
            "math": math, "random": random, "np": np, "Image": Image, "ImageDraw": ImageDraw,
            "ImageFilter": ImageFilter,
            "clamp": clamp, "lerp": lerp, "ease_out_back": ease_out_back, "ease_out_cubic": ease_out_cubic,
            "ease_in_out": ease_in_out, "ease_in": ease_in, "ease_in_out_sine": ease_in_out_sine,
            "pop": pop, "popout": popout, "janela": janela, "tremida": tremida,
            "colar": colar, "blit": blit, "misturar": misturar, "com_alfa": com_alfa, "sobre": sobre,
            "setas": setas, "nuvens": nuvens, "brilhos": self.brilhos, "fredoka": fredoka, "luckiest": luckiest,
            "svg": svg, "tela_svg": tela_svg, "esc": esc, "png": self.ras.png,
            "rotulo": lambda texto, fs=32: self.ras.png(svg_rotulo(texto, fs)[0]),
            "selo": lambda texto, cor="vermelho", fs=None: self.ras.png(
                svg_selo(texto, CORES.get(cor, cor), int(fs or tamanho_selo(texto)))[0]),
            "rotulo_em": rotulo_em, "selo_em": selo_em, "ICONE": self.icones, "VEU": VEU, "ESCURO": ESCURO,
        }
        api.update(efeitos.EFEITOS)
        return api

    def _carregar_modulo(self) -> dict:
        arq = arquivo_modulo(self.caminho, self.roteiro).resolve()
        if not arq.exists():
            raise ErroAPI(f"Falta o módulo com os desenhos do vídeo: {arq.name}, ao lado do roteiro "
                          "(veja a skill canal-roteiro e o exemplo em exemplos/roteiro-animacao.py).")
        ns = self._api()
        ns.update({"__name__": f"video_{arq.stem.replace('-', '_')}", "__file__": str(arq)})
        try:
            exec(compile(arq.read_text(encoding="utf-8"), str(arq), "exec"), ns)
        except Exception:
            raise ErroAPI(f"O módulo do vídeo ({arq.name}) deu erro ao carregar:\n{_resumo_erro(arq)}") from None
        self._arq_modulo = arq
        faltando = [n for n in ["gancho", *(f"passo_{k}" for k in range(1, self.N + 1))] if not callable(ns.get(n))]
        if faltando:
            raise ErroAPI(f"O módulo do vídeo ({arq.name}) não tem as funções {', '.join(faltando)}: uma para o "
                          "gancho e uma por passo, cada uma recebendo (q, t, c).")
        if "FUNDO" not in ns:
            raise ErroAPI(f"O módulo do vídeo ({arq.name}) não define FUNDO, o desenho de fundo das cenas.")
        return ns

    def _chamar(self, nome: str, q: Image.Image, t: float, c: Passo) -> Image.Image:
        try:
            r = self.mod[nome](q, t, c)
        except ErroAPI:
            raise
        except Exception:
            raise ErroAPI(f"O módulo do vídeo ({self._arq_modulo.name}) deu erro em {nome}(), no segundo "
                          f"{t:.2f}:\n{_resumo_erro(self._arq_modulo)}") from None
        return r if isinstance(r, Image.Image) else q

    def brilhos(self, q: Image.Image, t: float, t0: float, centro, n: int = 7, raio=(120, 260), semente: int = 3,
                dur: float = 0.9) -> None:
        """Estrelinhas que saem de `centro` em t0 e somem (o brilho do kit)."""
        img = self.icones.get("brilho")
        tt = t - t0
        if img is None or not 0 <= tt < dur:
            return
        rnd = random.Random(semente)
        for _ in range(n):
            ang, r, dl = rnd.uniform(0, 2 * math.pi), rnd.uniform(*raio), rnd.uniform(0, 0.15)
            u = clamp((tt - dl) / (dur - 0.15))
            if u <= 0:
                continue
            x = centro[0] + math.cos(ang) * r * ease_out_cubic(u)
            y = centro[1] + math.sin(ang) * r * ease_out_cubic(u)
            colar(q, img, x, y, escala=0.5 + 0.4 * math.sin(math.pi * u), rot=u * 180, alfa=1 - u ** 2)

    # ---------------------------------------------------------- Faísca e balão
    def _personagem(self):
        v = self.cfg_video
        trechos = balao.trechos(self.palavras, v, balao.destaques(self.roteiro))
        jans = balao.janelas(trechos, self.END)
        if jans:  # o primeiro balão já está na tela no primeiro quadro (a capa), sem pulinho
            jans[0] = (0.0, jans[0][1], jans[0][2], False)
        lado = camada.lado(v)
        baloes = [(*balao.desenhar(tr["linhas"], v, lado), *j) for tr, j in zip(trechos, jans)]
        self.linha_poses = linha_de_poses(self.roteiro, self.linha, list(self.poses)) if self.poses else []
        return camada.Camada({**v, "faixa_escura": 0}, self.END, self.poses, self.linha_poses, baloes, inteira=True)

    # ---------------------------------------------------------- cenas
    def _topo(self, q: Image.Image, t: float) -> None:
        """Pílulas dos passos, cabeçalho e descrição do passo atual (dependem só do instante)."""
        S, N = self.S, self.N
        if t >= S[1] + 0.10:
            if t < S[1] + 0.80:
                for i, img in enumerate(self.pilula_so):
                    s = pop(t, S[1] + 0.10 + 0.12 * i, 0.28, 2.2)
                    if s > 0:
                        colar(q, img, self.px[i] + self.pw[i] / 2, PY + 24, escala=s)
            else:
                ativa = -1
                for k in range(1, N + 1):
                    if t >= S[k]:
                        ativa = k - 1
                if t >= S["fim"]:
                    ativa = -1
                _compor(q, self.pilulas[ativa], 0, PY - 10)
        atual = None
        for k in [*range(1, N + 1), "fim"]:
            if t >= S[k]:
                atual = k
        if atual is not None:
            t0 = S[atual]
            self.cabecalhos[atual].desenhar(q, pop(t, t0, 0.32, 2.2))
            self.descricoes[atual].desenhar(q, pop(t, t0 + 0.08, 0.32, 1.8))

    def _enquete(self, q: Image.Image, t: float) -> None:
        if not self.enquete:
            return
        texto, fs, t0, t1 = self.enquete
        a = popout(t, t0, t1, 0.25)
        if a <= 0.01:
            return
        w_, h_ = 740, 380
        cartao = Image.new("RGBA", (w_ + 16, h_ + 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(cartao)
        d.rounded_rectangle([12, 14, w_ + 12, h_ + 14], 34, fill=OUTC + (255,))
        d.rounded_rectangle([4, 4, w_, h_], 34, fill=(255, 255, 255, 255), outline=OUTC + (255,), width=7)
        d.text((w_ / 2 + 2, 62), texto, font=fredoka(fs, 700), fill=rgb("roxo") + (255,), anchor="mm")
        d.text((w_ / 2 + 2, 140), "COMENTA:", font=luckiest(66), fill=OUTC + (255,), anchor="mm")
        for k, (txt, cor) in enumerate((("SIM", rgb("verde")), ("NÃO", rgb("vermelho")))):
            pul = 1.0 + 0.06 * math.sin(t * 7 + k * math.pi)
            bw, bh = 260 * pul, 120 * pul
            bcx, bcy = 86 + k * 306 + 130, 276
            d.rounded_rectangle([bcx - bw / 2 + 6, bcy - bh / 2 + 8, bcx + bw / 2 + 6, bcy + bh / 2 + 8], 28,
                                fill=OUTC + (255,))
            d.rounded_rectangle([bcx - bw / 2, bcy - bh / 2, bcx + bw / 2, bcy + bh / 2], 28, fill=cor + (255,),
                                outline=OUTC + (255,), width=6)
            d.text((bcx, bcy + 4), txt, font=luckiest(int(70 * pul)), fill=(255, 255, 255, 255), anchor="mm",
                   stroke_width=3, stroke_fill=OUTC + (255,))
        colar(q, cartao, 540, 900, escala=a)

    def cena(self, k, t: float) -> Image.Image:
        """A cena k no instante t: 0 = gancho, 1..N = passos, "fim" = CTA (sem o Faísca e o balão)."""
        q = self.fundo.copy()
        if k == 0:
            q = self._chamar("gancho", q, t, self.ctx[0])
            _compor(q, ESCURO, 0, CANTO_ESCURO)
            for c in self.c_gancho:
                c.desenhar(q, 1.0)
            return q
        if k == "fim":
            if callable(self.mod.get("fim")):
                q = self._chamar("fim", q, t, self.ctx["fim"])
            else:
                q = self._chamar("gancho", q, t, self.ctx[0])
            share, s5 = self.icones.get("compartilhar"), self.S["fim"]
            if share is not None and t >= s5 + 0.3:
                colar(q, share, 905, 900, escala=pop(t, s5 + 0.3, 0.3, 2.2) * 0.8, rot=-6 + 5 * math.sin(t * 3))
            _compor(q, ESCURO, 0, CANTO_ESCURO)
            img, t0, t1 = self.selos["fim"]
            if t >= s5 + 0.05:
                selo_em(q, img, *CENTRO_SELO, t, t0, t1, rot=tremida(t, t0))
            self._topo(q, t)
            return q
        q = self._chamar(f"passo_{k}", q, t, self.ctx[k])
        for img, t0, t_out, pos, alvo in self.rotulos.get(k, []):
            rotulo_em(q, img, t, t0, pos, alvo, t_out)
        _compor(q, ESCURO, 0, CANTO_ESCURO)
        if k in self.selos:
            img, t0, t1 = self.selos[k]
            selo_em(q, img, *CENTRO_SELO, t, t0, t1, rot=tremida(t, t0))
        if k == self.N:
            self._enquete(q, t)
        self._topo(q, t)
        return q

    def _transicoes(self) -> list[tuple]:
        """(tipo, início, fim, de, para): varredura para o passo 1 e para os passos ímpares, íris para os pares
        e uma mistura rápida para o CTA, como no kit."""
        S, saida = self.S, []
        for k in range(1, self.N + 1):
            s = S[k]
            if k % 2 == 1:
                saida.append(("varredura", s - 0.33, s + 0.47, k - 1, k))
            else:
                saida.append(("iris", s - 0.30, s + 0.12, k - 1, k))
        saida.append(("mistura", S["fim"] - 0.15, S["fim"] + 0.12, self.N, "fim"))
        return saida

    def _cenas(self, t: float) -> Image.Image:
        for tipo, a, b, de, para in self.transicoes:
            if t < a:
                return self.cena(de, t)
            if t < (b + 0.25 if tipo == "varredura" else b):
                velha, nova = self.cena(de, t), self.cena(para, t)
                if tipo == "varredura":
                    return varredura(t, velha, nova, a, b)
                if tipo == "iris":
                    return iris(velha, nova, t, a, b)
                return misturar(velha, nova, ease_in_out((t - a) / (b - a)))
        return self.cena("fim", t)

    def quadro_cru(self, t: float) -> Image.Image:
        q = self._cenas(t)
        self.personagem.desenhar(q, t)
        return q

    def quadro(self, t: float) -> Image.Image:
        """O quadro do instante t. No fim, mistura com o começo: o vídeo emenda em loop."""
        if t >= self.LOOP0:
            u = ease_in_out(clamp((t - self.LOOP0) / 0.14))
            b = self.quadro_cru(t - self.END)
            return b if u >= 0.999 else misturar(self.quadro_cru(t), b, u)
        return self.quadro_cru(t)

    # ---------------------------------------------------------- sons
    def sons(self) -> efeitos.Trilha:
        """Os efeitos do vídeo: os do design (iguais em todo vídeo) e os do módulo (`sons(por)`)."""
        efeitos.reiniciar(127)
        tr = efeitos.Trilha(self.END)
        por = tr.por
        E, S, N = efeitos, self.S, self.N
        s1 = S[1]
        for tipo, a, b, de, para in self.transicoes:
            if tipo == "varredura":
                por(E.scanner(0.85), a)
                por(E.zip_(), b)
            elif tipo == "iris":
                por(E.noise_sweep(0.45, 300, 4000, 0.04), a)
        for i in range(N):
            por(E.blip(600 + 120 * i, 1400 + 200 * i, 0.09, 0.16), s1 + 0.10 + 0.12 * i)
        for k in [*range(1, N + 1), "fim"]:
            por(E.blip(560, 1300, vol=0.16), S[k])
            por(E.blip(640, 1550, vol=0.16), S[k] + 0.08)
        for k, (img, t0, t1) in self.selos.items():
            if k != "fim":
                por(E.blip(600, 1500, vol=0.13), t0)
        for lista in self.rotulos.values():
            for img, t0, *_ in lista:
                por(E.blip(700, 1600, 0.08, 0.09), t0)
        if self.enquete:
            t0 = self.enquete[2]
            por(E.blip(700, 1700, vol=0.14), t0)
            faixa = self.linha.faixa_passo[self.N]
            for palavra, som in (("sim", E.blip(900, 1900, 0.07, 0.12)), ("não", E.blip(500, 300, 0.09, 0.12))):
                try:
                    tp = self.linha.achar(palavra, faixa)
                except ErroAPI:
                    continue
                if tp >= t0:
                    por(som, tp)
        s5 = S["fim"]
        if "compartilhar" in self.icones:
            por(E.blip(700, 1700, vol=0.14), s5 + 0.3)
        por(E.shimmer(0.8, 0.02), s5 + 0.4)
        por(E.blip(600, 1500, vol=0.12), s5 + 0.08)
        por(E.noise_sweep(0.3, 1500, 400, 0.02), self.END - 0.35)
        for a, _, _ in self.linha_poses[1:]:
            por(E.blip(700, 1600, 0.08, 0.09), a)
        if callable(self.mod.get("sons")):
            try:
                self.mod["sons"](por)
            except ErroAPI:
                raise
            except Exception:
                raise ErroAPI(f"O módulo do vídeo ({self._arq_modulo.name}) deu erro em sons():\n"
                              f"{_resumo_erro(self._arq_modulo)}") from None
        return tr

    def textos_da_tela(self) -> list[str]:
        """Tudo o que aparece escrito na tela, para a revisão do dono."""
        t = self.tela
        g = t.get("gancho") or {}
        saida = [f"Gancho: {g.get('pilula', '')} / {g.get('pergunta', '')} / {g.get('no_final', '')}"]
        for k, p in enumerate(t.get("passos") or [], 1):
            linha = f"Passo {k} ({p['pilula']}): {p['titulo']}: {' '.join(p['descricao']).replace('*', '')}"
            s = p.get("selo")
            if s:
                linha += f" · Selo: {s if isinstance(s, str) else s.get('texto')}"
            rot = [r if isinstance(r, str) else r.get("texto") for r in p.get("rotulos") or []]
            if rot:
                linha += f" · Rótulos: {'; '.join(rot)}"
            saida.append(linha)
        if t.get("enquete"):
            saida.append(f"Enquete: {t['enquete']} (SIM / NÃO)")
        fim = t.get("fim") or {}
        saida.append(f"Fim: {fim.get('titulo') or self.anim.get('titulo_fim', TITULO_FIM)}: "
                     f"{' '.join(fim.get('descricao') or []).replace('*', '')} · Selo: "
                     f"{fim.get('selo') or self.anim.get('selo_fim', SELO_FIM)}")
        return saida


# ---------------------------------------------------------------- render
_VIDEO: Video | None = None


def _render_trecho(tarefa) -> str:
    receita, n0, n1, saida = tarefa
    v = _VIDEO if _VIDEO is not None else Video(**receita)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(v.fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", saida]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as pr:
        try:
            for n in range(n0, n1):
                pr.stdin.write(v.quadro(n / v.fps).convert("RGB").tobytes())
        except BrokenPipeError:
            pass  # o ffmpeg parou antes do fim: o erro dele aparece abaixo
        finally:
            try:
                pr.stdin.close()
            except BrokenPipeError:
                pass
            erro = pr.stderr.read().decode(errors="replace")
            pr.wait()
    if pr.returncode != 0:
        raise ErroAPI(f"O ffmpeg falhou ao gravar os quadros {n0} a {n1}:\n{erro[-800:]}")
    return saida


def renderizar(video: Video, receita: dict, destino: Path, processos: int | None = None, avisar=None) -> Path:
    """Desenha todos os quadros (em paralelo, em trechos) e junta num MP4 sem som."""
    global _VIDEO
    pasta = destino.parent / "trechos"
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)
    n = video.n_quadros
    processos = max(1, min(processos or os.cpu_count() or 1, 6))
    partes = max(1, min(processos * 2, n // 30 or 1))
    cortes = [round(i * n / partes) for i in range(partes + 1)]
    tarefas = [(receita, cortes[i], cortes[i + 1], str(pasta / f"t{i:02d}.mp4")) for i in range(partes)
               if cortes[i + 1] > cortes[i]]
    if processos == 1 or len(tarefas) == 1:
        _VIDEO = video
        try:
            for i, t in enumerate(tarefas, 1):
                _render_trecho(t)
                if avisar:
                    avisar(i, len(tarefas))
        finally:
            _VIDEO = None
    else:
        metodos = multiprocessing.get_all_start_methods()
        ctx = multiprocessing.get_context("fork" if "fork" in metodos and sys.platform.startswith("linux") else "spawn")
        _VIDEO = video if ctx.get_start_method() == "fork" else None
        try:
            with ctx.Pool(processos) as pool:
                for i, _ in enumerate(pool.imap_unordered(_render_trecho, tarefas), 1):
                    if avisar:
                        avisar(i, len(tarefas))
        finally:
            _VIDEO = None
    lista = pasta / "lista.txt"
    lista.write_text("".join(f"file '{Path(t[3]).name}'\n" for t in tarefas), encoding="utf-8")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy",
                        str(destino)], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroAPI(f"Não consegui juntar os trechos do vídeo:\n{r.stderr[-800:]}")
    shutil.rmtree(pasta, ignore_errors=True)
    return destino


def _medir_volume(arq: Path) -> tuple[float, float]:
    r = subprocess.run(["ffmpeg", "-i", str(arq), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    media = re.search(r"mean_volume: (-?[\d.]+)", r.stderr)
    pico = re.search(r"max_volume: (-?[\d.]+)", r.stderr)
    return (float(media.group(1)) if media else 0.0, float(pico.group(1)) if pico else 0.0)


def _contar_quadros(arq: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(arq)], capture_output=True, text=True)
    try:
        return int(r.stdout.strip().split(",")[0])
    except ValueError:
        return -1


def aparar(palavras: list[dict]) -> tuple[float, list[dict]]:
    """A fala começa logo no primeiro quadro (o gancho já está na tela): (segundos cortados do começo da
    narração, as palavras com os tempos já sem esse silêncio)."""
    corte = max(0.0, palavras[0]["inicio"] - 0.05) if palavras else 0.0
    if corte < 0.02:
        corte = 0.0
    return corte, [{**p, "inicio": round(p["inicio"] - corte, 3), "fim": round(p["fim"] - corte, 3)} for p in palavras]


def produzir_video(roteiro: dict, caminho: Path, cfg: dict, palavras: list[dict], narracao: Path, pasta: Path,
                   poses: dict[str, Path], destino: Path, processos: int | None = None, avisar=None) -> dict:
    """O vídeo completo: quadros, efeitos, mixagem com a narração, capa (o primeiro quadro) e as conferências
    do kit. Devolve {"video", "capa", "duracao", "avisos", "telas"}."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    corte, palavras = aparar(palavras)
    receita = {"roteiro": roteiro, "caminho": Path(caminho), "cfg": cfg, "palavras": palavras, "pasta": pasta,
               "poses": poses}
    video = Video(**receita)
    avisos = []
    mudo = renderizar(video, receita, pasta / "video_mudo.mp4", processos, avisar)
    trilha = video.sons()
    voz = efeitos.igualar_voz(efeitos.ler_audio(narracao, corte))
    medida = efeitos.mixar(voz, trilha.amostras, pasta / "mix.wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mudo), "-i", str(pasta / "mix.wav"), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(destino)], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroAPI(f"Não consegui juntar o vídeo e o som:\n{r.stderr[-800:]}")
    mudo.unlink(missing_ok=True)
    primeiro = video.quadro(0.0).convert("RGB")
    capa = pasta / "capa.png"
    primeiro.save(capa)
    # conferências do kit: quadros, emenda do loop, volume e voz acima dos efeitos
    n = _contar_quadros(destino)
    if n not in (video.n_quadros, -1):
        avisos.append(f"O vídeo saiu com {n} quadros; o esperado era {video.n_quadros}.")
    ultimo = np.asarray(video.quadro((video.n_quadros - 1) / video.fps).convert("RGB")).astype(np.int16)
    emenda = float(np.abs(np.asarray(primeiro).astype(np.int16) - ultimo).mean())
    if emenda >= 3.0:
        avisos.append(f"A emenda do loop ficou visível (diferença {emenda:.1f} entre o último e o primeiro quadro; "
                      "o bom é abaixo de 3).")
    media, pico = _medir_volume(destino)
    if not (-20 <= media <= -14) or pico > -0.5:
        avisos.append(f"Volume fora do alvo: média {media} dB e pico {pico} dB (alvo: média perto de -17 dB, "
                      "pico até -1 dB).")
    dif, seg = medida["voz_sobre_efeitos"]
    if dif < 10:
        avisos.append(f"Os efeitos ficaram altos perto do segundo {seg:.0f}: a voz está só {dif:.1f} dB acima deles "
                      "(o mínimo é 10). Baixe o volume dos sons do módulo nesse trecho.")
    return {"video": destino, "capa": capa, "duracao": video.END, "avisos": avisos, "telas": video.textos_da_tela(),
            "poses": video.linha_poses, "emenda": emenda}


# ---------------------------------------------------------------- validação e prévia
def validar(roteiro: dict, cfg: dict, caminho: Path | None = None, poses: dict[str, Path] | None = None,
            ensaio: bool = False, pasta: Path | None = None) -> tuple[list[str], list[str]]:
    """Confere o campo `tela`, os passos das cenas, as marcas de tempo, os textos que precisam caber e, com
    `ensaio`, carrega o módulo do vídeo e desenha um quadro de cada parte (com tempos estimados)."""
    erros, avisos = [], []
    cenas = roteiro.get("cenas") or []
    tela = roteiro.get("tela")
    if not isinstance(tela, dict):
        return ['O modo animação precisa do campo "tela" no roteiro, com o gancho, os passos, a enquete e o '
                'fim (veja exemplos/roteiro-animacao.json).'], []
    g = tela.get("gancho") or {}
    for campo in ("pilula", "pergunta", "no_final"):
        if not str(g.get(campo, "")).strip():
            erros.append(f'tela.gancho.{campo} está vazio (o texto do gancho que já aparece no primeiro quadro).')
    if g.get("pilula") and tamanho_pilula(str(g["pilula"]), 44) < 30:
        avisos.append("tela.gancho.pilula é comprida: a letra fica pequena. Encurte.")
    if g.get("no_final") and tamanho_pilula(str(g["no_final"]), 40) < 30:
        avisos.append("tela.gancho.no_final é comprida: a letra fica pequena. Encurte.")
    if g.get("pergunta") and tamanho_grande(str(g["pergunta"])) < 80:
        avisos.append("tela.gancho.pergunta é comprida para a letra grande: use 2 ou 3 palavras (ex.: ECONOMIZA MESMO?).")
    passos = tela.get("passos")
    if not isinstance(passos, list) or not PASSOS_MIN <= len(passos) <= PASSOS_MAX:
        erros.append(f"tela.passos deve ter de {PASSOS_MIN} a {PASSOS_MAX} passos (o kit usa 4).")
        passos = passos if isinstance(passos, list) else []
    elif len(passos) != 4:
        avisos.append(f"O vídeo tem {len(passos)} passos; o formato do canal usa 4.")
    for k, p in enumerate(passos, 1):
        if not isinstance(p, dict):
            erros.append(f"tela.passos[{k}] deve ser um objeto com pilula, titulo, descricao e cor.")
            continue
        for campo in ("pilula", "titulo"):
            if not str(p.get(campo, "")).strip():
                erros.append(f"Passo {k}: falta {campo}.")
        if p.get("cor") and p["cor"] not in CORES and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(p["cor"])):
            erros.append(f"Passo {k}: a cor \"{p['cor']}\" não existe. Cores: {', '.join(CORES)} (ou #RRGGBB).")
        if p.get("titulo") and largura_cabecalho(str(p["titulo"])) > 1000:
            erros.append(f"Passo {k}: o título \"{p['titulo']}\" não cabe no cabeçalho. Encurte.")
        erros += _conferir_descricao(p.get("descricao"), f"Passo {k}", avisos)
        s = p.get("selo")
        if s:
            texto = s if isinstance(s, str) else s.get("texto")
            if not str(texto or "").strip():
                erros.append(f"Passo {k}: o selo está sem texto.")
            elif tamanho_selo(str(texto)) <= 30:
                erros.append(f"Passo {k}: o selo \"{texto}\" não cabe. Encurte (até umas 20 letras).")
            if isinstance(s, dict) and s.get("cor") and s["cor"] not in CORES \
                    and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(s["cor"])):
                erros.append(f"Passo {k}: a cor do selo \"{s['cor']}\" não existe.")
        for r in p.get("rotulos") or []:
            texto = r if isinstance(r, str) else (r or {}).get("texto")
            if not str(texto or "").strip():
                erros.append(f"Passo {k}: há um rótulo sem texto.")
            elif fredoka(32, 600).getlength(str(texto)) + 56 > 1000:
                erros.append(f"Passo {k}: o rótulo \"{texto}\" não cabe na tela. Encurte.")
    if passos and len(passos) >= PASSOS_MIN:
        fs_p, xs, ws = layout_pilulas([str(p.get("pilula", "")) for p in passos if isinstance(p, dict)])
        if fs_p < 20:
            erros.append("Os nomes das pílulas dos passos são compridos demais para caber na linha do topo. "
                         "Use uma ou duas palavras curtas em cada (ex.: CONSUMO, MULTA, FREIO, O CERTO).")
    fim = tela.get("fim") or {}
    erros += _conferir_descricao(fim.get("descricao"), "tela.fim", avisos)
    if tela.get("enquete"):
        if tamanho_enquete(str(tela["enquete"])) < 28:
            erros.append("A pergunta da enquete é comprida demais para o cartão. Encurte (até umas 30 letras).")
        if not [c for c in cenas if c.get("enquete")]:
            erros.append('Há enquete na tela, mas nenhuma cena com "enquete": true (a fala da enquete).')
    # os passos das cenas
    vistos = [passo_da_cena(c) for c in cenas]
    if any(p is None for p in vistos):
        erros.append('Toda cena precisa de "passo": 0 no gancho, 1, 2... nos passos e "fim" na última fala.')
    else:
        ordem = [0 if p == 0 else (99 if p == "fim" else p) for p in vistos]
        if not all(isinstance(p, int) and not isinstance(p, bool) for p in ordem):
            erros.append('"passo" deve ser 0, um número de passo ou "fim".')
        elif ordem != sorted(ordem) or ordem[0] != 0 or ordem[-1] != 99:
            erros.append('As cenas devem seguir a ordem: gancho ("passo": 0), passos 1, 2... e por último o fim '
                         '("passo": "fim").')
        else:
            numeros = sorted({p for p in ordem if 0 < p < 99})
            if numeros != list(range(1, len(passos) + 1)):
                erros.append(f"As cenas cobrem os passos {numeros}, mas a tela tem {len(passos)} passos: cada passo "
                             "precisa de pelo menos uma cena.")
            enq = [j for j, c in enumerate(cenas) if c.get("enquete")]
            if enq and (len(enq) > 1 or vistos[enq[0]] != len(passos)):
                erros.append(f"A enquete deve ser uma cena só, no último passo ({len(passos)}).")
    if erros:
        return erros, avisos
    # marcas de tempo e poses, nas palavras da narração (tempos estimados)
    palavras = palavras_estimadas(roteiro)
    try:
        L = Linha(palavras, cenas)
    except ErroAPI as e:
        return [str(e)], avisos
    for k, p in enumerate(passos, 1):
        faixa = L.faixa_passo.get(k)
        s = p.get("selo")
        itens = ([("selo", s.get("quando")), ("selo", s.get("ate"))] if isinstance(s, dict) else [])
        itens += [("rótulo", r.get(campo)) for r in p.get("rotulos") or [] if isinstance(r, dict)
                  for campo in ("quando", "ate")]
        for nome, valor in itens:
            if isinstance(valor, str):
                try:
                    L.achar(valor, faixa)
                except ErroAPI as e:
                    erros.append(f"Passo {k}, {nome}: {e}")
    nomes = list(poses or {})
    for j, c in enumerate(cenas, 1):
        for nome, quando in _entradas_pose(c.get("pose")):
            if nomes and nome not in nomes:
                continue  # roteiro.validar já avisa da pose que não existe
            if quando:
                try:
                    L.achar(quando, L.faixas[j - 1])
                except ErroAPI as e:
                    erros.append(f"Cena {j}, pose {nome}@{quando}: {e}")
    if erros or not ensaio:
        return erros, avisos
    # ensaio: carrega o módulo e desenha um quadro de cada parte do vídeo
    try:
        v = Video(roteiro, caminho, cfg, palavras, pasta or Path("."), poses)
        instantes = [0.0] + [(v.S[k] + v.linha.proximo(k)) / 2 for k in range(1, v.N + 1)]
        instantes += [v.S[k] + 0.05 for k in range(1, v.N + 1)]
        instantes += [v.S["fim"] + 0.6, v.END - 0.05]
        for t in instantes:
            v.quadro(t)
        v.sons()
    except ErroAPI as e:
        erros.append(str(e))
    return erros, avisos


def _conferir_descricao(linhas, onde: str, avisos: list[str]) -> list[str]:
    if not isinstance(linhas, list) or not 1 <= len(linhas) <= 2 or not all(isinstance(x, str) and x.strip()
                                                                              for x in linhas):
        return [f"{onde}: descricao deve ser uma lista com 1 ou 2 linhas de texto."]
    erros = []
    for linha in linhas:
        if linha.count("*") % 2:
            erros.append(f'{onde}: a linha "{linha}" tem um * sem par (o destaque abre e fecha com *).')
            continue
        larg = largura_descricao(linha)
        if larg > LARGURA_DESCRICAO:
            erros.append(f'{onde}: a linha "{linha.replace("*", "")}" não cabe no cartão. Encurte ou passe palavras '
                         "para a outra linha.")
        elif larg > LARGURA_DESCRICAO - 40:
            avisos.append(f'{onde}: a linha "{linha.replace("*", "")}" quase encosta na borda do cartão.')
    return erros


def folha(video: Video, instantes: list[float], destino: Path, colunas: int = 6) -> Path:
    """Uma folha com os quadros dos instantes pedidos, lado a lado (como o sheet.py do kit)."""
    w, h = 270, 480
    linhas = (len(instantes) + colunas - 1) // colunas
    folha_ = Image.new("RGB", (colunas * w + (colunas - 1) * 6, linhas * (h + 26)), "white")
    d = ImageDraw.Draw(folha_)
    for i, t in enumerate(instantes):
        im = video.quadro(t).convert("RGB").resize((w, h), Image.LANCZOS)
        x, y = (i % colunas) * (w + 6), (i // colunas) * (h + 26)
        folha_.paste(im, (x, y + 24))
        d.text((x + 4, y + 4), f"{t:.2f}s", fill="black")
    destino.parent.mkdir(parents=True, exist_ok=True)
    folha_.save(destino)
    return destino


def instantes_da_previa(video: Video) -> list[float]:
    """Os momentos que mais mostram o vídeo: o primeiro quadro, o começo e o meio de cada passo, a enquete e o fim."""
    S = video.S
    ts = [0.0, max(S[1] - 0.6, 0.1)]
    for k in range(1, video.N + 1):
        fim = video.linha.proximo(k)
        ts += [S[k] + 1.0, S[k] + (fim - S[k]) * 0.7]
    if video.enquete:
        ts.append(video.enquete[2] + 0.8)
    ts += [S["fim"] + 0.9, video.END - 0.05]
    return sorted({round(min(max(t, 0.0), video.END - 0.01), 2) for t in ts})


def previa(roteiro: dict, caminho: Path, cfg: dict, poses: dict[str, Path], pasta: Path,
           palavras: list[dict] | None = None, narracao: Path | None = None, video: bool = False,
           instantes: list[float] | None = None) -> dict:
    """Prévia sem registrar nada: uma folha com os quadros principais (sem narração, com os tempos estimados
    das palavras) ou, com a narração e `video`, o vídeo inteiro com os sons. Tudo em `pasta`."""
    pasta = Path(pasta)
    if video:
        if narracao is None or not palavras:
            raise ErroAPI("A prévia em vídeo precisa da narração: python -m studio previa <roteiro> --audio "
                          "<narracao.mp3> --video.")
        return produzir_video(roteiro, caminho, cfg, palavras, narracao, pasta, poses, pasta / "previa.mp4")
    _, palavras = aparar(palavras or palavras_estimadas(roteiro))
    v = Video(roteiro, caminho, cfg, palavras, pasta, poses)
    ts = sorted({round(min(max(t, 0.0), v.END - 0.01), 2) for t in instantes}) if instantes else instantes_da_previa(v)
    return {"folha": folha(v, ts, pasta / "folha.png"), "instantes": ts, "duracao": v.END}
