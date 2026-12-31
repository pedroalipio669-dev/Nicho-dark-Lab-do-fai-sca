"""Desenhos do vídeo "A rolha do espumante pode machucar o olho?".

Cenário: a festa da virada em casa, ainda clara: a parede creme e rosa com confete, as bandeirinhas, o
relógio quase meia-noite e a mesa com a toalha lilás. O gancho é a capa: a garrafa aberta, a rolha voando com
as linhas de velocidade e a placa dos 80 km/h, e o olho grande na mira dela; no "desviar", o olho tenta
fechar e treme (o fim repete o gancho, para o loop). Nos passos: 1, a garrafa com as bolhas e as setas da
pressão empurrando a rolha, o manômetro da garrafa subindo até 90 libras, o sinal de maior e o manômetro do
pneu, mais baixo, com o pneu; 2, a rolha voando em câmera lenta até o olho, o painel que conta de 0,00 a 0,05
segundo, a régua de 1,1 metro (22 m/s vezes 0,05 s) e a pálpebra que fecha tarde demais; 3, a tabela de letras
do oftalmologista e o olho em corte, com o sangramento na frente, a retina que descola e o olho riscado; 4, a
garrafa no balde de gelo com o termômetro, o "não sacuda", o pano caindo na rolha, a garrafa inclinada a 45
graus para longe das pessoas e a seta de girar a garrafa, com o certo; na enquete, a garrafinha pulando em
cima do cartão.
"""

PAREDE0, PAREDE1 = "#FFF1E4", "#FCE3F0"
MESA, MESA_ESC = "#DCD0F7", "#C9B8F0"
VIDRO, VIDRO_ESC = "#2F7A55", "#1F5A3E"
DOURADO, DOURADO_ESC = "#F6C84C", "#D39A1F"
CORTICA, CORTICA_ESC = "#EBC995", "#C99A5E"
PELE, IRIS, ARAME = "#F6C9A6", "#8A5A2E", "#8E96A3"
VERDE_H, AMARELO_H, VERMELHO_H = "#3BB273", "#F7C548", "#E8453C"
CERTO, XIS, BRILHO, PERGUNTA, TERMO = ICONE["certo"], ICONE["x"], ICONE["brilho"], ICONE["pergunta"], ICONE["termometro"]


def _texto(txt, fs, cor):
    """Um texto em Luckiest Guy, com a sombra escura do design."""
    w = luckiest(fs).getlength(txt) + 18
    s = (f'<text x="{w / 2 + 3:.1f}" y="{fs + 7}" font-family="Luckiest Guy" font-size="{fs}" fill="{OUT}" '
         f'text-anchor="middle">{esc(txt)}</text>'
         f'<text x="{w / 2:.1f}" y="{fs + 3}" font-family="Luckiest Guy" font-size="{fs}" fill="{cor}" '
         f'stroke="{OUT}" stroke-width="2" text-anchor="middle">{esc(txt)}</text>')
    return png(svg(w + 6, fs + 16, s))


def _etiqueta(txt, fs, fundo, cor="#FFFFFF"):
    """Uma pílula colorida com o texto branco (os nomes e os valores dos desenhos)."""
    w = luckiest(fs).getlength(txt) + 44
    h = fs + 26
    s = (f'<rect x="8" y="9" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{OUT}"/>'
         f'<rect x="3" y="3" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fundo}" stroke="{OUT}" stroke-width="6"/>'
         f'<text x="{3 + w / 2:.1f}" y="{3 + h / 2 + fs * 0.37:.1f}" font-family="Luckiest Guy" font-size="{fs}" '
         f'fill="{cor}" text-anchor="middle">{esc(txt)}</text>')
    return png(svg(w + 16, h + 16, s))


def _colar(q, img, x, y, escala=1.0, rot=0.0, alfa=1.0):
    """colar() que ignora a peça apagada ou do tamanho de um ponto."""
    if escala <= 0.01 or alfa <= 0.01:
        return
    colar(q, img, x, y, escala=escala, rot=rot, alfa=alfa)


def _u(t):
    """O relógio dos movimentos que não param (bolhas, brilhos, balanço). No fim, conta até o fim do vídeo,
    para o último quadro emendar no primeiro (o loop)."""
    return t - FIM if t >= S["fim"] else t


def _bez(p0, c, p1, u):
    m = 1 - u
    return m * m * p0[0] + 2 * m * u * c[0] + u * u * p1[0], m * m * p0[1] + 2 * m * u * c[1] + u * u * p1[1]


# ---------------------------------------------------------------- fundo: a festa da virada
def _confete():
    rnd = random.Random(31)
    cores = ("#F6C84C", "#FF8FBF", "#8EC5FF", "#B49CFF", "#8EE0B5", "#FFB27A")
    s = ""
    for _ in range(70):
        x, y, cor = rnd.uniform(10, 1070), rnd.uniform(30, 1040), rnd.choice(cores)
        if rnd.random() < 0.55:
            w, h, a = rnd.uniform(11, 19), rnd.uniform(5, 8), rnd.uniform(0, 180)
            s += (f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" '
                  f'fill="{cor}" opacity="0.55" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>')
        else:
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(4, 7):.1f}" fill="{cor}" opacity="0.5"/>'
    return s


def _bandeirinhas(p0, c, p1, n):
    cores = ("#F6C84C", "#FF9EC7", "#9CCBFF", "#C3B0FF", "#9BE3BF")
    s = f'<path d="M {p0[0]} {p0[1]} Q {c[0]} {c[1]} {p1[0]} {p1[1]}" fill="none" stroke="#B9A6D9" stroke-width="4"/>'
    for i in range(n):
        x, y = _bez(p0, c, p1, (i + 0.5) / n)
        s += (f'<path d="M {x - 22:.1f} {y:.1f} L {x + 22:.1f} {y:.1f} L {x:.1f} {y + 44:.1f} Z" '
              f'fill="{cores[i % len(cores)]}" opacity="0.85"/>')
    return s


