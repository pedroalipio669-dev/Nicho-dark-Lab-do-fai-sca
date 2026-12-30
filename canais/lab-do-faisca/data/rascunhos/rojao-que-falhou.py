"""Desenhos do vídeo "Rojão que falhou pode ser aceso de novo?".

Cenário: o quintal na noite da virada, ainda claro: o céu lilás que desce para o pêssego, a lua, as
estrelinhas, os fogos ao longe, as casas com as janelas acesas e a grama. O gancho é a capa: o rojão em pé
na grama, com o pavio queimado soltando fumaça, a interrogação e o isqueiro chegando perto; no "cuidado", o
isqueiro recua, o rojão treme e uma brasa acende no pé do pavio (o fim repete o gancho, para o loop).
Nos passos: 1, o capacete dos bombeiros, o aviso de perigo e o rojão que "parece apagado"; no "fogo", o
rojão aparece em corte, com a brasa subindo pelo pavio de dentro até a pólvora; 2, as pegadas chegando
perto, o olho, a mão e o isqueiro (olhar, pegar, acender) e, no "estoura", o BUM, os X nos três e os
rótulos das mãos e do rosto; 3, o escudo da agência dos EUA, o cronômetro enchendo até os 20 minutos e o
rojão pequeno dentro do círculo do perigo, com a seta do "longe"; 4, o balde derramando água no rojão (o
vapor apaga a brasa), o rojão de molho no balde e o lixo com o certo; na enquete, o rojão pulando em cima
do cartão.
"""

CEU0, CEU1 = "#E6E1FF", "#FFE2C8"
CASAS = ("#DCCFF2", "#F2CFE0", "#D6D3F0", "#F4D8C6")
JANELA = "#FFE6A1"
GRAMA, GRAMA_ESC = "#A2DA8E", "#7FC46E"
TUBO, TUBO_ESC, TAMPA = "#E8453C", "#B8302B", "#F7C948"
PAVIO = "#4C9A3C"
PELE, PELE_ESC = "#F6C9A6", "#E9A982"
AGUA, AGUA_ESC = "#8AD8F8", "#2C98ED"
LUA = (950, 600)
CERTO, XIS, BUM = ICONE["certo"], ICONE["x"], ICONE["bum"]
FUMACA, PERGUNTA, BRILHO = ICONE["fumaca"], ICONE["pergunta"], ICONE["brilho"]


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
    """O relógio dos movimentos que não param (fumaça, brilhos, balanço). No fim, conta até o fim do vídeo,
    para o último quadro emendar no primeiro (o loop)."""
    return t - FIM if t >= S["fim"] else t


# ---------------------------------------------------------------- fundo: o quintal na noite da virada
def _casa(x, w, h, cor, base=1066):
    y = base - h
    telhado = f"M {x - 14} {y + 6} L {x + w / 2:.0f} {y - 60} L {x + w + 14} {y + 6} Z"
    s = (f'<path d="{telhado}" fill="{cor}"/><path d="{telhado}" fill="#7A5AFD" opacity="0.10"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h + 4}" fill="{cor}"/>')
    for k, xx in enumerate(range(x + 22, x + w - 40, 58)):
        acesa = (k + x // 10) % 3 != 1
        s += (f'<rect x="{xx}" y="{y + 30}" width="34" height="38" rx="6" fill="{JANELA if acesa else "#FFFFFF"}" '
              f'opacity="{0.95 if acesa else 0.5}"/>')
    s += f'<rect x="{x + w // 2 - 20}" y="{base - 64}" width="40" height="64" rx="7" fill="#FFFFFF" opacity="0.45"/>'
    return s


def _estrela(x, y, r, cor="#FFFFFF", op=0.9):
    return (f'<path d="M {x} {y - r} Q {x} {y} {x + r} {y} Q {x} {y} {x} {y + r} Q {x} {y} {x - r} {y} '
            f'Q {x} {y} {x} {y - r} Z" fill="{cor}" opacity="{op}"/>')


def _estouro(cx, cy, r, cor, n=12, op=0.5):
    """Um fogo estourando ao longe: os raios e as bolinhas."""
    s = ""
    for k in range(n):
        a = 2 * math.pi * k / n
        x0, y0 = cx + 0.32 * r * math.cos(a), cy + 0.32 * r * math.sin(a)
        x1, y1 = cx + 0.78 * r * math.cos(a), cy + 0.78 * r * math.sin(a)
        s += (f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" stroke="{cor}" stroke-width="6" '
              'stroke-linecap="round"/>'
              f'<circle cx="{cx + r * math.cos(a):.1f}" cy="{cy + r * math.sin(a):.1f}" r="6" fill="{cor}"/>')
    return f'<g opacity="{op}">{s}</g>'


ESTRELAS = ((90, 140, 12), (300, 90, 10), (520, 170, 12), (770, 110, 10), (990, 200, 12), (150, 560, 14),
            (420, 600, 10), (640, 575, 12), (60, 800, 12), (1030, 760, 14), (860, 700, 9), (300, 720, 9))
_r = 60
_lua = (f'M {LUA[0]} {LUA[1] - _r} A {_r} {_r} 0 1 0 {LUA[0]} {LUA[1] + _r} '
        f'A {0.55 * _r:.0f} {_r} 0 0 1 {LUA[0]} {LUA[1] - _r} Z')
_casas = "".join(_casa(x, w, h, CASAS[k % 4]) for k, (x, w, h) in enumerate(
    ((-30, 170, 150), (152, 150, 190), (318, 196, 140), (530, 160, 176), (706, 186, 150), (906, 210, 186))))
_tufos = "".join(f'<path d="M {x} {y} l 8 -22 l 7 18 l 8 -26 l 7 26" fill="none" stroke="{GRAMA_ESC}" '
                 'stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                 for x, y in ((60, 1170), (330, 1140), (610, 1180), (900, 1150), (150, 1420), (480, 1460),
                              (760, 1400), (1000, 1480)))
FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="url(#ceu)"/>'
    + "".join(_estrela(x, y, r) for x, y, r in ESTRELAS)
    + f'<circle cx="{LUA[0] - 18}" cy="{LUA[1]}" r="92" fill="#FFF6D6" opacity="0.45"/>'
    f'<path d="{_lua}" fill="#FFF3B8" stroke="#F2C64B" stroke-width="6" stroke-linejoin="round"/>'
    + _estouro(165, 690, 80, "#FF8FBF") + _estouro(735, 620, 62, "#B49CFF")
    + _casas
    + f'<rect x="0" y="1066" width="1080" height="854" fill="{GRAMA}"/>'
    f'<path d="M 0 1066 L 1080 1066" stroke="{OUT}" stroke-width="5" opacity="0.35"/>' + _tufos,
    f'<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CEU0}"/>'
    f'<stop offset="0.56" stop-color="{CEU1}"/></linearGradient>')


def brilhar(q, u, pontos):
    """As estrelinhas piscando em volta dos fogos ao longe: pontos = [(x, y, fase)]."""
    for x, y, fase in pontos:
        f = 0.5 + 0.5 * math.sin(u * 3.2 + fase * 6.28)
        _colar(q, BRILHO, x, y, escala=0.32 + 0.22 * f, alfa=0.35 + 0.6 * f, rot=u * 40)


# ---------------------------------------------------------------- o rojão (inteiro e em corte)
RW, RH = 270, 420          # tamanho da peça; o centro (135, 210) é o ponto de colar
PAVIO_PONTA = (252, 396)   # a ponta queimada do pavio, nas medidas da peça
PAVIO_PE = (186, 358)      # onde o pavio entra no tubo
_PAVIO_DENTRO = (((150, 338), (150, 300), (112, 300), (116, 262)),
                 ((116, 262), (120, 232), (108, 220), (112, 198)))


def _rojao(corte=False):
    listras = "".join(f'<path d="M 20 {y} L 214 {y - 72} L 214 {y - 36} L 20 {y + 36} Z" fill="#FFFFFF" '
                      'opacity="0.92"/>' for y in range(70, 560, 100))
    s = ('<ellipse cx="124" cy="394" rx="106" ry="15" fill="#1E1B2E" opacity="0.16"/>'
         f'<path d="M 184 360 C 214 360 234 376 {PAVIO_PONTA[0]} {PAVIO_PONTA[1]}" fill="none" stroke="{OUT}" '
         'stroke-width="17" stroke-linecap="round"/>'
         f'<path d="M 184 360 C 214 360 234 376 {PAVIO_PONTA[0]} {PAVIO_PONTA[1]}" fill="none" stroke="{PAVIO}" '
         'stroke-width="9" stroke-linecap="round"/>'
         f'<path d="M 232 377 C 240 382 246 388 {PAVIO_PONTA[0]} {PAVIO_PONTA[1]}" fill="none" stroke="#2B2730" '
         'stroke-width="10" stroke-linecap="round"/>'
         f'<circle cx="{PAVIO_PONTA[0]}" cy="{PAVIO_PONTA[1]}" r="8" fill="#8E8A94" stroke="{OUT}" stroke-width="4"/>'
         f'<rect x="49" y="67" width="150" height="320" rx="16" fill="{OUT}"/>'
         f'<rect x="40" y="60" width="150" height="320" rx="16" fill="{TUBO}"/>'
         f'<g clip-path="url(#tubo)">{listras}'
         '<rect x="40" y="200" width="150" height="58" fill="#FFFFFF"/>'
         '<rect x="40" y="60" width="26" height="320" fill="#FFFFFF" opacity="0.22"/>'
         '<rect x="160" y="60" width="30" height="320" fill="#000000" opacity="0.12"/></g>')
    # a estrela no meio da faixa branca (enfeite, sem marca)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 22 if k % 2 == 0 else 9
        pts.append(f"{115 + r * math.cos(a):.1f} {229 + r * math.sin(a):.1f}")
    s += f'<path d="M {" L ".join(pts)} Z" fill="{TAMPA}" stroke="{OUT}" stroke-width="4" stroke-linejoin="round"/>'
    if corte:
        # a janela do corte: a pólvora em cima e o pavio de dentro subindo até ela
        s += f'<rect x="64" y="92" width="102" height="250" rx="14" fill="#FFF6EC" stroke="{OUT}" stroke-width="5"/>'
        rnd = random.Random(7)
        for _ in range(46):
            x, y = rnd.uniform(74, 156), rnd.uniform(102, 190)
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(4, 8):.1f}" fill="{rnd.choice(("#4A5263", "#5E6B82", "#3B4150"))}"/>'
        a, b = _PAVIO_DENTRO
        d = (f"M {a[0][0]} {a[0][1]} C {a[1][0]} {a[1][1]} {a[2][0]} {a[2][1]} {a[3][0]} {a[3][1]} "
             f"C {b[1][0]} {b[1][1]} {b[2][0]} {b[2][1]} {b[3][0]} {b[3][1]}")
        s += (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="12" stroke-linecap="round"/>'
              f'<path d="{d}" fill="none" stroke="{PAVIO}" stroke-width="6" stroke-linecap="round"/>')
    s += (f'<rect x="40" y="60" width="150" height="320" rx="16" fill="none" stroke="{OUT}" stroke-width="7"/>'
          f'<rect x="30" y="40" width="170" height="40" rx="12" fill="{TAMPA}" stroke="{OUT}" stroke-width="7"/>'
          '<rect x="44" y="48" width="70" height="9" rx="4" fill="#FFFFFF" opacity="0.6"/>'
          f'<rect x="32" y="352" width="166" height="34" rx="10" fill="{TUBO_ESC}" stroke="{OUT}" stroke-width="7"/>')
    return png(svg(RW, RH, s, '<clipPath id="tubo"><rect x="40" y="60" width="150" height="320" rx="16"/></clipPath>'))


