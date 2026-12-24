"""Desenhos do vídeo "Completar o tanque até a boca estraga o carro?".

Cenário: o posto de combustível de dia, com a cobertura, as colunas e o piso de concreto. O gancho mostra a
traseira do carro com o bico na boca do tanque, o "CLIC!" e o combustível escorrendo pela lataria (o fim
repete o gancho, para o loop). Passos: 1, o tanque em corte enchendo até o combustível cobrir o furinho do
bico (na lupa), o CLIC!, o espaço livre no alto e o vapor saindo pelo respiro até o cânister; 2, o cânister em
corte, com o carvão, o líquido que chega pelo cano e encharca o carvão, e o que isso custa; 3, o sol
esquentando o tanque cheio até a boca, o combustível vazando para a jarra de 1,1 litro e, na enquete, o bico
com o certo.
"""

COMB = "#FFB31F"                       # o combustível
COMB_RGB, COMB_C_RGB, COMB_E_RGB = rgb(COMB), rgb("#FFE08A"), rgb("#E58A00")
VIDRO = "#EEF3F8"                      # o lado de dentro do tanque, vazio
VERDE_C, VERMELHO_C, BRANCO = rgb(VERDE), rgb(VERMELHO), (255, 255, 255)
CERTO, XIS, PERGUNTA, TERMOMETRO = ICONE["certo"], ICONE["x"], ICONE["pergunta"], ICONE["termometro"]
_GRAD = ('<linearGradient id="cb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFC84A"/>'
         '<stop offset="1" stop-color="#F29400"/></linearGradient>')

# ---------------------------------------------------------------- fundo: o posto de dia
_lampadas = "".join(f'<rect x="{x}" y="88" width="130" height="16" rx="8" fill="#FFF7DA" stroke="#E2D8BC" '
                    'stroke-width="3"/>' for x in (90, 340, 610, 860))
_arvores = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#A3D9AA"/>'
                   for x, y, r in ((200, 1196, 60), (262, 1212, 44), (800, 1190, 66), (872, 1208, 46)))
FUNDO = tela_svg(
    '<rect width="1080" height="1300" fill="url(#ceu)"/>'
    '<path d="M 0 1218 Q 170 1150 340 1202 Q 540 1140 720 1196 Q 900 1150 1080 1202 L 1080 1300 L 0 1300 Z" '
    'fill="#C6E9CA"/>' + _arvores
    + '<rect x="0" y="1290" width="1080" height="630" fill="#D8D3CA"/>'
    f'<path d="M 0 1292 L 1080 1292" stroke="{OUT}" stroke-width="6"/>'
    '<path d="M 0 1404 L 1080 1404" stroke="#F2C94C" stroke-width="14"/>'
    '<path d="M 0 1570 L 1080 1570 M 0 1750 L 1080 1750" stroke="#C9C3B8" stroke-width="5"/>'
    '<rect x="26" y="150" width="76" height="1142" fill="#E8ECF1"/>'
    '<rect x="978" y="150" width="76" height="1142" fill="#E8ECF1"/>'
    '<path d="M 26 150 L 26 1292 M 102 150 L 102 1292 M 978 150 L 978 1292 M 1054 150 L 1054 1292" '
    'stroke="#C8D0DA" stroke-width="6"/>'
    '<rect x="0" y="0" width="1080" height="150" fill="#FFFFFF"/>'
    f'<rect x="0" y="112" width="1080" height="38" fill="{LARANJA}"/>'
    f'<path d="M 0 150 L 1080 150" stroke="{OUT}" stroke-width="8"/>' + _lampadas,
    '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FD0FF"/>'
    '<stop offset="1" stop-color="#E6F6FF"/></linearGradient>')


# ---------------------------------------------------------------- o bico da bomba (SVG)
def _bico(tx, ty, ang, esc, mangueira=True, furo=True):
    """O bico com a ponta em (tx, ty). O bico aponta para dentro do tanque e `ang` (graus, como no SVG) gira
    o corpo em volta da ponta; com ângulo negativo, o corpo fica para cima e para a direita."""
    m = ""
    if mangueira:
        cam = "M 362 14 C 430 22 470 70 505 120 S 580 230 720 290"
        m = (f'<path d="{cam}" fill="none" stroke="{OUT}" stroke-width="40" stroke-linecap="round"/>'
             f'<path d="{cam}" fill="none" stroke="#2B303A" stroke-width="26" stroke-linecap="round"/>'
             f'<path d="{cam}" fill="none" stroke="#4A5160" stroke-width="6" stroke-linecap="round" '
             'transform="translate(-4 -6)"/>')
    guarda = "M 200 76 Q 212 150 288 146 L 344 140 Q 368 136 364 108 L 362 72"
    corpo = (
        f'<path d="M 0 -12 L 150 -17 L 150 17 L 0 12 Q -7 0 0 -12 Z" fill="#C9D2DC" stroke="{OUT}" '
        'stroke-width="7" stroke-linejoin="round"/>'
        '<path d="M 8 -6 L 144 -10" stroke="#FFFFFF" stroke-width="5" opacity="0.7"/>'
        + (f'<circle cx="16" cy="8" r="4.5" fill="{OUT}"/>' if furo else "")
        + f'<rect x="140" y="-25" width="24" height="50" rx="7" fill="#8C96A3" stroke="{OUT}" stroke-width="6"/>'
        f'<path d="{guarda}" fill="none" stroke="{OUT}" stroke-width="26" stroke-linecap="round"/>'
        f'<path d="{guarda}" fill="none" stroke="#4A5361" stroke-width="12" stroke-linecap="round"/>'
        f'<path d="M 162 -30 L 330 -50 Q 362 -54 364 -22 L 368 40 Q 370 72 338 74 L 192 82 Q 160 84 158 52 Z" '
        f'fill="#39414D" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
        f'<path d="M 164 -28 L 330 -48 Q 356 -50 358 -28 L 359 -10 L 166 8 Z" fill="#FFD84A" stroke="{OUT}" '
        'stroke-width="6" stroke-linejoin="round"/>'
        '<path d="M 214 86 Q 262 124 334 114" fill="none" stroke="#A9B3BF" stroke-width="14" '
        'stroke-linecap="round"/>')
    return f'<g transform="translate({tx} {ty}) rotate({ang}) scale({esc})">{m}{corpo}</g>'


