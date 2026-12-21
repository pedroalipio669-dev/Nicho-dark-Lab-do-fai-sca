"""Produção completa de um Short a partir do roteiro: narração, imagens, legendas e montagem."""
from __future__ import annotations

import hashlib
import json
import random
import shutil
from pathlib import Path

from . import balao, camada, capa, imagens, legendas, mapas, montagem, roteiro as rot, sincronia, voz
from .config import ASSETS, CANAIS, CANAL, DADOS, PASTA_CANAL, PRODUCAO, RAIZ
from .util import ErroAPI, agora_iso, buscar, ler_registro, salvar, sha1_arquivo

ROTEIROS = DADOS / "roteiros"
EXT_MUSICA = {".mp3", ".m4a", ".wav", ".ogg", ".aac"}
MUSICAS = (PASTA_CANAL / "musica", ASSETS / "musica")  # as do canal, se ele tiver; senão, as de todos
ESTILOS_LEGENDA = ("faixa", "balao")
MODOS = ("imagens", "animacao")  # imagens geradas por IA | animação desenhada em código (studio/animacao.py)


class ErroValidacao(ErroAPI):
    pass


def historico(excluir_id: str | None = None) -> list[dict]:
    """Roteiros já produzidos, do mais recente para o mais antigo."""
    regs = sorted(ler_registro(), key=lambda r: r.get("criado_em", ""), reverse=True)
    saida = []
    for r in regs:
        arq = ROTEIROS / f"{r['id']}.json"
        if r["id"] != excluir_id and arq.exists():
            saida.append(rot.carregar(arq))
    return saida


def erros_de_canal(roteiro: dict, caminho: Path, cfg: dict) -> list[str]:
    """Problemas que mostram que o roteiro não é do canal em uso (cada conversa cuida de um canal)."""
    try:
        pasta = Path(caminho).resolve().relative_to(CANAIS.resolve()).parts[0]
    except (ValueError, IndexError):
        pasta = None
    if pasta and pasta != CANAL:
        return [f"Este roteiro está na pasta do canal '{pasta}', mas o canal em uso é '{CANAL}'. "
                f"Se o trabalho é no canal '{pasta}': python -m studio usar {pasta}."]
    canal = cfg["canal"]
    if "a-definir" in (canal.get("idioma"), canal.get("nicho")):
        return [f"O canal '{CANAL}' ainda está com idioma ou nicho \"a-definir\" no config.toml: rode a pesquisa "
                "e espere o dono decidir antes de escrever roteiros."]
    return [f"O roteiro tem {campo} '{roteiro.get(campo)}', mas o do canal '{CANAL}' é '{canal.get(campo)}'."
            for campo in ("idioma", "nicho") if roteiro.get(campo) and roteiro.get(campo) != canal.get(campo)]


def escolher_musica(semente: str, pastas: tuple[Path, ...] = MUSICAS) -> Path | None:
    """Sorteia uma faixa, sempre a mesma para o mesmo vídeo."""
    for pasta in pastas:
        faixas = sorted(p for p in pasta.glob("*") if p.suffix.lower() in EXT_MUSICA)
        if faixas:
            return random.Random(semente).choice(faixas)
    return None


def _hash(*partes) -> str:
    return hashlib.sha1("|".join(map(str, partes)).encode()).hexdigest()[:8]


def _resolver(caminho: str, base: Path) -> Path:
    p = Path(caminho)
    for candidato in (p, base / p, PASTA_CANAL / p, RAIZ / p):
        if candidato.exists():
            return candidato.resolve()
    raise ErroAPI(f"Arquivo não encontrado: {caminho}")


def mascote_do_canal(cfg: dict, base: Path) -> list[Path]:
    """As poses do mascote do canal (`[video.mascote]` no config.toml), ou [] se o canal não tem mascote."""
    poses = []
    for arq in (cfg["video"].get("mascote") or {}).get("imagens") or []:
        try:
            poses.append(_resolver(arq, base))
        except ErroAPI:
            raise ErroAPI(f"O mascote do canal ([video.mascote] no config.toml) não foi encontrado: {arq}, na "
                          f"pasta canais/{CANAL}/. Peça ao dono a imagem em PNG com fundo transparente.") from None
    return poses


def poses_por_nome(arquivos: list[Path]) -> dict[str, Path]:
    """{nome da pose: arquivo}: o nome é o do arquivo, sem a extensão (ex.: surpreso)."""
    return {camada.nome_da_pose(a): a for a in arquivos}


