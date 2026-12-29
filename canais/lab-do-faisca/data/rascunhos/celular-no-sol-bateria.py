"""Desenhos do vídeo "Deixar o celular no sol estraga a bateria?".

Cenário: o estacionamento num dia de calorão: o céu alaranjado, o sol forte em cima à direita, os prédios
claros da cidade, a calçada com o meio-fio amarelo e o asfalto com as vagas pintadas. O gancho é a capa: o
celular grande, com a bateria e a interrogação na tela, o bafo quente subindo, as gotas de suor, o
termômetro alto à esquerda e o sol com os raios girando; no "estragar", a bateria fica vermelha, racha e o
celular treme, e no "não tem volta" aparece a seta de voltar proibida (o fim repete o gancho, para o loop).
Nos passos: 1, a régua de 0 a 50 °C com os marcadores de 0 e 35 °C e a faixa verde do uso, com o celular
ligado e o certo; embaixo, o celular desligado, o solzinho, o calor e o X; 2, o carro fechado no sol (o
cadeado, o celular brilhando no painel), os cactos do Arizona e o relógio de 1 hora; no "dentro", o carro
vai para o canto e sobem os dois termômetros, o do ar (quase 47 °C) e o do painel (quase 70 °C), passando
da linha do limite de 35 °C; 3, a bateria grande esquenta, duas das cinco barras ficam cinzas, rachadas e
com cadeado, a barra da carga encolhe, e quando esfria o calor vai embora e as barras cinzas ficam; 4, o
celular no painel do carro com o X, o celular quente que desliga e vai para a sombra da árvore, com o
certo e o floco; na enquete, o celular pulando em cima do cartão.
"""

CEU0, CEU1 = "#FFF1C7", "#FFC891"
PREDIOS = ("#F8D5B8", "#F3C3A2", "#EFD9CE", "#F6CBAA")
CALCADA, MEIO_FIO, CHAO = "#EBDDC9", "#F2C94C", "#B6BCC6"
CORPO_CEL = "#323846"
LATARIA, VIDRO_C = "#22B8A8", "#A9DDF4"
CACTO, CACTO_ESC = "#5BBE5B", "#3E9C47"
MERC = "#F0473C"
BARRA_BOA, BARRA_MORTA = (65, 196, 109), (174, 182, 193)
FOLHA, FOLHA_CLARA, TRONCO = "#5DBB63", "#8ED67F", "#9B6B43"
GELO = "#5CC8F5"
SOL_P = (930, 640)
CERTO, XIS = ICONE["certo"], ICONE["x"]


def _texto(txt, fs, cor):
    """Um texto em Luckiest Guy, com a sombra escura do design."""
    w = luckiest(fs).getlength(txt) + 18
    s = (f'<text x="{w / 2 + 3:.1f}" y="{fs + 7}" font-family="Luckiest Guy" font-size="{fs}" fill="{OUT}" '
         f'text-anchor="middle">{esc(txt)}</text>'
         f'<text x="{w / 2:.1f}" y="{fs + 3}" font-family="Luckiest Guy" font-size="{fs}" fill="{cor}" '
         f'stroke="{OUT}" stroke-width="2" text-anchor="middle">{esc(txt)}</text>')
    return png(svg(w + 6, fs + 16, s))


def _etiqueta(txt, fs, fundo, cor="#FFFFFF"):
    """Uma pílula colorida com o texto branco (os valores e os nomes dos desenhos)."""
    w = luckiest(fs).getlength(txt) + 44
    h = fs + 26
    s = (f'<rect x="8" y="9" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{OUT}"/>'
         f'<rect x="3" y="3" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fundo}" stroke="{OUT}" stroke-width="6"/>'
         f'<text x="{3 + w / 2:.1f}" y="{3 + h / 2 + fs * 0.37:.1f}" font-family="Luckiest Guy" font-size="{fs}" '
         f'fill="{cor}" text-anchor="middle">{esc(txt)}</text>')
    return png(svg(w + 16, h + 16, s))


def _colar(q, img, x, y, escala=1.0, rot=0.0, alfa=1.0):
    """colar() que ignora a peça quando ela está apagada ou toda fora do quadro (à esquerda ou em cima)."""
    meio = 0.5 * min(img.width, img.height) * escala
    if escala <= 0.01 or alfa <= 0.01 or x + meio <= 1 or y + meio <= 1:
        return
    colar(q, img, x, y, escala=escala, rot=rot, alfa=alfa)


def _u(t):
    """O relógio dos movimentos que não param (raios, bafo, suor). No fim, conta até o fim do vídeo, para o
    último quadro emendar no primeiro (o loop)."""
    return t - FIM if t >= S["fim"] else t


# ---------------------------------------------------------------- fundo: o estacionamento no calorão
def _predio(x, w, h, cor, base=1066):
    y = base - h
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h + 4}" fill="{cor}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="12" fill="#FFFFFF" opacity="0.4"/>')
    for yy in range(y + 30, base - 40, 50):
        for xx in range(x + 22, x + w - 36, 44):
            s += f'<rect x="{xx}" y="{yy}" width="20" height="28" rx="4" fill="#FFFFFF" opacity="0.55"/>'
    return s


_predios = "".join(_predio(x, w, h, PREDIOS[k % 4]) for k, (x, w, h) in enumerate(
    ((-20, 160, 240), (140, 120, 330), (260, 170, 210), (430, 140, 290), (570, 190, 190), (760, 130, 340),
     (890, 210, 230))))
_vagas = "".join(f'<path d="M {x} 1134 L {x - 80} 1380" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" '
                 'opacity="0.8"/>' for x in range(70, 1200, 190))
_bafo = "".join(f'<path d="M {x} {y} q 15 -11 30 0 t 30 0 t 30 0" fill="none" stroke="#FFFFFF" stroke-width="5" '
                'stroke-linecap="round" opacity="0.55"/>' for x, y in ((90, 1440), (430, 1470), (760, 1420)))
FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="url(#ceu)"/>'
    f'<circle cx="{SOL_P[0]}" cy="{SOL_P[1]}" r="150" fill="#FFE59A" opacity="0.55"/>'
    f'<circle cx="{SOL_P[0]}" cy="{SOL_P[1]}" r="82" fill="#FFD23F" stroke="#F7A928" stroke-width="7"/>'
    + _predios
    + f'<rect x="0" y="1066" width="1080" height="36" fill="{CALCADA}"/>'
    f'<rect x="0" y="1102" width="1080" height="16" fill="{MEIO_FIO}"/>'
    f'<path d="M 0 1066 L 1080 1066" stroke="{OUT}" stroke-width="4" opacity="0.45"/>'
    f'<path d="M 0 1102 L 1080 1102 M 0 1118 L 1080 1118" stroke="{OUT}" stroke-width="5"/>'
    f'<rect x="0" y="1120" width="1080" height="800" fill="{CHAO}"/>' + _vagas + _bafo,
    f'<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CEU0}"/>'
    f'<stop offset="0.56" stop-color="{CEU1}"/></linearGradient>')