# ---------------------------------------------------------------- gancho: a traseira do carro no posto
_carro = (
    f'<ellipse cx="470" cy="1300" rx="560" ry="20" fill="{OUT}" opacity="0.22"/>'
    f'<path d="M -40 880 L 30 705 Q 52 652 120 652 L 540 652 Q 620 652 680 716 L 780 880 Z" fill="#2C98ED" '
    f'stroke="{OUT}" stroke-width="9" stroke-linejoin="round"/>'
    f'<path d="M 40 858 L 98 716 Q 112 692 148 692 L 380 692 L 380 858 Z" fill="#BFE6FF" stroke="{OUT}" '
    'stroke-width="7" stroke-linejoin="round"/>'
    f'<path d="M 410 692 L 570 692 Q 608 692 634 730 L 712 858 L 410 858 Z" fill="#BFE6FF" stroke="{OUT}" '
    'stroke-width="7" stroke-linejoin="round"/>'
    '<path d="M 70 840 L 120 724 M 450 840 L 500 724" stroke="#FFFFFF" stroke-width="12" opacity="0.6" '
    'stroke-linecap="round"/>'
    f'<path d="M -40 880 L 740 880 Q 860 880 892 960 L 924 1120 Q 930 1172 880 1174 L -40 1174 Z" '
    f'fill="#2C98ED" stroke="{OUT}" stroke-width="9" stroke-linejoin="round"/>'
    '<path d="M -40 906 L 890 906" stroke="#1D6FC0" stroke-width="6"/>'
    '<path d="M 392 884 L 392 1170" stroke="#1D6FC0" stroke-width="6"/>'
    '<path d="M 0 946 L 600 946" stroke="#FFFFFF" stroke-width="8" opacity="0.25" stroke-linecap="round"/>'
    f'<rect x="884" y="912" width="40" height="92" rx="12" fill="#FF5A47" stroke="{OUT}" stroke-width="6"/>'
    f'<path d="M 530 1174 A 135 135 0 0 1 800 1174 Z" fill="#23262E"/>'
    f'<path d="M -10 1174 A 135 135 0 0 1 260 1174 Z" fill="#23262E"/>'
    + "".join(f'<circle cx="{x}" cy="1190" r="110" fill="#2B2F3A" stroke="{OUT}" stroke-width="8"/>'
              f'<circle cx="{x}" cy="1190" r="58" fill="#C9D2DC" stroke="{OUT}" stroke-width="6"/>'
              f'<circle cx="{x}" cy="1190" r="16" fill="#8C96A3" stroke="{OUT}" stroke-width="4"/>'
              for x in (125, 665))
    + f'<rect x="652" y="942" width="96" height="96" rx="18" fill="#17508F" stroke="{OUT}" stroke-width="6"/>'
    f'<path d="M 652 946 L 606 932 L 606 1052 L 652 1034 Z" fill="#6BB8FA" stroke="{OUT}" stroke-width="6" '
    'stroke-linejoin="round"/>'
    f'<circle cx="700" cy="990" r="30" fill="#3A3F4A" stroke="{OUT}" stroke-width="6"/>'
    '<circle cx="700" cy="990" r="15" fill="#1C1F26"/>'
    # o combustível que escorreu pela lataria e a poça no chão
    f'<path d="M 694 1016 Q 690 1060 698 1100 Q 704 1140 700 1172" fill="none" stroke="{COMB}" stroke-width="16" '
    'stroke-linecap="round" opacity="0.85"/>'
    f'<ellipse cx="712" cy="1298" rx="70" ry="12" fill="{COMB}" stroke="{OUT}" stroke-width="4" opacity="0.9"/>')
GANCHO_ARTE = png(tela_svg(_carro + _bico(700, 990, -40, 0.9)))

_raios = " ".join(f"{150 + 140 * math.cos(math.radians(a)):.0f},{100 + 92 * math.sin(math.radians(a)):.0f} "
                  f"{150 + 98 * math.cos(math.radians(a + 15)):.0f},{100 + 64 * math.sin(math.radians(a + 15)):.0f}"
                  for a in range(0, 360, 30))
CLIC = png(svg(300, 200, f'<polygon points="{_raios}" fill="{OUT}" transform="translate(6 7)"/>'
               f'<polygon points="{_raios}" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
               f'<text x="150" y="122" font-family="Luckiest Guy" font-size="64" fill="{ROXO}" text-anchor="middle" '
               f'stroke="{OUT}" stroke-width="3">CLIC!</text>'))


def pingos(q, x, y0, y1, t, n=3, vel=0.9, forca=1.0, semente=0.0, r=9):
    """Gotas de combustível caindo de (x, y0) até y1, em fila."""
    if forca <= 0.01:
        return
    a = int(255 * clamp(forca))
    with sobre(q) as d:
        for k in range(n):
            ph = (t * vel + k / n + semente) % 1.0
            y = lerp(y0, y1, ease_in(ph))
            d.ellipse([x - r, y - r * 1.4, x + r, y + r], fill=COMB_RGB + (a,), outline=OUTC + (a,), width=3)


