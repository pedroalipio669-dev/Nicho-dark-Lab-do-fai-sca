"""Desenhos do vídeo "Panela de pressão pode explodir?".

Cenário: a cozinha, com os azulejos, a bancada e os armários. O gancho mostra a panela de pressão no fogão,
de frente, com o pino balançando, o vapor saindo, o "TSSS!" e a interrogação (o fim repete o gancho, para o
loop). Nos passos, a panela em corte, com o feijão, o vapor preso e o medidor de pressão ao lado: 1, as duas
saídas e o pino soltando o excesso (o chiado); 2, um grão entope o pino (na lupa) e a válvula de segurança,
a borrachinha, solta o vapor; 3, as duas entupidas, a pressão no máximo, o fogo desligado, a panela
esfriando e a tampa que não se força; na enquete, o pino novo e o calendário dos 5 anos.
"""

INTERIOR = "#D5DEE8"
FEIJAO = "#6B2A1E"
BORRACHA = "#E8413A"
VAPOR_RGB, VAPOR_OUT = (255, 255, 255), (120, 131, 150)
BOLHA_RGB = rgb("#F8C892")
XIS, PERGUNTA = ICONE["x"], ICONE["pergunta"]
_DEFS = ('<linearGradient id="metal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F2F5F8"/>'
         '<stop offset="0.45" stop-color="#CBD4DE"/><stop offset="1" stop-color="#94A1B0"/></linearGradient>'
         '<linearGradient id="caldo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9A160"/>'
         '<stop offset="1" stop-color="#B8662C"/></linearGradient>')

# ---------------------------------------------------------------- fundo: a cozinha
_azulejos = ("".join(f'<path d="M 0 {y} L 1080 {y}" stroke="#EBD9B8" stroke-width="4"/>' for y in range(912, 1290, 92))
             + "".join(f'<path d="M {x} 820 L {x} 1290" stroke="#EBD9B8" stroke-width="4"/>'
                       for x in range(26, 1080, 92)))
_portas = "".join(f'<rect x="{x}" y="1372" width="500" height="580" rx="18" fill="#EEDABB" stroke="#CFB48B" '
                  f'stroke-width="6"/><rect x="{kx}" y="1414" width="12" height="54" rx="6" fill="#9C8160"/>'
                  for x, kx in ((24, 490), (556, 578)))
FUNDO = tela_svg(
    '<rect width="1080" height="1300" fill="#FFF7E9"/>'
    '<rect x="0" y="820" width="1080" height="470" fill="#FCEFD6"/>' + _azulejos
    + '<path d="M 0 820 L 1080 820" stroke="#E6CFA6" stroke-width="8"/>'
    '<rect x="0" y="1290" width="1080" height="46" fill="#B7C3CF"/>'
    f'<path d="M 0 1290 L 1080 1290" stroke="{OUT}" stroke-width="6"/>'
    '<path d="M 0 1336 L 1080 1336" stroke="#8E9BA8" stroke-width="6"/>'
    '<rect x="0" y="1339" width="1080" height="581" fill="#F2E0C2"/>' + _portas)

# ---------------------------------------------------------------- o fogão (por cima do véu dos passos)
FOGAO = png(tela_svg(
    f'<rect x="150" y="1194" width="780" height="22" rx="6" fill="#3A3F4A" stroke="{OUT}" stroke-width="6"/>'
    f'<rect x="168" y="1214" width="744" height="78" fill="#F5F7FA" stroke="{OUT}" stroke-width="6"/>'
    '<rect x="196" y="1230" width="560" height="10" rx="5" fill="#DDE3EA"/>'
    + "".join(f'<circle cx="{x}" cy="1262" r="17" fill="#C9D2DC" stroke="{OUT}" stroke-width="5"/>'
              for x in (240, 330, 420))
    + f'<ellipse cx="540" cy="1188" rx="112" ry="12" fill="#2B2F37" stroke="{OUT}" stroke-width="5"/>'
    '<path d="M 258 1150 L 822 1150" stroke="#2B2F37" stroke-width="12" stroke-linecap="round"/>'
    + "".join(f'<path d="M {x} 1150 L {x} 1196" stroke="#2B2F37" stroke-width="11" stroke-linecap="round"/>'
              for x in (272, 404, 676, 808))))