# ---------------------------------------------------------------- o sol, o bafo quente e o suor
def _raios(r0, r1, n=14, meia=0.12):
    c = r1 + 8
    s = ""
    for k in range(n):
        a = 2 * math.pi * k / n
        pts = ((c + r0 * math.cos(a - meia), c + r0 * math.sin(a - meia)), (c + r1 * math.cos(a), c + r1 * math.sin(a)),
               (c + r0 * math.cos(a + meia), c + r0 * math.sin(a + meia)))
        s += ('<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + '" fill="#FFC531" stroke="#F29A1F" '
              'stroke-width="4" stroke-linejoin="round"/>')
    return png(svg(2 * c, 2 * c, s))


RAIOS = _raios(100, 156)
SOL_DISCO = png(svg(190, 190, '<circle cx="95" cy="95" r="82" fill="#FFD23F" stroke="#F7A928" stroke-width="7"/>'
                    '<path d="M 50 82 A 48 48 0 0 1 84 46" fill="none" stroke="#FFFFFF" stroke-width="9" '
                    'stroke-linecap="round" opacity="0.6"/>'))
SOL_MINI = png(svg(150, 150, "".join(
    f'<path d="M {75 + 48 * math.cos(a):.1f} {75 + 48 * math.sin(a):.1f} L {75 + 68 * math.cos(a):.1f} '
    f'{75 + 68 * math.sin(a):.1f}" stroke="#F29A1F" stroke-width="10" stroke-linecap="round"/>'
    for a in (2 * math.pi * k / 10 for k in range(10)))
    + f'<circle cx="75" cy="75" r="38" fill="#FFD23F" stroke="{OUT}" stroke-width="6"/>'))


def sol(q, u, forte=1.0):
    """Os raios girando em volta do sol do fundo (forte: o tamanho dos raios)."""
    colar(q, RAIOS, *SOL_P, escala=forte, rot=-u * 14)


ONDA = png(svg(46, 150, '<path d="M 23 140 q -15 -17 0 -34 t 0 -34 t 0 -34 t 0 -34" fill="none" stroke="#FF7F3A" '
                        'stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'))


def ondas(q, u, pontos, alfa=1.0, escala=1.0, subida=100, vel=0.7):
    """O bafo quente subindo: pontos = [(x, y, fase)]."""
    if alfa <= 0.01:
        return
    for x, y, fase in pontos:
        f = (u * vel + fase) % 1.0
        _colar(q, ONDA, x + 6 * math.sin(u * 4 + fase * 6), y - subida * f, escala=escala,
               alfa=alfa * clamp(math.sin(math.pi * f) * 1.6))


SUOR = png(svg(54, 72, f'<path d="M 27 6 Q 46 32 46 46 A 19 19 0 0 1 8 46 Q 8 32 27 6 Z" fill="#8FD3F7" '
                       f'stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                       '<path d="M 19 44 Q 19 36 24 30" stroke="#FFFFFF" stroke-width="4" fill="none" '
                       'stroke-linecap="round"/>'))


def suor(q, u, x, y, lado, fase, escala=1.0):
    """Uma gota saindo do canto (x, y) para o `lado` (-1 ou 1) e caindo."""
    f = (u * 0.85 + fase) % 1.0
    _colar(q, SUOR, x + lado * 120 * f * escala, y - 50 * math.sin(math.pi * f) * escala + 150 * f * f * escala,
           escala=0.85 * escala, rot=-lado * 35 * f, alfa=clamp(math.sin(math.pi * f) * 2.2))


BRASA = png(svg(320, 320, '<circle cx="160" cy="160" r="160" fill="url(#brasa)"/>',
                '<radialGradient id="brasa"><stop offset="0" stop-color="#FF5A3C" stop-opacity="0.62"/>'
                '<stop offset="1" stop-color="#FF5A3C" stop-opacity="0"/></radialGradient>'))


def _neve(cx, cy, r, w):
    """O floco de neve com o centro em (cx, cy): seis braços com os galhinhos, o contorno escuro por baixo."""
    linhas = []
    for k in range(6):
        a = math.radians(30 + 60 * k)
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        linhas.append((cx, cy, x1, y1))
        for dist in (0.5, 0.78):
            bx, by = cx + dist * r * math.cos(a), cy + dist * r * math.sin(a)
            for lado in (-1, 1):
                b = a + lado * math.radians(48)
                linhas.append((bx, by, bx + 0.26 * r * math.cos(b), by + 0.26 * r * math.sin(b)))
    s = ""
    for cor, larg in ((OUT, w + 8), ("#FFFFFF", w)):
        s += "".join(f'<path d="M {a:.1f} {b:.1f} L {x:.1f} {y:.1f}" stroke="{cor}" stroke-width="{larg}" '
                     'stroke-linecap="round"/>' for a, b, x, y in linhas)
    return s


FLOCO = png(svg(150, 150, f'<circle cx="80" cy="81" r="64" fill="{OUT}"/>'
                          f'<circle cx="75" cy="75" r="64" fill="{GELO}" stroke="{OUT}" stroke-width="7"/>'
                          + _neve(75, 75, 46, 7)))


# ---------------------------------------------------------------- o celular
def _cel(w, h, tela="", cores=("#E7F6FF", "#BEE2F8")):
    """O celular (w x h) de frente, com `tela` (SVG em coordenadas do celular) desenhada na tela."""
    m, rx = round(0.06 * w), round(0.17 * w)
    s = (f'<rect x="{w + 2}" y="{0.2 * h:.0f}" width="16" height="{0.11 * h:.0f}" rx="6" fill="{CORPO_CEL}" '
         f'stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="{w + 2}" y="{0.36 * h:.0f}" width="16" height="{0.07 * h:.0f}" rx="6" fill="{CORPO_CEL}" '
         f'stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="16" y="18" width="{w}" height="{h}" rx="{rx}" fill="{OUT}"/>'
         f'<rect x="8" y="8" width="{w}" height="{h}" rx="{rx}" fill="{CORPO_CEL}" stroke="{OUT}" stroke-width="9"/>'
         f'<rect x="{8 + m}" y="{8 + m}" width="{w - 2 * m}" height="{h - 2 * m}" rx="{rx - m}" fill="url(#tela)"/>'
         + tela
         + f'<circle cx="{8 + w / 2:.1f}" cy="{8 + m + 0.045 * h:.1f}" r="{0.03 * w + 2:.1f}" fill="{OUT}"/>'
         f'<path d="M {8 + m + 0.2 * w:.1f} {8 + m + 0.1 * h:.1f} L {8 + m + 0.07 * w:.1f} {8 + m + 0.3 * h:.1f}" '
         f'stroke="#FFFFFF" stroke-width="{0.035 * w:.1f}" stroke-linecap="round" opacity="0.5"/>')
    defs = (f'<linearGradient id="tela" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cores[0]}"/>'
            f'<stop offset="1" stop-color="{cores[1]}"/></linearGradient>')
    return png(svg(w + 30, h + 30, s, defs))