def _relogio(cx=540, cy=150, r=82):
    """O relógio da parede às 23h55."""
    s = (f'<circle cx="{cx + 6}" cy="{cy + 6}" r="{r}" fill="{OUT}" opacity="0.25"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{DOURADO_ESC}" stroke-width="10"/>')
    for k in range(12):
        a = math.radians(k * 30 - 90)
        r0 = r - (24 if k % 3 == 0 else 18)
        s += (f'<path d="M {cx + (r - 12) * math.cos(a):.1f} {cy + (r - 12) * math.sin(a):.1f} '
              f'L {cx + r0 * math.cos(a):.1f} {cy + r0 * math.sin(a):.1f}" stroke="{OUT}" '
              f'stroke-width="{6 if k % 3 == 0 else 3}" stroke-linecap="round" opacity="0.7"/>')
    for ang, comp, larg in ((-92.5, 0.5, 9), (-120, 0.72, 6)):
        a = math.radians(ang)
        s += (f'<path d="M {cx} {cy} L {cx + comp * r * math.cos(a):.1f} {cy + comp * r * math.sin(a):.1f}" '
              f'stroke="{OUT}" stroke-width="{larg}" stroke-linecap="round"/>')
    return s + f'<circle cx="{cx}" cy="{cy}" r="8" fill="{VERMELHO}"/>'


FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="url(#parede)"/>' + _confete()
    + _bandeirinhas((-10, 60), (230, 170), (448, 120), 6) + _bandeirinhas((632, 120), (850, 170), (1090, 60), 6)
    + _relogio()
    + f'<rect x="0" y="1066" width="1080" height="854" fill="{MESA}"/>'
    + "".join(f'<path d="M {x} 1100 L {x - 16} 1920" stroke="{MESA_ESC}" stroke-width="12" opacity="0.6"/>'
              for x in range(90, 1080, 180))
    + f'<rect x="0" y="1062" width="1080" height="16" fill="{DOURADO}"/>'
    f'<path d="M 0 1062 L 1080 1062" stroke="{OUT}" stroke-width="5" opacity="0.35"/>',
    f'<linearGradient id="parede" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAREDE0}"/>'
    f'<stop offset="0.56" stop-color="{PAREDE1}"/></linearGradient>')


def brilhar(q, u, pontos, tam=0.4):
    """Estrelinhas piscando: pontos = [(x, y, fase)]."""
    for x, y, fase in pontos:
        f = 0.5 + 0.5 * math.sin(u * 3.4 + fase * 6.28)
        _colar(q, BRILHO, x, y, escala=tam * (0.7 + 0.5 * f), alfa=0.35 + 0.6 * f, rot=u * 40)


# ---------------------------------------------------------------- a garrafa, a rolha e o pano
GW, GH = 200, 600                     # tamanho da peça; o centro (100, 300) é o ponto de colar
BOCA = (100, 46)                      # a boca da garrafa, nas medidas da peça
_CORPO = ("M 74 150 C 74 196 22 206 22 270 L 22 562 Q 22 592 52 592 L 148 592 Q 178 592 178 562 "
          "L 178 270 C 178 206 126 196 126 150 L 126 62 L 74 62 Z")
_FOLHA = ("M 68 46 L 132 46 L 132 150 C 132 162 136 172 142 182 L 130 176 L 120 186 L 110 176 L 100 186 "
          "L 90 176 L 80 186 L 70 176 L 58 182 C 64 172 68 162 68 150 Z")


def _estrela(cx, cy, r1, r2, cor, borda=4):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r1 if k % 2 == 0 else r2
        pts.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    return f'<path d="M {" L ".join(pts)} Z" fill="{cor}" stroke="{OUT}" stroke-width="{borda}" stroke-linejoin="round"/>'


def _garrafa(rolha=True, espuma=False):
    s = (f'<path d="{_CORPO}" fill="{OUT}" transform="translate(8 7)"/>'
         f'<path d="{_CORPO}" fill="{VIDRO}"/>'
         '<g clip-path="url(#vidro)">'
         '<rect x="32" y="240" width="18" height="330" rx="9" fill="#FFFFFF" opacity="0.25"/>'
         f'<rect x="148" y="200" width="40" height="400" fill="{VIDRO_ESC}" opacity="0.55"/></g>'
         f'<rect x="38" y="336" width="124" height="136" rx="24" fill="#FFF6E2" stroke="{DOURADO_ESC}" stroke-width="5"/>'
         + _estrela(100, 390, 30, 13, DOURADO)
         + f'<path d="M 62 434 L 138 434 M 72 452 L 128 452" stroke="{DOURADO_ESC}" stroke-width="6" stroke-linecap="round"/>'
         f'<path d="{_CORPO}" fill="none" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>')
    if rolha:
        s += (f'<rect x="64" y="10" width="72" height="48" rx="16" fill="{CORTICA}" stroke="{OUT}" stroke-width="6"/>'
              f'<path d="M 78 24 L 122 24 M 78 38 L 122 38" stroke="{CORTICA_ESC}" stroke-width="5" stroke-linecap="round"/>')
    s += (f'<path d="{_FOLHA}" fill="{DOURADO}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M 84 74 L 84 160 M 116 74 L 116 160" stroke="{DOURADO_ESC}" stroke-width="5" stroke-linecap="round"/>'
          f'<rect x="62" y="44" width="76" height="22" rx="10" fill="{DOURADO}" stroke="{OUT}" stroke-width="6"/>')
    if rolha:
        s += (f'<path d="M 72 50 L 78 18 M 128 50 L 122 18 M 100 12 L 100 46" stroke="{ARAME}" stroke-width="4" '
              'stroke-linecap="round"/>'
              f'<circle cx="142" cy="60" r="7" fill="none" stroke="{ARAME}" stroke-width="4"/>')
    if espuma:
        s += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" stroke="{OUT}" stroke-width="4"/>'
                     for x, y, r in ((84, 38, 15), (106, 28, 19), (124, 40, 13), (96, 12, 11)))
    return png(svg(GW, GH, s, f'<clipPath id="vidro"><path d="{_CORPO}"/></clipPath>'))


GARRAFA = _garrafa()
GARRAFA_ABERTA = _garrafa(rolha=False, espuma=True)
GARRAFA_SEM = _garrafa(rolha=False)
ROLHA = png(svg(100, 104,
                f'<rect x="30" y="46" width="48" height="56" rx="10" fill="{OUT}"/>'
                f'<rect x="26" y="42" width="48" height="56" rx="10" fill="{CORTICA_ESC}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M 36 64 L 64 64 M 36 80 L 64 80" stroke="{CORTICA}" stroke-width="4" stroke-linecap="round"/>'
                f'<rect x="10" y="8" width="80" height="44" rx="18" fill="{CORTICA}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M 26 22 L 74 22 M 26 36 L 74 36" stroke="{CORTICA_ESC}" stroke-width="5" stroke-linecap="round"/>'))
