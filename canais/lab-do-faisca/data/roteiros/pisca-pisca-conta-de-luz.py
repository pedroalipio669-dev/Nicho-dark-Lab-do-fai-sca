"""Desenhos do vídeo "Pisca-pisca de Natal ligado a noite toda pesa na conta de luz?".

Cenário: a sala de noite, com a parede clara, a janela com o céu escuro e estrelas e o piso de madeira.
O gancho mostra a árvore com o pisca-pisca piscando e a conta de luz tremendo ao lado, com a pergunta
(o fim repete o gancho, para o loop). Passos: 1, o fio de LED piscando, os 5 watts e as moedas do mês;
2, as duas colunas da conta (LED e lâmpada comum, 5 vezes maior) e o calor da antiga; 3, o chuveiro com
dois banhos igual ao pisca de LED o mês inteiro; 4, o selo de segurança (certo) e o benjamim lotado
soltando faísca (errado).
"""

VERDE_C, VERMELHO_C, AZUL_C, CINZA_C = rgb(VERDE), rgb(VERMELHO), rgb(AZUL), rgb(CINZA)
CORES_LUZ = [rgb("#FF4D4D"), rgb("#FFD52E"), rgb("#3DDC84"), rgb("#4DA6FF"), rgb("#FF8AD8")]

# ---------------------------------------------------------------- fundo: a sala de noite
_estrelas = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="0.85"/>'
                    for x, y, r in ((640, 470, 4), (760, 420, 3), (880, 510, 5), (980, 450, 3), (700, 590, 3),
                                    (930, 640, 4), (820, 700, 3)))
_tabuas = "".join(f'<path d="M 0 {y} L 1080 {y}" stroke="#B98A5C" stroke-width="6"/>' for y in (1420, 1520, 1640, 1780))
FUNDO = tela_svg(
    '<rect width="1080" height="1920" fill="#F6EBDD"/>'
    + "".join(f'<rect x="{x}" y="0" width="40" height="1340" fill="#EFE0CC"/>' for x in range(0, 1080, 120))
    + '<rect x="560" y="360" width="480" height="420" rx="18" fill="url(#noite)"/>' + _estrelas
    + '<circle cx="960" cy="430" r="34" fill="#FFF3C4"/><circle cx="946" cy="420" r="34" fill="url(#noite)"/>'
    f'<rect x="560" y="360" width="480" height="420" rx="18" fill="none" stroke="{OUT}" stroke-width="12"/>'
    '<path d="M 800 360 L 800 780 M 560 570 L 1040 570" stroke="#FFFFFF" stroke-width="12"/>'
    f'<rect x="540" y="776" width="520" height="30" rx="10" fill="#FFFFFF" stroke="{OUT}" stroke-width="6"/>'
    '<rect x="0" y="1340" width="1080" height="580" fill="#D9A877"/>' + _tabuas
    + f'<rect x="0" y="1320" width="1080" height="34" fill="#FFFFFF" stroke="{OUT}" stroke-width="6"/>',
    '<linearGradient id="noite" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F2A5C"/>'
    '<stop offset="1" stop-color="#3D4F9A"/></linearGradient>')

# ---------------------------------------------------------------- peças
_arv = (f'<rect x="200" y="560" width="80" height="90" rx="8" fill="#8B5A2B" stroke="{OUT}" stroke-width="8"/>'
        + "".join(f'<path d="M 240 {y0} L {240 + w} {y1} Q 240 {y1 + 30} {240 - w} {y1} Z" fill="{OUT}" '
                  f'transform="translate(7 8)"/>'
                  f'<path d="M 240 {y0} L {240 + w} {y1} Q 240 {y1 + 30} {240 - w} {y1} Z" fill="#2FA84F" '
                  f'stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
                  for y0, y1, w in ((260, 580, 225), (150, 420, 180), (60, 270, 130)))
        + f'<path d="M 240 6 L 256 44 L 298 46 L 264 72 L 276 112 L 240 88 L 204 112 L 216 72 L 182 46 L 224 44 Z" '
          f'fill="#FFD52E" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>')
