"""Desenhos do vídeo "Garrafa de água esquecida no carro pode causar um incêndio?".

Cenário: o lado de dentro do carro, com a janela e o céu de verão. O gancho mostra a garrafa no banco,
com a luz do sol passando por ela e virando um pontinho quente que solta fumaça (o fim repete o gancho,
para o loop). Passos: 1, a caminhonete de 2017 soltando fumaça; 2, a garrafa como lupa e o papel furado
no teste dos bombeiros; 3, a lista do que precisa acontecer (é raro); 4, onde guardar a garrafa.
"""

AMARELO_C, VERDE_C, VERMELHO_C, CINZA_C = rgb("#FFD52E"), rgb(VERDE), rgb(VERMELHO), rgb(CINZA)

# ---------------------------------------------------------------- fundo: de dentro do carro, a janela e o céu
_janela = "M -30 1010 L -30 400 Q -30 320 50 280 L 330 150 L 1110 150 L 1110 1010 Z"
_nuvens = "".join(
    f'<g opacity="0.92"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * 0.3:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x - w * 0.4:.0f}" cy="{y + 8}" rx="{w * 0.5:.0f}" ry="{w * 0.24:.0f}" fill="#FFFFFF"/>'
    f'<ellipse cx="{x + w * 0.42:.0f}" cy="{y + 10}" rx="{w * 0.45:.0f}" ry="{w * 0.2:.0f}" fill="#FFFFFF"/></g>'
    for x, y, w in ((300, 640, 110), (820, 590, 130), (620, 800, 80)))
_morros = ("M -30 930 Q 120 860 260 900 Q 420 850 560 905 Q 720 860 860 910 Q 980 870 1110 900 L 1110 1010 "
           "L -30 1010 Z")
_predios = "".join(f'<rect x="{x}" y="{1010 - h}" width="{w}" height="{h}" rx="6" fill="#BFD9EA"/>'
                   for x, w, h in ((40, 70, 120), (130, 90, 170), (650, 80, 140), (750, 110, 200), (900, 70, 130)))
FUNDO = tela_svg(
    f'<rect width="1080" height="1920" fill="#EFE4D2"/>'
    f'<path d="{_janela}" fill="url(#ceu)"/>{_nuvens}{_predios}<path d="{_morros}" fill="#A9DDB4"/>'
    f'<path d="{_janela}" fill="none" stroke="{OUT}" stroke-width="46" stroke-linejoin="round"/>'
    f'<path d="{_janela}" fill="none" stroke="#5B626D" stroke-width="30" stroke-linejoin="round"/>'
    f'<rect x="-10" y="1024" width="1100" height="900" fill="#DCCDB6"/>'
    f'<path d="M -10 1026 L 1090 1026" stroke="{OUT}" stroke-width="8"/>'
    f'<path d="M -10 1090 L 1090 1090" stroke="#C9B89D" stroke-width="10"/>'
    f'<rect x="60" y="1150" width="660" height="80" rx="40" fill="#CDBDA3" stroke="#B9A88C" stroke-width="6"/>',
    '<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#46B2FF"/>'
    '<stop offset="0.6" stop-color="#A9DFFF"/><stop offset="1" stop-color="#DDF4FF"/></linearGradient>')

# ---------------------------------------------------------------- peças (desenhadas uma vez, em SVG)
_corpo_garrafa = ("M 60 44 L 100 44 L 100 62 Q 140 82 140 132 L 140 338 Q 140 368 110 368 L 50 368 "
                  "Q 20 368 20 338 L 20 132 Q 20 82 60 62 Z")