def _bat_v(cx, cy, bw, bh, cheias, cor, pergunta=False, racha=False):
    """A bateria em pé na tela do celular, com `cheias` das 4 barras na cor `cor`."""
    x0, y0 = cx - bw / 2, cy - bh / 2
    pad, gap = 0.13 * bw, 0.06 * bw
    alt = (bh - 2 * pad - 3 * gap) / 4
    s = (f'<rect x="{cx - 0.2 * bw:.1f}" y="{y0 - 0.13 * bw:.1f}" width="{0.4 * bw:.1f}" height="{0.2 * bw:.1f}" '
         f'rx="{0.06 * bw:.1f}" fill="{OUT}"/>'
         f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{bw}" height="{bh}" rx="{0.2 * bw:.1f}" fill="#FFFFFF" '
         f'stroke="{OUT}" stroke-width="{0.075 * bw:.1f}"/>')
    for k in range(cheias):
        y = y0 + bh - pad - (k + 1) * alt - k * gap
        s += (f'<rect x="{x0 + pad:.1f}" y="{y:.1f}" width="{bw - 2 * pad:.1f}" height="{alt:.1f}" '
              f'rx="{0.07 * bw:.1f}" fill="{cor}"/>')
    if pergunta:
        s += (f'<text x="{cx:.1f}" y="{y0 + 0.47 * bh:.1f}" font-family="Luckiest Guy" font-size="{0.6 * bw:.0f}" '
              f'fill="{CINZA}" text-anchor="middle">?</text>')
    if racha:
        pts = ((-0.22, 0.04), (0.06, 0.26), (-0.14, 0.46), (0.16, 0.7), (-0.04, 0.96))
        d = "M " + " L ".join(f"{cx + a * bw:.1f} {y0 + b * bh:.1f}" for a, b in pts)
        s += (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{0.06 * bw:.1f}" stroke-linejoin="round" '
              'stroke-linecap="round"/>')
    return s


def _power(cx, cy, r, cor, w):
    """O símbolo de ligar e desligar."""
    p0 = (cx + r * math.cos(math.radians(-58)), cy + r * math.sin(math.radians(-58)))
    p1 = (cx + r * math.cos(math.radians(238)), cy + r * math.sin(math.radians(238)))
    return (f'<path d="M {p0[0]:.1f} {p0[1]:.1f} A {r} {r} 0 1 1 {p1[0]:.1f} {p1[1]:.1f}" fill="none" stroke="{cor}" '
            f'stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M {cx:.1f} {cy - 1.18 * r:.1f} L {cx:.1f} {cy - 0.3 * r:.1f}" stroke="{cor}" '
            f'stroke-width="{w}" stroke-linecap="round"/>')


CEL_W, CEL_H = 300, 540
_bg = (8 + CEL_W / 2, 8 + CEL_H / 2 + 14)
CEL_G0 = _cel(CEL_W, CEL_H, _bat_v(*_bg, 140, 250, 2, "#FFB52E", pergunta=True))
CEL_G1 = _cel(CEL_W, CEL_H, _bat_v(*_bg, 140, 250, 2, CORES["vermelho"], racha=True), ("#FFE6E0", "#FFB3A6"))
CP_W, CP_H = 170, 300
_bp = (8 + CP_W / 2, 8 + CP_H / 2 + 8)
CEL_LIGADO = _cel(CP_W, CP_H, _bat_v(*_bp, 74, 132, 4, VERDE))
CEL_DESLIGADO = _cel(CP_W, CP_H, _power(_bp[0], _bp[1], 34, "#8E99AB", 11), ("#465062", "#2A303C"))
CEL_QUENTE = _cel(CP_W, CP_H, _bat_v(*_bp, 74, 132, 3, CORES["vermelho"]), ("#FFE3DC", "#FFA899"))


def _nao_volta():
    """A seta de voltar com o sinal de proibido: "não tem volta"."""
    c, r = 80, 42
    a0, a1 = math.radians(-50), math.radians(215)
    p0 = (c + r * math.cos(a0), c + r * math.sin(a0))
    p1 = (c + r * math.cos(a1), c + r * math.sin(a1))
    tx, ty = -math.sin(a1), math.cos(a1)
    nx, ny = math.cos(a1), math.sin(a1)
    ponta = ((p1[0] + nx * 17, p1[1] + ny * 17), (p1[0] + tx * 26, p1[1] + ty * 26), (p1[0] - nx * 17, p1[1] - ny * 17))
    s = (f'<circle cx="{c + 5}" cy="{c + 6}" r="72" fill="{OUT}"/>'
         f'<circle cx="{c}" cy="{c}" r="72" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
         f'<path d="M {p0[0]:.1f} {p0[1]:.1f} A {r} {r} 0 1 1 {p1[0]:.1f} {p1[1]:.1f}" fill="none" stroke="{AZUL}" '
         'stroke-width="13" stroke-linecap="round"/>'
         '<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in ponta) + f' Z" fill="{AZUL}" stroke="{AZUL}" '
         'stroke-width="4" stroke-linejoin="round"/>'
         f'<circle cx="{c}" cy="{c}" r="61" fill="none" stroke="{VERMELHO}" stroke-width="12"/>'
         f'<path d="M {c - 43} {c - 43} L {c + 43} {c + 43}" stroke="{VERMELHO}" stroke-width="12" '
         'stroke-linecap="round"/>')
    return png(svg(170, 170, s))


NAO_VOLTA = _nao_volta()


# ---------------------------------------------------------------- o termômetro (o mercúrio é desenhado à parte)
def _termo(h):
    """O termômetro de altura h: o vidro, o bulbo e os risquinhos."""
    tb = h - 84
    ys = [tb - 14 - j * (tb - 54) / 8 for j in range(9)]
    riscos = "".join(f'<path d="M 90 {y:.1f} L {104 if k % 2 == 0 else 97} {y:.1f}" stroke="{OUT}" stroke-width="5" '
                     'stroke-linecap="round"/>' for k, y in enumerate(ys))
    s = (f'<rect x="44" y="20" width="44" height="{tb}" rx="22" fill="{OUT}"/>'
         f'<circle cx="66" cy="{h - 44}" r="46" fill="{OUT}"/>'
         f'<rect x="38" y="14" width="44" height="{tb}" rx="22" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>'
         f'<circle cx="60" cy="{h - 50}" r="46" fill="{MERC}" stroke="{OUT}" stroke-width="8"/>'
         f'<path d="M 36 {h - 50} A 24 24 0 0 1 50 {h - 74}" fill="none" stroke="#FFFFFF" stroke-width="7" '
         'stroke-linecap="round" opacity="0.6"/>' + riscos)
    return png(svg(140, h + 10, s))


def termometro(q, img, h, cx, cy, nivel, escala=1.0, alfa=1.0):
    """O termômetro com o centro em (cx, cy) e o mercúrio em `nivel` (0 a 1)."""
    if escala <= 0.01 or alfa <= 0.01:
        return
    colar(q, img, cx, cy, escala=escala, alfa=alfa)
    ox, oy = cx - 70 * escala, cy - (h + 10) / 2 * escala
    yl = (h - 98) - clamp(nivel) * (h - 138)
    with sobre(q) as d:
        d.rounded_rectangle([ox + 49 * escala, oy + yl * escala, ox + 71 * escala, oy + (h - 70) * escala],
                            radius=11 * escala, fill=rgb(MERC) + (int(255 * alfa),))


