"""Desenhos do vídeo "Ar-condicionado ou janela aberta: qual gasta mais combustível?".

Cenário: a estrada num dia de calorão, com o céu amarelado, o sol forte, os morros e o asfalto com a faixa
tracejada. O gancho mostra o sedã vermelho rodando na estrada e, em cima, os dois lados da comparação: o
selo azul do AR (floco de neve) e o laranja da JANELA (o vento entrando), com o VS no meio; no
"combustível", a gota; no "velocímetro", o VS vira um velocímetro de ponteiro indeciso (o fim repete o
gancho, para o loop). Nos passos: 1, a saída do ar soprando frio, o compressor ligado pela correia ao motor
(a FORÇA saindo do motor) e, no "queima", o marcador de combustível descendo e as gotas indo para o motor;
2, o carro na estrada abre o vidro, o vento entra e faz redemoinho, a seta vermelha segura o carro e o
velocímetro vai da cidade (50) à estrada (120), com o vento e a seta crescendo; 3, o teste: as duas pistas
de 60 a 130 km/h, o sedã e o SUV com o ar no máximo andando até 110 e pintando a pista de azul (o ar
gastou mais); 4, o sedã chega a 120 e empata (=), o SUV passa sem empatar (X) e o velocímetro do veredito
fica verde até 100 (a janela) e com a interrogação acima disso; na enquete, o sedã de vidro aberto pulando
em cima do cartão.
"""

ASFALTO, ACOSTAMENTO = "#646D7A", "#A9B2BD"
GRAMA, GRAMA_ESC = "#A6D687", "#8FC771"
LATARIA, LATARIA_SUV = "#E8483A", "#F5C02B"
VIDRO, CABINE = "#BFE6FF", "#3B4352"
METAL, METAL_ESC, METAL_CLARO = "#9AA6B4", "#7D8898", "#C9D2DC"
COMBUSTIVEL = "#F08A24"
CERTO, XIS, PERGUNTA = ICONE["certo"], ICONE["x"], ICONE["pergunta"]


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


# ---------------------------------------------------------------- fundo: a estrada no calorão
_calor = "".join(f'<path d="M {x} 1046 q 15 -11 30 0 t 30 0 t 30 0" fill="none" stroke="#FFFFFF" stroke-width="5" '
                 'stroke-linecap="round" opacity="0.6"/>' for x in (70, 400, 720))
_tufos = "".join(f'<path d="M {x} {y} q 6 -24 12 0 q 6 -18 12 0" fill="none" stroke="{GRAMA_ESC}" stroke-width="5" '
                 'stroke-linecap="round"/>'
                 for x, y in ((60, 1240), (250, 1300), (520, 1236), (700, 1330), (930, 1262), (140, 1420),
                              (430, 1460), (820, 1500)))
FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="url(#ceu)"/>'
    '<circle cx="985" cy="600" r="150" fill="#FFE9A0" opacity="0.55"/>'
    '<circle cx="985" cy="600" r="84" fill="#FFD23F" stroke="#F7B928" stroke-width="6"/>'
    '<path d="M 0 1000 Q 150 940 320 990 T 690 985 T 1080 975 L 1080 1072 L 0 1072 Z" fill="#DCEFC6"/>'
    '<path d="M 0 1040 Q 240 1000 480 1036 T 1080 1026 L 1080 1072 L 0 1072 Z" fill="#BFE1A1"/>' + _calor
    + f'<rect x="0" y="1060" width="1080" height="14" fill="{ACOSTAMENTO}"/>'
    f'<rect x="0" y="1072" width="1080" height="116" fill="{ASFALTO}"/>'
    '<rect x="0" y="1080" width="1080" height="6" fill="#FFFFFF" opacity="0.9"/>'
    '<rect x="0" y="1172" width="1080" height="6" fill="#FFFFFF" opacity="0.9"/>'
    f'<path d="M 0 1189 L 1080 1189" stroke="{OUT}" stroke-width="6"/>'
    f'<rect x="0" y="1192" width="1080" height="728" fill="{GRAMA}"/>' + _tufos,
    '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF4D3"/>'
    '<stop offset="0.55" stop-color="#FFDFAE"/></linearGradient>')

FAIXA_Y, FAIXA_PER, FAIXA_W = 1122, 170, 92


def estrada(q, desloc=0.0):
    """A faixa tracejada do meio da pista, andando para a esquerda com o carro (desloc em px)."""
    with sobre(q) as d:
        x = -(desloc % FAIXA_PER)
        while x < W:
            d.rounded_rectangle([x, FAIXA_Y, x + FAIXA_W, FAIXA_Y + 10], 4, fill=(255, 255, 255, 235))
            x += FAIXA_PER


# ---------------------------------------------------------------- o sedã (vidro da frente abre) e o SUV
def _sedan(abre=0.0, cor=LATARIA):
    corpo = ("M 26 172 L 26 122 Q 26 104 44 101 L 128 92 L 172 42 Q 180 32 194 32 L 318 32 Q 332 32 341 42 "
             "L 390 92 L 436 99 Q 458 104 458 128 L 458 160 Q 458 172 446 172 Z")
    yt = 48 + 44 * clamp(abre)
    xr = 324 + (yt - 48) * 46 / 44
    vidro = ""
    if yt < 90:
        vidro = (f'<path d="M 258 {yt:.1f} L {xr:.1f} {yt:.1f} L 370 92 L 258 92 Z" fill="{VIDRO}"/>'
                 f'<path d="M 258 {yt:.1f} L {xr:.1f} {yt:.1f}" stroke="{OUT}" stroke-width="5"/>'
                 f'<path d="M 300 {yt + 8:.1f} L 284 {min(yt + 34, 88):.1f}" stroke="#FFFFFF" stroke-width="7" '
                 'stroke-linecap="round" opacity="0.7"/>')
    s = ('<ellipse cx="244" cy="221" rx="214" ry="8" fill="#000000" opacity="0.16"/>'
         f'<path d="{corpo}" fill="{cor}" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
         '<path d="M 46 118 L 446 118" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.3"/>'
         f'<path d="M 72 172 A 52 52 0 0 1 176 172 Z" fill="{OUT}"/>'
         f'<path d="M 314 172 A 52 52 0 0 1 418 172 Z" fill="{OUT}"/>'
         f'<path d="M 146 92 L 182 48 L 246 48 L 246 92 Z" fill="{VIDRO}" stroke="{OUT}" stroke-width="6" '
         'stroke-linejoin="round"/>'
         '<path d="M 204 56 L 180 86" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.7"/>'
         f'<path d="M 258 48 L 324 48 L 370 92 L 258 92 Z" fill="{CABINE}"/>'
         '<rect x="266" y="58" width="24" height="34" rx="9" fill="#262B36"/>' + vidro
         + f'<path d="M 258 48 L 324 48 L 370 92 L 258 92 Z" fill="none" stroke="{OUT}" stroke-width="6" '
         'stroke-linejoin="round"/>'
         f'<path d="M 252 98 L 252 166" stroke="{OUT}" stroke-width="4" opacity="0.45"/>'
         f'<rect x="196" y="106" width="30" height="8" rx="4" fill="{OUT}" opacity="0.55"/>'
         f'<rect x="300" y="106" width="30" height="8" rx="4" fill="{OUT}" opacity="0.55"/>'
         f'<path d="M 376 94 L 392 80 Q 401 75 403 85 L 398 96 Z" fill="{cor}" stroke="{OUT}" stroke-width="5" '
         'stroke-linejoin="round"/>'
         f'<ellipse cx="446" cy="117" rx="10" ry="8" fill="#FFF3B0" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="24" y="106" width="13" height="20" rx="4" fill="#FF7A6B" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="438" y="148" width="30" height="18" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="14" y="148" width="30" height="18" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>')
    return png(svg(480, 230, s))