_botao = (f'<circle cx="40" cy="40" r="22" fill="#3A3F4A" stroke="{OUT}" stroke-width="6"/>'
          '<rect x="35" y="14" width="10" height="26" rx="4" fill="#FFD84A"/>')
BOTAO = png(svg(80, 80, _botao))
BOTAO_POS = (852, 1260)


def chamas(q, t, forca=1.0):
    """As chamas azuis entre a boca e o fundo da panela."""
    if forca <= 0.02:
        return
    with sobre(q) as d:
        for k, x in enumerate(range(452, 640, 26)):
            h = forca * (22 + 7 * math.sin(t * 17 + k * 1.9))
            for larg, cor, enc in ((11, (61, 139, 255), 0), (6, (170, 214, 255), 6)):
                pts = [(x - larg, 1184), (x - larg * 0.4, 1184 - (h - enc) * 0.6), (x, 1184 - h + enc),
                       (x + larg * 0.4, 1184 - (h - enc) * 0.6), (x + larg, 1184)]
                d.polygon(pts, fill=cor + (int(255 * min(1.0, forca * 1.4)),))


# ---------------------------------------------------------------- a panela
CORPO = "M 290 872 L 790 872 L 790 1104 Q 790 1150 744 1150 L 336 1150 Q 290 1150 290 1104 Z"
DENTRO = "M 306 884 L 774 884 L 774 1100 Q 774 1134 740 1134 L 340 1134 Q 306 1134 306 1100 Z"
TAMPA = "M 276 876 Q 540 800 804 876 Z"
TAMPA_DENTRO = "M 292 880 Q 540 816 788 880 Z"
_cabos = (f'<rect x="92" y="880" width="206" height="30" rx="15" fill="#2B2F37" stroke="{OUT}" stroke-width="6"/>'
          f'<rect x="100" y="846" width="196" height="28" rx="14" fill="#2B2F37" stroke="{OUT}" stroke-width="6"/>'
          f'<rect x="780" y="886" width="74" height="26" rx="13" fill="#2B2F37" stroke="{OUT}" stroke-width="6"/>')
_tubo = f'<rect x="531" y="816" width="18" height="26" rx="3" fill="#8F9BAA" stroke="{OUT}" stroke-width="5"/>'
_frente = (
    _cabos
    + f'<path d="{CORPO}" fill="url(#metal)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    '<path d="M 322 912 L 322 1110" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round" opacity="0.55"/>'
    '<path d="M 296 904 L 784 904" stroke="#8F9BAA" stroke-width="5"/>'
    + f'<path d="{TAMPA}" fill="url(#metal)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    f'<rect x="268" y="866" width="544" height="18" rx="9" fill="#A9B4C1" stroke="{OUT}" stroke-width="6"/>'
    '<path d="M 330 858 Q 420 830 500 824" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" fill="none" '
    'opacity="0.7"/>' + _tubo)
PANELA_FRENTE = png(tela_svg(_frente, _DEFS))

_rr = random.Random(11)
_graos = "".join(
    f'<g transform="rotate({_rr.uniform(-60, 60):.0f} {x:.0f} {y:.0f})"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="14" ry="9" '
    f'fill="{FEIJAO}" stroke="#3E140C" stroke-width="3"/><ellipse cx="{x - 4:.0f}" cy="{y - 3:.0f}" rx="4" ry="2" '
    'fill="#A65B47"/></g>'
    for x, y in ((_rr.uniform(326, 754), _rr.uniform(1020, 1124)) for _ in range(34)))
_corte = (
    _cabos
    + f'<path d="{CORPO}" fill="url(#metal)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    f'<path d="{DENTRO}" fill="{INTERIOR}"/>'
    f'<g clip-path="url(#dentro)"><rect x="300" y="1004" width="480" height="140" fill="url(#caldo)"/>{_graos}</g>'
    '<path d="M 306 1004 L 774 1004" stroke="#F6BE86" stroke-width="7"/>'
    f'<path d="{TAMPA}" fill="url(#metal)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    f'<path d="{TAMPA_DENTRO}" fill="{INTERIOR}"/>'
    f'<rect x="290" y="876" width="500" height="12" fill="{INTERIOR}"/>'
    f'<rect x="268" y="866" width="40" height="24" rx="6" fill="#A9B4C1" stroke="{OUT}" stroke-width="6"/>'
    f'<rect x="772" y="866" width="40" height="24" rx="6" fill="#A9B4C1" stroke="{OUT}" stroke-width="6"/>'
    f'<path d="M 306 884 L 306 1100 M 774 884 L 774 1100" stroke="#B5C0CC" stroke-width="4"/>' + _tubo
    + '<rect x="537" y="828" width="6" height="22" fill="#4A5160"/>')