_garrafa = (f'<path d="{_corpo_garrafa}" fill="{OUT}" opacity="0.35" transform="translate(7 8)"/>'
            f'<path d="{_corpo_garrafa}" fill="#DDF3FF" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M 26 104 Q 44 88 80 88 Q 116 88 134 104 L 134 338 Q 134 362 108 362 L 52 362 Q 26 362 26 338 Z" '
            'fill="#5FBFFF" opacity="0.6"/>'
            '<path d="M 26 104 Q 44 88 80 88 Q 116 88 134 104" stroke="#FFFFFF" stroke-width="5" fill="none"/>'
            f'<path d="M 22 170 L 138 170 M 22 300 L 138 300" stroke="{OUT}" stroke-width="3" opacity="0.3"/>'
            '<rect x="22" y="200" width="116" height="62" fill="#FFFFFF" opacity="0.55"/>'
            '<rect x="40" y="112" width="16" height="230" rx="8" fill="#FFFFFF" opacity="0.75"/>'
            f'<rect x="54" y="8" width="52" height="38" rx="8" fill="#2C98ED" stroke="{OUT}" stroke-width="6"/>'
            '<path d="M 64 16 L 64 40 M 76 16 L 76 40 M 88 16 L 88 40 M 98 16 L 98 40" stroke="#1C6FB3" '
            'stroke-width="4"/>')
GARRAFA = png(svg(160, 380, _garrafa, sc=2))     # 320x760 (desenhada no dobro, para ficar lisa de perto)
G_ALT = 380                                      # altura da garrafa na escala 1 (a imagem tem o dobro)

_raios_sol = "".join(
    f'<path d="M {130 + 82 * math.cos(math.radians(a - 9)):.1f} {130 + 82 * math.sin(math.radians(a - 9)):.1f} '
    f'L {130 + 124 * math.cos(math.radians(a)):.1f} {130 + 124 * math.sin(math.radians(a)):.1f} '
    f'L {130 + 82 * math.cos(math.radians(a + 9)):.1f} {130 + 82 * math.sin(math.radians(a + 9)):.1f} Z" '
    f'fill="#FFD52E" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>' for a in range(0, 360, 30))
SOL = png(svg(260, 260, _raios_sol + f'<circle cx="130" cy="130" r="74" fill="#FFE36B" stroke="{OUT}" '
                                     'stroke-width="8"/><circle cx="104" cy="104" r="22" fill="#FFFFFF" opacity="0.6"/>'))

_assento = (f'<path d="M 726 470 L 766 44 Q 772 4 812 6 L 878 12 Q 922 18 918 64 L 872 470 Z" fill="{OUT}" '
            'transform="translate(7 8)"/>'
            f'<path d="M 726 470 L 766 44 Q 772 4 812 6 L 878 12 Q 922 18 918 64 L 872 470 Z" fill="#434B58" '
            f'stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
            '<path d="M 784 60 L 752 440 M 846 66 L 818 440" stroke="#5E6878" stroke-width="5" stroke-dasharray="16 10"/>'
            f'<path d="M 30 474 Q 30 430 80 430 L 862 424 Q 912 424 912 474 L 906 520 Q 900 556 850 556 L 72 556 '
            f'Q 30 556 30 516 Z" fill="{OUT}" transform="translate(7 8)"/>'
            f'<path d="M 30 474 Q 30 430 80 430 L 862 424 Q 912 424 912 474 L 906 520 Q 900 556 850 556 L 72 556 '
            f'Q 30 556 30 516 Z" fill="#4B5463" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
            '<path d="M 80 446 L 860 440" stroke="#6B7586" stroke-width="7" opacity="0.8"/>'
            '<path d="M 70 500 L 872 494" stroke="#5E6878" stroke-width="5" stroke-dasharray="16 10"/>')
ASSENTO = png(svg(940, 570, _assento))           # banco do carro de lado: o encosto à direita
ASSENTO_ESQ = ASSENTO.transpose(Image.FLIP_LEFT_RIGHT)   # o mesmo banco com o encosto à esquerda (passo 4)
# Com o banco centrado em (540, 915): o assento começa em y 1060 e o encosto em x 796 a 988.
BANCO_C, BANCO_Y = (540, 915), 1060

