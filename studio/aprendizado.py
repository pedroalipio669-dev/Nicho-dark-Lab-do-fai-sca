"""Aprendizado: o que funciona e o que não funciona, para corrigir os próximos vídeos.

Cada vídeo ganha uma nota que compara suas views com a média da mesma rede (escala de desvios:
0 = na média, +1 = bem acima, -1 = bem abaixo). Depois as notas são agrupadas por nicho,
formato, tipo de gancho, duração, idioma, horário e música.
"""
from __future__ import annotations

import math
import statistics
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

from . import metricas
from . import roteiro as rot
from .config import DADOS
from .util import agora, data_iso, ler_registro

ATRIBUTOS = [("nicho", "Nicho"), ("formato", "Formato"), ("tipo_gancho", "Tipo de gancho"),
             ("faixa_duracao", "Duração"), ("mapas", "Mapas nas cenas"), ("idioma", "Idioma"),
             ("horario", "Horário de publicação"), ("musica", "Música"),
             ("gancho_na_tela", "Pergunta escrita na tela no começo")]


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def faixa_duracao(seg) -> str:
    seg = _num(seg)
    if seg is None:
        return "?"
    if seg < 60:
        return "até 59 s"
    if seg < 70:
        return "60 a 69 s"
    if seg < 80:
        return "70 a 79 s"
    return "80 s ou mais"


def valor_atributo(reg: dict, campo: str, fuso: ZoneInfo) -> str:
    if campo == "faixa_duracao":
        return faixa_duracao(reg.get("duracao_seg"))
    if campo == "mapas":
        n = reg.get("cenas_com_mapa")
        return "?" if n is None else ("com mapa" if n else "sem mapa")
    if campo == "gancho_na_tela":
        return "com" if reg.get("gancho_na_tela") else "sem"
    if campo == "horario":
        if reg.get("agendado_para"):
            return reg["agendado_para"][11:13] + "h"
        if reg.get("publicado_em"):
            return f"{data_iso(reg['publicado_em']).astimezone(fuso):%H}h"
        return "?"
    return str(reg.get(campo) or "sem")


def leituras_comparaveis(linhas: list[dict], min_horas: float) -> dict[tuple, dict]:
    """Uma leitura por vídeo e rede: a primeira feita depois de `min_horas` de publicação.

    Comparar todos os vídeos com a mesma idade evita que os mais antigos pareçam melhores só por
    terem tido mais tempo. No YouTube, a leitura com retenção (Windsor ou YouTube Analytics) substitui
    a do Buffer ou do Upload-Post.
    """
    primeiras = {}
    for l in linhas:
        horas = _num(l.get("horas_desde_publicacao"))
        if horas is None or horas < min_horas:
            continue
        chave = (l["video_id"], l["plataforma"], l.get("fonte", ""))
        if chave not in primeiras or horas < _num(primeiras[chave]["horas_desde_publicacao"]):
            primeiras[chave] = l
    prioridade = {"buffer": 0, "upload-post": 0, "youtube-analytics": 1, "windsor": 2}
    escolhidas = {}
    for (vid, plat, fonte), l in sorted(primeiras.items(), key=lambda kv: prioridade.get(kv[0][2], 0)):
        escolhidas[(vid, plat)] = l  # as fontes com retenção vêm por último e substituem
    return escolhidas


def notas_por_video(leituras: dict[tuple, dict]) -> dict[str, dict]:
    por_rede = defaultdict(list)
    for (vid, plat), l in leituras.items():
        v = _num(l.get("views"))
        if v is not None:
            por_rede[plat].append((vid, math.log10(1 + v)))
    zs = defaultdict(list)
    for itens in por_rede.values():
        valores = [x for _, x in itens]
        media, desvio = statistics.mean(valores), statistics.pstdev(valores) or 1.0
        for vid, x in itens:
            zs[vid].append((x - media) / desvio)
    saida = {}
    for vid, notas in zs.items():
        do_video = {plat: l for (v, plat), l in leituras.items() if v == vid}
        engaj = []
        for l in do_video.values():
            views = _num(l.get("views")) or 0
            if views > 0:
                interacoes = sum(_num(l.get(k)) or 0 for k in ("likes", "comentarios", "compartilhamentos", "salvamentos"))
                engaj.append(interacoes / views)
        saida[vid] = {
            "nota": statistics.mean(notas),
            "views": {p: _num(l.get("views")) for p, l in do_video.items()},
            "engajamento": statistics.mean(engaj) if engaj else None,
            "retencao": _num(do_video.get("youtube", {}).get("retencao_media_pct")),
        }
    return saida


def _evidencia(n: int) -> str:
    return "forte" if n >= 8 else "média" if n >= 4 else "fraca"


def _fmt(n) -> str:
    if n is None:
        return "-"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} mi".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.1f} mil".replace(".", ",")
    return f"{n:.0f}"