def estilo_legenda(cfg: dict) -> str:
    estilo = cfg["video"].get("legenda_estilo", "faixa")
    if estilo not in ESTILOS_LEGENDA:
        raise ErroAPI(f"[video] legenda_estilo = \"{estilo}\" no config.toml: use \"faixa\" ou \"balao\".")
    return estilo


def modo(cfg: dict) -> str:
    valor = cfg["video"].get("modo", "imagens")
    if valor not in MODOS:
        raise ErroAPI(f"[video] modo = \"{valor}\" no config.toml: use \"imagens\" ou \"animacao\".")
    return valor


def escrever_revisao(roteiro: dict, pasta: Path, duracao: float, avisos: list[str],
                     texto_capa: str | None = None, texto_gancho: str | None = None,
                     poses: list[list[str]] | None = None, telas: list[str] | None = None) -> Path:
    """O revisao.md que o dono lê antes de aprovar. `telas`: os textos escritos na tela (modo animação)."""
    linhas = [
        f"# Revisão: {roteiro['id']}",
        "",
        f"- **Título:** {roteiro['titulo']}",
        f"- **Duração:** {duracao:.0f} s · **Nicho:** {roteiro['nicho']} · **Formato:** {roteiro['formato']} "
        f"· **Gancho:** {roteiro['tipo_gancho']} · **Idioma:** {roteiro['idioma']}",
        f"- **Legenda:** {roteiro['legenda']}",
        f"- **Hashtags:** {' '.join(roteiro.get('hashtags', []))}",
    ]
    if texto_gancho:
        linhas.append(f"- **Escrito na tela na cena 1:** {texto_gancho.replace('*', '')} (gancho.png)")
    if texto_capa:
        linhas.append(f"- **Capa:** {texto_capa.replace('*', '')} (capa.png; fecha o vídeo e vira a capa no "
                      "TikTok e no Instagram)")
    if telas is not None:
        linhas.append("- **Capa:** o primeiro quadro do vídeo, com o gancho escrito na tela (capa.png)")
    if roteiro.get("fontes"):
        linhas.append("- **Fontes:** " + " · ".join(roteiro["fontes"]))
    if roteiro.get("hipotese"):
        linhas.append(f"- **O que este vídeo testa:** {roteiro['hipotese']}")
    if avisos:
        linhas += ["", "**Avisos da validação:**", *[f"- {a}" for a in avisos]]
    if telas:
        linhas += ["", "## Escrito na tela", "", *[f"- {t}" for t in telas]]
    linhas += ["", "## Roteiro", ""]
    for i, c in enumerate(roteiro["cenas"], 1):
        pose = f" · Mascote: {', '.join(poses[i - 1])}" if poses and poses[i - 1] else ""
        if telas is not None:
            passo = c.get("passo")
            onde = "gancho" if passo == 0 else ("fim" if passo == "fim" else f"passo {passo}")
            onde += " (enquete)" if c.get("enquete") else ""
            linhas.append(f"{i}. {c['narracao']}  \n   _Na tela: {onde}{pose}_")
            continue
        visual = c.get("video") or c.get("imagem") or (
            mapas.descrever(c["mapa"]) if c.get("mapa") is not None else c.get("visual"))
        linhas.append(f"{i}. {c['narracao']}  \n   _Visual: {visual}{pose}_")
    linhas += ["", "---", f"Para aprovar, responda **aprovado {roteiro['id']}**. Para mudar algo, diga o quê."]
    arq = pasta / "revisao.md"
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return arq


