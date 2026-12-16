"""Mapas corretos para as cenas, desenhados a partir do Natural Earth (domínio público).

O gerador de imagens erra mapas, fronteiras e bandeiras. Aqui os contornos vêm de dados reais e
não custam nada por vídeo. Uma cena troca o campo "visual" por "mapa", por exemplo:

    "mapa": {"destacar": ["BRA", "FRA"], "regiao": [-80, -30, 15, 55]}

Campos (todos opcionais, mas o mapa precisa de "destacar", "mover", "pontos" ou "regiao"):

- destacar: países (código ISO de 3 letras, ex.: BRA) ou estados do Brasil (ex.: BR-SP),
  pintados com as cores de destaque, na ordem;
- mover: [{"pais": "BRA", "para": "JPN"}] leva o contorno, no tamanho real, até o centro de outro
  lugar ou de [longitude, latitude]. Mostra quanto um país "caberia" em outro;
- ocultar: lugares que somem do mapa (viram mar), para "trocar de lugar";
- pontos: [{"lonlat": [-52.2, -3.2], "texto": "Altamira"}] marca cidades, ilhas e pontos;
- rotulos: [{"texto": "Brasil", "lugar": "BRA"}] ou [{"texto": "Oceano Atlântico", "lonlat": [-30, -10]}].
  Sem esse campo, os lugares destacados e movidos ganham o nome; com [], o mapa fica sem nomes;
- regiao: [oeste, sul, leste, norte] em graus. Sem ela, o mapa enquadra o que foi destacado;
- divisas: true mostra as divisas dos estados do Brasil;
- projecao: "plana" (Mercator, a do mapa da escola) ou "globo" (a Terra vista do espaço).
"""
from __future__ import annotations

import gzip
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import ASSETS
from .util import ErroAPI

ARQUIVO = ASSETS / "mapas" / "natural-earth-50m.json.gz"
FONTE = ASSETS / "fontes" / "InterDisplay-Black.otf"
VERSAO = 1   # mude quando o desenho mudar, para a produção não reaproveitar mapas antigos
ESCALA = 2   # desenha no dobro do tamanho do vídeo; a montagem reduz e suaviza as bordas

MAR, TERRA, FRONTEIRA, DIVISA, ESPACO = (14, 34, 54), (58, 72, 82), (104, 124, 136), (88, 106, 118), (5, 8, 13)
DESTAQUES = [(255, 212, 0), (54, 197, 240), (255, 107, 107), (46, 194, 126), (190, 120, 255)]
CAMPOS = {"destacar", "mover", "ocultar", "pontos", "rotulos", "regiao", "divisas", "projecao"}
PROJECOES = {"plana", "globo"}
LAT_MAX = 85.0


# --- dados ------------------------------------------------------------------------------

@lru_cache(maxsize=1)
def dados() -> dict:
    if not ARQUIVO.exists():
        raise ErroAPI(f"Faltam os contornos dos mapas ({ARQUIVO}). Rode: python3 ferramentas/dados_mapas.py")
    with gzip.open(ARQUIVO, "rt", encoding="utf-8") as f:
        return json.load(f)


def codigo(texto: str) -> str:
    c = str(texto).strip().upper()
    return dados()["apelidos"].get(c, c)


def lugar(texto: str) -> dict | None:
    """País pelo código ISO de 3 letras (BRA) ou estado do Brasil (BR-SP)."""
    d, c = dados(), codigo(texto)
    return d["paises"].get(c) or d["estados"].get(c)


def buscar(texto: str = "") -> list[tuple[str, str]]:
    """Códigos e nomes que contêm o texto (no código, no nome em português ou em inglês)."""
    t = texto.strip().lower()
    saida = []
    for grupo in ("paises", "estados"):
        for c, v in dados()[grupo].items():
            if not t or t in c.lower() or t in v["nome"].lower() or t in v.get("nome_en", "").lower():
                saida.append((c, v["nome"]))
    return sorted(saida, key=lambda x: x[1])


# --- geometria ---------------------------------------------------------------------------

def _desenrolar(anel: list, referencia: float) -> list:
    """Longitudes contínuas ao longo do anel, perto da longitude de referência (sem saltos de 360°)."""
    saida, anterior = [], None
    for lon, lat in anel:
        if anterior is None:
            lon = (lon - referencia + 180) % 360 - 180 + referencia
        else:
            lon += 360 * round((anterior - lon) / 360)
        saida.append((lon, lat))
        anterior = lon
    return saida


