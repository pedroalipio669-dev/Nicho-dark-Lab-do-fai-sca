"""Desenhos do vídeo "Para que serve o botão de recirculação do ar do carro?".

Cenário: a rua da cidade, com o céu, os prédios, a calçada e o asfalto. O gancho mostra o painel do ar do carro,
com as saídas de ar, os dois botões de girar e, no meio, o botão da setinha dando a volta, aceso, com a
interrogação (o fim repete o gancho, para o loop). Nos passos, o carro em corte, com o motorista e o passageiro:
1, o botão acende, a tampa fecha a entrada de ar e o ar de dentro passa a dar a volta na cabine; 2, o termômetro
despenca, os flocos rodam com o ar e a fumaça e a poeira da rua batem no escudo da entrada; 3, as bolhas de gás
carbônico saem da respiração e enchem a cabine, o relógio da meia hora, as barras de 1 e 7 vezes e o sono; 4, os
usos certos (gelar e fumaça), a estrada, o carro cheio e a tampa abrindo, com o ar de fora entrando e o gás
saindo; na enquete, o botão piscando em cima do cartão.
"""

LATARIA, LATARIA_ESC = "#E8483A", "#B9352B"
INTERIOR, VIDRO, CARPETE = "#EEF6FC", "#BFE6FA", "#CBD7E3"
BANCO, PAINEL_COR, PAINEL_ESC = "#4A5160", "#3A3F4A", "#23272F"
PELE, CABELO, CAMISA = ("#F1C27D", "#B87A4B"), ("#4A2E1E", "#1E1B2E"), (ROXO, LARANJA)
JEANS, GAS_COR = "#3D4A6B", "#98A2B3"
XIS, CERTO, PERGUNTA = ICONE["x"], ICONE["certo"], ICONE["pergunta"]
FUMACA_IMG, POEIRA_IMG = ICONE["fumaca"], ICONE["poeira"]


def _mist(a, b, u):
    """A cor entre a e b (u de 0 a 1), em #RRGGBB."""
    ca, cb = rgb(a), rgb(b)
    return "#" + "".join(f"{int(round(x + (y - x) * u)):02X}" for x, y in zip(ca, cb))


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