PANELA_CORTE = png(tela_svg(_corte, _DEFS + f'<clipPath id="dentro"><path d="{DENTRO}"/></clipPath>'))

# o pino: o centro da imagem é a base, para ele balançar em volta dela
PINO = png(svg(80, 120,
               f'<rect x="16" y="50" width="48" height="10" rx="4" fill="#8F9BAA" stroke="{OUT}" stroke-width="4"/>'
               f'<rect x="21" y="26" width="38" height="28" rx="7" fill="#4A5160" stroke="{OUT}" stroke-width="5"/>'
               f'<circle cx="40" cy="20" r="11" fill="#4A5160" stroke="{OUT}" stroke-width="5"/>'
               '<path d="M 29 32 L 29 48" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" opacity="0.5"/>'))
PINO_POS = (540, 820)
# a borrachinha: o centro da imagem é a base, no furo da tampa
BORRACHINHA = png(svg(60, 60,
                      f'<rect x="23" y="18" width="14" height="14" rx="3" fill="{BORRACHA}" stroke="{OUT}" '
                      'stroke-width="4"/>'
                      f'<ellipse cx="30" cy="16" rx="19" ry="8" fill="{BORRACHA}" stroke="{OUT}" stroke-width="4"/>'
                      '<ellipse cx="24" cy="13" rx="6" ry="2.5" fill="#FF9C94"/>'))
BORRACHA_POS, BORRACHA_ROT = (668, 846), -7.9


def pino(q, x, y, rot=0.0, sobe=0.0):
    colar(q, PINO, x + sobe * math.sin(math.radians(rot)), y - sobe, rot=rot)


def borrachinha(q, x, y, sai=0.0, alfa=1.0):
    """A válvula de segurança; com `sai` de 0 a 1, ela é empurrada para fora pelo vapor."""
    dx, dy = 2.2 * sai, -16 * sai
    colar(q, BORRACHINHA, x + dx, y + dy, rot=BORRACHA_ROT - 10 * sai, alfa=alfa)


def fumaca(q, x, y, t, forca=1.0, n=7, vel=0.7, altura=200, dx=0.0, r0=10, r1=30, semente=0.0, y_min=0):
    """Nuvenzinhas de vapor saindo de (x, y) e subindo, crescendo e sumindo."""
    if forca <= 0.02:
        return
    with sobre(q) as d:
        for k in range(n):
            ph = (t * vel + k / n + semente) % 1.0
            px = x + dx * ph + 12 * math.sin(ph * 6 + k * 1.7)
            py = y - altura * ph
            if py < y_min:
                continue
            r = lerp(r0, r1, ph)
            a = int(255 * forca * min(1.0, ph * 7) * (1 - ph) ** 0.8)
            d.ellipse([px - r, py - r, px + r, py + r], fill=VAPOR_RGB + (a,), outline=VAPOR_OUT + (a,), width=3)


_rp = random.Random(5)
_PART = [(_rp.uniform(330, 750), _rp.uniform(884, 990), _rp.uniform(0, 6.28), _rp.uniform(0.7, 1.3)) for _ in range(22)]


def vapor_preso(q, t, p, dx=0.0, alfa=1.0):
    """As bolinhas de vapor dentro da panela: mais e mais rápidas com mais pressão."""
    n = int(8 + 14 * clamp(p))
    a = int(235 * alfa * clamp(p / 0.25))
    if a <= 4:
        return
    sp = 0.5 + 2.2 * p
    with sobre(q) as d:
        for bx, by, fi, w in _PART[:n]:
            x = clamp(bx + 26 * math.sin(t * sp * w + fi), 326, 754) + dx
            y = clamp(by + 14 * math.cos(t * sp * 1.3 * w + fi * 2), 878, 992)
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=VAPOR_RGB + (a,), outline=VAPOR_OUT + (a,), width=3)