def topo_mercurio(h, cy, nivel, escala=1.0):
    """O y do topo do mercúrio no quadro."""
    return cy - (h + 10) / 2 * escala + ((h - 98) - clamp(nivel) * (h - 138)) * escala


# ---------------------------------------------------------------- gancho: o celular suando no sol
TERMO_G_H = 420
TERMO_G = _termo(TERMO_G_H)
CEL_G_P = (560, 902)


def gancho(q, t, c):
    u = _u(t)
    sol(q, u)
    tsol, tbat, test, tnao = T("sol"), T("bateria"), T("estragar"), T("não")
    sai = S[1]
    # o termômetro: sobe mais no "sol"
    nivel = 0.8 + 0.02 * math.sin(u * 3) + 0.14 * janela(t, tsol - 0.05, sai, 0.4, 0.25)
    termometro(q, TERMO_G, TERMO_G_H, 215, 880, nivel)
    # o calor em volta do celular e o bafo subindo dos lados
    _colar(q, BRASA, CEL_G_P[0], CEL_G_P[1] + 10, escala=1.75, alfa=0.75)
    ondas(q, u, ((346, 960, 0.0), (774, 940, 0.5), (360, 830, 0.33), (764, 820, 0.82)))
    # o celular: a bateria pulsa no "bateria"; no "estragar", fica vermelha, racha e o celular treme
    r = janela(t, test - 0.05, sai, 0.2, 0.25)
    treme = 8 * math.sin(t * 38) * janela(t, test - 0.05, test + 0.7, 0.05, 0.3)
    pulsa = 1 + 0.05 * janela(t, tbat - 0.05, tbat + 0.5, 0.12, 0.3)
    colar(q, misturar(CEL_G0, CEL_G1, r), CEL_G_P[0] + treme, CEL_G_P[1], escala=pulsa)
    # as gotas de suor saindo dos cantos de cima
    suor(q, u, 428, 668, -1, 0.15)
    suor(q, u, 700, 676, 1, 0.65)
    # "não tem volta"
    e = pop(t, tnao - 0.05, 0.3, 2.2) * (1 - clamp((t - sai) / 0.2))
    _colar(q, NAO_VOLTA, 850, 770, escala=0.95 * e, rot=tremida(t, tnao))


# ---------------------------------------------------------------- 1. o limite: a régua de 0 a 50 °C
R_X0, R_X1, R_Y = 150, 930, 790


def _rx(temp):
    return R_X0 + (R_X1 - R_X0) * temp / 50


REGUA = png(tela_svg(
    f'<rect x="{R_X0 - 30}" y="{R_Y - 18}" width="{R_X1 - R_X0 + 60}" height="44" rx="22" fill="{OUT}"/>'
    f'<rect x="{R_X0 - 34}" y="{R_Y - 22}" width="{R_X1 - R_X0 + 60}" height="44" rx="22" fill="url(#calor)" '
    f'stroke="{OUT}" stroke-width="7"/>'
    + "".join(f'<path d="M {_rx(v):.1f} {R_Y + 30} L {_rx(v):.1f} {R_Y + (50 if v % 10 == 0 else 42)}" '
              f'stroke="{OUT}" stroke-width="{6 if v % 10 == 0 else 4}" stroke-linecap="round"/>'
              for v in range(0, 51, 5))
    + "".join(f'<text x="{_rx(v):.1f}" y="{R_Y + 88}" font-family="Fredoka" font-weight="700" font-size="32" '
              f'fill="{OUT}" text-anchor="middle">{v}°</text>' for v in range(0, 51, 10)),
    '<linearGradient id="calor" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7CC8FF"/>'
    '<stop offset="0.5" stop-color="#FFE066"/><stop offset="1" stop-color="#FF5A4A"/></linearGradient>'))
PINO = png(svg(74, 96, f'<path d="M 39 89 L 12 45 A 30 30 0 1 1 66 45 Z" fill="{OUT}"/>'
                       f'<path d="M 35 85 L 8 41 A 30 30 0 1 1 62 41 Z" fill="#FFFFFF" stroke="{OUT}" '
                       'stroke-width="6" stroke-linejoin="round"/>'
                       f'<circle cx="35" cy="31" r="11" fill="{OUT}"/>'))
TAG_0, TAG_35 = _etiqueta("0 °C", 40, AZUL), _etiqueta("35 °C", 40, VERDE)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tfa, tus, tze, ttr, tci, tgr = c.t("fabricantes"), c.t("use"), c.t("zero"), c.t("trinta"), c.t("cinco"), c.t("graus")
    tde, tca, tes = c.t("desligado"), c.t("calor"), c.t("estraga")
    u = t
    # a régua
    a = clamp((t - tfa + 0.2) / 0.3)
    if a > 0.01:
        q.alpha_composite(REGUA if a > 0.99 else com_alfa(REGUA, a))
    # a faixa verde do uso, crescendo de 0 a 35 °C
    g = ease_in_out(clamp((t - ttr + 0.1) / max(tgr + 0.25 - ttr, 0.5)))
    if t >= tze:
        x1 = _rx(35 * g)
        with sobre(q) as d:
            d.rounded_rectangle([R_X0 - 46, R_Y - 40, max(x1, R_X0) + 16, R_Y + 40], 34,
                                outline=rgb(VERDE) + (255,), width=10)
    # os marcadores de 0 e de 35 °C
    for v, t0, tag in ((0, tze, TAG_0), (35, tci, TAG_35)):
        if t >= t0 - 0.1:
            e = pop(t, t0 - 0.1, 0.3, 2.2)
            _colar(q, PINO, _rx(v), R_Y - 68 - 30 * (1 - e), escala=e)
            _colar(q, tag, _rx(v), R_Y - 138, escala=e)
    # o celular ligado, com o certo: o uso
    if t >= tus - 0.1:
        e = pop(t, tus - 0.1, 0.3, 2.0)
        _colar(q, CEL_LIGADO, 423, 652 + 4 * math.sin(u * 3), escala=0.56 * e)
        _colar(q, CERTO, 500, 592, escala=0.62 * pop(t, tci, 0.3, 2.4))
    # embaixo: o celular desligado, guardado no calor
    if t >= tde - 0.1:
        calor = clamp((t - tca + 0.05) / 0.4)
        _colar(q, BRASA, 520, 1034, escala=0.95 * calor, alfa=calor)
        ondas(q, u, ((418, 1080, 0.0), (622, 1066, 0.45), (440, 990, 0.7), (602, 980, 0.2)), alfa=calor, escala=0.75,
              subida=70)
        e = pop(t, tde - 0.1, 0.3, 2.0)
        _colar(q, CEL_DESLIGADO, 520, 1034, escala=0.7 * e)
        if t >= tca - 0.1:
            _colar(q, SOL_MINI, 720, 950, escala=0.9 * pop(t, tca - 0.1, 0.3, 2.2), rot=-u * 30)
        if t >= tes - 0.05:
            _colar(q, XIS, 610, 934, escala=0.78 * pop(t, tes - 0.05, 0.3, 2.4), rot=tremida(t, tes))