ARVORE = png(svg(480, 660, _arv))
# guirlandas de luzes na árvore (coordenadas da imagem; o centro da imagem é (240, 330))
GUIRLANDAS = [[(150, 210), (240, 240), (330, 205)], [(105, 360), (240, 400), (370, 350)],
              [(55, 520), (240, 570), (430, 510)]]

_conta = (f'<path d="M 16 20 L 300 20 L 300 380 L 270 360 L 240 380 L 210 360 L 180 380 L 150 360 L 120 380 L 90 360 '
          f'L 60 380 L 30 360 L 16 372 Z" fill="{OUT}" transform="translate(8 9)"/>'
          f'<path d="M 16 20 L 300 20 L 300 380 L 270 360 L 240 380 L 210 360 L 180 380 L 150 360 L 120 380 L 90 360 '
          f'L 60 380 L 30 360 L 16 372 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
          '<rect x="16" y="20" width="284" height="70" fill="#FFD52E"/>'
          f'<path d="M 16 90 L 300 90" stroke="{OUT}" stroke-width="6"/>'
          f'<path d="M 150 30 L 120 62 L 150 62 L 136 84 L 178 48 L 150 48 L 166 30 Z" fill="{OUT}"/>'
          + "".join(f'<rect x="40" y="{y}" width="{w}" height="16" rx="8" fill="#D5DCE6"/>'
                    for y, w in ((120, 220), (156, 170), (192, 200)))
          + f'<text x="158" y="300" font-family="Luckiest Guy" font-size="70" fill="{VERMELHO}" '
            f'text-anchor="middle" stroke="{OUT}" stroke-width="3">R$ ???</text>')
CONTA = png(svg(320, 400, _conta))

_moeda = (f'<ellipse cx="80" cy="44" rx="70" ry="30" fill="#D89B00" stroke="{OUT}" stroke-width="6"/>'
          f'<ellipse cx="80" cy="34" rx="70" ry="30" fill="#FFD52E" stroke="{OUT}" stroke-width="6"/>'
          f'<text x="80" y="47" font-family="Luckiest Guy" font-size="34" fill="#B07800" text-anchor="middle">R$</text>')
MOEDA = png(svg(160, 84, _moeda))

_chuv = (f'<rect x="150" y="0" width="30" height="110" fill="#AEB7C1" stroke="{OUT}" stroke-width="7"/>'
         f'<path d="M 40 150 Q 40 96 165 96 Q 290 96 290 150 L 280 172 L 50 172 Z" fill="{OUT}" transform="translate(7 8)"/>'
         f'<path d="M 40 150 Q 40 96 165 96 Q 290 96 290 150 L 280 172 L 50 172 Z" fill="#DDE3EA" stroke="{OUT}" '
         'stroke-width="8" stroke-linejoin="round"/>'
         + "".join(f'<circle cx="{x}" cy="160" r="6" fill="{OUT}"/>' for x in range(80, 260, 30))
         + '<path d="M 70 120 Q 110 104 160 104" stroke="#FFFFFF" stroke-width="8" fill="none"/>')
CHUVEIRO = png(svg(330, 190, _chuv))

_cal = (f'<rect x="16" y="22" width="220" height="206" rx="20" fill="{OUT}"/>'
        f'<rect x="8" y="12" width="220" height="206" rx="20" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
        f'<path d="M 8 74 L 8 32 Q 8 12 28 12 L 208 12 Q 228 12 228 32 L 228 74 Z" fill="{AZUL}" stroke="{OUT}" '
        'stroke-width="7" stroke-linejoin="round"/>'
        '<text x="118" y="60" font-family="Luckiest Guy" font-size="36" fill="#FFFFFF" text-anchor="middle">1 MÊS</text>'
        f'<text x="118" y="160" font-family="Luckiest Guy" font-size="80" fill="{OUT}" text-anchor="middle">30</text>'
        f'<text x="118" y="200" font-family="Luckiest Guy" font-size="30" fill="{CINZA}" text-anchor="middle">DIAS</text>')
CALENDARIO = png(svg(240, 236, _cal))