SEDAN = [_sedan(k / 8) for k in range(9)]
SEDAN_RODAS = ((-116, 63, 1.0), (126, 63, 1.0))      # centro de cada roda, a partir do centro do carro


def _suv(cor=LATARIA_SUV):
    corpo = ("M 24 182 L 24 78 Q 24 50 52 48 L 334 44 Q 352 44 364 58 L 404 108 L 440 114 Q 460 118 460 142 "
             "L 460 172 Q 460 182 448 182 Z")
    janelas = "".join(f'<path d="{d}" fill="{VIDRO}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
                      for d in ("M 50 62 L 128 60 L 128 104 L 50 104 Z", "M 140 60 L 240 58 L 240 104 L 140 104 Z",
                                "M 252 58 L 340 56 L 386 104 L 252 104 Z"))
    s = ('<ellipse cx="244" cy="235" rx="214" ry="8" fill="#000000" opacity="0.16"/>'
         f'<rect x="96" y="30" width="216" height="9" rx="4" fill="#4F5A6B" stroke="{OUT}" stroke-width="4"/>'
         f'<path d="M 120 38 L 120 48 M 290 38 L 290 46" stroke="{OUT}" stroke-width="6"/>'
         f'<path d="{corpo}" fill="{cor}" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
         '<path d="M 44 126 L 448 126" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.35"/>'
         f'<path d="M 66 182 A 56 56 0 0 1 178 182 Z" fill="{OUT}"/>'
         f'<path d="M 318 182 A 56 56 0 0 1 430 182 Z" fill="{OUT}"/>' + janelas
         + '<path d="M 86 68 L 70 98 M 196 66 L 176 98 M 300 66 L 280 98" stroke="#FFFFFF" stroke-width="6" '
         'stroke-linecap="round" opacity="0.7"/>'
         f'<path d="M 246 110 L 246 174 M 134 110 L 134 174" stroke="{OUT}" stroke-width="4" opacity="0.45"/>'
         f'<ellipse cx="449" cy="132" rx="10" ry="9" fill="#FFF3B0" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="22" y="96" width="13" height="24" rx="4" fill="#FF7A6B" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="440" y="158" width="30" height="20" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="12" y="158" width="30" height="20" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>')
    return png(svg(480, 250, s))


SUV = _suv()
SUV_RODAS = ((-118, 63, 46 / 42), (134, 63, 46 / 42))


def _roda():
    c = 50
    raios = "".join(f'<path d="M {c} {c} L {c + 20 * math.cos(math.radians(a)):.1f} {c + 20 * math.sin(math.radians(a)):.1f}" '
                    'stroke="#7D8898" stroke-width="6" stroke-linecap="round"/>' for a in range(0, 360, 72))
    return png(svg(100, 100,
                   f'<circle cx="{c}" cy="{c}" r="42" fill="#2B2F3A" stroke="{OUT}" stroke-width="6"/>'
                   f'<circle cx="{c}" cy="{c}" r="25" fill="#D5DCE4" stroke="{OUT}" stroke-width="4"/>' + raios
                   + f'<circle cx="{c}" cy="{c}" r="7" fill="#7D8898" stroke="{OUT}" stroke-width="3"/>'))


RODA = _roda()


def sedan(q, x, y, abre=0.0, giro=0.0, escala=1.0, alfa=1.0):
    _colar(q, SEDAN[int(round(clamp(abre) * 8))], x, y, escala=escala, alfa=alfa)
    for dx, dy, r in SEDAN_RODAS:
        _colar(q, RODA, x + dx * escala, y + dy * escala, escala=escala * r, rot=giro, alfa=alfa)


def suv(q, x, y, giro=0.0, escala=1.0, alfa=1.0):
    _colar(q, SUV, x, y, escala=escala, alfa=alfa)
    for dx, dy, r in SUV_RODAS:
        _colar(q, RODA, x + dx * escala, y + dy * escala, escala=escala * r, rot=giro, alfa=alfa)


def giro_rodas(dist, raio=42):
    """Graus de giro das rodas (sentido horário) depois de andar `dist` px."""
    return -dist / (2 * math.pi * raio) * 360


# ---------------------------------------------------------------- floco, vento, gota e os selos do gancho
def _floco(cx, cy, r, cor="#FFFFFF", w=9, contorno=True):
    linhas = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        linhas.append((cx, cy, cx + r * math.cos(a), cy - r * math.sin(a)))
        bx, by = cx + 0.58 * r * math.cos(a), cy - 0.58 * r * math.sin(a)
        for sinal in (-1, 1):
            b = a + sinal * math.radians(42)
            linhas.append((bx, by, bx + 0.34 * r * math.cos(b), by - 0.34 * r * math.sin(b)))
    s = ""
    for cor_, larg in (((OUT, w + 8),) if contorno else ()) + ((cor, w),):
        s += "".join(f'<path d="M {a:.1f} {b:.1f} L {c:.1f} {d:.1f}" stroke="{cor_}" stroke-width="{larg}" '
                     'stroke-linecap="round"/>' for a, b, c, d in linhas)
    return s


_vento_d = "M 246 34 Q 214 12 182 34 T 118 34 L 40 34"
_ponta_d = "M 52 14 L 22 34 L 52 54"