# ---------------------------------------------------------------- 2. o carro fechado no sol e os dois termômetros
def _hatch():
    corpo = ("M 34 176 L 28 118 Q 28 100 44 94 L 110 50 Q 122 40 138 40 L 290 40 Q 304 40 314 50 "
             "L 368 100 L 430 110 Q 452 114 452 138 L 452 164 Q 452 176 440 176 Z")
    s = ('<ellipse cx="240" cy="226" rx="212" ry="9" fill="#000000" opacity="0.16"/>'
         f'<path d="{corpo}" fill="{LATARIA}" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
         '<path d="M 50 128 L 440 128" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.3"/>'
         f'<path d="M 74 176 A 52 52 0 0 1 178 176 Z" fill="{OUT}"/>'
         f'<path d="M 318 176 A 52 52 0 0 1 422 176 Z" fill="{OUT}"/>'
         # o celular esquecido no painel, brilhando de quente, atrás do vidro da frente
         '<circle cx="318" cy="84" r="26" fill="#FF6B5A" opacity="0.55"/>'
         f'<path d="M 126 56 L 200 56 L 200 98 L 70 98 Z" fill="{VIDRO_C}" stroke="{OUT}" stroke-width="6" '
         'stroke-linejoin="round"/>'
         f'<path d="M 212 56 L 300 56 L 350 98 L 212 98 Z" fill="{VIDRO_C}" stroke="{OUT}" stroke-width="6" '
         'stroke-linejoin="round" opacity="0.85"/>'
         '<circle cx="318" cy="84" r="20" fill="#FF6B5A" opacity="0.5"/>'
         f'<rect x="309" y="70" width="18" height="27" rx="4" fill="{CORPO_CEL}" stroke="{OUT}" stroke-width="3"/>'
         '<rect x="312" y="73" width="12" height="20" rx="2" fill="#FFB3A6"/>'
         '<path d="M 150 62 L 128 92 M 236 62 L 216 92" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" '
         'opacity="0.7"/>'
         f'<path d="M 206 104 L 206 170" stroke="{OUT}" stroke-width="4" opacity="0.45"/>'
         f'<rect x="150" y="112" width="30" height="8" rx="4" fill="{OUT}" opacity="0.55"/>'
         f'<rect x="250" y="112" width="30" height="8" rx="4" fill="{OUT}" opacity="0.55"/>'
         f'<path d="M 354 96 L 370 82 Q 379 77 381 87 L 376 98 Z" fill="{LATARIA}" stroke="{OUT}" stroke-width="5" '
         'stroke-linejoin="round"/>'
         f'<ellipse cx="444" cy="124" rx="10" ry="9" fill="#FFF3B0" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="24" y="108" width="14" height="24" rx="4" fill="#FF7A6B" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="434" y="152" width="30" height="20" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="16" y="152" width="30" height="20" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>')
    for x in (126, 370):
        s += (f'<circle cx="{x}" cy="182" r="40" fill="#2B2F3A" stroke="{OUT}" stroke-width="6"/>'
              f'<circle cx="{x}" cy="182" r="22" fill="#E3E8EE" stroke="{OUT}" stroke-width="4"/>'
              + "".join(f'<circle cx="{x + 11 * math.cos(a):.1f}" cy="{182 + 11 * math.sin(a):.1f}" r="4" '
                        'fill="#7D8898"/>' for a in (2 * math.pi * k / 4 + 0.4 for k in range(4))))
    return png(svg(480, 240, s))


CARRO = _hatch()


def _cacto():
    partes = (("M 82 214 L 82 44", 40), ("M 82 146 L 38 146 L 38 96", 26), ("M 82 112 L 126 112 L 126 70", 26))
    s = "".join(f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{w + 10}" stroke-linecap="round" '
                'stroke-linejoin="round"/>' for d, w in partes)
    s += "".join(f'<path d="{d}" fill="none" stroke="{CACTO}" stroke-width="{w}" stroke-linecap="round" '
                 'stroke-linejoin="round"/>' for d, w in partes)
    s += (f'<path d="M 76 52 L 76 206 M 89 52 L 89 206" stroke="{CACTO_ESC}" stroke-width="4" opacity="0.75"/>'
          '<path d="M 72 56 L 72 120" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.4"/>')
    return png(svg(170, 236, s))


CACTO_IMG = _cacto()
CADEADO = png(svg(112, 132,
                  f'<path d="M 34 62 L 34 42 A 23 23 0 0 1 80 42 L 80 62" fill="none" stroke="{OUT}" stroke-width="18"/>'
                  '<path d="M 34 62 L 34 42 A 23 23 0 0 1 80 42 L 80 62" fill="none" stroke="#C9D2DC" '
                  'stroke-width="8"/>'
                  f'<rect x="21" y="60" width="82" height="64" rx="14" fill="{OUT}"/>'
                  f'<rect x="16" y="55" width="82" height="64" rx="14" fill="#FFC531" stroke="{OUT}" stroke-width="7"/>'
                  f'<circle cx="57" cy="81" r="9" fill="{OUT}"/>'
                  f'<rect x="53" y="83" width="8" height="20" rx="3" fill="{OUT}"/>'))
REL_C = 85
RELOGIO = png(svg(170, 170,
                  f'<circle cx="{REL_C + 5}" cy="{REL_C + 6}" r="72" fill="{OUT}"/>'
                  f'<circle cx="{REL_C}" cy="{REL_C}" r="72" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>'
                  + "".join(f'<path d="M {REL_C + 52 * math.cos(a):.1f} {REL_C + 52 * math.sin(a):.1f} '
                            f'L {REL_C + 61 * math.cos(a):.1f} {REL_C + 61 * math.sin(a):.1f}" stroke="{OUT}" '
                            f'stroke-width="{6 if k % 3 == 0 else 4}" stroke-linecap="round"/>'
                            for k, a in enumerate(2 * math.pi * j / 12 for j in range(12)))))


def relogio(q, cx, cy, u, escala=1.0):
    """O relógio com o ponteiro dos minutos dando a volta (u de 0 a 1) e a fatia do tempo que passou."""
    if escala <= 0.01:
        return
    colar(q, RELOGIO, cx, cy, escala=escala)
    r = 62 * escala
    with sobre(q) as d:
        if u > 0.002:
            d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * u, fill=rgb(LARANJA) + (140,))
        for ang, comp, larg in ((-90 + 360 * u, 50, 7), (-90 + 30 * u, 32, 9)):
            a = math.radians(ang)
            d.line([(cx, cy), (cx + comp * escala * math.cos(a), cy + comp * escala * math.sin(a))],
                   fill=OUTC + (255,), width=max(1, int(larg * escala)))
        d.ellipse([cx - 9 * escala, cy - 9 * escala, cx + 9 * escala, cy + 9 * escala], fill=OUTC + (255,))