_escudo = (f'<path d="M 130 10 L 240 50 L 236 150 Q 226 240 130 290 Q 34 240 24 150 L 20 50 Z" fill="{OUT}" '
           'transform="translate(8 9)"/>'
           f'<path d="M 130 10 L 240 50 L 236 150 Q 226 240 130 290 Q 34 240 24 150 L 20 50 Z" fill="{VERDE}" '
           f'stroke="{OUT}" stroke-width="9" stroke-linejoin="round"/>'
           '<path d="M 130 34 L 218 66 L 214 150 Q 206 222 130 264 Z" fill="#FFFFFF" opacity="0.18"/>'
           f'<path d="M 72 150 L 116 196 L 196 100" fill="none" stroke="#FFFFFF" stroke-width="30" '
           'stroke-linecap="round" stroke-linejoin="round"/>')
ESCUDO = png(svg(270, 310, _escudo))             # selo de segurança genérico (sem logotipo de ninguém)

_caixa = (f'<rect x="20" y="30" width="300" height="230" rx="16" fill="{OUT}" transform="translate(8 9)"/>'
          f'<rect x="20" y="30" width="300" height="230" rx="16" fill="#E8F1FF" stroke="{OUT}" stroke-width="8"/>'
          f'<path d="M 20 30 L 60 0 L 360 0 L 320 30 Z" fill="#C9DAF2" stroke="{OUT}" stroke-width="7" '
          'stroke-linejoin="round"/>'
          f'<path d="M 320 30 L 360 0 L 360 228 L 320 260 Z" fill="#B3C8E6" stroke="{OUT}" stroke-width="7" '
          'stroke-linejoin="round"/>'
          + "".join(f'<circle cx="{x}" cy="150" r="22" fill="{c}" stroke="{OUT}" stroke-width="5"/>'
                    for x, c in ((90, "#FF4D4D"), (170, "#FFD52E"), (250, "#3DDC84"))))
CAIXA = png(svg(380, 280, _caixa))               # a caixa do pisca-pisca

_benj = (f'<rect x="60" y="80" width="200" height="140" rx="22" fill="{OUT}" transform="translate(8 9)"/>'
         f'<rect x="60" y="80" width="200" height="140" rx="22" fill="#FFFFFF" stroke="{OUT}" stroke-width="8"/>'
         + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#F2F2F2" stroke="{OUT}" '
                   f'stroke-width="7"/>'
                   for x, y, w, h in ((110, 0, 100, 90), (0, 100, 70, 100), (250, 100, 70, 100)))
         + f'<rect x="135" y="220" width="50" height="60" rx="8" fill="#DDE3EA" stroke="{OUT}" stroke-width="7"/>'
         + "".join(f'<path d="M {x} {y} L {x2} {y2}" stroke="{OUT}" stroke-width="10" stroke-linecap="round"/>'
                   for x, y, x2, y2 in ((160, 0, 160, -60), (0, 150, -60, 150), (320, 150, 380, 150))))
BENJAMIM = png(svg(400, 360, f'<g transform="translate(40 70)">{_benj}</g>'))
CERTO, XIS, BUM, PERGUNTA, TERMOMETRO = ICONE["certo"], ICONE["x"], ICONE["bum"], ICONE["pergunta"], ICONE["termometro"]


# ---------------------------------------------------------------- peças que se mexem
def _curva(pts, n):
    """n pontos espaçados ao longo de uma curva de Bézier quadrática (3 pontos)."""
    (x0, y0), (x1, y1), (x2, y2) = pts
    out = []
    for k in range(n):
        u = k / (n - 1)
        out.append(((1 - u) ** 2 * x0 + 2 * (1 - u) * u * x1 + u * u * x2,
                    (1 - u) ** 2 * y0 + 2 * (1 - u) * u * y1 + u * u * y2))
    return out