def _vento(cor):
    return png(svg(262, 70, "".join(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
        for c, w in ((OUT, 16), (cor, 7)) for d in (_vento_d, _ponta_d))))


VENTO, VENTO_FRIO = _vento("#FFFFFF"), _vento("#8FD3F7")


def _selo_redondo(cor, miolo, texto, fs):
    return png(svg(234, 234,
                   f'<circle cx="120" cy="121" r="104" fill="{OUT}"/>'
                   f'<circle cx="114" cy="114" r="104" fill="{cor}" stroke="{OUT}" stroke-width="8"/>'
                   '<circle cx="114" cy="114" r="88" fill="none" stroke="#FFFFFF" stroke-width="5" opacity="0.35"/>'
                   + miolo
                   + f'<text x="117" y="191" font-family="Luckiest Guy" font-size="{fs}" fill="{OUT}" '
                   f'text-anchor="middle">{esc(texto)}</text>'
                   f'<text x="114" y="188" font-family="Luckiest Guy" font-size="{fs}" fill="#FFFFFF" stroke="{OUT}" '
                   f'stroke-width="3" text-anchor="middle">{esc(texto)}</text>'))


_janelinha = (f'<path d="M 50 54 L 146 54 L 178 130 L 50 130 Z" fill="{CABINE}" stroke="{OUT}" stroke-width="7" '
              'stroke-linejoin="round"/>'
              f'<path d="M 50 108 L 168 108 L 178 130 L 50 130 Z" fill="{VIDRO}" stroke="{OUT}" stroke-width="6" '
              'stroke-linejoin="round"/>'
              + "".join(f'<path d="M {x0} {y} Q {x0 - 22} {y - 12} {x0 - 44} {y} T {x0 - 90} {y}" fill="none" '
                        f'stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
                        for x0, y in ((196, 72), (190, 94)) for c, w in ((OUT, 13), ("#FFFFFF", 6)))
              + "".join(f'<path d="M {x0 - 78} {y - 12} L {x0 - 96} {y} L {x0 - 78} {y + 12}" fill="none" '
                        f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
                        for x0, y in ((196, 72), (190, 94)) for c, w in ((OUT, 13), ("#FFFFFF", 6))))
SELO_AR = _selo_redondo(AZUL, _floco(114, 90, 50), "AR", 52)
SELO_JANELA = _selo_redondo(LARANJA, _janelinha, "JANELA", 38)
TXT_VS = _texto("VS", 104, AMARELO)
GOTA = png(svg(108, 136,
               '<path d="M 56 14 Q 94 64 94 90 A 38 38 0 0 1 18 90 Q 18 64 56 14 Z" fill="#1E2230"/>'
               f'<path d="M 52 8 Q 90 58 90 84 A 38 38 0 0 1 14 84 Q 14 58 52 8 Z" fill="{COMBUSTIVEL}" '
               f'stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
               '<path d="M 34 80 Q 34 64 44 52" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" '
               'opacity="0.7"/>'))
FLOCO_MINI = png(svg(80, 80, _floco(40, 40, 26, w=6)))
SELO_FLOCO = png(svg(96, 96,
                     f'<circle cx="50" cy="51" r="38" fill="{OUT}"/>'
                     f'<circle cx="47" cy="47" r="38" fill="{AZUL}" stroke="{OUT}" stroke-width="6"/>'
                     + _floco(47, 47, 23, w=5)))


# ---------------------------------------------------------------- os velocímetros
def _ang(v):
    """Graus do ponteiro (anti-horário, 0 = para a direita): 0 km/h embaixo à esquerda, 140 à direita."""
    return 210 - 240 * v / 140


def _pt(c, r, v):
    a = math.radians(_ang(v))
    return c + r * math.cos(a), c - r * math.sin(a)


VEL_R, VEL_C = 150, 186


def _velocimetro():
    c = VEL_C
    s = (f'<circle cx="{c + 6}" cy="{c + 7}" r="{VEL_R}" fill="{OUT}"/>'
         f'<circle cx="{c}" cy="{c}" r="{VEL_R}" fill="#FFFFFF" stroke="{OUT}" stroke-width="9"/>')
    for v in range(0, 141, 10):
        grande = v % 20 == 0
        x0, y0 = _pt(c, VEL_R - (28 if grande else 18), v)
        x1, y1 = _pt(c, VEL_R - 10, v)
        s += (f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" stroke="{OUT}" stroke-width="{6 if grande else 4}" '
              'stroke-linecap="round"/>')
        if grande:
            x, y = _pt(c, VEL_R - 60, v)
            s += (f'<text x="{x:.1f}" y="{y + 10:.1f}" font-family="Fredoka" font-weight="700" font-size="28" '
                  f'fill="{OUT}" text-anchor="middle">{v}</text>')
    s += (f'<text x="{c}" y="{c + 96}" font-family="Fredoka" font-weight="700" font-size="26" fill="{CINZA}" '
          'text-anchor="middle">km/h</text>')
    return png(svg(2 * c, 2 * c, s))


def _zona(v0, v1, cor):
    c, r = VEL_C, 112
    x0, y0 = _pt(c, r, v0)
    x1, y1 = _pt(c, r, v1)
    grande = 1 if (v1 - v0) * 240 / 140 > 180 else 0
    return png(svg(2 * c, 2 * c, f'<path d="M {x0:.1f} {y0:.1f} A {r} {r} 0 {grande} 1 {x1:.1f} {y1:.1f}" fill="none" '
                                 f'stroke="{cor}" stroke-width="18" stroke-linecap="round"/>'))


def _agulha(comp, larg):
    c = comp + 16
    return png(svg(2 * c, 2 * c,
                   f'<path d="M {c - 16} {c - larg} L {c + comp} {c} L {c - 16} {c + larg} Z" fill="{VERMELHO}" '
                   f'stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                   f'<circle cx="{c}" cy="{c}" r="{larg + 8}" fill="{OUT}"/>'
                   f'<circle cx="{c}" cy="{c}" r="{larg + 1}" fill="#4F5A6B"/>'))


VEL_FACE = _velocimetro()
ZONA_VERDE = [_zona(0, 100 * k / 20, VERDE) for k in range(1, 21)]
ZONA_CINZA = _zona(100, 140, CINZA)
AGULHA = _agulha(120, 11)


