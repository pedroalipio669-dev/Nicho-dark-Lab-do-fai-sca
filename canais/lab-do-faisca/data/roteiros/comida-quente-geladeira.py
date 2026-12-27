"""Desenhos do vídeo "Pode colocar comida quente na geladeira?".

Cenário: a cozinha de azulejos verde-claros, com a bancada de granito e os armários azuis embaixo. O gancho
mostra o panelão de sopa soltando fumaça ao lado da torneira, a geladeira fechada e a seta tracejada com a
interrogação entre os dois; no "horas", o relógio girando e, no "erro", o X (o fim repete o gancho, para o
loop). Nos passos: 1, o termômetro com a faixa de perigo de 5 a 60 graus, o mercúrio descendo enquanto o
panelão esfria na bancada, e a lupa com as bactérias dobrando ao lado do relógio dos 20 minutos; 2, a conta:
o relógio enche as 2 horas, a grade de 8 por 8 vai se enchendo de bactérias (1, 2, 4... 64) e o sol dos 32
graus troca o 2 H por 1 H; 3, a geladeira aberta, o panelão (em corte) entrando quente e esfriando por fora
enquanto o meio continua vermelho; 4, o panelão vira três potes rasos que voam para as prateleiras, ganham
tampa e ficam azuis rapidinho, e o calendário dos 3 dias; na enquete, o panelão fumegando em cima do cartão.
"""

PAREDE, AZULEJO = "#E4F5EE", "#CDEBDD"
GRANITO, GRANITO_TOPO = "#6B7686", "#93A0AF"
ARMARIO, ARMARIO_ESC = "#C7DFF2", "#9DBFDD"
INOX, INOX_ESC = "#C9D2DC", "#8E9AAA"
SOPA = "#F29A3A"
GEL, GEL_ESC, GEL_DENTRO = "#F6F9FB", "#D9E1EA", "#E2F2FD"
BACT_COR = ("#7BCB4E", "#A5D84A")
XIS, CERTO, PERGUNTA = ICONE["x"], ICONE["certo"], ICONE["pergunta"]


def _mist(a, b, u):
    """A cor entre a e b (u de 0 a 1), em #RRGGBB."""
    ca, cb = rgb(a), rgb(b)
    return "#" + "".join(f"{int(round(x + (y - x) * clamp(u))):02X}" for x, y in zip(ca, cb))


_ESCALA_TEMP = ((0.0, "#2C98ED"), (0.3, "#8FD3F7"), (0.55, "#FFD84A"), (0.8, "#F7A11A"), (1.0, "#FD5332"))


def _cor_temp(v):
    """Cor da comida pela temperatura (0 = gelada, azul; 1 = quente, vermelha)."""
    v = clamp(v)
    for (a, ca), (b, cb) in zip(_ESCALA_TEMP, _ESCALA_TEMP[1:]):
        if v <= b:
            return _mist(ca, cb, (v - a) / (b - a))
    return _ESCALA_TEMP[-1][1]


def _texto(txt, fs, cor, contorno=True):
    """Um texto em Luckiest Guy, com a sombra escura do design."""
    w = luckiest(fs).getlength(txt) + 18
    s = ""
    if contorno:
        s += (f'<text x="{w / 2 + 3:.1f}" y="{fs + 7}" font-family="Luckiest Guy" font-size="{fs}" fill="{OUT}" '
              f'text-anchor="middle">{esc(txt)}</text>')
    s += (f'<text x="{w / 2:.1f}" y="{fs + 3}" font-family="Luckiest Guy" font-size="{fs}" fill="{cor}" '
          f'stroke="{OUT}" stroke-width="{2 if contorno else 0}" text-anchor="middle">{esc(txt)}</text>')
    return png(svg(w + 6, fs + 16, s))


def _colar(q, img, x, y, escala=1.0, rot=0.0, alfa=1.0):
    """colar() que ignora a peça quando ela está toda fora do quadro (à esquerda ou em cima)."""
    meio = 0.5 * min(img.width, img.height) * escala
    if escala <= 0.01 or alfa <= 0.01 or x + meio <= 1 or y + meio <= 1:
        return
    colar(q, img, x, y, escala=escala, rot=rot, alfa=alfa)


# ---------------------------------------------------------------- fundo: a cozinha
_az = ""
for _r in range(18):
    _y = 64 * _r
    _az += f'<path d="M 0 {_y} L 1080 {_y}" stroke="{AZULEJO}" stroke-width="3"/>'
    for _j in range(-1, 10):
        _x = 128 * _j + (64 if _r % 2 else 0)
        _az += f'<path d="M {_x} {_y} L {_x} {_y + 64}" stroke="{AZULEJO}" stroke-width="3"/>'
_portas = "".join(
    f'<rect x="{x}" y="1214" width="240" height="330" rx="18" fill="{ARMARIO}" stroke="{ARMARIO_ESC}" '
    f'stroke-width="5"/><rect x="{x + 96}" y="1238" width="48" height="12" rx="6" fill="#8FA9C2"/>'
    for x in (20, 290, 560, 830))
FUNDO = tela_svg(
    f'<rect width="1080" height="1920" fill="#B3CFE6"/>'
    f'<rect width="1080" height="1150" fill="{PAREDE}"/>' + _az
    + f'<rect x="0" y="1146" width="1080" height="50" fill="{GRANITO}"/>'
    f'<path d="M 0 1149 L 1080 1149" stroke="{GRANITO_TOPO}" stroke-width="7"/>'
    + "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="#56606E"/>'
              for x, y in ((60, 1170), (210, 1180), (380, 1166), (530, 1178), (700, 1172), (880, 1182),
                           (1010, 1168)))
    + f'<path d="M 0 1196 L 1080 1196" stroke="{OUT}" stroke-width="6"/>' + _portas)