def bolhas(q, t, forca=1.0, dx=0.0):
    """Bolhas subindo no caldo, enquanto o fogo está ligado."""
    if forca <= 0.02:
        return
    with sobre(q) as d:
        for k in range(9):
            ph = (t * 0.9 + k / 9) % 1.0
            x = 340 + (k * 97) % 400 + 6 * math.sin(t * 4 + k) + dx
            y = lerp(1124, 1010, ph)
            r = 4 + 3 * ph
            d.ellipse([x - r, y - r, x + r, y + r], fill=BOLHA_RGB + (int(220 * forca),))


# ---------------------------------------------------------------- o medidor de pressão
def _arco(p0, p1, r=78, cx=120, cy=120):
    a0, a1 = math.radians(225 - 270 * p0), math.radians(225 - 270 * p1)
    return (f"M {cx + r * math.cos(a0):.1f} {cy - r * math.sin(a0):.1f} A {r} {r} 0 0 1 "
            f"{cx + r * math.cos(a1):.1f} {cy - r * math.sin(a1):.1f}")


_marcas = "".join(
    f'<path d="M {120 + 56 * math.cos(math.radians(225 - 27 * k)):.1f} {120 - 56 * math.sin(math.radians(225 - 27 * k)):.1f} '
    f'L {120 + 64 * math.cos(math.radians(225 - 27 * k)):.1f} {120 - 64 * math.sin(math.radians(225 - 27 * k)):.1f}" '
    f'stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>' for k in range(11))
MANOMETRO = png(svg(240, 290,
                    f'<circle cx="127" cy="128" r="104" fill="{OUT}" opacity="0.35"/>'
                    f'<circle cx="120" cy="120" r="104" fill="#FFFFFF" stroke="{OUT}" stroke-width="9"/>'
                    f'<path d="{_arco(0, 0.6)}" fill="none" stroke="{VERDE}" stroke-width="20"/>'
                    f'<path d="{_arco(0.6, 0.8)}" fill="none" stroke="{AMARELO}" stroke-width="20"/>'
                    f'<path d="{_arco(0.8, 1.0)}" fill="none" stroke="{VERMELHO}" stroke-width="20"/>' + _marcas
                    + f'<rect x="40" y="238" width="160" height="44" rx="22" fill="{OUT}"/>'
                    '<text x="120" y="270" font-family="Luckiest Guy" font-size="28" fill="#FFFFFF" '
                    'text-anchor="middle">PRESSÃO</text>'))
MANO = (190, 704)                       # o centro do mostrador na tela


def medidor(q, t, p, escala=1.0, alfa=1.0, treme=0.0):
    if escala <= 0.01 or alfa <= 0.01:
        return
    colar(q, MANOMETRO, MANO[0], MANO[1] + 25 * escala, escala=escala, alfa=alfa)
    if escala < 0.6:
        return
    th = math.radians(225 - 270 * clamp(p) + treme * 4 * math.sin(t * 60))
    gx, gy = MANO
    ponta = (gx + 70 * escala * math.cos(th), gy - 70 * escala * math.sin(th))
    rabo = (gx - 14 * escala * math.cos(th), gy + 14 * escala * math.sin(th))
    a = int(255 * alfa)
    with sobre(q) as d:
        d.line([rabo, ponta], fill=OUTC + (a,), width=15)
        d.line([rabo, ponta], fill=rgb(VERMELHO) + (a,), width=8)
        d.ellipse([gx - 13, gy - 13, gx + 13, gy + 13], fill=OUTC + (a,))
        d.ellipse([gx - 7, gy - 7, gx + 7, gy + 7], fill=(140, 150, 165, a))


# ---------------------------------------------------------------- peças soltas
def _nuvem_svg(texto, cor):
    bolas = ((70, 110, 52), (130, 78, 62), (200, 84, 58), (250, 118, 46), (160, 132, 56), (96, 140, 40))
    return (''.join(f'<circle cx="{x}" cy="{y}" r="{r + 7}" fill="{OUT}"/>' for x, y, r in bolas)
            + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"/>' for x, y, r in bolas)
            + f'<text x="160" y="132" font-family="Luckiest Guy" font-size="62" fill="{cor}" text-anchor="middle" '
              f'stroke="{OUT}" stroke-width="3">{esc(texto)}</text>')