ROJAO, ROJAO_CORTE = _rojao(), _rojao(corte=True)
BRASA = png(svg(140, 140, '<circle cx="70" cy="70" r="68" fill="url(#g)"/>'
                          '<circle cx="70" cy="70" r="13" fill="#FFF6C8" stroke="#FF8A1F" stroke-width="5"/>',
                '<radialGradient id="g"><stop offset="0" stop-color="#FFB13B" stop-opacity="0.95"/>'
                '<stop offset="0.45" stop-color="#FF7A1F" stop-opacity="0.5"/>'
                '<stop offset="1" stop-color="#FF5A1F" stop-opacity="0"/></radialGradient>'))


def _no_rojao(cx, cy, escala, ponto):
    """Um ponto da peça do rojão (nas medidas dela) na tela."""
    return cx + (ponto[0] - RW / 2) * escala, cy + (ponto[1] - RH / 2) * escala


def _no_pavio(f):
    """O ponto do pavio de dentro: f = 0 no pé, f = 1 na pólvora."""
    seg = _PAVIO_DENTRO[0] if f < 0.5 else _PAVIO_DENTRO[1]
    s = clamp(f * 2 if f < 0.5 else (f - 0.5) * 2)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    m = 1 - s
    return (m ** 3 * x0 + 3 * m * m * s * x1 + 3 * m * s * s * x2 + s ** 3 * x3,
            m ** 3 * y0 + 3 * m * m * s * y1 + 3 * m * s * s * y2 + s ** 3 * y3)


def fumaca(q, u, x, y, alfa=1.0, escala=0.34):
    """A fumacinha subindo da ponta do pavio."""
    for fase in (0.0, 0.5):
        f = (u * 0.45 + fase) % 1.0
        _colar(q, FUMACA, x + 26 * f + 8 * math.sin(u * 2 + fase * 5), y - 170 * f,
               escala=escala * (0.7 + 0.7 * f), alfa=alfa * 0.8 * math.sin(math.pi * f))


ISQUEIRO = png(svg(130, 262,
                   '<path d="M 65 64 C 38 40 50 20 65 6 C 80 20 92 40 65 64 Z" fill="#FFB531" stroke="#F07F1A" '
                   'stroke-width="5"/>'
                   '<path d="M 65 58 C 54 46 58 34 65 26 C 72 34 76 46 65 58 Z" fill="#FFE58A"/>'
                   f'<rect x="28" y="98" width="90" height="156" rx="18" fill="{OUT}"/>'
                   f'<rect x="20" y="90" width="90" height="156" rx="18" fill="{AZUL}" stroke="{OUT}" stroke-width="7"/>'
                   '<rect x="32" y="102" width="16" height="128" rx="8" fill="#FFFFFF" opacity="0.3"/>'
                   f'<rect x="26" y="60" width="78" height="38" rx="8" fill="#C9D1DC" stroke="{OUT}" stroke-width="6"/>'
                   + "".join(f'<circle cx="{x}" cy="79" r="4" fill="{OUT}"/>' for x in (40, 54, 68))
                   + f'<circle cx="92" cy="66" r="15" fill="#8C96A8" stroke="{OUT}" stroke-width="5"/>'))


# ---------------------------------------------------------------- gancho (a capa)
RJ_G, RJ_G_E = (540, 885), 1.2
ISQ_G = (885, 990)


def gancho(q, t, c):
    u = _u(t)
    tcu, test = T("cuidado"), T("estourou")
    sai = S[1]
    brilhar(q, u, ((165, 690, 0.0), (735, 620, 0.4), (240, 610, 0.7), (810, 700, 0.2)))
    # o rojão: dá um tranco no "estourou" (nada acontece) e treme no "cuidado"
    treme = 7 * math.sin(t * 40) * janela(t, tcu - 0.05, tcu + 0.7, 0.05, 0.3)
    pulo = -14 * math.sin(math.pi * clamp((t - test) / 0.35)) if test <= t < sai else 0
    x, y = RJ_G[0] + treme, RJ_G[1] + pulo
    colar(q, ROJAO, x, y, escala=RJ_G_E)
    # a fumacinha saindo da ponta queimada do pavio
    px, py = _no_rojao(x, y, RJ_G_E, PAVIO_PONTA)
    fumaca(q, u, px + 4, py - 30)
    # no "cuidado", a brasa acende no pé do pavio
    b = janela(t, tcu - 0.05, sai, 0.3, 0.25)
    if b > 0.01:
        bx, by = _no_rojao(x, y, RJ_G_E, PAVIO_PE)
        _colar(q, BRASA, bx, by, escala=1.0 + 0.12 * math.sin(u * 9), alfa=b)
    # o isqueiro chegando perto do pavio; no "cuidado", recua
    chega = ease_in_out(clamp(u / max(tcu, 0.5)))
    recua = janela(t, tcu - 0.05, sai, 0.35, 0.25)
    ix = ISQ_G[0] - 55 * chega + 120 * recua
    iy = ISQ_G[1] + 8 * math.sin(u * 2.6) - 30 * recua
    # no fim, o ícone de compartilhar entra no lugar do isqueiro (que volta na emenda do loop)
    cta = clamp((t - S["fim"] - 0.15) / 0.3) if t >= S["fim"] else 0.0
    _colar(q, ISQUEIRO, ix, iy, escala=0.9, rot=12 + 4 * math.sin(u * 2.1), alfa=(1 - 0.55 * recua) * (1 - cta))
    # a interrogação
    _colar(q, PERGUNTA, 385, 735 + 9 * math.sin(u * 3), escala=1.35, rot=-8)