# ---------------------------------------------------------------- a torneira (gancho)
_cano = "M 165 1142 L 165 1012 Q 165 968 207 968 Q 249 968 249 1012 L 249 1036"
PIA = png(tela_svg(
    f'<rect x="38" y="1138" width="254" height="20" rx="9" fill="#8E9AAA" stroke="{OUT}" stroke-width="5"/>'
    f'<path d="{_cano}" fill="none" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
    f'<path d="{_cano}" fill="none" stroke="{INOX}" stroke-width="15" stroke-linecap="round"/>'
    '<path d="M 158 1026 L 158 990" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
    f'<rect x="138" y="1116" width="54" height="28" rx="9" fill="{INOX}" stroke="{OUT}" stroke-width="5"/>'
    f'<path d="M 166 1066 L 116 1052" stroke="{OUT}" stroke-width="18" stroke-linecap="round"/>'
    '<path d="M 166 1066 L 116 1052" stroke="#EEF2F6" stroke-width="8" stroke-linecap="round"/>'))


# ---------------------------------------------------------------- o panelão de sopa, de frente
def _panela():
    w, h = 360, 290
    x0, x1, y0, y1 = 44, w - 44, 76, h - 18
    corpo = (f'M {x0} {y0} L {x1} {y0} L {x1} {y1 - 28} Q {x1} {y1} {x1 - 28} {y1} L {x0 + 28} {y1} '
             f'Q {x0} {y1} {x0} {y1 - 28} Z')
    legumes = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" stroke="{OUT}" stroke-width="2"/>'
                      for cx, cy, r, c in ((140, 76, 7, "#F7D046"), (178, 72, 6, VERDE), (214, 78, 7, "#E8483A"),
                                           (248, 73, 6, "#F7D046")))
    s = (f'<ellipse cx="{w / 2}" cy="{h - 10}" rx="{(x1 - x0) / 2 + 12}" ry="11" fill="#000000" opacity="0.14"/>'
         f'<rect x="4" y="{y0 + 24}" width="60" height="26" rx="13" fill="#4F5A6B" stroke="{OUT}" stroke-width="6"/>'
         f'<rect x="{w - 64}" y="{y0 + 24}" width="60" height="26" rx="13" fill="#4F5A6B" stroke="{OUT}" '
         'stroke-width="6"/>'
         f'<path d="{corpo}" fill="url(#inox)" stroke="{OUT}" stroke-width="8"/>'
         f'<rect x="{x0 + 26}" y="{y0 + 34}" width="20" height="{y1 - y0 - 80}" rx="10" fill="#FFFFFF" '
         'opacity="0.5"/>'
         f'<path d="M {x0} {y0 + 44} L {x1} {y0 + 44}" stroke="#8E9AAA" stroke-width="5"/>'
         f'<ellipse cx="{w / 2}" cy="{y0}" rx="{(x1 - x0) / 2 + 10}" ry="24" fill="#9AA6B4" stroke="{OUT}" '
         'stroke-width="8"/>'
         f'<ellipse cx="{w / 2}" cy="{y0 + 2}" rx="{(x1 - x0) / 2 - 8}" ry="14" fill="{SOPA}"/>' + legumes)
    return png(svg(w, h, s, '<linearGradient id="inox" x1="0" y1="0" x2="1" y2="0">'
                            '<stop offset="0" stop-color="#AEB9C6"/><stop offset="0.35" stop-color="#E6EBF0"/>'
                            '<stop offset="1" stop-color="#95A1AF"/></linearGradient>'))


PANELA = _panela()                       # a boca fica 69 px acima do centro; o fundo, 127 px abaixo
ONDA = png(svg(64, 150,
               f'<path d="M 32 140 Q 8 112 32 84 Q 56 56 32 28 Q 20 16 30 8" fill="none" stroke="{OUT}" '
               'stroke-width="17" stroke-linecap="round"/>'
               '<path d="M 32 140 Q 8 112 32 84 Q 56 56 32 28 Q 20 16 30 8" fill="none" stroke="#FFFFFF" '
               'stroke-width="8" stroke-linecap="round"/>'))


def vapor(q, t, cx, cy, forca=1.0, abre=70, escala=1.0):
    """Três fumacinhas subindo da boca da panela em (cx, cy)."""
    if forca <= 0.02:
        return
    for k in range(3):
        f = (t * 0.55 + k / 3) % 1.0
        x = cx + (k - 1) * abre * escala + 10 * math.sin(t * 3 + k * 2)
        y = cy - (70 + 120 * f) * escala
        _colar(q, ONDA, x, y, escala=(0.75 + 0.35 * f) * escala, alfa=forca * math.sin(math.pi * f))


# ---------------------------------------------------------------- a geladeira fechada (gancho)
GELADEIRA = png(svg(340, 730,
                    f'<rect x="8" y="8" width="320" height="694" rx="36" fill="{GEL}" stroke="{OUT}" stroke-width="8"/>'
                    f'<rect x="268" y="16" width="52" height="678" rx="22" fill="{GEL_ESC}" opacity="0.7"/>'
                    f'<path d="M 10 236 L 326 236" stroke="{OUT}" stroke-width="7"/>'
                    f'<rect x="34" y="96" width="20" height="110" rx="10" fill="{INOX}" stroke="{OUT}" stroke-width="5"/>'
                    f'<rect x="34" y="280" width="20" height="190" rx="10" fill="{INOX}" stroke="{OUT}" stroke-width="5"/>'
                    f'<rect x="58" y="700" width="40" height="22" rx="6" fill="{OUT}"/>'
                    f'<rect x="238" y="700" width="40" height="22" rx="6" fill="{OUT}"/>'
                    # o bilhete e os ímãs
                    f'<g transform="rotate(-6 200 330)"><rect x="140" y="290" width="120" height="96" rx="6" '
                    f'fill="#FFF6C9" stroke="{OUT}" stroke-width="4"/>'
                    + "".join(f'<path d="M 156 {y} L {244 - (y % 3) * 10} {y}" stroke="#C9B77A" stroke-width="5" '
                              'stroke-linecap="round"/>' for y in (322, 342, 362))
                    + f'<circle cx="200" cy="292" r="12" fill="{VERMELHO}" stroke="{OUT}" stroke-width="4"/></g>'
                    f'<circle cx="236" cy="130" r="16" fill="{AMARELO}" stroke="{OUT}" stroke-width="4"/>'
                    f'<circle cx="110" cy="560" r="14" fill="{AZUL}" stroke="{OUT}" stroke-width="4"/>'))