TSSS = png(svg(320, 200, _nuvem_svg("TSSS!", AZUL)))
TSSS_MUDO = png(svg(320, 200, _nuvem_svg("TSSS!", "#AAB3BF")))
MARCA = {k: png(svg(64, 64, f'<circle cx="32" cy="32" r="26" fill="{VERDE}" stroke="{OUT}" stroke-width="6"/>'
                            f'<text x="32" y="44" font-family="Luckiest Guy" font-size="34" fill="#FFFFFF" '
                            f'text-anchor="middle">{k}</text>')) for k in ("1", "2")}
GRAO = png(svg(40, 30, f'<ellipse cx="20" cy="15" rx="14" ry="9" fill="{FEIJAO}" stroke="#3E140C" stroke-width="3"/>'
                       '<ellipse cx="16" cy="12" rx="4" ry="2" fill="#A65B47"/>'))
PERIGO = png(svg(150, 136, f'<path d="M 75 12 L 140 124 L 10 124 Z" fill="{AMARELO}" stroke="{OUT}" stroke-width="9" '
                           'stroke-linejoin="round"/>'
                           f'<text x="75" y="112" font-family="Luckiest Guy" font-size="74" fill="{OUT}" '
                           'text-anchor="middle">!</text>'))
GIRO = png(svg(140, 140,
               f'<path d="M 108 62 A 40 40 0 1 1 82 30" fill="none" stroke="{OUT}" stroke-width="22" stroke-linecap="round"/>'
               f'<path d="M 108 62 A 40 40 0 1 1 82 30" fill="none" stroke="{LARANJA}" stroke-width="11" '
               'stroke-linecap="round"/>'
               f'<path d="M 72 12 L 104 30 L 74 50 Z" fill="{LARANJA}" stroke="{OUT}" stroke-width="5" '
               'stroke-linejoin="round"/>'))
CALENDARIO = png(svg(250, 170,
                     f'<rect x="26" y="34" width="210" height="128" rx="16" fill="{OUT}"/>'
                     f'<rect x="18" y="26" width="210" height="128" rx="16" fill="#FFFFFF" stroke="{OUT}" '
                     'stroke-width="7"/>'
                     f'<path d="M 18 42 Q 18 26 34 26 L 212 26 Q 228 26 228 42 L 228 62 L 18 62 Z" fill="{VERMELHO}" '
                     f'stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
                     f'<rect x="60" y="12" width="12" height="28" rx="6" fill="#5E6B82" stroke="{OUT}" stroke-width="4"/>'
                     f'<rect x="174" y="12" width="12" height="28" rx="6" fill="#5E6B82" stroke="{OUT}" stroke-width="4"/>'
                     f'<text x="123" y="130" font-family="Luckiest Guy" font-size="50" fill="{OUT}" '
                     'text-anchor="middle">5 ANOS</text>'))

# a lupa no pino entupido: a tampa em corte, o tubinho, o grão preso e o vapor empurrando
_lupa = (f'<clipPath id="lupa"><circle cx="120" cy="120" r="108"/></clipPath>'
         f'<circle cx="120" cy="120" r="110" fill="{INTERIOR}"/>'
         '<g clip-path="url(#lupa)">'
         '<path d="M 0 118 Q 120 96 240 118 L 240 150 Q 120 128 0 150 Z" fill="#B8C2CE" stroke="#1E1B2E" '
         'stroke-width="6"/>'
         f'<rect x="104" y="58" width="32" height="76" fill="#8F9BAA" stroke="{OUT}" stroke-width="6"/>'
         '<rect x="113" y="58" width="14" height="76" fill="#3A404B"/>'
         f'<rect x="78" y="20" width="84" height="44" rx="10" fill="#4A5160" stroke="{OUT}" stroke-width="6"/>'
         f'<ellipse cx="120" cy="142" rx="30" ry="18" fill="{FEIJAO}" stroke="#3E140C" stroke-width="5"/>'
         '<ellipse cx="111" cy="136" rx="9" ry="4" fill="#A65B47"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#FFFFFF" stroke="#929CAC" stroke-width="4"/>'
                   for x, y in ((70, 196), (122, 206), (172, 192), (96, 176), (150, 178)))
         + f'<path d="M 46 214 L 46 180 M 36 192 L 46 178 L 56 192" stroke="{AZUL}" stroke-width="7" fill="none" '
           'stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="M 196 214 L 196 180 M 186 192 L 196 178 L 206 192" stroke="{AZUL}" stroke-width="7" fill="none" '
         'stroke-linecap="round" stroke-linejoin="round"/></g>'
         f'<circle cx="120" cy="120" r="110" fill="none" stroke="{OUT}" stroke-width="12"/>'
         '<circle cx="120" cy="120" r="101" fill="none" stroke="#FFFFFF" stroke-width="5" opacity="0.8"/>')