def luzes(q, pontos, t, r=14, brilho=1.0, antiga=False, semente=0, liga=1.0):
    """O fio com as lâmpadas piscando. `antiga`: lâmpadas maiores, amareladas, com halo quente."""
    if liga <= 0.01:
        return
    with sobre(q) as d:
        d.line(pontos, fill=rgb("#1E5E2E") + (int(255 * liga),), width=6, joint="curve")
        for k, (x, y) in enumerate(pontos):
            cor = rgb("#FFB347") if antiga else CORES_LUZ[(k + semente) % len(CORES_LUZ)]
            aceso = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 6 + k * 1.9 + semente))
            a = liga * brilho * aceso
            rh = r * (2.6 if antiga else 2.0)
            d.ellipse([x - rh, y + r * 0.6 - rh, x + rh, y + r * 0.6 + rh], fill=cor + (int(70 * a),))
            d.rounded_rectangle([x - r * 0.5, y - r * 0.6, x + r * 0.5, y + r * 0.1], 3,
                                fill=rgb("#2C3440") + (int(255 * liga),))
            d.ellipse([x - r * 0.62, y - r * 0.1, x + r * 0.62, y + r * 1.5], fill=cor + (int(255 * liga),),
                      outline=OUTC + (int(255 * liga),), width=3)
            d.ellipse([x - r * 0.25, y + r * 0.15, x - r * 0.02, y + r * 0.6], fill=(255, 255, 255, int(200 * a)))


def arvore(q, cx, cy, t, escala=1.0, liga=1.0):
    colar(q, ARVORE, cx, cy, escala=escala)
    for j, g in enumerate(GUIRLANDAS):
        pts = [(cx + (x - 240) * escala, cy + (y - 330) * escala) for x, y in _curva(g, 7 + 2 * j)]
        luzes(q, pts, t, r=12 * escala + 4, semente=j * 2, liga=liga)


def calor(q, x, y, t, forca=1.0, n=3):
    """Ondinhas de calor subindo."""
    if forca <= 0.01:
        return
    with sobre(q) as d:
        for k in range(n):
            ph = (t * 0.9 + k / n) % 1.0
            a = int(230 * forca * math.sin(math.pi * ph))
            xx = x + (k - (n - 1) / 2) * 46
            yy = y - 160 * ph
            pts = [(xx + 14 * math.sin(i * 0.9 + t * 5), yy - i * 9) for i in range(10)]
            d.line(pts, fill=rgb("#FF6A3D") + (a,), width=8, joint="curve")