# ---------------------------------------------------------------- 1. o pavio: ainda pode explodir
RJ_1, RJ_1_E = (560, 880), 1.15
CAPACETE = png(svg(240, 190,
                   f'<path d="M 34 134 C 30 46 208 46 204 134 Z" fill="{OUT}" transform="translate(7 7)"/>'
                   f'<path d="M 34 134 C 30 46 208 46 204 134 Z" fill="{VERMELHO}" stroke="{OUT}" stroke-width="7" '
                   'stroke-linejoin="round"/>'
                   '<path d="M 119 52 L 119 132" stroke="#C9372F" stroke-width="14" stroke-linecap="round"/>'
                   '<path d="M 70 70 C 82 58 98 54 110 54" fill="none" stroke="#FFFFFF" stroke-width="9" '
                   'stroke-linecap="round" opacity="0.5"/>'
                   f'<path d="M 10 130 Q 119 168 228 130 L 222 152 Q 119 190 16 152 Z" fill="#C9372F" stroke="{OUT}" '
                   'stroke-width="7" stroke-linejoin="round"/>'
                   f'<path d="M 119 84 L 146 96 L 140 126 L 119 140 L 98 126 L 92 96 Z" fill="{TAMPA}" stroke="{OUT}" '
                   'stroke-width="6" stroke-linejoin="round"/>'))
AVISO = png(svg(190, 170,
                f'<path d="M 101 22 L 180 156 L 22 156 Z" fill="{OUT}" stroke="{OUT}" stroke-width="16" '
                'stroke-linejoin="round" transform="translate(6 6)"/>'
                f'<path d="M 95 16 L 174 150 L 16 150 Z" fill="{AMARELO}" stroke="{OUT}" stroke-width="10" '
                'stroke-linejoin="round"/>'
                f'<rect x="86" y="58" width="18" height="56" rx="9" fill="{OUT}"/>'
                f'<circle cx="95" cy="132" r="11" fill="{OUT}"/>'))
TAG_BOMBEIROS = _etiqueta("BOMBEIROS", 36, VERMELHO)
TAG_APAGADO = _etiqueta("PARECE APAGADO", 34, CINZA)
TAG_REACENDE = _etiqueta("REACENDE SOZINHO!", 34, LARANJA)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tbo, tex, tpa, tap = c.t("bombeiros"), c.t("explodir"), c.t("parece"), c.t("apagou")
    tfo, tso = c.t("fogo"), c.t("sozinho")
    u = t
    brilhar(q, u, ((165, 690, 0.0), (735, 620, 0.4)))
    # o capacete dos bombeiros e o nome
    e = pop(t, tbo - 0.1, 0.32, 2.0)
    _colar(q, CAPACETE, 200, 690, escala=0.95 * e, rot=tremida(t, tbo) * 0.6)
    _colar(q, TAG_BOMBEIROS, 200, 808, escala=pop(t, tbo + 0.15, 0.3, 2.0))
    # o rojão: treme no "explodir"; no "fogo", vira o corte com a brasa subindo pelo pavio de dentro
    treme = 6 * math.sin(t * 42) * janela(t, tex - 0.05, tex + 0.8, 0.05, 0.3)
    x, y = RJ_1[0] + treme, RJ_1[1]
    k = clamp((t - tfo + 0.1) / 0.35)
    colar(q, ROJAO if k <= 0 else misturar(ROJAO, ROJAO_CORTE, k), x, y, escala=RJ_1_E)
    px, py = _no_rojao(x, y, RJ_1_E, PAVIO_PONTA)
    fumaca(q, u, px + 4, py - 30, alfa=1 - k)
    if k > 0:
        f = 0.85 * ease_in_out(clamp((t - tfo) / max(tso + 1.2 - tfo, 0.8)))
        bx, by = _no_rojao(x, y, RJ_1_E, _no_pavio(f))
        _colar(q, BRASA, bx, by, escala=0.8 + 0.1 * math.sin(u * 10), alfa=k)
    # o aviso de perigo
    a = pop(t, tex - 0.1, 0.32, 2.4)
    _colar(q, AVISO, 880, 750, escala=0.9 * a, rot=tremida(t, tex))
    # "parece apagado" (o pavio queimado) e "reacende sozinho" (a brasa)
    _colar(q, TAG_APAGADO, 820, 1140, escala=pop(t, tap - 0.1, 0.3, 2.0))
    _colar(q, TAG_REACENDE, 270, 1010, escala=pop(t, tso - 0.15, 0.3, 2.2))