_quente = ('<ellipse cx="100" cy="50" rx="96" ry="46" fill="url(#q)"/>',
           '<radialGradient id="q"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.25" stop-color="#FFF3A0"/>'
           '<stop offset="0.6" stop-color="#FF9E2C" stop-opacity="0.75"/><stop offset="1" stop-color="#FF6A00" '
           'stop-opacity="0"/></radialGradient>')
QUENTE = png(svg(200, 100, *_quente))            # o pontinho de luz concentrada
_brasa = ('<ellipse cx="90" cy="40" rx="80" ry="30" fill="url(#b)"/>',
          '<radialGradient id="b"><stop offset="0" stop-color="#1E1B2E"/><stop offset="0.55" stop-color="#3A2418"/>'
          '<stop offset="0.75" stop-color="#E0561B"/><stop offset="1" stop-color="#FF9E2C" stop-opacity="0"/>'
          '</radialGradient>')
FURO = png(svg(180, 80, *_brasa))                # o furo queimado no papel

_cam = (f'<path d="M 30 268 L 30 190 Q 30 172 50 172 L 262 172 L 306 72 Q 316 52 342 52 L 476 52 Q 502 52 512 76 '
        f'L 552 172 L 722 172 Q 744 172 744 192 L 744 268 Z" fill="{OUT}" transform="translate(7 9)"/>'
        f'<path d="M 30 268 L 30 190 Q 30 172 50 172 L 262 172 L 306 72 Q 316 52 342 52 L 476 52 Q 502 52 512 76 '
        f'L 552 172 L 722 172 Q 744 172 744 192 L 744 268 Z" fill="#2C98ED" stroke="{OUT}" stroke-width="8" '
        'stroke-linejoin="round"/>'
        f'<path d="M 30 190 L 262 190" stroke="{OUT}" stroke-width="6"/>'
        '<path d="M 40 205 L 255 205" stroke="#1C6FB3" stroke-width="6"/>'
        f'<path d="M 326 80 L 470 80 Q 484 80 490 94 L 524 166 L 290 166 Z" fill="#CFEFFF" stroke="{OUT}" '
        'stroke-width="6" stroke-linejoin="round"/>'
        '<path d="M 330 92 L 360 92 L 318 156 L 300 156 Z" fill="#FFFFFF" opacity="0.7"/>'
        f'<path d="M 262 172 L 262 268 M 552 172 L 552 268" stroke="{OUT}" stroke-width="5"/>'
        f'<rect x="440" y="196" width="40" height="12" rx="6" fill="{OUT}"/>'
        f'<rect x="712" y="190" width="30" height="30" rx="8" fill="#FFE36B" stroke="{OUT}" stroke-width="5"/>'
        + "".join(f'<circle cx="{x}" cy="276" r="60" fill="#2B2F36" stroke="{OUT}" stroke-width="8"/>'
                  f'<circle cx="{x}" cy="276" r="26" fill="#AEB7C1" stroke="{OUT}" stroke-width="6"/>'
                  for x in (166, 600)))
CAMINHONETE = png(svg(770, 350, _cam))
JANELA_CAM = (410, 130)                          # o meio da janela, na imagem da caminhonete
MINI_GARRAFA = png(svg(160, 380, _garrafa))      # a garrafa no tamanho normal (para os desenhos pequenos)

_cal = (f'<rect x="16" y="22" width="220" height="206" rx="20" fill="{OUT}"/>'
        f'<rect x="8" y="12" width="220" height="206" rx="20" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
        f'<path d="M 8 74 L 8 32 Q 8 12 28 12 L 208 12 Q 228 12 228 32 L 228 74 Z" fill="#FD5332" stroke="{OUT}" '
        'stroke-width="7" stroke-linejoin="round"/>'
        '<text x="118" y="60" font-family="Luckiest Guy" font-size="38" fill="#FFFFFF" text-anchor="middle">JUL</text>'
        f'<text x="118" y="170" font-family="Luckiest Guy" font-size="74" fill="{OUT}" text-anchor="middle">2017</text>'
        + "".join(f'<rect x="{x}" y="0" width="16" height="34" rx="8" fill="#AEB7C1" stroke="{OUT}" stroke-width="5"/>'
                  for x in (62, 158)))
