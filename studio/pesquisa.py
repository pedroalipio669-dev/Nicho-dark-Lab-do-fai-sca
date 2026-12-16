"""Pesquisa de nichos: quais temas de vídeos curtos estão bombando em cada mercado.

Usa a YouTube Data API v3 (chave gratuita do Google Cloud). Para cada nicho e mercado,
busca os Shorts mais vistos dos últimos N dias e mede:

- demanda: mediana de views por dia desses vídeos;
- abertura: quanto do topo vem de canais pequenos e novos (dá para um canal novo entrar?);
- viralidade: views em relação ao número de inscritos do canal;
- diversidade: o topo não é dominado por poucos canais;
- monetização: estimativa de quanto o mercado paga por mil views.
"""
from __future__ import annotations

import csv
import json
import math
import re
import statistics
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .config import DADOS
from .util import ErroAPI, agora, chave, data_iso, http

API = "https://www.googleapis.com/youtube/v3"
CUSTO = {"search": 100, "videos": 1, "channels": 1}
LIMITE_SHORTS_SEG = 180
ESCRITA_LATINA = {"pt", "en", "es", "fr", "it", "de"}
# Buscas em inglês trazem muitos Shorts da Índia em hindi escrito com letras latinas e marcados como inglês.
HINDI_LATINO = frozenset(
    "hai hain hota hoti hote kyun kyu kya nahi nahin aisa aise kaise bhi wala wali waale wale mein ko se "
    "ki ke ka hogyi jata jaata karte karo kar par liye pehle saal".split())


def duracao_seg(iso: str) -> int:
    """Converte a duração do YouTube ('PT1M5S') em segundos (65)."""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x) if x else 0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


class ClienteYouTube:
    def __init__(self, cota_max: int):
        self.sessao = requests.Session()
        self.sessao.headers["X-Goog-Api-Key"] = chave("YOUTUBE_API_KEY")
        self.cota_max = cota_max
        self.gasto = 0

    def _get(self, recurso: str, **params) -> dict:
        custo = CUSTO[recurso]
        if self.gasto + custo > self.cota_max:
            raise ErroAPI(f"A pesquisa passaria de {self.cota_max} unidades da cota diária. "
                          "Reduza nichos ou mercados, ou rode o restante amanhã.")
        r = http("GET", f"{API}/{recurso}", sessao=self.sessao, params=params)
        self.gasto += custo
        return r.json()

    def buscar_shorts(self, consulta: str, idioma: str, regiao: str, desde: str, quantidade: int) -> list[str]:
        dados = self._get("search", part="id", type="video", videoDuration="short",
                          order="viewCount", q=consulta, relevanceLanguage=idioma,
                          regionCode=regiao, publishedAfter=desde, maxResults=min(quantidade, 50))
        return [i["id"]["videoId"] for i in dados.get("items", []) if i.get("id", {}).get("videoId")]

    def videos(self, ids: list[str]) -> list[dict]:
        saida = []
        for i in range(0, len(ids), 50):
            dados = self._get("videos", part="snippet,statistics,contentDetails",
                              id=",".join(ids[i:i + 50]), maxResults=50)
            saida += dados.get("items", [])
        return saida

    def canais(self, ids: list[str]) -> dict[str, dict]:
        saida = {}
        for i in range(0, len(ids), 50):
            dados = self._get("channels", part="snippet,statistics", id=",".join(ids[i:i + 50]), maxResults=50)
            for c in dados.get("items", []):
                saida[c["id"]] = c
        return saida


def idioma_marcado(snippet: dict) -> str:
    """Idioma que o criador marcou no vídeo (o do áudio; sem ele, o do título), sem a região: 'pt-BR' → 'pt'."""
    for campo in ("defaultAudioLanguage", "defaultLanguage"):
        base = (snippet.get(campo) or "").lower().split("-")[0]
        if base and base not in ("zxx", "und"):   # zxx: sem fala; und: indefinido
            return base
    return ""