def _area_centro(anel: list) -> tuple[float, tuple[float, float]]:
    """Área aproximada (graus², corrigida pela latitude) e centro de um anel."""
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(anel, anel[1:] + anel[:1]):
        f = x1 * y2 - x2 * y1
        a += f
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    if abs(a) < 1e-12:
        xs, ys = [p[0] for p in anel], [p[1] for p in anel]
        return 0.0, (sum(xs) / len(xs), sum(ys) / len(ys))
    cx, cy = cx / (3 * a), cy / (3 * a)
    return abs(a) / 2 * math.cos(math.radians(cy)), (cx, cy)


def parte_principal(item: dict) -> list:
    """O maior polígono do lugar: sem ilhas e territórios distantes (a França sem a Guiana, por exemplo)."""
    melhor, maior = None, -1.0
    for poligono in item["poligonos"]:
        externo = _desenrolar(poligono[0], poligono[0][0][0])
        area, _ = _area_centro(externo)
        if area > maior:
            melhor, maior = externo, area
    return melhor


def centro(item: dict) -> tuple[float, float]:
    return _area_centro(parte_principal(item))[1]


def _vetor(lon: float, lat: float) -> tuple[float, float, float]:
    lo, la = math.radians(lon), math.radians(lat)
    return math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)


def _girar(v, eixo, angulo):
    """Rotação de Rodrigues do vetor v em torno de um eixo unitário."""
    c, s = math.cos(angulo), math.sin(angulo)
    (x, y, z), (kx, ky, kz) = v, eixo
    pv = kx * x + ky * y + kz * z
    cruz = (ky * z - kz * y, kz * x - kx * z, kx * y - ky * x)
    return tuple(vi * c + ci * s + ki * pv * (1 - c) for vi, ci, ki in zip(v, cruz, eixo))


def mover_poligonos(poligonos: list, de: tuple[float, float], para: tuple[float, float]) -> list:
    """Leva os polígonos de um ponto a outro na esfera, sem deformar e com o norte para cima.

    Primeiro gira ao longo do meridiano de origem (muda a latitude), depois em torno do eixo da
    Terra (muda a longitude). É o que mostra o tamanho real de um país em outra latitude.
    """
    (lon_a, lat_a), (lon_b, lat_b) = de, para
    eixo = (-math.sin(math.radians(lon_a)), math.cos(math.radians(lon_a)), 0.0)
    angulo = -math.radians(lat_b - lat_a)
    saida = []
    for poligono in poligonos:
        aneis = []
        for anel in poligono:
            novo = []
            for lon, lat in anel:
                x, y, z = _girar(_vetor(lon, lat), eixo, angulo)
                novo.append((math.degrees(math.atan2(y, x)) + lon_b - lon_a,
                             math.degrees(math.asin(max(-1.0, min(1.0, z))))))
            aneis.append(_desenrolar(novo, lon_b))
        saida.append(aneis)
    return saida


# --- projeção ----------------------------------------------------------------------------

class Projecao:
    """Plana (Mercator) ou globo (ortográfica), centrada em (lon0, lat0). Coordenadas com y para cima."""

    def __init__(self, tipo: str, lon0: float, lat0: float):
        self.tipo, self.lon0, self.lat0 = tipo, lon0, lat0
        self._s0, self._c0 = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))

    def __call__(self, lon: float, lat: float) -> tuple[float, float, bool]:
        if self.tipo == "plana":
            la = math.radians(max(-LAT_MAX, min(LAT_MAX, lat)))
            return math.radians(lon - self.lon0), math.log(math.tan(math.pi / 4 + la / 2)), True
        la, dl = math.radians(lat), math.radians(lon - self.lon0)
        cos_c = self._s0 * math.sin(la) + self._c0 * math.cos(la) * math.cos(dl)
        x = math.cos(la) * math.sin(dl)
        y = self._c0 * math.sin(la) - self._s0 * math.cos(la) * math.cos(dl)
        if cos_c < 0:  # lado de trás do globo: encosta na borda do disco
            r = math.hypot(x, y) or 1.0
            return x / r, y / r, False
        return x, y, True


# --- validação e descrição ------------------------------------------------------------------

def _lonlat_valido(p) -> bool:
    return (isinstance(p, (list, tuple)) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p)
            and -360 <= p[0] <= 360 and -90 <= p[1] <= 90)


