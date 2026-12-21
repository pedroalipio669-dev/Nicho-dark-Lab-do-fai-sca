"""Desenhos do exemplo do modo animação: a banguela na serra (o vídeo do kit de design do canal).

Todo vídeo do modo animação tem um módulo como este ao lado do roteiro, com o mesmo nome
(data/rascunhos/<id>.py). O studio desenha o resto: textos do gancho, pílulas, cabeçalhos, selos,
rótulos, enquete, CTA, transições, o Faísca e o balão. O módulo define:

- FUNDO: o fundo de todas as cenas, um SVG do tamanho do vídeo (tela_svg).
- gancho(q, t, c): o desenho do gancho, já visível no primeiro quadro (a capa). O fim repete o gancho
  (para o loop), a não ser que o módulo tenha fim(q, t, c).
- passo_1(q, t, c) ... passo_N(q, t, c): o desenho de cada passo.
- sons(por): os efeitos do vídeo além dos do design: por(som, segundo).

q é o quadro (já com o FUNDO), t é o segundo do vídeo e c é o passo: c.ini, c.fim, c.cor e
c.t("palavra"), o segundo em que a palavra começa na fala do passo ("palavra#2": a segunda vez;
"palavra+0.5": meio segundo depois).
"""

VERMELHO_C, VERDE_C = rgb(VERMELHO), rgb(VERDE)

# ---------------------------------------------------------------- fundo: estrada de serra de dia
RX0, RY0, RX1, RY1 = 1180, 760, -120, 1190     # linha do meio da estrada, descendo para a esquerda
SL = (RY1 - RY0) / (RX1 - RX0)
INCLINACAO = math.degrees(math.atan(SL))
HW = 95                                          # meia largura da estrada


def ry(x, off=0):
    """O y da estrada no x (off positivo: abaixo da linha do meio)."""
    return RY0 + (x - RX0) * SL + off


def _arvore(x, y, s):
    return (f'<rect x="{x - 7 * s}" y="{y}" width="{14 * s}" height="{34 * s}" fill="#7A4E2D" stroke="{OUT}" '
            f'stroke-width="4"/><circle cx="{x}" cy="{y - 18 * s}" r="{34 * s}" fill="#2F8A46" stroke="{OUT}" '
            f'stroke-width="5"/><circle cx="{x - 12 * s}" cy="{y - 30 * s}" r="{12 * s}" fill="#4CB063"/>')


_rs = random.Random(4)
_nuvens = "".join(
    f'<g opacity="0.9"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * 0.32:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x - w * 0.35:.0f}" cy="{y + 6}" rx="{w * 0.5:.0f}" ry="{w * 0.25:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x + w * 0.4:.0f}" cy="{y + 8}" rx="{w * 0.45:.0f}" ry="{w * 0.22:.0f}" fill="#FFFFFF"/></g>'
    for x, y, w in ((210, 610, 120), (700, 560, 90), (960, 700, 110), (420, 760, 80)))
_longe = "M 0 880 L 120 760 L 230 820 L 380 700 L 520 800 L 650 690 L 800 790 L 930 710 L 1080 800 L 1080 1100 L 0 1100 Z"
_perto = "M 0 960 L 150 860 L 300 930 L 460 840 L 610 930 L 760 860 L 900 940 L 1080 870 L 1080 1200 L 0 1200 Z"
_acima = (f"M -10 {ry(-10, -HW - 90):.0f} L 1090 {ry(1090, -HW - 90):.0f} L 1090 {ry(1090, -HW):.0f} "
          f"L -10 {ry(-10, -HW):.0f} Z")
_estrada = f"M -10 {ry(-10, -HW):.0f} L 1090 {ry(1090, -HW):.0f} L 1090 {ry(1090, HW):.0f} L -10 {ry(-10, HW):.0f} Z"
_abaixo = f"M -10 {ry(-10, HW):.0f} L 1090 {ry(1090, HW):.0f} L 1090 1930 L -10 1930 Z"
_faixas = "".join(f'<path d="M {x} {ry(x):.1f} L {x - 60} {ry(x - 60):.1f}" stroke="#FFD52E" stroke-width="9" '
                  f'stroke-linecap="round"/>' for x in range(1120, -80, -110))
