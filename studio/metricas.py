"""Coleta de métricas por vídeo e plataforma.

- Buffer ou Upload-Post (o serviço que publicou o vídeo): views, curtidas, comentários,
  compartilhamentos e salvamentos nas três redes. O Buffer traz também o tempo médio assistido no
  TikTok e no Instagram.
- Windsor.ai (conector do Claude): métricas detalhadas do YouTube, como retenção. O agente
  busca os dados pelo conector e grava com `registrar-youtube`.
"""
from __future__ import annotations

import csv
import json

from . import buffer
from .config import DADOS
from .publicacao import API, aplicar_status_buffer, atualizar_status, cabecalho, servico
from .util import ErroAPI, agora, agora_iso, data_iso, http, ler_registro

ARQUIVO = DADOS / "metricas.csv"
COLUNAS = ["video_id", "plataforma", "coletado_em", "horas_desde_publicacao", "views", "likes", "comentarios",
           "compartilhamentos", "salvamentos", "retencao_media_pct", "duracao_media_vista_s",
           "inscritos_ganhos", "fonte", "extras"]
SINONIMOS = {
    "views": ("views", "view_count", "video_views", "plays", "play_count"),
    "likes": ("likes", "like_count", "reactions"),
    "comentarios": ("comments", "comment_count"),
    "compartilhamentos": ("shares", "share_count"),
    "salvamentos": ("saves", "saved", "save_count", "bookmarks"),
}


