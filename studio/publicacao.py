"""Aprovação e publicação no YouTube Shorts, TikTok e Instagram Reels.

O serviço vem de [publicacao].servico no config.toml: "buffer" (plano grátis, 3 canais) ou
"upload-post" (pago). Regra do projeto: nada é publicado sem aprovação. O comando `aprovar` só deve
ser rodado depois que o dono do canal disser que aprova; `publicar` recusa vídeo não aprovado.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import buffer, roteiro as rot
from .config import DADOS, PRODUCAO
from .util import ErroAPI, agora, agora_iso, buscar, chave, http, ler_registro, salvar, sha1_arquivo

API = "https://api.upload-post.com/api"
SERVICOS = ("buffer", "upload-post")
SITUACAO_BUFFER = {"scheduled": "agendado", "sending": "saindo agora", "draft": "rascunho no Buffer",
                   "needs_approval": "esperando aprovação dentro do Buffer"}


def servico(cfg: dict) -> str:
    nome = cfg["publicacao"].get("servico", "upload-post")
    if nome not in SERVICOS:
        raise ErroAPI(f'[publicacao].servico = "{nome}" no config.toml; use "buffer" ou "upload-post".')
    return nome


def cabecalho() -> dict:
    return {"Authorization": "Apikey " + chave("UPLOAD_POST_API_KEY")}


def aprovar(video_id: str, nota: str = "") -> dict:
    reg = buscar(video_id)
    if not reg:
        raise ErroAPI(f"O vídeo '{video_id}' não está no registro.")
    if reg.get("status") != "aguardando_aprovacao":
        raise ErroAPI(f"O vídeo está com status '{reg.get('status')}'. Só vídeos aguardando aprovação "
                      "podem ser aprovados.")
    final = PRODUCAO / video_id / "final.mp4"
    if not final.exists():
        raise ErroAPI("O final.mp4 não está nesta máquina (a sessão que o produziu pode ter acabado). "
                      "Produza de novo e mande para o dono ver antes de aprovar.")
    if reg.get("arquivo_sha1") and sha1_arquivo(final) != reg["arquivo_sha1"]:
        raise ErroAPI("O final.mp4 mudou depois da produção registrada; produza de novo e peça nova aprovação.")
    reg.update(status="aprovado", aprovado_em=agora_iso(), nota_aprovacao=nota, aprovado_sha1=sha1_arquivo(final))
    salvar(reg)
    return reg


def reprovar(video_id: str, motivo: str) -> dict:
    reg = buscar(video_id)
    if not reg:
        raise ErroAPI(f"O vídeo '{video_id}' não está no registro.")
    reg.update(status="reprovado", reprovado_em=agora_iso(), motivo_reprovacao=motivo)
    salvar(reg)
    return reg


def antecedencia_youtube(cfg: dict) -> timedelta:
    """Quanto antes das outras redes o vídeo sobe no YouTube ([publicacao].youtube_antecedencia_min).

    Serve para o dono receber o vídeo privado no YouTube e deixá-lo público à mão no horário.
    """
    if "youtube" not in cfg["canal"].get("plataformas", []):
        return timedelta(0)
    return timedelta(minutes=max(0, int(cfg["publicacao"].get("youtube_antecedencia_min") or 0)))


def horario_youtube(quando_utc: str, antes: timedelta) -> str:
    """O horário do post do YouTube: `antes` mais cedo que o das outras redes.

    Se esse horário já passou (ou está a menos de 10 minutos), vai o mais cedo possível, sem passar do
    horário das outras redes.
    """
    formato = "%Y-%m-%dT%H:%M:%S.000Z"
    quando = datetime.strptime(quando_utc, formato).replace(tzinfo=timezone.utc)
    piso = min(quando, (agora() + timedelta(minutes=10)).astimezone(timezone.utc).replace(microsecond=0))
    return max(quando - antes, piso).strftime(formato)


def proximo_horario(cfg: dict, depois: datetime | None = None) -> str:
    """Próximo horário livre da grade (config.publicacao.horarios), no fuso do canal.

    Deixa folga para o vídeo subir antes no YouTube, quando [publicacao].youtube_antecedencia_min pede.
    """
    pub = cfg["publicacao"]
    fuso = ZoneInfo(pub.get("fuso", "UTC"))
    ocupados = {r.get("agendado_para") for r in ler_registro() if r.get("status") == "agendado"}
    inicio = (depois or agora()).astimezone(fuso) + timedelta(minutes=20) + antecedencia_youtube(cfg)
    for dias in range(0, 30):
        dia = inicio.date() + timedelta(days=dias)
        for h in sorted(pub["horarios"]):
            hora, minuto = map(int, h.split(":"))
            momento = datetime(dia.year, dia.month, dia.day, hora, minuto, tzinfo=fuso)
            texto = momento.strftime("%Y-%m-%dT%H:%M:%S")
            if momento > inicio and texto not in ocupados:
                return texto
    raise ErroAPI("Nenhum horário livre nos próximos 30 dias.")


def _ainda_vem(momento: str, fuso: str) -> bool:
    quando = datetime.fromisoformat(momento)
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=ZoneInfo(fuso))
    return quando > agora() + timedelta(minutes=10)


def _nao_aprovado(reg: dict | None) -> str:
    return ("Só vídeos aprovados podem ser publicados. O dono do canal precisa aprovar antes "
            f"(status atual: {reg.get('status') if reg else 'inexistente'}).")


def _arquivo_aprovado(video_id: str, reg: dict):
    final = PRODUCAO / video_id / "final.mp4"
    if not final.exists() or sha1_arquivo(final) != reg.get("aprovado_sha1"):
        raise ErroAPI("O arquivo deste vídeo não é o mesmo que o dono aprovou (ou não está nesta máquina). "
                      "Produza de novo e peça nova aprovação.")
    return final


def publicar(video_id: str, cfg: dict, agendar: str | None = None) -> dict:
    reg = buscar(video_id)
    if servico(cfg) == "buffer":
        return _publicar_buffer(video_id, reg, cfg, agendar)
    return _publicar_upload_post(video_id, reg, cfg, agendar)


# --- Buffer ------------------------------------------------------------------------------------

def _video_no_buffer(video_id: str, reg: dict, org: str) -> str:
    """Id no Buffer do vídeo que o dono aprovou: reaproveita um envio anterior do mesmo arquivo ou envia agora."""
    pub = reg.get("publicacao") or {}
    if pub.get("asset_id") and pub.get("asset_sha1") == reg.get("aprovado_sha1") and pub.get("organizacao") == org:
        estado = buffer.estado_asset(org, pub["asset_id"])
        if estado in ("ready", "processing"):
            buffer.esperar_asset(org, pub["asset_id"], estado)
            return pub["asset_id"]
    final = _arquivo_aprovado(video_id, reg)
    asset = buffer.enviar_video(final, org, f"{video_id}.mp4")
    # guarda o envio antes de esperar: se a espera falhar, a próxima tentativa reaproveita o vídeo
    reg["publicacao"] = {**pub, "servico": "buffer", "organizacao": org, "asset_id": asset["id"],
                         "asset_sha1": reg["aprovado_sha1"], "asset_enviado_em": agora_iso()}
    salvar(reg)
    buffer.esperar_asset(org, asset["id"], asset.get("status"))
    return asset["id"]


def _publicar_buffer(video_id: str, reg: dict | None, cfg: dict, agendar: str | None) -> dict:
    """Envia o vídeo aprovado ao Buffer e cria um post em cada rede.

    Se só algumas redes aceitarem, o vídeo fica agendado nelas e as outras vão para `falhas`. Rodar
    publicar de novo tenta só as que faltam, no mesmo horário se ele ainda não passou.
    """
    anterior = (reg or {}).get("publicacao") or {}
    repetindo = bool(reg) and reg.get("status") in ("agendado", "publicado") \
        and anterior.get("servico") == "buffer" and bool(anterior.get("falhas"))
    if not reg or (reg.get("status") != "aprovado" and not repetindo):
        raise ErroAPI(_nao_aprovado(reg))
    plataformas = list(cfg["canal"]["plataformas"])
    feitos = dict(anterior.get("posts") or {}) if repetindo else {}
    faltam = [p for p in plataformas if p not in feitos]
    if not faltam:
        raise ErroAPI(f"O vídeo '{video_id}' já tem post em todas as redes.")
    fuso = cfg["publicacao"].get("fuso", "UTC")
    if agendar == "auto":
        mesmo = repetindo and reg.get("agendado_para") and _ainda_vem(reg["agendado_para"], fuso)
        agendar = reg["agendado_para"] if mesmo else proximo_horario(cfg)
    quando_utc = buffer.para_utc(agendar, fuso) if agendar else None
    quando = {rede: quando_utc for rede in faltam}
    if quando_utc and "youtube" in faltam and antecedencia_youtube(cfg):
        quando["youtube"] = horario_youtube(quando_utc, antecedencia_youtube(cfg))
    privacidade = buffer.privacidade_youtube(cfg)  # confere o config antes de enviar o vídeo
    roteiro = rot.carregar(DADOS / "roteiros" / f"{video_id}.json")
    org = buffer.organizacao(cfg)
    canais = buffer.canais_por_rede(cfg, org, faltam)  # confere as contas antes de enviar o vídeo
    asset_id = _video_no_buffer(video_id, reg, org)
    falhas, sem_capa = {}, []
    for rede in faltam:
        entrada = buffer.montar_post(rede, canais[rede]["id"], roteiro, cfg, asset_id, quando[rede], reg.get("capa_ms"))
        try:
            try:
                feitos[rede] = buffer.criar_post(entrada)["id"]
            except buffer.Recusa:
                video = entrada["assets"][0]["video"]
                if "metadata" not in video:
                    raise
                # recusado com a capa escolhida (nada foi criado): vai de novo com a capa que a rede escolher
                video.pop("metadata")
                feitos[rede] = buffer.criar_post(entrada)["id"]
                sem_capa.append(rede)
        except buffer.Recusa as e:
            falhas[rede] = str(e)
        except ErroAPI as e:
            falhas[rede] = f"{buffer.SEM_CONFIRMACAO}: {e}"
    pub = dict(reg.get("publicacao") or {})
    if not repetindo:  # sobras de uma tentativa anterior que não chegou a criar posts
        for k in ("resultados", "status"):
            pub.pop(k, None)
    canais_antes = (anterior.get("canais") or {}) if repetindo else {}
    sem_capa_antes = (anterior.get("sem_capa") or []) if repetindo else []
    pub.update(servico="buffer", organizacao=org, plataformas=plataformas, posts=feitos, falhas=falhas,
               canais={**canais_antes, **{r: canais[r]["id"] for r in faltam}},
               sem_capa=sorted(set(sem_capa_antes + sem_capa)))
    if "youtube" in feitos and "youtube" in faltam:
        pub["youtube"] = {"privacidade": privacidade}
        if quando["youtube"] != quando_utc:  # sobe antes das outras redes
            pub["youtube"]["agendado_utc"] = quando["youtube"]
    reg["publicacao"] = pub
    if not any(r in feitos for r in faltam):
        salvar(reg)  # o vídeo enviado fica guardado para a próxima tentativa
        raise ErroAPI("Nenhuma rede aceitou o post. " + " | ".join(f"{r}: {m}" for r, m in falhas.items()))
    if not repetindo:
        reg.update(status="agendado" if agendar else "publicado", agendado_para=agendar,
                   publicado_em=None if agendar else agora_iso())
    elif agendar and reg.get("status") == "agendado":
        reg["agendado_para"] = agendar
    salvar(reg)
    return reg


def aplicar_status_buffer(reg: dict, achados: dict[str, dict]) -> dict:
    """Grava a situação de cada post no Buffer (achados: id do post -> post) e salva o registro."""
    pub = reg["publicacao"]
    resultados = {}
    for rede, pid in (pub.get("posts") or {}).items():
        p = achados.get(pid)
        if p is None:
            resultados[rede] = {"post_id": pid, "status": "sumiu", "success": False,
                                "message": "o post não foi encontrado no Buffer (foi apagado?)"}
            continue
        link = p.get("externalLink")
        resultados[rede] = {"post_id": pid, "status": p.get("status"), "success": p.get("status") == "sent",
                            "message": (p.get("error") or {}).get("message"), "post_url": link,
                            "platform_post_id": buffer.id_na_rede(rede, link),
                            "upload_timestamp": p.get("sentAt"), "agendado_utc": p.get("dueAt")}
    estados = [r["status"] for r in resultados.values()]
    pub["resultados"] = resultados
    pub["status"] = ("com_erro" if any(s in ("error", "sumiu") for s in estados) else
                     "concluido" if estados and all(s == "sent" for s in estados) else "em_andamento")
    enviados = sorted(r["upload_timestamp"] for r in resultados.values() if r["success"] and r["upload_timestamp"])
    if enviados and reg.get("status") == "agendado":
        reg["status"] = "publicado"
        reg["publicado_em"] = enviados[0]
    salvar(reg)
    return reg


def cancelar(video_id: str) -> dict:
    """Tira do Buffer os posts de um vídeo agendado que ainda não saiu; o vídeo volta a 'aprovado'."""
    reg = buscar(video_id)
    pub = (reg or {}).get("publicacao") or {}
    if not reg or reg.get("status") != "agendado" or pub.get("servico") != "buffer":
        raise ErroAPI("Só dá para cancelar aqui um vídeo agendado pelo Buffer "
                      f"(status atual: {reg.get('status') if reg else 'inexistente'}).")
    postados = dict(pub.get("posts") or {})
    achados = buffer.posts(list(postados.values()))
    saiu = [r for r, pid in postados.items() if (achados.get(pid) or {}).get("status") in ("sent", "sending")]
    if saiu:
        raise ErroAPI(f"O vídeo já saiu (ou está saindo) em: {', '.join(saiu)}. Nada foi cancelado; para tirar "
                      "do ar, apague o post direto na rede.")
    erros = []
    for rede, pid in list(postados.items()):
        try:
            if pid in achados:
                buffer.apagar_post(pid)
            del postados[rede]
        except ErroAPI as e:
            erros.append(f"{rede}: {e}")
    if erros:
        pub["posts"] = postados
        salvar(reg)
        raise ErroAPI("Não consegui apagar todos os posts: " + " | ".join(erros))
    guardar = ("servico", "organizacao", "asset_id", "asset_sha1", "asset_enviado_em")
    reg.update(status="aprovado", agendado_para=None, cancelado_em=agora_iso(),
               publicacao={k: pub[k] for k in guardar if k in pub})
    salvar(reg)
    return reg


def aviso_youtube(reg: dict, cfg: dict) -> str | None:
    """Explica ao dono quando o YouTube sai diferente das outras redes (privado ou mais cedo)."""
    yt = (reg.get("publicacao") or {}).get("youtube") or {}
    privacidade = yt.get("privacidade", "publico")
    if not yt or (privacidade == "publico" and not yt.get("agendado_utc")):
        return None
    partes = []
    if yt.get("agendado_utc"):
        fuso = ZoneInfo(cfg["publicacao"].get("fuso", "UTC"))
        quando = datetime.strptime(yt["agendado_utc"], "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=timezone.utc)
        partes.append(f"sobe em {quando.astimezone(fuso):%Y-%m-%d às %H:%M}")
    if privacidade != "publico":
        nome = "privado" if privacidade == "privado" else "não listado"
        partes.append(f"como {nome}; deixe público no YouTube Studio")
    return "YouTube: " + " ".join(partes) + "."


def descrever(res: dict, privacidade: str = "publico") -> str:
    """Uma linha sobre o resultado numa rede, para o comando status."""
    if res.get("success"):
        link = res.get("post_url") or "(o link aparece depois)"
        if privacidade != "publico":
            nome = "privado" if privacidade == "privado" else "não listado"
            return f"enviado como {nome} {link} (o dono deixa público no YouTube Studio)"
        return "publicado " + link
    if res.get("status") in SITUACAO_BUFFER:
        return SITUACAO_BUFFER[res["status"]]
    return "falhou: " + (res.get("message") or "sem mensagem")


# --- Upload-Post -------------------------------------------------------------------------------

def montar_campos(roteiro: dict, cfg: dict, agendar: str | None = None) -> list[tuple[str, str]]:
    pub, canal = cfg["publicacao"], cfg["canal"]
    hashtags = " ".join(roteiro.get("hashtags", []))
    legenda = roteiro["legenda"].strip() + (f"\n\n{hashtags}" if hashtags else "")
    descricao_yt = legenda
    if roteiro.get("fontes"):
        descricao_yt += "\n\nFontes:\n" + "\n".join(roteiro["fontes"])
    titulo = roteiro["titulo"][:100]
    campos = [
        ("user", pub["perfil"]),
        ("title", titulo),
        ("youtube_title", titulo),
        ("youtube_description", descricao_yt[:5000]),
        ("tiktok_title", legenda[:2200]),
        ("instagram_title", legenda[:2200]),
        ("privacyStatus", "public"),
        ("selfDeclaredMadeForKids", "false"),
        ("privacy_level", "PUBLIC_TO_EVERYONE"),
        ("media_type", "REELS"),
        ("share_to_feed", "true"),
        ("async_upload", "true"),
    ]
    if pub.get("divulgar_ia", True):
        # vira o rótulo de IA em cada rede: is_aigc (TikTok), containsSyntheticMedia (YouTube), "AI info" (Instagram)
        campos.append(("is_ai_generated", "true"))
    campos += [("platform[]", p) for p in canal["plataformas"]]
    campos += [("tags[]", h.lstrip("#")) for h in roteiro.get("hashtags", [])]
    if agendar:
        campos += [("scheduled_date", agendar), ("timezone", pub.get("fuso", "UTC"))]
    return campos


def _publicar_upload_post(video_id: str, reg: dict | None, cfg: dict, agendar: str | None) -> dict:
    if not reg or reg.get("status") != "aprovado":
        raise ErroAPI(_nao_aprovado(reg))
    if not cfg["publicacao"].get("perfil"):
        raise ErroAPI("Defina [publicacao].perfil no config.toml (o nome do perfil no Upload-Post).")
    if agendar == "auto":
        agendar = proximo_horario(cfg)
    roteiro = rot.carregar(DADOS / "roteiros" / f"{video_id}.json")
    final = _arquivo_aprovado(video_id, reg)
    with open(final, "rb") as f:
        r = http("POST", f"{API}/upload", headers=cabecalho(), data=montar_campos(roteiro, cfg, agendar),
                 files={"video": (final.name, f, "video/mp4")}, timeout=900, tentativas=1)
    resp = r.json()
    if resp.get("success") is False and not (resp.get("request_id") or resp.get("job_id")):
        raise ErroAPI(f"O Upload-Post recusou o envio: {resp}")
    reg.update({
        "status": "agendado" if agendar else "publicado",
        "agendado_para": agendar,
        "publicado_em": None if agendar else agora_iso(),
        "publicacao": {"servico": "upload-post", "request_id": resp.get("request_id"), "job_id": resp.get("job_id"),
                       "plataformas": cfg["canal"]["plataformas"], "resposta": resp},
    })
    salvar(reg)
    return reg


def atualizar_status(video_id: str) -> dict:
    reg = buscar(video_id)
    pub = (reg or {}).get("publicacao") or {}
    if pub.get("servico") == "buffer":
        if not pub.get("posts"):
            raise ErroAPI(f"O vídeo '{video_id}' ainda não tem post no Buffer.")
        return aplicar_status_buffer(reg, buffer.posts(list(pub["posts"].values())))
    if not (pub.get("request_id") or pub.get("job_id")):
        raise ErroAPI(f"O vídeo '{video_id}' ainda não foi enviado para publicação.")
    params = {"request_id": pub["request_id"]} if pub.get("request_id") else {"job_id": pub["job_id"]}
    dados = http("GET", f"{API}/uploadposts/status", headers=cabecalho(), params=params).json()
    resultados = dados.get("results") or []
    pub["status"] = dados.get("status")
    pub["resultados"] = {x.get("platform"): {k: x.get(k) for k in
                         ("success", "message", "platform_post_id", "post_url", "upload_timestamp")}
                         for x in resultados}
    if dados.get("request_id"):
        pub["request_id"] = dados["request_id"]
    enviados = [x.get("upload_timestamp") for x in resultados if x.get("success") and x.get("upload_timestamp")]
    if enviados and reg.get("status") == "agendado":
        reg["status"] = "publicado"
        reg["publicado_em"] = min(enviados)
    reg["publicacao"] = pub
    salvar(reg)
    return reg