_bordas = (f'<path d="M -10 {ry(-10, -HW + 10):.0f} L 1090 {ry(1090, -HW + 10):.0f}" stroke="#FFFFFF" stroke-width="7"/>'
           f'<path d="M -10 {ry(-10, HW - 10):.0f} L 1090 {ry(1090, HW - 10):.0f}" stroke="#FFFFFF" stroke-width="7"/>')
_guarda = (f'<path d="M -10 {ry(-10, HW + 26):.0f} L 1090 {ry(1090, HW + 26):.0f}" stroke="{OUT}" stroke-width="16"/>'
           f'<path d="M -10 {ry(-10, HW + 26):.0f} L 1090 {ry(1090, HW + 26):.0f}" stroke="#C9D1D9" stroke-width="9"/>')
_guarda += "".join(f'<path d="M {x} {ry(x, HW + 22):.0f} L {x} {ry(x, HW + 70):.0f}" stroke="{OUT}" stroke-width="10"/>'
                   f'<path d="M {x} {ry(x, HW + 24):.0f} L {x} {ry(x, HW + 68):.0f}" stroke="#AEB7C1" stroke-width="5"/>'
                   for x in range(30, 1080, 120))
_arvores = "".join(_arvore(x, ry(x, -HW - 130) + _rs.uniform(-20, 20), _rs.uniform(0.8, 1.15))
                   for x in range(60, 1080, 150))
_arvores += "".join(_arvore(x, ry(x, HW + 240) + _rs.uniform(0, 60), _rs.uniform(0.9, 1.3))
                    for x in range(90, 1080, 170))
FUNDO = tela_svg(
    f'<rect width="1080" height="1920" fill="url(#ceu)"/><circle cx="880" cy="420" r="150" fill="#FFF3B0" '
    f'opacity="0.45"/><circle cx="880" cy="420" r="88" fill="#FFE36B"/>{_nuvens}'
    f'<path d="{_longe}" fill="#9CCFB8"/><path d="{_perto}" fill="#6CBF7A"/><path d="{_acima}" fill="#55AE66"/>'
    f'<path d="{_abaixo}" fill="#3E9A55"/>{_arvores}<path d="{_estrada}" fill="#59616B"/>{_bordas}{_faixas}{_guarda}'
    f'<path d="M -10 {ry(-10, -HW):.0f} L 1090 {ry(1090, -HW):.0f}" stroke="{OUT}" stroke-width="6"/>',
    '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FB9FF"/>'
    '<stop offset="0.55" stop-color="#BFEAFF"/><stop offset="1" stop-color="#D9F3FF"/></linearGradient>')

# ---------------------------------------------------------------- peças (desenhadas uma vez, em SVG)
_placa = (f'<circle cx="160" cy="160" r="150" fill="{OUT}" transform="translate(6 8)"/>'
          f'<circle cx="160" cy="160" r="150" fill="#2B2F36" stroke="{OUT}" stroke-width="8"/>'
          '<circle cx="160" cy="160" r="128" fill="#3A3F48"/>'
          '<path d="M 90 110 L 90 210 M 160 110 L 160 210 M 230 110 L 230 210 M 90 160 L 230 160" stroke="#151820" '
          'stroke-width="22" stroke-linecap="round"/>'
          + "".join(f'<text x="{x}" y="{y}" font-family="Luckiest Guy" font-size="34" fill="#E8ECF0" '
                    f'text-anchor="middle">{n}</text>'
                    for x, y, n in ((90, 92, "1"), (160, 92, "3"), (230, 92, "5"), (90, 250, "2"), (160, 250, "4"),
                                    (230, 250, "R"))))
PLACA = png(svg(330, 330, _placa))              # o H das marchas, visto de cima
BOLA = png(svg(110, 110, f'<circle cx="58" cy="60" r="44" fill="{OUT}"/><circle cx="54" cy="54" r="44" '
                         f'fill="#1E2229" stroke="{OUT}" stroke-width="6"/><circle cx="40" cy="38" r="14" '
                         'fill="#FFFFFF" opacity="0.35"/>'))