TAG_AZ, TAG_HORA = _etiqueta("ARIZONA (EUA)", 36, ROXO), _etiqueta("1 HORA", 40, LARANJA)
TERMO_C_H = 520
TERMO_C = _termo(TERMO_C_H)
TUBOS_Y = 865
TUBO_AR, TUBO_PAINEL = 476, 704
TAG_47, TAG_70 = _etiqueta("47 °C", 42, VERMELHO), _etiqueta("70 °C", 42, VERMELHO)
TXT_AR, TXT_PAINEL = _texto("AR", 54, AZUL), _texto("PAINEL", 50, LARANJA)
TXT_LIMITE = _texto("LIMITE 35 °C", 42, VERMELHO)
CARRO_A, CARRO_B = (470, 976), (215, 690)


def _nivel(temp):
    return temp / 75


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    u = t
    tca, tfe, tso, taz, tcal = c.t("carro"), c.t("fechado"), c.t("sol"), c.t("arizona"), c.t("calorão")
    tum, tho, tde, tqu, tgr = c.t("uma"), c.t("hora"), c.t("dentro"), c.t("quarenta"), c.t("graus")
    tpa, tse = c.t("painel"), c.t("setenta")
    # o sol: os raios crescem no "sol"
    sol(q, u, 1 + 0.18 * janela(t, tso - 0.05, tso + 0.9, 0.15, 0.4))
    colar(q, SOL_DISCO, *SOL_P)
    b = ease_in_out(clamp((t - tde + 0.3) / 0.5))       # o carro indo para o canto
    fica = 1 - clamp((t - tde + 0.3) / 0.3)             # o que some quando os termômetros entram
    # os cactos do Arizona
    if t >= taz - 0.1 and fica > 0.01:
        e = pop(t, taz - 0.1, 0.3, 2.0)
        _colar(q, CACTO_IMG, 120, 990, escala=0.95 * e, alfa=fica)
        _colar(q, CACTO_IMG, 900, 1004, escala=0.8 * e, alfa=fica)
        _colar(q, TAG_AZ, 250, 700, escala=e, alfa=fica)
    # o bafo quente em cima do carro (mais forte no calorão)
    forca = clamp((t - tso + 0.1) / 0.4) * fica * (0.75 + 0.25 * clamp((t - tcal) / 0.4))
    ondas(q, u, ((380, 850, 0.0), (480, 840, 0.4), (580, 850, 0.75)), alfa=forca, subida=90)
    # o carro
    if t >= tca - 0.1:
        e = pop(t, tca - 0.1, 0.3, 2.0)
        x, y = lerp(CARRO_A[0], CARRO_B[0], b), lerp(CARRO_A[1], CARRO_B[1], b)
        _colar(q, CARRO, x, y, escala=e * lerp(1.1, 0.48, b))
        if t >= tfe - 0.1 and fica > 0.01:
            _colar(q, CADEADO, 420, 790, escala=0.8 * pop(t, tfe - 0.1, 0.3, 2.4), alfa=fica)
    # o relógio: 1 hora no sol
    if t >= tum - 0.15 and fica > 0.01:
        e = pop(t, tum - 0.15, 0.3, 2.0)
        relogio(q, 740, 700, ease_in_out(clamp((t - tum) / max(tho + 0.9 - tum, 0.8))), escala=e * fica)
        if t >= tho - 0.05:
            _colar(q, TAG_HORA, 740, 806, escala=pop(t, tho - 0.05, 0.3, 2.2) * fica)
    # os termômetros: o ar lá dentro e o painel
    if t >= tde - 0.1:
        e = pop(t, tde - 0.1, 0.35, 2.0)
        t_ar = 47 * ease_in_out(clamp((t - tqu) / max(tgr + 0.3 - tqu, 0.6)))
        t_pa = 70 * ease_in_out(clamp((t - tpa) / max(tse + 0.4 - tpa, 0.8)))
        y35 = topo_mercurio(TERMO_C_H, TUBOS_Y, _nivel(35))
        a_lim = clamp((t - tde - 0.2) / 0.3)
        if a_lim > 0.01:
            with sobre(q) as d:
                x = 382
                while x < 800:
                    d.line([(x, y35), (min(x + 26, 800), y35)], fill=rgb(VERMELHO) + (int(255 * a_lim),), width=7)
                    x += 44
            _colar(q, TXT_LIMITE, 378 - TXT_LIMITE.width / 2, y35, escala=a_lim)
        for x, temp, nome, nx, t_tag, tag in ((TUBO_AR, t_ar, TXT_AR, TUBO_AR - 112, tgr, TAG_47),
                                              (TUBO_PAINEL, t_pa, TXT_PAINEL, TUBO_PAINEL + 152, tse + 0.25, TAG_70)):
            termometro(q, TERMO_C, TERMO_C_H, x, TUBOS_Y, _nivel(temp), escala=e)
            _colar(q, nome, nx, TUBOS_Y + 204, escala=e)
            if t >= t_tag:
                topo = topo_mercurio(TERMO_C_H, TUBOS_Y, _nivel(temp))
                _colar(q, tag, x - 10, topo - 46, escala=pop(t, t_tag, 0.3, 2.2))


# ---------------------------------------------------------------- 3. a bateria perde capacidade para sempre
BX0, BY0, BX1, BY1 = 190, 665, 810, 935
BATERIA = png(tela_svg(
    f'<rect x="{BX0 + 9}" y="{BY0 + 11}" width="{BX1 - BX0}" height="{BY1 - BY0}" rx="42" fill="{OUT}"/>'
    f'<rect x="{BX1 - 2}" y="762" width="52" height="92" rx="14" fill="{OUT}"/>'
    f'<rect x="{BX1 - 10}" y="754" width="52" height="92" rx="14" fill="#C9D2DC" stroke="{OUT}" stroke-width="8"/>'
    f'<rect x="{BX0}" y="{BY0}" width="{BX1 - BX0}" height="{BY1 - BY0}" rx="42" fill="#2E3440" stroke="{OUT}" '
    'stroke-width="10"/>'))
CEL_X0, CEL_GAP, CEL_Y0, CEL_Y1 = 214, 14, 689, 911
CEL_LARG = (BX1 - BX0 - 48 - 4 * CEL_GAP) / 5
RACHA = png(svg(240, 240, "".join(
    f'<path d="M 120 6 L 92 64 L 140 104 L 96 158 L 132 232" fill="none" stroke="{cor}" stroke-width="{w}" '
    'stroke-linejoin="round" stroke-linecap="round"/>'
    f'<path d="M 140 104 L 196 124 M 96 158 L 44 176" fill="none" stroke="{cor}" stroke-width="{w}" '
    'stroke-linejoin="round" stroke-linecap="round"/>' for cor, w in ((OUT, 13), ("#FFFFFF", 5)))))