def validar(spec) -> list[str]:
    """Erros do campo "mapa" de uma cena (lista vazia se estiver tudo certo)."""
    if not isinstance(spec, dict):
        return ["O campo 'mapa' deve ser um objeto, ex.: {\"destacar\": [\"BRA\"]}."]
    erros = []
    sobra = set(spec) - CAMPOS
    if sobra:
        erros.append(f"Campos desconhecidos no mapa: {', '.join(sorted(sobra))}. Use: {', '.join(sorted(CAMPOS))}.")

    def conferir(valor, onde):
        if lugar(valor) is None:
            erros.append(f"'{valor}' em {onde} não é um país (ex.: BRA) nem um estado do Brasil (ex.: BR-SP). "
                         "Veja os códigos com: python -m studio paises <nome>")

    for campo in ("destacar", "ocultar"):
        v = spec.get(campo, [])
        if not isinstance(v, list):
            erros.append(f"'{campo}' deve ser uma lista de códigos.")
            continue
        for c in v:
            conferir(c, campo)
    mover = spec.get("mover", [])
    if not isinstance(mover, list) or any(not isinstance(m, dict) for m in mover):
        erros.append("'mover' deve ser uma lista como [{\"pais\": \"BRA\", \"para\": \"JPN\"}].")
        mover = []
    for m in mover:
        if "pais" not in m or "para" not in m:
            erros.append("Cada item de 'mover' precisa de 'pais' e 'para'.")
            continue
        conferir(m["pais"], "mover")
        if isinstance(m["para"], str):
            conferir(m["para"], "mover.para")
        elif not _lonlat_valido(m["para"]):
            erros.append("'para' deve ser um código (ex.: JPN) ou [longitude, latitude].")
    for nome in ("pontos", "rotulos"):
        itens = spec.get(nome, [])
        if not isinstance(itens, list) or any(not isinstance(r, dict) for r in itens):
            erros.append(f"'{nome}' deve ser uma lista de objetos.")
            continue
        for r in itens:
            if not str(r.get("texto", "")).strip() and nome == "rotulos":
                erros.append("Todo rótulo precisa de 'texto'.")
            if nome == "rotulos" and "lugar" in r:
                conferir(r["lugar"], nome)
            elif not _lonlat_valido(r.get("lonlat")):
                erros.append(f"Cada item de '{nome}' precisa de 'lonlat' [longitude, latitude]"
                             + (" ou 'lugar'." if nome == "rotulos" else "."))
    if "regiao" in spec:
        r = spec["regiao"]
        if not (isinstance(r, list) and len(r) == 4 and all(isinstance(v, (int, float)) for v in r)
                and -180 <= r[0] <= 180 and -180 <= r[2] <= 180 and -90 <= r[1] < r[3] <= 90):
            erros.append("'regiao' deve ser [oeste, sul, leste, norte] em graus, com sul menor que norte.")
    if spec.get("projecao", "plana") not in PROJECOES:
        erros.append(f"'projecao' deve ser {' ou '.join(sorted(PROJECOES))}.")
    if not any(spec.get(c) for c in ("destacar", "mover", "pontos", "regiao")):
        erros.append("O mapa precisa de 'destacar', 'mover', 'pontos' ou 'regiao'.")
    return erros


def _nome(c) -> str:
    item = lugar(c)
    return item["nome"] if item else str(c)


def descrever(spec: dict) -> str:
    partes = []
    if spec.get("destacar"):
        partes.append("destaca " + ", ".join(_nome(c) for c in spec["destacar"]))
    for m in spec.get("mover", []):
        alvo = _nome(m["para"]) if isinstance(m["para"], str) else f"{m['para']}"
        partes.append(f"leva {_nome(m['pais'])} até {alvo} no tamanho real")
    if spec.get("ocultar"):
        partes.append("tira " + ", ".join(_nome(c) for c in spec["ocultar"]))
    if spec.get("pontos"):
        partes.append("marca " + ", ".join(str(p.get("texto") or p["lonlat"]) for p in spec["pontos"]))
    if spec.get("regiao"):
        partes.append(f"região {spec['regiao']}")
    return f"Mapa ({spec.get('projecao', 'plana')}): " + "; ".join(partes)


# --- desenho -----------------------------------------------------------------------------

def _alvo(para) -> tuple[float, float]:
    return centro(lugar(para)) if isinstance(para, str) else (float(para[0]), float(para[1]))