_marcador = (f'<path d="M 20 150 A 120 120 0 0 1 260 150 Z" fill="{OUT}" transform="translate(6 8)"/>'
             f'<path d="M 20 150 A 120 120 0 0 1 260 150 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="8" '
             'stroke-linejoin="round"/><path d="M 50 146 A 90 90 0 0 1 86 84" stroke="#FD5332" stroke-width="14" '
             'fill="none"/>'
             + "".join(f'<path d="M {140 + 92 * math.cos(math.radians(a)):.1f} {150 - 92 * math.sin(math.radians(a)):.1f} '
                       f'L {140 + 108 * math.cos(math.radians(a)):.1f} {150 - 108 * math.sin(math.radians(a)):.1f}" '
                       f'stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>' for a in (160, 125, 90, 55, 20))
             + f'<text x="44" y="128" font-family="Luckiest Guy" font-size="30" fill="{OUT}">E</text>'
               f'<text x="214" y="128" font-family="Luckiest Guy" font-size="30" fill="{OUT}">F</text>'
               f'<path d="M 124 118 L 124 92 Q 124 86 130 86 L 146 86 Q 152 86 152 92 L 152 118 Z M 152 96 L 160 104 '
               f'L 160 116" fill="{OUT}" stroke="{OUT}" stroke-width="3"/>')
MARCADOR = png(svg(290, 170, _marcador))        # marcador de gasolina (E a F), sem o ponteiro
PIVO = (140, 150)

_injetor = (f'<rect x="54" y="20" width="72" height="150" rx="16" fill="{OUT}" transform="translate(6 6)"/>'
            f'<rect x="54" y="20" width="72" height="150" rx="16" fill="#AEB7C1" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="66" y="40" width="48" height="26" rx="8" fill="#2E86DE" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M 64 170 L 116 170 L 104 214 L 76 214 Z" fill="#8E97A1" stroke="{OUT}" stroke-width="7" '
            f'stroke-linejoin="round"/><rect x="82" y="212" width="16" height="22" rx="4" fill="#5A616A" '
            f'stroke="{OUT}" stroke-width="5"/>'
            '<path d="M 70 90 L 110 90 M 70 112 L 110 112 M 70 134 L 110 134" stroke="#7D8792" stroke-width="5"/>')
INJETOR = png(svg(180, 250, _injetor, sc=2))    # 360x500; o bico fica em (180, 468)
PONTA_INJETOR = (180, 468)

_multa = (f'<rect x="22" y="24" width="500" height="620" rx="18" fill="{OUT}" opacity="0.6"/>'
          f'<rect x="10" y="10" width="500" height="620" rx="18" fill="#FFFDF5" stroke="{OUT}" stroke-width="8"/>'
          f'<rect x="10" y="10" width="500" height="96" rx="18" fill="#2C6FD1" stroke="{OUT}" stroke-width="8"/>'
          '<text x="260" y="72" font-family="Luckiest Guy" font-size="40" fill="#FFFFFF" text-anchor="middle">'
          'AUTO DE INFRAÇÃO</text>'
          f'<text x="44" y="160" font-family="Fredoka" font-weight="700" font-size="28" fill="{OUT}">CTB art. 231, IX</text>'
          '<text x="44" y="200" font-family="Fredoka" font-weight="500" font-size="25" fill="#4B5563">'
          'desengrenado em declive</text><path d="M 40 226 L 480 226" stroke="#D5D9E0" stroke-width="4"/>'
          '<text x="44" y="282" font-family="Fredoka" font-weight="600" font-size="28" fill="#4B5563">Gravidade:</text>'
          '<text x="476" y="282" font-family="Luckiest Guy" font-size="36" fill="#2C6FD1" text-anchor="end">MÉDIA</text>'
          '<text x="44" y="352" font-family="Fredoka" font-weight="600" font-size="28" fill="#4B5563">Valor:</text>'
          '<text x="476" y="352" font-family="Luckiest Guy" font-size="40" fill="#FD5332" text-anchor="end">'
          'R$ 130,16</text>'
          '<text x="44" y="422" font-family="Fredoka" font-weight="600" font-size="28" fill="#4B5563">Pontos na CNH:</text>'
          '<text x="476" y="422" font-family="Luckiest Guy" font-size="40" fill="#FD5332" text-anchor="end">4</text>'
          '<path d="M 40 456 L 480 456" stroke="#D5D9E0" stroke-width="4"/>'
          + "".join(f'<path d="M 44 {y} L {300 + (y % 3) * 40} {y}" stroke="#D5D9E0" stroke-width="10" '
                    'stroke-linecap="round"/>' for y in (498, 530, 562)))