LUPA = png(svg(240, 240, _lupa))
LUPA_POS = (880, 700)


# ---------------------------------------------------------------- gancho: a panela chiando no fogão
def gancho(q, t, c):
    te = T("explodir")
    dx = 9 * math.sin((t - te) * 40) * math.exp(-(t - te) * 4) if t >= te else 0.0
    q.alpha_composite(FOGAO)
    chamas(q, t)
    colar(q, PANELA_FRENTE, 540 + dx, 960)
    borrachinha(q, BORRACHA_POS[0] + dx, BORRACHA_POS[1])
    pino(q, PINO_POS[0] + dx, PINO_POS[1], rot=11 * math.sin(t * 15), sobe=4 * abs(math.sin(t * 15)))
    fumaca(q, PINO_POS[0] + dx, PINO_POS[1] - 30, t, forca=1.0, n=8, vel=0.75, altura=190, dx=40, y_min=600)
    colar(q, TSSS, 812, 700, escala=0.78 + 0.04 * math.sin(t * 9), rot=-7)
    colar(q, PERGUNTA, 236, 700, escala=0.95 + 0.06 * math.sin(t * 5), rot=-10)
    colar(q, BOTAO, *BOTAO_POS, rot=90)


# ---------------------------------------------------------------- 1. a primeira saída: o pino
def _p1(t, c):
    tpa, ts = c.t("passa"), c.t("solta")
    if t < ts:
        return lerp(0.34, 0.84, ease_in_out(clamp((t - c.ini) / max(tpa + 0.4 - c.ini, 0.5))))
    return lerp(0.84, 0.70, ease_out_cubic(clamp((t - ts) / 0.6))) + 0.025 * math.sin((t - ts) * 9)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    td, ts, tch = c.t("duas"), c.t("solta"), c.t("chiado")
    p = _p1(t, c)
    q.alpha_composite(FOGAO)
    colar(q, BOTAO, *BOTAO_POS, rot=90)
    chamas(q, t)
    q.alpha_composite(PANELA_CORTE)
    bolhas(q, t)
    vapor_preso(q, t, p)
    borrachinha(q, *BORRACHA_POS)
    if t >= ts:
        k = clamp((t - ts) / 0.2)
        pino(q, *PINO_POS, rot=9 * k * math.sin((t - ts) * 15), sobe=5 * k * abs(math.sin((t - ts) * 15)))
        fumaca(q, PINO_POS[0], PINO_POS[1] - 30, t, forca=k, n=8, vel=0.8, altura=180, dx=30, y_min=560)
    else:
        pino(q, *PINO_POS)
    medidor(q, t, p, escala=pop(t, c.ini + 0.1, 0.3, 2.0))
    if t >= td - 0.05:
        colar(q, MARCA["1"], 486, 786, escala=pop(t, td - 0.05, 0.3, 2.4) * (1 + 0.12 * math.sin(t * 7)))
        colar(q, MARCA["2"], 716, 800, escala=pop(t, td + 0.15, 0.3, 2.4))
    if t >= tch - 0.1:
        colar(q, TSSS, 740, 690, escala=0.62 * pop(t, tch - 0.1, 0.3, 2.2), rot=-6)