GELADEIRA_POS = (815, 958)

# a seta tracejada do panelão até a geladeira
_arco = "M 556 872 Q 596 640 676 730"
SETA_ARCO = png(tela_svg(
    f'<path d="{_arco}" fill="none" stroke="{OUT}" stroke-width="16" stroke-linecap="round" '
    'stroke-dasharray="2 30"/>'
    f'<path d="{_arco}" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" '
    'stroke-dasharray="2 30"/>'
    f'<path d="M 650 694 L 690 738 L 632 748 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" '
    'stroke-linejoin="round"/>'))


# ---------------------------------------------------------------- relógio (enche como um timer)
def _relogio(graus, cor="#FFB4A6"):
    r, c = 78, 95
    fatia = ""
    if graus >= 359.5:
        fatia = f'<circle cx="{c}" cy="{c}" r="{r - 6}" fill="{cor}"/>'
    elif graus > 0.5:
        a = math.radians(graus - 90)
        grande = 1 if graus > 180 else 0
        fatia = (f'<path d="M {c} {c} L {c} {c - r + 6} A {r - 6} {r - 6} 0 {grande} 1 '
                 f'{c + (r - 6) * math.cos(a):.1f} {c + (r - 6) * math.sin(a):.1f} Z" fill="{cor}"/>')
    marcas = "".join(
        f'<path d="M {c + (r - 16) * math.cos(math.radians(k * 30)):.1f} {c + (r - 16) * math.sin(math.radians(k * 30)):.1f} '
        f'L {c + (r - 6) * math.cos(math.radians(k * 30)):.1f} {c + (r - 6) * math.sin(math.radians(k * 30)):.1f}" '
        f'stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>' for k in range(12))
    a = math.radians(graus - 90)
    return png(svg(190, 190,
                   f'<circle cx="{c + 4}" cy="{c + 5}" r="{r}" fill="{OUT}"/>'
                   f'<circle cx="{c}" cy="{c}" r="{r}" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>'
                   + fatia + marcas
                   + f'<path d="M {c} {c} L {c + 52 * math.cos(a):.1f} {c + 52 * math.sin(a):.1f}" stroke="{OUT}" '
                   'stroke-width="9" stroke-linecap="round"/>'
                   f'<circle cx="{c}" cy="{c}" r="9" fill="{OUT}"/>'))


RELOGIO = [_relogio(15 * k) for k in range(25)]          # 0 a 360 graus, de 15 em 15


def relogio(q, t, x, y, graus, escala=1.0):
    _colar(q, RELOGIO[max(0, min(24, int(round(graus / 15))))], x, y, escala=escala)


# ---------------------------------------------------------------- as bactérias
def _bacteria(cor, feliz):
    pelos = "".join(
        f'<circle cx="{42 + 27 * math.cos(math.radians(a)):.1f}" cy="{42 + 27 * math.sin(math.radians(a)):.1f}" '
        f'r="7" fill="{cor}" stroke="{OUT}" stroke-width="4"/>' for a in range(0, 360, 45))
    boca = ('<path d="M 33 52 Q 42 60 51 52" fill="none" stroke="#1E2230" stroke-width="4" stroke-linecap="round"/>'
            if feliz else '<path d="M 33 55 L 51 51" stroke="#1E2230" stroke-width="4" stroke-linecap="round"/>')
    return png(svg(84, 84,
                   pelos + f'<circle cx="42" cy="42" r="25" fill="{cor}" stroke="{OUT}" stroke-width="5"/>'
                   '<ellipse cx="34" cy="38" rx="7" ry="8" fill="#FFFFFF"/>'
                   '<ellipse cx="50" cy="38" rx="7" ry="8" fill="#FFFFFF"/>'
                   '<circle cx="36" cy="40" r="3.6" fill="#1E2230"/><circle cx="52" cy="40" r="3.6" fill="#1E2230"/>'
                   '<path d="M 27 28 L 38 31 M 57 28 L 46 31" stroke="#1E2230" stroke-width="3.5" '
                   'stroke-linecap="round"/>' + boca
                   + '<ellipse cx="30" cy="27" rx="6" ry="3" fill="#FFFFFF" opacity="0.5"/>'))


BACT = [_bacteria(BACT_COR[0], True), _bacteria(BACT_COR[1], False)]

# ---------------------------------------------------------------- 1. o termômetro e a lupa
TERMO_X, TERMO_BULBO = 112, 1092


def _y_temp(graus):
    return 1040 - (graus + 10) * 3.727


TERMO = png(tela_svg(
    f'<rect x="{TERMO_X - 34}" y="{_y_temp(60):.0f}" width="68" height="{_y_temp(5) - _y_temp(60):.0f}" rx="14" '
    f'fill="{VERMELHO}" opacity="0.28"/>'
    f'<rect x="{TERMO_X - 24}" y="596" width="48" height="500" rx="24" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
    f'<circle cx="{TERMO_X}" cy="{TERMO_BULBO}" r="40" fill="{VERMELHO}" stroke="{OUT}" stroke-width="7"/>'
    + "".join(f'<path d="M {TERMO_X + 8} {_y_temp(g):.0f} L {TERMO_X + 22} {_y_temp(g):.0f}" stroke="{OUT}" '
              'stroke-width="4" stroke-linecap="round"/>' for g in range(0, 101, 10))
    + f'<circle cx="{TERMO_X - 12}" cy="{TERMO_BULBO - 14}" r="9" fill="#FFFFFF" opacity="0.6"/>'))
