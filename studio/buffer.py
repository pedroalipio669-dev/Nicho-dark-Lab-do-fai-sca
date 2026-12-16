"""Cliente do Buffer: publica e lê métricas no YouTube Shorts, TikTok e Instagram Reels.

O vídeo vai uma vez para o Buffer (protocolo tus) e vira um "asset"; depois cada rede ganha um post
agendado com esse mesmo asset. A API é GraphQL e responde sempre HTTP 200: os erros vêm no corpo.
Documentação: https://developers.buffer.com

Plano grátis: 3 canais, 10 posts agendados por canal de cada vez, 150 requisições a cada 15 min,
600 por dia e 1.000 por canal a cada 30 dias (o envio de vídeo não conta).
"""
from __future__ import annotations

import base64
import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from .util import ErroAPI, agora, chave, http

API = "https://api.buffer.com"
ENVIOS = "https://uploads.buffer.com/uploads"
LIMITE_ENVIO = 100_000_000      # bytes num envio de uma requisição só
REDES = ("youtube", "tiktok", "instagram")
REDES_COM_CAPA = ("tiktok", "instagram")  # onde o Buffer escolhe o quadro da capa (thumbnailOffset)
LOTE = 25                       # posts por consulta (o Buffer aceita até 30 apelidos numa consulta)
CAMPOS_POST = "id status dueAt sentAt externalLink error { message }"
# [publicacao].youtube_privacidade -> valor do Buffer (YoutubePostMetadataInput.privacy; sem ele, sai público)
PRIVACIDADE_YOUTUBE = {"publico": "public", "privado": "private", "nao-listado": "unlisted"}
SEM_CONFIRMACAO = "Sem confirmação do Buffer (o post pode ter sido criado; confira a fila do canal antes de repetir)"


class Enum(str):
    """Valor de enum do GraphQL: vai sem aspas na consulta (ex.: customScheduled)."""


class Recusa(ErroAPI):
    """O Buffer respondeu e recusou: nada foi criado, dá para corrigir e repetir."""


_NOME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def literal(valor) -> str:
    """Escreve um valor Python como literal GraphQL; os textos saem escapados como em JSON."""
    if isinstance(valor, Enum):
        if not _NOME.fullmatch(valor):
            raise ValueError(f"enum inválido: {valor!r}")
        return str(valor)
    if valor is None:
        return "null"
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if isinstance(valor, (int, float)):
        return json.dumps(valor)
    if isinstance(valor, str):
        return json.dumps(valor, ensure_ascii=False)
    if isinstance(valor, dict):
        for k in valor:
            if not _NOME.fullmatch(str(k)):
                raise ValueError(f"campo inválido: {k!r}")
        return "{" + ", ".join(f"{k}: {literal(v)}" for k, v in valor.items()) + "}"
    if isinstance(valor, (list, tuple)):
        return "[" + ", ".join(literal(v) for v in valor) + "]"
    raise TypeError(f"sem literal GraphQL para {type(valor).__name__}")


def _cabecalho() -> dict:
    return {"Authorization": "Bearer " + chave("BUFFER_API_KEY")}


def _explicar(mensagem: str) -> str:
    if "HTTP 401" in mensagem or "UNAUTHORIZED" in mensagem:
        return mensagem + " Confira a chave BUFFER_API_KEY."
    if "HTTP 403" in mensagem or "FORBIDDEN" in mensagem:
        return mensagem + " A chave do Buffer não tem permissão para isso: confira os escopos dela."
    if "HTTP 429" in mensagem or "RATE_LIMIT_EXCEEDED" in mensagem:
        return mensagem + " Limite de requisições do Buffer: espere e tente de novo mais tarde."
    return mensagem


def _erro_de_envio(e: ErroAPI) -> ErroAPI:
    """Resposta 4xx = o Buffer recusou (nada criado); sem resposta ou 5xx = não dá para saber."""
    texto = _explicar(str(e))
    return Recusa(texto) if re.search(r"HTTP 4\d\d", texto) else ErroAPI(texto)