def _rotulos(spec: dict, movidos: list) -> list[tuple]:
    """(texto, longitude, latitude, fica acima de um marcador, lugar ou None). Pontos primeiro."""
    saida = [(str(p["texto"]), *p["lonlat"], True, None)
             for p in spec.get("pontos", []) if str(p.get("texto", "")).strip()]
    if "rotulos" in spec:
        for r in spec["rotulos"]:
            item = lugar(r["lugar"]) if "lugar" in r else None
            lon, lat = item["rotulo"] if item else r["lonlat"]
            saida.append((str(r["texto"]), lon, lat, False, item))
    else:
        saida += [(lugar(c)["nome"], *lugar(c)["rotulo"], False, lugar(c)) for c in spec.get("destacar", [])]
        saida += [(lugar(m["pais"])["nome"], *alvo, False, None)
                  for m, (_, alvo) in zip(spec.get("mover", []), movidos)]
    return saida


def _arco(intervalos: list[tuple[float, float]]) -> tuple[float, float]:
    """Menor faixa de longitudes que cobre todos os intervalos, dando a volta no globo se for mais curto."""
    ints = sorted((a % 360, a % 360 + (b - a)) for a, b in intervalos)
    folgas, alcance = [], ints[0][1]
    for a, b in ints[1:]:
        if a > alcance:
            folgas.append((alcance, a))
        alcance = max(alcance, b)
    folgas.append((alcance, ints[0][0] + 360))
    ini, fim = max(folgas, key=lambda f: f[1] - f[0])
    if fim <= ini:
        return -180.0, 180.0
    return fim, ini + 360  # a parte coberta começa onde termina a maior folga


def _enquadramento(spec: dict, movidos: list) -> tuple[list, tuple[float, float]]:
    """Pontos que precisam aparecer e o centro da vista."""
    if spec.get("regiao"):
        oeste, sul, leste, norte = spec["regiao"]
        if leste < oeste:
            leste += 360
        pontos = [(oeste + (leste - oeste) * i / 8, lat) for i in range(9) for lat in (sul, norte)]
        pontos += [(lon, sul + (norte - sul) * i / 8) for i in range(9) for lon in (oeste, leste)]
        return pontos, ((oeste + leste) / 2, (sul + norte) / 2)
    formas = [parte_principal(lugar(c)) for c in spec.get("destacar", [])]
    formas += [max(poligonos, key=lambda p: _area_centro(p[0])[0])[0] for poligonos, _ in movidos]
    formas += [[tuple(p["lonlat"])] for p in spec.get("pontos", [])]
    intervalos = []
    for forma in formas:
        lons = [p[0] for p in _desenrolar(forma, forma[0][0])]
        intervalos.append((min(lons), max(lons)))
    ini, fim = _arco(intervalos)
    lon0 = (ini + fim) / 2
    pontos = [p for forma in formas for p in _desenrolar(forma, lon0)]
    lats = [p[1] for p in pontos]
    lat0 = (min(lats) + max(lats)) / 2
    # vista mínima de uns 6 graus, para um ponto ou um país pequeno não virar um borrão gigante
    pontos += [(lon0 - 3, lat0 - 3), (lon0 + 3, lat0 + 3)]
    return pontos, (lon0, lat0)