def velocimetro(q, x, y, v, escala=1.0, verde=0.0, cinza=0.0, alfa=1.0):
    if escala <= 0.01:
        return
    _colar(q, VEL_FACE, x, y, escala=escala, alfa=alfa)
    if cinza > 0.01:
        _colar(q, ZONA_CINZA, x, y, escala=escala, alfa=alfa * clamp(cinza))
    k = int(round(clamp(verde) * 20))
    if k > 0:
        _colar(q, ZONA_VERDE[k - 1], x, y, escala=escala, alfa=alfa)
    _colar(q, AGULHA, x, y, escala=escala, rot=_ang(v), alfa=alfa)


# ---------------------------------------------------------------- 1. a saída do ar, o compressor e o motor
SAIDA = png(svg(240, 150,
                f'<rect x="16" y="16" width="216" height="124" rx="30" fill="{OUT}"/>'
                f'<rect x="10" y="10" width="216" height="124" rx="30" fill="#4F5A6B" stroke="{OUT}" stroke-width="8"/>'
                + "".join(f'<rect x="32" y="{y}" width="172" height="15" rx="7" fill="{METAL_CLARO}" stroke="{OUT}" '
                          'stroke-width="4"/>' for y in (32, 62, 92))))
COMPRESSOR = png(svg(250, 160,
                     f'<rect x="52" y="34" width="186" height="104" rx="42" fill="{OUT}"/>'
                     f'<rect x="46" y="28" width="186" height="104" rx="42" fill="#5DA9F5" stroke="{OUT}" stroke-width="8"/>'
                     + "".join(f'<path d="M {x} 33 L {x} 127" stroke="#3D8BFD" stroke-width="7"/>' for x in (104, 144, 184))
                     + '<path d="M 72 48 L 206 48" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.5"/>'
                     f'<rect x="120" y="8" width="44" height="26" rx="8" fill="#4F5A6B" stroke="{OUT}" stroke-width="5"/>'))
MOTOR = png(svg(300, 260,
                f'<rect x="26" y="78" width="244" height="160" rx="24" fill="{OUT}"/>'
                f'<rect x="20" y="72" width="244" height="160" rx="24" fill="{METAL}" stroke="{OUT}" stroke-width="8"/>'
                f'<rect x="34" y="34" width="216" height="52" rx="16" fill="{METAL_ESC}" stroke="{OUT}" stroke-width="8"/>'
                + "".join(f'<rect x="{x}" y="12" width="28" height="30" rx="7" fill="#4F5A6B" stroke="{OUT}" '
                          'stroke-width="5"/>' for x in (70, 128, 186))
                + "".join(f'<path d="M 44 {y} L 196 {y}" stroke="{METAL_ESC}" stroke-width="7" stroke-linecap="round"/>'
                          for y in (122, 152, 182))
                + f'<rect x="56" y="228" width="172" height="26" rx="9" fill="#6B7686" stroke="{OUT}" stroke-width="6"/>'))


def _polia(r):
    c = r + 8
    furos = "".join(f'<circle cx="{c + 0.55 * r * math.cos(math.radians(a)):.1f}" '
                    f'cy="{c + 0.55 * r * math.sin(math.radians(a)):.1f}" r="{0.15 * r:.1f}" fill="{OUT}"/>'
                    for a in (0, 120, 240))
    return png(svg(2 * c, 2 * c,
                   f'<circle cx="{c}" cy="{c}" r="{r}" fill="{METAL_CLARO}" stroke="{OUT}" stroke-width="7"/>'
                   f'<circle cx="{c}" cy="{c}" r="{0.8 * r:.1f}" fill="none" stroke="#8E9AAA" stroke-width="5"/>' + furos
                   + f'<circle cx="{c}" cy="{c}" r="{0.22 * r:.1f}" fill="#4F5A6B" stroke="{OUT}" stroke-width="4"/>'))


POLIA_G, POLIA_P = _polia(58), _polia(38)
MOTOR_P, COMP_P, SAIDA_P, MARC_P = (300, 930), (770, 960), (850, 640), (175, 628)
POLIA_M = (MOTOR_P[0] + 112, MOTOR_P[1] + 40)          # a polia do motor
POLIA_C = (COMP_P[0] - 79, COMP_P[1])                  # a polia do compressor
_mangueira = (f"M {COMP_P[0] + 17} {COMP_P[1] - 74} C {COMP_P[0] + 17} {COMP_P[1] - 140} "
              f"{SAIDA_P[0]} {SAIDA_P[1] + 160} {SAIDA_P[0]} {SAIDA_P[1] + 80}")
MANGUEIRA = png(tela_svg(
    f'<path d="{_mangueira}" fill="none" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
    f'<path d="{_mangueira}" fill="none" stroke="#9DBFDD" stroke-width="15" stroke-linecap="round"/>'))
MARCADOR = png(svg(224, 150,
                   '<path d="M 16 122 A 96 96 0 0 1 208 122 Z" fill="#1E2230"/>'
                   f'<path d="M 12 118 A 96 96 0 0 1 204 118 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" '
                   'stroke-linejoin="round"/>'
                   f'<path d="M 30 112 A 78 78 0 0 1 48 66" fill="none" stroke="{VERMELHO}" stroke-width="12"/>'
                   f'<path d="M 168 66 A 78 78 0 0 1 186 112" fill="none" stroke="{VERDE}" stroke-width="12"/>'
                   + "".join(f'<path d="M {108 + 60 * math.cos(math.radians(a)):.1f} {118 - 60 * math.sin(math.radians(a)):.1f} '
                             f'L {108 + 72 * math.cos(math.radians(a)):.1f} {118 - 72 * math.sin(math.radians(a)):.1f}" '
                             f'stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>' for a in (45, 90, 135))
                   # a bombinha de combustível
                   + f'<rect x="94" y="72" width="24" height="30" rx="4" fill="{OUT}"/>'
                   f'<path d="M 118 80 L 128 84 L 128 98" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'
                   '<rect x="99" y="77" width="14" height="9" rx="2" fill="#FFFFFF"/>'))
MARC_PIVO = (MARC_P[0] - 4, MARC_P[1] + 43)
AGULHA_M = _agulha(70, 7)
TXT_FORCA = _texto("FORÇA", 46, VERMELHO)
SETA_D = png(svg(150, 70,
                 f'<path d="M 12 22 L 96 22 L 96 8 L 140 35 L 96 62 L 96 48 L 12 48 Z" fill="{VERMELHO}" stroke="{OUT}" '
                 'stroke-width="6" stroke-linejoin="round"/>'))