FAIXA = png(tela_svg(
    f'<rect x="{TERMO_X - 36}" y="{_y_temp(60):.0f}" width="72" height="{_y_temp(5) - _y_temp(60):.0f}" rx="16" '
    f'fill="none" stroke="{VERMELHO}" stroke-width="8"/>'))
TXT_60 = _texto("60°", 50, VERMELHO)
TXT_5 = _texto("5°", 50, VERMELHO)


def termometro(q, t, graus, faixa=None):
    q.alpha_composite(TERMO)
    with sobre(q) as d:
        y = _y_temp(graus)
        d.rounded_rectangle([TERMO_X - 11, y, TERMO_X + 11, TERMO_BULBO - 20], 11, fill=rgb(VERMELHO) + (255,))
    if faixa is not None and t >= faixa:
        pisca = 0.55 + 0.45 * math.cos((t - faixa) * 7) ** 2
        q.alpha_composite(com_alfa(FAIXA, pisca * clamp((t - faixa) / 0.2)))
        colar(q, TXT_60, TERMO_X + 92, _y_temp(60), escala=pop(t, faixa, 0.3, 2.2))
        colar(q, TXT_5, TERMO_X + 80, _y_temp(5), escala=pop(t, faixa + 0.15, 0.3, 2.2))


LUPA_C, LUPA_R = (790, 862), 160
LUPA_VIDRO = png(svg(2 * LUPA_R, 2 * LUPA_R,
                     f'<circle cx="{LUPA_R}" cy="{LUPA_R}" r="{LUPA_R - 4}" fill="#FFE2B8"/>'
                     + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFD08A" opacity="0.7"/>'
                               for x, y, r in ((90, 100, 28), (230, 90, 20), (250, 220, 34), (100, 240, 24),
                                               (170, 170, 14)))))
LUPA_ARO = png(svg(2 * LUPA_R + 150, 2 * LUPA_R + 150,
                   f'<path d="M {LUPA_R + 108} {LUPA_R + 108} L {LUPA_R + 190} {LUPA_R + 190}" stroke="{OUT}" '
                   'stroke-width="44" stroke-linecap="round"/>'
                   f'<path d="M {LUPA_R + 112} {LUPA_R + 112} L {LUPA_R + 186} {LUPA_R + 186}" stroke="#7A5AFD" '
                   'stroke-width="28" stroke-linecap="round"/>'
                   f'<circle cx="{LUPA_R}" cy="{LUPA_R}" r="{LUPA_R - 6}" fill="none" stroke="{OUT}" stroke-width="26"/>'
                   f'<circle cx="{LUPA_R}" cy="{LUPA_R}" r="{LUPA_R - 6}" fill="none" stroke="#B9C4D1" stroke-width="12"/>'
                   f'<path d="M {LUPA_R - 100} {LUPA_R - 70} Q {LUPA_R - 70} {LUPA_R - 110} {LUPA_R - 20} {LUPA_R - 120}" '
                   'fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" opacity="0.8"/>'))


def _geracoes():
    """Posições das bactérias na lupa: 1, 2, 4, 8 e 16 (cada uma se divide em duas)."""
    gens = [[(0.0, 0.0)]]
    desloc = ((62, 0), (0, 58), (38, 20), (-18, 32))
    for k, (dx, dy) in enumerate(desloc):
        nova = []
        for (x, y) in gens[-1]:
            nova += [(x - dx * 0.5, y - dy * 0.5), (x + dx * 0.5, y + dy * 0.5)]
        gens.append(nova)
    # espalha um pouco a última geração para caber no vidro
    return [[(x * (1.0 + 0.5 * (g >= 3)), y * (1.0 + 0.5 * (g >= 3))) for x, y in pos] for g, pos in enumerate(gens)]


GERACOES = _geracoes()
ESCALA_GER = (0.95, 0.85, 0.72, 0.6, 0.5)