CALENDARIO = png(svg(240, 236, _cal))

_papel = ('<path d="M 20 40 L 300 14 L 352 104 L 58 132 Z" fill="#1E1B2E" opacity="0.35" transform="translate(6 8)"/>'
          f'<path d="M 20 40 L 300 14 L 352 104 L 58 132 Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="6" '
          'stroke-linejoin="round"/>'
          + "".join(f'<path d="M {40 + 6 * k} {54 + 18 * k} L {290 + 9 * k} {30 + 18 * k}" stroke="#C9D3E0" '
                    'stroke-width="5"/>' for k in range(4)))
PAPEL = png(svg(370, 150, _papel))               # a folha de papel deitada do teste

_porta_luvas = (f'<path d="M 0 0 L 420 0 L 420 250 L 0 250 Z" fill="#59616B" stroke="{OUT}" stroke-width="8"/>'
                '<path d="M 0 22 L 420 22" stroke="#6E7783" stroke-width="10"/>')
PAINEL = png(svg(420, 250, _porta_luvas))        # o painel do passageiro, por cima do porta-luvas
SOMBRA_BANCO = png(svg(760, 130, '<ellipse cx="380" cy="60" rx="360" ry="54" fill="#1E1B2E" opacity="0.35"/>'))
CERTO, X, TERMOMETRO, FUMACA = ICONE["certo"], ICONE["x"], ICONE["termometro"], ICONE["fumaca"]


# ---------------------------------------------------------------- peças que se mexem
def raios(q, origem, alvo_a, alvo_b, foco_a, foco_b, foco, a=1.0, cresce=1.0):
    """A luz do sol: uma faixa larga da `origem` até a garrafa (de alvo_a a alvo_b) e, do outro lado, a luz
    se juntando (de foco_a e foco_b até o `foco`). `cresce` de 0 a 1 desenha a segunda parte aos poucos."""
    if a <= 0.01:
        return
    with sobre(q) as d:
        d.polygon([origem, alvo_a, alvo_b], fill=(255, 226, 90, int(95 * a)))
        if cresce > 0.01:
            fx = foco_a[0] + (foco[0] - foco_a[0]) * cresce
            fy_a = foco_a[1] + (foco[1] - foco_a[1]) * cresce
            fx_b = foco_b[0] + (foco[0] - foco_b[0]) * cresce
            fy_b = foco_b[1] + (foco[1] - foco_b[1]) * cresce
            d.polygon([foco_a, foco_b, (fx_b, fy_b), (fx, fy_a)], fill=(255, 214, 60, int(150 * a)))
        for k in range(5):
            u = k / 4
            p_alvo = (lerp(alvo_a[0], alvo_b[0], u), lerp(alvo_a[1], alvo_b[1], u))
            p_foco = (lerp(foco_a[0], foco_b[0], u), lerp(foco_a[1], foco_b[1], u))
            d.line([origem, p_alvo], fill=(255, 200, 40, int(210 * a)), width=6)
            if cresce > 0.01:
                fim = (lerp(p_foco[0], foco[0], cresce), lerp(p_foco[1], foco[1], cresce))
                d.line([p_foco, fim], fill=(255, 170, 20, int(235 * a)), width=6)


