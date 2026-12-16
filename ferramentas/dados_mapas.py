"""Gera assets/mapas/natural-earth-50m.json.gz, os contornos usados pelos mapas dos vídeos.

Fonte: Natural Earth (naturalearthdata.com), escala 1:50 milhões, em domínio público.
Países (admin 0) com nome em português e os 27 estados do Brasil (admin 1).

Uso, da raiz do projeto: python3 ferramentas/dados_mapas.py
Só precisa rodar de novo para atualizar a versão do Natural Earth.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import requests

VERSAO = "v5.1.2"
BASE = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{VERSAO}/geojson"
DESTINO = Path(__file__).resolve().parent.parent / "assets" / "mapas" / "natural-earth-50m.json.gz"
CASAS = 3  # 0,001 grau ≈ 110 m: mais que suficiente para a escala 1:50 milhões
# O Natural Earth usa a grafia de Portugal em alguns nomes; o canal fala com o Brasil.
NOMES_BR = {
    "ARM": "Armênia", "BEN": "Benin", "BLM": "São Bartolomeu", "CYM": "Ilhas Cayman",
    "CYN": "Chipre do Norte", "CZE": "Tchéquia", "DJI": "Djibuti", "EST": "Estônia", "FRO": "Ilhas Faroé",
    "IRL": "Irlanda", "IRN": "Irã", "KAS": "Geleira de Siachen", "KEN": "Quênia", "LVA": "Letônia",
    "MCO": "Mônaco", "MDG": "Madagascar", "MKD": "Macedônia do Norte", "MUS": "Maurício",
    "NCL": "Nova Caledônia", "POL": "Polônia", "ROU": "Romênia", "SAH": "Saara Ocidental",
    "SVN": "Eslovênia", "VNM": "Vietnã", "YEM": "Iêmen", "BR-DF": "Distrito Federal",
}


def baixar(nome: str) -> dict:
    r = requests.get(f"{BASE}/{nome}.geojson", timeout=180)
    r.raise_for_status()
    return r.json()


def _anel(coords: list) -> list:
    saida = []
    for lon, lat, *_ in coords:
        p = [round(lon, CASAS), round(lat, CASAS)]
        if not saida or p != saida[-1]:
            saida.append(p)
    return saida


def poligonos(geometria: dict) -> list:
    """Lista de polígonos; cada um é [contorno externo, buracos...]."""
    if geometria["type"] == "Polygon":
        partes = [geometria["coordinates"]]
    elif geometria["type"] == "MultiPolygon":
        partes = geometria["coordinates"]
    else:
        raise ValueError(f"geometria inesperada: {geometria['type']}")
    return [[_anel(anel) for anel in p] for p in partes]


def main() -> None:
    paises, apelidos = {}, {}
    for f in baixar("ne_50m_admin_0_countries")["features"]:
        p = f["properties"]
        codigo = p["ADM0_A3"]
        if codigo in paises:
            raise SystemExit(f"código repetido no Natural Earth: {codigo}")
        paises[codigo] = {
            "nome": NOMES_BR.get(codigo) or p.get("NAME_PT") or p["NAME"],
            "nome_en": p["NAME"],
            "rotulo": [round(p["LABEL_X"], CASAS), round(p["LABEL_Y"], CASAS)],
            "poligonos": poligonos(f["geometry"]),
        }
        for iso in (p.get("ISO_A3"), p.get("ISO_A3_EH")):
            if iso and iso != "-99" and iso != codigo:
                apelidos[iso] = codigo
    estados = {}
    for f in baixar("ne_50m_admin_1_states_provinces")["features"]:
        p = f["properties"]
        if p.get("adm0_a3") != "BRA":
            continue
        estados[p["iso_3166_2"]] = {
            "nome": NOMES_BR.get(p["iso_3166_2"]) or p.get("name_pt") or p["name"],
            "pais": "BRA",
            "rotulo": [round(p["longitude"], CASAS), round(p["latitude"], CASAS)],
            "poligonos": poligonos(f["geometry"]),
        }
    if len(estados) != 27:
        raise SystemExit(f"esperava 27 estados do Brasil, vieram {len(estados)}")
    dados = {
        "fonte": f"Natural Earth 1:50m {VERSAO}, domínio público (naturalearthdata.com)",
        "paises": paises,
        "apelidos": {k: v for k, v in apelidos.items() if k not in paises},
        "estados": estados,
    }
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(DESTINO, "wt", encoding="utf-8", compresslevel=9) as saida:
        json.dump(dados, saida, ensure_ascii=False, separators=(",", ":"))
    print(f"{DESTINO}: {len(paises)} países, {len(estados)} estados, {DESTINO.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