ROLHA_NA_BOCA = (100, 34)             # onde fica o centro da rolha, nas medidas da garrafa
LINHAS = png(svg(300, 150, "".join(
    f'<path d="M {x0} {y} L {x1} {y}" stroke="{OUT}" stroke-width="10" stroke-linecap="round" opacity="0.8"/>'
    for x0, x1, y in ((150, 270, 18), (40, 120, 30), (90, 260, 75), (20, 70, 75), (140, 250, 132)))))
BOLHA = png(svg(30, 30, '<circle cx="15" cy="15" r="10" fill="#FFFFFF" opacity="0.85" stroke="#CFEFE0" stroke-width="3"/>'))
SETA_CIMA = png(svg(70, 100, f'<path d="M 35 8 L 64 44 L 46 44 L 46 92 L 24 92 L 24 44 L 6 44 Z" fill="#FFFFFF" '
                             f'stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'))
_PANO = ("M 30 222 C 20 150 40 70 74 34 Q 110 0 146 34 C 180 70 200 150 190 222 L 166 206 L 142 226 "
         "L 118 206 L 94 226 L 70 206 L 48 226 Z")
PANO = png(svg(220, 240,
               f'<path d="{_PANO}" fill="{OUT}" transform="translate(6 6)"/>'
               f'<path d="{_PANO}" fill="#FFFFFF"/>'
               '<g clip-path="url(#pano)"><path d="M 0 150 L 220 150 M 0 174 L 220 174" stroke="#7FB6F0" stroke-width="10"/></g>'
               '<path d="M 82 62 C 72 120 66 170 64 208 M 138 62 C 148 120 154 170 156 208" fill="none" '
               'stroke="#D5DBEA" stroke-width="5" stroke-linecap="round"/>'
               f'<path d="{_PANO}" fill="none" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>',
               f'<clipPath id="pano"><path d="{_PANO}"/></clipPath>'))
PANO_NA_GARRAFA = (100, 106)          # onde fica o centro do pano, nas medidas da garrafa


def _no(cx, cy, escala, rot, ponto, centro=(GW / 2, GH / 2)):
    """Um ponto de uma peça (nas medidas dela) na tela, com a peça colada em (cx, cy), na escala e girada."""
    a = math.radians(rot)
    dx, dy = (ponto[0] - centro[0]) * escala, (ponto[1] - centro[1]) * escala
    return cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a)


def _garrafa_com_rolha(q, cx, cy, escala, rot=0.0, sobe=0.0, alfa=1.0):
    """A garrafa com a rolha solta por cima (a rolha antes, para o pescoço esconder a parte de dentro)."""
    rx, ry = _no(cx, cy, escala, rot, (ROLHA_NA_BOCA[0], ROLHA_NA_BOCA[1] - sobe))
    _colar(q, ROLHA, rx, ry, escala=escala * 0.82, rot=rot, alfa=alfa)
    _colar(q, GARRAFA_SEM, cx, cy, escala=escala, rot=rot, alfa=alfa)


# ---------------------------------------------------------------- o olho
_ALM = "M 16 112 Q 160 -12 304 112 Q 160 236 16 112 Z"


def _olho(fecha=0.0, dx=-16, dy=8):
    y = -12 + 248 * fecha
    s = (f'<path d="{_ALM}" fill="{OUT}" transform="translate(7 7)"/>'
         f'<path d="{_ALM}" fill="#FFFFFF"/>'
         '<g clip-path="url(#alm)">'
         f'<circle cx="{160 + dx}" cy="{112 + dy}" r="58" fill="{IRIS}" stroke="{OUT}" stroke-width="6"/>'
         f'<circle cx="{160 + dx}" cy="{112 + dy}" r="26" fill="{OUT}"/>'
         f'<circle cx="{172 + dx}" cy="{98 + dy}" r="11" fill="#FFFFFF"/>'
         f'<circle cx="{146 + dx}" cy="{128 + dy}" r="5" fill="#FFFFFF" opacity="0.8"/>'
         f'<path d="M 16 112 Q 160 -12 304 112 Q 160 {y:.1f} 16 112 Z" fill="{PELE}"/></g>'
         f'<path d="M 16 112 Q 160 {y:.1f} 304 112" fill="none" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
         f'<path d="{_ALM}" fill="none" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>')
    lado = -1 if fecha < 0.5 else 1
    for u in (0.3, 0.45, 0.6, 0.75):
        bx, by = _bez((16, 112), (160, y), (304, 112), u)
        s += (f'<path d="M {bx:.1f} {by:.1f} L {bx + (u - 0.52) * 34:.1f} {by + lado * 26:.1f}" stroke="{OUT}" '
              'stroke-width="6" stroke-linecap="round"/>')
    return png(svg(330, 250, s, f'<clipPath id="alm"><path d="{_ALM}"/></clipPath>'))


OLHOS = [_olho(k / 5) for k in range(6)]
OLHO_ALVO = (144, 120)                # a íris (olhando para a rolha), nas medidas da peça do olho (330x250)


def _olho_fechando(f):
    return OLHOS[int(round(clamp(f) * 5))]


OLHO_RISCADO = png(svg(236, 186,
                       f'<path d="M 14 92 Q 116 -6 218 92 Q 116 190 14 92 Z" fill="{OUT}" transform="translate(6 6)"/>'
                       f'<path d="M 14 92 Q 116 -6 218 92 Q 116 190 14 92 Z" fill="#E6E9EF" stroke="{OUT}" '
                       'stroke-width="7" stroke-linejoin="round"/>'
                       f'<circle cx="116" cy="92" r="36" fill="#9AA3B2" stroke="{OUT}" stroke-width="6"/>'
                       f'<circle cx="116" cy="92" r="15" fill="{OUT}"/>'
                       f'<path d="M 34 168 L 200 18" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
                       f'<path d="M 34 168 L 200 18" stroke="{VERMELHO_H}" stroke-width="14" stroke-linecap="round"/>'))