def gancho(q, t, c):
    te = T("estraga")
    dx = 12 * math.sin((t - te) * 38) * math.exp(-(t - te) * 4) if t >= te else 0.0
    colar(q, GANCHO_ARTE, 540 + dx, 960)
    pingos(q, 700 + dx, 1172, 1290, t, n=2, vel=0.8, semente=0.2)
    colar(q, CLIC, 872, 690, escala=0.86 + 0.05 * math.sin(t * 9), rot=-8)
    colar(q, PERGUNTA, 250, 640, escala=0.95 + 0.06 * math.sin(t * 5), rot=-10)


# ---------------------------------------------------------------- peças do tanque
def _miolo(w, h, rx):
    """O combustível no tanque cheio (para recortar no nível) e as bordas de cada linha."""
    img = png(svg(w, h, f'<rect x="0" y="0" width="{w}" height="{h}" rx="{rx}" fill="url(#cb)"/>', _GRAD))
    a = np.asarray(img)[..., 3]
    bordas = []
    for y in range(img.height):
        xs = np.nonzero(a[y] > 128)[0]
        bordas.append((int(xs[0]), int(xs[-1])) if len(xs) else None)
    return img, bordas


def comb_tanque(q, miolo, x0, y0, nivel, t, onda=0.0):
    """Combustível dentro do tanque, com o miolo colado em (x0, y0) e o `nivel` de 0 (vazio) a 1 (cheio)."""
    img, bordas = miolo
    h = img.height
    topo = int(round(h * (1 - clamp(nivel))))
    if topo >= h - 2:
        return
    q.alpha_composite(img.crop((0, topo, img.width, h)), (int(x0), int(y0 + topo)))
    b = bordas[min(topo + 4, h - 1)]
    if b:
        with sobre(q) as d:
            pts = [(x, y0 + topo + 4 + onda * 4 * math.sin(x * 0.035 + t * 8))
                   for x in range(int(x0 + b[0] + 4), int(x0 + b[1] - 3), 10)]
            if len(pts) > 1:
                d.line(pts, fill=COMB_C_RGB + (255,), width=7)


