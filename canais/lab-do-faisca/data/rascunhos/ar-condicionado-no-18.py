"""Desenhos do vídeo "Ar-condicionado no 18 °C gela mais rápido?".

Cenário: o quarto numa tarde de calorão: a parede pêssego com o papel de parede de losangos, a faixa de sol
entrando inclinada, o rodapé branco e o piso de tábuas. O gancho é a capa: o ar-condicionado na parede com o
visor no 18, o ar frio descendo, o controle remoto grande com "18 °C" mandando o sinal e, à direita, o sinal de
acelerar com a interrogação e o termômetro no vermelho, com as ondas de calor; no "dezoito", o controle pisca
com o bipe e, no "gela", a interrogação pula (o fim repete o gancho, para o loop). Nos passos: 1, o controle no
18, o sinal de acelerar riscado no "velocidade" e a pista da temperatura, de 30 a 18 graus, com a bandeira da
META no 18; no "aparelho", o floco corre até a bandeira e o aparelho, que tremia de esforço, dorme (zzz); 2, a
corrida: a pista do controle no 18 e a do controle no 23, com os floquinhos andando juntos de 30 até 23, os
dois visores contando igual, o "=" entre as pistas e o MÁX nas duas; 3, a pista do 23 chega na bandeira
(CHEGOU, com o certo e o zzz) e a do 18 continua, com o MÁX piscando e o visor suando, o relógio girando e a
conta de luz com a seta subindo e as moedas; 4, o controle no 23 com o certo, a porta que fecha, a janela que
fecha com a cortina correndo e o filtro sujo que fica limpo e brilha; na enquete, o controle no 18 pulando em
cima do cartão.
"""

PAREDE0, PAREDE1 = "#FFF1DC", "#FFD9B0"
PISO, PISO_ESC = "#EBBB86", "#D49A62"
QUENTE, QUENTE_ESC = "#FF7A3D", "#E0561C"
FRIO, FRIO_ESC = "#8FD8FF", "#2F8FE8"
LCD, LCD_TXT = "#CDEFD6", "#1F2C3A"
VISOR, VISOR_TXT = "#1E2836", "#7FE6FF"
PLASTICO0, PLASTICO1 = "#FFFFFF", "#DDE5EF"
MADEIRA, MADEIRA_ESC = "#C98B55", "#9E6536"
CORTINA, CORTINA_ESC = "#8C7BF2", "#6A57E0"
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
    """O relógio dos movimentos que não param (o ar, o calor, os brilhos). No fim, conta até o fim do vídeo,
    para o último quadro emendar no primeiro (o loop)."""
    return t - FIM if t >= S["fim"] else t


# ---------------------------------------------------------------- fundo: o quarto no calorão
def _losangos():
    s = ""
    for j in range(15):
        for i in range(10):
            x, y = 54 + i * 108 + (54 if j % 2 else 0), 40 + j * 78
            s += (f'<path d="M {x} {y - 14} L {x + 10} {y} L {x} {y + 14} L {x - 10} {y} Z" fill="#FFFFFF" '
                  f'opacity="0.45"/>')
    return s


def _tabuas():
    s = ""
    for k, y in enumerate(range(1240, 1920, 96)):
        s += f'<path d="M 0 {y} L 1080 {y}" stroke="{PISO_ESC}" stroke-width="5" opacity="0.7"/>'
        for x in range(120 + (k % 2) * 160, 1080, 320):
            s += f'<path d="M {x} {y} L {x} {y + 96}" stroke="{PISO_ESC}" stroke-width="5" opacity="0.55"/>'
    return s


FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="url(#parede)"/>' + _losangos()
    + '<path d="M -40 0 L 330 0 L 1080 760 L 1080 1100 Z" fill="#FFFFFF" opacity="0.22"/>'
    + f'<rect x="0" y="1184" width="1080" height="736" fill="{PISO}"/>' + _tabuas()
    + '<rect x="0" y="1160" width="1080" height="30" fill="#FFFFFF"/>'
    f'<path d="M 0 1160 L 1080 1160 M 0 1190 L 1080 1190" stroke="{OUT}" stroke-width="5" opacity="0.35"/>',
    f'<linearGradient id="parede" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAREDE0}"/>'
    f'<stop offset="0.6" stop-color="{PAREDE1}"/></linearGradient>')


# ---------------------------------------------------------------- o aparelho (a evaporadora, na parede)
def _aparelho(num):
    """O ar-condicionado de parede, com o visor mostrando a meta (840x250)."""
    s = (f'<rect x="16" y="18" width="808" height="200" rx="46" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="808" height="200" rx="46" fill="url(#corpo)" stroke="{OUT}" stroke-width="7"/>'
         '<path d="M 46 66 L 774 66" stroke="#D2DBE6" stroke-width="5" stroke-linecap="round"/>'
         f'<rect x="62" y="146" width="696" height="44" rx="18" fill="#2E3846" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="74" y="160" width="672" height="20" rx="10" fill="#DCE4EE" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="606" y="82" width="150" height="58" rx="14" fill="{VISOR}" stroke="{OUT}" stroke-width="4"/>'
         f'<text x="681" y="127" font-family="Luckiest Guy" font-size="44" fill="{VISOR_TXT}" '
         f'text-anchor="middle">{esc(num)}°</text>'
         '<circle cx="784" cy="111" r="8" fill="#44E08A" stroke="#1E7A48" stroke-width="3"/>')
    defs = (f'<linearGradient id="corpo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PLASTICO0}"/>'
            f'<stop offset="1" stop-color="{PLASTICO1}"/></linearGradient>')
    return png(svg(840, 250, s, defs))


APARELHO_18, APARELHO_23 = _aparelho(18), _aparelho(23)