def _corte(sangue=False, descola=False):
    """O olho em corte, de lado: a córnea e a câmara da frente à esquerda, a retina no fundo, à direita."""
    cx, cy, r = 190, 165, 132
    rr = r - 22
    camara = f"M {cx - r + 30} {cy - 70} Q {cx - r - 70} {cy} {cx - r + 30} {cy + 70} Z"

    def arco(a0, a1):
        x0, y0 = cx + rr * math.cos(math.radians(a0)), cy + rr * math.sin(math.radians(a0))
        x1, y1 = cx + rr * math.cos(math.radians(a1)), cy + rr * math.sin(math.radians(a1))
        return f"M {x0:.1f} {y0:.1f} A {rr} {rr} 0 0 1 {x1:.1f} {y1:.1f}"

    ret = 'stroke="#EF7F72" stroke-width="16" fill="none" stroke-linecap="round"'
    s = (f'<circle cx="{cx + 7}" cy="{cy + 7}" r="{r}" fill="{OUT}"/>'
         f'<rect x="{cx + r - 14}" y="{cy - 17}" width="56" height="34" rx="10" fill="#F5B7A8" stroke="{OUT}" stroke-width="6"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r - 16}" fill="#F2F6FF"/>')
    if descola:
        p0 = (cx + rr * math.cos(math.radians(-32)), cy + rr * math.sin(math.radians(-32)))
        p1 = (cx + rr * math.cos(math.radians(32)), cy + rr * math.sin(math.radians(32)))
        s += (f'<path d="{arco(-75, -32)}" {ret}/><path d="{arco(32, 75)}" {ret}/>'
              f'<path d="M {p0[0]:.1f} {p0[1]:.1f} C {cx + 36} {cy - 44} {cx + 26} {cy + 52} {p1[0]:.1f} {p1[1]:.1f}" {ret}/>')
    else:
        s += f'<path d="{arco(-75, 75)}" {ret}/>'
    s += f'<path d="{camara}" fill="#DFF1FF" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
    if sangue:
        s += (f'<g clip-path="url(#camara)"><rect x="0" y="{cy - 6}" width="{cx - r + 30}" height="90" '
              f'fill="{VERMELHO_H}" opacity="0.85"/></g>'
              f'<path d="{camara}" fill="none" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>')
    s += (f'<path d="M {cx - r + 36} {cy - 64} L {cx - r + 36} {cy - 22} M {cx - r + 36} {cy + 22} '
          f'L {cx - r + 36} {cy + 64}" stroke="{IRIS}" stroke-width="14" stroke-linecap="round"/>'
          f'<ellipse cx="{cx - r + 60}" cy="{cy}" rx="18" ry="44" fill="#CFE8FF" stroke="{OUT}" stroke-width="5"/>')
    return png(svg(380, 330, s, f'<clipPath id="camara"><path d="{camara}"/></clipPath>'))


CORTE, CORTE_SANGUE, CORTE_DESCOLA = _corte(), _corte(sangue=True), _corte(sangue=True, descola=True)
CORTE_RETINA = (236, 168)             # o pedaço da retina que descolou, nas medidas da peça do corte (380x330)


def _tabela():
    s = (f'<rect x="14" y="14" width="210" height="292" rx="16" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="210" height="292" rx="16" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>')
    for txt, fs, y in (("E", 96, 100), ("F P", 54, 162), ("T O Z", 40, 214), ("L P E D", 30, 254), ("P E C F D", 22, 284)):
        s += (f'<text x="111" y="{y}" font-family="Fredoka" font-weight="700" font-size="{fs}" fill="{OUT}" '
              f'text-anchor="middle">{txt}</text>')
    return png(svg(232, 314, s))


TABELA = _tabela()


# ---------------------------------------------------------------- gancho (a capa)
GG, GG_E, GG_R = (251, 1009), 0.75, -65      # a garrafa aberta, apontada para o olho
OLHO_G, OLHO_G_E = (838, 745), 0.86
TAG_80 = _etiqueta("80 KM/H", 44, AZUL)


def _rota_gancho():
    boca = _no(*GG, GG_E, GG_R, BOCA)
    alvo = _no(*OLHO_G, OLHO_G_E, 0, OLHO_ALVO, centro=(165, 125))
    return boca, alvo


def gancho(q, t, c):
    u = _u(t)
    tde = T("desviar")
    boca, alvo = _rota_gancho()
    ang = math.degrees(math.atan2(boca[1] - alvo[1], alvo[0] - boca[0]))   # para cima é positivo
    brilhar(q, u, ((150, 700, 0.0), (980, 1000, 0.5), (700, 640, 0.25)))
    # a espuma saindo da boca, na direção do voo
    dxv, dyv = alvo[0] - boca[0], alvo[1] - boca[1]
    n = math.hypot(dxv, dyv)
    for i in range(5):
        f = (u * 0.9 + i / 5) % 1.0
        _colar(q, BOLHA, boca[0] + dxv / n * 90 * f + 10 * math.sin(i * 2.3), boca[1] + dyv / n * 90 * f - 8 * math.cos(i),
               escala=1.2 - 0.5 * f, alfa=1 - f)
    _colar(q, GARRAFA_ABERTA, *GG, escala=GG_E, rot=GG_R)
    # a rolha no meio do caminho, rodando, com as linhas de velocidade atrás
    f = 0.5 + 0.025 * math.sin(u * 2.2)
    rx, ry = boca[0] + dxv * f, boca[1] + dyv * f
    _colar(q, LINHAS, rx - dxv / n * 125, ry - dyv / n * 125, escala=0.62, rot=ang, alfa=0.8 + 0.2 * math.sin(u * 9))
    _colar(q, ROLHA, rx, ry, escala=1.0, rot=ang - 90 + 10 * math.sin(u * 3.1))
    _colar(q, TAG_80, 600, 968, escala=1 + 0.04 * math.sin(u * 4))
    # o olho na mira; no "desviar", tenta fechar e treme
    j = janela(t, tde - 0.05, S[1], 0.15, 0.25)
    treme = 6 * math.sin(t * 42) * j
    _colar(q, _olho_fechando(0.6 * j), OLHO_G[0] + treme, OLHO_G[1], escala=OLHO_G_E)