def _faixa_cano(p0, p1, meia):
    """O polígono do lado de dentro de um cano reto de p0 a p1, com meia largura `meia`."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    return [(x0 + nx * meia, y0 + ny * meia), (x1 + nx * meia, y1 + ny * meia),
            (x1 - nx * meia, y1 - ny * meia), (x0 - nx * meia, y0 - ny * meia)]


def _abaixo(poli, y_min):
    """A parte do polígono abaixo da linha y = y_min (a superfície do líquido é sempre reta)."""
    out = []
    for i in range(len(poli)):
        a, b = poli[i], poli[(i + 1) % len(poli)]
        da, db = a[1] >= y_min, b[1] >= y_min
        if da:
            out.append(a)
        if da != db:
            u = (y_min - a[1]) / (b[1] - a[1])
            out.append((a[0] + u * (b[0] - a[0]), y_min))
    return out


def comb_cano(q, poli, y_nivel):
    parte = _abaixo(poli, y_nivel)
    if len(parte) >= 3:
        with sobre(q) as d:
            d.polygon(parte, fill=COMB_RGB + (255,))
            topo = [p for p in parte if abs(p[1] - y_nivel) < 0.5]
            if len(topo) >= 2:
                d.line(topo[:2], fill=COMB_C_RGB + (255,), width=6)


def _tanque_svg(x0, y0, x1, y1, rx, cano, larg, respiro=None):
    """O tanque em corte (contorno e o lado de dentro vazio), com o cano de abastecer e, se houver, o respiro."""
    (c0x, c0y), (c1x, c1y) = cano
    L = math.hypot(c1x - c0x, c1y - c0y)
    ux, uy = (c1x - c0x) / L, (c1y - c0y) / L
    ang = math.degrees(math.atan2(uy, ux))
    b = 9 if larg > 50 else 6
    corpo = (f'<rect x="{x0 + 9}" y="{y0 + 10}" width="{x1 - x0}" height="{y1 - y0}" rx="{rx}" fill="{OUT}" '
             'opacity="0.35"/>'
             f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{rx}" fill="#AEB8C4"/>'
             f'<path d="M {c0x} {c0y} L {c1x} {c1y}" stroke="{OUT}" stroke-width="{larg + 2 * b + 8}"/>'
             f'<path d="M {c0x} {c0y} L {c1x} {c1y}" stroke="#AEB8C4" stroke-width="{larg + 8}"/>')
    if respiro:
        corpo += (f'<path d="{respiro}" fill="none" stroke="{OUT}" stroke-width="{b * 2 + 18}" '
                  'stroke-linejoin="round" stroke-linecap="round"/>'
                  f'<path d="{respiro}" fill="none" stroke="#AEB8C4" stroke-width="18" stroke-linejoin="round" '
                  'stroke-linecap="round"/>')
    e = 12 if larg > 50 else 8
    corpo += (f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{rx}" fill="none" stroke="{OUT}" '
              f'stroke-width="{b}"/>'
              f'<rect x="{x0 + e}" y="{y0 + e}" width="{x1 - x0 - 2 * e}" height="{y1 - y0 - 2 * e}" '
              f'rx="{rx - e}" fill="{VIDRO}"/>'
              f'<path d="M {c0x - ux * 30} {c0y - uy * 30} L {c1x} {c1y}" stroke="{VIDRO}" stroke-width="{larg}"/>'
              f'<g transform="translate({c1x} {c1y}) rotate({ang})"><rect x="-10" y="{-larg / 2 - b - 10}" '
              f'width="26" height="{larg + 2 * b + 20}" rx="8" fill="#8C96A3" stroke="{OUT}" stroke-width="{b - 2}"/>'
              f'<rect x="-10" y="{-larg / 2}" width="10" height="{larg}" fill="{VIDRO}"/></g>')
    return corpo


# 1. o tanque grande, o bico na boca do cano e o respiro que leva o vapor
T1 = (110, 920, 730, 1200)                  # o tanque por fora
M1 = (122, 932)                             # o canto do lado de dentro
CANO1 = ((650, 948), (878, 706))            # do tanque até a boca
PONTA1 = (848, 738)                         # a ponta do bico, dentro do cano
RESP1 = "M 250 926 L 250 850 L 150 850 L 150 806"
TANQUE1 = png(tela_svg(_tanque_svg(*T1, 66, CANO1, 64, RESP1)))
MIOLO1 = _miolo(T1[2] - T1[0] - 24, T1[3] - T1[1] - 24, 54)
CANO1_POLI = _faixa_cano((CANO1[0][0] - 0.686 * 30, CANO1[0][1] + 0.728 * 30), CANO1[1], 31)
BICO1 = png(tela_svg(_bico(*PONTA1, -46.7, 0.6)))

_can_p = (f'<rect x="12" y="34" width="96" height="112" rx="16" fill="{OUT}" transform="translate(5 6)"/>'
          f'<rect x="12" y="34" width="96" height="112" rx="16" fill="#DDE3EA" stroke="{OUT}" stroke-width="6"/>'
          f'<rect x="26" y="52" width="68" height="76" rx="10" fill="#2E2A33"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="#4A4552"/>'
                    for x, y in ((40, 66), (60, 72), (80, 64), (46, 92), (70, 96), (88, 90), (38, 116), (62, 118),
                                 (84, 114)))
          + f'<rect x="46" y="10" width="28" height="30" rx="6" fill="#AEB8C4" stroke="{OUT}" stroke-width="5"/>')
CANISTER_P = png(svg(120, 156, _can_p))

# a lupa no furinho: o bico visto de perto, com o combustível subindo
_BC = 120
_clip = f'<clipPath id="lupa"><circle cx="{_BC}" cy="{_BC}" r="110"/></clipPath>'
LUPA_FUNDO = png(svg(240, 240, f'<circle cx="{_BC}" cy="{_BC}" r="112" fill="{VIDRO}"/>'))
LUPA_COMB = png(svg(240, 240, f'<circle cx="{_BC}" cy="{_BC}" r="112" fill="url(#cb)"/>', _GRAD))
_tubo = ('<g transform="translate(92 150) rotate(-46.7)">'
         f'<rect x="-4" y="-30" width="300" height="60" rx="30" fill="#C9D2DC" stroke="{OUT}" stroke-width="7"/>'
         '<path d="M 22 -16 L 290 -16" stroke="#FFFFFF" stroke-width="8" opacity="0.7" stroke-linecap="round"/>'
         f'<ellipse cx="34" cy="16" rx="13" ry="9" fill="{OUT}"/>'
         '<ellipse cx="34" cy="16" rx="13" ry="9" fill="none" stroke="#8C96A3" stroke-width="3"/></g>')
LUPA_BICO = png(svg(240, 240, f'<g clip-path="url(#lupa)">{_tubo}</g>', _clip))
LUPA_ARO = png(svg(240, 240, f'<circle cx="{_BC}" cy="{_BC}" r="112" fill="none" stroke="{OUT}" stroke-width="12"/>'
                   f'<circle cx="{_BC}" cy="{_BC}" r="103" fill="none" stroke="#FFFFFF" stroke-width="5" '
                   'opacity="0.8"/>'))
LUPA = (300, 700)


def lupa(q, t, nivel_y, escala):
    """A lupa no furinho do bico; `nivel_y` é a altura do combustível na tela (None: sem combustível)."""
    if escala <= 0.01:
        return
    peca = LUPA_FUNDO.copy()
    if nivel_y is not None:
        topo = int(clamp(nivel_y - (LUPA[1] - _BC), 0, 240))
        if topo < 238:
            peca.alpha_composite(LUPA_COMB.crop((0, topo, 240, 240)), (0, topo))
    peca.alpha_composite(LUPA_BICO)
    peca.alpha_composite(LUPA_ARO)
    colar(q, peca, *LUPA, escala=escala)


def vapor(q, pontos, t, forca=1.0, n=6, vel=0.5, semente=0):
    """Fiapos de vapor andando ao longo de uma linha (lista de pontos)."""
    if forca <= 0.01 or len(pontos) < 2:
        return
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pontos, pontos[1:])]
    total = sum(seg)
    with sobre(q) as d:
        for k in range(n):
            ph = (t * vel + k / n + semente * 0.13) % 1.0
            s = ph * total
            for (a, b), L in zip(zip(pontos, pontos[1:]), seg):
                if s <= L:
                    u = s / L
                    x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
                    break
                s -= L
            al = int(230 * forca * math.sin(math.pi * ph))
            rr = 11 + 6 * ph
            x += 5 * math.sin(t * 5 + k)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, al), outline=(130, 140, 158, al), width=4)


def tracejado(q, caixa, cor, a, passo=28, larg=6):
    """Contorno tracejado de um retângulo."""
    x0, y0, x1, y1 = caixa
    with sobre(q) as d:
        for xa, ya, xb, yb in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            L = math.hypot(xb - xa, yb - ya)
            for s in range(0, int(L), passo):
                u0, u1 = s / L, min(1.0, (s + passo * 0.55) / L)
                d.line([(lerp(xa, xb, u0), lerp(ya, yb, u0)), (lerp(xa, xb, u1), lerp(ya, yb, u1))],
                       fill=rgb(cor) + (int(255 * a),), width=larg)


def _jorro(q, pontos, t, a=1.0):
    """O combustível saindo do bico e descendo pelo cano, com riscos claros andando."""
    if a <= 0.01:
        return
    with sobre(q) as d:
        d.line(pontos, fill=COMB_RGB + (int(255 * a),), width=16, joint="curve")
        seg = list(zip(pontos, pontos[1:]))
        for (p, r) in seg:
            L = math.hypot(r[0] - p[0], r[1] - p[1])
            for s in range(int((t * 260) % 40), int(L), 40):
                u0, u1 = s / L, min(1.0, (s + 14) / L)
                d.line([(lerp(p[0], r[0], u0), lerp(p[1], r[1], u0)), (lerp(p[0], r[0], u1), lerp(p[1], r[1], u1))],
                       fill=COMB_C_RGB + (int(255 * a),), width=6)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tp, tc, td, ta, tv, tk = c.t("ponta"), c.t("cobre"), c.t("desarma"), c.t("alto"), c.t("vapor"), c.t("cânister")
    t_cano0, t_cano1 = tc - 0.7, tc + 0.05       # o combustível sobe pelo cano até cobrir a ponta
    q.alpha_composite(TANQUE1)
    nivel = lerp(0.25, 0.70, ease_in_out(clamp((t - c.ini) / max(t_cano0 - c.ini, 0.3))))
    comb_tanque(q, MIOLO1, *M1, nivel, t, onda=1.0 if t < t_cano1 else 0.3)
    y_tanque = M1[1] + MIOLO1[0].height * (1 - nivel)
    u = ease_in_out(clamp((t - t_cano0) / (t_cano1 - t_cano0)))
    y_cano = lerp(y_tanque, PONTA1[1] - 22, u) if t >= t_cano0 else y_tanque
    comb_cano(q, CANO1_POLI, y_cano)
    if t < t_cano1:                                 # o jorro do bico até a superfície
        if t < t_cano0:
            pts = [PONTA1, CANO1[0], (CANO1[0][0], y_tanque)]
        else:
            v = clamp((y_cano - PONTA1[1]) / (CANO1[0][1] - PONTA1[1]))
            pts = [PONTA1, (lerp(PONTA1[0], CANO1[0][0], v), lerp(PONTA1[1], CANO1[0][1], v))]
        _jorro(q, pts, t, a=1.0 - clamp((t - t_cano1 + 0.15) / 0.15))
    q.alpha_composite(BICO1)
    # a lupa no furinho, da ponta até o "alto"
    e = popout(t, tp - 0.1, ta, 0.25)
    if e > 0.01:
        with sobre(q) as d:
            d.line([(LUPA[0] + 112, LUPA[1] + 8), (PONTA1[0] - 12, PONTA1[1] + 2)], fill=OUTC + (int(200 * e),),
                   width=5)
        y_l = None
        if t >= t_cano0:
            y_l = lerp(LUPA[1] + 120, 680, ease_in_out(clamp((t - t_cano0) / (t_cano1 - t_cano0))))
        lupa(q, t, y_l, 0.96 * e)
    if t >= td - 0.05:                              # o clique
        colar(q, CLIC, 728, 612, escala=0.82 * popout(t, td - 0.05, ta, 0.2), rot=-6)
    if t >= ta:                                     # o espaço livre no alto do tanque
        a = clamp((t - ta) / 0.3)
        y_esp = y_tanque - 4
        with sobre(q) as d:
            d.rounded_rectangle([M1[0] + 8, M1[1] + 6, 590, y_esp], 18,
                                fill=(255, 255, 255, int(a * (160 + 50 * math.sin(t * 6)))))
        tracejado(q, (M1[0] + 10, M1[1] + 8, 588, y_esp), VERDE, a)
    if t >= tv - 0.2:                               # o vapor sobe e sai pelo respiro
        f = clamp((t - tv + 0.2) / 0.4)
        vapor(q, [(330, y_tanque - 6), (330, M1[1] + 12), (250, M1[1] + 6), (250, 850), (150, 850), (150, 810)],
              t, f, n=7, vel=0.45)
        vapor(q, [(520, y_tanque - 6), (520, M1[1] + 14), (250, M1[1] + 8), (250, 850), (150, 850), (150, 810)],
              t, f, n=5, vel=0.4, semente=3)
    if t >= tk - 0.1:
        colar(q, CANISTER_P, 150, 742, escala=pop(t, tk - 0.1, 0.3, 2.2))


# ---------------------------------------------------------------- 2. o cânister: o carvão encharcado
T2 = (60, 1022, 390, 1190)
M2 = (68, 1030)
CANO2 = ((300, 1036), (372, 958))
RESP2 = [(150, 1024), (150, 640), (515, 640), (515, 700)]
TANQUE2 = png(tela_svg(_tanque_svg(*T2, 40, CANO2, 30, "M " + " L ".join(f"{x} {y}" for x, y in RESP2))))
MIOLO2 = _miolo(T2[2] - T2[0] - 16, T2[3] - T2[1] - 16, 32)
CANO2_POLI = _faixa_cano((CANO2[0][0] - 0.69 * 18, CANO2[0][1] + 0.73 * 18), CANO2[1], 14)

_rr = random.Random(7)
_graos = "".join(
    f'<circle cx="{gx + _rr.uniform(-6, 6):.0f}" cy="{gy + _rr.uniform(-6, 6):.0f}" r="{_rr.uniform(10, 14):.1f}" '
    'fill="#24212A"/>' for gy in range(778, 1100, 26) for gx in range(486, 710, 26))
_brilhos_graos = "".join(f'<circle cx="{gx + 6}" cy="{gy - 4}" r="4" fill="#5A5463"/>'
                         for gy in range(778, 1100, 52) for gx in range(486, 710, 52))
_can = (f'<path d="M 440 700 L 440 1150 A 155 30 0 0 0 750 1150 L 750 700 Z" fill="{OUT}" opacity="0.35" '
        'transform="translate(10 10)"/>'
        f'<path d="M 440 700 L 440 1150 A 155 30 0 0 0 750 1150 L 750 700 Z" fill="#DDE3EA" stroke="{OUT}" '
        'stroke-width="9" stroke-linejoin="round"/>'
        f'<ellipse cx="595" cy="700" rx="155" ry="30" fill="#EEF2F6" stroke="{OUT}" stroke-width="8"/>'
        '<path d="M 456 730 L 456 1130" stroke="#FFFFFF" stroke-width="10" opacity="0.6" stroke-linecap="round"/>'
        f'<path d="M 670 690 L 670 640 L 1090 640" fill="none" stroke="{OUT}" stroke-width="30" '
        'stroke-linejoin="round"/>'
        '<path d="M 670 690 L 670 640 L 1090 640" fill="none" stroke="#AEB8C4" stroke-width="18" '
        'stroke-linejoin="round"/>'
        f'<rect x="470" y="760" width="250" height="350" rx="26" fill="#3A3540"/>'
        f'<g clip-path="url(#jan)">{_graos}{_brilhos_graos}</g>'
        f'<rect x="470" y="760" width="250" height="350" rx="26" fill="none" stroke="{OUT}" stroke-width="7"/>')
CANISTER = png(tela_svg(_can, '<clipPath id="jan"><rect x="470" y="760" width="250" height="350" rx="26"/>'
                              '</clipPath>'))
CAN_ENCHARCA = png(svg(250, 350, '<rect x="0" y="0" width="250" height="350" rx="26" fill="#FFB31F" '
                                 'opacity="0.62"/>'))
CAN_JANELA = (470, 760)


def _chip(texto, icone):
    larg = 70 + int(len(texto) * 22)
    return png(svg(larg + 16, 106,
                   f'<rect x="10" y="12" width="{larg}" height="88" rx="24" fill="{OUT}"/>'
                   f'<rect x="4" y="4" width="{larg}" height="88" rx="24" fill="#FFFFFF" stroke="{VERMELHO}" '
                   'stroke-width="7"/>' + f'<g transform="translate(2 6)">{icone}</g>'
                   + f'<text x="{66 + (larg - 66) / 2}" y="64" font-family="Luckiest Guy" font-size="40" '
                     f'fill="{OUT}" text-anchor="middle">{esc(texto)}</text>'))


_gota = (f'<path d="M 34 16 Q 52 40 52 54 Q 52 72 34 72 Q 16 72 16 54 Q 16 40 34 16 Z" fill="{COMB}" '
         f'stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>')
_desce = (f'<path d="M 22 18 L 46 18 L 46 44 L 58 44 L 34 72 L 10 44 L 22 44 Z" fill="{VERMELHO}" '
          f'stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>')
CHIP_BEBE = _chip("BEBE MAIS", _gota)
CHIP_FORCA = _chip("PERDE FORÇA", _desce)
_moeda = (f'<ellipse cx="60" cy="38" rx="52" ry="22" fill="#D89B00" stroke="{OUT}" stroke-width="5"/>'
          f'<ellipse cx="60" cy="30" rx="52" ry="22" fill="#FFD52E" stroke="{OUT}" stroke-width="5"/>'
          '<text x="60" y="41" font-family="Luckiest Guy" font-size="26" fill="#B07800" text-anchor="middle">R$</text>')
MOEDA = png(svg(120, 66, _moeda))


def _no_caminho(pontos, s):
    """O ponto a uma distância s do começo do caminho e os pontos já percorridos."""
    feitos = [pontos[0]]
    for a, b in zip(pontos, pontos[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= L:
            u = s / L
            feitos.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            return feitos
        feitos.append(b)
        s -= L
    return feitos


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tb, tl, te, tbe, tf, tca = (c.t("boca"), c.t("líquido"), c.t("estraga"), c.t("bebe"), c.t("força"),
                                c.t("caro"))
    q.alpha_composite(TANQUE2)
    nivel = lerp(0.70, 1.0, ease_in_out(clamp((t - tb + 0.3) / 0.6)))
    comb_tanque(q, MIOLO2, *M2, nivel, t, onda=0.4)
    if nivel > 0.99:
        comb_cano(q, CANO2_POLI, lerp(1040, CANO2[1][1] + 6, ease_in_out(clamp((t - tb - 0.2) / 0.4))))
    # o vapor indo pelo cano até o cânister (até chegar o líquido)
    if t < tl + 0.6:
        vapor(q, [(170, 1000), *RESP2[1:]], t, 1 - clamp((t - tl) / 0.5), n=6, vel=0.5)
    s_tr = tremida(t, te, 30, 3) if t >= te else 0.0
    colar(q, CANISTER, 540 + 4 * s_tr, 960)
    # o líquido que chega pelo cano e encharca o carvão
    if t >= tl - 0.3:
        total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(RESP2, RESP2[1:]))
        s = total * ease_in_out(clamp((t - tl + 0.3) / 0.9))
        with sobre(q) as d:
            d.line(_no_caminho(RESP2, s), fill=COMB_RGB + (255,), width=12, joint="curve")
        enc = ease_in_out(clamp((t - tl - 0.6) / 1.6))
        if enc > 0.01:
            h = CAN_ENCHARCA.height
            topo = int(h * (1 - 0.8 * enc))
            q.alpha_composite(CAN_ENCHARCA.crop((0, topo, 250, h)), (CAN_JANELA[0] + int(4 * s_tr), CAN_JANELA[1] + topo))
            with sobre(q) as d:
                y = CAN_JANELA[1] + topo + 3
                d.line([(CAN_JANELA[0] + 14, y), (CAN_JANELA[0] + 236, y)], fill=COMB_C_RGB + (230,), width=6)
            pingos(q, 515, 712, CAN_JANELA[1] + topo, t, n=3, vel=1.4, forca=clamp((t - tl - 0.4) / 0.3), r=7)
    if t >= te:
        colar(q, XIS, 762, 716, escala=0.7 * pop(t, te, 0.3, 2.4))
    if t >= tbe - 0.1:
        colar(q, CHIP_BEBE, 922, 826, escala=pop(t, tbe - 0.1, 0.3, 2.2), rot=-3)
    if t >= tf - 0.1:
        colar(q, CHIP_FORCA, 912, 962, escala=pop(t, tf - 0.1, 0.3, 2.2), rot=2)
    if t >= tca - 0.2:
        for k in range(3):
            t0 = tca - 0.2 + 0.15 * k
            if t >= t0:
                y = lerp(780, 1150 - 30 * k, ease_out_cubic(clamp((t - t0) / 0.4)))
                colar(q, MOEDA, 930 + (k - 1) * 12, y)


# ---------------------------------------------------------------- 3. o calor: o tanque cheio até a boca vaza
T3 = (130, 900, 690, 1160)
M3 = (142, 912)
CANO3 = ((612, 926), (800, 728))
TANQUE3 = png(tela_svg(_tanque_svg(*T3, 60, CANO3, 58)))
MIOLO3 = _miolo(T3[2] - T3[0] - 24, T3[3] - T3[1] - 24, 48)
CANO3_POLI = _faixa_cano((CANO3[0][0] - 0.69 * 30, CANO3[0][1] + 0.72 * 30), CANO3[1], 28)

_raios_sol = "".join(f'<path d="M {130 + 84 * math.cos(math.radians(a)):.0f} {130 + 84 * math.sin(math.radians(a)):.0f} '
                     f'L {130 + 122 * math.cos(math.radians(a)):.0f} {130 + 122 * math.sin(math.radians(a)):.0f}" '
                     f'stroke="{OUT}" stroke-width="26" stroke-linecap="round"/>'
                     f'<path d="M {130 + 84 * math.cos(math.radians(a)):.0f} {130 + 84 * math.sin(math.radians(a)):.0f} '
                     f'L {130 + 122 * math.cos(math.radians(a)):.0f} {130 + 122 * math.sin(math.radians(a)):.0f}" '
                     'stroke="#FFC530" stroke-width="14" stroke-linecap="round"/>'
                     for a in range(0, 360, 40))
SOL = png(svg(260, 260, _raios_sol + f'<circle cx="130" cy="130" r="70" fill="#FFE36B" stroke="{OUT}" '
                                     'stroke-width="9"/><circle cx="108" cy="108" r="20" fill="#FFF6C2"/>'))

_jarra_corpo = "M 30 30 L 140 30 L 132 196 Q 130 212 114 212 L 56 212 Q 40 212 38 196 Z"
JARRA = png(svg(200, 230,
                f'<path d="M 138 64 Q 190 70 186 120 Q 182 166 134 168" fill="none" stroke="{OUT}" stroke-width="22"/>'
                '<path d="M 138 64 Q 190 70 186 120 Q 182 166 134 168" fill="none" stroke="#DDF3FF" '
                'stroke-width="10"/>'
                f'<path d="{_jarra_corpo}" fill="#DDF3FF" fill-opacity="0.55" stroke="{OUT}" stroke-width="8" '
                'stroke-linejoin="round"/>'
                f'<path d="M 30 30 L 18 18" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>'))
JARRA_COMB = png(svg(200, 230, f'<path d="M 36 40 L 134 40 L 128 194 Q 126 206 112 206 L 58 206 Q 44 206 42 194 Z" '
                               'fill="url(#cb)"/>', _GRAD))
JARRA_MARCA = png(svg(200, 230, f'<path d="M 44 70 L 76 70" stroke="{OUT}" stroke-width="6"/>'
                                f'<text x="84" y="80" font-family="Luckiest Guy" font-size="30" fill="{OUT}">1 L</text>'
                                '<path d="M 48 40 L 56 190" stroke="#FFFFFF" stroke-width="8" opacity="0.6" '
                                'stroke-linecap="round"/>'))
JARRA_POS = (836, 1176)


def texto(q, x, y, s, tam, cor, t, t0, contorno=6, alfa=1.0):
    if t < t0:
        return
    e = pop(t, t0, 0.3, 2.0)
    if e <= 0.01:
        return
    with sobre(q) as d:
        d.text((x, y), s, font=luckiest(max(int(tam * e), 1)), fill=rgb(cor) + (int(255 * alfa),), anchor="mm",
               stroke_width=contorno, stroke_fill=OUTC + (int(255 * alfa),))


def calor(q, x0, x1, y, t, forca=1.0, n=4):
    """Ondinhas de calor subindo do tanque."""
    if forca <= 0.01:
        return
    with sobre(q) as d:
        for k in range(n):
            ph = (t * 0.8 + k / n) % 1.0
            a = int(230 * forca * math.sin(math.pi * ph))
            xx = lerp(x0, x1, (k + 0.5) / n)
            yy = y - 120 * ph
            pts = [(xx + 12 * math.sin(i * 0.9 + t * 5), yy - i * 9) for i in range(9)]
            d.line(pts, fill=rgb("#FF6A3D") + (a,), width=8, joint="curve")


BICO_ICONE = png(svg(420, 330, _bico(40, 230, -38, 0.92, mangueira=False, furo=False)))


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tv, tz, tl, tds = c.t("vinte"), c.t("vazar"), c.t("litro"), c.t("desarmou")
    sai = 1 - clamp((t - tds + 0.1) / 0.3)          # na enquete, o desenho do calor sai de cena
    colar(q, SOL, 190, 690, escala=pop(t, c.ini + 0.05, 0.3, 2.0), rot=(t * 25) % 360, alfa=sai)
    if sai > 0.01:                                  # o tanque some quando a enquete aparece
        tq = TANQUE3.copy()
        comb_tanque(tq, MIOLO3, *M3, 1.0, t, onda=0.0)
        comb_cano(tq, CANO3_POLI, CANO3[1][1] + 2)
        texto(tq, 410, 1036, "60 L", 84, "#FFFFFF", t, c.t("sessenta"), 6)
        q.alpha_composite(tq if sai > 0.99 else com_alfa(tq, sai))
    quente = clamp((t - tv) / 1.2) if t >= tv else 0.0
    calor(q, 300, 620, 892, t, forca=(0.35 + 0.65 * quente) * sai)
    # o termômetro e a temperatura subindo
    if sai > 0.01:
        colar(q, TERMOMETRO, 950, 826, escala=0.5 * pop(t, c.ini + 0.2, 0.3, 2.0), alfa=sai)
        if t >= tv - 0.1:
            graus = int(round(lerp(15, 35, ease_in_out(clamp((t - tv) / 1.0)))))
            texto(q, 944, 636, f"{graus}°C", 76, VERMELHO if graus > 25 else AZUL, t, tv - 0.1, 6, alfa=sai)
    # o combustível que cresce e vaza pela boca, caindo na jarra
    if t >= tv + 0.4:
        f = clamp((t - tv - 0.4) / 0.4) * sai
        with sobre(q) as d:
            d.ellipse([CANO3[1][0] - 26, CANO3[1][1] - 34, CANO3[1][0] + 30, CANO3[1][1] + 4],
                      fill=COMB_RGB + (int(255 * f),), outline=OUTC + (int(255 * f),), width=4)
        pingos(q, CANO3[1][0] + 32, CANO3[1][1] - 6, JARRA_POS[1] - 60, t, n=4, vel=1.3, forca=f, r=10)
    if sai > 0.01:
        jar = JARRA.copy()
        enche = ease_in_out(clamp((t - tz) / 1.6)) if t >= tz else 0.0
        if enche > 0.01:
            topo = int(lerp(206, 64, enche))
            jar.alpha_composite(JARRA_COMB.crop((0, topo, 200, 230)), (0, topo))
        jar.alpha_composite(JARRA_MARCA)
        colar(q, jar, *JARRA_POS, escala=0.95 * pop(t, tz - 0.5, 0.3, 2.0), alfa=sai)
        texto(q, 958, 1030, "+1,1 L", 72, VERMELHO, t, tl - 0.1, 6, alfa=sai)
    # na enquete: o bico com o certo
    if t >= tds - 0.05:
        e = pop(t, tds - 0.05, 0.3, 2.2)
        colar(q, BICO_ICONE, 940, 1180, escala=0.5 * e, rot=-4)
        colar(q, CERTO, 1006, 1236, escala=0.52 * pop(t, tds + 0.25, 0.3, 2.4))


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3 = PASSO[1], PASSO[2], PASSO[3]
    por(click(0.05), 0.05)                       # o clique do gancho
    por(plop(0.03), T("completar"))
    por(click(0.05), S["fim"] + 0.05)
    # 1. o combustível entrando, o clique e o vapor
    por(water(max(p1.t("cobre") - p1.ini - 0.2, 0.5), 0.02), p1.ini + 0.1)
    por(click(0.07), p1.t("desarma"))
    por(blip(500, 900, 0.1, 0.04), p1.t("alto"))
    por(hiss(0.9, 0.012), p1.t("vapor"))
    por(plop(0.04), p1.t("cânister"))
    # 2. o tanque até a boca, o líquido no cânister, o estrago e as moedas
    por(blub(0.03), p2.t("boca"))
    por(water(1.2, 0.02), p2.t("líquido"))
    por(buzzer(0.25, 0.035), p2.t("estraga"))
    por(blip(700, 400, 0.12, 0.04), p2.t("bebe"))
    por(blip(600, 300, 0.12, 0.04), p2.t("força"))
    por(ding2(0.04), p2.t("caro"))
    por(ding2(0.04), p2.t("caro") + 0.15)
    # 3. o sol, o vazamento e o certo
    por(sizzle(1.0, 0.012), p3.t("vinte"))
    por(plop(0.035), p3.t("vazar"))
    por(plop(0.035), p3.t("vazar") + 0.35)
    por(chime(0.04), p3.t("litro"))
    por(click(0.06), p3.t("desarmou"))