def correia(q, t, t0, alfa=1.0):
    """A correia entre a polia do motor e a do compressor, com as marquinhas andando."""
    if alfa <= 0.01:
        return
    (ax, ay), (bx, by) = POLIA_M, POLIA_C
    lados = (((ax, ay - 58), (bx, by - 38)), ((bx, by + 38), (ax, ay + 58)))
    fase = max(t - t0, 0.0) * 260
    with sobre(q) as d:
        for (x0, y0), (x1, y1) in lados:
            d.line([(x0, y0), (x1, y1)], fill=OUTC + (int(255 * alfa),), width=17)
            d.line([(x0, y0), (x1, y1)], fill=rgb("#4F5A6B") + (int(255 * alfa),), width=8)
            comp = math.hypot(x1 - x0, y1 - y0)
            s = -(fase % 46)
            while s < comp:
                u0, u1 = clamp(s / comp), clamp((s + 16) / comp)
                if u1 > u0:
                    d.line([(lerp(x0, x1, u0), lerp(y0, y1, u0)), (lerp(x0, x1, u1), lerp(y0, y1, u1))],
                           fill=(255, 255, 255, int(170 * alfa)), width=6)
                s += 46


def frio(q, t, t0, forca=1.0):
    """O ar gelado saindo da saída do ar: o vento azul e os flocos indo para a esquerda."""
    if t < t0 or forca <= 0.01:
        return
    x0, y0 = SAIDA_P[0] - 120, SAIDA_P[1]
    for k in range(3):
        f = ((t - t0) * 0.8 + k / 3) % 1.0
        _colar(q, VENTO_FRIO, x0 - 40 - 240 * f, y0 - 36 + 36 * k + 8 * math.sin(t * 4 + k),
               escala=0.62, alfa=forca * math.sin(math.pi * f))
    for k in range(4):
        f = ((t - t0) * 0.55 + k / 4) % 1.0
        _colar(q, FLOCO_MINI, x0 - 60 - 300 * f, y0 + 50 + 130 * f + 14 * math.sin(t * 3 + k),
               escala=0.6, rot=(t + k) * 60, alfa=forca * math.sin(math.pi * f))


# ---------------------------------------------------------------- 2. o vento e a seta que segura o carro
FORCA = png(svg(240, 140,
                '<path d="M 230 52 L 96 52 L 96 16 L 14 72 L 96 128 L 96 92 L 230 92 Z" fill="#1E2230"/>'
                f'<path d="M 226 48 L 92 48 L 92 12 L 10 68 L 92 124 L 92 88 L 226 88 Z" fill="{VERMELHO}" '
                f'stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
                '<path d="M 206 60 L 112 60" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.5"/>'))
_esp = []
for _k in range(90):
    _th = _k / 89 * 4.2 * math.pi
    _r = 3 + 3.1 * _th
    _esp.append(f"{55 + _r * math.cos(_th):.1f} {55 + _r * math.sin(_th):.1f}")
_espiral = "M " + " L ".join(_esp)
REDEMOINHO = png(svg(110, 110,
                     f'<path d="{_espiral}" fill="none" stroke="{OUT}" stroke-width="13" stroke-linecap="round" '
                     'stroke-linejoin="round"/>'
                     f'<path d="{_espiral}" fill="none" stroke="#E2F2FD" stroke-width="6" stroke-linecap="round" '
                     'stroke-linejoin="round"/>'))
TXT_CIDADE, TXT_ESTRADA = _texto("CIDADE", 50, VERDE), _texto("ESTRADA", 50, VERMELHO)
CARRO_P2, VEL_P2 = (400, 1063), (848, 712)
JANELA_P2 = (CARRO_P2[0] + 74, CARRO_P2[1] - 45)        # o meio do vidro da frente


def _vel_p2(t, tci, tra):
    if t < tci:
        return 72.0
    if t < tra - 0.1:
        return lerp(72, 50, ease_in_out(clamp((t - tci) / 0.4)))
    return lerp(50, 120, ease_in_out(clamp((t - tra + 0.1) / 1.1)))


# ---------------------------------------------------------------- 3 e 4. as pistas do teste
TX0, TX1, V0, V1 = 330, 980, 60, 130
LINHAS = (720, 980)                                      # a pista do sedã e a do SUV


def px(v):
    return TX0 + (v - V0) * (TX1 - TX0) / (V1 - V0)


PISTA = png(tela_svg("".join(
    f'<rect x="{TX0 - 10}" y="{y - 12}" width="{TX1 - TX0 + 28}" height="34" rx="17" fill="{OUT}"/>'
    f'<rect x="{TX0 - 14}" y="{y - 17}" width="{TX1 - TX0 + 28}" height="34" rx="17" fill="#E6EBF1" stroke="{OUT}" '
    'stroke-width="6"/>'
    + "".join(f'<path d="M {px(v):.1f} {y + 22} L {px(v):.1f} {y + 36}" stroke="{OUT}" stroke-width="5" '
              'stroke-linecap="round"/>'
              f'<text x="{px(v):.1f}" y="{y + 70}" font-family="Fredoka" font-weight="700" font-size="32" fill="{OUT}" '
              f'text-anchor="middle">{v}</text>' for v in (60, 80, 100, 120))
    + f'<text x="1012" y="{y + 70}" font-family="Fredoka" font-weight="700" font-size="26" fill="{CINZA}" '
    'text-anchor="middle">km/h</text>'
    for y in LINHAS)))
TXT_SEDAN, TXT_SUV = _texto("SEDÃ", 52, LATARIA), _texto("SUV", 52, LATARIA_SUV)
TXT_110 = _texto("110 KM/H", 50, ROXO)
FRASCO = png(svg(170, 200,
                 '<path d="M 70 18 L 100 18 L 100 78 L 150 168 Q 158 190 136 190 L 34 190 Q 12 190 20 168 L 70 78 Z" '
                 'fill="#1E2230" transform="translate(5 5)"/>'
                 '<path d="M 70 18 L 100 18 L 100 78 L 150 168 Q 158 190 136 190 L 34 190 Q 12 190 20 168 L 70 78 Z" '
                 'fill="#FFFFFF"/>'
                 '<path d="M 41.7 128 L 128.3 128 L 150 168 Q 158 190 136 190 L 34 190 Q 12 190 20 168 Z" fill="#B49CFF"/>'
                 '<circle cx="78" cy="156" r="8" fill="#FFFFFF" opacity="0.8"/><circle cx="104" cy="170" r="6" '
                 'fill="#FFFFFF" opacity="0.8"/><circle cx="92" cy="142" r="4" fill="#FFFFFF" opacity="0.8"/>'
                 '<path d="M 70 18 L 100 18 L 100 78 L 150 168 Q 158 190 136 190 L 34 190 Q 12 190 20 168 L 70 78 Z" '
                 f'fill="none" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
                 f'<rect x="58" y="8" width="54" height="16" rx="7" fill="#FFFFFF" stroke="{OUT}" stroke-width="6"/>'
                 '<path d="M 82 92 L 58 136" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.8"/>'))