def desenhar(spec: dict, cfg_video: dict, destino: Path, reservar: tuple | None = None) -> Path:
    """Desenha o mapa da cena em PNG, no dobro do tamanho do vídeo.

    `reservar`: (x0, y0, x1, y1), em pixels do vídeo, uma área onde nenhum nome pode ficar (na cena 1,
    o texto do gancho). Ganha uma folga, porque o movimento de câmera da montagem desloca o mapa.
    """
    erros = validar(spec)
    if erros:
        raise ErroAPI("Mapa inválido:\n- " + "\n- ".join(erros))
    w, h = cfg_video["largura"] * ESCALA, cfg_video["altura"] * ESCALA
    tipo = spec.get("projecao", "plana")
    movidos = []
    for m in spec.get("mover", []):
        item = lugar(m["pais"])
        de, para = centro(item), _alvo(m["para"])
        movidos.append((mover_poligonos(item["poligonos"], de, para), para))
    pontos, (lon0, lat0) = _enquadramento(spec, movidos)
    lon0 = (lon0 + 180) % 360 - 180
    proj = Projecao(tipo, lon0, 0.0 if tipo == "plana" else lat0)

    # área livre: longe das bordas que o zoom da montagem corta e acima das legendas
    margem_leg, tam_leg = cfg_video.get("margem_inferior_legenda", 600), cfg_video.get("tamanho_legenda", 88)
    faixa_legenda = (0, h - ESCALA * (margem_leg + 2.4 * tam_leg), w, h - ESCALA * (margem_leg - 0.4 * tam_leg))
    topo, base = 0.12 * h, faixa_legenda[1] - 0.03 * h
    esq, dir_ = 0.09 * w, 0.91 * w
    cx, cy = (esq + dir_) / 2, (topo + base) / 2
    if tipo == "globo":  # a Terra inteira, girada para o lugar de interesse
        escala, meio_x, meio_y = min(dir_ - esq, base - topo) / 2, 0.0, 0.0
    else:
        xy = [proj(lon, lat)[:2] for lon, lat in _desenrolar(pontos, lon0)]
        xs, ys = [p[0] for p in xy], [p[1] for p in xy]
        escala = min((dir_ - esq) / max(max(xs) - min(xs), 1e-9), (base - topo) / max(max(ys) - min(ys), 1e-9))
        meio_x, meio_y = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2

    def tela(anel) -> list:
        saida, visivel = [], False
        for lon, lat in _desenrolar(anel, lon0):
            x, y, v = proj(lon, lat)
            visivel |= v
            saida.append((cx + (x - meio_x) * escala, cy - (y - meio_y) * escala))
        return saida if visivel else []  # no globo, o que está todo do lado de trás não aparece

    def na_tela(pts) -> bool:
        if len(pts) < 3:
            return False
        xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
        return max(xs_) >= 0 and min(xs_) <= w and max(ys_) >= 0 and min(ys_) <= h

    img = Image.new("RGB", (w, h), MAR if tipo == "plana" else ESPACO)
    if tipo == "globo":
        ox, oy = cx - meio_x * escala, cy + meio_y * escala
        brilho = escala * 1.06
        ImageDraw.Draw(img).ellipse([ox - brilho, oy - brilho, ox + brilho, oy + brilho], fill=(40, 90, 150))
        img = img.filter(ImageFilter.GaussianBlur(18 * ESCALA))
        ImageDraw.Draw(img).ellipse([ox - escala, oy - escala, ox + escala, oy + escala], fill=MAR)
    d = ImageDraw.Draw(img)

    ocultos = {codigo(c) for c in spec.get("ocultar", [])}
    base_poligonos = []
    for c, item in dados()["paises"].items():
        if c in ocultos:
            continue
        for poligono in item["poligonos"]:
            externo = tela(poligono[0])
            if na_tela(externo):
                buracos = [b for b in (tela(a) for a in poligono[1:]) if len(b) >= 3]
                base_poligonos.append((_area_centro(poligono[0])[0], externo, buracos))
    base_poligonos.sort(key=lambda t: -t[0])  # os maiores primeiro: enclaves (Lesoto, Vaticano) ficam por cima
    for _, externo, _ in base_poligonos:
        d.polygon(externo, fill=TERRA)
    largura_linha = max(1, ESCALA)
    for _, externo, buracos in base_poligonos:
        for anel in [externo, *buracos]:
            d.line(anel + anel[:1], fill=FRONTEIRA, width=largura_linha)

    estados = dados()["estados"]
    usa_estados = spec.get("divisas") or any(
        codigo(c) in estados for c in [*spec.get("destacar", []), *[m["pais"] for m in spec.get("mover", [])]])
    if usa_estados and "BRA" not in ocultos:
        for item in estados.values():
            for poligono in item["poligonos"]:
                anel = tela(poligono[0])
                if na_tela(anel):
                    d.line(anel + anel[:1], fill=DIVISA, width=largura_linha)

    cores = iter(DESTAQUES * 4)
    for c in spec.get("destacar", []):
        cor = next(cores)
        mascara = Image.new("L", (w, h), 0)
        dm = ImageDraw.Draw(mascara)
        for poligono in lugar(c)["poligonos"]:
            externo = tela(poligono[0])
            if na_tela(externo):
                dm.polygon(externo, fill=255)
                for buraco in (tela(b) for b in poligono[1:]):
                    if len(buraco) >= 3:
                        dm.polygon(buraco, fill=0)
        img.paste(cor, mask=mascara)
    d = ImageDraw.Draw(img)

    if movidos:
        camada = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dc = ImageDraw.Draw(camada)
        contornos = []
        for poligonos, _ in movidos:
            cor = next(cores)
            for poligono in poligonos:
                externo = tela(poligono[0])
                if na_tela(externo):
                    dc.polygon(externo, fill=(*cor, 205))
                    contornos.append(externo)
        img = Image.alpha_composite(img.convert("RGBA"), camada).convert("RGB")
        d = ImageDraw.Draw(img)
        for anel in contornos:
            d.line(anel + anel[:1], fill=(255, 255, 255), width=2 * ESCALA)

    ocupado = [faixa_legenda]
    if reservar:
        fx, fy = 0.02 * w, 0.04 * h
        ocupado.append((reservar[0] * ESCALA - fx, reservar[1] * ESCALA - fy,
                        reservar[2] * ESCALA + fx, reservar[3] * ESCALA + fy))
    r = 12 * ESCALA  # no celular, menor que isso some
    for p in spec.get("pontos", []):
        alvo = tela([tuple(p["lonlat"])])
        if alvo:
            x, y = alvo[0]
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(0, 0, 0), width=3 * ESCALA)
            ocupado.append((x - r, y - r, x + r, y + r))
    folga_x, folga_y = 0.06 * w, 0.06 * h
    for texto, lon, lat, acima, item in _rotulos(spec, movidos):
        alvo = tela([(lon, lat)])
        ancora = alvo[0] if alvo else None
        if item is not None and (ancora is None or not (folga_x <= ancora[0] <= w - folga_x
                                                        and folga_y <= ancora[1] <= h - folga_y)):
            ancora = _centro_visivel(item, tela, na_tela, w, h)  # o ponto do nome ficou fora da vista
        if ancora:
            _escrever(d, texto, *ancora, w, h, acima, ocupado)
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, optimize=True)
    return destino