def _ar():
    """Uma corrente de ar frio, ondulada (70x260)."""
    d = "M 35 6 C 64 46 6 86 35 126 C 64 166 6 206 35 246"
    return png(svg(70, 260, f'<path d="{d}" fill="none" stroke="{FRIO}" stroke-width="18" stroke-linecap="round"/>'
                            f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" '
                            'opacity="0.9"/>'))


AR = _ar()


def _floco(r=46):
    """O floco de neve: seis braços com as pontas redondas e os galhinhos (o frio)."""
    c = r + 14
    s = ""
    for camada, (cor, w) in enumerate(((FRIO_ESC, 16), ("#FFFFFF", 7))):
        for k in range(6):
            a = math.radians(k * 60 - 90)
            x1, y1 = c + r * math.cos(a), c + r * math.sin(a)
            s += (f'<path d="M {c} {c} L {x1:.1f} {y1:.1f}" stroke="{cor}" stroke-width="{w}" '
                  'stroke-linecap="round"/>')
            for sinal in (-1, 1):
                b = a + sinal * math.radians(42)
                x0, y0 = c + 0.55 * r * math.cos(a), c + 0.55 * r * math.sin(a)
                s += (f'<path d="M {x0:.1f} {y0:.1f} L {x0 + 0.34 * r * math.cos(b):.1f} '
                      f'{y0 + 0.34 * r * math.sin(b):.1f}" stroke="{cor}" stroke-width="{w}" stroke-linecap="round"/>')
        s += f'<circle cx="{c}" cy="{c}" r="{9 if camada == 0 else 5}" fill="{cor}"/>'
    return png(svg(2 * c, 2 * c, s))


FLOCO = _floco()


def _onda():
    """Uma onda de calor subindo (50x130)."""
    d = "M 25 124 C 46 100 4 80 25 56 C 46 32 4 20 25 6"
    return png(svg(50, 130, f'<path d="{d}" fill="none" stroke="{QUENTE}" stroke-width="10" stroke-linecap="round"/>'))


ONDA = _onda()


# ---------------------------------------------------------------- o controle remoto
def _controle(num):
    """O controle remoto com a meta no visor (250x540)."""
    s = (f'<rect x="16" y="18" width="222" height="510" rx="66" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="222" height="510" rx="66" fill="url(#plast)" stroke="{OUT}" stroke-width="7"/>'
         '<rect x="87" y="16" width="60" height="18" rx="8" fill="#3A4150"/>'
         f'<rect x="30" y="56" width="174" height="152" rx="20" fill="{LCD}" stroke="{OUT}" stroke-width="5"/>'
         f'<text x="104" y="176" font-family="Luckiest Guy" font-size="100" fill="{LCD_TXT}" '
         f'text-anchor="middle">{esc(num)}</text>'
         f'<text x="176" y="112" font-family="Luckiest Guy" font-size="38" fill="{LCD_TXT}" '
         'text-anchor="middle">°C</text>')
    for cx, sinal in ((72, "-"), (162, "+")):
        s += f'<circle cx="{cx}" cy="272" r="34" fill="#BFE3FF" stroke="{OUT}" stroke-width="5"/>'
        s += f'<path d="M {cx - 14} 272 L {cx + 14} 272" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
        if sinal == "+":
            s += f'<path d="M {cx} 258 L {cx} 286" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
    s += (f'<circle cx="117" cy="374" r="40" fill="{VERMELHO}" stroke="{OUT}" stroke-width="5"/>'
          '<path d="M 103 360 A 20 20 0 1 0 131 360" fill="none" stroke="#FFFFFF" stroke-width="7" '
          'stroke-linecap="round"/><path d="M 117 350 L 117 372" stroke="#FFFFFF" stroke-width="7" '
          'stroke-linecap="round"/>')
    for cx in (62, 117, 172):
        s += f'<circle cx="{cx}" cy="462" r="20" fill="#CBD3DE" stroke="{OUT}" stroke-width="4"/>'
    defs = (f'<linearGradient id="plast" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PLASTICO0}"/>'
            f'<stop offset="1" stop-color="{PLASTICO1}"/></linearGradient>')
    return png(svg(250, 540, s, defs))


CONTROLE_18, CONTROLE_23 = _controle(18), _controle(23)
SINAL = png(svg(120, 140, "".join(
    f'<path d="M {20 + 26 * k} {104 - 30 * k} A {40 + 30 * k} {40 + 30 * k} 0 0 1 {64 + 38 * k} {124 - 8 * k}" '
    f'fill="none" stroke="{AZUL}" stroke-width="9" stroke-linecap="round" opacity="{1 - 0.22 * k:.2f}"/>'
    for k in range(3))))


def _brilho_lcd(q, cx, cy, escala, rot, f):
    """O visor do controle pisca (um clarão branco por cima), no bipe."""
    if f <= 0.01:
        return
    a = math.radians(rot)
    dx, dy = (117 - 125) * escala, (132 - 270) * escala          # do centro do controle até o visor
    x, y = cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a)
    w, h = 176 * escala, 150 * escala
    with sobre(q) as d:
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=int(18 * escala),
                            fill=(255, 255, 255, int(150 * f)))


# ---------------------------------------------------------------- o sinal de acelerar, a bandeira e os ícones
_TRIANGULOS = "M 26 28 L 112 80 L 26 132 Z M 108 28 L 194 80 L 108 132 Z"
VELOZ = png(svg(230, 160,
                f'<path d="{_TRIANGULOS}" fill="{OUT}" transform="translate(8 8)" stroke="{OUT}" stroke-width="8" '
                'stroke-linejoin="round"/>'
                f'<path d="{_TRIANGULOS}" fill="{LARANJA}" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'))