def lupa(q, t, t_ab, tempos):
    """A lupa entra em t_ab; as bactérias se dividem nos instantes de `tempos` (1 → 2 → 4 → 8 → 16)."""
    e = pop(t, t_ab, 0.35, 2.0)
    if e <= 0.01:
        return
    cx, cy = LUPA_C
    camada = Image.new("RGBA", LUPA_VIDRO.size, (0, 0, 0, 0))
    camada.alpha_composite(LUPA_VIDRO)
    g = sum(1 for tk in tempos if t >= tk)
    u = 1.0
    if g > 0:
        u = ease_out_back(clamp((t - tempos[g - 1]) / 0.35), 1.6)
    for i, (x, y) in enumerate(GERACOES[g]):
        if g > 0:
            px, py = GERACOES[g - 1][i // 2]
            x, y = lerp(px, x, u), lerp(py, y, u)
        esc_b = lerp(ESCALA_GER[max(g - 1, 0)], ESCALA_GER[g], clamp(u))
        img = BACT[i % 2]
        colar(camada, img, LUPA_R + x, LUPA_R + y, escala=esc_b * pop(t, t_ab + 0.25, 0.3, 2.0),
              rot=12 * math.sin(t * 4 + i))
    mascara = Image.new("L", camada.size, 0)
    ImageDraw.Draw(mascara).ellipse([6, 6, camada.width - 6, camada.height - 6], fill=255)
    camada.putalpha(Image.fromarray(np.minimum(np.asarray(camada.getchannel("A")), np.asarray(mascara))))
    colar(q, camada, cx, cy, escala=e)
    colar(q, LUPA_ARO, cx + 75 * e, cy + 75 * e, escala=e)


def cone_da_lupa(q, t, t_ab, de=(470, 900)):
    """As duas linhas tracejadas que ligam a sopa à lupa."""
    a = clamp((t - t_ab) / 0.3)
    if a <= 0.01:
        return
    with sobre(q) as d:
        cor = OUTC + (int(150 * a),)
        for alvo in ((LUPA_C[0] - 120, LUPA_C[1] - 106), (LUPA_C[0] - 120, LUPA_C[1] + 106)):
            for k in range(14):
                u0, u1 = k / 14, (k + 0.55) / 14
                d.line([(lerp(de[0], alvo[0], u0), lerp(de[1], alvo[1], u0)),
                        (lerp(de[0], alvo[0], u1), lerp(de[1], alvo[1], u1))], fill=cor, width=5)
        d.ellipse([de[0] - 16, de[1] - 9, de[0] + 16, de[1] + 9], outline=OUTC + (int(200 * a),), width=5)


TXT_20MIN = _texto("20 MIN", 46, LARANJA)

# ---------------------------------------------------------------- 2. a conta: a grade das 64 bactérias
GRADE_X, GRADE_Y, CELULA = 393, 634, 66
_celulas = [(i, j) for j in range(8) for i in range(8)]
_celulas.sort(key=lambda c: ((c[0] - 3.5) ** 2 + (c[1] - 3.5) ** 2, math.atan2(c[1] - 3.5, c[0] - 3.5)))
ORDEM = _celulas
NUMEROS = {n: _texto(str(n), 120, VERMELHO) for n in (1, 2, 4, 8, 16, 32, 64)}
TXT_X2 = _texto("×2", 58, LARANJA)
TXT_2H, TXT_1H = _texto("2 H", 64, ROXO), _texto("1 H", 64, VERMELHO)
GRADE_FUNDO = png(svg(8 * CELULA + 40, 8 * CELULA + 40,
                      f'<rect x="6" y="6" width="{8 * CELULA + 28}" height="{8 * CELULA + 28}" rx="30" fill="#FFFFFF" '
                      f'stroke="{OUT}" stroke-width="7" opacity="0.92"/>'
                      + "".join(f'<circle cx="{20 + CELULA * i + CELULA / 2}" cy="{20 + CELULA * j + CELULA / 2}" '
                                'r="5" fill="#E3E9EF"/>' for i in range(8) for j in range(8))))
SOL = png(svg(170, 170,
              "".join(f'<path d="M {85 + 50 * math.cos(math.radians(a)):.1f} {85 + 50 * math.sin(math.radians(a)):.1f} '
                      f'L {85 + 78 * math.cos(math.radians(a)):.1f} {85 + 78 * math.sin(math.radians(a)):.1f}" '
                      f'stroke="{OUT}" stroke-width="15" stroke-linecap="round"/>'
                      f'<path d="M {85 + 50 * math.cos(math.radians(a)):.1f} {85 + 50 * math.sin(math.radians(a)):.1f} '
                      f'L {85 + 78 * math.cos(math.radians(a)):.1f} {85 + 78 * math.sin(math.radians(a)):.1f}" '
                      f'stroke="{AMARELO}" stroke-width="7" stroke-linecap="round"/>' for a in range(0, 360, 36))
              + f'<circle cx="85" cy="85" r="46" fill="{AMARELO}" stroke="{OUT}" stroke-width="7"/>'
              '<path d="M 68 92 Q 85 106 102 92" fill="none" stroke="#1E2230" stroke-width="5" stroke-linecap="round"/>'
              '<circle cx="70" cy="76" r="5" fill="#1E2230"/><circle cx="100" cy="76" r="5" fill="#1E2230"/>'))
TXT_32 = _texto("+32°", 60, LARANJA)


def grade(q, t, tempos):
    """A grade 8 x 8: em cada instante de `tempos`, o número de bactérias dobra (até 64)."""
    colar(q, GRADE_FUNDO, GRADE_X + 3.5 * CELULA, GRADE_Y + 3.5 * CELULA, escala=pop(t, tempos[0] - 0.4, 0.3, 1.8))
    g = sum(1 for tk in tempos[1:] if t >= tk)
    n = 2 ** g
    for idx in range(n):
        i, j = ORDEM[idx]
        nasc = tempos[max(0, int(math.log2(idx))) + 1] if idx > 0 else tempos[0]
        img = BACT[(i + j) % 2]
        colar(q, img, GRADE_X + CELULA * i, GRADE_Y + CELULA * j,
              escala=0.74 * pop(t, nasc + 0.03 * (idx % 7), 0.28, 2.4), rot=10 * math.sin(t * 5 + idx))
    return n


# ---------------------------------------------------------------- 3 e 4. a geladeira aberta, em corte
GEL_X0, GEL_X1, GEL_Y0, GEL_Y1 = 410, 930, 548, 1176
GELADEIRA_ABERTA = png(tela_svg(
    f'<rect x="{GEL_X0 + 6}" y="{GEL_Y0 + 8}" width="{GEL_X1 - GEL_X0}" height="{GEL_Y1 - GEL_Y0}" rx="30" '
    f'fill="{OUT}"/>'
    f'<rect x="{GEL_X0}" y="{GEL_Y0}" width="{GEL_X1 - GEL_X0}" height="{GEL_Y1 - GEL_Y0}" rx="30" fill="{GEL}" '
    f'stroke="{OUT}" stroke-width="8"/>'
    f'<rect x="{GEL_X0 + 30}" y="{GEL_Y0 + 30}" width="{GEL_X1 - GEL_X0 - 60}" height="{GEL_Y1 - GEL_Y0 - 64}" '
    f'rx="16" fill="url(#dentro)" stroke="{OUT}" stroke-width="5"/>'
    f'<ellipse cx="{(GEL_X0 + GEL_X1) / 2}" cy="{GEL_Y0 + 40}" rx="150" ry="40" fill="#FFFFFF" opacity="0.7"/>'
    f'<rect x="{(GEL_X0 + GEL_X1) / 2 - 44}" y="{GEL_Y0 + 32}" width="88" height="14" rx="7" fill="#FFF3B0" '
    f'stroke="{OUT}" stroke-width="3"/>'
    # a porta aberta, à direita
    f'<path d="M {GEL_X1 - 4} {GEL_Y0 + 6} L 1040 {GEL_Y0 + 52} L 1040 {GEL_Y1 - 46} L {GEL_X1 - 4} {GEL_Y1 - 4} Z" '
    f'fill="{GEL_ESC}" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    + "".join(f'<path d="M {GEL_X1 + 8} {y} L 1028 {y + 18}" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
              for y in (760, 960))
    + f'<rect x="958" y="882" width="26" height="74" rx="10" fill="{VERDE}" stroke="{OUT}" stroke-width="4"/>'
    f'<rect x="992" y="900" width="24" height="62" rx="10" fill="{LARANJA}" stroke="{OUT}" stroke-width="4"/>'
    f'<rect x="{GEL_X0 + 50}" y="{GEL_Y1 - 2}" width="44" height="18" rx="5" fill="{OUT}"/>'
    f'<rect x="{GEL_X1 - 94}" y="{GEL_Y1 - 2}" width="44" height="18" rx="5" fill="{OUT}"/>',
    '<linearGradient id="dentro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4FBFF"/>'
    f'<stop offset="1" stop-color="{GEL_DENTRO}"/></linearGradient>'))