# ---------------------------------------------------------------- 1. a pressão: 90 libras, mais que o pneu
G1, G1_E = (210, 842), 0.85
MAN1, MAN2, MAN_E = (565, 765), (870, 765), 0.82


def _manometro():
    cx = cy = 125

    def p(a, rr):
        return cx + rr * math.cos(math.radians(a)), cy + rr * math.sin(math.radians(a))

    s = (f'<circle cx="{cx + 7}" cy="{cy + 7}" r="104" fill="{OUT}"/>'
         f'<circle cx="{cx}" cy="{cy}" r="104" fill="#FFFFFF" stroke="{OUT}" stroke-width="9"/>')
    for a0, a1, cor in ((135, 225, VERDE_H), (225, 315, AMARELO_H), (315, 405, VERMELHO_H)):
        (x0, y0), (x1, y1) = p(a0, 80), p(a1, 80)
        s += f'<path d="M {x0:.1f} {y0:.1f} A 80 80 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{cor}" stroke-width="16"/>'
    for k in range(11):
        (x0, y0), (x1, y1) = p(135 + 27 * k, 66), p(135 + 27 * k, 54 if k % 5 == 0 else 59)
        s += (f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" stroke="{OUT}" '
              f'stroke-width="{6 if k % 5 == 0 else 4}" stroke-linecap="round"/>')
    return png(svg(250, 250, s))


def _pneu():
    cx = cy = 88
    s = (f'<circle cx="{cx + 6}" cy="{cy + 6}" r="80" fill="{OUT}"/>'
         f'<circle cx="{cx}" cy="{cy}" r="80" fill="#3E4250" stroke="{OUT}" stroke-width="6"/>')
    for k in range(16):
        a = 2 * math.pi * k / 16
        x, y = cx + 71 * math.cos(a), cy + 71 * math.sin(a)
        s += (f'<rect x="{x - 6:.1f}" y="{y - 10:.1f}" width="12" height="20" rx="3" fill="#2A2D38" '
              f'transform="rotate({math.degrees(a) + 90:.0f} {x:.1f} {y:.1f})"/>')
    s += (f'<circle cx="{cx}" cy="{cy}" r="46" fill="#C9D1DC" stroke="{OUT}" stroke-width="6"/>'
          f'<circle cx="{cx}" cy="{cy}" r="16" fill="#8E96A3" stroke="{OUT}" stroke-width="5"/>')
    for k in range(5):
        a = 2 * math.pi * k / 5 - math.pi / 2
        s += f'<circle cx="{cx + 30 * math.cos(a):.1f}" cy="{cy + 30 * math.sin(a):.1f}" r="5" fill="{OUT}"/>'
    return png(svg(180, 180, s))


MANOMETRO, PNEU = _manometro(), _pneu()
TAG_GARRAFA, TAG_PNEU = _etiqueta("GARRAFA", 34, AZUL), _etiqueta("PNEU DO CARRO", 30, CINZA)
MAIOR = _texto(">", 110, VERMELHO)


def _ponteiro(q, cx, cy, escala, v):
    a = math.radians(135 + 270 * clamp(v))
    comp = 74 * escala
    rr = 12 * escala
    with sobre(q) as d:
        d.line([cx, cy, cx + comp * math.cos(a), cy + comp * math.sin(a)], fill=OUTC + (255,),
               width=max(3, int(round(9 * escala))))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgb(VERMELHO_H) + (255,), outline=OUTC + (255,), width=3)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tpr, tno, tma, tpn = c.t("pressão"), c.t("noventa"), c.t("mais"), c.t("pneu")
    u = t
    # as bolhas subindo dentro da garrafa
    for i in range(7):
        f = (u * 0.55 + i / 7) % 1.0
        bx, by = _no(*G1, G1_E, 0, (48 + 104 * ((i * 0.37) % 1.0), 570 - 330 * f))
        _colar(q, BOLHA, bx, by, escala=0.55 + 0.4 * f, alfa=0.9 * math.sin(math.pi * f))
    # a rolha forçando para sair (a pressão empurra)
    forca = clamp((t - tpr) / 0.4)
    sobe = forca * (6 + 4 * math.sin(u * 22))
    _garrafa_com_rolha(q, *G1, G1_E, sobe=sobe)
    # as setas da pressão, de dentro para a rolha
    if forca > 0:
        for i, (lx, ly) in enumerate(((68, 300), (100, 276), (132, 300))):
            f = 0.5 + 0.5 * math.sin(u * 6 + i)
            sx, sy = _no(*G1, G1_E, 0, (lx, ly - 10 * f))
            _colar(q, SETA_CIMA, sx, sy, escala=0.42 * pop(t, tpr - 0.05 + 0.08 * i, 0.28, 2.0), alfa=0.95)
    # o manômetro da garrafa: o ponteiro sobe até 90
    e1 = pop(t, tpr + 0.25, 0.3, 1.8)
    if e1 > 0.01:
        _colar(q, MANOMETRO, *MAN1, escala=MAN_E * e1)
        if e1 > 0.97:
            _ponteiro(q, *MAN1, MAN_E, 0.9 * ease_out_cubic(clamp((t - tpr - 0.4) / max(tno + 0.35 - tpr - 0.4, 0.5))))
        _colar(q, TAG_GARRAFA, MAN1[0], 902, escala=e1)
    # o sinal de maior e o manômetro do pneu, mais baixo
    _colar(q, MAIOR, 717, 765, escala=pop(t, tma - 0.05, 0.3, 2.2))
    e2 = pop(t, tpn - 0.15, 0.3, 1.8)
    if e2 > 0.01:
        _colar(q, MANOMETRO, *MAN2, escala=MAN_E * e2)
        if e2 > 0.97:
            _ponteiro(q, *MAN2, MAN_E, 0.32 * ease_out_cubic(clamp((t - tpn) / 0.5)))
        _colar(q, TAG_PNEU, MAN2[0], 902, escala=e2)
        _colar(q, PNEU, MAN2[0], 1004, escala=0.62 * e2, rot=-u * 30)