def consulta(texto: str, *, mutacao: bool = False, parcial: bool = False) -> dict:
    """Manda uma consulta ao GraphQL do Buffer e devolve `data`.

    Leituras são repetidas em erro temporário; mutações nunca, para um post não sair dobrado.
    Com `parcial`, devolve o que veio mesmo com erro em parte da consulta.
    """
    try:
        r = http("POST", API, headers=_cabecalho(), json={"query": texto}, tentativas=1 if mutacao else 3)
    except ErroAPI as e:
        raise _erro_de_envio(e) from e
    try:
        corpo = r.json()
    except ValueError as e:
        raise ErroAPI(f"O Buffer respondeu algo que não é JSON: {getattr(r, 'text', '')[:300]}") from e
    dados = corpo.get("data") or {}
    erros = corpo.get("errors") or []
    if erros and not (parcial and dados):
        codigo = (erros[0].get("extensions") or {}).get("code") or "sem código"
        raise Recusa(_explicar(f"Buffer: {erros[0].get('message', 'erro')} ({codigo})."))
    return dados


# --- organização e canais ------------------------------------------------------------------

def organizacao(cfg: dict) -> str:
    """Id da organização do Buffer: a do config.toml ou a única da conta."""
    fixa = cfg["publicacao"].get("buffer_organizacao") or ""
    if fixa:
        return fixa
    orgs = (consulta("query { account { organizations { id name } } }").get("account") or {}).get("organizations") or []
    if len(orgs) == 1:
        return orgs[0]["id"]
    if not orgs:
        raise ErroAPI("A conta do Buffer não tem nenhuma organização.")
    lista = ", ".join(f"{o.get('name')} ({o.get('id')})" for o in orgs)
    raise ErroAPI(f"A conta do Buffer tem {len(orgs)} organizações ({lista}). "
                  "Escolha uma em [publicacao].buffer_organizacao no config.toml.")


def canais(org: str) -> list[dict]:
    q = ("query { channels(input: " + literal({"organizationId": org}) + ") "
         "{ id name displayName service type isDisconnected isQueuePaused } }")
    return consulta(q).get("channels") or []


def rede_do_canal(canal: dict) -> str | None:
    servico = str(canal.get("service") or "").lower()
    return servico if servico in REDES else None


def nome_do_canal(canal: dict) -> str:
    return str(canal.get("displayName") or canal.get("name") or canal.get("id"))


def canais_por_rede(cfg: dict, org: str, redes: list[str]) -> dict[str, dict]:
    """O canal do Buffer de cada rede. Recusa, antes de enviar o vídeo, se algum faltar ou estiver parado."""
    fixos = cfg["publicacao"].get("buffer_canais") or {}
    todos = canais(org)
    escolhidos, problemas = {}, []
    for rede in redes:
        if fixos.get(rede):
            achados = [c for c in todos if c.get("id") == fixos[rede]]
        else:
            achados = [c for c in todos if rede_do_canal(c) == rede]
        if not achados:
            problemas.append(f"{rede}: nenhum canal ligado no Buffer"
                             + (f" com o id {fixos[rede]} de [publicacao.buffer_canais]" if fixos.get(rede) else ""))
        elif len(achados) > 1:
            nomes = ", ".join(f"{nome_do_canal(c)} ({c.get('id')})" for c in achados)
            problemas.append(f"{rede}: {len(achados)} canais ligados ({nomes}); escolha um em [publicacao.buffer_canais]")
        elif achados[0].get("isDisconnected"):
            problemas.append(f"{rede}: o canal {nome_do_canal(achados[0])} está desconectado; reconecte no Buffer")
        elif achados[0].get("isQueuePaused"):
            problemas.append(f"{rede}: a fila do canal {nome_do_canal(achados[0])} está pausada no Buffer")
        else:
            escolhidos[rede] = achados[0]
    if problemas:
        raise ErroAPI("Canais do Buffer: " + "; ".join(problemas) + ".")
    return escolhidos


# --- vídeo -----------------------------------------------------------------------------------

def _metadados_tus(itens: dict) -> str:
    return ",".join(f"{k} {base64.b64encode(str(v).encode()).decode()}" for k, v in itens.items())


def enviar_video(caminho: Path, org: str, nome: str | None = None) -> dict:
    """Envia o vídeo numa requisição só (tus) e devolve o asset criado (id e status)."""
    tamanho = caminho.stat().st_size
    if tamanho > LIMITE_ENVIO:
        raise ErroAPI(f"O vídeo tem {tamanho / 1e6:.0f} MB, e o envio ao Buffer aceita até 100 MB.")
    cab = _cabecalho()
    cab.update({"Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
                "Upload-Length": str(tamanho),
                "Upload-Metadata": _metadados_tus({"filename": nome or caminho.name, "organizationId": org})})
    with open(caminho, "rb") as f:
        try:
            r = http("POST", ENVIOS, headers=cab, data=f, timeout=900, tentativas=1)
        except ErroAPI as e:
            raise _erro_de_envio(e) from e
    try:
        asset = r.json()
    except ValueError as e:
        raise ErroAPI(f"O envio ao Buffer respondeu algo que não é JSON: {getattr(r, 'text', '')[:300]}") from e
    if not isinstance(asset, dict) or not asset.get("id"):
        raise ErroAPI(f"O Buffer não devolveu o id do vídeo enviado: {str(asset)[:300]}")
    return asset