PRATELEIRA = png(svg(470, 22,
                     f'<rect x="4" y="4" width="462" height="14" rx="6" fill="#CFE8F7" stroke="{OUT}" stroke-width="5"/>'
                     '<path d="M 20 9 L 440 9" stroke="#FFFFFF" stroke-width="3" opacity="0.9"/>'))
GEL_CX = (GEL_X0 + GEL_X1) / 2                       # 670


def geladeira_aberta(q, prateleiras, alfa=1.0):
    if alfa >= 0.99:
        q.alpha_composite(GELADEIRA_ABERTA)
        for y in prateleiras:
            colar(q, PRATELEIRA, GEL_CX, y)
    else:
        cena = GELADEIRA_ABERTA.copy()
        for y in prateleiras:
            colar(cena, PRATELEIRA, GEL_CX, y)
        q.alpha_composite(com_alfa(cena, alfa))


# o panelão em corte: as camadas de fora esfriam antes; o meio demora
VEL_PANELAO = (2.6, 1.6, 1.0, 0.6, 0.35, 0.2)


def _corte(u):
    w, h = 360, 270
    camadas = ""
    for i, v in enumerate(VEL_PANELAO):
        ix, iy = 20 * i, 11 * i
        cor = _cor_temp(1 - u * v)
        camadas += (f'<rect x="{36 + ix}" y="{74 + iy}" width="{288 - 2 * ix}" height="{166 - 2 * iy}" '
                    f'rx="{max(8, 30 - 4 * i)}" fill="{cor}"/>')
    paredes = "M 24 48 L 24 222 Q 24 256 58 256 L 302 256 Q 336 256 336 222 L 336 48"
    return png(svg(w, h,
                   f'<rect x="30" y="68" width="300" height="180" rx="30" fill="#FFFFFF"/>' + camadas
                   + f'<path d="M 36 76 L 324 76" stroke="#FFFFFF" stroke-width="4" opacity="0.6"/>'
                   f'<path d="{paredes}" fill="none" stroke="{OUT}" stroke-width="24" stroke-linejoin="round"/>'
                   f'<path d="{paredes}" fill="none" stroke="{INOX}" stroke-width="11" stroke-linejoin="round"/>'
                   f'<rect x="-6" y="62" width="44" height="26" rx="12" fill="#4F5A6B" stroke="{OUT}" stroke-width="6"/>'
                   f'<rect x="322" y="62" width="44" height="26" rx="12" fill="#4F5A6B" stroke="{OUT}" stroke-width="6"/>'
                   f'<path d="M 14 46 L 346 46" stroke="{OUT}" stroke-width="12" stroke-linecap="round"/>'
                   f'<path d="M 14 46 L 346 46" stroke="#9AA6B4" stroke-width="5" stroke-linecap="round"/>'))


CORTE = [_corte(k / 20) for k in range(21)]


def _pote(u, tampa=False):
    """O pote raso em corte: esfria por igual, e rápido."""
    cor = _cor_temp(1 - u)
    borda = "M 14 24 L 20 80 Q 22 92 36 92 L 264 92 Q 278 92 280 80 L 286 24"
    s = (f'<path d="{borda} Z" fill="#FFFFFF" opacity="0.85"/>'
         f'<path d="M 21 44 L 25 78 Q 27 86 38 86 L 262 86 Q 273 86 275 78 L 279 44 Z" fill="{cor}"/>'
         f'<path d="M 21 44 L 279 44" stroke="#FFFFFF" stroke-width="4" opacity="0.6"/>'
         f'<path d="{borda}" fill="none" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
         f'<path d="M 4 24 L 296 24" stroke="{OUT}" stroke-width="10" stroke-linecap="round"/>'
         '<path d="M 4 24 L 296 24" stroke="#EAF4FB" stroke-width="4" stroke-linecap="round"/>'
         '<path d="M 40 56 L 40 76" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.7"/>')
    return png(svg(300, 100, s))


POTE = [_pote(k / 12) for k in range(13)]
TAMPA_POTE = png(svg(316, 34,
                     f'<rect x="4" y="8" width="308" height="20" rx="10" fill="{AZUL}" stroke="{OUT}" stroke-width="6"/>'
                     f'<rect x="138" y="2" width="40" height="12" rx="6" fill="{AZUL}" stroke="{OUT}" stroke-width="5"/>'))