def _centro_visivel(item: dict, tela, na_tela, w: int, h: int) -> tuple[float, float] | None:
    """Um ponto dentro da parte do lugar que aparece na tela (para o nome não cair no mar)."""
    f = 8
    m = Image.new("L", (w // f, h // f), 0)
    dm = ImageDraw.Draw(m)
    for poligono in item["poligonos"]:
        externo = tela(poligono[0])
        if na_tela(externo):
            dm.polygon([(x / f, y / f) for x, y in externo], fill=255)
    largura = m.size[0]
    pts = [(i % largura, i // largura) for i, v in enumerate(m.tobytes()) if v]
    if not pts:
        return None
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    if not m.getpixel((int(mx), int(my))):
        mx, my = min(pts, key=lambda p: (p[0] - mx) ** 2 + (p[1] - my) ** 2)
    return mx * f, my * f


def _cruza(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _escrever(d: ImageDraw.ImageDraw, texto: str, x: float, y: float, w: int, h: int, acima: bool,
              ocupado: list) -> bool:
    """Escreve o nome perto de (x, y) sem cobrir outro nome, um marcador ou a faixa das legendas."""
    tamanho = int(min(54, 900 / (0.62 * max(len(texto), 1))) * ESCALA)
    fonte = ImageFont.truetype(str(FONTE), tamanho)
    borda = max(2, tamanho // 9)
    x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=fonte, stroke_width=borda)
    tw, th = x1 - x0, y1 - y0
    folga = 16 * ESCALA
    if acima:  # nome de um ponto: acima, abaixo, à direita ou à esquerda do marcador
        candidatos = [(x - tw / 2, y - th - folga), (x - tw / 2, y + folga),
                      (x + folga, y - th / 2), (x - tw - folga, y - th / 2),
                      (x + folga, y - th - folga), (x - tw - folga, y - th - folga),
                      (x + folga, y + folga), (x - tw - folga, y + folga)]
    else:
        candidatos = [(x - tw / 2, y - th / 2 + k * th * 1.15) for k in (0, -1, 1, -2, 2)]
    margem = 40 * ESCALA
    for px, py in candidatos:
        px, py = min(max(px, margem), w - margem - tw), min(max(py, margem), h - margem - th)
        caixa = (px, py, px + tw, py + th)
        if not any(_cruza(caixa, o) for o in ocupado):
            d.text((px - x0, py - y0), texto, font=fonte, fill=(255, 255, 255), stroke_width=borda,
                   stroke_fill=(0, 0, 0))
            ocupado.append(caixa)
            return True
    return False