# ---------------------------------------------------------------- 2. o erro: chegar perto
RJ_2, RJ_2_E = (845, 930), 0.95
OLHO = png(svg(200, 130,
               f'<path d="M 12 68 Q 100 -8 188 68 Q 100 144 12 68 Z" fill="{OUT}" transform="translate(6 6)"/>'
               f'<path d="M 12 66 Q 100 -10 188 66 Q 100 142 12 66 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" '
               'stroke-linejoin="round"/>'
               f'<circle cx="100" cy="66" r="34" fill="{AZUL}" stroke="{OUT}" stroke-width="6"/>'
               f'<circle cx="100" cy="66" r="15" fill="{OUT}"/>'
               '<circle cx="111" cy="55" r="7" fill="#FFFFFF"/>'
               + "".join(f'<path d="M {x0} {y0} L {x1} {y1}" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
                         for x0, y0, x1, y1 in ((52, 34, 40, 14), (100, 18, 100, 0), (148, 34, 160, 14)))))


def _mao():
    """A mão aberta, desenhada como uma peça só (o contorno por fora, sem linhas por dentro)."""
    partes = ('<rect x="38" y="80" width="104" height="96" rx="34"/>'
              '<rect x="40" y="26" width="24" height="86" rx="12"/>'
              '<rect x="66" y="10" width="24" height="96" rx="12"/>'
              '<rect x="92" y="16" width="24" height="92" rx="12"/>'
              '<rect x="118" y="36" width="22" height="78" rx="11"/>'
              '<rect x="4" y="96" width="70" height="26" rx="13" transform="rotate(-38 40 109)"/>')
    return png(svg(170, 196,
                   f'<g fill="{OUT}" stroke="{OUT}" stroke-width="16" stroke-linejoin="round" '
                   f'transform="translate(5 5)">{partes}</g>'
                   f'<g fill="{OUT}" stroke="{OUT}" stroke-width="14" stroke-linejoin="round">{partes}</g>'
                   f'<g fill="{PELE}">{partes}</g>'
                   f'<path d="M 66 140 Q 92 156 122 140" fill="none" stroke="{PELE_ESC}" stroke-width="6" '
                   'stroke-linecap="round"/>'))


MAO = _mao()
PEGADA = png(svg(96, 150,
                 '<path d="M 46 40 C 70 38 80 62 74 92 C 70 112 66 140 46 144 C 26 146 22 124 26 104 '
                 'C 30 84 22 44 46 40 Z" fill="#5E9C4E"/>'
                 + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.2:.1f}" fill="#5E9C4E"/>'
                           for x, y, r in ((30, 26, 11), (50, 16, 8), (66, 18, 7), (79, 26, 6), (88, 38, 5)))))
PEGADA_D = PEGADA.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
TAG_MAOS, TAG_ROSTO = _etiqueta("MÃOS", 36, VERMELHO), _etiqueta("ROSTO", 36, VERMELHO)
ACOES = ((200, 700), (410, 700), (615, 700))   # olhar, pegar, acender
PEGADAS = ((110, 1128), (215, 1098), (320, 1128), (425, 1098), (530, 1128))
CLARAO = png(svg(700, 700, '<circle cx="350" cy="350" r="348" fill="url(#c)"/>',
                 '<radialGradient id="c"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/>'
                 '<stop offset="0.4" stop-color="#FFF4C2" stop-opacity="0.6"/>'
                 '<stop offset="1" stop-color="#FFF4C2" stop-opacity="0"/></radialGradient>'))


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tch, tol, tpe, tac = c.t("chegar"), c.t("olhar"), c.t("pegar"), c.t("acender")
    tes, tma, tro = c.t("estoura"), c.t("mãos"), c.t("rosto")
    u = t
    # as pegadas chegando perto do rojão
    for i, (x, y) in enumerate(PEGADAS):
        ti = tch - 0.1 + 0.16 * i
        _colar(q, PEGADA if i % 2 else PEGADA_D, x, y, escala=0.7 * pop(t, ti, 0.22, 1.6), rot=-90, alfa=0.6)
    # o rojão com a brasa escondida; no "estoura", o BUM toma o lugar dele
    some = clamp((t - tes) / 0.12)
    if some < 1:
        colar(q, ROJAO, RJ_2[0], RJ_2[1], escala=RJ_2_E, alfa=1 - some)
        bx, by = _no_rojao(*RJ_2, RJ_2_E, PAVIO_PE)
        _colar(q, BRASA, bx, by, escala=0.7 + 0.12 * math.sin(u * 9), alfa=(0.55 + 0.35 * math.sin(u * 5)) * (1 - some))
    if t >= tes - 0.05:
        cl = janela(t, tes - 0.05, tes + 0.3, 0.04, 0.3)
        _colar(q, CLARAO, RJ_2[0], RJ_2[1] - 60, escala=1.1, alfa=cl)
        b = pop(t, tes - 0.05, 0.28, 2.6)
        _colar(q, BUM, RJ_2[0], RJ_2[1] - 60, escala=1.25 * b, rot=tremida(t, tes) * 1.5)
        for k, (dx, dy) in enumerate(((-170, -150), (150, -190), (-130, 90), (170, 60))):
            f = clamp((t - tes) / 0.6)
            _colar(q, BRILHO, RJ_2[0] + dx * (0.5 + f), RJ_2[1] - 60 + dy * (0.5 + f), escala=0.7 * (1 - f) + 0.2,
                   alfa=1 - f, rot=f * 90)
    # olhar, pegar e acender, cada um na sua palavra; no "estoura", um X em cada
    for i, ((x, y), (img, ti, esc_)) in enumerate(zip(ACOES, ((OLHO, tol, 0.85), (MAO, tpe, 0.75), (ISQUEIRO, tac, 0.62)))):
        e = pop(t, ti - 0.1, 0.3, 2.0)
        _colar(q, img, x, y + 6 * math.sin(u * 2.4 + i), escala=esc_ * e)
        _colar(q, XIS, x + 58, y - 52, escala=0.62 * pop(t, tes + 0.12 + 0.12 * i, 0.26, 2.2))
    # mãos e rosto
    _colar(q, TAG_ROSTO, ACOES[0][0], 836, escala=pop(t, tro - 0.12, 0.3, 2.0))
    _colar(q, TAG_MAOS, ACOES[1][0], 836, escala=pop(t, tma - 0.12, 0.3, 2.0))