TXT_CARGA = _texto("CARGA", 44, VERDE)
CARGA_X0, CARGA_X1, CARGA_Y = 330, 810, 1040
TERMO_B_H = 300
TERMO_B = _termo(TERMO_B_H)


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    u = t
    tci, tcap, tsem, tdu, tme = c.t("cinco"), c.t("capacidade"), c.t("sempre"), c.t("durar"), c.t("menos")
    tvo, tes = c.t("volta"), c.t("esfria")
    e = pop(t, c.ini - 0.05, 0.35, 2.0)
    calor = clamp((t - tci + 0.1) / 0.4) * (1 - clamp((t - tes) / 0.7))
    # o termômetro ao lado: sobe acima dos 35, desce quando esfria
    nivel = 0.4 + 0.5 * clamp((t - tci + 0.1) / 0.5) - 0.62 * ease_in_out(clamp((t - tes) / 0.9))
    termometro(q, TERMO_B, TERMO_B_H, 96, 800, nivel, escala=0.85 * e)
    # o bafo em cima da bateria
    ondas(q, u, ((300, 650, 0.0), (440, 640, 0.35), (580, 650, 0.7), (710, 640, 0.15)), alfa=calor, subida=80)
    if e <= 0.01:
        return
    # a bateria e as cinco barras: as duas últimas ficam cinzas na "capacidade"
    cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
    cena.alpha_composite(BATERIA)
    morre = ease_in_out(clamp((t - tcap) / 0.6))
    with sobre(cena) as d:
        for k in range(5):
            x0 = CEL_X0 + k * (CEL_LARG + CEL_GAP)
            cor = BARRA_BOA if k < 3 else tuple(int(lerp(a, b, morre)) for a, b in zip(BARRA_BOA, BARRA_MORTA))
            d.rounded_rectangle([x0, CEL_Y0, x0 + CEL_LARG, CEL_Y1], 16, fill=cor + (255,))
            d.rounded_rectangle([x0 + 14, CEL_Y0 + 14, x0 + CEL_LARG - 14, CEL_Y0 + 32], 8, fill=(255, 255, 255, 80))
    if calor > 0.01:
        brilho = 0.75 + 0.25 * math.sin(u * 7)
        with sobre(cena) as d:
            for folga, larg, a in ((30, 14, 70), (18, 12, 150)):
                d.rounded_rectangle([BX0 - folga, BY0 - folga, BX1 + folga, BY1 + folga], 42 + folga,
                                    outline=(255, 84, 52, int(a * calor * brilho)), width=larg)
    if morre > 0.01:
        _colar(cena, RACHA, CEL_X0 + 4 * (CEL_LARG + CEL_GAP) - CEL_GAP / 2, 800, escala=0.95, alfa=morre)
    if t >= tsem - 0.05:
        _colar(cena, CADEADO, CEL_X0 + 4 * (CEL_LARG + CEL_GAP) - CEL_GAP / 2, 806,
               escala=1.05 * pop(t, tsem - 0.05, 0.3, 2.4))
    # a carga: a barra encolhe no "menos"
    if t >= tdu - 0.15:
        ec = pop(t, tdu - 0.15, 0.3, 2.0)
        enc = ease_in_out(clamp((t - tme) / 0.6))
        x1 = lerp(CARGA_X1, CARGA_X0 + 0.6 * (CARGA_X1 - CARGA_X0), enc)
        cor = tuple(int(lerp(a, b, enc)) for a, b in zip(BARRA_BOA, rgb(LARANJA)))
        with sobre(cena) as d:
            d.rounded_rectangle([CARGA_X0 + 4, CARGA_Y - 18, CARGA_X1 + 4, CARGA_Y + 30], 24, fill=OUTC + (int(255 * ec),))
            d.rounded_rectangle([CARGA_X0, CARGA_Y - 24, CARGA_X1, CARGA_Y + 24], 24, fill=(255, 255, 255, int(255 * ec)),
                                outline=OUTC + (int(255 * ec),), width=6)
            if ec > 0.5:
                d.rounded_rectangle([CARGA_X0 + 8, CARGA_Y - 16, x1 - 8, CARGA_Y + 16], 16, fill=cor + (255,))
        _colar(cena, TXT_CARGA, CARGA_X0 - 100, CARGA_Y - 2, escala=ec)
    q.alpha_composite(cena if e > 0.99 else com_alfa(cena, min(e, 1.0)))
    # "não volta" e o frio
    if t >= tvo - 0.05:
        _colar(q, NAO_VOLTA, 916, 720, escala=0.85 * pop(t, tvo - 0.05, 0.3, 2.2), rot=tremida(t, tvo))
    if t >= tes - 0.05:
        _colar(q, FLOCO, 100, 606, escala=0.8 * pop(t, tes - 0.05, 0.3, 2.2), rot=-(t - tes) * 30)


# ---------------------------------------------------------------- 4. o certo: fora do painel, desligado e na sombra
def _painel():
    vidro = "M 84 18 L 456 18 Q 486 18 492 48 L 522 250 L 18 250 L 48 48 Q 54 18 84 18 Z"
    s = (f'<path d="{vidro}" fill="{OUT}" transform="translate(7 8)"/>'
         f'<path d="{vidro}" fill="url(#vidro)" stroke="{OUT}" stroke-width="9" stroke-linejoin="round"/>'
         '<circle cx="410" cy="84" r="34" fill="#FFD23F" stroke="#F7A928" stroke-width="6"/>'
         '<path d="M 112 40 L 74 116 M 150 40 L 116 108" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" '
         'opacity="0.5"/>'
         f'<path d="M 270 18 L 270 32" stroke="{OUT}" stroke-width="8"/>'
         f'<rect x="222" y="28" width="96" height="30" rx="12" fill="#4A5263" stroke="{OUT}" stroke-width="6"/>'
         '<rect x="232" y="35" width="76" height="12" rx="6" fill="#9FD6F5"/>'
         '<circle cx="300" cy="176" r="96" fill="url(#quente)"/>'
         + "".join(f'<path d="M {x} {y} q -12 -12 0 -24 t 0 -24" fill="none" stroke="#FF7F3A" stroke-width="8" '
                   'stroke-linecap="round"/>' for x, y in ((250, 118), (350, 112)))
         + f'<rect x="262" y="106" width="78" height="136" rx="15" fill="{CORPO_CEL}" stroke="{OUT}" stroke-width="7"/>'
         '<rect x="271" y="115" width="60" height="118" rx="10" fill="#FFB3A6"/>'
         f'<rect x="286" y="146" width="30" height="54" rx="7" fill="#FFFFFF" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="292" y="140" width="18" height="7" rx="2" fill="{OUT}"/>'
         f'<rect x="291" y="182" width="20" height="13" rx="3" fill="{VERMELHO}"/>'
         f'<path d="M 0 262 Q 270 212 540 262 L 540 372 L 0 372 Z" fill="#4A5263" stroke="{OUT}" stroke-width="9" '
         'stroke-linejoin="round"/>'
         '<path d="M 26 256 Q 270 216 514 256" fill="none" stroke="#FFFFFF" stroke-width="6" opacity="0.25"/>'
         f'<rect x="374" y="300" width="100" height="30" rx="12" fill="#2E3440" stroke="{OUT}" stroke-width="5"/>'
         f'<circle cx="128" cy="356" r="92" fill="none" stroke="{OUT}" stroke-width="30"/>'
         '<circle cx="128" cy="356" r="92" fill="none" stroke="#5B6578" stroke-width="16"/>'
         f'<path d="M 44 356 L 212 356" stroke="{OUT}" stroke-width="26"/>'
         '<path d="M 44 356 L 212 356" stroke="#5B6578" stroke-width="12"/>'
         f'<circle cx="128" cy="352" r="30" fill="#5B6578" stroke="{OUT}" stroke-width="7"/>')
    defs = ('<linearGradient id="vidro" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D8F1FF"/>'
            '<stop offset="1" stop-color="#9FD6F5"/></linearGradient>'
            '<radialGradient id="quente"><stop offset="0" stop-color="#FF5A3C" stop-opacity="0.7"/>'
            '<stop offset="1" stop-color="#FF5A3C" stop-opacity="0"/></radialGradient>')
    return png(svg(540, 372, s, defs))