def no_idioma(snippet: dict, idioma: str) -> bool:
    """O vídeo é do idioma do mercado? A busca do YouTube só prefere o idioma pedido, não filtra."""
    idioma = idioma.lower().split("-")[0]
    marcado = idioma_marcado(snippet)
    if marcado and marcado != idioma:
        return False
    titulo = snippet.get("title", "")
    if idioma in ESCRITA_LATINA:
        letras = [c for c in titulo if c.isalpha()]
        if sum(not unicodedata.name(c, "").startswith("LATIN") for c in letras) > 0.2 * len(letras):
            return False
    if idioma == "en" and len(set(re.findall(r"[a-z]+", titulo.lower())) & HINDI_LATINO) >= 2:
        return False
    return True


def resumir(videos: list[dict], canais: dict[str, dict], cfg_pesquisa: dict, momento,
            idioma: str | None = None) -> dict | None:
    """Métricas de um nicho num mercado, a partir dos vídeos e canais da API.

    Com `idioma`, só entram os vídeos desse idioma; os outros são contados em `fora_do_idioma`.
    """
    pequeno = cfg_pesquisa.get("canal_pequeno_max_inscritos", 10_000)
    novo = cfg_pesquisa.get("canal_novo_max_dias", 180)
    linhas, fora = [], 0
    for v in videos:
        if duracao_seg(v.get("contentDetails", {}).get("duration", "")) > LIMITE_SHORTS_SEG:
            continue
        if idioma and not no_idioma(v["snippet"], idioma):
            fora += 1
            continue
        st = v.get("statistics", {})
        views = int(st.get("viewCount", 0))
        dias = max((momento - data_iso(v["snippet"]["publishedAt"])).total_seconds() / 86400, 0.5)
        canal = canais.get(v["snippet"]["channelId"], {})
        cst = canal.get("statistics", {})
        oculto = cst.get("hiddenSubscriberCount") or "subscriberCount" not in cst
        criado = canal.get("snippet", {}).get("publishedAt")
        linhas.append({
            "id": v["id"],
            "titulo": v["snippet"].get("title", ""),
            "canal": v["snippet"].get("channelTitle", ""),
            "canal_id": v["snippet"]["channelId"],
            "views": views,
            "views_dia": views / dias,
            "likes": int(st.get("likeCount", 0)),
            "comentarios": int(st.get("commentCount", 0)),
            "inscritos": None if oculto else int(cst["subscriberCount"]),
            "idade_canal_dias": (momento - data_iso(criado)).days if criado else None,
        })
    if not linhas:
        return None

    com_insc = [l for l in linhas if l["inscritos"] is not None]
    com_idade = [l for l in linhas if l["idade_canal_dias"] is not None]

    def fracao(itens, condicao):
        return sum(1 for x in itens if condicao(x)) / len(itens) if itens else 0.0

    viral = [min(l["views"] / max(l["inscritos"], 100), 1000) for l in com_insc]
    engaj = [(l["likes"] + l["comentarios"]) / l["views"] for l in linhas if l["views"] > 0]
    pequenos = sorted((l for l in com_insc if l["inscritos"] < pequeno), key=lambda l: -l["views_dia"])
    return {
        "videos": len(linhas),
        "fora_do_idioma": fora,
        "mediana_views": statistics.median(l["views"] for l in linhas),
        "mediana_views_dia": statistics.median(l["views_dia"] for l in linhas),
        "pct_canais_pequenos": fracao(com_insc, lambda l: l["inscritos"] < pequeno),
        "pct_canais_novos": fracao(com_idade, lambda l: l["idade_canal_dias"] < novo),
        "mediana_viralidade": statistics.median(viral) if viral else 0.0,
        "diversidade": len({l["canal_id"] for l in linhas}) / len(linhas),
        "engajamento": statistics.median(engaj) if engaj else 0.0,
        "exemplos": [{k: l[k] for k in ("id", "titulo", "canal", "views", "inscritos", "idade_canal_dias")}
                     for l in pequenos[:3]],
    }


def _normalizar(valores: list[float]) -> list[float]:
    lo, hi = min(valores), max(valores)
    return [0.5 if hi == lo else (v - lo) / (hi - lo) for v in valores]