# ---------------------------------------------------------------- 3. a espera: 20 minutos, de longe
CRONO = (400, 810)
CRONO_R = 132
CRONOMETRO = png(svg(340, 380,
                     f'<rect x="146" y="14" width="48" height="40" rx="10" fill="#C9D1DC" stroke="{OUT}" stroke-width="7"/>'
                     f'<rect x="248" y="58" width="40" height="30" rx="9" fill="#C9D1DC" stroke="{OUT}" stroke-width="7" '
                     'transform="rotate(40 268 73)"/>'
                     f'<circle cx="178" cy="218" r="150" fill="{OUT}"/>'
                     f'<circle cx="170" cy="210" r="150" fill="#FFFFFF" stroke="{OUT}" stroke-width="10"/>'
                     + "".join(f'<path d="M {170 + 128 * math.cos(a):.1f} {210 + 128 * math.sin(a):.1f} L '
                               f'{170 + (110 if k % 3 == 0 else 118) * math.cos(a):.1f} '
                               f'{210 + (110 if k % 3 == 0 else 118) * math.sin(a):.1f}" stroke="{OUT}" '
                               f'stroke-width="{7 if k % 3 == 0 else 4}" stroke-linecap="round"/>'
                               for k, a in enumerate(2 * math.pi * i / 12 - math.pi / 2 for i in range(12)))))
ESCUDO = png(svg(170, 196,
                 f'<path d="M 91 14 L 162 40 Q 160 140 91 188 Q 22 140 20 40 Z" fill="{OUT}" transform="translate(6 6)"/>'
                 f'<path d="M 85 8 L 156 34 Q 154 134 85 182 Q 16 134 14 34 Z" fill="{AZUL}" stroke="{OUT}" '
                 'stroke-width="7" stroke-linejoin="round"/>'
                 '<path d="M 52 96 L 78 122 L 124 70" fill="none" stroke="#FFFFFF" stroke-width="16" '
                 'stroke-linecap="round" stroke-linejoin="round"/>'))
ZONA = png(svg(330, 330, f'<circle cx="165" cy="165" r="150" fill="{VERMELHO}" opacity="0.12"/>'
                         f'<circle cx="165" cy="165" r="150" fill="none" stroke="{VERMELHO}" stroke-width="9" '
                         'stroke-dasharray="26 18" stroke-linecap="round"/>'))
SETA_LONGE = png(svg(250, 70, f'<path d="M 30 35 L 220 35" stroke="{OUT}" stroke-width="16" stroke-linecap="round"/>'
                              f'<path d="M 30 35 L 220 35" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round"/>'
                              f'<path d="M 10 35 L 44 12 L 44 58 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="6" '
                              'stroke-linejoin="round"/>'
                              f'<path d="M 240 35 L 206 12 L 206 58 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="6" '
                              'stroke-linejoin="round"/>'))
TAG_EUA, TAG_MENOS = _etiqueta("EUA", 36, AZUL), _etiqueta("PELO MENOS", 32, AZUL)
TAG_LONGE = _etiqueta("LONGE!", 36, AZUL)
TXT_20 = _texto("20 MIN", 64, AZUL)
RJ_3, RJ_3_E = (900, 990), 0.5


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tag, tam, tes, tme, tmi, tlo = c.t("agência"), c.t("americana"), c.t("esperar"), c.t("menos"), c.t("minutos"), c.t("longe")
    u = t
    # o escudo da agência dos EUA
    _colar(q, ESCUDO, 140, 690, escala=0.8 * pop(t, tag - 0.1, 0.3, 2.0))
    _colar(q, TAG_EUA, 140, 800, escala=pop(t, tam - 0.1, 0.3, 2.0))
    # o rojão pequeno, longe, dentro do círculo do perigo
    e = pop(t, c.ini + 0.25, 0.3, 1.8)
    _colar(q, ZONA, RJ_3[0], RJ_3[1] - 40, escala=0.82 * e * (1 + 0.04 * math.sin(u * 4)))
    _colar(q, ROJAO, RJ_3[0], RJ_3[1], escala=RJ_3_E * e)
    if e > 0.5:
        bx, by = _no_rojao(*RJ_3, RJ_3_E, PAVIO_PE)
        _colar(q, BRASA, bx, by, escala=0.45 + 0.08 * math.sin(u * 9), alfa=0.5 + 0.3 * math.sin(u * 5))
    # o cronômetro: entra no "esperar" e enche até os 20 minutos
    a = pop(t, tes - 0.12, 0.32, 1.8)
    if a > 0.01:
        cx, cy = CRONO
        _colar(q, CRONOMETRO, cx, cy, escala=a)
        if a > 0.98:
            f = ease_in_out(clamp((t - tes) / max(tmi + 0.3 - tes, 0.8)))
            fx, fy = cx, cy + 20   # o centro do mostrador
            with sobre(q) as d:
                if f > 0.003:
                    d.pieslice([fx - CRONO_R + 22, fy - CRONO_R + 22, fx + CRONO_R - 22, fy + CRONO_R - 22],
                               -90, -90 + 360 * f, fill=rgb(AZUL) + (110,))
                ang = math.radians(-90 + 360 * f)
                d.line([fx, fy, fx + 96 * math.cos(ang), fy + 96 * math.sin(ang)], fill=OUTC + (255,), width=12)
                d.ellipse([fx - 15, fy - 15, fx + 15, fy + 15], fill=OUTC + (255,))
            _colar(q, TXT_20, fx, fy + 62, escala=pop(t, tmi - 0.1, 0.3, 2.0))
    _colar(q, TAG_MENOS, CRONO[0], 598, escala=pop(t, tme - 0.15, 0.3, 2.0))
    # a seta do "longe", entre o cronômetro e o perigo
    s = pop(t, tlo - 0.12, 0.3, 2.0)
    _colar(q, SETA_LONGE, 655, 1032, escala=0.8 * s)
    _colar(q, TAG_LONGE, 655, 966, escala=s)