# ---------------------------------------------------------------- 2. o tempo: 0,05 segundo, antes de piscar
G2, G2_E, G2_R = (232, 1004), 0.7, -65
OLHO_2, OLHO_2_E = (845, 745), 0.8
PAINEL = png(svg(320, 140,
                 f'<rect x="12" y="12" width="300" height="120" rx="22" fill="{OUT}"/>'
                 f'<rect x="4" y="4" width="300" height="120" rx="22" fill="#2B2740" stroke="{OUT}" stroke-width="7"/>'
                 '<rect x="22" y="22" width="264" height="84" rx="12" fill="#1B1830"/>'))
DIGITOS = [_texto(f"0,0{k} s", 60, "#7CF5A8") for k in range(6)]
PAINEL_P = (590, 668)
TAG_VEL = _etiqueta("80 KM/H = 22 M/S", 34, AZUL)
TAG_METRO = _etiqueta("1,1 METRO", 32, LARANJA)
TAG_TARDE = _etiqueta("TARDE DEMAIS!", 32, VERMELHO)


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    toi, tch, tci, tse, tre, tpi = c.t("oitenta"), c.t("chega"), c.t("cinco"), c.t("segundo"), c.t("reflexo"), c.t("piscar")
    u = t
    boca = _no(*G2, G2_E, G2_R, BOCA)
    alvo = _no(*OLHO_2, OLHO_2_E, 0, OLHO_ALVO, centro=(165, 125))
    dxv, dyv = alvo[0] - boca[0], alvo[1] - boca[1]
    n = math.hypot(dxv, dyv)
    ang = math.degrees(math.atan2(-dyv, dxv))
    t0, t1 = tch - 0.1, tci
    p = clamp((t - t0) / max(t1 - t0, 0.3))
    # o caminho tracejado da rolha, no "oitenta"
    k = clamp((t - toi + 0.1) / 0.3)
    if k > 0:
        with sobre(q) as d:
            for i in range(0, 20, 2):
                a0, a1 = i / 20, (i + 1) / 20
                d.line([boca[0] + dxv * a0, boca[1] + dyv * a0, boca[0] + dxv * a1, boca[1] + dyv * a1],
                       fill=rgb(LARANJA) + (int(200 * k),), width=7)
    _colar(q, TAG_VEL, 300, 752, escala=pop(t, toi - 0.1, 0.3, 2.0))
    # o olho: só começa a fechar no "reflexo", depois da rolha
    batida = janela(t, t1, t1 + 0.5, 0.02, 0.3)
    fecha = clamp((t - tre) / max(tpi + 0.3 - tre, 0.4))
    _colar(q, _olho_fechando(fecha), OLHO_2[0] + 8 * math.sin(t * 45) * batida, OLHO_2[1], escala=OLHO_2_E)
    # a garrafa e a rolha: parada na boca, voando em câmera lenta e, depois da batida, caindo na mesa
    if p <= 0:
        _garrafa_com_rolha(q, *G2, G2_E, rot=G2_R)
    else:
        _colar(q, GARRAFA_SEM, *G2, escala=G2_E, rot=G2_R)
        if p < 1:
            rx, ry = boca[0] + dxv * p, boca[1] + dyv * p
            _colar(q, LINHAS, rx - dxv / n * 110, ry - dyv / n * 110, escala=0.55, rot=ang, alfa=0.9)
            _colar(q, ROLHA, rx, ry, escala=0.7, rot=ang - 90 + 200 * p)
        else:
            f = clamp((t - t1) / 0.8)
            rx = alvo[0] + 130 * f
            ry = alvo[1] - 60 * math.sin(math.pi * min(f * 1.6, 1.0)) + (1036 - alvo[1]) * f * f
            _colar(q, ROLHA, rx, ry, escala=0.7, rot=ang - 90 + 200 + 400 * f)
            for i, (dx, dy) in enumerate(((-60, -70), (50, -80), (-70, 40), (60, 50))):
                g = clamp((t - t1) / 0.5)
                _colar(q, BRILHO, alvo[0] + dx * (0.6 + g), alvo[1] + dy * (0.6 + g), escala=0.5 * (1 - g) + 0.15,
                       alfa=1 - g, rot=g * 90)
    # o painel conta o tempo do voo
    e = pop(t, c.ini + 0.2, 0.3, 1.8)
    if e > 0.01:
        _colar(q, PAINEL, *PAINEL_P, escala=0.8 * e)
        if e > 0.97:
            _colar(q, DIGITOS[int(round(5 * p))], PAINEL_P[0] - 4, PAINEL_P[1] - 3, escala=0.8)
    # a régua: a 22 metros por segundo, em 0,05 segundo a rolha anda 1,1 metro
    m = pop(t, tse - 0.1, 0.3, 1.8)
    if m > 0.01:
        y = 1012
        with sobre(q) as d:
            d.line([boca[0], y, alvo[0], y], fill=OUTC + (255,), width=6)
            for x in (boca[0], alvo[0]):
                d.line([x, y - 22, x, y + 22], fill=OUTC + (255,), width=6)
        _colar(q, TAG_METRO, (boca[0] + alvo[0]) / 2, y, escala=m)
    _colar(q, TAG_TARDE, OLHO_2[0], 900, escala=pop(t, tpi - 0.1, 0.3, 2.0))


# ---------------------------------------------------------------- 3. o olho: sangramento, retina e cegueira
CORTE_P = (585, 840)
TAG_RETINA = _etiqueta("RETINA", 32, VERMELHO)
RETINA_TAG_P = (905, 700)


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tof, tpa, tsa, tde, tce = c.t("oftalmologistas"), c.t("pancada"), c.t("sangramento"), c.t("descolamento"), c.t("cegueira")
    # a tabela de letras do oftalmologista
    _colar(q, TABELA, 168, 800, escala=0.9 * pop(t, tof - 0.1, 0.3, 1.8), rot=tremida(t, tof) * 0.5)
    # o olho em corte: leva a pancada, sangra na frente e a retina descola
    e = pop(t, tpa - 0.15, 0.3, 1.8)
    if e > 0.01:
        k1 = clamp((t - tsa + 0.1) / 0.35)
        k2 = clamp((t - tde + 0.1) / 0.35)
        img = CORTE if k1 <= 0 else misturar(CORTE, CORTE_SANGUE, k1)
        if k2 > 0:
            img = misturar(img, CORTE_DESCOLA, k2)
        treme = 7 * math.sin(t * 40) * janela(t, tpa, tpa + 0.5, 0.03, 0.3)
        _colar(q, img, CORTE_P[0] + treme, CORTE_P[1], escala=1.1 * e)
        if k2 > 0.5:
            alvo = _no(*CORTE_P, 1.1, 0, CORTE_RETINA, centro=(190, 165))
            r = pop(t, tde + 0.15, 0.3, 2.0)
            if r > 0.9:
                with sobre(q) as d:
                    d.line([RETINA_TAG_P[0] - 60, RETINA_TAG_P[1] + 24, alvo[0], alvo[1]], fill=OUTC + (255,), width=5)
                    d.ellipse([alvo[0] - 9, alvo[1] - 9, alvo[0] + 9, alvo[1] + 9], fill=OUTC + (255,))
            _colar(q, TAG_RETINA, *RETINA_TAG_P, escala=r)
    # o olho riscado: pode cegar
    _colar(q, OLHO_RISCADO, 905, 965, escala=0.72 * pop(t, tce - 0.1, 0.3, 2.2), rot=tremida(t, tce))