def fumaca(q, x, y, t, forca=1.0, altura=260, n=7, semente=0):
    """Fumacinha cinza subindo de (x, y)."""
    if forca <= 0.01:
        return
    with sobre(q) as d:
        for k in range(n):
            rr = random.Random(k * 17 + semente)
            ph = (t * 0.75 + k / n + rr.random() * 0.1) % 1.0
            px = x + 30 * math.sin(t * 2.3 + k * 1.7) * ph + rr.uniform(-10, 10)
            py = y - altura * ph
            r = 16 + 44 * ph
            al = int(215 * forca * (1 - ph) ** 0.8 * min(1.0, ph * 6))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(160, 165, 175, al), outline=(95, 100, 112, al // 2),
                      width=4)


def ponto_quente(q, x, y, t, forca=1.0, escala=1.0):
    """O pontinho de luz concentrada, pulsando."""
    if forca <= 0.01:
        return
    p = 1 + 0.12 * math.sin(t * 9)
    colar(q, QUENTE, x, y, escala=escala * p * (0.5 + 0.5 * forca), alfa=forca)


# ---------------------------------------------------------------- gancho (e fim): a garrafa no banco, ao sol
def gancho(q, t, c):
    colar(q, SOL, 150, 715, escala=0.78, rot=-t * 25)
    colar(q, ASSENTO, *BANCO_C)
    gx, gy, gs = 470, BANCO_Y + 2, 0.8
    topo, base_ = gy - G_ALT * gs + 40, gy - 30
    raios(q, (178, 740), (gx - 52, topo), (gx - 52, base_), (gx + 50, topo + 30), (gx + 50, base_ - 10),
          (656, BANCO_Y + 8))
    colar(q, MINI_GARRAFA, gx, gy - G_ALT * gs / 2, escala=gs)
    colar(q, FURO, 656, BANCO_Y + 10, escala=0.42, alfa=0.85)
    ponto_quente(q, 656, BANCO_Y + 8, t, 1.0, 0.75)
    fumaca(q, 656, BANCO_Y - 2, t, 1.0, altura=300)


# ---------------------------------------------------------------- 1. o caso de 2017: a caminhonete soltando fumaça
def passo_1(q, t, c):
    q.alpha_composite(VEU)
    t2017, tf, tl = c.t("2017"), c.t("fumaça"), c.t("luz")
    u = ease_out_back(clamp((t - c.ini - 0.05) / 0.55), 1.2)
    cx, cy, s = lerp(1500, 610, u), 975 + 3 * math.sin(t * 8) * (1 - clamp(u)), 0.95
    jx, jy = cx + (JANELA_CAM[0] - 385) * s, cy + (JANELA_CAM[1] - 175) * s
    if t >= tl - 0.1:                            # o sol entra e a luz atravessa a janela
        a = clamp((t - tl + 0.1) / 0.35)
        colar(q, SOL, 165, 715, escala=0.7 * pop(t, tl - 0.1, 0.3, 2.0), rot=-t * 25)
        raios(q, (190, 735), (jx - 70, jy - 40), (jx - 70, jy + 30), (jx - 70, jy - 40), (jx - 70, jy + 30),
              (jx + 30, jy + 32), a=a, cresce=a)
    colar(q, CAMINHONETE, cx, cy, escala=s)
    if t >= tl:
        colar(q, MINI_GARRAFA, jx - 20, jy + 4, escala=0.28 * pop(t, tl, 0.3, 2.2))
        ponto_quente(q, jx + 30, jy + 32, t, clamp((t - tl) / 0.4), 0.45)
    if t >= tf - 0.1:
        fumaca(q, jx + 10, jy - 20, t, clamp((t - tf + 0.1) / 0.5), altura=330, n=8, semente=3)
    if t2017 - 0.05 <= t < tl + 0.2:
        a = 1.0 if t < tl - 0.15 else clamp(1 - (t - tl + 0.15) / 0.3)
        colar(q, CALENDARIO, 165, 730, escala=0.85 * pop(t, t2017 - 0.05, 0.3, 2.2), rot=-6, alfa=a)


# ---------------------------------------------------------------- 2. a lupa: a luz se junta num ponto e fura o papel
FOCO2 = (800, 1112)