def pontuar(resultados: list[dict], pesos: dict) -> list[dict]:
    """Dá a cada combinação nicho × mercado uma nota de 0 a 100 e ordena da melhor para a pior."""
    if not resultados:
        return []
    demanda = _normalizar([math.log10(1 + r["mediana_views_dia"]) for r in resultados])
    viralidade = _normalizar([math.log10(1 + r["mediana_viralidade"]) for r in resultados])
    monetizacao = _normalizar([math.log10(r["rpm_shorts"] * 1000) for r in resultados])
    total = sum(pesos.values()) or 1
    for r, d, v, m in zip(resultados, demanda, viralidade, monetizacao):
        comp = {
            "demanda": d,
            "abertura": 0.6 * r["pct_canais_pequenos"] + 0.4 * r["pct_canais_novos"],
            "viralidade": v,
            "diversidade": r["diversidade"],
            "monetizacao": m,
        }
        r["componentes"] = {k: round(x, 3) for k, x in comp.items()}
        r["nota"] = round(100 * sum(pesos.get(k, 0) * comp[k] for k in comp) / total, 1)
        # quanto um vídeo do topo renderia em 30 dias no ritmo atual (só a parte de anúncios)
        r["receita_30d_video_topo_us"] = r["mediana_views_dia"] * 30 * r["rpm_shorts"] / 1000
    return sorted(resultados, key=lambda r: -r["nota"])


def ranking_mercados(pontuados: list[dict], top: int = 5) -> list[dict]:
    """Compara mercados pela nota média dos seus melhores nichos."""
    por_mercado = defaultdict(list)
    for r in pontuados:
        por_mercado[r["mercado"]].append(r)
    saida = []
    for mercado, rs in por_mercado.items():
        melhores = sorted(rs, key=lambda r: -r["nota"])[:top]
        fora = sum(r.get("fora_do_idioma", 0) for r in rs)
        saida.append({
            "mercado": mercado,
            "nota_media_top": round(statistics.mean(r["nota"] for r in melhores), 1),
            "rpm_shorts": melhores[0]["rpm_shorts"],
            "melhores_nichos": [r["nicho"] for r in melhores],
            "pct_fora_do_idioma": fora / (fora + sum(r["videos"] for r in rs)),
        })
    return sorted(saida, key=lambda m: -m["nota_media_top"])


# --- relatório -------------------------------------------------------------------------

def fmt_num(n: float) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mi".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.1f} mil".replace(".", ",")
    return f"{n:.0f}"


def fmt_pct(x: float) -> str:
    return f"{x * 100:.0f}%"