# ---------------------------------------------------------------- 4. o certo: água e balde
RJ_4, RJ_4_E = (420, 940), 0.9
BALDE_P = (690, 690)
BALDE_C = (790, 1000)
LIXO_P = (175, 990)


def _balde(cheio=False, so_frente=False):
    """O balde azul. cheio: com a água em cima; so_frente: só a parte da frente (para o rojão entrar)."""
    s = ""
    if not so_frente:
        s += (f'<path d="M 30 70 L 56 236 Q 130 256 204 236 L 230 70 Z" fill="{OUT}" transform="translate(7 7)"/>'
              f'<path d="M 46 52 Q 130 -24 214 52" fill="none" stroke="{OUT}" stroke-width="16" stroke-linecap="round"/>'
              f'<path d="M 46 52 Q 130 -24 214 52" fill="none" stroke="#C9D1DC" stroke-width="8" stroke-linecap="round"/>'
              f'<ellipse cx="130" cy="70" rx="100" ry="24" fill="#2B6FB8" stroke="{OUT}" stroke-width="7"/>')
        if cheio:
            s += f'<ellipse cx="130" cy="74" rx="88" ry="18" fill="{AGUA}"/>'
    corpo = "M 30 70 L 56 236 Q 130 256 204 236 L 230 70 Q 130 96 30 70 Z"
    s += (f'<path d="{corpo}" fill="#4DA3F0" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
          '<path d="M 58 96 L 76 222" stroke="#FFFFFF" stroke-width="12" stroke-linecap="round" opacity="0.35"/>'
          f'<path d="M 44 150 Q 130 172 216 150" fill="none" stroke="{OUT}" stroke-width="5" opacity="0.35"/>')
    return png(svg(260, 270, s))


BALDE, BALDE_CHEIO, BALDE_FRENTE = _balde(), _balde(cheio=True), _balde(cheio=True, so_frente=True)
GOTA = png(svg(40, 56, f'<path d="M 20 4 C 30 22 36 30 36 38 A 16 16 0 0 1 4 38 C 4 30 10 22 20 4 Z" fill="{AGUA}" '
                       f'stroke="{AGUA_ESC}" stroke-width="4"/>'))
BOLHA = png(svg(30, 30, f'<circle cx="15" cy="15" r="10" fill="#FFFFFF" opacity="0.7" stroke="{AGUA_ESC}" stroke-width="3"/>'))
LIXEIRA = png(svg(200, 240,
                  f'<path d="M 34 70 L 50 228 L 160 228 L 176 70 Z" fill="{OUT}" transform="translate(7 7)"/>'
                  f'<path d="M 34 70 L 50 228 L 160 228 L 176 70 Z" fill="{CINZA}" stroke="{OUT}" stroke-width="7" '
                  'stroke-linejoin="round"/>'
                  + "".join(f'<path d="M {x} 96 L {x + (x - 105) * 0.08:.0f} 206" stroke="#FFFFFF" stroke-width="8" '
                            'stroke-linecap="round" opacity="0.45"/>' for x in (75, 105, 135))
                  + f'<rect x="20" y="46" width="170" height="28" rx="10" fill="#7C889E" stroke="{OUT}" stroke-width="7"/>'
                  f'<rect x="80" y="24" width="50" height="26" rx="8" fill="#7C889E" stroke="{OUT}" stroke-width="7"/>'))