def passo_2(q, t, c):
    q.alpha_composite(VEU)
    tl, tj, tp, tt, t120, tfu = (c.t("lupa"), c.t("junta"), c.t("ponto"), c.t("teste"), c.t("120"),
                                 c.t("furou"))
    colar(q, PAPEL, FOCO2[0] - 10, FOCO2[1] + 6, escala=1.0 * pop(t, c.ini + 0.15, 0.3, 2.0))
    s_sol = 0.88 * pop(t, c.ini + 0.05, 0.3, 2.0)
    colar(q, SOL, 150, 720, escala=s_sol, rot=-t * 25)
    gx, gy, gs = 470, 860, 1.0
    topo, base_ = gy - 150, gy + 160
    if t >= tj - 0.1:
        cresce = ease_in_out(clamp((t - tj + 0.1) / 0.9))
        raios(q, (186, 742), (gx - 62, topo), (gx - 62, base_), (gx + 62, topo + 20), (gx + 62, base_ - 20),
              FOCO2, a=clamp((t - tj + 0.1) / 0.3), cresce=cresce)
    colar(q, GARRAFA, gx, gy, escala=0.5 * gs)
    if tl - 0.05 <= t < tj + 0.3:                # a lupa aparece em volta da garrafa e some
        a = 1.0 if t < tj else clamp(1 - (t - tj) / 0.3)
        r = 215 * pop(t, tl - 0.05, 0.3, 2.0)
        if r > 2:
            with sobre(q) as d:
                d.line([(gx + r * 0.72, gy + r * 0.72), (gx + r * 1.25, gy + r * 1.25)], fill=OUTC + (int(255 * a),),
                       width=40)
                d.line([(gx + r * 0.74, gy + r * 0.74), (gx + r * 1.22, gy + r * 1.22)],
                       fill=rgb("#8B5A2B") + (int(255 * a),), width=26)
                d.ellipse([gx - r, gy - r, gx + r, gy + r], outline=OUTC + (int(255 * a),), width=30)
                d.ellipse([gx - r + 6, gy - r + 6, gx + r - 6, gy + r - 6], outline=rgb(ROXO) + (int(255 * a),),
                          width=18)
    if t >= tp:
        ponto_quente(q, FOCO2[0], FOCO2[1], t, clamp((t - tp) / 0.3), 0.6)
        brilhos(q, t, tp, FOCO2, n=6, raio=(60, 140), semente=5, dur=0.7)
    if t >= tfu - 0.05:                          # o furo cresce, com brasa e fumaça
        u = ease_out_cubic(clamp((t - tfu + 0.05) / 0.7))
        colar(q, FURO, FOCO2[0], FOCO2[1] + 4, escala=0.25 + 0.55 * u, alfa=0.95)
        fumaca(q, FOCO2[0], FOCO2[1] - 10, t, u, altura=280, semente=8)
    if t >= tt:
        tre = tremida(t, t120) if t >= t120 else 0
        colar(q, TERMOMETRO, 960, 850, escala=0.48 * pop(t, tt, 0.3, 2.0), rot=tre)
        if t >= t120:
            with sobre(q) as d:
                a = int(255 * clamp((t - t120) / 0.25))
                d.text((960, 1020), "120 °C", font=luckiest(46), fill=rgb(VERMELHO) + (a,), anchor="mm",
                       stroke_width=4, stroke_fill=OUTC + (a,))


# ---------------------------------------------------------------- 3. é raro: o que precisa acontecer
CARTAO3 = (540, 865, 880, 470)                   # centro e tamanho do cartão da lista