# ---------------------------------------------------------------- 2. a segunda saída: a borrachinha
def _p2(t, c):
    ten, tab = c.t("entupir"), c.t("abre")
    if t < ten:
        return 0.70 + 0.025 * math.sin(t * 9)
    if t < tab:
        return lerp(0.70, 0.96, ease_in_out(clamp((t - ten) / max(tab - ten, 0.4))))
    return lerp(0.96, 0.62, ease_out_cubic(clamp((t - tab) / 0.8))) + 0.02 * math.sin(t * 8)


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tco, ten, tab = c.t("comida"), c.t("entupir"), c.t("abre")
    p = _p2(t, c)
    q.alpha_composite(FOGAO)
    colar(q, BOTAO, *BOTAO_POS, rot=90)
    chamas(q, t)
    q.alpha_composite(PANELA_CORTE)
    bolhas(q, t)
    vapor_preso(q, t, p)
    # o grão sobe do caldo e entope o tubinho do pino
    if t >= tco - 0.1:
        u = ease_in_out(clamp((t - tco + 0.1) / 0.6))
        x = lerp(500, PINO_POS[0], u) - 30 * math.sin(math.pi * u)
        y = lerp(1006, 856, u)
        colar(q, GRAO, x, y, rot=u * 300)
    # o pino solta vapor até entupir; a borrachinha sai quando a pressão sobe
    entope = clamp((t - ten) / 0.25) if t >= ten else 0.0
    k = 1 - entope
    pino(q, *PINO_POS, rot=9 * k * math.sin(t * 15), sobe=5 * k * abs(math.sin(t * 15)))
    fumaca(q, PINO_POS[0], PINO_POS[1] - 30, t, forca=k, n=8, vel=0.8, altura=180, dx=30, y_min=560)
    sai = ease_out_back(clamp((t - tab) / 0.35)) if t >= tab else 0.0
    borrachinha(q, *BORRACHA_POS, sai=sai)
    if t >= tab:
        fumaca(q, BORRACHA_POS[0] + 4, BORRACHA_POS[1] - 24, t, forca=clamp((t - tab) / 0.2), n=9, vel=1.1,
               altura=200, dx=50, r0=9, r1=34, semente=0.3, y_min=560)
    if t >= ten:
        colar(q, XIS, 590, 784, escala=0.42 * pop(t, ten, 0.3, 2.4))
        with sobre(q) as d:
            a = int(220 * popout(t, ten, tab + 0.2, 0.25))
            d.line([(LUPA_POS[0] - 108, LUPA_POS[1] + 40), (PINO_POS[0] + 24, PINO_POS[1] - 6)],
                   fill=OUTC + (a,), width=5)
        colar(q, LUPA, *LUPA_POS, escala=0.95 * popout(t, ten, tab + 0.2, 0.25))
    medidor(q, t, p, treme=clamp((p - 0.9) / 0.06))