BOLHA = png(svg(30, 30, f'<circle cx="15" cy="15" r="9" fill="#FFFFFF" stroke="{OUT}" stroke-width="4"/>'))
FRASCO_P = (540, 880)
IGUAL = png(svg(100, 100,
                f'<circle cx="53" cy="54" r="42" fill="{OUT}"/>'
                f'<circle cx="49" cy="49" r="42" fill="{AMARELO}" stroke="{OUT}" stroke-width="7"/>'
                f'<rect x="27" y="32" width="44" height="12" rx="6" fill="{OUT}"/>'
                f'<rect x="27" y="54" width="44" height="12" rx="6" fill="{OUT}"/>'))


def corrida(q, t, vs, vu, e_s=1.0, e_u=1.0, flocos=0.0, mini=0.0):
    """As duas pistas: o sedã em vs km/h e o SUV em vu km/h, cada um pintando de azul o trecho em que o ar
    gastou mais. `flocos` põe o selo do floco no meio de cada trecho; `mini`, o floquinho em cima dos carros
    (o ar ligado no máximo)."""
    with sobre(q) as d:
        for v, y, e in ((vs, LINHAS[0], e_s), (vu, LINHAS[1], e_u)):
            if e > 0.5 and v > V0 + 0.5:
                d.rounded_rectangle([TX0 - 6, y - 10, px(v), y + 10], 10, fill=rgb(AZUL) + (255,))
    giro = giro_rodas((vs - V0) * 9.3)
    for v, y, e, carro, dy in ((vs, LINHAS[0], e_s, "sedan", 59), (vu, LINHAS[1], e_u, "suv", 61)):
        if e <= 0.01:
            continue
        if carro == "sedan":
            sedan(q, px(v), y - dy, giro=giro, escala=0.4 * e)
        else:
            suv(q, px(v), y - dy, giro=giro, escala=0.4 * e)
        if mini > 0.01:
            _colar(q, FLOCO_MINI, px(v) + 4, y - dy - 66, escala=0.55 * mini * e, rot=t * 40)
        if flocos > 0.01 and v > V0 + 8:
            _colar(q, SELO_FLOCO, (TX0 + px(v)) / 2 - 40, y, escala=0.62 * flocos)


# ---------------------------------------------------------------- gancho: o carro na estrada e o AR VS JANELA
CARRO_GANCHO = (540, 1063)


def gancho(q, t, c):
    estrada(q, t * 420)
    sedan(q, CARRO_GANCHO[0], CARRO_GANCHO[1] + 2 * math.sin(t * 9), giro=giro_rodas(t * 420))
    ta, tj = T("ar-condicionado"), T("janela")
    pa = 1 + 0.09 * janela(t, ta - 0.05, ta + 0.6, 0.12, 0.3)
    pj = 1 + 0.09 * janela(t, tj - 0.05, tj + 0.6, 0.12, 0.3)
    colar(q, SELO_AR, 330, 736 + 5 * math.sin(t * 3), escala=0.92 * pa)
    colar(q, SELO_JANELA, 750, 736 + 5 * math.sin(t * 3 + 1.6), escala=0.92 * pj)
    tv = T("velocímetro")
    g = janela(t, tv - 0.05, S[1] - 0.3, 0.2, 0.2)
    vs = 1 - g
    if vs > 0.01:
        colar(q, TXT_VS, 540, 744, escala=vs * (1 + 0.05 * math.sin(t * 6)), rot=-6)
    if g > 0.01:
        v = 70 + 50 * math.sin((t - tv) * 5)
        velocimetro(q, 540, 736, v, escala=0.46 * pop(t, tv - 0.05, 0.3, 2.0) * g)
    a = janela(t, T("combustível") - 0.05, S[1] - 0.3, 0.15, 0.2)
    if a > 0.01:
        _colar(q, GOTA, 540, 905 + 4 * math.sin(t * 5), escala=0.62 * pop(t, T("combustível") - 0.05, 0.3, 2.4) * a)


# ---------------------------------------------------------------- 1. o ar: o compressor rouba força do motor
def passo_1(q, t, c):
    estrada(q, 0)
    q.alpha_composite(VEU)
    tco, tro, tmo, tqu = c.t("compressor"), c.t("rouba"), c.t("motor"), c.t("queima")
    # a saída do ar soprando frio (o "ar")
    frio(q, t, c.ini + 0.15)
    colar(q, SAIDA, *SAIDA_P, escala=pop(t, c.ini - 0.05, 0.3, 2.0))
    # o compressor e a mangueira até a saída
    if t >= tco - 0.12:
        q.alpha_composite(com_alfa(MANGUEIRA, clamp((t - tco + 0.12) / 0.25)))
        colar(q, COMPRESSOR, *COMP_P, escala=pop(t, tco - 0.12, 0.3, 2.0))
    # o motor, a correia e as polias girando
    if t >= tro - 0.2:
        e = pop(t, tro - 0.2, 0.3, 2.0)
        pulsa = 1 + 0.07 * math.sin(math.pi * clamp((t - tmo) / 0.4)) if t >= tmo else 1.0
        treme = 5 * math.sin(t * 45) * math.exp(-max(t - tqu, 0) * 1.2) if t >= tqu else 0.0
        colar(q, MOTOR, MOTOR_P[0] + treme, MOTOR_P[1], escala=e * pulsa)
        correia(q, t, tro, alfa=clamp((t - tro) / 0.2))
        giro = -max(t - tro, 0) * 320
        colar(q, POLIA_G, POLIA_M[0] + treme, POLIA_M[1], escala=e, rot=giro)
    if t >= tco - 0.12:
        giro_c = -max(t - tro, 0) * 320 * 58 / 38
        colar(q, POLIA_P, *POLIA_C, escala=pop(t, tco - 0.12, 0.3, 2.0), rot=giro_c)
    # a FORÇA saindo do motor para o compressor
    if t >= tro:
        u = ease_out_cubic(clamp((t - tro) / 0.5))
        e = pop(t, tro, 0.3, 2.0)
        colar(q, TXT_FORCA, 552, POLIA_M[1] - 135, escala=e)
        colar(q, SETA_D, lerp(520, 556, u) + 6 * math.sin((t - tro) * 8), POLIA_M[1] - 88, escala=0.8 * e)
    # o combustível: o marcador desce e as gotas vão para o motor
    if t >= tqu - 0.25:
        e = pop(t, tqu - 0.25, 0.3, 2.0)
        colar(q, MARCADOR, *MARC_P, escala=e)
        nivel = lerp(58, 112, ease_in_out(clamp((t - tqu) / 1.3)))
        _colar(q, AGULHA_M, MARC_PIVO[0], MARC_PIVO[1], escala=e, rot=nivel)
        for k in range(3):
            f = ((t - tqu) / 0.9 + k / 3) % 1.0
            if t - tqu < k * 0.3:
                continue
            x = lerp(MARC_P[0] + 40, MOTOR_P[0] - 8, f)
            y = lerp(MARC_P[1] + 74, MOTOR_P[1] - 126, f) - 50 * math.sin(math.pi * f)
            _colar(q, GOTA, x, y, escala=0.36, alfa=clamp(math.sin(math.pi * f) * 2.2))