def gotas(q, x0, x1, y0, y1, t, forca=1.0, n=14):
    if forca <= 0.01:
        return
    with sobre(q) as d:
        for k in range(n):
            rr = random.Random(k * 31)
            ph = (t * 1.6 + rr.random()) % 1.0
            x = lerp(x0, x1, rr.random())
            y = lerp(y0, y1, ph)
            a = int(230 * forca * (1 - ph * 0.6))
            d.ellipse([x - 7, y - 12, x + 7, y + 12], fill=rgb("#5FBFFF") + (a,), outline=OUTC + (a // 2,), width=2)


def texto(q, x, y, s, tam, cor, t, t0, contorno=6):
    if t < t0:
        return
    e = pop(t, t0, 0.3, 2.0)
    if e <= 0.01:
        return
    with sobre(q) as d:
        d.text((x, y), s, font=luckiest(max(int(tam * e), 1)), fill=rgb(cor) + (255,), anchor="mm",
               stroke_width=contorno, stroke_fill=OUTC + (255,))


# ---------------------------------------------------------------- gancho (e fim): a árvore piscando e a conta
def gancho(q, t, c):
    arvore(q, 330, 1010, t, escala=1.05)
    colar(q, CONTA, 800, 1050, escala=0.95, rot=8 + 4 * math.sin(t * 7))
    colar(q, PERGUNTA, 940, 800, escala=0.95 + 0.06 * math.sin(t * 5), rot=12)


# ---------------------------------------------------------------- 1. o LED: 5 watts e menos de R$ 2 no mês
def passo_1(q, t, c):
    q.alpha_composite(VEU)
    tc, td, tdoze = c.t("cinco"), c.t("dois"), c.t("doze")
    liga = clamp((t - c.ini - 0.1) / 0.4)
    pts = _curva([(60, 760), (540, 900), (1020, 760)], 11)
    luzes(q, pts, t, r=20, liga=liga)
    texto(q, 540, 1000, "5 W", 150, AZUL, t, tc)
    if t >= tdoze:                               # o relógio da noite: 12 h
        with sobre(q) as d:
            s = pop(t, tdoze, 0.3, 2.0)
            r = 70 * s
            if r > 2:
                d.ellipse([200 - r, 1060 - r, 200 + r, 1060 + r], fill=(255, 255, 255, 255), outline=OUTC + (255,),
                          width=8)
                ang = (t - tdoze) * 4
                d.line([(200, 1060), (200 + 0.7 * r * math.sin(ang), 1060 - 0.7 * r * math.cos(ang))],
                       fill=OUTC + (255,), width=8)
                d.line([(200, 1060), (200, 1060 - 0.5 * r)], fill=OUTC + (255,), width=10)
        texto(q, 200, 1170, "12 H", 52, AZUL, t, tdoze + 0.1, 5)
    if t >= td - 0.2:                            # duas moedas caem na pilha
        for k in range(2):
            t0 = td - 0.2 + 0.18 * k
            u = ease_out_cubic(clamp((t - t0) / 0.35))
            if t >= t0:
                colar(q, MOEDA, 560, lerp(820, 1090 - 34 * k, u), escala=1.0)
        texto(q, 800, 1060, "R$ 1,80", 66, VERDE, t, td + 0.3, 5)


# ---------------------------------------------------------------- 2. o antigo: 5 vezes mais e esquenta
BASE2 = 1200


def _coluna(d, x, h, cor, a=255):
    if h < 2:
        return
    d.rounded_rectangle([x - 100 + 8, BASE2 - h + 9, x + 100 + 8, BASE2 + 9], 18, fill=OUTC + (a,))
    d.rounded_rectangle([x - 100, BASE2 - h, x + 100, BASE2], 18, fill=rgb(cor) + (a,), outline=OUTC + (a,), width=7)


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tv, tn, te = c.t("vezes"), c.t("nove"), c.t("esquenta")
    with sobre(q) as d:
        d.line([(120, BASE2), (960, BASE2)], fill=OUTC + (255,), width=8)
    h_led = 90 * ease_out_back(clamp((t - c.ini - 0.1) / 0.4), 1.4)
    h_ant = 450 * ease_out_back(clamp((t - c.t("antigo")) / 0.9), 1.2) if t >= c.t("antigo") else 0
    with sobre(q) as d:
        _coluna(d, 330, h_led, AZUL)
        _coluna(d, 750, h_ant, VERMELHO)
    luzes(q, _curva([(250, BASE2 - h_led - 50), (330, BASE2 - h_led - 20), (410, BASE2 - h_led - 50)], 4), t, r=16)
    if h_ant > 10:
        ya = BASE2 - h_ant - 60
        luzes(q, _curva([(650, ya), (750, ya + 30), (850, ya)], 4), t, r=20, antiga=True)
        calor(q, 750, ya - 20, t, clamp((t - te) / 0.3) if t >= te else 0.0)
    texto(q, 330, BASE2 - 40, "LED", 40, "#FFFFFF", t, c.ini + 0.5, 4)
    texto(q, 750, BASE2 - 40, "COMUM", 44, "#FFFFFF", t, c.t("comum"), 4)
    texto(q, 330, BASE2 - h_led - 130, "R$ 1,80", 54, AZUL, t, c.ini + 0.4, 5)
    if t >= tv:
        setas(q, [((430, 1080), (620, 900), 26, VERMELHO, None)], alfa=clamp((t - tv) / 0.25))
        texto(q, 540, 860, "x5", 90, VERMELHO, t, tv)
    texto(q, 750, BASE2 - h_ant / 2, "R$ 9", 80, "#FFFFFF", t, tn)
    if t >= te:
        colar(q, TERMOMETRO, 950, 820, escala=0.42 * pop(t, te, 0.3, 2.0), rot=tremida(t, te))


# ---------------------------------------------------------------- 3. dois banhos = o pisca de LED o mês inteiro
def passo_3(q, t, c):
    q.alpha_composite(VEU)
    tch, tdo, tme, tmi = c.t("chuveiro"), c.t("dois"), c.t("mesmo"), c.t("inteiro")
    s = pop(t, c.ini + 0.1, 0.3, 2.0)
    colar(q, CHUVEIRO, 270, 740, escala=0.95 * s)
    gotas(q, 170, 370, 790, 1100, t, clamp((t - c.ini - 0.2) / 0.3))
    if t >= tdo:
        texto(q, 270, 1150, "2 BANHOS", 64, LARANJA, t, tdo, 6)
    if t >= tme - 0.1:
        texto(q, 540, 960, "=", 160, OUT, t, tme - 0.1, 0)
    if t >= c.t("pisca"):
        arvore(q, 800, 880, t, escala=0.55 * pop(t, c.t("pisca"), 0.3, 2.0))
    if t >= tmi - 0.3:
        colar(q, CALENDARIO, 800, 1190, escala=0.62 * pop(t, tmi - 0.3, 0.3, 2.0), rot=-5)
        brilhos(q, t, tmi, (800, 1100), n=6, raio=(90, 180), semente=4)


# ---------------------------------------------------------------- 4. o certo: selo de segurança, nada de benjamim
def passo_4(q, t, c):
    q.alpha_composite(VEU)
    ti, tb = c.t("inmetro"), c.t("benjamim")
    s = pop(t, c.ini + 0.1, 0.3, 2.0)
    colar(q, CAIXA, 290, 1040, escala=0.95 * s)
    if t >= ti - 0.1:
        colar(q, ESCUDO, 330, 830, escala=0.62 * pop(t, ti - 0.1, 0.3, 2.2))
        colar(q, CERTO, 470, 1180, escala=0.6 * pop(t, ti + 0.3, 0.3, 2.4))
        brilhos(q, t, ti, (330, 830), n=6, raio=(90, 170), semente=6)
    if t >= c.t("ligue") - 0.1:
        tr = tremida(t, tb, 14, 2) if t >= tb else 0
        colar(q, BENJAMIM, 790, 1000, escala=0.9 * pop(t, c.t("ligue") - 0.1, 0.3, 2.0), rot=tr)
    if t >= tb:
        for k, (x, y) in enumerate(((690, 840), (900, 860), (800, 1150))):
            colar(q, BUM, x, y, escala=(0.45 + 0.05 * math.sin(t * 20 + k)) * pop(t, tb + 0.1 * k, 0.2, 2.4))
        colar(q, XIS, 900, 1180, escala=0.62 * pop(t, tb + 0.35, 0.3, 2.4))


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    por(shimmer(0.8, 0.02), 0.1)                 # as luzinhas da árvore no gancho
    por(shimmer(0.8, 0.02), S["fim"])
    # 1. o fio acende, 5 W, o relógio e as moedas
    por(zip_(0.5, 600, 1800, 0.03), p1.ini + 0.1)
    por(blip(700, 1500, 0.1, 0.06), p1.t("cinco"))
    por(tick(0.03), p1.t("doze"))
    por(tick(0.03), p1.t("doze") + 0.25)
    por(ding2(0.04), p1.t("dois") - 0.05)
    por(ding2(0.04), p1.t("dois") + 0.13)
    # 2. as colunas, o x5 e o calor
    por(whirr(0.9, 200, 700, 0.03), p2.t("antigo"))
    por(blip(500, 1200, 0.12, 0.06), p2.t("vezes"))
    por(sizzle(0.9, 0.012), p2.t("esquenta"))
    # 3. o chuveiro, o igual e o calendário
    por(water(1.2, 0.02), p3.ini + 0.2)
    por(click(0.05), p3.t("dois"))
    por(chime(0.04), p3.t("mesmo"))
    por(ping(0.05), p3.t("inteiro"))
    # 4. o selo e o benjamim soltando faísca
    por(chime(0.04), p4.t("inmetro"))
    por(zap(0.35, 0.04), p4.t("benjamim"))
    por(buzzer(0.25, 0.035), p4.t("benjamim") + 0.35)