MULTA = png(svg(530, 650, _multa))              # o auto de infração
LINHAS_MULTA = {"gravidade": 270, "valor": 340, "pontos": 410}
CARIMBO = png(svg(320, 140, '<rect x="14" y="14" width="292" height="112" rx="16" fill="none" stroke="#E0242F" '
                            'stroke-width="10"/><text x="160" y="96" font-family="Luckiest Guy" font-size="74" '
                            'fill="#E0242F" text-anchor="middle">MULTA</text>'))


def _disco(quente):
    cor = "url(#quente)" if quente else "url(#frio)"
    furos = "".join(f'<circle cx="{210 + 120 * math.cos(k * math.pi / 6):.1f}" '
                    f'cy="{210 + 120 * math.sin(k * math.pi / 6):.1f}" r="9" fill="{OUT}" opacity="0.7"/>'
                    for k in range(12))
    rasgos = "".join(f'<path d="M {210 + 78 * math.cos(k * math.pi / 4):.1f} {210 + 78 * math.sin(k * math.pi / 4):.1f} '
                     f'A 140 140 0 0 1 {210 + 150 * math.cos(k * math.pi / 4 + 0.5):.1f} '
                     f'{210 + 150 * math.sin(k * math.pi / 4 + 0.5):.1f}" stroke="{OUT}" stroke-width="5" fill="none" '
                     'opacity="0.45"/>' for k in range(8))
    brilho = ('<circle cx="210" cy="210" r="196" fill="#FF7A2B" opacity="0.45" filter="url(#bl)"/>' if quente else "")
    return (brilho + f'<circle cx="220" cy="222" r="170" fill="{OUT}"/><circle cx="210" cy="210" r="170" '
            f'fill="{cor}" stroke="{OUT}" stroke-width="9"/>{rasgos}{furos}'
            f'<circle cx="210" cy="210" r="66" fill="#8E97A1" stroke="{OUT}" stroke-width="8"/>'
            + "".join(f'<circle cx="{210 + 36 * math.cos(k * 2 * math.pi / 5):.1f}" '
                      f'cy="{210 + 36 * math.sin(k * 2 * math.pi / 5):.1f}" r="9" fill="#3B3F47"/>' for k in range(5)))


_gradientes = ('<radialGradient id="frio" cx="0.5" cy="0.5" r="0.5"><stop offset="0.4" stop-color="#C3CAD1"/>'
               '<stop offset="1" stop-color="#8E97A1"/></radialGradient>'
               '<radialGradient id="quente" cx="0.5" cy="0.5" r="0.5"><stop offset="0.35" stop-color="#FFD24A"/>'
               '<stop offset="0.75" stop-color="#FF7A2B"/><stop offset="1" stop-color="#E0242F"/></radialGradient>'
               '<filter id="bl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="18"/></filter>')
DISCO_FRIO = png(svg(420, 420, _disco(False), _gradientes))
DISCO_QUENTE = png(svg(420, 420, _disco(True), _gradientes))
PINCA = png(svg(200, 120, f'<path d="M 40 30 Q 120 10 170 70 L 140 98 Q 104 58 54 70 Z" fill="#E0242F" '
                          f'stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/><text x="98" y="62" '
                          'font-family="Luckiest Guy" font-size="22" fill="#FFFFFF" text-anchor="middle" '
                          'transform="rotate(18 98 56)">FREIO</text>', sc=2))