# ---------------------------------------------------------------- fundo: a rua da cidade
_janelas = ""
_predios = ""
for _x, _w, _h, _c in ((-20, 130, 300, "#B5CDE0"), (120, 110, 430, "#A8C3D9"), (240, 150, 250, "#BCD3E5"),
                       (400, 120, 380, "#A8C3D9"), (530, 160, 300, "#B5CDE0"), (700, 110, 470, "#A8C3D9"),
                       (820, 140, 330, "#BCD3E5"), (970, 130, 400, "#B5CDE0")):
    _predios += f'<rect x="{_x}" y="{1150 - _h}" width="{_w}" height="{_h + 4}" rx="8" fill="{_c}"/>'
    for _i in range(max(1, (_w - 20) // 32)):
        for _j in range(max(1, (_h - 40) // 44)):
            _janelas += (f'<rect x="{_x + 16 + 32 * _i}" y="{1150 - _h + 24 + 44 * _j}" width="16" height="24" '
                         'rx="3" fill="#E6F2FB"/>')
_nuvens = "".join(
    f'<g opacity="0.9"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * 0.32:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x - w * 0.45:.0f}" cy="{y + 10}" rx="{w * 0.5:.0f}" ry="{w * 0.24:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x + w * 0.45:.0f}" cy="{y + 12}" rx="{w * 0.45:.0f}" ry="{w * 0.2:.0f}" fill="#FFFFFF"/></g>'
    for x, y, w in ((170, 600, 90), (900, 640, 110), (560, 560, 70)))
FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="#5F6672"/>'
    '<rect width="1080" height="1160" fill="url(#ceu)"/>' + _nuvens + _predios + _janelas
    + '<rect x="0" y="1146" width="1080" height="40" fill="#D9D3C7"/>'
    '<path d="M 0 1148 L 1080 1148" stroke="#BDB5A6" stroke-width="5"/>'
    '<path d="M 0 1186 L 1080 1186" stroke="#8E877A" stroke-width="7"/>',
    '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5DBDF7"/>'
    '<stop offset="0.55" stop-color="#A6DCFB"/><stop offset="1" stop-color="#E4F5FF"/></linearGradient>')


def faixas(q, desloc=0.0):
    """As faixas brancas do asfalto (andam para a direita quando o carro anda)."""
    with sobre(q) as d:
        for k in range(9):
            x = (k * 150 + desloc) % 1350 - 135
            d.rounded_rectangle([x, 1256, x + 86, 1270], 7, fill=(244, 246, 248, 235))


# ---------------------------------------------------------------- o símbolo do botão: o carro com a setinha
def _simbolo(cor, esp=7):
    return (f'<path d="M 8 52 L 8 38 Q 8 31 15 30 L 26 28 L 38 14 Q 42 10 48 10 L 72 10 Q 78 10 82 15 L 92 28 '
            f'Q 98 30 98 38 L 98 52" fill="none" stroke="{cor}" stroke-width="{esp}" stroke-linecap="round" '
            'stroke-linejoin="round"/>'
            f'<circle cx="28" cy="54" r="8" fill="none" stroke="{cor}" stroke-width="{esp - 1}"/>'
            f'<circle cx="78" cy="54" r="8" fill="none" stroke="{cor}" stroke-width="{esp - 1}"/>'
            f'<path d="M 30 42 L 66 42 Q 76 42 76 33 Q 76 24 66 24 L 52 24" fill="none" stroke="{cor}" '
            f'stroke-width="{esp - 1}" stroke-linecap="round"/>'
            f'<path d="M 54 15 L 40 24 L 54 33 Z" fill="{cor}" stroke="{cor}" stroke-width="3" '
            'stroke-linejoin="round"/>')


def _botao(aceso):
    led = "#FFB020" if aceso else "#1A1D23"
    luz = '<rect x="38" y="18" width="58" height="21" rx="10" fill="#FFD25A" opacity="0.55"/>' if aceso else ""
    return png(svg(140, 120,
                   f'<rect x="12" y="14" width="122" height="102" rx="24" fill="{OUT}"/>'
                   f'<rect x="6" y="6" width="122" height="102" rx="24" fill="{PAINEL_COR}" stroke="{OUT}" '
                   'stroke-width="7"/>'
                   '<rect x="18" y="18" width="98" height="78" rx="16" fill="#4B5261"/>' + luz
                   + f'<rect x="46" y="24" width="42" height="9" rx="4.5" fill="{led}" stroke="{OUT}" stroke-width="2"/>'
                   f'<g transform="translate(19 40) scale(0.9)">{_simbolo("#FFFFFF", 7)}</g>'))


BOTAO_ON, BOTAO_OFF = _botao(True), _botao(False)

# o painel do ar (o gancho): as saídas de ar, o botão da ventilação, o da temperatura e, no meio, o da setinha
_saidas = "".join(
    f'<rect x="{x}" y="36" width="340" height="110" rx="26" fill="#1C2027" stroke="#4B5261" stroke-width="5"/>'
    + "".join(f'<path d="M {x + 22} {y} L {x + 318} {y}" stroke="#3A404B" stroke-width="12" stroke-linecap="round"/>'
              for y in (66, 91, 116))
    for x in (56, 504))
_helice = "".join(f'<ellipse cx="0" cy="-24" rx="13" ry="24" fill="#FFFFFF" transform="rotate({a})"/>'
                  for a in (0, 120, 240))
_marcas_vent = "".join(
    f'<circle cx="{196 + 116 * math.cos(math.radians(a)):.1f}" cy="{330 + 116 * math.sin(math.radians(a)):.1f}" '
    f'r="{4 + k}" fill="#C9D2DC"/>' for k, a in enumerate((135, 180, 225, 270, 315, 360, 405)))
_a0, _a1 = math.radians(135), math.radians(405)
_arco = (f'M {704 + 94 * math.cos(_a0):.1f} {330 + 94 * math.sin(_a0):.1f} '
         f'A 94 94 0 1 1 {704 + 94 * math.cos(_a1):.1f} {330 + 94 * math.sin(_a1):.1f}')
_ponteiro_temp = (f'M 704 330 L {704 + 58 * math.cos(math.radians(160)):.1f} '
                  f'{330 + 58 * math.sin(math.radians(160)):.1f}')
_SIMB_POS = "translate(374 290) scale(1.32)"
_painel = (
    f'<rect x="14" y="16" width="876" height="480" rx="52" fill="{OUT}"/>'
    f'<rect x="6" y="6" width="876" height="480" rx="52" fill="#2E333D" stroke="{OUT}" stroke-width="10"/>'
    + _saidas
    # a ventilação
    + f'<circle cx="196" cy="330" r="104" fill="#4B5261" stroke="{OUT}" stroke-width="7"/>'
    f'<circle cx="196" cy="330" r="84" fill="#22262E" stroke="{OUT}" stroke-width="5"/>'
    f'<g transform="translate(196 330) scale(1.5)">{_helice}<circle r="8" fill="#FFFFFF"/></g>' + _marcas_vent
    # a temperatura
    + f'<circle cx="704" cy="330" r="104" fill="#4B5261" stroke="{OUT}" stroke-width="7"/>'
    f'<path d="{_arco}" fill="none" stroke="url(#temp)" stroke-width="16" stroke-linecap="round"/>'
    f'<circle cx="704" cy="330" r="76" fill="#22262E" stroke="{OUT}" stroke-width="5"/>'
    f'<path d="{_ponteiro_temp}" stroke="#FFFFFF" stroke-width="12" stroke-linecap="round"/>'
    # o botão da setinha, aceso
    f'<rect x="340" y="238" width="220" height="196" rx="36" fill="{OUT}"/>'
    f'<rect x="334" y="232" width="220" height="196" rx="36" fill="{PAINEL_ESC}" stroke="{OUT}" stroke-width="8"/>'
    '<rect x="352" y="250" width="184" height="160" rx="26" fill="#3E4450"/>'
    '<rect x="394" y="256" width="100" height="30" rx="15" fill="#FFD25A" opacity="0.5"/>'
    f'<rect x="404" y="262" width="80" height="16" rx="8" fill="#FFB020" stroke="{OUT}" stroke-width="3"/>'
    f'<g transform="{_SIMB_POS}">{_simbolo("#FFFFFF", 7)}</g>')
PAINEL = png(svg(900, 500, _painel,
                 '<linearGradient id="temp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2C98ED"/>'
                 '<stop offset="1" stop-color="#FD5332"/></linearGradient>'))
SIMB_LARANJA = png(svg(900, 500, f'<g transform="{_SIMB_POS}">{_simbolo(LARANJA, 8)}</g>'))
PAINEL_POS = (540, 940)                      # o botão da setinha fica em (534, 1020)
ANEL = png(svg(270, 246, f'<rect x="10" y="10" width="250" height="226" rx="48" fill="none" stroke="{AMARELO}" '
                         'stroke-width="12"/>'))

# ---------------------------------------------------------------- o carro em corte (de lado, a frente à esquerda)
_LAT = ("M 70 1110 L 60 1004 Q 58 952 112 940 L 360 902 L 374 898 L 516 666 Q 526 652 548 652 L 884 650 "
        "Q 902 650 912 664 L 996 790 Q 1006 806 1006 832 L 1008 1084 Q 1008 1110 982 1112 Z")
_CAB = ("M 396 904 L 528 684 Q 536 672 556 672 L 878 670 Q 890 670 898 682 L 978 802 Q 986 816 986 836 "
        "L 986 1040 L 396 1040 Z")
RODAS = ((250, 1122), (830, 1122))


def _banco(cx):
    return (f'<g transform="rotate(9 {cx} 984)"><rect x="{cx - 22}" y="790" width="44" height="200" rx="18" '
            f'fill="{BANCO}" stroke="{OUT}" stroke-width="6"/><rect x="{cx - 20}" y="742" width="40" height="42" '
            f'rx="13" fill="{BANCO}" stroke="{OUT}" stroke-width="6"/></g>'
            f'<rect x="{cx - 122}" y="960" width="132" height="36" rx="16" fill="{BANCO}" stroke="{OUT}" '
            'stroke-width="6"/>')


def _corpo(k, ombro, quadril, joelho, pe, mao):
    cam, pele = CAMISA[k], PELE[k]
    perna = f"M {quadril[0]} {quadril[1]} L {joelho[0]} {joelho[1]} L {pe[0]} {pe[1]}"
    braco = f"M {ombro[0] - 4} {ombro[1] + 22} L {mao[0]} {mao[1]}"
    tronco = f"M {ombro[0]} {ombro[1]} L {quadril[0]} {quadril[1]}"
    return (f'<path d="{perna}" fill="none" stroke="{OUT}" stroke-width="44" stroke-linecap="round" '
            'stroke-linejoin="round"/>'
            f'<path d="{perna}" fill="none" stroke="{JEANS}" stroke-width="32" stroke-linecap="round" '
            'stroke-linejoin="round"/>'
            f'<ellipse cx="{pe[0] - 12}" cy="{pe[1] + 6}" rx="26" ry="13" fill="#2B2733" stroke="{OUT}" '
            'stroke-width="4"/>'
            f'<path d="{tronco}" stroke="{OUT}" stroke-width="72" stroke-linecap="round"/>'
            f'<path d="{tronco}" stroke="{cam}" stroke-width="60" stroke-linecap="round"/>'
            f'<path d="{braco}" stroke="{OUT}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="{braco}" stroke="{cam}" stroke-width="20" stroke-linecap="round"/>'
            f'<circle cx="{mao[0]}" cy="{mao[1]}" r="13" fill="{pele}" stroke="{OUT}" stroke-width="5"/>')


_carro = (
    '<ellipse cx="535" cy="1196" rx="490" ry="16" fill="#000000" opacity="0.18"/>'
    f'<path d="{_LAT}" fill="{LATARIA}"/>'
    f'<g clip-path="url(#lataria)"><rect x="0" y="1062" width="1080" height="60" fill="{LATARIA_ESC}"/>'
    + "".join(f'<circle cx="{x}" cy="{y}" r="86" fill="#2B2733"/>' for x, y in RODAS) + '</g>'
    f'<path d="{_CAB}" fill="{INTERIOR}"/>'
    f'<rect x="396" y="1022" width="590" height="18" fill="{CARPETE}"/>'
    f'<path d="M 374 898 L 516 666 L 528 684 L 396 904 Z" fill="{VIDRO}"/>'
    f'<path d="M 912 664 L 996 790 L 978 802 L 898 682 Z" fill="{VIDRO}"/>'
    '<path d="M 400 870 L 500 706" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
    # o painel, a saída de ar e a coluna da direção
    f'<path d="M 396 904 L 478 896 Q 506 894 506 918 L 502 946 Q 486 978 440 988 L 396 990 Z" fill="{PAINEL_COR}" '
    f'stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
    '<rect x="480" y="898" width="22" height="12" rx="4" fill="#1E1B2E"/>'
    '<path d="M 478 952 L 520 902" stroke="#2B2F37" stroke-width="12" stroke-linecap="round"/>'
    + _banco(660) + _banco(880)
    + _corpo(0, (642, 824), (652, 952), (530, 952), (474, 1024), (532, 884))
    + _corpo(1, (858, 828), (866, 952), (762, 950), (730, 1022), (792, 936))
    + f'<ellipse cx="0" cy="0" rx="13" ry="52" transform="translate(524 892) rotate(24)" fill="none" '
    f'stroke="{OUT}" stroke-width="11"/>'
    f'<path d="{_CAB}" fill="none" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
    f'<path d="{_LAT}" fill="none" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
    '<path d="M 132 946 L 350 913" stroke="#F58A7E" stroke-width="6" stroke-linecap="round"/>'
    f'<ellipse cx="80" cy="976" rx="13" ry="22" fill="#FFF3B0" stroke="{OUT}" stroke-width="5"/>'
    f'<rect x="993" y="846" width="16" height="60" rx="6" fill="#FF5A47" stroke="{OUT}" stroke-width="5"/>'
    f'<rect x="52" y="1064" width="72" height="36" rx="14" fill="{BANCO}" stroke="{OUT}" stroke-width="5"/>'
    f'<rect x="950" y="1064" width="68" height="36" rx="14" fill="{BANCO}" stroke="{OUT}" stroke-width="5"/>'
    # a entrada de ar, na base do para-brisa
    f'<g transform="rotate(-8 350 906)"><rect x="318" y="898" width="64" height="16" rx="7" fill="#2B2733" '
    f'stroke="{OUT}" stroke-width="4"/><path d="M 332 902 L 332 910 M 344 902 L 344 910 M 356 902 L 356 910 '
    'M 368 902 L 368 910" stroke="#6B7584" stroke-width="3"/></g>')
CARRO = png(tela_svg(_carro, f'<clipPath id="lataria"><path d="{_LAT}"/></clipPath>'))
MOLDURA = png(tela_svg(f'<path d="{_CAB}" fill="none" stroke="{VERMELHO}" stroke-width="12" '
                       'stroke-linejoin="round"/>'))
RODA = png(svg(160, 160,
               f'<circle cx="80" cy="80" r="70" fill="#2B2733" stroke="{OUT}" stroke-width="6"/>'
               f'<circle cx="80" cy="80" r="38" fill="#D9DEE5" stroke="{OUT}" stroke-width="5"/>'
               + "".join(f'<path d="M 80 80 L {80 + 30 * math.cos(math.radians(a)):.1f} '
                         f'{80 + 30 * math.sin(math.radians(a)):.1f}" stroke="#8D97A5" stroke-width="8" '
                         'stroke-linecap="round"/>' for a in range(-90, 270, 72))
               + f'<circle cx="80" cy="80" r="10" fill="#8D97A5" stroke="{OUT}" stroke-width="4"/>'))
TAMPA = png(svg(84, 30, f'<rect x="4" y="4" width="76" height="22" rx="9" fill="#E3E8EE" stroke="{OUT}" '
                        f'stroke-width="5"/><circle cx="18" cy="15" r="3" fill="{OUT}"/>'
                        f'<circle cx="66" cy="15" r="3" fill="{OUT}"/>'
                        '<path d="M 28 15 L 56 15" stroke="#AAB4C0" stroke-width="4" stroke-linecap="round"/>'))
TAMPA_POS = (350, 902)
MARCA_POS = (342, 850)                       # o X, o escudo e o certo, em cima da entrada


def _cabeca(k, estado):
    """A cabeça de lado, virada para a esquerda: 0 acordado, 1 com sono, 2 bocejando."""
    pele, cabelo = PELE[k], CABELO[k]
    olho = (f'<ellipse cx="40" cy="60" rx="5" ry="7" fill="{OUT}"/>' if estado == 0 else
            f'<path d="M 33 61 Q 40 68 47 61" fill="none" stroke="{OUT}" stroke-width="4" stroke-linecap="round"/>')
    boca = (f'<path d="M 30 86 Q 38 91 46 86" fill="none" stroke="{OUT}" stroke-width="4" stroke-linecap="round"/>'
            if estado == 0 else
            f'<ellipse cx="38" cy="88" rx="4" ry="4" fill="{OUT}"/>' if estado == 1 else
            f'<ellipse cx="37" cy="88" rx="9" ry="12" fill="#6B2A1E" stroke="{OUT}" stroke-width="4"/>')
    return png(svg(124, 128,
                   f'<circle cx="62" cy="64" r="40" fill="{pele}" stroke="{OUT}" stroke-width="6"/>'
                   f'<path d="M 26 58 Q 24 22 64 22 Q 104 24 102 66 Q 102 88 92 100 Q 90 76 78 64 Q 56 58 44 46 '
                   f'Q 34 54 26 58 Z" fill="{cabelo}" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                   f'<ellipse cx="78" cy="70" rx="8" ry="11" fill="{pele}" stroke="{OUT}" stroke-width="4"/>'
                   f'<path d="M 25 62 Q 12 70 25 78" fill="{pele}" stroke="{OUT}" stroke-width="4" '
                   'stroke-linejoin="round"/>' + olho + boca))


def _escurecer(img, f=0.8):
    a = np.asarray(img).copy()
    a[..., :3] = (a[..., :3] * f).astype(np.uint8)
    return Image.fromarray(a)


CABECA = [[_cabeca(k, e) for e in range(3)] for k in range(2)]
CABECA_LONGE = [_escurecer(CABECA[k][0]) for k in range(2)]
CABECA_POS = ((630, 766), (848, 770))        # motorista e passageiro (o centro da peça)
BOCA = ((600, 792), (818, 796))


def cabecas(q, t, cheio=None, duas=None, cansa=None, aceno=None):
    """As cabeças do motorista e do passageiro (e, com o carro cheio, as duas do outro lado)."""
    if cheio is not None and t >= cheio - 0.05:
        colar(q, CABECA_LONGE[1], 676, 752, escala=0.92 * pop(t, cheio - 0.05, 0.3, 2.2))
        colar(q, CABECA_LONGE[0], 894, 756, escala=0.92 * pop(t, cheio + 0.12, 0.3, 2.2))
    for k, (x, y) in enumerate(CABECA_POS):
        estado, rot, esc_ = 0, 0.0, 1.0
        if cansa is not None and t >= cansa + 0.15 * k:
            estado = 2 if (k == 0 and t < cansa + 1.0) else 1
        if duas is not None and t >= duas + 0.2 * k:
            esc_ = 1 + 0.15 * math.sin(math.pi * clamp((t - duas - 0.2 * k) / 0.35))
        if k == 0 and aceno is not None and t >= aceno:
            rot = 14 * math.sin(math.pi * clamp((t - aceno) / 0.7))
        colar(q, CABECA[k][estado], x, y, escala=esc_, rot=rot)


def rodas(q, ang=0.0):
    for x, y in RODAS:
        colar(q, RODA, x, y, rot=ang)


def tampa(q, t, t0, t1=1e9):
    """A tampa que fecha a entrada de ar: cai em t0 e some a partir de t1."""
    if t < t0 or t >= t1 + 0.2:
        return
    queda = 24 * (1 - ease_out_cubic(clamp((t - t0) / 0.2)))
    colar(q, TAMPA, TAMPA_POS[0], TAMPA_POS[1] - queda, escala=popout(t, t0, t1, 0.2), rot=8)


# ---------------------------------------------------------------- o ar: setinhas andando pelos caminhos
def _colar(q, img, x, y, escala=1.0, rot=0.0, alfa=1.0):
    """colar(), mas sem nada quando a peça fica toda fora do quadro, à esquerda ou em cima."""
    meio = 0.5 * min(img.width, img.height) * escala
    if x + meio <= 1 or y + meio <= 1:
        return
    colar(q, img, x, y, escala=escala, rot=rot, alfa=alfa)


def _curva(pts, fechada=False, n=12):
    """Uma curva suave (Catmull-Rom) pelos pontos, com o comprimento acumulado."""
    P = [np.array(p, float) for p in pts]
    ext = ([P[-1]] + P + [P[0], P[1]]) if fechada else ([P[0]] + P + [P[-1]])
    m = len(P) if fechada else len(P) - 1
    out = []
    for i in range(m):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(n):
            u = k / n
            out.append(0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                              + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    out.append(P[0] if fechada else P[-1])
    arr = np.array(out)
    return arr, np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(arr, axis=0).T))])