def _linha3(d, lay, y, icone, esc_icone, texto, fs, t, t0, final, destaque=0.0):
    """Uma linha da lista: o ícone, o texto e, no fim, o certinho ou o "tanto faz"."""
    s = pop(t, t0, 0.3, 2.0)
    if s <= 0.01:                                # antes da palavra: o ícone apagado e uma linha cinza no lugar do texto
        colar(lay, icone, 100, y, escala=esc_icone, alfa=0.25)
        d.rounded_rectangle([190, y - 14, 190 + 13 * len(texto) * fs / 44, y + 14], 14, fill=(225, 229, 236, 255))
        return
    a = int(255 * clamp((t - t0) / 0.2))
    if destaque > 0.01:
        d.rounded_rectangle([24, y - 66, CARTAO3[2] - 24, y + 66], 26, fill=rgb("#FFE36B") + (int(200 * destaque),))
    colar(lay, icone, 100, y, escala=esc_icone * s)
    d.text((190, y + 4), texto, font=fredoka(fs, 700), fill=OUTC + (a,), anchor="lm")
    if final == "certo":
        colar(lay, CERTO, CARTAO3[2] - 90, y, escala=0.72 * pop(t, t0 + 0.25, 0.3, 2.4))
    elif final:
        d.text((CARTAO3[2] - 40, y + 4), final, font=luckiest(40), fill=CINZA_C + (a,), anchor="rm")


def passo_3(q, t, c):
    q.alpha_composite(VEU)
    ts, ttr, tq, tc = c.t("sol"), c.t("transparente"), c.t("quente"), c.t("conta")
    s = pop(t, c.ini + 0.1, 0.32, 2.0)
    if s <= 0.01:
        return
    cx, cy, w, h = CARTAO3
    lay = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([12, 14, w + 12, h + 14], 34, fill=OUTC + (255,))
    d.rounded_rectangle([4, 4, w, h], 34, fill=(255, 255, 255, 250), outline=OUTC + (255,), width=7)
    destaque = clamp((t - tc) / 0.3) if t >= tc else 0.0
    _linha3(d, lay, 92, SOL, 0.42 * (1 + 0.12 * destaque * math.sin(t * 8)), "SOL DIRETO", 54, t, ts, "certo",
            destaque)
    _linha3(d, lay, 238, MINI_GARRAFA, 0.3, "TRANSPARENTE E CHEIA", 44, t, ttr, "certo")
    _linha3(d, lay, 384, TERMOMETRO, 0.2, "DIA QUENTE", 54, t, tq, "TANTO FAZ")
    colar(q, lay, cx, cy, escala=s)
    if t >= tc:
        brilhos(q, t, tc, (cx - w / 2 + 100, cy - h / 2 + 92), n=7, raio=(80, 180), semente=2)