PAINEL_IMG = _painel()


def _arvore():
    copa = ((100, 158, 82), (222, 156, 80), (160, 104, 96), (162, 196, 82))
    s = (f'<path d="M 146 210 L 140 410 L 190 410 L 180 210 Z" fill="{TRONCO}" stroke="{OUT}" stroke-width="8" '
         'stroke-linejoin="round"/>')
    s += "".join(f'<circle cx="{x}" cy="{y}" r="{r + 8}" fill="{OUT}"/>' for x, y, r in copa)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{FOLHA}"/>' for x, y, r in copa)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{FOLHA_CLARA}" opacity="0.55"/>'
                 for x, y, r in ((128, 96, 34), (88, 144, 22), (196, 130, 26)))
    return png(svg(322, 420, s))


ARVORE = _arvore()
CEL_P4_A, CEL_P4_B = (760, 860), (800, 908)


def passo_4(q, t, c):
    q.alpha_composite(VEU)
    u = t
    tpa, tpe, teq, tde = c.t("painel"), c.t("pensar"), c.t("esquentou"), c.t("desliga")
    tso, tes = c.t("sombra"), c.t("esfriar")
    t_enq = c.t("você") - 0.3
    sai = 1 - clamp((t - t_enq) / 0.3)
    if sai > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        # o celular no painel do carro, com o X
        e = pop(t, min(tpa - 0.2, c.ini + 0.3), 0.35, 2.0)
        _colar(cena, PAINEL_IMG, 300, 800, escala=0.9 * e)
        if t >= tpe - 0.05:
            _colar(cena, XIS, 300, 790, escala=1.5 * pop(t, tpe - 0.05, 0.3, 2.4), rot=tremida(t, tpe))
        # a sombra da árvore
        if t >= tso - 0.15:
            es = pop(t, tso - 0.15, 0.35, 2.0)
            with sobre(cena) as d:
                d.ellipse([CEL_P4_B[0] - 170 * es, 1042 - 28 * es, CEL_P4_B[0] + 170 * es, 1042 + 28 * es],
                          fill=(30, 40, 60, int(60 * min(es, 1.0))))
            _colar(cena, ARVORE, 880, 820, escala=es)
        # o celular quente: desliga e vai para a sombra
        if t >= teq - 0.1:
            e2 = pop(t, teq - 0.1, 0.3, 2.0)
            frio = clamp((t - tso) / 0.5)
            quente = 1 - clamp((t - tes) / 0.6)
            m = ease_in_out(clamp((t - tso) / 0.6))
            x, y = lerp(CEL_P4_A[0], CEL_P4_B[0], m), lerp(CEL_P4_A[1], CEL_P4_B[1], m)
            _colar(cena, BRASA, x, y, escala=0.9 * e2, alfa=quente * (1 - 0.5 * frio))
            ondas(cena, u, ((x - 110, y + 40, 0.0), (x + 110, y + 30, 0.5), (x - 90, y - 70, 0.25)),
                  alfa=quente * (1 - frio), escala=0.8, subida=80)
            img = misturar(CEL_QUENTE, CEL_DESLIGADO, clamp((t - tde + 0.05) / 0.25))
            _colar(cena, img, x, y, escala=0.8 * e2)
            if t >= tso + 0.3:
                _colar(cena, CERTO, x + 96, y + 110, escala=0.7 * pop(t, tso + 0.3, 0.3, 2.4))
            if t >= tes - 0.05:
                _colar(cena, FLOCO, x - 140, y - 130, escala=0.55 * pop(t, tes - 0.05, 0.3, 2.2),
                       rot=-(t - tes) * 30)
        q.alpha_composite(cena if sai > 0.99 else com_alfa(cena, sai))
    # na enquete, o celular pulando em cima do cartão
    if t >= t_enq:
        e = pop(t, t_enq + 0.1, 0.35, 2.0)
        _colar(q, CEL_G0, 540, 612 - 10 * abs(math.sin((t - t_enq) * 4)), escala=0.34 * e,
               rot=5 * math.sin((t - t_enq) * 4))


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # gancho: o chiado do calor, a bateria, o susto e o "não tem volta"
    por(sizzle(1.1, 0.016), 0.05)
    por(blip(500, 900, 0.08, 0.03), T("bateria"))
    por(buzzer(0.2, 0.018), T("estragar"))
    por(power_down(0.6, 0.022), T("não"))
    por(sizzle(1.0, 0.016), S["fim"] + 0.1)
    # 1. a régua, os marcadores, a faixa verde, o celular desligado e o calor
    por(whoomp(0.03), p1.t("fabricantes") - 0.15)
    por(blip(600, 1000, 0.08, 0.03), p1.t("use"))
    por(tick(0.04), p1.t("zero"))
    por(whirr(0.9, 300, 700, 0.014), p1.t("trinta"))
    por(click(0.05), p1.t("desligado"))
    por(sizzle(1.0, 0.018), p1.t("calor"))
    por(buzzer(0.16, 0.018), p1.t("estraga"))
    # 2. o carro, o cadeado, o sol, o relógio e os termômetros subindo
    por(thump(0.045, 80), p2.t("carro"))
    por(click(0.05), p2.t("fechado"))
    por(shimmer(0.8, 0.02), p2.t("sol"))
    por(blip(700, 1100, 0.08, 0.028), p2.t("arizona"))
    por(whirr(1.0, 500, 1100, 0.014), p2.t("uma"))
    por(whoomp(0.03), p2.t("dentro"))
    por(zip_(1.0, 300, 1000, 0.02), p2.t("quarenta"))
    por(zip_(1.2, 350, 1500, 0.022), p2.t("painel"))
    # 3. a bateria esquenta, perde as barras, o cadeado, a carga encolhe e esfria
    por(sizzle(1.0, 0.018), p3.t("cinco"))
    por(crackle(0.6, 0.02), p3.t("capacidade"))
    por(click(0.05), p3.t("sempre"))
    por(whirr(0.7, 900, 300, 0.014), p3.t("menos"))
    por(buzzer(0.15, 0.016), p3.t("volta"))
    por(shimmer(0.7, 0.02), p3.t("esfria"))
    # 4. o X no painel, o celular quente, desligando e indo para a sombra
    por(buzzer(0.2, 0.02), p4.t("pensar"))
    por(sizzle(0.8, 0.016), p4.t("esquentou"))
    por(power_down(0.6, 0.026), p4.t("desliga"))
    por(whoomp(0.03), p4.t("sombra"))
    por(shimmer(0.6, 0.02), p4.t("esfriar"))