POTE_Y = (699, 891, 1092)                            # centro de cada pote, em cima das prateleiras e do fundo
CALENDARIO = png(svg(220, 230,
                     f'<rect x="12" y="16" width="200" height="206" rx="24" fill="{OUT}"/>'
                     f'<rect x="6" y="10" width="200" height="206" rx="24" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
                     f'<path d="M 6 34 Q 6 10 30 10 L 182 10 Q 206 10 206 34 L 206 64 L 6 64 Z" fill="{VERMELHO}" '
                     f'stroke="{OUT}" stroke-width="7"/>'
                     f'<rect x="50" y="0" width="16" height="34" rx="8" fill="{CINZA}" stroke="{OUT}" stroke-width="4"/>'
                     f'<rect x="146" y="0" width="16" height="34" rx="8" fill="{CINZA}" stroke="{OUT}" stroke-width="4"/>'
                     f'<text x="106" y="150" font-family="Luckiest Guy" font-size="96" fill="{OUT}" '
                     'text-anchor="middle">3</text>'
                     f'<text x="106" y="196" font-family="Luckiest Guy" font-size="40" fill="{VERMELHO}" '
                     'text-anchor="middle">DIAS</text>'))


def _voo(t, t0, de, para, dur=0.55, alto=160):
    """Posição de algo que voa de `de` para `para` num arco, entre t0 e t0 + dur."""
    u = ease_in_out(clamp((t - t0) / dur))
    x = lerp(de[0], para[0], u)
    y = lerp(de[1], para[1], u) - alto * math.sin(math.pi * u)
    return x, y, u


# ---------------------------------------------------------------- gancho: o panelão fumegando e a geladeira
PANELA_GANCHO = (450, 1019)


def gancho(q, t, c):
    q.alpha_composite(PIA)
    colar(q, GELADEIRA, *GELADEIRA_POS, escala=0.86)
    colar(q, PANELA, *PANELA_GANCHO)
    vapor(q, t, PANELA_GANCHO[0], PANELA_GANCHO[1] - 69)
    q.alpha_composite(SETA_ARCO)
    colar(q, PERGUNTA, 604, 676, escala=0.95 + 0.06 * math.sin(t * 5), rot=-8)
    a = janela(t, T("deixar") - 0.1, S[1] - 0.3, 0.15, 0.2)
    if a > 0.01:
        relogio(q, t, 220, 800, (t - T("deixar")) * 300 % 360, escala=0.75 * a)
    a = janela(t, T("esfriando") - 0.05, S[1] - 0.3, 0.15, 0.2)
    if a > 0.01:
        colar(q, XIS, 292, 742, escala=0.45 * pop(t, T("esfriando") - 0.05, 0.3, 2.4) * a)


# ---------------------------------------------------------------- 1. fora da geladeira: a zona de perigo
PANELA_P1 = (434, 1019)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tci, tba = c.t("cinco"), c.t("bactérias")
    tmu, tra, tdo, tvi, tmi = c.t("multiplicam"), c.t("rápido"), c.t("dobrar"), c.t("vinte"), c.t("minutos")
    esfria = ease_in_out(clamp((t - c.ini) / max(c.fim - c.ini, 1.0)))
    termometro(q, t, lerp(92, 30, esfria), faixa=tci)
    colar(q, PANELA, *PANELA_P1)
    vapor(q, t, PANELA_P1[0], PANELA_P1[1] - 69, forca=1 - 0.75 * esfria)
    cone_da_lupa(q, t, tba - 0.3, de=(PANELA_P1[0] + 40, PANELA_P1[1] - 69))
    lupa(q, t, tba - 0.3, (tmu, tra, tdo, tmi))
    if t >= tvi - 0.2:
        e = pop(t, tvi - 0.2, 0.3, 2.2)
        relogio(q, t, 640, 640, (t - tvi) * 360 / 1.4 % 360, escala=0.62 * e)
        colar(q, TXT_20MIN, 806, 640, escala=e)


# ---------------------------------------------------------------- 2. a conta: 1 vira 64 em 2 horas
def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tdu, tse, tss, tre = c.t("duas"), c.t("seis"), c.t("sessenta"), c.t("regra")
    ttr, tum = c.t("trinta"), c.t("uma#2")
    # o relógio enche as 2 horas enquanto a grade dobra 6 vezes
    passos = [tse - 0.15] + [lerp(tse + 0.1, tss + 0.15, k / 5) for k in range(6)]
    graus = 360 * clamp((t - passos[0]) / max(passos[-1] - passos[0], 0.5))
    if t >= tum:
        graus = 360 - 180 * ease_in_out(clamp((t - tum) / 0.4))
    e = pop(t, tdu - 0.1, 0.3, 2.0)
    relogio(q, t, 175, 680, graus, escala=0.95 * e)
    if t < tum + 0.2:
        colar(q, TXT_2H, 175, 812, escala=popout(t, tdu, tum, 0.2) * (1 + 0.08 * janela(t, tre, tre + 0.6, 0.1, 0.3)))
    if t >= tum:
        colar(q, TXT_1H, 175, 812, escala=pop(t, tum, 0.3, 2.4))
    n = grade(q, t, passos)
    if t >= passos[0]:
        g = sum(1 for tk in passos[1:] if t >= tk)
        tg = passos[g] if g > 0 else passos[0]
        colar(q, NUMEROS[2 ** g], 175, 960, escala=pop(t, tg, 0.25, 2.6) * (1 + 0.07 * janela(t, tss, tss + 0.8)))
        if 0 < g and t < tg + 0.45:
            colar(q, TXT_X2, 300, 900, escala=pop(t, tg, 0.2, 2.4) * (1 - clamp((t - tg - 0.3) / 0.15)))
    if t >= ttr - 0.1:
        colar(q, SOL, 150, 1110, escala=0.8 * pop(t, ttr - 0.1, 0.3, 2.2), rot=(t - ttr) * 30)
        colar(q, TXT_32, 290, 1110, escala=pop(t, ttr + 0.15, 0.3, 2.2))