def _ponto(cv, s):
    """(x, y, ângulo em graus) a s pixels do começo da curva."""
    arr, cum = cv
    s = min(max(s, 0.0), float(cum[-1]) - 1e-6)
    i = min(max(int(np.searchsorted(cum, s, side="right")) - 1, 0), len(arr) - 2)
    d = arr[i + 1] - arr[i]
    L = float(np.hypot(*d)) or 1.0
    p = arr[i] + d * ((s - cum[i]) / L)
    return float(p[0]), float(p[1]), math.degrees(math.atan2(d[1], d[0]))


A_OUT = _curva([(-60, 858), (60, 876), (180, 882), (280, 882), (330, 890), (352, 906)])
A_IN = _curva([(352, 906), (396, 918), (452, 914), (494, 900), (514, 826), (556, 716), (700, 702), (820, 702),
               (884, 712), (940, 770), (962, 860), (964, 960), (1000, 1010), (1120, 1026)])
LOOP = _curva([(494, 900), (514, 826), (556, 716), (700, 702), (820, 702), (884, 712), (940, 770), (962, 860),
               (960, 980), (904, 1020), (700, 1022), (540, 1022), (452, 1010), (420, 960), (440, 916)], fechada=True)


def _seta(cor):
    return png(svg(44, 40, f'<path d="M 8 6 L 38 20 L 8 34 L 15 20 Z" fill="{cor}" stroke="{OUT}" stroke-width="4" '
                           'stroke-linejoin="round"/>'))