# ---------------------------------------------------------------- 4. o certo: gelado, sem sacudir, pano, inclinada, gira
G4, G4_E = (540, 878), 0.78
BALDE_P, BALDE_E = (540, 1008), 0.9


def _balde(frente=True):
    if not frente:
        return png(svg(320, 270, f'<ellipse cx="160" cy="56" rx="132" ry="30" fill="#8E96A3" stroke="{OUT}" stroke-width="7"/>'))
    corpo = "M 28 56 L 58 238 Q 160 262 262 238 L 292 56 Q 160 86 28 56 Z"
    s = (f'<path d="{corpo}" fill="{OUT}" transform="translate(7 7)"/>'
         f'<path d="{corpo}" fill="#C9D1DC" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
         '<path d="M 62 98 L 84 226" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round" opacity="0.55"/>'
         f'<path d="M 44 150 Q 160 176 276 150" fill="none" stroke="{OUT}" stroke-width="5" opacity="0.3"/>'
         f'<circle cx="22" cy="120" r="18" fill="none" stroke="{OUT}" stroke-width="7"/>'
         f'<circle cx="298" cy="120" r="18" fill="none" stroke="{OUT}" stroke-width="7"/>')
    for x, y, a in ((64, 56, -12), (108, 46, 8), (212, 46, -6), (256, 58, 14)):
        s += (f'<rect x="{x - 24}" y="{y - 22}" width="48" height="44" rx="10" fill="#E3F6FF" stroke="{OUT}" '
              f'stroke-width="5" transform="rotate({a} {x} {y})"/>')
    return png(svg(320, 270, s))


BALDE_FUNDO, BALDE_FRENTE = _balde(frente=False), _balde()
GIRO = png(svg(330, 160,
               f'<path d="M 40 70 A 124 46 0 1 0 284 70" fill="none" stroke="{OUT}" stroke-width="22" stroke-linecap="round"/>'
               f'<path d="M 40 70 A 124 46 0 1 0 284 70" fill="none" stroke="{VERDE_H}" stroke-width="11" stroke-linecap="round"/>'
               f'<path d="M 284 36 L 306 80 L 262 80 Z" fill="{VERDE_H}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'))
TREMOR = png(svg(170, 120, "".join(
    f'<path d="M {x} 20 Q {x + d * 18} 60 {x} 100" fill="none" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
    for x, d in ((22, -1), (44, -1), (126, 1), (148, 1)))))


def _pessoa(cor):
    return png(svg(130, 210,
                   f'<circle cx="66" cy="50" r="36" fill="{OUT}"/>'
                   f'<rect x="20" y="96" width="92" height="104" rx="44" fill="{OUT}"/>'
                   f'<circle cx="60" cy="44" r="36" fill="{PELE}" stroke="{OUT}" stroke-width="6"/>'
                   f'<rect x="14" y="90" width="92" height="104" rx="44" fill="{cor}" stroke="{OUT}" stroke-width="6"/>'
                   f'<circle cx="48" cy="40" r="5" fill="{OUT}"/><circle cx="72" cy="40" r="5" fill="{OUT}"/>'
                   f'<path d="M 48 58 Q 60 68 72 58" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'))


PESSOAS = ((_pessoa("#FF8FBF"), 120, 958), (_pessoa("#8EC5FF"), 250, 978))
TAG_GELO = _etiqueta("7 °C OU MENOS", 30, AZUL)
TXT_45 = _texto("45°", 50, AZUL)