# ---------------------------------------------------------------- 3. pode quente, sim: o panelão demora
PANELA_FORA, PANELA_DENTRO = (215, 1012), (GEL_CX, 1012)


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tgu, tsi, tpa, tde, tdn = c.t("guardar"), c.t("sim"), c.t("panelão"), c.t("demora"), c.t("dentro")
    geladeira_aberta(q, (812,))
    x, y, u = _voo(t, tgu - 0.1, PANELA_FORA, PANELA_DENTRO, dur=0.6, alto=60)
    frio = clamp((t - tde) / max(c.fim - tde - 0.2, 1.0)) if t >= tde else 0.0
    pulsa = 1 + 0.05 * math.sin(math.pi * clamp((t - tpa) / 0.35)) if t >= tpa else 1.0
    colar(q, CORTE[int(round(frio * 20))], x, y, escala=pulsa)
    vapor(q, t, x, y - 70, forca=1 - clamp((t - tgu) / 1.2), abre=60, escala=0.8)
    if t >= tsi - 0.05:
        colar(q, CERTO, GEL_CX + 150, 920, escala=0.5 * popout(t, tsi - 0.05, tpa + 0.4, 0.2))
    if t >= tde - 0.1:
        relogio(q, t, 210, 700, (t - tde) * 520 % 360, escala=0.8 * pop(t, tde - 0.1, 0.3, 2.0))


# ---------------------------------------------------------------- 4. o certo: potes rasos, tampa e 3 dias
def passo_4(q, t, c):
    q.alpha_composite(VEU)
    tdi, tta, tgu, ttr = c.t("divida"), c.t("tampe"), c.t("guarde"), c.t("três")
    t_enq = c.t("você") - 0.3
    sai = 1 - clamp((t - t_enq) / 0.3)            # na enquete, a cozinha sai de cena
    if sai > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        geladeira_aberta(cena, (760, 952))
        if t < tdi + 0.3:
            e = popout(t, c.ini - 1, tdi, 0.25)
            colar(cena, PANELA, 215, 1019, escala=e)
            vapor(cena, t, 215, 950, forca=e)
        frio = ease_out_cubic(clamp((t - tgu) / 1.3)) if t >= tgu else 0.0
        for k, yk in enumerate(POTE_Y):
            t0 = tdi - 0.05 + 0.14 * k
            if t < t0:
                continue
            x, y, u = _voo(t, t0, (215, 960), (GEL_CX, yk), dur=0.55, alto=120 - 40 * k)
            _colar(cena, POTE[int(round(frio * 12))], x, y, escala=lerp(0.4, 1.0, u))
            ttk = tta + 0.12 * k
            if t >= ttk - 0.25:
                cai = ease_out_back(clamp((t - ttk + 0.25) / 0.3), 1.8)
                colar(cena, TAMPA_POTE, x, y - 40 - 70 * (1 - cai), escala=clamp(cai * 1.2))
            if frio > 0.95:
                colar(cena, CERTO, GEL_CX + 178, yk - 6, escala=0.32 * pop(t, tgu + 1.25 + 0.1 * k, 0.3, 2.4))
        if t >= tgu:
            for k, yk in enumerate(POTE_Y):
                brilhos(cena, t, tgu + 0.15 * k, (GEL_CX, yk), n=4, raio=(60, 150), semente=11 + k, dur=0.8)
        if t >= ttr - 0.15:
            colar(cena, CALENDARIO, 215, 960, escala=pop(t, ttr - 0.15, 0.3, 2.2), rot=-6)
        q.alpha_composite(cena if sai > 0.99 else com_alfa(cena, sai))
    if t >= t_enq:
        e = pop(t, t_enq + 0.1, 0.35, 2.0)
        balanca = 4 * math.sin((t - t_enq) * 5)
        colar(q, PANELA, 540, 625 + 6 * math.sin((t - t_enq) * 4), escala=0.42 * e, rot=balanca)
        vapor(q, t, 540, 596, forca=e, abre=40, escala=0.45)


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    por(sizzle(1.6, 0.012), 0.05)                         # a sopa fumegando, no gancho
    for k in range(5):
        por(tick(0.022), T("horas") + 0.13 * k)
    por(buzzer(0.22, 0.02), T("erro"))
    por(sizzle(1.4, 0.01), S["fim"] + 0.05)
    # 1. o termômetro, a lupa e as bactérias se dividindo
    por(zip_(0.7, 1500, 500, 0.022), p1.ini + 0.1)
    por(ping(0.035), p1.t("cinco"))
    por(whoomp(0.03), p1.t("bactérias") - 0.3)
    por(plop(0.045), p1.t("bactérias"))
    for k, palavra in enumerate(("multiplicam", "rápido", "dobrar", "minutos")):
        por(blip(500 + 160 * k, 700 + 160 * k, 0.08, 0.03), p1.t(palavra))
    for k in range(4):
        por(tick(0.02), p1.t("vinte") + 0.18 * k)
    # 2. o relógio e a grade dobrando até 64
    tse, tss = p2.t("seis"), p2.t("sessenta")
    for k in range(6):
        t0 = tse + 0.1 + (tss + 0.15 - tse - 0.1) * k / 5
        por(blip(420 + 120 * k, 560 + 120 * k, 0.07, 0.028), t0)
        por(tick(0.02), t0 + 0.05)
    por(womp(0.04), tss + 0.2)
    por(shimmer(0.8, 0.03), p2.t("trinta"))
    por(click(0.06), p2.t("uma#2"))
    # 3. o panelão entrando na geladeira e o relógio girando
    por(hum(1.6, 0.012), p3.ini + 0.1)
    por(whoomp(0.035), p3.t("guardar"))
    por(thump(0.05, 80), p3.t("guardar") + 0.45)
    por(ping(0.04), p3.t("sim"))
    for k in range(8):
        por(tick(0.02), p3.t("demora") + 0.16 * k)
    # 4. os potes voando, as tampas, o frio e o calendário
    for k in range(3):
        por(plop(0.045, 760 - 80 * k, 220), p4.t("divida") + 0.14 * k + 0.45)
        por(click(0.06), p4.t("tampe") + 0.12 * k)
    por(shimmer(1.0, 0.03), p4.t("guarde"))
    por(ding2(0.045), p4.t("três"))