def _pct(razao) -> str:
    """0,052 -> '5,2%'."""
    return "-" if razao is None else f"{razao * 100:.1f}%".replace(".", ",")


def _pct_direto(valor) -> str:
    """A retenção do YouTube já vem em porcentagem (e passa de 100% quando o Short é revisto)."""
    return "-" if valor is None else f"{valor:.0f}%"


def _gancho(vid: str) -> str:
    arq = DADOS / "roteiros" / f"{vid}.json"
    return rot.carregar(arq)["cenas"][0]["narracao"] if arq.exists() else ""


def _lista_videos(titulo: str, itens: list, regs: dict) -> list[str]:
    linhas = [f"## {titulo}", ""]
    for vid, n in itens:
        reg = regs.get(vid, {})
        views = ", ".join(f"{p}: {_fmt(v)}" for p, v in n["views"].items())
        ret = f" · retenção {_pct_direto(n['retencao'])}" if n["retencao"] is not None else ""
        gancho = _gancho(vid)
        linhas.append(f"- **{vid}** (nota {n['nota']:+.2f}) · {reg.get('formato', '?')} / "
                      f"{reg.get('tipo_gancho', '?')} · {views}{ret}" + (f"  \n  Gancho: \"{gancho}\"" if gancho else ""))
    return linhas + [""]


def relatorio(cfg: dict | None = None, min_horas: float = 48) -> Path:
    fuso = ZoneInfo((cfg or {}).get("publicacao", {}).get("fuso", "UTC"))
    regs = {r["id"]: r for r in ler_registro()}
    notas = notas_por_video(leituras_comparaveis(metricas.ler(), min_horas))
    hoje = agora()
    linhas = [f"# Aprendizado: {hoje:%Y-%m-%d}", ""]
    if not notas:
        linhas.append(f"Ainda não há vídeos com pelo menos {min_horas:.0f} h de métricas.")
    else:
        linhas += [f"{len(notas)} vídeos com pelo menos {min_horas:.0f} h de dados. A nota compara as views de "
                   f"cada vídeo, medidas logo depois de {min_horas:.0f} h no ar, com a média da mesma rede: "
                   "0 = na média, +1 = bem acima, -1 = bem abaixo.", ""]
        ordem = sorted(notas.items(), key=lambda kv: -kv[1]["nota"])
        if len(ordem) <= 6:
            linhas += _lista_videos("Vídeos", ordem, regs)
        else:
            linhas += _lista_videos("Melhores vídeos", ordem[:5], regs)
            linhas += _lista_videos("Piores vídeos", ordem[max(5, len(ordem) - 5):][::-1], regs)
        linhas += ["## Por característica", ""]
        sugestoes = []
        for campo, nome in ATRIBUTOS:
            grupos = defaultdict(list)
            for vid, n in notas.items():
                grupos[valor_atributo(regs.get(vid, {}), campo, fuso)].append(n)
            if len(grupos) < 2:
                continue
            linhas += [f"### {nome}", "",
                       "| Valor | Vídeos | Nota média | Views medianas | Engajamento | Retenção (YouTube) | Evidência |",
                       "|---|---|---|---|---|---|---|"]
            for valor, ns in sorted(grupos.items(), key=lambda kv: -statistics.mean(x["nota"] for x in kv[1])):
                media = statistics.mean(x["nota"] for x in ns)
                views = statistics.median(sum(v for v in x["views"].values() if v) for x in ns)
                engaj = [x["engajamento"] for x in ns if x["engajamento"] is not None]
                ret = [x["retencao"] for x in ns if x["retencao"] is not None]
                linhas.append(f"| {valor} | {len(ns)} | {media:+.2f} | {_fmt(views)} | "
                              f"{_pct(statistics.mean(engaj)) if engaj else '-'} | "
                              f"{_pct_direto(statistics.mean(ret)) if ret else '-'} | {_evidencia(len(ns))} |")
                if len(ns) >= 4 and media >= 0.3:
                    sugestoes.append(f"Fazer mais: {nome.lower()} = {valor} (nota {media:+.2f} em {len(ns)} vídeos).")
                if len(ns) >= 4 and media <= -0.3:
                    sugestoes.append(f"Evitar: {nome.lower()} = {valor} (nota {media:+.2f} em {len(ns)} vídeos).")
            linhas.append("")
        linhas += ["## Sugestões automáticas", ""]
        linhas += [f"- {s}" for s in sugestoes] or ["- Ainda sem diferenças claras. Continue variando os testes."]
        linhas.append("")
    reprovados = [r for r in regs.values() if r.get("status") == "reprovado"]
    if reprovados:
        linhas += ["## Vídeos que você reprovou", ""]
        linhas += [f"- {r['id']}: {r.get('motivo_reprovacao', '')}" for r in reprovados[-10:]]
        linhas.append("")
    arq = DADOS / "aprendizados" / f"{hoje:%Y-%m-%d}.md"
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return arq