# ---------------------------------------------------------------- 3. quando é perigo
def _p3(t, c):
    tdu, tex, tde, tes = c.t("duas"), c.t("explodir"), c.t("desligue"), c.t("esfriar")
    if t < tdu:
        return 0.62
    if t < tde:
        return lerp(0.62, 1.0, ease_in_out(clamp((t - tdu) / max(tex - tdu + 0.3, 0.4))))
    if t < tes:
        return 1.0 - 0.06 * clamp((t - tde) / 0.6)
    return lerp(0.94, 0.04, ease_in_out(clamp((t - tes) / 2.2)))


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tdu, tex, tsi, tch, tde, tes, tfo = (c.t("duas"), c.t("explodir"), c.t("sinal"), c.t("chiar"),
                                          c.t("desligue"), c.t("esfriar"), c.t("force"))
    t_enq, tci = c.t("esse") - 0.25, c.t("cinco")
    sai = 1 - clamp((t - t_enq) / 0.3)            # na enquete, a panela sai de cena
    p = _p3(t, c)
    fogo = 1 - clamp((t - tde) / 0.5) if t >= tde else 1.0
    perigo = clamp((t - tex + 0.3) / 0.3) * (1 - clamp((t - tde) / 0.4)) if t >= tex - 0.3 else 0.0
    dx = 5 * perigo * math.sin(t * 55)
    if sai > 0.01:
        cena = FOGAO.copy()
        colar(cena, BOTAO, *BOTAO_POS, rot=90 * (1 - ease_out_back(clamp((t - tde) / 0.3))) if t >= tde else 90)
        chamas(cena, t, fogo)
        colar(cena, PANELA_CORTE, 540 + dx, 960)
        bolhas(cena, t, fogo, dx)
        vapor_preso(cena, t, p, dx)
        pino(cena, PINO_POS[0] + dx, PINO_POS[1])
        entupiu = t >= tdu
        borrachinha(cena, BORRACHA_POS[0] + dx, BORRACHA_POS[1], sai=0.0 if entupiu else 1.0)
        if not entupiu:
            fumaca(cena, BORRACHA_POS[0] + 4, BORRACHA_POS[1] - 24, t, forca=0.6, n=9, vel=1.1, altura=200, dx=50,
                   r0=9, r1=34, semente=0.3, y_min=560)
        colar(cena, XIS, 590 + dx, 784, escala=0.42)
        if entupiu:
            colar(cena, XIS, 712 + dx, 812, escala=0.42 * pop(t, tdu, 0.3, 2.4))
        if perigo > 0.01:
            with sobre(cena) as d:
                a = int(255 * perigo * (0.55 + 0.45 * math.sin(t * 12)))
                d.rounded_rectangle([262 + dx, 790, 818 + dx, 1162], 48, outline=rgb(VERMELHO) + (a,), width=12)
        medidor(cena, t, p, treme=perigo, alfa=1 - clamp((t - tfo + 0.3) / 0.3))
        if t >= tex - 0.1 and t < tch + 0.2:
            colar(cena, PERIGO, 860, 690, escala=0.8 * popout(t, tex - 0.1, tch, 0.2) * (1 + 0.08 * math.sin(t * 12)))
        if t >= tch - 0.05:
            colar(cena, TSSS_MUDO, 860, 690, escala=0.62 * popout(t, tch - 0.05, tde + 0.4, 0.2), rot=-6)
            colar(cena, XIS, 930, 650, escala=0.42 * popout(t, tch + 0.1, tde + 0.4, 0.2))
        if t >= tfo - 0.1:
            colar(cena, GIRO, 196, 760, escala=pop(t, tfo - 0.1, 0.3, 2.2), rot=8 * math.sin(t * 6))
            colar(cena, XIS, 244, 720, escala=0.55 * pop(t, tfo + 0.1, 0.3, 2.4))
        q.alpha_composite(cena if sai > 0.99 else com_alfa(cena, sai))
    # na enquete: o pino novo e o calendário dos 5 anos, em cima do cartão
    if t >= tci - 0.1:
        e = pop(t, tci - 0.1, 0.3, 2.2)
        colar(q, PINO, 404, 646, escala=1.7 * e, rot=-8)
        colar(q, CALENDARIO, 600, 618, escala=0.95 * pop(t, tci + 0.05, 0.3, 2.2), rot=4)


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3 = PASSO[1], PASSO[2], PASSO[3]
    por(hiss(2.2, 0.016), 0.05)                     # a panela chiando no gancho
    for k in range(8):
        por(tick(0.018), 0.15 + 0.3 * k)
    por(hiss(1.0, 0.014), S["fim"] + 0.1)
    # 1. as duas saídas e o pino soltando o vapor
    por(blip(500, 900, 0.1, 0.04), p1.t("duas"))
    por(blip(600, 1000, 0.1, 0.035), p1.t("duas") + 0.2)
    por(hiss(0.8, 0.02), p1.t("solta"))
    por(hiss(0.9, 0.022), p1.t("chiado"))
    # 2. o grão entope o pino e a borrachinha abre
    por(plop(0.05), p2.t("comida"))
    por(clang(0.04), p2.t("entupir"))
    por(buzzer(0.25, 0.03), p2.t("entupir") + 0.15)
    por(plop(0.06, 900, 300, 0.14), p2.t("abre"))
    por(hiss(1.1, 0.024), p2.t("abre") + 0.05)
    # 3. as duas entupidas, o fogo desligado e a panela esfriando
    por(buzzer(0.3, 0.03), p3.t("entupirem"))
    por(rumble(1.4, 0.03), p3.t("explodir") - 0.2)
    por(click(0.07), p3.t("desligue"))
    por(power_down(0.6, 0.03), p3.t("desligue") + 0.05)
    por(shimmer(0.8, 0.03), p3.t("esfriar"))
    por(buzzer(0.2, 0.025), p3.t("force"))
    por(ding2(0.045), p3.t("cinco"))