def estado_asset(org: str, asset_id: str) -> str | None:
    """ready, processing ou failed; None se o vídeo não está mais no Buffer."""
    q = ("query { assets(input: " + literal({"organizationId": org, "ids": [asset_id]}) + ") "
         "{ edges { node { id status } } } }")
    for aresta in (consulta(q).get("assets") or {}).get("edges") or []:
        no = aresta.get("node") or {}
        if no.get("id") == asset_id:
            return str(no.get("status") or "").lower() or None
    return None


_dormir = time.sleep  # os testes trocam por uma função que não espera


def esperar_asset(org: str, asset_id: str, status: str | None = None, limite_s: int = 900) -> None:
    """Espera o Buffer processar o vídeo: confere depois de 5 s e dobra a espera, até 60 s."""
    pausa, esperado = 5, 0
    status = (status or "").lower()
    while status != "ready":
        if status == "failed":
            raise ErroAPI("O Buffer não conseguiu processar o vídeo. Rode publicar de novo para enviar outra vez.")
        if esperado >= limite_s:
            raise ErroAPI(f"O Buffer ainda processava o vídeo depois de {limite_s // 60} min. "
                          "Rode publicar de novo mais tarde (o vídeo enviado é reaproveitado).")
        _dormir(pausa)
        esperado += pausa
        pausa = min(pausa * 2, 60)
        status = estado_asset(org, asset_id) or ""


# --- posts -----------------------------------------------------------------------------------

def para_utc(momento: str, fuso: str) -> str:
    """'2026-12-06T19:00:00' no fuso do canal -> '2026-12-06T22:00:00.000Z' (o Buffer só aceita UTC)."""
    try:
        quando = datetime.fromisoformat(momento)
    except ValueError as e:
        raise ErroAPI(f"Horário inválido: {momento!r}. Use AAAA-MM-DDTHH:MM, no fuso do canal.") from e
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=ZoneInfo(fuso))
    quando = quando.astimezone(timezone.utc)
    if quando < agora() + timedelta(minutes=5):
        raise ErroAPI(f"O horário {momento} já passou ou está a menos de 5 minutos.")
    return quando.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def _tamanho(texto: str, quebra: int = 1) -> int:
    """Caracteres como as redes contam: emoji vale 2; no Instagram, a quebra de linha também vale 2."""
    return len(texto.encode("utf-16-le")) // 2 + (quebra - 1) * texto.count("\n")


def cortar(texto: str, limite: int, quebra: int = 1) -> str:
    if _tamanho(texto, quebra) <= limite:
        return texto
    saida, total = [], 0
    for letra in texto:
        n = _tamanho(letra, quebra)
        if total + n > limite - 1:
            break
        saida.append(letra)
        total += n
    return "".join(saida).rstrip() + "…"


def _sem_sinais(texto: str) -> str:
    """O YouTube recusa < e > no título e na descrição."""
    return texto.replace("<", "‹").replace(">", "›")


def privacidade_youtube(cfg: dict) -> str:
    """Como o vídeo sobe no YouTube: "publico", "privado" ou "nao-listado" ([publicacao].youtube_privacidade).

    Privado ou não listado, o vídeo fica no canal sem aparecer para o público, e o dono o deixa público
    à mão no YouTube Studio.
    """
    valor = str(cfg["publicacao"].get("youtube_privacidade") or "publico").strip().lower()
    if valor not in PRIVACIDADE_YOUTUBE:
        raise ErroAPI(f'[publicacao].youtube_privacidade = "{valor}" no config.toml; '
                      'use "publico", "privado" ou "nao-listado".')
    return valor