def passo_4(q, t, c):
    q.alpha_composite(VEU)
    ten, tag_, tmg, tba, tjo, tfo = c.t("encharca"), c.t("água"), c.t("mergulha"), c.t("balde"), c.t("jogar"), c.t("fora")
    t_enq = c.t("você") - 0.3
    u = t
    v = 1 - clamp((t - t_enq) / 0.3)   # tudo sai quando entra a enquete
    if v > 0.01:
        cena = Image.new("RGBA", q.size, (0, 0, 0, 0))
        # o balde derramando água no rojão, do "encharca" até o "mergulha"
        bp = pop(t, ten - 0.2, 0.3, 1.8) * (1 - clamp((t - tmg) / 0.3))
        inclina = ease_in_out(clamp((t - ten) / 0.4))
        if bp > 0.01:
            _colar(cena, BALDE, *BALDE_P, escala=0.75 * bp, rot=12 + 58 * inclina)
            if inclina > 0.5:
                for i in range(9):
                    f = (u * 1.6 + i / 9) % 1.0
                    gx = BALDE_P[0] - 65 - 190 * f + 10 * math.sin(i * 1.7)
                    gy = BALDE_P[1] + 10 + 40 * f + 120 * f * f
                    _colar(cena, GOTA, gx, gy, escala=0.8, alfa=bp * clamp((inclina - 0.5) * 3) * (1 - 0.6 * f))
        # o rojão vai para o balde cheio no "mergulha"
        m = ease_in_out(clamp((t - tmg) / 0.7))
        rx = lerp(RJ_4[0], BALDE_C[0], m)
        ry = lerp(RJ_4[1], BALDE_C[1] - 70, m) - 160 * math.sin(math.pi * m)
        re = lerp(RJ_4_E, 0.62, m)
        bc = pop(t, tmg - 0.25, 0.3, 1.8)
        if bc > 0.01:
            _colar(cena, BALDE_CHEIO, BALDE_C[0], BALDE_C[1], escala=0.9 * bc)
        colar(cena, ROJAO, rx, ry, escala=re, rot=-25 * math.sin(math.pi * m))
        # a brasa apaga com a água, e sobe o vapor
        apaga = clamp((t - tag_) / 0.5)
        if apaga < 1:
            bx, by = _no_rojao(rx, ry, re, PAVIO_PE)
            _colar(cena, BRASA, bx, by, escala=0.8 + 0.1 * math.sin(u * 9), alfa=1 - apaga)
        vap = janela(t, tag_ - 0.1, tmg + 0.2, 0.2, 0.4)
        if vap > 0.01:
            for fase in (0.0, 0.33, 0.66):
                f = (u * 0.7 + fase) % 1.0
                _colar(cena, FUMACA, RJ_4[0] - 40 + 80 * fase, RJ_4[1] - 120 - 160 * f, escala=0.45 + 0.3 * f,
                       alfa=vap * math.sin(math.pi * f) * 0.85)
        if bc > 0.01 and m > 0.6:
            _colar(cena, BALDE_FRENTE, BALDE_C[0], BALDE_C[1], escala=0.9 * bc)
            for i in range(5):
                f = (u * 0.8 + i / 5) % 1.0
                _colar(cena, BOLHA, BALDE_C[0] - 70 + 34 * i, BALDE_C[1] - 100 - 90 * f, escala=0.7 + 0.5 * f,
                       alfa=math.sin(math.pi * f) * clamp((m - 0.6) * 3))
        # só depois, o lixo
        _colar(cena, LIXEIRA, *LIXO_P, escala=0.82 * pop(t, tjo - 0.15, 0.3, 2.0))
        _colar(cena, CERTO, LIXO_P[0] + 70, LIXO_P[1] - 100, escala=0.9 * pop(t, tfo + 0.05, 0.28, 2.4))
        q.alpha_composite(cena if v > 0.99 else com_alfa(cena, v))
    # na enquete: o rojão pulando em cima do cartão
    e = pop(t, t_enq + 0.15, 0.35, 2.0)
    if e > 0.01:
        pulo = 16 * abs(math.sin((t - t_enq) * 4.2))
        _colar(q, ROJAO, 540, 606 - pulo, escala=0.34 * e, rot=6 * math.sin(t * 3))
        _colar(q, PERGUNTA, 640, 590 - pulo * 0.5, escala=0.8 * e, rot=10)


# ---------------------------------------------------------------- sons dos desenhos
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # gancho: o pavio chiando, o tranco sem estouro e o susto
    por(hiss(0.9, 0.016, 1500, 6000), 0.05)
    por(plop(0.05, 300, 120, 0.14), T("estourou"))
    por(crackle(0.6, 0.018), T("cuidado"))
    por(hiss(0.9, 0.016, 1500, 6000), S["fim"] + 0.1)
    # 1. o capacete, o aviso e a brasa subindo pelo pavio de dentro
    por(blip(500, 900, 0.08, 0.03), p1.t("bombeiros"))
    por(buzzer(0.18, 0.018), p1.t("explodir"))
    por(click(0.05), p1.t("apagou"))
    por(sizzle(1.4, 0.016), p1.t("fogo"))
    # 2. as pegadas, olhar, pegar, acender e o estouro
    for i in range(5):
        por(tick(0.035), p2.t("chegar") - 0.1 + 0.16 * i)
    por(blip(700, 1100, 0.07, 0.028), p2.t("olhar"))
    por(blip(600, 1000, 0.07, 0.028), p2.t("pegar"))
    por(click(0.05), p2.t("acender"))
    por(boom(0.045, 0.5), p2.t("estoura"))
    por(crackle(0.7, 0.02), p2.t("estoura") + 0.1)
    # 3. o escudo, o cronômetro andando e o longe
    por(ping(0.035), p3.t("agência"))
    por(whirr(1.2, 400, 900, 0.012), p3.t("esperar"))
    for i in range(6):
        por(tick(0.03), p3.t("esperar") + 0.25 * i)
    por(chime(0.04), p3.t("minutos"))
    por(whoomp(0.03), p3.t("longe"))
    # 4. a água, o vapor, o mergulho e o lixo
    por(water(1.2, 0.02), p4.t("encharca"))
    por(sizzle(0.8, 0.016), p4.t("água"))
    por(splash_snd(0.035, 0.6), p4.t("mergulha") + 0.5)
    por(blub(0.03), p4.t("balde"))
    por(thump(0.04, 70), p4.t("jogar"))
    por(ping(0.035), p4.t("fora") + 0.05)