def escrever_relatorio(pontuados: list[dict], mercados: list[dict], momento, gasto: int | None,
                      cfg_pesquisa: dict, recalculado_em=None) -> str:
    cota = f" Cota usada: {gasto} unidades." if gasto is not None else ""
    linhas = [
        f"# Pesquisa de nichos: {momento:%Y-%m-%d}",
        "",
        f"Shorts publicados nos últimos {cfg_pesquisa['janela_dias']} dias, os "
        f"{cfg_pesquisa['videos_por_busca']} mais vistos por busca. Só entram os vídeos no idioma de cada "
        f"mercado.{cota}",
    ]
    if recalculado_em:
        linhas.append(f"Recalculado em {recalculado_em:%Y-%m-%d} com os dados já baixados, sem gastar cota.")
    linhas += [
        "",
        "## Mercado recomendado",
        "",
        "| Mercado | Nota média dos 5 melhores nichos | US$ por mil views (estimativa) | Melhores nichos | "
        "Vídeos de outro idioma descartados |",
        "|---|---|---|---|---|",
    ]
    for m in mercados:
        linhas.append(f"| {m['mercado']} | {m['nota_media_top']} | {m['rpm_shorts']:.3f} | "
                      f"{', '.join(m['melhores_nichos'][:3])} | {fmt_pct(m.get('pct_fora_do_idioma', 0))} |")
    if mercados:
        linhas += ["", f"**Recomendação:** {mercados[0]['mercado']}, começando por "
                       f"**{mercados[0]['melhores_nichos'][0]}**."]
    linhas += [
        "",
        "## As 15 melhores combinações",
        "",
        "| # | Nicho | Mercado | Nota | Views/dia (mediana) | Canais pequenos | Canais novos | "
        "Views ÷ inscritos | Um vídeo do topo em 30 dias |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(pontuados[:15], 1):
        aviso = " ⚠️" if r.get("sensivel") else ""
        linhas.append(
            f"| {i} | {r['nome']}{aviso} | {r['mercado']} | {r['nota']} | {fmt_num(r['mediana_views_dia'])} | "
            f"{fmt_pct(r['pct_canais_pequenos'])} | {fmt_pct(r['pct_canais_novos'])} | "
            f"{r['mediana_viralidade']:.1f}x | US$ {r['receita_30d_video_topo_us']:.2f} |")
    linhas += ["", "## Provas: canais pequenos que estão bombando", ""]
    for r in pontuados[:5]:
        linhas.append(f"### {r['nome']} · {r['mercado']} (nota {r['nota']})")
        if not r["exemplos"]:
            linhas.append("- Nenhum canal pequeno no topo desta busca.")
        for e in r["exemplos"]:
            idade = f", criado há {e['idade_canal_dias']} dias" if e.get("idade_canal_dias") is not None else ""
            linhas.append(f"- [{e['titulo']}](https://youtube.com/shorts/{e['id']}) · {fmt_num(e['views'])} views, "
                          f"canal com {fmt_num(e['inscritos'])} inscritos{idade}")
        linhas.append("")
    linhas += [
        "## Como ler",
        "",
        "- **Nota (0 a 100):** soma ponderada de demanda, abertura, viralidade, diversidade e monetização "
        "(pesos no `config.toml`).",
        "- **Canais pequenos / novos:** fatia do topo vinda de canais com menos de "
        f"{cfg_pesquisa['canal_pequeno_max_inscritos']} inscritos / criados há menos de "
        f"{cfg_pesquisa['canal_novo_max_dias']} dias. Quanto maior, mais fácil para um canal novo entrar.",
        "- **Um vídeo do topo em 30 dias:** só receita de anúncios do Shorts, no ritmo atual de views. "
        "Não inclui TikTok, afiliados ou outras fontes.",
        "- **⚠️** tema em que o YouTube é mais rígido (finanças, terror); exige cuidado extra com fatos e tom.",
        "- **Idioma:** a busca do YouTube só prefere o idioma pedido. Ficam de fora os vídeos que o criador marcou "
        "com outro idioma e os de título em outra escrita (ou em hindi com letras latinas, nas buscas em inglês).",
        "- Dados só do YouTube Shorts. Complete com tendências do TikTok e do Instagram antes de decidir.",
    ]
    return "\n".join(linhas) + "\n"


def rodar(cfg: dict, nichos: list[dict], *, mercados: list[str] | None = None,
          filtro_nichos: list[str] | None = None, simular: bool = False):
    p = cfg["pesquisa"]
    mercs = [m for m in p["mercados"] if not mercados or m["codigo"] in mercados]
    nichs = [n for n in nichos if not filtro_nichos or n["id"] in filtro_nichos]
    k = p.get("consultas_por_nicho", 1)
    buscas = sum(len(n.get(m["idioma"], [])[:k]) for n in nichs for m in mercs)
    estimativa = buscas * CUSTO["search"] + 2 * len(nichs) * len(mercs)
    if simular:
        return {"nichos": len(nichs), "mercados": len(mercs), "buscas": buscas, "unidades_estimadas": estimativa}
    if estimativa > p["cota_max"]:
        raise ErroAPI(f"Estimativa de {estimativa} unidades passa do limite de {p['cota_max']}.")

    cliente = ClienteYouTube(p["cota_max"])
    momento = agora()
    desde = (momento - timedelta(days=p["janela_dias"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    bruto = {}
    for n in nichs:
        for m in mercs:
            ids = []
            for consulta in n.get(m["idioma"], [])[:k]:
                ids += cliente.buscar_shorts(consulta, m["idioma"], m["regiao"], desde, p["videos_por_busca"])
            ids = list(dict.fromkeys(ids))
            if not ids:
                continue
            videos = cliente.videos(ids)
            canais = cliente.canais(sorted({v["snippet"]["channelId"] for v in videos}))
            bruto[f"{n['id']}|{m['codigo']}"] = {"videos": videos, "canais": canais}
            print(f"  {n['id']:<16} {m['codigo']}: {len(ids)} vídeos (cota usada: {cliente.gasto})", flush=True)

    pasta = DADOS / "pesquisa" / f"{momento:%Y-%m-%d}"
    pasta.mkdir(parents=True, exist_ok=True)
    meta = {"momento": momento.isoformat(timespec="seconds"), "gasto": cliente.gasto}
    (pasta / "bruto.json").write_text(json.dumps({"_meta": meta, **bruto}, ensure_ascii=False), encoding="utf-8")
    return _analisar_e_salvar(pasta, bruto, p, nichs, momento, cliente.gasto)


def reprocessar(cfg: dict, nichos: list[dict], data: str, *, mercados: list[str] | None = None,
                filtro_nichos: list[str] | None = None) -> Path:
    """Refaz as contas de uma pesquisa já baixada (data/pesquisa/<data>/bruto.json do canal), sem gastar cota."""
    pasta = DADOS / "pesquisa" / data
    arquivo = pasta / "bruto.json"
    if not arquivo.exists():
        raise ErroAPI(f"Não achei {arquivo}. Ele fica só na máquina onde a pesquisa rodou (não vai para o git).")
    bruto = json.loads(arquivo.read_text(encoding="utf-8"))
    meta = bruto.pop("_meta", {})
    momento = (data_iso(meta["momento"]) if meta.get("momento")
               else datetime.fromtimestamp(arquivo.stat().st_mtime, timezone.utc))
    bruto = {chave_busca: dados for chave_busca, dados in bruto.items()
             if (not filtro_nichos or chave_busca.split("|")[0] in filtro_nichos)
             and (not mercados or chave_busca.split("|")[1] in mercados)}
    return _analisar_e_salvar(pasta, bruto, cfg["pesquisa"], nichos, momento, meta.get("gasto"),
                              recalculado_em=agora())


def _analisar_e_salvar(pasta: Path, bruto: dict, p: dict, nichos: list[dict], momento, gasto: int | None,
                       recalculado_em=None) -> Path:
    por_nicho = {n["id"]: n for n in nichos}
    por_mercado = {m["codigo"]: m for m in p["mercados"]}
    resultados = []
    for chave_busca, dados in bruto.items():
        nicho_id, _, codigo = chave_busca.partition("|")
        n, m = por_nicho.get(nicho_id), por_mercado.get(codigo)
        if not n or not m:
            continue
        resumo = resumir(dados["videos"], dados["canais"], p, momento, idioma=m["idioma"])
        if resumo:
            resultados.append({"nicho": n["id"], "nome": n["nome"], "mercado": m["codigo"],
                               "rpm_shorts": m["rpm_shorts"], "sensivel": n.get("sensivel", False), **resumo})

    pontuados = pontuar(resultados, p["pesos"])
    mercados_rank = ranking_mercados(pontuados)
    (pasta / "resultados.json").write_text(
        json.dumps({"mercados": mercados_rank, "combinacoes": pontuados}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    campos = ["nicho", "mercado", "nota", "videos", "fora_do_idioma", "mediana_views", "mediana_views_dia", "pct_canais_pequenos",
              "pct_canais_novos", "mediana_viralidade", "diversidade", "engajamento", "rpm_shorts",
              "receita_30d_video_topo_us", "sensivel"]
    with open(pasta / "resultados.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(pontuados)
    relatorio = pasta / "relatorio.md"
    relatorio.write_text(escrever_relatorio(pontuados, mercados_rank, momento, gasto, p, recalculado_em),
                         encoding="utf-8")
    return relatorio