def _numero(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _primeiro(dados: dict, nomes: tuple) -> float | None:
    for n in nomes:
        if _numero(dados.get(n)) is not None:
            return _numero(dados[n])
    return None


def _horas_desde(momento: str | None) -> float | None:
    if not momento:
        return None
    return round((agora() - data_iso(momento)).total_seconds() / 3600, 1)


def _horas(reg: dict) -> float | None:
    return _horas_desde(reg.get("publicado_em"))


def anexar(linhas: list[dict]) -> None:
    if not linhas:
        return
    novo = not ARQUIVO.exists()
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    with open(ARQUIVO, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS, extrasaction="ignore")
        if novo:
            w.writeheader()
        w.writerows(linhas)


def ler() -> list[dict]:
    if not ARQUIVO.exists():
        return []
    with open(ARQUIVO, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def linha_upload_post(reg: dict, plataforma: str, info: dict) -> dict | None:
    pm = info.get("post_metrics") or {}
    if not pm:
        return None
    views = _primeiro(pm, SINONIMOS["views"])
    if views is None and info.get("primary_impressions_field"):
        views = _numero(pm.get(info["primary_impressions_field"]))
    return {
        "video_id": reg["id"], "plataforma": plataforma, "coletado_em": agora_iso(),
        "horas_desde_publicacao": _horas(reg), "views": views,
        "likes": _primeiro(pm, SINONIMOS["likes"]), "comentarios": _primeiro(pm, SINONIMOS["comentarios"]),
        "compartilhamentos": _primeiro(pm, SINONIMOS["compartilhamentos"]),
        "salvamentos": _primeiro(pm, SINONIMOS["salvamentos"]), "fonte": "upload-post",
        "extras": json.dumps({k: v for k, v in pm.items() if isinstance(v, (int, float))}, ensure_ascii=False),
    }


def metricas_por_rede(pub: dict, perfil: str) -> dict:
    """Métricas de cada rede: pelo request_id do envio ou, em posts agendados (que só têm job_id),
    pelo id do post em cada rede."""
    if pub.get("request_id"):
        dados = http("GET", f"{API}/uploadposts/post-analytics/{pub['request_id']}", headers=cabecalho()).json()
        return dados.get("platforms") or {}
    redes = {}
    for plataforma, res in (pub.get("resultados") or {}).items():
        if res and res.get("platform_post_id"):
            dados = http("GET", f"{API}/uploadposts/post-analytics", headers=cabecalho(),
                         params={"platform_post_id": res["platform_post_id"], "platform": plataforma,
                                 "user": perfil}).json()
            redes.update(dados.get("platforms") or {})
    return redes


# Métricas do Buffer: tipo de métrica -> coluna do CSV (a primeira que vier, na ordem)
METRICAS_BUFFER = {
    "views": ("views",),
    "likes": ("likes", "reactions"),
    "comentarios": ("comments",),
    "compartilhamentos": ("shares",),
    "salvamentos": ("saves",),
    "inscritos_ganhos": ("follows",),
    "duracao_media_vista_s": ("averageTimeWatched",),  # segundos; o Buffer só traz no TikTok e no Instagram
}
# O Buffer para de atualizar as métricas de um post 30 dias depois do envio (90 no YouTube)
JANELA_BUFFER_DIAS = {"youtube": 91}
JANELA_BUFFER_PADRAO = 31


def linha_buffer(reg: dict, rede: str, post: dict) -> dict | None:
    valores = {}
    for m in post.get("metrics") or []:
        if m.get("type") and _numero(m.get("value")) is not None:
            valores[str(m["type"])] = _numero(m["value"])
    if not valores:
        return None
    usados, linha = set(), {}
    for coluna, tipos in METRICAS_BUFFER.items():
        tipo = next((t for t in tipos if t in valores), None)
        linha[coluna] = valores.get(tipo) if tipo else None
        usados.add(tipo)
    media, duracao = linha["duracao_media_vista_s"], _numero(reg.get("duracao_seg"))
    linha.update({
        "video_id": reg["id"], "plataforma": rede, "coletado_em": agora_iso(),
        "horas_desde_publicacao": _horas_desde(post.get("sentAt") or reg.get("publicado_em")),
        "retencao_media_pct": round(100 * media / duracao, 1) if media and duracao else None,
        "fonte": "buffer",
        "extras": json.dumps({k: v for k, v in valores.items() if k not in usados}, ensure_ascii=False),
    })
    return linha


def linhas_buffer(regs: list[dict]) -> list[dict]:
    """Situação e métricas de todos os posts no Buffer numa consulta só (em lotes); devolve as leituras novas."""
    recentes = [r for r in regs if (_horas(r) or 0) <= 24 * max(JANELA_BUFFER_DIAS.values())]
    ids = [pid for r in recentes for pid in ((r.get("publicacao") or {}).get("posts") or {}).values()]
    if not ids:
        return []
    achados = buffer.posts(ids, metricas=True)
    linhas = []
    for reg in recentes:
        reg = aplicar_status_buffer(reg, achados)
        if reg.get("status") != "publicado":
            continue
        for rede, res in (reg["publicacao"].get("resultados") or {}).items():
            post = achados.get(res.get("post_id")) or {}
            janela = 24 * JANELA_BUFFER_DIAS.get(rede, JANELA_BUFFER_PADRAO)
            if post.get("status") != "sent" or (_horas_desde(post.get("sentAt")) or 0) > janela:
                continue
            linha = linha_buffer(reg, rede, post)
            if linha:
                linhas.append(linha)
    return linhas


def coletar(cfg: dict) -> tuple[int, list[str]]:
    """Busca as métricas de todos os vídeos publicados e acrescenta uma leitura no CSV.

    Devolve o número de leituras novas e a lista de vídeos que falharam (os outros seguem).
    """
    perfil = cfg["publicacao"].get("perfil", "")
    linhas, falhas, do_buffer = [], [], []
    for reg in ler_registro():
        if reg.get("status") not in ("publicado", "agendado"):
            continue
        if (reg.get("publicacao") or {}).get("servico") == "buffer":
            do_buffer.append(reg)
            continue
        try:
            pub = reg.get("publicacao") or {}
            resultados = pub.get("resultados") or {}
            # o TikTok só libera o id do post depois da moderação (até 24 h)
            sem_id = any(r and r.get("success") and not r.get("platform_post_id") for r in resultados.values())
            if reg["status"] == "agendado" or not resultados or sem_id:
                reg = atualizar_status(reg["id"])
                pub = reg.get("publicacao") or {}
            if reg.get("status") != "publicado":
                continue
            for plataforma, info in metricas_por_rede(pub, perfil).items():
                linha = linha_upload_post(reg, plataforma, info or {})
                if linha:
                    linhas.append(linha)
        except ErroAPI as e:
            falhas.append(f"{reg['id']}: {e}")
    if do_buffer:
        try:
            linhas += linhas_buffer(do_buffer)
        except ErroAPI as e:
            falhas.append(f"vídeos do Buffer: {e}")
    anexar(linhas)
    n = len(linhas)
    if servico(cfg) == "upload-post" and cfg.get("metricas", {}).get("retencao_pelo_upload_post", True):
        try:
            extra, obs = retencao_youtube(cfg)
            n += extra
            if obs:
                falhas.append(obs)
        except ErroAPI as e:
            falhas.append(f"retenção do YouTube: {e}")
    return n, falhas


def videos_do_youtube() -> dict[str, dict]:
    """id do vídeo no YouTube -> registro, para os vídeos publicados por este projeto."""
    saida = {}
    for reg in ler_registro():
        res = (((reg.get("publicacao") or {}).get("resultados") or {}).get("youtube") or {})
        if res.get("platform_post_id"):
            saida[res["platform_post_id"]] = reg
    return saida


def retencao_youtube(cfg: dict) -> tuple[int, str]:
    """Retenção do YouTube pelo relatório de YouTube Analytics do Upload-Post (alternativa ao Windsor).

    O Upload-Post ainda está liberando esse recurso (responde 503 enquanto não estiver ativo) e o
    plano pago dá 20 consultas por dia; aqui é uma consulta por coleta. Devolve (leituras, observação).
    """
    videos = videos_do_youtube()
    if not videos:
        return 0, ""
    inicio = min((r.get("publicado_em") or agora_iso())[:10] for r in videos.values())
    params = {"user": cfg["publicacao"].get("perfil", ""), "start_date": inicio, "end_date": agora_iso()[:10],
              "dimensions": "video", "filters": "video==" + ",".join(list(videos)[:500]),
              "metrics": "views,likes,comments,shares,averageViewPercentage,averageViewDuration,subscribersGained",
              "sort": "-views", "max_results": 200}
    try:
        dados = http("GET", f"{API}/uploadposts/youtube/analytics/query", headers=cabecalho(), params=params,
                     tentativas=1).json()
    except ErroAPI as e:
        if any(c in str(e) for c in ("HTTP 503", "HTTP 403", "HTTP 402")):
            return 0, "retenção do YouTube pelo Upload-Post indisponível (recurso não liberado ou fora do plano)"
        raise
    nomes = [c.get("name") for c in dados.get("column_headers") or []]
    traducao = {"averageViewPercentage": "average_view_percentage", "averageViewDuration": "average_view_duration",
                "subscribersGained": "subscribers_gained"}
    linhas = [{traducao.get(n, n): v for n, v in zip(nomes, row)} for row in dados.get("rows") or []]
    return registrar_youtube(linhas, fonte="youtube-analytics"), ""


def registrar_youtube(linhas_windsor: list[dict], fonte: str = "windsor") -> int:
    """Grava as linhas do Windsor (get_data do conector youtube, agregadas por vídeo).

    Campos esperados: video, views, likes, comments, shares, average_view_percentage,
    average_view_duration, subscribers_gained e, se vier, engaged_views.
    """
    por_id_youtube = videos_do_youtube()
    linhas = []
    for l in linhas_windsor:
        reg = por_id_youtube.get(str(l.get("video")))
        if not reg:
            continue
        linhas.append({
            "video_id": reg["id"], "plataforma": "youtube", "coletado_em": agora_iso(),
            "horas_desde_publicacao": _horas(reg), "views": _numero(l.get("views")),
            "likes": _numero(l.get("likes")), "comentarios": _numero(l.get("comments")),
            "compartilhamentos": _numero(l.get("shares")), "salvamentos": None,
            "retencao_media_pct": _numero(l.get("average_view_percentage")),
            "duracao_media_vista_s": _numero(l.get("average_view_duration")),
            "inscritos_ganhos": _numero(l.get("subscribers_gained")), "fonte": fonte,
            "extras": json.dumps({k: l[k] for k in ("engaged_views",) if k in l}, ensure_ascii=False),
        })
    anexar(linhas)
    return len(linhas)