PERIGO = png(svg(240, 220, f'<path d="M 128 20 L 236 206 L 20 206 Z" fill="{OUT}" transform="translate(4 8)"/>'
                           f'<path d="M 120 16 L 228 200 L 12 200 Z" fill="#FFD52E" stroke="{OUT}" stroke-width="10" '
                           f'stroke-linejoin="round"/><rect x="108" y="70" width="24" height="78" rx="10" '
                           f'fill="{OUT}"/><circle cx="120" cy="172" r="14" fill="{OUT}"/>'))
PLACA_FREIO = png(svg(250, 460, f'<rect x="112" y="250" width="22" height="200" fill="#8E97A1" stroke="{OUT}" '
                                f'stroke-width="6"/><path d="M 124 20 L 226 122 L 124 224 L 22 122 Z" fill="#FFD52E" '
                                f'stroke="{OUT}" stroke-width="9" stroke-linejoin="round"/>'
                                f'<path d="M 64 150 L 184 96" stroke="{OUT}" stroke-width="14" stroke-linecap="round"/>'
                                f'<rect x="96" y="86" width="56" height="26" rx="8" fill="{OUT}" '
                                'transform="rotate(-24 124 99)"/><rect x="14" y="232" width="220" height="70" rx="12" '
                                f'fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/><text x="124" y="262" '
                                f'font-family="Luckiest Guy" font-size="24" fill="{OUT}" text-anchor="middle">USE FREIO'
                                f'</text><text x="124" y="292" font-family="Luckiest Guy" font-size="24" fill="{OUT}" '
                                'text-anchor="middle">MOTOR</text>'))
CARRO, X, CERTO, TERMOMETRO = ICONE["carro"], ICONE["x"], ICONE["certo"], ICONE["termometro"]


# ---------------------------------------------------------------- peças que se mexem
def carro(q, x, t, s=0.62, faixa=50, alfa=1.0, vento=0.0):
    """O carro na estrada, no x, inclinado com a descida e tremendo de leve; `vento`: risquinhos de velocidade."""
    th = math.radians(INCLINACAO)
    gy = ry(x, faixa) + 2 * math.sin(t * 9)
    cx, cy = x - 147 * s * math.sin(th), gy - 147 * s * math.cos(th)
    if vento > 0.01:
        with sobre(q) as d:
            for k in range(4):
                ox, oy = 250 + 40 * k + 20 * math.sin(t * 11 + k), -60 + 34 * k
                p0 = (cx + ox * math.cos(th) + oy * math.sin(th), cy - ox * math.sin(th) + oy * math.cos(th))
                p1 = (p0[0] + 90 * math.cos(th), p0[1] - 90 * math.sin(th))
                d.line([p0, p1], fill=(255, 255, 255, int(200 * vento)), width=6)
    colar(q, CARRO, cx, cy, escala=s, rot=INCLINACAO, alfa=alfa)


def cambio(q, cx, cy, s, u, t, marca=None):
    """A alavanca do câmbio: u = 0 em ponto morto, 1 engatada na 3ª; marca "N" acende o ponto morto."""
    blit(q, PLACA, 165, 165, cx, cy, s)
    ky = lerp(160, 112, ease_in_out(clamp(u)))
    blit(q, BOLA, 54, 54, cx + (160 - 165) * s, cy + (ky - 165) * s, s * 1.05)
    if marca == "N":
        with sobre(q) as d:
            r = 34 * s / 0.62
            px, py = cx + 110 * s, cy - 110 * s
            p = 1 + 0.08 * math.sin(t * 8)
            d.ellipse([px - r * p, py - r * p, px + r * p, py + r * p], fill=VERMELHO_C + (255,),
                      outline=OUTC + (255,), width=5)
            d.text((px, py + 3), "N", font=luckiest(int(44 * s / 0.62)), fill=(255, 255, 255, 255), anchor="mm")


def ponteiro(q, px, py, ang, comp, cor=OUTC, w=7):
    with sobre(q) as d:
        a = math.radians(ang)
        d.line([(px, py), (px + comp * math.cos(a), py - comp * math.sin(a))], fill=cor + (255,), width=w)
        d.ellipse([px - w * 1.6, py - w * 1.6, px + w * 1.6, py + w * 1.6], fill=cor + (255,))