def _bandeira(fase):
    """A bandeira quadriculada de chegada, tremulando (190x175; o pé do mastro fica em 20, 170)."""
    def borda(y0, k):
        return [(28 + 150 * i / 10, y0 + 7 * math.sin(fase + i * 0.7) * (i / 10) + k) for i in range(11)]
    cima, baixo = borda(14, 0), borda(94, 0)
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in cima) + " L " + " L ".join(
        f"{x:.1f} {y:.1f}" for x, y in reversed(baixo)) + " Z"
    quadros = ""
    for i in range(8):
        for j in range(4):
            if (i + j) % 2 == 0:
                x = 28 + i * 150 / 8
                dy = 7 * math.sin(fase + (i + 0.5) * 150 / 8 / 15 * 0.7) * ((i + 0.5) / 8)
                quadros += f'<rect x="{x:.1f}" y="{14 + j * 20 + dy - 2:.1f}" width="{150 / 8 + 0.6:.1f}" height="21" fill="{OUT}"/>'
    s = (f'<rect x="13" y="6" width="14" height="166" rx="6" fill="{OUT}"/>'
         f'<path d="{d}" fill="{OUT}" transform="translate(6 7)" opacity="0.9"/>'
         f'<clipPath id="pano"><path d="{d}"/></clipPath>'
         f'<g clip-path="url(#pano)"><path d="{d}" fill="#FFFFFF"/>{quadros}</g>'
         f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
         f'<circle cx="20" cy="8" r="9" fill="{AMARELO}" stroke="{OUT}" stroke-width="4"/>')
    return png(svg(190, 175, s))


BANDEIRAS = [_bandeira(2 * math.pi * k / 8) for k in range(8)]
PE_BANDEIRA = (20, 170)


def bandeira(q, x, y, t, escala=1.0):
    """A bandeira com o pé do mastro em (x, y)."""
    if escala <= 0.01:
        return
    img = BANDEIRAS[int(t * 10) % 8]
    _colar(q, img, x + (95 - PE_BANDEIRA[0]) * escala, y - (PE_BANDEIRA[1] - 87.5) * escala, escala=escala)


ZS = [_texto("Z", fs, AZUL) for fs in (40, 52, 64)]


def zzz(q, x, y, t, t0, alfa=1.0):
    """O zzz do aparelho descansando, subindo."""
    if t < t0 or alfa <= 0.01:
        return
    for i, img in enumerate(ZS):
        f = ((t - t0) * 0.6 + i / 3) % 1.0
        _colar(q, img, x + 30 * i + 10 * math.sin(f * 6), y - 90 * f - 30 * i, escala=0.7 + 0.5 * f,
               alfa=alfa * math.sin(math.pi * f) * clamp((t - t0) / 0.3))


GOTA = png(svg(44, 60, f'<path d="M 22 4 C 30 20 40 30 40 40 A 18 18 0 0 1 4 40 C 4 30 14 20 22 4 Z" '
                       f'fill="{FRIO}" stroke="{OUT}" stroke-width="4"/>'
                       '<ellipse cx="16" cy="38" rx="4" ry="7" fill="#FFFFFF" opacity="0.8"/>'))
IGUAL = png(svg(140, 110, "".join(
    f'<rect x="{12 + d}" y="{y + d}" width="112" height="30" rx="15" fill="{cor}" stroke="{OUT}" stroke-width="6"/>'
    for y in (14, 62) for d, cor in ((6, OUT), (0, AZUL)))))
TAG_MAX = _etiqueta("MÁX", 32, VERMELHO)
TAG_CHEGOU = _etiqueta("CHEGOU!", 32, VERDE)


# ---------------------------------------------------------------- a pista da temperatura
PAD = 40
LX0, LW, LH = 236, 620, 58             # a pista: de x 236 até 856; 30 graus na esquerda, 18 na direita


def _x(temp):
    """Onde fica a temperatura na pista."""
    return LX0 + (30 - temp) / 12 * LW


def _pista_fundo(marcas=True):
    s = (f'<rect x="{PAD + 7}" y="9" width="{LW}" height="{LH}" rx="{LH / 2}" fill="{OUT}"/>'
         f'<rect x="{PAD}" y="2" width="{LW}" height="{LH}" rx="{LH / 2}" fill="#FFFFFF"/>')
    if not marcas:
        return png(svg(LW + 2 * PAD, LH + 80, s))
    for k in range(13):
        x = PAD + k / 12 * LW
        h = 18 if k in (0, 7, 12) else 10
        s += (f'<path d="M {x:.1f} {LH + 14} L {x:.1f} {LH + 14 + h}" stroke="{OUT}" stroke-width="4" '
              'stroke-linecap="round"/>')
    for temp in (30, 23, 18):
        x = PAD + (30 - temp) / 12 * LW
        s += (f'<text x="{x:.1f}" y="{LH + 66}" font-family="Fredoka" font-weight="700" font-size="32" '
              f'fill="{OUT}" text-anchor="middle">{temp}°</text>')
    return png(svg(LW + 2 * PAD, LH + 80, s))


PISTA_FUNDO, PISTA_LISA = _pista_fundo(), _pista_fundo(marcas=False)
PISTA_BORDA = png(svg(LW + 2 * PAD, LH + 80, f'<rect x="{PAD}" y="2" width="{LW}" height="{LH}" rx="{LH / 2}" '
                                             f'fill="none" stroke="{OUT}" stroke-width="7"/>'))
_g = np.zeros((LH, LW, 4), np.uint8)
_a, _b = np.array(rgb(QUENTE), float), np.array(rgb(FRIO_ESC), float)
_m = np.linspace(0, 1, LW)[:, None]
_g[..., :3] = (_a * (1 - _m) + _b * _m).astype(np.uint8)[None, :, :]
_g[..., 3] = 255
GRADIENTE = Image.fromarray(_g)
del _g, _a, _b, _m