# ---------------------------------------------------------------- 2. a janela: o vento entra e segura o carro
def passo_2(q, t, c):
    tja, tve, tse, tci = c.t("janela"), c.t("vento"), c.t("segura"), c.t("cidade")
    tra, ts2 = c.t("rápido"), c.t("segura#2")
    # a distância andada (para a faixa e as rodas), somando a velocidade de quadro em quadro
    dist, tau = 0.0, c.ini
    while tau < t:
        dist += 6.0 * _vel_p2(tau, tci, tra) / 30
        tau += 1 / 30
    v = _vel_p2(t, tci, tra)
    w = (v / 120) ** 2                                    # o vento cresce com o quadrado da velocidade
    estrada(q, dist)
    q.alpha_composite(VEU)
    abre = ease_in_out(clamp((t - tja) / 0.5))
    a_v = clamp((t - tve + 0.05) / 0.3)
    # o vento: duas linhas entram pelo vidro, uma passa por cima do teto
    for k, (y, alvo, fase) in enumerate(((946, 160, 0.0), (1000, 500, 0.45), (1028, 512, 0.75), (972, 520, 0.2))):
        if a_v <= 0.01:
            break
        f = ((t - tve) * (0.55 + 1.1 * w) + fase) % 1.0
        x = lerp(1030, alvo, f)
        _colar(q, VENTO, x, y + 5 * math.sin(t * 6 + k), escala=0.48 + 0.42 * w,
               alfa=a_v * clamp(math.sin(math.pi * f) * 1.6))
    sedan(q, CARRO_P2[0], CARRO_P2[1] + 2 * math.sin(t * 9), abre=abre, giro=giro_rodas(dist))
    if abre > 0.3 and a_v > 0.01:
        _colar(q, REDEMOINHO, JANELA_P2[0], JANELA_P2[1] + 4, escala=0.34 * a_v,
               rot=-(t - tve) * (220 + 420 * w))
    # a seta vermelha: o ar segurando o carro
    if t >= tse - 0.05:
        bump = 1 + 0.12 * janela(t, ts2 - 0.05, ts2 + 0.5, 0.1, 0.3)
        e = pop(t, tse - 0.05, 0.3, 2.0) * (0.42 + 0.66 * w) * bump
        colar(q, FORCA, 640 + 120 * e, 1094, escala=e)
    # o velocímetro: cidade (50) e estrada (120)
    if t >= tci - 0.1:
        e = pop(t, tci - 0.1, 0.3, 2.0)
        velocimetro(q, *VEL_P2, v, escala=0.72 * e)
        if t < tra + 0.15:
            colar(q, TXT_CIDADE, VEL_P2[0], VEL_P2[1] + 148, escala=popout(t, tci - 0.05, tra, 0.15))
        if t >= tra:
            colar(q, TXT_ESTRADA, VEL_P2[0], VEL_P2[1] + 148, escala=pop(t, tra, 0.3, 2.2))


# ---------------------------------------------------------------- 3. o teste: até 110 km/h, o ar gastou mais
def passo_3(q, t, c):
    estrada(q, 0)
    q.alpha_composite(VEU)
    tla, tse, tsu, tma = c.t("laboratório"), c.t("sedã"), c.t("suv"), c.t("máximo")
    tat, tdz, tga = c.t("até"), c.t("dez"), c.t("gastou")
    a = clamp((t - tse + 0.35) / 0.3)
    if a > 0.01:
        q.alpha_composite(PISTA if a > 0.99 else com_alfa(PISTA, a))
    # o laboratório: o frasco borbulhando no meio, até os carros entrarem
    e = popout(t, tla - 0.1, tse - 0.4, 0.22) if t < tse + 0.2 else 0.0
    if e > 0.01:
        colar(q, FRASCO, *FRASCO_P, escala=1.3 * e, rot=4 * math.sin(t * 3))
        for k in range(3):
            f = ((t - tla) * 0.9 + k / 3) % 1.0
            _colar(q, BOLHA, FRASCO_P[0] + 10 * math.sin(t * 4 + k * 2), FRASCO_P[1] - 125 - 80 * f,
                   escala=(0.9 + 0.7 * f) * e, alfa=math.sin(math.pi * f))
    # o sedã e o SUV andando de 60 a 110, com o ar no máximo
    v = lerp(60, 110, ease_in_out(clamp((t - tat) / max(tdz + 0.35 - tat, 0.6))))
    if t >= tdz - 0.1:
        a = clamp((t - tdz + 0.1) / 0.25)
        with sobre(q) as d:
            for k in range(14):
                y0 = LINHAS[0] - 100 + 28 * k
                d.line([(px(110), y0), (px(110), y0 + 16)], fill=rgb(ROXO) + (int(230 * a),), width=6)
        colar(q, TXT_110, px(110), LINHAS[0] - 148, escala=pop(t, tdz - 0.1, 0.3, 2.2))
    corrida(q, t, v, v, e_s=pop(t, tse - 0.1, 0.3, 2.0), e_u=pop(t, tsu - 0.1, 0.3, 2.0),
            flocos=pop(t, tga, 0.3, 2.2), mini=popout(t, tma - 0.1, tdz - 0.1, 0.2))
    colar(q, TXT_SEDAN, 150, LINHAS[0] - 26, escala=pop(t, tse - 0.1, 0.3, 2.0))
    colar(q, TXT_SUV, 150, LINHAS[1] - 26, escala=pop(t, tsu - 0.1, 0.3, 2.0))