def gasolina(q, cx, cy, s, nivel):
    """O marcador de gasolina com o ponteiro no nível (0 = vazio, 1 = cheio)."""
    blit(q, MARCADOR, 145, 85, cx, cy, s)
    ponteiro(q, cx + (PIVO[0] - 145) * s, cy + (PIVO[1] - 85) * s, lerp(160, 20, nivel), 95 * s, VERMELHO_C,
             max(4, int(8 * s)))


def jato(q, x, y, t, a, semente=0):
    """O spray de gasolina saindo do bico injetor (a: força, até 1,5)."""
    if a <= 0.01:
        return
    with sobre(q) as d:
        for k in range(22):
            ph = (t * 2.2 + k / 22.0 + semente * 0.37) % 1.0
            rr = random.Random(k * 31 + semente)
            ang = rr.uniform(-0.42, 0.42)
            r = 12 + 120 * ph
            px, py = x + r * math.sin(ang), y + r * math.cos(ang)
            al = min(255, int(230 * a * (1 - ph)))
            sz = 5 + 4 * rr.random()
            d.ellipse([px - sz, py - sz, px + sz, py + sz], fill=(255, 196, 40, al), outline=OUTC + (int(al * 0.7),),
                      width=2)


def cartao_injetor(q, x0, titulo, cor, t, t0, forca, status, marcha):
    """Um cartão com o câmbio e o bico injetor (ENGATADO ou BANGUELA), que entra com pulinho em t0."""
    s = pop(t, t0, 0.32, 2.0)
    if s <= 0.01:
        return
    lay = Image.new("RGBA", (480, 620), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([12, 14, 472, 612], 30, fill=OUTC + (255,))
    d.rounded_rectangle([4, 4, 464, 600], 30, fill=(255, 255, 255, 245), outline=OUTC + (255,), width=7)
    d.rounded_rectangle([4, 4, 464, 92], 30, fill=cor + (255,), outline=OUTC + (255,), width=7)
    d.rectangle([11, 60, 457, 88], fill=cor + (255,))
    d.text((234, 50), titulo, font=luckiest(52), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3,
           stroke_fill=OUTC + (255,))
    cambio(lay, 120, 190, 0.36, marcha, t)
    blit(lay, INJETOR, 180, 250, 300, 300, 0.42)
    jato(lay, 300, 300 + (PONTA_INJETOR[1] - 250) * 0.42, t, forca, semente=int(x0))
    if status:
        d.text((234, 560), status, font=luckiest(46), fill=cor + (255,), anchor="mm", stroke_width=3,
               stroke_fill=OUTC + (255,))
    colar(q, lay, x0 + 240, 860, escala=s)


# ---------------------------------------------------------------- gancho (e fim): descendo a serra em ponto morto
def gancho(q, t, c):
    carro(q, 560 + 12 * math.sin(t * 1.1), t, vento=0.6)
    cambio(q, 870, 690, 0.62, 0.0, t, marca="N")
    gasolina(q, 215, 700, 0.75, 0.62 + 0.03 * math.sin(t * 2))


# ---------------------------------------------------------------- 1. o consumo
def _consumo(q, t, c):
    """O marcador grande despencando, com cifrões subindo."""
    tg = c.t("gasta")
    gasolina(q, 540, 880, 1.9, lerp(0.75, 0.18, ease_in_out(clamp((t - tg) / 1.1))))
    if t >= tg:
        with sobre(q) as d:
            for k in range(6):
                ph = ((t - tg) * 1.3 + k / 6) % 1.0
                a = int(255 * (1 - ph))
                d.text((420 + 240 * (k / 5), 760 - 160 * ph), "$", font=luckiest(54), fill=(30, 176, 105, a),
                       anchor="mm", stroke_width=3, stroke_fill=OUTC + (a,))
    return q


def _injetores(q, t, c):
    """Engatado: a injeção corta (zero gasolina). Banguela: o bico continua jogando gasolina."""
    tc, tq = c.t("corta"), c.t("queimando")
    corta = t >= tc
    cartao_injetor(q, 50, "ENGATADO", VERDE_C, t, c.t("engatado"), 0.0 if corta else 1.0,
                   "ZERO GASOLINA" if corta else "", 1.0)
    if corta:
        colar(q, X, 50 + 240 + 60, 860 + 70, escala=0.7 * pop(t, tc, 0.3, 2.2))
    cartao_injetor(q, 550, "BANGUELA", VERMELHO_C, t, c.t("banguela"), 1.0 + 0.5 * clamp((t - tq) / 0.4),
                   "QUEIMANDO" if t >= tq else "", 0.0)
    return q


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    te = c.t("engatado")
    if t < te - 0.2:
        return _consumo(q, t, c)
    if t < te + 0.15:
        return misturar(_consumo(q.copy(), t, c), _injetores(q, t, c), ease_in_out((t - te + 0.2) / 0.35))
    return _injetores(q, t, c)


# ---------------------------------------------------------------- 2. a multa
def passo_2(q, t, c):
    q.alpha_composite(VEU)
    td, tp = c.t("descer"), c.t("pontos")
    u = ease_out_cubic(clamp((t - c.ini - 0.05) / 0.45))
    folha = MULTA.copy()
    with sobre(folha) as d:
        if t >= td + 1.2:
            a = clamp((t - td - 1.2) / 0.3)
            y = LINHAS_MULTA["gravidade"]
            d.rounded_rectangle([30, y - 28, 494, y + 28], 10, fill=(255, 216, 74, int(140 * a)))
        if t >= tp - 0.1:
            a = clamp((t - tp + 0.1) / 0.3)
            for linha in ("valor", "pontos"):
                y = LINHAS_MULTA[linha]
                d.rounded_rectangle([30, y - 28, 494, y + 28], 10, fill=(255, 216, 74, int(140 * a)))
    colar(q, folha, lerp(1500, 540, u), 860, escala=0.95, rot=lerp(-25, -3, u))
    if t >= td + 0.3:
        colar(q, CARIMBO, 700, 1040, escala=0.9 * pop(t, td + 0.3, 0.25, 2.6), rot=14)


# ---------------------------------------------------------------- 3. o freio
DISCO = (500, 860, 1.05)                         # centro e escala do disco de freio


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    ts, tf, tsup, tpa = c.t("sem"), c.t("freia"), c.t("superaquece"), c.t("parar")
    dx, dy, ds = DISCO
    calor = ease_in_out(clamp((t - ts) / (tsup - ts + 0.3)))
    giro = 1 - 0.45 * clamp((t - tf) / 1.5)
    ang = -((t - c.ini) * 240 * giro) % 360
    colar(q, DISCO_FRIO, dx, dy, escala=ds, rot=ang)
    if calor > 0.01:
        colar(q, DISCO_QUENTE, dx, dy, escala=ds, rot=ang, alfa=calor)
    aperta = 3 * math.sin(t * 40) * clamp((t - tf) / 0.3) if t >= tf else 0
    colar(q, PINCA, dx + 120 + aperta, dy - 175, escala=0.62, rot=-8)
    if calor > 0.35:
        with sobre(q) as d:
            for k in range(7):                   # fumaça subindo
                ph = (t * 0.8 + k / 7) % 1.0
                x, y = dx - 150 + 50 * k + 14 * math.sin(t * 3 + k), dy - 230 - 260 * ph
                r = 22 + 46 * ph
                d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 224, 230, int(150 * (calor - 0.35) / 0.65 * (1 - ph))))
            for k in range(3):                   # ar quente tremendo
                pts = [(dx - 120 + 120 * k + 10 * math.sin(t * 8 + y_ / 30 + k), y_)
                       for y_ in range(int(dy - 250), int(dy - 420), -12)]
                d.line(pts, fill=(255, 140, 60, int(160 * calor)), width=5)
    if t >= tsup - 0.1:
        colar(q, TERMOMETRO, 880, 900, escala=0.62 * pop(t, tsup - 0.1, 0.3, 2.0), rot=tremida(t, tsup))
    if t >= tpa:
        colar(q, PERIGO, 860, 640, escala=0.8 * pop(t, tpa, 0.3, 2.4) * (1 + 0.05 * math.sin(t * 10)))