def montar_post(rede: str, canal_id: str, roteiro: dict, cfg: dict, asset_id: str,
                quando_utc: str | None = None, capa_ms: int | None = None) -> dict:
    """Entrada do createPost de uma rede, com o texto e os campos próprios dela.

    `capa_ms` é o quadro do vídeo (em milissegundos) que vira a capa. O Buffer só escolhe a capa no
    TikTok e no Instagram; no YouTube, quem escolhe é o próprio YouTube.
    """
    pub = cfg["publicacao"]
    ia = bool(pub.get("divulgar_ia", True))  # vira o rótulo de IA de cada rede
    hashtags = " ".join(roteiro.get("hashtags", []))
    legenda = roteiro["legenda"].strip() + (f"\n\n{hashtags}" if hashtags else "")
    entrada = {"channelId": canal_id, "schedulingType": Enum("automatic"),
               "mode": Enum("customScheduled" if quando_utc else "shareNow")}
    if quando_utc:
        entrada["dueAt"] = quando_utc
    if rede == "youtube":
        descricao = legenda + ("\n\nFontes:\n" + "\n".join(roteiro["fontes"]) if roteiro.get("fontes") else "")
        entrada["text"] = cortar(_sem_sinais(descricao), 5000)  # no YouTube, o texto vira a descrição
        meta = {"youtube": {"title": cortar(_sem_sinais(roteiro["titulo"].strip()), 100),
                            "categoryId": str(pub.get("categoria_youtube", "27")), "madeForKids": False,
                            "isAiGenerated": ia, "type": Enum("short")}}
        privacidade = privacidade_youtube(cfg)
        if privacidade != "publico":
            meta["youtube"]["privacy"] = Enum(PRIVACIDADE_YOUTUBE[privacidade])
    elif rede == "tiktok":
        entrada["text"] = cortar(legenda, 2200)
        meta = {"tiktok": {"isAiGenerated": ia}}
    elif rede == "instagram":
        entrada["text"] = cortar(legenda, 2196, quebra=2)
        meta = {"instagram": {"type": Enum("reel"), "shouldShareToFeed": True, "isAiGenerated": ia}}
    else:
        raise ErroAPI(f"A rede {rede!r} não tem publicação pelo Buffer neste projeto.")
    entrada["metadata"] = meta
    video = {"id": asset_id}
    if capa_ms is not None and rede in REDES_COM_CAPA:
        video["metadata"] = {"thumbnailOffset": int(capa_ms)}
    entrada["assets"] = [{"video": video}]
    return entrada


def criar_post(entrada: dict) -> dict:
    q = ("mutation { createPost(input: " + literal(entrada) + ") { "
         "... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }")
    res = consulta(q, mutacao=True).get("createPost") or {}
    post = res.get("post") or {}
    if not post.get("id"):
        raise Recusa("O Buffer recusou o post: " + (res.get("message") or f"resposta inesperada {str(res)[:300]}"))
    return post


def posts(ids: list[str], metricas: bool = False) -> dict[str, dict]:
    """Situação de vários posts (e as métricas, se pedidas), em lotes: id do post -> post."""
    campos = CAMPOS_POST + (" metrics { type value unit } metricsUpdatedAt" if metricas else "")
    ids = [i for i in dict.fromkeys(ids) if i]
    achados = {}
    for inicio in range(0, len(ids), LOTE):
        parte = ids[inicio:inicio + LOTE]
        q = "query { " + " ".join(f"p{n}: post(input: {literal({'id': pid})}) {{ {campos} }}"
                                  for n, pid in enumerate(parte)) + " }"
        dados = consulta(q, parcial=True)
        for n, pid in enumerate(parte):
            if dados.get(f"p{n}"):
                achados[pid] = dados[f"p{n}"]
    return achados


def apagar_post(post_id: str) -> None:
    q = ("mutation { deletePost(input: " + literal({"id": post_id}) + ") { "
         "... on DeletePostSuccess { id } ... on VoidMutationError { message } } }")
    res = consulta(q, mutacao=True).get("deletePost") or {}
    if not res.get("id"):
        raise Recusa("O Buffer não apagou o post: " + (res.get("message") or str(res)[:300]))


_ID_NA_REDE = {
    "youtube": re.compile(r"(?:youtu\.be/|/shorts/|/embed/|[?&]v=)([A-Za-z0-9_-]{11})"),
    "tiktok": re.compile(r"/video/(\d+)"),
    "instagram": re.compile(r"/(?:reels?|p|tv)/([A-Za-z0-9_-]+)"),
}


def id_na_rede(rede: str, link: str | None) -> str | None:
    """Id do vídeo na rede, tirado do link do post publicado."""
    padrao = _ID_NA_REDE.get(rede)
    achado = padrao.search(link) if padrao and link else None
    return achado.group(1) if achado else None