SETA_VERDE, SETA_AZUL = _seta(VERDE), _seta(AZUL)


def _floco_svg(cor, esp_out=10, esp=5):
    braco = "M 32 6 L 32 58 M 24 12 L 32 20 L 40 12 M 24 52 L 32 44 L 40 52"
    return "".join(f'<path d="{braco}" transform="rotate({a} 32 32)" fill="none" stroke="{c}" stroke-width="{e}" '
                   'stroke-linecap="round" stroke-linejoin="round"/>'
                   for c, e in ((OUT, esp_out), (cor, esp)) for a in (0, 60, 120))


FLOCO = png(svg(64, 64, _floco_svg("#D8F1FF")))


def fluxo(q, cv, t, seta, alfa=1.0, vel=170, esp=62, fechada=False, corte=0.0, flocos=0.0):
    """Setinhas andando pela curva cv. corte: somem antes do fim (a entrada fechada); flocos: 1 em cada 3 vira
    floco de gelo."""
    if alfa <= 0.01:
        return
    L = float(cv[1][-1])
    if fechada:
        esp = L / max(1, round(L / esp))
    n0 = int(t * vel // esp)
    s = t * vel - n0 * esp
    i = 0
    while s < L:
        a = alfa
        if not fechada:
            a *= clamp(s / 40) * clamp((L - corte - s) / 50)
        if a > 0.02:
            x, y, ang = _ponto(cv, s)
            if flocos > 0.01 and (n0 - i) % 3 == 0:
                _colar(q, FLOCO, x, y, escala=0.75 * flocos, rot=t * 90 + i * 40, alfa=a)
            else:
                _colar(q, seta, x, y, rot=-ang, alfa=a)
        s += esp
        i += 1


# ---------------------------------------------------------------- peças dos passos
def _termo(f):
    cor = _mist(AZUL, VERMELHO, clamp((f - 0.35) / 0.25))     # vermelho em cima, azul embaixo, sem meio-termo longo
    y0 = 236 - 190 * f
    return png(svg(110, 340,
                   f'<rect x="33" y="14" width="44" height="250" rx="22" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
                   f'<rect x="45" y="{y0:.1f}" width="20" height="{262 - y0:.1f}" rx="10" fill="{cor}"/>'
                   + "".join(f'<path d="M 77 {y} L 92 {y}" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'
                             for y in (60, 100, 140, 180, 220))
                   + f'<circle cx="55" cy="290" r="38" fill="{cor}" stroke="{OUT}" stroke-width="7"/>'
                   f'<rect x="45" y="246" width="20" height="36" fill="{cor}"/>'
                   '<path d="M 42 40 L 42 228" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
                   '<circle cx="43" cy="279" r="9" fill="#FFFFFF" opacity="0.45"/>'))


TERMO = [_termo(k / 15) for k in range(16)]
ESCUDO = png(svg(112, 126,
                 f'<path d="M 58 12 L 100 26 L 98 64 Q 94 100 58 118 Q 22 100 18 64 L 16 26 Z" fill="{OUT}"/>'
                 f'<path d="M 54 8 L 96 22 L 94 60 Q 90 96 54 114 Q 18 96 14 60 L 12 22 Z" fill="{VERDE}" '
                 f'stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
                 '<path d="M 34 60 L 49 76 L 76 44" fill="none" stroke="#FFFFFF" stroke-width="11" '
                 'stroke-linecap="round" stroke-linejoin="round"/>'))
BOLHA = png(svg(76, 76,
                f'<circle cx="38" cy="38" r="31" fill="{GAS_COR}" stroke="{OUT}" stroke-width="5"/>'
                '<circle cx="27" cy="26" r="7" fill="#FFFFFF" opacity="0.5"/>'
                '<text x="35" y="46" font-family="Fredoka" font-weight="700" font-size="23" fill="#FFFFFF" '
                'text-anchor="middle">CO<tspan font-size="15" dy="5">2</tspan></text>'))
_REPOUSO = ((556, 792), (566, 868), (730, 746), (790, 806), (724, 862), (784, 902), (940, 862), (944, 950),
            (640, 702), (770, 694), (700, 1000), (860, 1006), (530, 990), (850, 698))


def bolhas(q, t, t0, t1, saida=None):
    """As bolhas de gás carbônico: saem da boca de cada um entre t0 e t1, ficam presas na cabine e, a partir de
    `saida`, vão embora pela traseira."""
    n = len(_REPOUSO)
    for i, (rx, ry) in enumerate(_REPOUSO):
        tb = t0 + (t1 - t0) * i / n
        if t < tb:
            continue
        bx, by = BOCA[i % 2]
        u = ease_out_cubic(clamp((t - tb) / 0.8))
        x = lerp(bx, rx, u) + 6 * math.sin(t * 2.1 + i * 1.7) * u
        y = lerp(by, ry, u) + 5 * math.cos(t * 1.8 + i * 1.1) * u
        alfa = 1.0
        if saida is not None and t >= saida + 0.05 * i:
            v = ease_in(clamp((t - saida - 0.05 * i) / 1.1))
            x, y = lerp(x, 1130, v), lerp(y, 1020, v)
            alfa = 1 - clamp((x - 1000) / 90)
        colar(q, BOLHA, x, y, escala=0.8 * pop(t, tb, 0.3, 2.0), alfa=alfa)


def _relogio(ang):
    fatia = ""
    if ang > 0.5:
        a = math.radians(ang)
        fatia = (f'<path d="M 60 60 L 60 18 A 42 42 0 0 1 {60 + 42 * math.sin(a):.1f} {60 - 42 * math.cos(a):.1f} Z" '
                 'fill="#FFD08A"/>')
    marcas = "".join(
        f'<path d="M {60 + 35 * math.sin(math.radians(k * 30)):.1f} {60 - 35 * math.cos(math.radians(k * 30)):.1f} '
        f'L {60 + 43 * math.sin(math.radians(k * 30)):.1f} {60 - 43 * math.cos(math.radians(k * 30)):.1f}" '
        f'stroke="{OUT}" stroke-width="{5 if k % 3 == 0 else 3}" stroke-linecap="round"/>' for k in range(12))
    return png(svg(120, 120, f'<circle cx="63" cy="64" r="50" fill="{OUT}"/>'
                             f'<circle cx="60" cy="60" r="50" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
                             + fatia + marcas))


RELOGIO = [_relogio(15 * k) for k in range(13)]
PONTEIRO = png(svg(120, 120, f'<path d="M 60 60 L 60 24" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
                             f'<circle cx="60" cy="60" r="7" fill="{VERMELHO}" stroke="{OUT}" stroke-width="3"/>'))
RELOGIO_POS = (690, 598)
_w30 = luckiest(34).getlength("30 MIN") + 36
ROT_30 = png(svg(_w30 + 10, 64,
                 f'<rect x="8" y="10" width="{_w30:.1f}" height="50" rx="16" fill="{OUT}"/>'
                 f'<rect x="3" y="4" width="{_w30:.1f}" height="50" rx="16" fill="#FFFFFF" stroke="{OUT}" '
                 'stroke-width="5"/>'
                 f'<text x="{3 + _w30 / 2:.1f}" y="43" font-family="Luckiest Guy" font-size="34" fill="{OUT}" '
                 'text-anchor="middle">30 MIN</text>'))


def _barra(k, cor=None):
    s = "".join(f'<rect x="10" y="{246 - (i + 1) * 34}" width="60" height="30" rx="8" '
                f'fill="{cor or _mist(AMARELO, VERMELHO, i / 6)}" stroke="{OUT}" stroke-width="5"/>' for i in range(k))
    return png(svg(80, 252, s + f'<path d="M 2 248 L 78 248" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>'))


BARRA_DENTRO = [_barra(k) for k in range(8)]
BARRA_FORA = _barra(1, VERDE)
BARRA_X, BARRA_Y = (150, 250), 747          # a base das barras fica em y 869
TXT_FORA, TXT_DENTRO = _texto("FORA", 30, OUT, False), _texto("DENTRO", 30, OUT, False)
TXT_7X, TXT_1X = _texto("7x", 66, VERMELHO), _texto("1x", 44, VERDE)
ZZZ = png(svg(64, 68, f'<text x="35" y="58" font-family="Luckiest Guy" font-size="54" fill="{OUT}" '
                      'text-anchor="middle">Z</text>'
                      f'<text x="32" y="55" font-family="Luckiest Guy" font-size="54" fill="{ROXO}" stroke="{OUT}" '
                      'stroke-width="2" text-anchor="middle">Z</text>'))


def zzz(q, t, t0, x0, y0):
    """Três Z subindo de quem está com sono."""
    for i in range(3):
        if t < t0 + 0.4 * i:
            continue
        u = ((t - t0 - 0.4 * i) * 0.75) % 1.0
        colar(q, ZZZ, x0 + 40 * u + 8 * math.sin(u * 6), y0 - 90 * u, escala=0.75 + 0.6 * u, alfa=1 - u * u)


def _nuvem_svg(cx, cy, cor):
    cs = ((cx - 22, cy + 8, 20), (cx, cy - 6, 26), (cx + 24, cy + 6, 21), (cx + 2, cy + 14, 20))
    return ("".join(f'<circle cx="{x}" cy="{y}" r="{r + 5}" fill="{OUT}"/>' for x, y, r in cs)
            + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}"/>' for x, y, r in cs))


def _cartao(icone, texto, cor):
    fs = 46
    w = 130 + luckiest(fs).getlength(texto) + 26
    return png(svg(w + 10, 118,
                   f'<rect x="9" y="12" width="{w:.1f}" height="102" rx="26" fill="{OUT}"/>'
                   f'<rect x="3" y="4" width="{w:.1f}" height="102" rx="26" fill="#FFFFFF" stroke="{OUT}" '
                   'stroke-width="6"/>' + icone
                   + f'<text x="128" y="74" font-family="Luckiest Guy" font-size="{fs}" fill="{cor}">{esc(texto)}</text>'))


CARTAO_FRIO = _cartao(f'<g transform="translate(32 22) scale(1.0)">{_floco_svg(AZUL, 11, 6)}</g>', "GELAR", AZUL)
CARTAO_FUMACA = _cartao(_nuvem_svg(66, 56, "#A9B2BF"), "FUMAÇA", CINZA)


def sujeira(q, t, t0, img, n=3, semente=0.0, escala=0.55):
    """Nuvens de fumaça ou de poeira que vêm da rua, batem na entrada fechada e se desfazem."""
    L = float(A_OUT[1][-1])
    for i in range(n):
        ti = t0 + 0.32 * i
        if t < ti:
            continue
        u = (t - ti) / 1.0
        if u >= 1.7:
            continue
        x, y, _ = _ponto(A_OUT, (L - 90) * ease_out_cubic(min(u, 1.0)))
        y -= 16 + 18 * math.sin(i * 2.3 + semente)
        dis = clamp((u - 1.0) / 0.7)
        _colar(q, img, x - 30 * dis, y - 34 * dis, escala=escala * (0.6 + 0.4 * min(u * 2, 1.0)) * (1 + 0.5 * dis),
              alfa=1 - dis, rot=8 * math.sin(t * 3 + i))


def _andou(t, t0, vel=520.0, sub=0.5):
    """Quanto a estrada já andou desde t0 (acelera em `sub` segundos e segue na velocidade vel)."""
    tau = t - t0
    if tau <= 0:
        return 0.0
    if tau < sub:
        return vel * tau * tau / (2 * sub)
    return vel * (sub / 2 + tau - sub)


# ---------------------------------------------------------------- gancho: o painel do ar, com o botão aceso
def gancho(q, t, c):
    faixas(q)
    colar(q, PAINEL, *PAINEL_POS)
    a = janela(t, T("setinha") - 0.05, S[1] - 0.3, 0.15, 0.2)
    if a > 0.01:
        colar(q, SIMB_LARANJA, *PAINEL_POS, alfa=a)
    colar(q, ANEL, 534, 1020, escala=1 + 0.03 * math.sin(t * 6), alfa=0.55 + 0.45 * math.sin(t * 6) ** 2)
    colar(q, PERGUNTA, 534, 872, escala=0.95 + 0.06 * math.sin(t * 5), rot=-8)


# ---------------------------------------------------------------- 1. o que ele faz: fecha a entrada de ar
def passo_1(q, t, c):
    q.alpha_composite(VEU)
    faixas(q)
    tb, tf, tu = c.t("fecha") - 0.15, c.t("entrada"), c.t("usando")
    q.alpha_composite(CARRO)
    cabecas(q, t)
    rodas(q)
    fechou = t >= tf
    fluxo(q, A_OUT, t, SETA_VERDE, corte=70 * clamp((t - tf) / 0.3) if fechou else 0.0)
    fluxo(q, A_IN, t, SETA_VERDE, alfa=1 - clamp((t - tf) / 0.5) if fechou else 1.0)
    if t >= tu - 0.1:
        fluxo(q, LOOP, t, SETA_AZUL, alfa=clamp((t - tu + 0.1) / 0.4), fechada=True)
    tampa(q, t, tf)
    if t >= tu:
        colar(q, XIS, *MARCA_POS, escala=0.38 * pop(t, tu, 0.3, 2.4))
    aperta = 1 - 0.12 * math.sin(math.pi * clamp((t - tb) / 0.2)) if t >= tb else 1.0
    colar(q, BOTAO_ON if t >= tb + 0.05 else BOTAO_OFF, 190, 660, escala=pop(t, c.ini, 0.3, 2.0) * aperta)
    brilhos(q, t, tb + 0.05, (190, 660), n=6, raio=(70, 130), semente=5, dur=0.7)


# ---------------------------------------------------------------- 2. o lado bom: gela rápido e barra a fumaça
def passo_2(q, t, c):
    q.alpha_composite(VEU)
    faixas(q)
    tg, tfr, tba, tfu, tpo = c.t("gela"), c.t("frio"), c.t("barra"), c.t("fumaça"), c.t("poeira")
    q.alpha_composite(CARRO)
    cabecas(q, t)
    rodas(q)
    fluxo(q, LOOP, t, SETA_AZUL, fechada=True, flocos=clamp((t - tfr + 0.1) / 0.3) if t >= tfr - 0.1 else 0.0)
    tampa(q, t, c.ini - 1)
    colar(q, XIS, *MARCA_POS, escala=0.38 * popout(t, c.ini - 1, tba, 0.2))
    if t >= tba:
        colar(q, ESCUDO, MARCA_POS[0] - 12, MARCA_POS[1] - 4, escala=0.9 * pop(t, tba, 0.3, 2.2))
    if tg - 0.1 <= t < tba + 0.2:
        f = lerp(0.9, 0.12, ease_in_out(clamp((t - tg) / max(tfr - tg + 0.3, 0.6))))
        colar(q, TERMO[int(round(f * (len(TERMO) - 1)))], 180, 718, escala=popout(t, tg - 0.1, tba, 0.2))
    sujeira(q, t, tfu - 0.1, FUMACA_IMG, n=3, semente=0.4, escala=0.6)
    sujeira(q, t, tpo - 0.1, POEIRA_IMG, n=2, semente=1.3, escala=0.55)


# ---------------------------------------------------------------- 3. o lado ruim: o gás carbônico fica preso
def passo_3(q, t, c):
    q.alpha_composite(VEU)
    faixas(q)
    tga, tpr, tdu, tme = c.t("gás"), c.t("preso"), c.t("duas"), c.t("meia")
    tch, tse, tca, tat = c.t("chega"), c.t("sete"), c.t("cansaço"), c.t("atenção")
    q.alpha_composite(CARRO)
    rodas(q)
    cabecas(q, t, duas=tdu, cansa=tca, aceno=tat)
    fluxo(q, LOOP, t, SETA_AZUL, alfa=0.55, fechada=True)
    tampa(q, t, c.ini - 1)
    colar(q, XIS, *MARCA_POS, escala=0.38)
    a = janela(t, tpr - 0.05, tpr + 1.3, 0.15, 0.3)
    if a > 0.01:
        q.alpha_composite(com_alfa(MOLDURA, a * (0.6 + 0.4 * math.sin(t * 14))))
    bolhas(q, t, tga, tse + 0.3)
    if t >= tca:
        zzz(q, t, tca + 0.2, 654, 716)
        zzz(q, t, tca + 0.5, 872, 720)
    if t >= tme - 0.1:
        e = pop(t, tme - 0.1, 0.3, 2.2)
        ang = 180 * ease_in_out(clamp((t - tme) / max(tse - tme, 0.8)))
        colar(q, RELOGIO[int(round(ang / 15))], *RELOGIO_POS, escala=e)
        colar(q, PONTEIRO, *RELOGIO_POS, escala=e, rot=-ang)
        colar(q, ROT_30, RELOGIO_POS[0] + 124, RELOGIO_POS[1], escala=pop(t, tme + 0.1, 0.3, 2.2))
    if t >= tch - 0.1:
        e = pop(t, tch - 0.1, 0.3, 2.2)
        k = min(7, 1 + int(6 * clamp((t - tch) / max(tse - tch, 0.5)) + 1e-6))
        colar(q, BARRA_FORA, BARRA_X[0], BARRA_Y, escala=e)
        colar(q, BARRA_DENTRO[k], BARRA_X[1], BARRA_Y, escala=e)
        colar(q, TXT_FORA, BARRA_X[0], 892, escala=e)
        colar(q, TXT_DENTRO, BARRA_X[1], 892, escala=e)
    if t >= tse:
        colar(q, TXT_7X, BARRA_X[1] + 4, 598, escala=pop(t, tse, 0.35, 2.6) * (1 + 0.05 * math.sin(t * 8)))
        colar(q, TXT_1X, BARRA_X[0], 806, escala=pop(t, tse + 0.12, 0.3, 2.2))


# ---------------------------------------------------------------- 4. o certo: usar e voltar pro ar de fora
def passo_4(q, t, c):
    q.alpha_composite(VEU)
    tge, tfu, tvi, tch, tvo = c.t("gelar"), c.t("fumaça"), c.t("viagem"), c.t("cheio"), c.t("volte")
    t_enq = c.t("você") - 0.3
    andou = _andou(t, tvi)
    faixas(q, andou)
    sai = 1 - clamp((t - t_enq) / 0.3)            # na enquete, o carro sai de cena
    if sai > 0.01:
        cena = CARRO.copy()
        rodas(cena, math.degrees(andou / 70))
        cabecas(cena, t, cheio=tch)
        fluxo(cena, LOOP, t, SETA_AZUL, alfa=1 - clamp((t - tvo) / 0.5) if t >= tvo else 1.0, fechada=True)
        if t >= tvo - 0.05:
            a = clamp((t - tvo + 0.05) / 0.5)
            fluxo(cena, A_OUT, t, SETA_VERDE, alfa=a)
            fluxo(cena, A_IN, t, SETA_VERDE, alfa=a)
        bolhas(cena, t, -10.0, -9.0, saida=tvo)
        tampa(cena, t, c.ini - 1, tvo)
        if t < tvo + 0.2:
            colar(cena, XIS, *MARCA_POS, escala=0.38 * popout(t, c.ini - 1, tvo, 0.2))
        if t >= tvo + 0.2:
            colar(cena, CERTO, *MARCA_POS, escala=0.42 * pop(t, tvo + 0.2, 0.3, 2.4))
        if t < tvi + 0.2:
            for img, y, t0 in ((CARTAO_FRIO, 620, tge), (CARTAO_FUMACA, 752, tfu)):
                if t >= t0 - 0.1:
                    colar(cena, img, 206, y, escala=popout(t, t0 - 0.1, tvi, 0.2))
                    colar(cena, CERTO, 206 + img.width / 2 - 8, y - 40, escala=0.36 * popout(t, t0 + 0.1, tvi, 0.2))
        q.alpha_composite(cena if sai > 0.99 else com_alfa(cena, sai))
    # o botão: aparece na estrada, apaga no "volte" e, na enquete, sobe para cima do cartão, piscando
    if t >= tvi - 0.05:
        u = ease_in_out(clamp((t - t_enq) / 0.4))
        aceso = t < tvo - 0.05 or (t >= t_enq + 0.4 and int((t - t_enq) * 2.5) % 2 == 0)
        aperta = 1 - 0.12 * math.sin(math.pi * clamp((t - tvo + 0.2) / 0.2)) if t >= tvo - 0.2 else 1.0
        colar(q, BOTAO_ON if aceso else BOTAO_OFF, lerp(190, 540, u), lerp(660, 625, u),
              escala=pop(t, tvi - 0.05, 0.3, 2.0) * aperta * lerp(1.0, 1.3, u))


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    por(whirr(2.4, 150, 170, 0.010), 0.05)              # o ventinho do ar ligado, no gancho
    por(blip(700, 1300, 0.12, 0.035), T("setinha"))
    por(whirr(1.6, 150, 170, 0.008), S["fim"] + 0.05)
    # 1. o botão acende e a tampa fecha
    por(click(0.07), p1.t("fecha") - 0.15)
    por(thump(0.06, 90), p1.t("entrada"))
    por(clang(0.025), p1.t("entrada") + 0.02)
    por(whoomp(0.03), p1.t("usando"))
    # 2. o termômetro despenca, os flocos e a fumaça batendo no escudo
    por(zip_(0.8, 1400, 400, 0.025), p2.t("gela"))
    por(shimmer(0.9, 0.035), p2.t("frio"))
    por(ping(0.04), p2.t("barra"))
    por(hiss(1.0, 0.02, 600, 2500), p2.t("fumaça"))
    por(thump(0.04, 70), p2.t("fumaça") + 0.8)
    por(crinkle(0.8, 0.025), p2.t("poeira"))
    # 3. o gás preso, o relógio, as barras e o sono
    for k in range(4):
        por(blub(0.035), p3.t("gás") + 0.25 * k)
    por(buzzer(0.25, 0.025), p3.t("preso"))
    for k in range(6):
        por(tick(0.025), p3.t("meia") + 0.22 * k)
    tch, tse = p3.t("chega"), p3.t("sete")
    for k in range(7):
        por(blip(420 + 110 * k, 520 + 110 * k, 0.07, 0.03), tch + max(tse - tch, 0.5) * k / 6)
    por(womp(0.04), tse + 0.05)
    por(dizzy(1.8, 0.022), p3.t("cansaço"))
    # 4. os usos certos, a estrada, o carro cheio e o ar de fora voltando
    por(ding2(0.045), p4.t("gelar"))
    por(ding2(0.045), p4.t("fumaça"))
    por(rumble(1.8, 0.02, 140), p4.t("viagem"))
    por(plop(0.05), p4.t("cheio"))
    por(plop(0.05, 800, 220), p4.t("cheio") + 0.15)
    por(click(0.07), p4.t("volte") - 0.15)
    por(whoomp(0.035), p4.t("volte"))
    por(shimmer(0.7, 0.03), p4.t("volte") + 0.3)