# ---------------------------------------------------------------- 4. o certo (e a enquete, desenhada pelo studio)
def passo_4(q, t, c):
    te, tm = c.t("engatado"), c.t("mesma")
    carro(q, lerp(760, 470, ease_in_out(clamp((t - c.ini) / (c.fim - c.ini)))), t, vento=0.35)
    if t >= tm - 0.4:
        colar(q, PLACA_FREIO, 150, 800, escala=0.62 * pop(t, tm - 0.4, 0.3, 2.0), rot=-4)
    u = clamp((t - te) / 0.35)
    cambio(q, 870, 690, 0.62, u, t, marca=None if u > 0.2 else "N")
    if t >= te + 0.35:
        colar(q, CERTO, 960, 610, escala=0.6 * pop(t, te + 0.35, 0.3, 2.2))


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]

    def engate(t0):                              # o "clec" da alavanca
        por(thump(0.07, 80), t0)
        por(click(0.05), t0 + 0.01)

    # o ronco da estrada no gancho e no passo 4 (o fim repete o gancho)
    por(jet(p1.ini + 0.2, 180, 180, 700, 700, 0.006, att=0.2, rel=0.3), 0.0)
    por(jet(FIM - p4.ini + 0.1, 180, 180, 700, 700, 0.006, att=0.3, rel=0.05), p4.ini - 0.1)
    por(noise_sweep(0.6, 400, 1400, 0.012), 0.2)
    # 1. o consumo
    tg, te, tc, tb, tq = p1.t("gasta"), p1.t("engatado"), p1.t("corta"), p1.t("banguela"), p1.t("queimando")
    por(buzzer(0.16, 0.014), p1.ini + 0.02)
    for k in range(3):
        por(blip(1300 - 250 * k, 1000 - 250 * k, 0.09, 0.07), tg + 0.12 * k)
    por(noise_sweep(1.0, 1500, 300, 0.012), tg)
    engate(te)
    por(blip(700, 1600, 0.08, 0.09), te + 0.05)
    por(hiss(tc - te - 0.1, 0.008, 3000, 8000), te + 0.1)
    por(power_down(0.35, 0.02), tc)
    por(blip(600, 1500, vol=0.12), tc + 0.05)
    engate(tb)
    por(blip(700, 1600, 0.08, 0.09), tb + 0.05)
    por(hiss(p2.ini - tb - 0.2, 0.009, 3000, 8000), tb + 0.1)
    por(hum(p2.ini - tb - 0.2, 0.01), tb + 0.1)
    por(sizzle(0.8, 0.012), tq)
    # 2. a multa
    td, tp = p2.t("descer"), p2.t("pontos")
    por(crinkle(0.6, 0.02), p2.ini + 0.05)
    por(thump(0.09, 90), td + 0.3)
    por(click(0.06), td + 0.31)
    por(blip(900, 1200, 0.08, 0.08), td + 1.2)
    por(blip(900, 1200, 0.08, 0.08), tp - 0.1)
    por(ping(0.045), tp + 0.02)
    # 3. o freio
    tf, tsup, tpa = p3.t("freia"), p3.t("superaquece"), p3.t("parar")
    por(whirr(p4.ini - p3.ini - 0.2, 260, 200, 0.008), p3.ini + 0.1)
    por(whistle(1.2, 3400, 3000, 0.008), tf)
    por(whistle(0.9, 3300, 2900, 0.007), tf + 1.4)
    por(blip(700, 1600, 0.08, 0.09), tsup - 0.1)
    por(sizzle(1.6, 0.016), tsup)
    por(crackle(1.0, 0.01), tsup + 0.2)
    por(buzzer(0.25, 0.014), tpa)
    for k in range(3):
        por(blip(900, 900, 0.1, 0.08), tpa + 0.2 + 0.22 * k)
    # 4. o certo
    te4, tm, ts = p4.t("engatado"), p4.t("mesma"), p4.t("subir")
    engate(te4)
    por(chime(0.04), te4 + 0.36)
    por(blip(700, 1600, 0.08, 0.09), tm - 0.4)
    por(ding2(0.035), ts + 0.08)