# ---------------------------------------------------------------- 4. o veredito: até 100, janela; acima, depende
GANHA_P, DEPENDE_P = (184, 818), (902, 790)


def passo_4(q, t, c):
    estrada(q, 0)
    q.alpha_composite(VEU)
    tja, tem, tce, tsu, tne, ten = c.t("janela"), c.t("empatou"), c.t("cento"), c.t("suv"), c.t("nem"), c.t("então")
    tci, tcm, tj2, tme, tac, tca = c.t("cidade"), c.t("cem"), c.t("janela#2"), c.t("menos"), c.t("acima"), c.t("carro")
    t_enq = c.t("você") - 0.3
    # as pistas: o sedã chega a 120 e empata; o SUV passa direto
    a_pis = 1 - clamp((t - ten + 0.1) / 0.3)
    if a_pis > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        cena.alpha_composite(PISTA)
        vs = lerp(110, 120, ease_in_out(clamp((t - tja) / max(tem + 0.35 - tja, 0.5))))
        vu = lerp(110, 130, ease_in_out(clamp((t - tsu) / max(tne + 0.4 - tsu, 0.6))))
        corrida(cena, t, vs, vu, flocos=1.0)
        colar(cena, TXT_SEDAN, 150, LINHAS[0] - 26)
        colar(cena, TXT_SUV, 150, LINHAS[1] - 26)
        if t >= tce - 0.05:
            colar(cena, IGUAL, px(120), LINHAS[0] - 150, escala=pop(t, tce - 0.05, 0.3, 2.4))
        if t >= tne - 0.05:
            colar(cena, XIS, px(120), LINHAS[1] - 140, escala=0.36 * pop(t, tne - 0.05, 0.3, 2.4))
        q.alpha_composite(cena if a_pis > 0.99 else com_alfa(cena, a_pis))
    # o velocímetro do veredito
    sai = 1 - clamp((t - t_enq) / 0.3)
    if t >= ten - 0.1 and sai > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        e = pop(t, ten - 0.1, 0.35, 2.0)
        verde = clamp((t - tci) / max(tcm + 0.25 - tci, 0.5))
        if t < tac:
            v = 100 * ease_in_out(verde)
        else:
            u = clamp((t - tac) / 0.5)
            v = lerp(100, 122, ease_in_out(u)) + 7 * math.sin((t - tac) * 6) * clamp((t - tac - 0.5) / 0.3)
        velocimetro(cena, 540, 900, v, escala=1.25 * e, verde=verde, cinza=clamp((t - tac + 0.05) / 0.3))
        if t >= tj2 - 0.1:
            colar(cena, SELO_JANELA, *GANHA_P, escala=0.7 * pop(t, tj2 - 0.1, 0.3, 2.0))
        if t >= tme:
            colar(cena, CERTO, GANHA_P[0] + 70, GANHA_P[1] + 86, escala=0.42 * pop(t, tme, 0.3, 2.4))
        if t >= tac - 0.05:
            colar(cena, PERGUNTA, *DEPENDE_P, escala=1.25 * pop(t, tac - 0.05, 0.3, 2.2), rot=8 * math.sin(t * 4))
        if t >= tca - 0.15:
            sedan(cena, DEPENDE_P[0], 968, escala=0.25 * pop(t, tca - 0.15, 0.3, 2.0))
            suv(cena, DEPENDE_P[0], 1050, escala=0.25 * pop(t, tca, 0.3, 2.0))
        q.alpha_composite(cena if sai > 0.99 else com_alfa(cena, sai))
    # na enquete, o sedã de vidro aberto em cima do cartão
    if t >= t_enq:
        e = pop(t, t_enq + 0.1, 0.35, 2.0)
        sedan(q, 540, 632 + 6 * math.sin((t - t_enq) * 5), abre=0.6, giro=giro_rodas((t - t_enq) * 300),
              escala=0.42 * e)


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # gancho: o frio do ar, o vento da janela, a gota e o ponteiro
    por(shimmer(0.7, 0.02), 0.05)
    por(noise_sweep(0.7, 3200, 900, 0.022), T("janela"))
    por(plop(0.04), T("combustível"))
    por(whirr(0.6, 300, 900, 0.018), T("velocímetro"))
    por(noise_sweep(0.7, 3200, 900, 0.02), S["fim"] + 0.1)
    # 1. o ar saindo, o compressor, a correia, o motor e as gotas
    por(shimmer(0.9, 0.022), p1.ini + 0.1)
    por(click(0.05), p1.t("compressor"))
    por(hum(1.8, 0.014), p1.t("rouba") - 0.15)
    por(whirr(1.4, 180, 420, 0.014), p1.t("rouba"))
    por(thump(0.05, 70), p1.t("motor"))
    for k in range(3):
        por(plop(0.035, 720 - 60 * k, 200), p1.t("queima") + 0.35 + 0.3 * k)
    # 2. o vidro descendo, o vento, a seta e o ponteiro subindo
    por(zip_(0.5, 900, 420, 0.018), p2.t("janela"))
    por(noise_sweep(0.9, 2600, 700, 0.024), p2.t("vento"))
    por(thump(0.045, 90), p2.t("segura"))
    por(ping(0.032), p2.t("cidade"))
    por(whirr(1.1, 250, 900, 0.018), p2.t("rápido") - 0.1)
    por(noise_sweep(1.3, 700, 3600, 0.028), p2.t("rápido"))
    por(thump(0.05, 70), p2.t("segura#2"))
    # 3. o laboratório, os dois carros e a corrida até 110
    por(blub(0.04), p3.t("laboratório"))
    por(blip(600, 900, 0.08, 0.03), p3.t("sedã"))
    por(blip(700, 1000, 0.08, 0.03), p3.t("suv"))
    por(shimmer(0.6, 0.02), p3.t("máximo"))
    por(zip_(1.1, 300, 1200, 0.022), p3.t("até"))
    por(ding2(0.04), p3.t("dez") + 0.3)
    # 4. o empate, o X, o velocímetro do veredito e a interrogação
    por(zip_(0.6, 600, 900, 0.018), p4.t("janela"))
    por(ping(0.04), p4.t("cento"))
    por(zip_(0.8, 500, 1300, 0.02), p4.t("suv"))
    por(buzzer(0.18, 0.02), p4.t("nem"))
    por(whoomp(0.03), p4.t("então"))
    por(whirr(1.0, 300, 800, 0.018), p4.t("cidade"))
    por(twang(0.03, 700, 300, 0.4), p4.t("acima"))