def produzir(caminho: str | Path, cfg: dict, *, audio: str | None = None, tempos: str | None = None,
             musica: str | None = None, sem_musica: bool = False, forcar: bool = False,
             refazer_imagens: bool = False) -> dict:
    caminho = Path(caminho)
    roteiro = rot.carregar(caminho)
    if roteiro.get("exemplo"):
        raise ErroAPI("Este roteiro é um exemplo (\"exemplo\": true): serve de modelo e não vai ao ar. Para um "
                      "vídeo de verdade, escreva um roteiro novo em data/rascunhos/ (para ver o exemplo, use "
                      "python -m studio previa).")
    erros_canal = erros_de_canal(roteiro, caminho, cfg)
    if erros_canal:  # nem o --forcar passa: o vídeo iria para as contas de outro canal
        raise ErroAPI(" ".join(erros_canal))
    atual = buscar(str(roteiro.get("id")))
    if atual and atual.get("status") in ("agendado", "publicado"):
        raise ErroAPI(f"O vídeo '{atual['id']}' já está {atual['status']}. Para trocar um vídeo agendado, rode "
                      f"python -m studio cancelar {atual['id']} antes; para um vídeo novo, use outro id.")
    poses_mascote = mascote_do_canal(cfg, caminho.parent)  # sem a imagem do mascote, para antes de gastar
    poses = poses_por_nome(poses_mascote)
    pose_capa = (cfg["video"].get("mascote") or {}).get("pose_capa")
    if pose_capa and pose_capa not in poses:
        raise ErroAPI(f"[video.mascote] pose_capa = \"{pose_capa}\" no config.toml não é uma das poses do mascote "
                      f"({', '.join(poses) or 'nenhuma'}).")
    animado = modo(cfg) == "animacao"
    if animado:
        from . import animacao
    estilo = "balao" if animado else estilo_legenda(cfg)
    erros, avisos = rot.validar(roteiro, cfg, historico(roteiro.get("id")))
    if animado:  # o campo "tela", os passos e as marcas de tempo (o módulo do vídeo é conferido ao desenhar)
        erros_anim, avisos_anim = animacao.validar(roteiro, cfg, caminho, poses)
        erros, avisos = erros + erros_anim, avisos + avisos_anim
    if erros and not forcar:
        raise ErroValidacao("O roteiro não passou na validação:\n- " + "\n- ".join(erros))
    avisos = avisos + montagem.avisos_do_mascote(poses_mascote)
    if not audio and cfg["voz"].get("plano") == "gratis":
        raise ErroAPI("A chave da ElevenLabs do ambiente é de uma conta grátis: a narração dela não tem uso "
                      "comercial e não pode ir ao ar. Peça ao dono o MP3 da narração (gerado na conta paga dele) "
                      "e rode: python -m studio produzir <roteiro> --audio <arquivo>.")
    vid = roteiro["id"]
    pasta = PRODUCAO / vid
    pasta.mkdir(parents=True, exist_ok=True)
    ROTEIROS.mkdir(parents=True, exist_ok=True)
    copia = {k: v for k, v in roteiro.items() if k != "animacao"}  # o módulo vai junto, com o mesmo nome
    (ROTEIROS / f"{vid}.json").write_text(json.dumps(copia, ensure_ascii=False, indent=2), encoding="utf-8")
    if animado:
        modulo = animacao.arquivo_modulo(caminho, roteiro)
        if not modulo.exists():
            raise ErroAPI(f"Falta o módulo com os desenhos do vídeo: {modulo.name}, ao lado do roteiro.")
        if modulo.resolve() != (ROTEIROS / f"{vid}.py").resolve():
            shutil.copy(modulo, ROTEIROS / f"{vid}.py")

    # 1. Narração (reaproveitada se o texto e a voz não mudaram)
    texto = rot.narracao(roteiro)
    arq_tempos = pasta / "tempos.json"
    if audio:
        narr = pasta / f"narracao{Path(audio).suffix.lower()}"
        if Path(audio).resolve() != narr.resolve():
            shutil.copy(audio, narr)
        if tempos:
            palavras = json.loads(Path(tempos).read_text(encoding="utf-8"))
        else:  # acha o tempo de cada palavra no próprio áudio, sem API
            palavras, avisos_sincronia = sincronia.alinhar(narr, texto)
            avisos = avisos + avisos_sincronia
    else:
        narr = pasta / "narracao.mp3"
        assinatura = _hash(texto, json.dumps(cfg["voz"], sort_keys=True))
        arq_assinatura = pasta / "narracao.assinatura"
        if narr.exists() and arq_tempos.exists() and arq_assinatura.exists() \
                and arq_assinatura.read_text() == assinatura:
            palavras = json.loads(arq_tempos.read_text(encoding="utf-8"))
        else:
            palavras = voz.sintetizar(texto, cfg["voz"], narr)
            arq_assinatura.write_text(assinatura)
    if not palavras:
        raise ErroAPI("A narração veio sem o tempo das palavras.")
    arq_tempos.write_text(json.dumps(palavras, ensure_ascii=False), encoding="utf-8")
    if animado:
        return _produzir_animacao(roteiro, caminho, cfg, pasta, narr, palavras, poses, poses_mascote, avisos,
                                  audio=audio, musica=musica)

    # O gancho: a pergunta (o texto da capa) escrita na tela durante a cena 1, no lugar da legenda
    texto_gancho = capa.texto(roteiro) if cfg["video"].get("gancho_na_tela") and len(roteiro["cenas"]) > 1 else None
    area_gancho = capa.area_do_gancho(texto_gancho, cfg["video"]) if texto_gancho else None

    # 2. Imagem ou vídeo de cada cena (imagens geradas são reaproveitadas se o prompt não mudou)
    midias, tipos = [], []
    for i, cena in enumerate(roteiro["cenas"], 1):
        if cena.get("video"):
            midias.append(_resolver(cena["video"], caminho.parent))
            tipos.append("video")
        elif cena.get("imagem"):
            midias.append(_resolver(cena["imagem"], caminho.parent))
            tipos.append("imagem")
        elif cena.get("mapa") is not None:  # desenhado aqui mesmo, a partir de dados reais, sem custo
            v = cfg["video"]
            reservar = area_gancho if i == 1 else None  # os nomes do mapa desviam do texto do gancho
            assinatura = _hash(json.dumps(cena["mapa"], sort_keys=True), mapas.VERSAO, v["largura"], v["altura"],
                               v.get("margem_inferior_legenda"), v.get("tamanho_legenda"),
                               *([reservar] if reservar else []))
            arq = pasta / f"cena_{i:02d}_mapa_{assinatura}.png"
            if refazer_imagens or not arq.exists():
                mapas.desenhar(cena["mapa"], v, arq, reservar=reservar)
            midias.append(arq)
            tipos.append("imagem")
        else:
            prompt = imagens.montar_prompt(cena["visual"], cfg["imagens"])
            base = pasta / f"cena_{i:02d}_{_hash(prompt, json.dumps(cfg['imagens'], sort_keys=True))}"
            existentes = sorted(pasta.glob(base.name + ".*"))
            if existentes and not refazer_imagens:
                midias.append(existentes[0])
            else:
                midias.append(imagens.gerar(cena["visual"], cfg["imagens"], base))
            tipos.append("imagem")

    # 3. Tempo de cada cena, capa e legendas
    total = montagem.duracao(narr) + cfg["video"].get("sobra_final_seg", 0.8)
    por_cena = [len(str(c["narracao"]).split()) for c in roteiro["cenas"]]
    capa_seg = float(cfg["video"].get("capa_seg", 0.6) or 0)
    arq_capa = None
    if capa_seg > 0:
        # o cartão da capa fecha o vídeo, depois que a última legenda some (0,3 s após a última palavra)
        ini_capa = max(total - capa_seg, palavras[-1]["fim"] + 0.35)
        total = ini_capa + capa_seg
        tempos_cenas = montagem.tempos_das_cenas(palavras, por_cena, ini_capa) + [(ini_capa, total)]
        n = int((roteiro.get("capa") or {}).get("cena", 1))
        fundo = midias[n - 1] if tipos[n - 1] != "video" else montagem.quadro(midias[n - 1], pasta / "capa_fundo.png")
        arq_capa = capa.desenhar(fundo, capa.texto(roteiro), cfg["video"], pasta / "capa.png",
                                 mascote=poses.get(pose_capa) if pose_capa else None)
        midias, tipos = midias + [arq_capa], tipos + ["capa"]
    else:
        tempos_cenas = montagem.tempos_das_cenas(palavras, por_cena, total)
    arq_gancho, fim_gancho = None, 0.0
    if texto_gancho:  # do primeiro quadro até o fim da cena 1
        fim_gancho = tempos_cenas[0][1]
        arq_gancho = capa.desenhar_gancho(texto_gancho, cfg["video"], pasta / "gancho.png")
    ass, baloes = None, []
    fim_cenas = tempos_cenas[len(roteiro["cenas"]) - 1][1]  # sem o cartão da capa
    if estilo == "balao":  # a frase inteira num balão de fala que sai do mascote
        lado = camada.lado(cfg["video"])
        trechos = balao.trechos([p for p in palavras if p["inicio"] >= fim_gancho], cfg["video"],
                                balao.destaques(roteiro))
        for tr, janela in zip(trechos, balao.janelas(trechos, fim_cenas)):
            baloes.append((*balao.desenhar(tr["linhas"], cfg["video"], lado), *janela))
    else:
        ass = pasta / "legendas.ass"
        legendas.gerar_ass(palavras, cfg["video"], ass, desde=fim_gancho)
    # o mascote: uma pose por cena (a do roteiro ou a escolha automática), animado na camada do canal;
    # com o gancho na tela, ele entra quando o gancho sai
    poses_cenas = camada.poses_das_cenas(roteiro["cenas"], list(poses))
    linha_poses = camada.linha_do_tempo(poses_cenas, tempos_cenas[:len(roteiro["cenas"])], desde=fim_gancho)
    camada_canal = camada.Camada(cfg["video"], tempos_cenas[-1][1], poses, linha_poses, baloes,
                                 esconder=(tempos_cenas[-1][0], tempos_cenas[-1][1]) if arq_capa else None)

    # 4. Montagem
    trilha = None if sem_musica else (Path(musica).resolve() if musica else escolher_musica(vid))
    final = montagem.montar(pasta, midias, tipos, tempos_cenas, narr, trilha, ass, cfg["video"],
                            pasta / "final.mp4", semente=vid,
                            gancho=(arq_gancho, fim_gancho) if arq_gancho else None,
                            camada=camada_canal)
    duracao = montagem.duracao(final)
    # o meio do cartão: o quadro que o TikTok e o Instagram vão usar como capa
    capa_ms = round((duracao - capa_seg / 2) * 1000) if arq_capa else None

    # 5. Revisão e registro
    revisao = escrever_revisao(roteiro, pasta, duracao, avisos, capa.texto(roteiro) if arq_capa else None,
                               texto_gancho, poses_cenas if poses else None)
    reg = buscar(vid) or {"id": vid, "criado_em": agora_iso()}
    reg.update({
        "status": "aguardando_aprovacao",
        "produzido_em": agora_iso(),
        "duracao_seg": round(duracao, 1),
        "arquivo_sha1": sha1_arquivo(final),  # o que for aprovado e publicado tem de ser este arquivo
        "titulo": roteiro["titulo"],
        "nicho": roteiro["nicho"],
        "idioma": roteiro["idioma"],
        "formato": roteiro["formato"],
        "tipo_gancho": roteiro["tipo_gancho"],
        "n_cenas": len(roteiro["cenas"]),
        "cenas_com_mapa": sum(1 for c in roteiro["cenas"] if c.get("mapa") is not None),
        "voz": cfg["voz"].get("voice_id") if not audio else "propria",
        "estilo_visual": cfg["imagens"].get("estilo_visual"),
        "musica": trilha.name if trilha else None,
        "capa_ms": capa_ms,
        "gancho_na_tela": bool(arq_gancho),
        "mascote": bool(poses_mascote),
        "legenda_estilo": estilo,
        "modo": "imagens",
        "avisos": avisos,
    })
    salvar(reg)
    return {"video": final, "revisao": revisao, "avisos": avisos, "duracao": duracao, "capa": arq_capa}


