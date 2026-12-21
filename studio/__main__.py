"""Linha de comando do estúdio: python -m studio <comando>."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

from . import config
from .util import ErroAPI, ler_registro


def _horario(texto: str | None) -> str | None:
    if not texto or texto == "auto":
        return texto
    return texto if len(texto) > 16 else texto + ":00"


def _caminho(arquivo: Path) -> str:
    """O caminho a partir da pasta do projeto, se estiver dentro dela."""
    try:
        return str(arquivo.resolve().relative_to(config.RAIZ))
    except ValueError:
        return str(arquivo)


def _descricao(canal: str) -> str:
    try:
        c = config.carregar(config.CANAIS / canal / "config.toml")["canal"]
    except (OSError, ValueError, KeyError):
        return ""
    return f"{c.get('nome', '')}, {c.get('idioma', '')}, {c.get('nicho', '')}"


def _usar(nome: str | None) -> int:
    if nome:
        config.usar(nome)
        print(f"Canal desta conversa: {nome} ({_descricao(nome)})")
        env = os.environ.get("CANAL", "").strip()
        if env and env != nome:
            print(f"aviso: a variável de ambiente CANAL={env} vale mais que este comando; "
                  "enquanto ela existir, o canal em uso é o dela.", file=sys.stderr)
        return 0
    existentes = config.canais_existentes()
    if not existentes:
        print("Nenhum canal ainda. Para criar: python -m studio novo-canal <nome>")
        return 0
    for c in existentes:
        print(f"{c:<20} {_descricao(c)}" + ("  <- em uso" if c == config.CANAL else ""))
    if config.CANAL is None:
        print("Nenhum canal escolhido nesta conversa: python -m studio usar <canal>")
    elif config.CANAL not in existentes:
        print(f"O canal escolhido ({config.CANAL}) não existe: python -m studio usar <canal>")
    return 0


def _novo_canal(nome: str) -> int:
    pasta = config.criar_canal(nome)
    print(f"Canal criado em {_caminho(pasta)}/, com idioma e nicho a definir.")
    print(f"Para trabalhar nele: python -m studio usar {nome} (de preferência numa conversa só deste canal).")
    return 0


def _pasta_do_roteiro(r: dict) -> Path:
    """producao/<canal>/<id do roteiro> (ou /rascunho, se o id ainda não for válido)."""
    vid = str(r.get("id") or "")
    return config.PRODUCAO / (vid if re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", vid) else "rascunho")


def _situacao(cfg: dict) -> None:
    c = cfg.get("canal", {})
    print(f"Canal: {config.CANAL} ({c.get('nome', '')}, {c.get('idioma', '')}, {c.get('nicho', '')})")
    regs = ler_registro()
    if not regs:
        print("Nenhum vídeo produzido ainda.")
    else:
        print("Vídeos por status: " + ", ".join(f"{s}: {n}" for s, n in Counter(r.get("status") for r in regs).items()))
        for r in regs:
            if r.get("status") == "aguardando_aprovacao":
                print(f"  aguardando sua aprovação: {r['id']} ({r.get('titulo', '')})")
            if r.get("status") == "agendado":
                print(f"  agendado: {r['id']} para {r.get('agendado_para')}")
            falhas = (r.get("publicacao") or {}).get("falhas")
            if falhas and r.get("status") in ("agendado", "publicado"):
                print(f"  falhou em {', '.join(falhas)}: {r['id']} (python -m studio status {r['id']})")
    pesquisas = sorted((config.DADOS / "pesquisa").glob("*/relatorio.md"))
    aprend = sorted((config.DADOS / "aprendizados").glob("*.md"))
    print(f"Última pesquisa de nichos: {pesquisas[-1].parent.name if pesquisas else 'nenhuma'}")
    print(f"Último relatório de aprendizado: {aprend[-1].stem if aprend else 'nenhum'}")


def main(argv: list[str] | None = None) -> int:
    config.carregar_env()
    p = argparse.ArgumentParser(prog="python -m studio", description="Estúdio do canal dark.")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("pesquisar", help="pesquisa de nichos nos mercados do config.toml")
    s.add_argument("--mercados", help="códigos separados por vírgula, ex.: pt-BR,en-US")
    s.add_argument("--nichos", help="ids de nichos separados por vírgula")
    s.add_argument("--simular", action="store_true", help="só estima quanto da cota diária será usado")
    s.add_argument("--reprocessar", metavar="AAAA-MM-DD",
                   help="refaz as contas de uma pesquisa já baixada, sem gastar cota")

    s = sub.add_parser("validar", help="confere um roteiro sem produzir")
    s.add_argument("roteiro")

    s = sub.add_parser("previa", help="modo animação: folha com os quadros principais do vídeo (ou, com --audio "
                       "e --video, o vídeo inteiro) para conferir, sem registrar nada")
    s.add_argument("roteiro")
    s.add_argument("--audio", help="narração em MP3 ou WAV: usa o tempo real de cada palavra")
    s.add_argument("--tempos", help="opcional, com --audio: JSON com o tempo de cada palavra, se já tiver")
    s.add_argument("--video", action="store_true", help="com --audio: o vídeo inteiro, com os sons")
    s.add_argument("--quadros", help="segundos dos quadros da folha, separados por vírgula (ex.: 0,5.5,12)")

    s = sub.add_parser("narracao", help="texto exato da narração, para gravar fora do programa (ex.: no site "
                       "da ElevenLabs) e voltar com produzir --audio")
    s.add_argument("roteiro")

    s = sub.add_parser("produzir", help="gera narração, imagens, legendas e o vídeo final")
    s.add_argument("roteiro")
    s.add_argument("--audio", help="narração própria, em MP3 ou WAV (pula a ElevenLabs); o tempo de cada "
                   "palavra é achado no próprio áudio")
    s.add_argument("--tempos", help="opcional, com --audio: JSON com o tempo de cada palavra, se já tiver")
    s.add_argument("--musica", help="arquivo de música de fundo")
    s.add_argument("--sem-musica", action="store_true")
    s.add_argument("--forcar", action="store_true", help="produz mesmo com erros de validação")
    s.add_argument("--refazer-imagens", action="store_true")

    s = sub.add_parser("mapa", help="desenha os mapas de um roteiro para conferir antes de produzir")
    s.add_argument("roteiro")
    s.add_argument("--cena", type=int, help="só a cena com este número (1 = primeira)")

    s = sub.add_parser("paises", help="códigos de países e estados do Brasil para os mapas")
    s.add_argument("busca", nargs="?", default="", help="parte do nome ou do código, ex.: japão")

    s = sub.add_parser("aprovar", help="registra que o dono do canal aprovou o vídeo")
    s.add_argument("id")
    s.add_argument("--nota", default="")

    s = sub.add_parser("reprovar", help="registra a reprovação e o motivo (vira aprendizado)")
    s.add_argument("id")
    s.add_argument("--motivo", required=True)

    s = sub.add_parser("publicar", help="envia um vídeo aprovado para as redes")
    s.add_argument("id")
    s.add_argument("--agendar", help="'auto' (próximo horário livre) ou AAAA-MM-DDTHH:MM no fuso do canal")

    s = sub.add_parser("status", help="situação da publicação de um vídeo em cada rede")
    s.add_argument("id")

    s = sub.add_parser("cancelar", help="tira do Buffer um vídeo agendado que ainda não saiu (volta a aprovado)")
    s.add_argument("id")

    sub.add_parser("canais", help="contas ligadas no Buffer (confere a ligação antes de publicar)")

    sub.add_parser("coletar-metricas", help="métricas de todos os vídeos publicados (Buffer ou Upload-Post)")

    s = sub.add_parser("registrar-youtube", help="grava métricas do YouTube vindas do Windsor.ai")
    s.add_argument("arquivo", help="arquivo JSON com as linhas, ou - para ler da entrada padrão")

    s = sub.add_parser("aprender", help="relatório do que funciona e do que não funciona")
    s.add_argument("--min-horas", type=float, help="padrão: [metricas].min_horas do config.toml")

    sub.add_parser("situacao", help="resumo do que está pendente")

    s = sub.add_parser("usar", help="escolhe o canal desta conversa; sem nome, lista os canais do projeto")
    s.add_argument("canal", nargs="?")

    s = sub.add_parser("novo-canal", help="cria a pasta de um canal novo em canais/<nome>/, a partir do modelo")
    s.add_argument("nome", help="letras minúsculas, números e hífen, ex.: historia")

    a = p.parse_args(argv)
    try:
        if a.cmd == "usar":
            return _usar(a.canal)
        if a.cmd == "novo-canal":
            return _novo_canal(a.nome)
        cfg = config.carregar()
    except config.SemCanal as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    try:
        if a.cmd == "pesquisar":
            from . import pesquisa
            filtros = {"mercados": a.mercados.split(",") if a.mercados else None,
                       "filtro_nichos": a.nichos.split(",") if a.nichos else None}
            if a.reprocessar:
                print(f"Relatório: {pesquisa.reprocessar(cfg, config.carregar_nichos(), a.reprocessar, **filtros)}")
            else:
                r = pesquisa.rodar(cfg, config.carregar_nichos(), simular=a.simular, **filtros)
                print(json.dumps(r, ensure_ascii=False) if a.simular else f"Relatório: {r}")
        elif a.cmd == "narracao":
            from . import roteiro
            r = roteiro.carregar(a.roteiro)
            texto = roteiro.narracao(r)
            print(texto)
            print(f"\n({len(texto)} caracteres, {len(texto.split())} palavras)", file=sys.stderr)
        elif a.cmd == "validar":
            from . import producao, roteiro
            r = roteiro.carregar(a.roteiro)
            erros, avisos = roteiro.validar(r, cfg, producao.historico(r.get("id")))
            erros = producao.erros_de_canal(r, Path(a.roteiro), cfg) + erros
            if producao.modo(cfg) == "animacao":  # confere a tela e desenha um quadro de cada parte
                from . import animacao
                poses = producao.poses_por_nome(producao.mascote_do_canal(cfg, Path(a.roteiro).parent))
                erros_anim, avisos_anim = animacao.validar(r, cfg, Path(a.roteiro), poses, ensaio=True,
                                                           pasta=_pasta_do_roteiro(r))
                erros, avisos = erros + erros_anim, avisos + avisos_anim
            print(f"Duração estimada: {roteiro.duracao_estimada(r):.0f} s")
            for e in erros:
                print(f"ERRO: {e}")
            for v in avisos:
                print(f"aviso: {v}")
            print("Roteiro aprovado na validação." if not erros else "Corrija os erros e valide de novo.")
            return 1 if erros else 0
        elif a.cmd == "previa":
            from . import animacao, producao, roteiro, sincronia
            if producao.modo(cfg) != "animacao":
                raise ErroAPI("A prévia é do modo animação ([video] modo = \"animacao\" no config.toml). No modo "
                              "imagens, confira os mapas com python -m studio mapa.")
            r = roteiro.carregar(a.roteiro)
            caminho = Path(a.roteiro)
            poses = producao.poses_por_nome(producao.mascote_do_canal(cfg, caminho.parent))
            palavras, narr = None, None
            if a.audio:
                narr = Path(a.audio)
                if a.tempos:
                    palavras = json.loads(Path(a.tempos).read_text(encoding="utf-8"))
                else:
                    palavras, avisos_sinc = sincronia.alinhar(narr, roteiro.narracao(r))
                    for v in avisos_sinc:
                        print(f"aviso: {v}")
            elif a.video:
                raise ErroAPI("O vídeo da prévia precisa da narração: use --audio <narracao.mp3> com --video.")
            quadros = [float(x.replace(",", ".")) for x in a.quadros.split(";" if ";" in a.quadros else ",")
                       if x.strip()] if a.quadros else None
            res = animacao.previa(r, caminho, cfg, poses, _pasta_do_roteiro(r) / "previa", palavras, narr,
                                  video=a.video, instantes=quadros)
            if a.video:
                print(f"Vídeo da prévia: {_caminho(res['video'])} ({res['duracao']:.1f} s)")
                for v in res["avisos"]:
                    print(f"aviso: {v}")
            else:
                print(f"Folha da prévia: {_caminho(res['folha'])} (quadros em "
                      f"{', '.join(f'{t:g}' for t in res['instantes'])} s; o vídeo terá uns {res['duracao']:.0f} s)")
                if not a.audio:
                    print("Os tempos são estimados: com a narração gravada, use --audio para ver os tempos reais.")
        elif a.cmd == "mapa":
            from . import capa, mapas, roteiro
            r = roteiro.carregar(a.roteiro)
            # com o gancho, os nomes do mapa da cena 1 desviam do texto escrito na tela (como na produção)
            gancho = (capa.area_do_gancho(capa.texto(r), cfg["video"])
                      if cfg["video"].get("gancho_na_tela") and len(r["cenas"]) > 1 else None)
            pasta = _pasta_do_roteiro(r) / "previa"
            feitos = 0
            for i, c in enumerate(r["cenas"], 1):
                if c.get("mapa") is not None and a.cena in (None, i):
                    destino = pasta / f"mapa_cena_{i:02d}.png"
                    print(f"Cena {i}: {mapas.desenhar(c['mapa'], cfg['video'], destino, gancho if i == 1 else None)}")
                    if gancho and i == 1:  # como a cena 1 abre o vídeo: o mapa com a pergunta escrita por cima
                        from PIL import Image
                        v = cfg["video"]
                        fundo = Image.open(destino).convert("RGBA").resize((v["largura"], v["altura"]))
                        texto = capa.desenhar_gancho(capa.texto(r), v, pasta / "gancho.png")
                        Image.alpha_composite(fundo, Image.open(texto)).convert("RGB").save(pasta / "abertura.png")
                        print(f"Abertura (cena 1 com a pergunta na tela): {pasta / 'abertura.png'}")
                    feitos += 1
            if not feitos:
                print("Nenhuma cena com mapa nesse roteiro." if a.cena is None else f"A cena {a.cena} não tem mapa.")
        elif a.cmd == "paises":
            from . import mapas
            achados = mapas.buscar(a.busca)
            for c, nome in achados:
                print(f"{c:<6} {nome}")
            if not achados:
                print("Nada encontrado. Tente parte do nome, ex.: python -m studio paises guiana")
        elif a.cmd == "produzir":
            from . import producao
            r = producao.produzir(a.roteiro, cfg, audio=a.audio, tempos=a.tempos, musica=a.musica,
                                  sem_musica=a.sem_musica, forcar=a.forcar, refazer_imagens=a.refazer_imagens)
            print(f"Vídeo: {r['video']} ({r['duracao']:.1f} s)\nRevisão: {r['revisao']}")
            if r.get("capa"):
                print(f"Capa: {r['capa']}")
            for v in r["avisos"]:
                print(f"aviso: {v}")
        elif a.cmd == "aprovar":
            from . import publicacao
            print(f"{publicacao.aprovar(a.id, a.nota)['id']}: aprovado.")
        elif a.cmd == "reprovar":
            from . import publicacao
            print(f"{publicacao.reprovar(a.id, a.motivo)['id']}: reprovado.")
        elif a.cmd == "publicar":
            from . import publicacao
            reg = publicacao.publicar(a.id, cfg, _horario(a.agendar))
            pub = reg["publicacao"]
            quando = f" para {reg['agendado_para']}" if reg.get("agendado_para") else ""
            if pub.get("servico") == "buffer":
                print(f"{reg['id']}: {reg['status']}{quando}. Posts no Buffer: {', '.join(pub['posts'])}.")
                aviso = publicacao.aviso_youtube(reg, cfg)
                if aviso:
                    print(aviso)
                if pub.get("sem_capa"):
                    print(f"aviso: o Buffer recusou a capa escolhida no {', '.join(pub['sem_capa'])}; "
                          "o post foi criado com a capa que a rede escolher.")
                for rede, msg in (pub.get("falhas") or {}).items():
                    print(f"falhou no {rede}: {msg}", file=sys.stderr)
                if pub.get("falhas"):
                    return 1
            else:
                print(f"{reg['id']}: {reg['status']}{quando}. Ids: {pub['request_id'] or pub['job_id']}")
        elif a.cmd == "status":
            from . import publicacao
            reg = publicacao.atualizar_status(a.id)
            quando = f" para {reg['agendado_para']}" if reg.get("status") == "agendado" else ""
            print(f"{reg['id']}: {reg['status']}{quando} ({reg['publicacao'].get('status')})")
            privacidade = ((reg["publicacao"].get("youtube") or {}).get("privacidade")) or "publico"
            for plat, res in (reg["publicacao"].get("resultados") or {}).items():
                print(f"  {plat}: {publicacao.descrever(res, privacidade if plat == 'youtube' else 'publico')}")
            for plat, msg in (reg["publicacao"].get("falhas") or {}).items():
                print(f"  {plat}: não foi enviado ({msg})")
        elif a.cmd == "cancelar":
            from . import publicacao
            print(f"{publicacao.cancelar(a.id)['id']}: agendamento cancelado; o vídeo voltou a 'aprovado'.")
        elif a.cmd == "canais":
            from . import buffer
            lista = buffer.canais(buffer.organizacao(cfg))
            for c in lista:
                avisos = [t for t, sim in (("desconectado", c.get("isDisconnected")),
                                           ("fila pausada", c.get("isQueuePaused"))) if sim]
                print(f"{buffer.rede_do_canal(c) or c.get('service'):<10} {buffer.nome_do_canal(c)}  "
                      f"(tipo {c.get('type')}, id {c.get('id')})" + (f"  ATENÇÃO: {', '.join(avisos)}" if avisos else ""))
            faltam = [p for p in cfg["canal"]["plataformas"] if not any(buffer.rede_do_canal(c) == p for c in lista)]
            if faltam:
                print(f"Faltam ligar no Buffer: {', '.join(faltam)}", file=sys.stderr)
                return 1
        elif a.cmd == "coletar-metricas":
            from . import metricas
            n, falhas = metricas.coletar(cfg)
            print(f"{n} leituras novas em {_caminho(metricas.ARQUIVO)}")
            for f in falhas:
                print(f"falhou: {f}", file=sys.stderr)
        elif a.cmd == "registrar-youtube":
            from . import metricas
            texto = sys.stdin.read() if a.arquivo == "-" else Path(a.arquivo).read_text(encoding="utf-8")
            dados = json.loads(texto)
            if isinstance(dados, dict):
                dados = dados.get("data") or dados.get("result") or dados.get("rows") or []
            print(f"{metricas.registrar_youtube(dados)} leituras do YouTube gravadas")
        elif a.cmd == "aprender":
            from . import aprendizado
            min_horas = a.min_horas if a.min_horas is not None else cfg.get("metricas", {}).get("min_horas", 48)
            print(f"Relatório: {aprendizado.relatorio(cfg, min_horas)}")
        elif a.cmd == "situacao":
            _situacao(cfg)
    except ErroAPI as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