def passo_4(q, t, c):
    q.alpha_composite(VEU)
    tge, tsa, tpa, tin = c.t("gelado"), c.t("sacudir"), c.t("pano"), c.t("inclinada")
    tpe, tgi, tga, tro = c.t("pessoas"), c.t("gira"), c.t("garrafa#2"), c.t("rolha#2")
    t_enq = c.t("você") - 0.3
    u = t
    v = 1 - clamp((t - t_enq) / 0.3)        # tudo sai quando entra a enquete
    if v > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        e = pop(t, c.ini + 0.1, 0.3, 1.8)
        # o balde de gelo: entra no "gelado" e sai quando a garrafa inclina
        b = pop(t, tge - 0.15, 0.3, 1.8)
        sai = ease_in_out(clamp((t - tin + 0.1) / 0.35))
        balde = b * (1 - sai)
        afunda = 24 * min(b, 1.0) * (1 - sai)
        # a garrafa: inclina 45 graus no "inclinada" e balança no "gira"
        inc = ease_in_out(clamp((t - tin) / 0.5))
        rot = -45 * inc + 4 * math.sin((t - tgi) * 9) * janela(t, tgi, tro + 0.4, 0.1, 0.3)
        gx, gy = G4[0] + 70 * inc, G4[1] + afunda - 30 * inc
        if balde > 0.01:
            _colar(cena, BALDE_FUNDO, BALDE_P[0], BALDE_P[1] + 60 * sai, escala=BALDE_E * balde, alfa=1 - sai)
        _garrafa_com_rolha(cena, gx, gy, G4_E * e, rot=rot)
        # o pano cai em cima da rolha
        pn = clamp((t - tpa + 0.1) / 0.35)
        if pn > 0:
            px, py = _no(gx, gy, G4_E, rot, PANO_NA_GARRAFA)
            _colar(cena, PANO, px, py - 260 * (1 - ease_out_back(pn, 1.6)), escala=G4_E, rot=rot)
        if balde > 0.01:
            _colar(cena, BALDE_FRENTE, BALDE_P[0], BALDE_P[1] + 60 * sai, escala=BALDE_E * balde, alfa=1 - sai)
            brilhar(cena, u, ((420, 930, 0.0), (660, 950, 0.4), (540, 1080, 0.7)), tam=0.32 * balde)
        # o termômetro: 7 °C ou menos
        tm = pop(t, tge - 0.05, 0.3, 2.0) * (1 - sai)
        _colar(cena, TERMO, 190, 830, escala=0.3 * tm)
        _colar(cena, TAG_GELO, 190, 1000, escala=tm)
        # não sacuda: a garrafinha tremendo, com o X
        sc = pop(t, tsa - 0.15, 0.3, 2.0) * (1 - sai)
        if sc > 0.01:
            _colar(cena, GARRAFA, 880, 770, escala=0.3 * sc, rot=10 * math.sin(t * 28))
            _colar(cena, TREMOR, 880, 770, escala=1.05 * sc)
            _colar(cena, XIS, 950, 680, escala=0.75 * pop(t, tsa + 0.1, 0.26, 2.2) * (1 - sai))
        # inclinada a 45 graus, para longe das pessoas
        if inc > 0.01:
            base = _no(gx, gy, G4_E, rot, (100, 592))
            topo = (base[0], base[1] - 330)
            ponta = _no(gx, gy, G4_E, rot, (100, 262))
            with sobre(cena) as d:
                for i in range(0, 12, 2):
                    a0, a1 = i / 12, (i + 1) / 12
                    d.line([base[0], base[1] - 330 * a0, base[0], base[1] - 330 * a1], fill=rgb(AZUL) + (int(230 * inc),), width=6)
                rr = 170
                d.arc([base[0] - rr, base[1] - rr, base[0] + rr, base[1] + rr], -90, -90 + 45 * inc,
                      fill=rgb(AZUL) + (int(230 * inc),), width=7)
            _colar(cena, TXT_45, base[0] + 70, base[1] - 210, escala=pop(t, tin + 0.35, 0.3, 2.0))
            del topo, ponta
        for i, (img, x, y) in enumerate(PESSOAS):
            _colar(cena, img, x, y, escala=0.82 * pop(t, tpe - 0.15 + 0.1 * i, 0.3, 1.8))
        # gira a garrafa, não a rolha
        g = pop(t, tgi - 0.1, 0.3, 2.0)
        if g > 0.01:
            mx, my = _no(gx, gy, G4_E, rot, (100, 470))
            _colar(cena, GIRO, mx, my, escala=0.72 * g * (1 + 0.04 * math.sin(u * 8)), rot=rot)
        r = pop(t, tro - 0.1, 0.3, 2.0)
        if r > 0.01:
            _colar(cena, ROLHA, 900, 700, escala=0.9 * r, rot=12 * math.sin(u * 5))
            _colar(cena, XIS, 950, 650, escala=0.62 * pop(t, tro + 0.05, 0.26, 2.2))
        _colar(cena, CERTO, 880, 980, escala=0.9 * pop(t, tga + 0.3, 0.28, 2.4))   # o certo: girar a garrafa
        q.alpha_composite(cena if v > 0.99 else com_alfa(cena, v))
    # na enquete: a garrafinha pulando em cima do cartão
    e = pop(t, t_enq + 0.15, 0.35, 2.0)
    if e > 0.01:
        pulo = 16 * abs(math.sin((t - t_enq) * 4.2))
        _colar(q, GARRAFA, 520, 604 - pulo, escala=0.21 * e, rot=8 * math.sin(t * 3))
        _colar(q, PERGUNTA, 610, 590 - pulo * 0.5, escala=0.85 * e, rot=10)


# ---------------------------------------------------------------- sons dos desenhos
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # gancho: o estouro, o assobio da velocidade e o susto do olho
    por(plop(0.045, 900, 220, 0.12), T("rolha"))
    por(whistle(0.6, 1200, 2600, 0.012), T("oitenta"))
    por(whoomp(0.03), T("desviar"))
    # 1. as bolhas, a pressão e os dois manômetros
    por(hiss(1.4, 0.01, 2500, 8000), p1.ini + 0.2)
    por(whirr(0.8, 300, 900, 0.012), p1.t("pressão") + 0.3)
    por(ding2(0.04), p1.t("noventa"))
    por(thump(0.035, 80), p1.t("pneu"))
    # 2. o voo em câmera lenta, o painel contando e a pálpebra atrasada
    t0, t1 = p2.t("chega") - 0.1, p2.t("cinco")
    por(whistle(max(t1 - t0, 0.3), 900, 2200, 0.014), t0)
    for i in range(6):
        por(tick(0.03), t0 + (t1 - t0) * i / 5)
    por(thump(0.04, 120), t1)
    por(blip(500, 900, 0.08, 0.025), p2.t("segundo"))
    por(buzzer(0.2, 0.016), p2.t("piscar"))
    # 3. a tabela, a pancada, o sangue, a retina e o olho riscado
    por(blip(600, 1000, 0.07, 0.028), p3.t("oftalmologistas"))
    por(thump(0.04, 70), p3.t("pancada"))
    por(blip(500, 300, 0.1, 0.022), p3.t("sangramento"))
    por(zip_(0.5, 900, 300, 0.018), p3.t("descolamento"))
    por(power_down(0.6, 0.022), p3.t("cegueira"))
    # 4. o gelo, o não sacuda, o pano, a inclinação, o giro e o certo
    por(ping(0.03), p4.t("gelado"))
    por(ping(0.024), p4.t("gelado") + 0.12)
    por(buzzer(0.15, 0.014), p4.t("sacudir") + 0.1)
    por(whoomp(0.03), p4.t("pano"))
    por(whirr(0.5, 300, 500, 0.012), p4.t("inclinada"))
    por(whirr(0.9, 400, 700, 0.012), p4.t("gira"))
    por(plop(0.025, 500, 250, 0.12), p4.t("rolha#2") + 0.3)
    por(chime(0.035), p4.t("garrafa#2") + 0.3)