def _produzir_animacao(roteiro: dict, caminho: Path, cfg: dict, pasta: Path, narr: Path, palavras: list[dict],
                       poses: dict[str, Path], poses_mascote: list[Path], avisos: list[str], *,
                       audio: str | None, musica: str | None) -> dict:
    """O vídeo do modo animação: o design do canal desenhado em código (studio/animacao.py), só com a voz e os
    efeitos sonoros. A capa é o primeiro quadro, com o gancho escrito na tela."""
    from . import animacao
    vid = roteiro["id"]
    if musica:
        avisos = avisos + ["O modo animação não usa música (o design do canal tem só a voz e os efeitos): a música "
                           "pedida ficou de fora."]
    r = animacao.produzir_video(roteiro, caminho, cfg, palavras, narr, pasta, poses, pasta / "final.mp4")
    avisos = avisos + r["avisos"]
    final = r["video"]
    duracao = montagem.duracao(final)
    revisao = escrever_revisao(roteiro, pasta, duracao, avisos,
                               poses=animacao.poses_por_cena(roteiro, list(poses)) if poses else None,
                               telas=r["telas"])
    reg = buscar(vid) or {"id": vid, "criado_em": agora_iso()}
    reg.update({
        "status": "aguardando_aprovacao",
        "produzido_em": agora_iso(),
        "duracao_seg": round(duracao, 1),
        "arquivo_sha1": sha1_arquivo(final),  # o que for aprovado e publicado tem de ser este arquivo
        "titulo": roteiro["titulo"],
        "nicho": roteiro["nicho"],
        "idioma": roteiro["idioma"],
        "formato": roteiro["formato"],
        "tipo_gancho": roteiro["tipo_gancho"],
        "n_cenas": len(roteiro["cenas"]),
        "n_passos": len((roteiro.get("tela") or {}).get("passos") or []),
        "cenas_com_mapa": 0,
        "voz": cfg["voz"].get("voice_id") if not audio else "propria",
        "estilo_visual": "animacao",
        "musica": None,
        "capa_ms": 0,                     # a capa é o primeiro quadro, que já mostra o gancho
        "gancho_na_tela": True,
        "mascote": bool(poses_mascote),
        "legenda_estilo": "balao",
        "modo": "animacao",
        "avisos": avisos,
    })
    salvar(reg)
    return {"video": final, "revisao": revisao, "avisos": avisos, "duracao": duracao, "capa": r["capa"]}