def pista(q, yb, temp, t, alvo=None, escala=1.0, floco=True, marcas=True):
    """A pista na altura yb, cheia até a temperatura `temp`, com a bandeira na meta (se `alvo`)."""
    if escala <= 0.01:
        return
    x0, y0 = LX0 - PAD, yb - LH / 2 - 2
    camada = Image.new("RGBA", (LW + 2 * PAD, LH + 80), (0, 0, 0, 0))
    camada.alpha_composite(PISTA_FUNDO if marcas else PISTA_LISA)
    w = int(round(clamp((30 - temp) / 12) * LW))
    if w > 2:
        mascara = Image.new("L", (LW, LH), 0)
        ImageDraw.Draw(mascara).rounded_rectangle([0, 0, max(w, LH // 2), LH - 1], radius=min(LH // 2, max(w, 4) // 2),
                                                  fill=255)
        cheio = GRADIENTE.copy()
        cheio.putalpha(mascara)
        camada.alpha_composite(cheio, (PAD, 2))
    camada.alpha_composite(PISTA_BORDA)
    if escala < 0.999:
        _colar(q, camada, x0 + camada.width / 2, y0 + camada.height / 2, escala=escala)
    else:
        q.alpha_composite(camada, (int(x0), int(y0)))
    if alvo is not None:
        bandeira(q, _x(alvo), yb - LH / 2, t, escala=0.9 * escala)
    if floco and w > 2:
        _colar(q, FLOCO, LX0 + w, yb, escala=0.62 * escala, rot=-t * 90)


VISORES = {n: png(svg(170, 100,
                      f'<rect x="10" y="12" width="152" height="80" rx="18" fill="{OUT}"/>'
                      f'<rect x="4" y="4" width="152" height="80" rx="18" fill="{VISOR}" stroke="{OUT}" stroke-width="6"/>'
                      f'<text x="80" y="66" font-family="Luckiest Guy" font-size="54" fill="{VISOR_TXT}" '
                      f'text-anchor="middle">{n}°</text>')) for n in range(16, 33)}


def visor(q, yb, temp, escala=1.0, treme=0.0):
    _colar(q, VISORES[int(round(clamp(temp, 16, 32)))], 122 + treme, yb, escala=escala)


# ---------------------------------------------------------------- a conta de luz, o relógio e as moedas
def _conta():
    s = (f'<rect x="14" y="16" width="230" height="290" rx="14" fill="{OUT}"/>'
         f'<path d="M 6 6 L 190 6 L 236 52 L 236 296 L 6 296 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="6" '
         'stroke-linejoin="round"/>'
         f'<path d="M 190 6 L 190 52 L 236 52" fill="#E8EDF3" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
         f'<rect x="26" y="26" width="150" height="40" rx="10" fill="{VERMELHO}"/>'
         '<text x="101" y="56" font-family="Luckiest Guy" font-size="26" fill="#FFFFFF" text-anchor="middle">LUZ</text>')
    for k, w in enumerate((180, 150, 170)):
        s += f'<rect x="28" y="{92 + k * 30}" width="{w}" height="12" rx="6" fill="#D6DEE8"/>'
    s += (f'<text x="120" y="262" font-family="Luckiest Guy" font-size="70" fill="{VERMELHO}" stroke="{OUT}" '
          'stroke-width="3" text-anchor="middle">R$</text>')
    return png(svg(250, 312, s))


CONTA = _conta()
SETA_SOBE = png(svg(120, 190, f'<path d="M 60 8 L 112 74 L 80 74 L 80 180 L 40 180 L 40 74 L 8 74 Z" '
                              f'fill="{VERMELHO}" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'))
MOEDA = png(svg(80, 80, f'<circle cx="42" cy="43" r="34" fill="{OUT}"/>'
                        f'<circle cx="38" cy="38" r="34" fill="#FFD24A" stroke="{OUT}" stroke-width="5"/>'
                        '<circle cx="38" cy="38" r="23" fill="none" stroke="#E0A71C" stroke-width="4"/>'
                        '<text x="38" y="53" font-family="Luckiest Guy" font-size="38" fill="#B07800" '
                        'text-anchor="middle">$</text>'))


def _relogio():
    s = (f'<circle cx="96" cy="100" r="82" fill="{OUT}"/>'
         f'<circle cx="90" cy="94" r="82" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>')
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 62 if k % 3 else 56
        s += (f'<path d="M {90 + r0 * math.sin(a):.1f} {94 - r0 * math.cos(a):.1f} L {90 + 72 * math.sin(a):.1f} '
              f'{94 - 72 * math.cos(a):.1f}" stroke="{OUT}" stroke-width="{6 if k % 3 == 0 else 3}" '
              'stroke-linecap="round"/>')
    return png(svg(184, 190, s))


RELOGIO = _relogio()


def relogio(q, cx, cy, t, giro, escala=1.0):
    """O relógio com os ponteiros girando (`giro` voltas do ponteiro grande)."""
    if escala <= 0.01:
        return
    _colar(q, RELOGIO, cx, cy, escala=escala)
    x, y = cx + (90 - 92) * escala, cy + (94 - 95) * escala
    with sobre(q) as d:
        for voltas, comp, larg, cor in ((giro / 12, 38, 9, OUTC), (giro, 60, 6, rgb(VERMELHO))):
            a = 2 * math.pi * voltas
            d.line([x, y, x + comp * escala * math.sin(a), y - comp * escala * math.cos(a)], fill=tuple(cor) + (255,),
                   width=max(2, int(larg * escala)))
        r = 9 * escala
        d.ellipse([x - r, y - r, x + r, y + r], fill=OUTC + (255,))


# ---------------------------------------------------------------- o certo: a porta, a janela e o filtro
def _porta_batente():
    """O batente com o lado de fora quente (o sol e o céu laranja) aparecendo (220x320)."""
    s = (f'<rect x="12" y="14" width="200" height="300" rx="10" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="200" height="300" rx="10" fill="{MADEIRA_ESC}" stroke="{OUT}" stroke-width="6"/>'
         f'<rect x="24" y="24" width="164" height="282" fill="#FFB067"/>'
         f'<circle cx="140" cy="84" r="30" fill="#FFE26B" stroke="{QUENTE_ESC}" stroke-width="5"/>'
         f'<rect x="24" y="230" width="164" height="76" fill="#F29B4B"/>')
    return png(svg(220, 320, s))


def _porta_folha():
    s = (f'<rect x="3" y="3" width="158" height="276" rx="6" fill="{MADEIRA}" stroke="{OUT}" stroke-width="6"/>'
         f'<rect x="24" y="24" width="116" height="100" rx="6" fill="none" stroke="{MADEIRA_ESC}" stroke-width="6"/>'
         f'<rect x="24" y="148" width="116" height="110" rx="6" fill="none" stroke="{MADEIRA_ESC}" stroke-width="6"/>'
         f'<circle cx="136" cy="142" r="10" fill="{AMARELO}" stroke="{OUT}" stroke-width="4"/>')
    return png(svg(164, 282, s))


PORTA_BATENTE, PORTA_FOLHA = _porta_batente(), _porta_folha()


def porta(q, cx, cy, fecha, escala=1.0):
    """A porta abrindo para o quente (fecha = 0) ou fechada (fecha = 1); as dobradiças ficam à esquerda."""
    if escala <= 0.01:
        return
    _colar(q, PORTA_BATENTE, cx, cy, escala=escala)
    f = 0.18 + 0.82 * clamp(fecha)
    w, h = max(2, int(PORTA_FOLHA.width * f * escala)), max(2, int(PORTA_FOLHA.height * escala))
    folha = PORTA_FOLHA.resize((w, h), Image.LANCZOS)
    x = int(round(cx - (110 - 24) * escala))
    y = int(round(cy - (160 - 24) * escala))
    q.alpha_composite(folha, (x, y))


def _janela_fundo():
    s = (f'<rect x="12" y="14" width="300" height="240" rx="12" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="300" height="240" rx="12" fill="#FFFFFF" stroke="{OUT}" stroke-width="6"/>'
         '<rect x="24" y="24" width="264" height="204" fill="#FFB36B"/>'
         f'<circle cx="208" cy="90" r="38" fill="#FFE26B" stroke="{QUENTE_ESC}" stroke-width="5"/>'
         '<path d="M 24 190 Q 90 160 150 186 Q 220 160 288 184 L 288 228 L 24 228 Z" fill="#F08F45"/>')
    return png(svg(320, 260, s))


JANELA_FUNDO = _janela_fundo()
VIDRO = png(svg(140, 212, f'<rect x="4" y="4" width="132" height="204" fill="#CFEFFF" opacity="0.75" stroke="{OUT}" '
                          'stroke-width="6"/><path d="M 30 40 L 60 20 M 30 80 L 90 36" stroke="#FFFFFF" '
                          'stroke-width="8" stroke-linecap="round" opacity="0.9"/>'))


def _cortina(espelho=False):
    d = "M 4 4 L 150 4 C 140 60 158 120 146 180 C 138 220 150 250 142 276 L 4 276 Z"
    s = f'<path d="{d}" fill="{CORTINA}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
    for x in (40, 80, 118):
        s += f'<path d="M {x} 12 C {x - 8} 100 {x + 8} 180 {x} 268" stroke="{CORTINA_ESC}" stroke-width="7" fill="none"/>'
    img = png(svg(160, 282, s))
    return img.transpose(Image.FLIP_LEFT_RIGHT) if espelho else img


CORTINA_E, CORTINA_D = _cortina(), _cortina(espelho=True)


def janela_quarto(q, cx, cy, fecha, corre, escala=1.0):
    """A janela: o vidro corre da esquerda (fecha) e as duas cortinas vêm das pontas para o meio (corre)."""
    if escala <= 0.01:
        return
    _colar(q, JANELA_FUNDO, cx, cy, escala=escala)
    f, c_ = ease_in_out(fecha), ease_in_out(corre)
    _colar(q, VIDRO, cx - 66 * escala - 120 * (1 - f) * escala, cy + 3 * escala, escala=escala,
           alfa=clamp(f * 3))
    _colar(q, VIDRO, cx + 66 * escala, cy + 3 * escala, escala=escala)
    if c_ > 0.01:
        _colar(q, CORTINA_E, cx - 150 * escala + 76 * c_ * escala, cy, escala=escala * (0.55 + 0.45 * c_))
        _colar(q, CORTINA_D, cx + 150 * escala - 76 * c_ * escala, cy, escala=escala * (0.55 + 0.45 * c_))


def _filtro(limpo):
    fundo, risco = ("#F4F8FC", "#B9C7D6") if limpo else ("#A7A08F", "#7E7665")
    s = (f'<rect x="12" y="14" width="250" height="180" rx="16" fill="{OUT}"/>'
         f'<rect x="6" y="6" width="250" height="180" rx="16" fill="{fundo}" stroke="{OUT}" stroke-width="6"/>')
    for x in range(30, 240, 22):
        s += f'<path d="M {x} 22 L {x} 170" stroke="{risco}" stroke-width="5"/>'
    for y in range(34, 170, 22):
        s += f'<path d="M 22 {y} L 240 {y}" stroke="{risco}" stroke-width="5"/>'
    if not limpo:
        rnd = random.Random(8)
        for _ in range(16):
            s += (f'<circle cx="{rnd.uniform(30, 230):.0f}" cy="{rnd.uniform(30, 160):.0f}" r="{rnd.uniform(8, 18):.0f}" '
                  'fill="#6E6656" opacity="0.6"/>')
    return png(svg(270, 200, s))


FILTRO_SUJO, FILTRO_LIMPO = _filtro(False), _filtro(True)
TAG_INMETRO = _etiqueta("INMETRO: 23 °C", 30, VERDE)


# ---------------------------------------------------------------- gancho (a capa)
AP_G = (540, 730)                     # o aparelho na parede
CTRL_G, CTRL_G_E, CTRL_G_R = (286, 1150), 0.62, -14
VELOZ_G = (718, 968)
TERMO_G = (922, 1060)


def _ar_descendo(q, u, x0, x1, y0, comp, n=5, escala=1.0, alfa=1.0):
    """As correntes de ar frio saindo do aparelho e descendo."""
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(n - 1, 1)
        f = (u * 0.7 + i * 0.37) % 1.0
        _colar(q, AR, x + 8 * math.sin(u * 2 + i), y0 + comp * f, escala=escala * (0.75 + 0.25 * f),
               alfa=alfa * math.sin(math.pi * f))


def gancho(q, t, c):
    u = _u(t)
    tde, tge = c.t("dezoito"), c.t("gela")
    # as ondas de calor subindo do chão, atrás do termômetro
    for i, x in enumerate((830, 880, 1000)):
        f = (u * 0.45 + i * 0.33) % 1.0
        _colar(q, ONDA, x, 1180 - 170 * f, escala=0.9, alfa=0.8 * math.sin(math.pi * f))
    _ar_descendo(q, u, 250, 830, 960, 150)
    _colar(q, APARELHO_18, *AP_G, escala=1.0)
    # o controle mandando o sinal; no "dezoito", pisca com o bipe
    bip = janela(t, tde - 0.05, tde + 0.35, 0.05, 0.2)
    _colar(q, SINAL, CTRL_G[0] + 104, CTRL_G[1] - 236, escala=0.7 + 0.06 * math.sin(u * 6), rot=-10,
           alfa=0.55 + 0.45 * abs(math.sin(u * 3)))
    _colar(q, CONTROLE_18, *CTRL_G, escala=CTRL_G_E * (1 + 0.05 * bip), rot=CTRL_G_R)
    _brilho_lcd(q, *CTRL_G, CTRL_G_E, CTRL_G_R, 0.9 * bip)
    # o sinal de acelerar com a interrogação, que pula no "gela"
    _colar(q, VELOZ, *VELOZ_G, escala=0.78 + 0.03 * math.sin(u * 5))
    pulo = 18 * janela(t, tge - 0.05, tge + 0.6, 0.1, 0.3) * abs(math.sin((t - tge) * 9))
    _colar(q, PERGUNTA, VELOZ_G[0] + 100, VELOZ_G[1] - 60 - pulo, escala=1.0, rot=12)
    _colar(q, TERMO, *TERMO_G, escala=0.42, rot=4 * math.sin(u * 2))


# ---------------------------------------------------------------- 1. a meta: o número não é velocidade
CTRL_1, CTRL_1_E, CTRL_1_R = (196, 826), 0.64, -6
VELOZ_1 = (506, 742)
AP_1 = (808, 742)
Y1 = 1086                               # a pista deste passo
TAG_META = _etiqueta("META: 18 °C", 32, ROXO)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tnu, tve, tme, tap, tfo = c.t("número"), c.t("velocidade"), c.t("meta"), c.t("aparelho"), c.t("forçar")
    u = t
    e = pop(t, c.ini + 0.05, 0.3, 1.8)
    # o aparelho: treme de esforço enquanto o floco corre e, na bandeira, para e dorme
    corre0, corre1 = tap - 0.1, tfo + 0.25
    p = ease_in_out(clamp((t - corre0) / max(corre1 - corre0, 0.5)))
    esforco = janela(t, corre0, corre1, 0.15, 0.15)
    parado = t >= corre1
    _ar_descendo(q, u, AP_1[0] - 110, AP_1[0] + 110, AP_1[1] + 48, 110, n=3, escala=0.55,
                 alfa=e * (0.25 if parado else 1.0))
    _colar(q, APARELHO_18, AP_1[0] + 5 * math.sin(t * 40) * esforco, AP_1[1], escala=0.38 * e)
    zzz(q, AP_1[0] + 150, AP_1[1] - 40, t, corre1 + 0.05)
    # o controle, que pisca no "número"
    bip = janela(t, tnu - 0.05, tnu + 0.4, 0.05, 0.2)
    _colar(q, CONTROLE_18, *CTRL_1, escala=CTRL_1_E * e * (1 + 0.05 * bip), rot=CTRL_1_R)
    if e > 0.97:
        _brilho_lcd(q, *CTRL_1, CTRL_1_E, CTRL_1_R, 0.9 * bip)
    # não é velocidade: o sinal de acelerar, riscado
    v = pop(t, tve - 0.1, 0.3, 2.0)
    _colar(q, VELOZ, *VELOZ_1, escala=0.72 * v)
    _colar(q, XIS, VELOZ_1[0] + 4, VELOZ_1[1], escala=0.8 * pop(t, tve + 0.3, 0.26, 2.2))
    # é a meta: a pista com a bandeira no 18; a etiqueta sai do controle e vai até a bandeira
    m = pop(t, tme - 0.1, 0.32, 1.6)
    if m > 0.01:
        pista(q, Y1, 30 - 12 * p, t, alvo=18, escala=min(m, 1.0) if m < 1 else 1.0)
        visor(q, Y1, 30 - 12 * p, escala=m)
        f = ease_out_cubic(clamp((t - tme) / 0.55))
        x0, y0 = CTRL_1[0] + 10, CTRL_1[1] - 120
        x1, y1 = _x(18) - 170, Y1 - 150
        _colar(q, TAG_META, lerp(x0, x1, f), lerp(y0, y1, f) - 60 * math.sin(math.pi * f), escala=0.6 + 0.4 * f)
    if parado:
        _colar(q, CERTO, _x(18) + 120, Y1 - 10, escala=0.7 * pop(t, corre1, 0.28, 2.2))


# ---------------------------------------------------------------- 2. o mesmo ritmo: a corrida do 18 e do 23
YA, YB = 776, 1070                      # as duas pistas
TAG_NO18, TAG_NO23 = _etiqueta("CONTROLE NO 18", 31, AZUL), _etiqueta("CONTROLE NO 23", 31, AZUL)


def _corrida(c2):
    """A temperatura das duas pistas no passo 2: as duas descem juntas de 30 até 23."""
    t0, t1 = c2.t("gela") - 0.2, c2.t("máximo") + 0.5
    return t0, t1


def _temp_corrida(t, t0, t1):
    return 30 - 7 * ease_in_out_sine(clamp((t - t0) / max(t1 - t0, 0.8)))


def _linha(q, t, yb, temp, alvo, tag, e, max_=0.0, treme=0.0, marcas=True):
    """Uma pista com o visor e a etiqueta do controle em cima, à esquerda."""
    if e <= 0.01:
        return
    _colar(q, tag, 60 + tag.width / 2 - 8, yb - 96, escala=e)
    pista(q, yb, temp, t, alvo=alvo, escala=min(e, 1.0) if e < 1 else 1.0, marcas=marcas)
    visor(q, yb, temp, escala=e, treme=treme)
    if max_ > 0.01:
        _colar(q, TAG_MAX, 60 + tag.width + 52, yb - 96, escala=max_)


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tde, tvi, tri, tma = c.t("dezoito"), c.t("vinte"), c.t("ritmo"), c.t("máximo")
    t0, t1 = _corrida(c)
    temp = _temp_corrida(t, t0, t1)
    ea, eb = pop(t, tde - 0.15, 0.32, 1.6), pop(t, tvi - 0.15, 0.32, 1.6)
    mx = pop(t, tma - 0.1, 0.3, 2.0) * (1 + 0.06 * math.sin(t * 9))
    _linha(q, t, YA, temp, 18, TAG_NO18, ea, max_=mx)
    _linha(q, t, YB, temp, 23, TAG_NO23, eb, max_=mx)
    # o "=" entre as pistas, no "ritmo"
    _colar(q, IGUAL, 990, (YA + YB) / 2 - 10, escala=pop(t, tri - 0.1, 0.3, 2.2))


# ---------------------------------------------------------------- 3. a conta: no 18, ele não para de forçar
YA3, YB3 = 716, 934
RELOGIO_P, CONTA_P, SETA_P = (190, 1085), (560, 1078), (800, 1090)


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tdi, tde, tfo, tte, tco, tso = (c.t("diferença"), c.t("dezoito"), c.t("forçar"), c.t("tempo"), c.t("conta"),
                                    c.t("sobe"))
    u = t
    # a pista do 23 já chegou: CHEGOU, o certo e o zzz
    _linha(q, t, YB3, 23, 23, TAG_NO23, 1.0, marcas=False)
    _colar(q, TAG_CHEGOU, _x(23) + 230, YB3 - 74, escala=pop(t, tdi - 0.1, 0.3, 2.0))
    _colar(q, CERTO, _x(23) + 372, YB3 - 74, escala=0.6 * pop(t, tdi + 0.1, 0.26, 2.2))
    # a pista do 18 continua: o MÁX piscando, o visor suando e a temperatura descendo devagar até uns 20
    temp = 23 - 3 * clamp((t - tde) / max(c.fim - tde, 1.0))
    forca = janela(t, tfo - 0.1, c.fim + 1, 0.2, 0.2)
    _linha(q, t, YA3, temp, 18, TAG_NO18, 1.0, max_=1.0 + 0.12 * abs(math.sin(t * 8)) * forca,
           treme=4 * math.sin(t * 38) * forca, marcas=False)
    for i in range(2):
        f = ((t - tfo) * 1.3 + i * 0.5) % 1.0
        if t > tfo:
            _colar(q, GOTA, 208 + 20 * i, YA3 - 30 + 70 * f, escala=0.7, alfa=math.sin(math.pi * f))
    # mais tempo ligado: o relógio girando
    r = pop(t, tte - 0.15, 0.3, 1.8)
    relogio(q, *RELOGIO_P, t, max(0.0, t - tte) * 1.6, escala=0.9 * r)
    # a conta de luz: a folha, a seta subindo e as moedas saindo
    k = pop(t, tco - 0.15, 0.3, 1.8)
    _colar(q, CONTA, *CONTA_P, escala=0.66 * k, rot=-4 + 2 * math.sin(u * 3))
    s = pop(t, tso - 0.1, 0.3, 2.0)
    if s > 0.01:
        _colar(q, SETA_SOBE, SETA_P[0], SETA_P[1] - 30 * clamp((t - tso) / 0.6) - 6 * math.sin(u * 6), escala=0.86 * s)
        for i in range(3):
            f = ((t - tso) * 0.9 + i / 3) % 1.0
            _colar(q, MOEDA, 372 + 40 * math.sin(i * 2.1), CONTA_P[1] + 70 - 110 * f, escala=0.55,
                   alfa=math.sin(math.pi * f), rot=180 * f)


# ---------------------------------------------------------------- 4. o certo: 23 °C, porta, janela, cortina e filtro
CTRL_4, CTRL_4_E, CTRL_4_R = (200, 786), 0.6, -8
PORTA_P, JANELA_P, FILTRO_P = (800, 770), (300, 1070), (790, 1070)


def passo_4(q, t, c):
    q.alpha_composite(VEU)
    tin, tvi, tpo, tja, tco, tfi, tli = (c.t("Inmetro"), c.t("vinte"), c.t("porta"), c.t("janela"), c.t("cortina"),
                                         c.t("filtro"), c.t("limpo"))
    t_enq = c.t("você") - 0.3
    u = t
    v = 1 - clamp((t - t_enq) / 0.3)        # tudo sai quando entra a enquete
    if v > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        e = pop(t, c.ini + 0.05, 0.3, 1.8)
        _colar(cena, CONTROLE_23, *CTRL_4, escala=CTRL_4_E * e, rot=CTRL_4_R)
        _colar(cena, TAG_INMETRO, 452, 640, escala=pop(t, tin - 0.1, 0.3, 2.0))
        _colar(cena, CERTO, 384, 770, escala=0.8 * pop(t, tvi + 0.1, 0.26, 2.4))
        # a porta fecha no "porta"
        p = pop(t, tpo - 0.25, 0.3, 1.8)
        if p > 0.01:
            porta(cena, *PORTA_P, ease_out_back(clamp((t - tpo) / 0.45), 1.4), escala=0.9 * min(p, 1.0))
            _colar(cena, CERTO, PORTA_P[0] + 118, PORTA_P[1] - 130, escala=0.55 * pop(t, tpo + 0.45, 0.26, 2.2))
        # a janela fecha no "janela" e a cortina corre no "cortina"
        j = pop(t, tja - 0.25, 0.3, 1.8)
        if j > 0.01:
            janela_quarto(cena, *JANELA_P, clamp((t - tja) / 0.45), clamp((t - tco) / 0.5), escala=0.86 * min(j, 1.0))
        # o filtro: sujo no "filtro", limpo e brilhando no "limpo"
        f = pop(t, tfi - 0.2, 0.3, 1.8)
        if f > 0.01:
            lim = clamp((t - tli + 0.1) / 0.35)
            _colar(cena, FILTRO_SUJO, *FILTRO_P, escala=0.9 * f, alfa=1 - lim)
            _colar(cena, FILTRO_LIMPO, *FILTRO_P, escala=0.9 * f, alfa=lim)
            for i, (dx, dy) in enumerate(((-90, -60), (80, -70), (100, 50), (-70, 60))):
                g = janela(t, tli + 0.05 * i, tli + 0.9, 0.15, 0.3)
                _colar(cena, BRILHO, FILTRO_P[0] + dx, FILTRO_P[1] + dy, escala=0.5 * g, alfa=g, rot=u * 60)
        q.alpha_composite(cena if v > 0.99 else com_alfa(cena, v))
    # na enquete: o controle no 18 pulando em cima do cartão
    e = pop(t, t_enq + 0.15, 0.35, 2.0)
    if e > 0.01:
        pulo = 16 * abs(math.sin((t - t_enq) * 4.2))
        _colar(q, CONTROLE_18, 520, 606 - pulo, escala=0.26 * e, rot=8 * math.sin(t * 3))
        _colar(q, PERGUNTA, 610, 588 - pulo * 0.5, escala=0.85 * e, rot=10)


# ---------------------------------------------------------------- sons dos desenhos
def sons(por):
    g, p1, p2, p3, p4 = PASSO[0], PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # gancho: o bipe do controle e o ar soprando
    por(blip(1800, 1800, 0.07, 0.03), g.t("dezoito"))
    por(blip(1800, 1800, 0.07, 0.03), g.t("dezoito") + 0.14)
    por(hiss(1.6, 0.008, 800, 3000), 0.0)
    por(blip(500, 900, 0.08, 0.025), g.t("gela"))
    # 1. o bipe, o acelerar riscado, a bandeira, a corrida do floco e o zzz
    por(blip(1800, 1800, 0.06, 0.028), p1.t("número"))
    por(whirr(0.4, 400, 900, 0.012), p1.t("velocidade") - 0.1)
    por(buzzer(0.15, 0.014), p1.t("velocidade") + 0.3)
    por(ping(0.03), p1.t("meta"))
    t0, t1 = p1.t("aparelho") - 0.1, p1.t("forçar") + 0.25
    por(whirr(max(t1 - t0, 0.5), 300, 500, 0.012), t0)
    por(power_down(0.5, 0.018), t1)
    # 2. as duas pistas entrando, a corrida e o MÁX
    por(blip(700, 1100, 0.07, 0.025), p2.t("dezoito"))
    por(blip(800, 1300, 0.07, 0.025), p2.t("vinte"))
    t0, t1 = p2.t("gela") - 0.2, p2.t("máximo") + 0.5
    for i in range(8):
        por(tick(0.025), t0 + (t1 - t0) * i / 7)
    por(ding2(0.04), p2.t("ritmo"))
    por(zap(0.25, 0.02), p2.t("máximo"))
    # 3. o certo do 23, o esforço do 18, o relógio e a conta
    por(chime(0.03), p3.t("diferença") + 0.1)
    por(whirr(1.2, 250, 420, 0.012), p3.t("forçar"))
    por(whirr(0.9, 600, 1400, 0.01), p3.t("tempo"))
    por(ping(0.026), p3.t("conta"))
    for i in range(3):
        por(ping(0.02), p3.t("sobe") + 0.15 + 0.25 * i)
    # 4. o certo, a porta, a janela, a cortina e o filtro
    por(chime(0.035), p4.t("vinte") + 0.1)
    por(thump(0.04, 90), p4.t("porta") + 0.35)
    por(whoomp(0.025), p4.t("janela") + 0.2)
    por(whoomp(0.025), p4.t("cortina") + 0.2)
    por(shimmer(0.7, 0.02), p4.t("limpo"))