# ---------------------------------------------------------------- 4. o certo: embaixo do banco ou no porta-luvas
def passo_4(q, t, c):
    q.alpha_composite(VEU)
    te, tpl, tlo = c.t("embaixo"), c.t("porta-luvas"), c.t("longe")
    bc = (470, 850)                              # o banco um pouco à esquerda, para o porta-luvas caber
    colar(q, SOMBRA_BANCO, bc[0] - 10, 1118)
    colar(q, ASSENTO_ESQ, bc[0], bc[1], escala=0.86)
    y_assento = bc[1] - 285 * 0.86 + 430 * 0.86  # a linha de cima do assento
    # a garrafa: em pé no assento, desce para baixo do banco e deita
    u = ease_in_out(clamp((t - te) / 0.7))
    x0, y0 = 360, y_assento - G_ALT * 0.62 / 2
    x1, y1 = 330, 1128
    gx = lerp(x0, x1, u) + 260 * math.sin(math.pi * u)
    gy = lerp(y0, y1, u) - 40 * math.sin(math.pi * u)
    colar(q, MINI_GARRAFA, gx, gy, escala=0.62, rot=90 * u)
    if te <= t < tpl + 0.6:
        a = 1.0 if t < tpl else clamp(1 - (t - tpl) / 0.6)
        setas(q, [((660, y_assento - 90), (480, 1108), 26, VERDE, None)], alfa=a * clamp((t - te) / 0.25))
    if t >= te + 0.7:
        colar(q, CERTO, 565, 1132, escala=0.6 * pop(t, te + 0.7, 0.3, 2.4))
    # o porta-luvas, à direita, em cima: a tampa abre para baixo e mostra a garrafa guardada
    px, py = 860, 740
    colar(q, PAINEL, px + 40, py - 70)
    abre = ease_out_back(clamp((t - tpl) / 0.45), 1.4) if t >= tpl else 0.0
    with sobre(q) as d:
        d.rounded_rectangle([px - 150, py - 60, px + 150, py + 80], 18, fill=rgb("#2B2F36") + (255,),
                            outline=OUTC + (255,), width=6)
    if abre > 0.05:
        colar(q, MINI_GARRAFA, px, py + 10, escala=0.34, rot=90)
    with sobre(q) as d:
        top = lerp(py - 60, py + 80 + 90, clamp(abre))   # a tampa gira na dobradiça de baixo
        d.polygon([(px - 150, py + 80), (px + 150, py + 80), (px + 150 + 18 * abre, top), (px - 150 - 18 * abre, top)],
                  fill=rgb("#6E7783") + (255,), outline=OUTC + (255,), width=6)
        if abre < 0.5:
            hy = lerp(py - 20, py + 80, abre * 2)
            d.rounded_rectangle([px - 40, hy - 10, px + 40, hy + 10], 8, fill=rgb("#AEB7C1") + (255,),
                                outline=OUTC + (255,), width=4)
    if t >= tpl + 0.5:
        colar(q, CERTO, px + 150, py - 70, escala=0.6 * pop(t, tpl + 0.5, 0.3, 2.4))
    if t >= tlo:
        brilhos(q, t, tlo, (px, py), n=6, raio=(90, 170), semente=9)


# ---------------------------------------------------------------- sons (além dos do design)
def sons(por):
    p1, p2, p3, p4 = PASSO[1], PASSO[2], PASSO[3], PASSO[4]
    # o chiadinho do ponto quente no gancho e no fim (o fim repete o gancho)
    por(sizzle(p1.ini - 0.2, 0.008), 0.1)
    por(sizzle(FIM - S["fim"], 0.008), S["fim"])
    # 1. a caminhonete chega, solta fumaça e o sol aparece
    por(noise_sweep(0.5, 300, 1200, 0.014), p1.ini)
    por(thump(0.05, 70), p1.ini + 0.5)
    por(click(0.05), p1.t("2017"))
    por(hiss(0.9, 0.012, 2500, 7000), p1.t("fumaça"))
    por(gasp(0.025), p1.t("fumaça") + 0.1)
    por(shimmer(0.8, 0.03), p1.t("luz"))
    # 2. a lupa, a luz se juntando, o termômetro e o papel furando
    por(ping(0.05), p2.t("lupa"))
    por(zip_(0.8, 500, 1600, 0.03), p2.t("junta"))
    por(blip(900, 1800, 0.08, 0.07), p2.t("ponto"))
    por(click(0.05), p2.t("teste"))
    por(blip(600, 1400, 0.12, 0.06), p2.t("120"))
    por(sizzle(1.2, 0.016), p2.t("furou"))
    por(crackle(0.8, 0.012), p2.t("furou") + 0.2)
    # 3. a lista: dois certinhos e um "tanto faz"
    por(chime(0.04), p3.t("sol") + 0.25)
    por(chime(0.04), p3.t("transparente") + 0.25)
    por(womp(0.035), p3.t("quente") + 0.1)
    por(ding2(0.04), p3.t("conta"))
    # 4. a garrafa desce para baixo do banco e o porta-luvas abre
    por(whoomp(0.04), p4.t("embaixo"))
    por(thump(0.05, 90), p4.t("embaixo") + 0.7)
    por(click(0.05), p4.t("porta-luvas"))
    por(creak(0.4, 0.02), p4.t("porta-luvas") + 0.05)
    por(ding2(0.035), p4.t("longe"))
