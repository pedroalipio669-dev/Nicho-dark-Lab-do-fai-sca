"""Publicação pelo Buffer com a API simulada: envio, agendamento, falhas, status, cancelamento e métricas."""
import contextlib
import copy
import io
import json
import re
import shutil
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

from studio import __main__ as cli
from studio import buffer, config, metricas, producao, publicacao, util

VID = "teste-buffer"
ORG = "org-1"


def _canais():
    return [{"id": f"c-{rede}", "name": rede, "displayName": f"Planisfério ({rede})", "service": rede,
             "type": "business", "isDisconnected": False, "isQueuePaused": False}
            for rede in ("youtube", "tiktok", "instagram")]


class Resposta:
    def __init__(self, dados):
        self.dados = dados

    def json(self):
        return self.dados


class BufferFalso:
    """Imita a API do Buffer: guarda cada chamada e responde conforme a consulta."""

    def __init__(self):
        self.chamadas = []
        self.canais = _canais()
        self.posts = {}              # id do post -> post
        self.recusar = {}            # id do canal -> mensagem do createPost
        self.sem_resposta = set()    # ids de canal em que o createPost cai sem resposta
        self.recusar_capa = set()    # ids de canal que recusam o post com capa escolhida (thumbnailOffset)
        self.assets = {}             # id do asset -> fila de status (o último se repete)
        self.n_envios = 0

    def consultas(self, trecho=""):
        return [kw["json"]["query"] for _, url, kw in self.chamadas if url == buffer.API and trecho in kw["json"]["query"]]

    def envios(self):
        return [kw for _, url, kw in self.chamadas if url == buffer.ENVIOS]

    def __call__(self, metodo, url, **kw):
        self.chamadas.append((metodo, url, kw))
        if url == buffer.ENVIOS:
            self.n_envios += 1
            asset = f"asset-{self.n_envios}"
            self.assets[asset] = ["processing", "ready"]
            return Resposta({"id": asset, "type": "video", "status": "processing"})
        assert url == buffer.API, url
        q = kw["json"]["query"]
        if "organizations" in q:
            return Resposta({"data": {"account": {"organizations": [{"id": ORG, "name": "Planisfério"}]}}})
        if "channels(" in q:
            return Resposta({"data": {"channels": self.canais}})
        if "assets(" in q:
            asset = re.search(r'ids: \["([^"]+)"\]', q).group(1)
            fila = self.assets.get(asset)
            if not fila:
                return Resposta({"data": {"assets": {"edges": []}}})
            status = fila.pop(0) if len(fila) > 1 else fila[0]
            return Resposta({"data": {"assets": {"edges": [{"node": {"id": asset, "status": status}}]}}})
        if "createPost" in q:
            canal = re.search(r'channelId: "([^"]+)"', q).group(1)
            if canal in self.sem_resposta:
                raise util.ErroAPI(f"POST {url}: Connection reset by peer")
            if canal in self.recusar:
                return Resposta({"data": {"createPost": {"message": self.recusar[canal]}}})
            if canal in self.recusar_capa and "thumbnailOffset" in q:
                return Resposta({"data": {"createPost": {"message": "Invalid video thumbnail offset"}}})
            pid = f"post-{canal}-{len(self.posts)}"
            due = re.search(r'dueAt: "([^"]+)"', q)
            self.posts[pid] = {"id": pid, "status": "scheduled", "dueAt": due.group(1) if due else None,
                               "sentAt": None, "externalLink": None, "error": None, "canal": canal}
            return Resposta({"data": {"createPost": {"post": {"id": pid, "status": "scheduled"}}}})
        if "deletePost" in q:
            pid = re.search(r'id: "([^"]+)"', q).group(1)
            self.posts.pop(pid, None)
            return Resposta({"data": {"deletePost": {"id": pid}}})
        if "post(input" in q:
            achados = re.findall(r'(p\d+): post\(input: \{id: "([^"]+)"\}\)', q)
            return Resposta({"data": {apelido: self.posts.get(pid) for apelido, pid in achados}})
        raise AssertionError(f"consulta inesperada: {q[:200]}")

    def enviar_todos(self, horas_atras: float, metricas_por_canal: dict):
        """Marca os posts como publicados há `horas_atras` horas, com métricas."""
        quando = (util.agora() - timedelta(hours=horas_atras)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        links = {"c-youtube": "https://www.youtube.com/shorts/abcDEF12345",
                 "c-tiktok": "https://www.tiktok.com/@planisferio/video/7451234567890123456",
                 "c-instagram": "https://www.instagram.com/reel/DAbc123xyz/"}
        for p in self.posts.values():
            p.update(status="sent", sentAt=quando, externalLink=links[p["canal"]],
                     metrics=[{"type": t, "value": v, "unit": "count"}
                              for t, v in metricas_por_canal.get(p["canal"], {}).items()])


def _proibido(*a, **kw):
    raise AssertionError("chamada ao Upload-Post num teste do Buffer")


class TestBuffer(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(config.DADOS, ignore_errors=True)
        shutil.rmtree(config.PRODUCAO, ignore_errors=True)
        self.cfg = copy.deepcopy(config.carregar())
        self.cfg["publicacao"].update(servico="buffer", buffer_organizacao="")
        self.cfg["publicacao"].pop("buffer_canais", None)  # o Buffer falso tem um canal de cada rede
        self.cfg["publicacao"].update(youtube_privacidade="publico", youtube_antecedencia_min=0)
        self.roteiro = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))
        self.roteiro["id"] = VID
        (config.DADOS / "roteiros").mkdir(parents=True)
        (config.DADOS / "roteiros" / f"{VID}.json").write_text(json.dumps(self.roteiro, ensure_ascii=False),
                                                               encoding="utf-8")
        pasta = config.PRODUCAO / VID
        pasta.mkdir(parents=True)
        self.final = pasta / "final.mp4"
        self.final.write_bytes(b"video de teste " * 1000)
        util.salvar({"id": VID, "status": "aguardando_aprovacao", "arquivo_sha1": util.sha1_arquivo(self.final),
                     "duracao_seg": 70.0, "titulo": self.roteiro["titulo"]})
        self.falso = BufferFalso()
        self._antes = (buffer.http, buffer._dormir, publicacao.http, metricas.http)
        buffer.http, buffer._dormir = self.falso, lambda s: None
        publicacao.http = metricas.http = _proibido

    def tearDown(self):
        buffer.http, buffer._dormir, publicacao.http, metricas.http = self._antes

    def _aprovar_e_publicar(self, agendar="auto"):
        publicacao.aprovar(VID)
        return publicacao.publicar(VID, self.cfg, agendar)

    def test_nao_publica_sem_aprovacao(self):
        with self.assertRaises(util.ErroAPI):
            publicacao.publicar(VID, self.cfg, "auto")
        self.assertEqual(self.falso.chamadas, [])

    def test_agenda_nas_tres_redes(self):
        reg = self._aprovar_e_publicar()
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(sorted(reg["publicacao"]["posts"]), ["instagram", "tiktok", "youtube"])
        self.assertEqual(reg["publicacao"]["falhas"], {})
        # o vídeo vai uma vez só, pelo protocolo tus, e é esperado até ficar pronto
        envios = self.falso.envios()
        self.assertEqual(len(envios), 1)
        cab = envios[0]["headers"]
        self.assertEqual(cab["Tus-Resumable"], "1.0.0")
        self.assertEqual(cab["Upload-Length"], str(self.final.stat().st_size))
        self.assertIn("filename dGVzdGUtYnVmZmVyLm1wNA==", cab["Upload-Metadata"])  # teste-buffer.mp4
        self.assertTrue(cab["Authorization"].startswith("Bearer "))
        self.assertEqual(envios[0]["tentativas"], 1)
        self.assertEqual(len(self.falso.consultas("assets(")), 2)  # processing, depois ready
        # um post por rede, no horário da grade convertido para UTC, nunca repetido em erro
        criados = self.falso.consultas("createPost")
        self.assertEqual(len(criados), 3)
        esperado = (datetime.fromisoformat(reg["agendado_para"]).replace(tzinfo=ZoneInfo("America/Sao_Paulo"))
                    .astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))
        for q in criados:
            self.assertIn(f'dueAt: "{esperado}"', q)
            self.assertIn("mode: customScheduled", q)
            self.assertIn("schedulingType: automatic", q)
            self.assertIn("isAiGenerated: true", q)
            self.assertIn('assets: [{video: {id: "asset-1"}}]', q)
        self.assertTrue(all(kw["tentativas"] == 1 for _, url, kw in self.falso.chamadas
                            if url == buffer.API and "mutation" in kw["json"]["query"]))
        yt = next(q for q in criados if '"c-youtube"' in q)
        self.assertIn('categoryId: "27"', yt)
        self.assertIn("type: short", yt)
        self.assertIn("madeForKids: false", yt)
        self.assertIn("Fontes:", yt)
        self.assertIn(json.dumps(self.roteiro["titulo"], ensure_ascii=False), yt)
        ig = next(q for q in criados if '"c-instagram"' in q)
        self.assertIn("type: reel", ig)
        self.assertIn("shouldShareToFeed: true", ig)
        self.assertNotIn("Fontes:", ig)

    def _com_capa(self, capa_ms=69700):
        reg = util.buscar(VID)
        reg["capa_ms"] = capa_ms
        util.salvar(reg)

    def test_capa_no_tiktok_e_no_instagram(self):
        self._com_capa()
        reg = self._aprovar_e_publicar()
        self.assertEqual(reg["publicacao"]["sem_capa"], [])
        criados = self.falso.consultas("createPost")
        self.assertEqual(len(criados), 3)
        for canal in ("c-tiktok", "c-instagram"):
            q = next(q for q in criados if f'"{canal}"' in q)
            self.assertIn('assets: [{video: {id: "asset-1", metadata: {thumbnailOffset: 69700}}}]', q)
        yt = next(q for q in criados if '"c-youtube"' in q)  # no YouTube o Buffer não escolhe a capa
        self.assertIn('assets: [{video: {id: "asset-1"}}]', yt)

    def test_capa_recusada_vai_com_a_da_rede(self):
        self._com_capa()
        self.falso.recusar_capa.add("c-tiktok")
        reg = self._aprovar_e_publicar()
        self.assertEqual(sorted(reg["publicacao"]["posts"]), ["instagram", "tiktok", "youtube"])
        self.assertEqual(reg["publicacao"]["falhas"], {})
        self.assertEqual(reg["publicacao"]["sem_capa"], ["tiktok"])
        tiktok = [q for q in self.falso.consultas("createPost") if '"c-tiktok"' in q]
        self.assertEqual(len(tiktok), 2)  # recusado com a capa, criado sem ela
        self.assertIn("thumbnailOffset", tiktok[0])
        self.assertNotIn("thumbnailOffset", tiktok[1])
        self.assertEqual(len([p for p in self.falso.posts.values() if p["canal"] == "c-tiktok"]), 1)

    def test_recusa_sem_capa_nao_repete(self):
        self.falso.recusar["c-tiktok"] = "Channel is disconnected"
        reg = self._aprovar_e_publicar()  # sem capa_ms: a recusa vira falha, sem segunda tentativa
        self.assertIn("disconnected", reg["publicacao"]["falhas"]["tiktok"])
        self.assertEqual(len([q for q in self.falso.consultas("createPost") if '"c-tiktok"' in q]), 1)

    def test_falha_parcial_e_nova_tentativa(self):
        self.falso.recusar["c-instagram"] = "Instagram personal profiles only support notification publishing."
        reg = self._aprovar_e_publicar()
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(sorted(reg["publicacao"]["posts"]), ["tiktok", "youtube"])
        self.assertIn("personal profiles", reg["publicacao"]["falhas"]["instagram"])
        horario = reg["agendado_para"]
        # o dono passou o Instagram para conta profissional: só o Instagram é enviado, no mesmo horário
        del self.falso.recusar["c-instagram"]
        n = len(self.falso.chamadas)
        reg = publicacao.publicar(VID, self.cfg, "auto")
        novas = self.falso.chamadas[n:]
        criados = [kw["json"]["query"] for _, url, kw in novas if url == buffer.API and "createPost" in kw["json"]["query"]]
        self.assertEqual(len(criados), 1)
        self.assertIn('"c-instagram"', criados[0])
        self.assertFalse([1 for _, url, _ in novas if url == buffer.ENVIOS])  # reaproveitou o vídeo enviado
        self.assertEqual(reg["agendado_para"], horario)
        self.assertEqual(sorted(reg["publicacao"]["posts"]), ["instagram", "tiktok", "youtube"])
        self.assertEqual(reg["publicacao"]["falhas"], {})
        with self.assertRaises(util.ErroAPI):  # já está em todas as redes
            publicacao.publicar(VID, self.cfg, "auto")

    def test_nenhuma_rede_aceita(self):
        for c in ("c-youtube", "c-tiktok", "c-instagram"):
            self.falso.recusar[c] = "Video is too long."
        with self.assertRaises(util.ErroAPI) as erro:
            self._aprovar_e_publicar()
        self.assertIn("Video is too long", str(erro.exception))
        reg = util.buscar(VID)
        self.assertEqual(reg["status"], "aprovado")
        self.assertEqual(reg["publicacao"]["asset_id"], "asset-1")
        # na próxima tentativa, o vídeo já enviado é reaproveitado, mesmo sem o final.mp4 nesta máquina
        self.falso.recusar.clear()
        self.final.unlink()
        reg = publicacao.publicar(VID, self.cfg, "auto")
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(len(self.falso.envios()), 1)

    def test_sem_resposta_avisa_que_pode_ter_criado(self):
        self.falso.sem_resposta.add("c-tiktok")
        reg = self._aprovar_e_publicar()
        self.assertTrue(reg["publicacao"]["falhas"]["tiktok"].startswith(buffer.SEM_CONFIRMACAO))
        self.assertEqual(len(self.falso.consultas("createPost")), 3)  # nenhuma repetição automática

    def test_confere_canais_antes_de_enviar(self):
        self.falso.canais[1]["isDisconnected"] = True
        self.falso.canais = [c for c in self.falso.canais if c["service"] != "instagram"]
        with self.assertRaises(util.ErroAPI) as erro:
            self._aprovar_e_publicar()
        self.assertIn("tiktok: o canal Planisfério (tiktok) está desconectado", str(erro.exception))
        self.assertIn("instagram: nenhum canal ligado", str(erro.exception))
        self.assertEqual(self.falso.envios(), [])
        self.assertEqual(util.buscar(VID)["status"], "aprovado")

    def test_dois_canais_da_mesma_rede(self):
        # outro canal do projeto ligado no mesmo Buffer: sem os ids fixos, recusa antes de enviar
        self.falso.canais += [dict(c, id=f"outro-{c['service']}", displayName=f"Outro ({c['service']})")
                              for c in _canais()]
        with self.assertRaises(util.ErroAPI) as erro:
            self._aprovar_e_publicar()
        self.assertIn("youtube: 2 canais ligados", str(erro.exception))
        self.assertIn("[publicacao.buffer_canais]", str(erro.exception))
        self.assertEqual(self.falso.envios(), [])
        # com os ids fixos no config.toml, cada post vai para o canal certo
        self.cfg["publicacao"]["buffer_canais"] = {rede: f"c-{rede}" for rede in ("youtube", "tiktok", "instagram")}
        reg = publicacao.publicar(VID, self.cfg, "auto")
        self.assertEqual(reg["status"], "agendado")
        criados = self.falso.consultas("createPost")
        self.assertEqual(len(criados), 3)
        self.assertFalse(any("outro-" in q for q in criados))
        # id fixo que não existe mais no Buffer (canal religado com outro id): recusa e diz qual
        self.cfg["publicacao"]["buffer_canais"]["tiktok"] = "sumiu"
        self.assertEqual(buffer.canais_por_rede(self.cfg, ORG, ["youtube"])["youtube"]["id"], "c-youtube")
        with self.assertRaises(util.ErroAPI) as erro:
            buffer.canais_por_rede(self.cfg, ORG, ["youtube", "tiktok"])
        self.assertIn("tiktok: nenhum canal ligado no Buffer com o id sumiu", str(erro.exception))

    def test_arquivo_diferente_do_aprovado(self):
        publicacao.aprovar(VID)
        self.final.write_bytes(b"outro video")
        with self.assertRaises(util.ErroAPI):
            publicacao.publicar(VID, self.cfg, "auto")
        self.assertEqual(self.falso.envios(), [])

    def test_horario_que_ja_passou(self):
        with self.assertRaises(util.ErroAPI):
            self._aprovar_e_publicar("2020-01-01T12:00:00")
        self.assertEqual(self.falso.chamadas, [])

    def test_youtube_privado_e_antes(self):
        """O vídeo sobe privado no YouTube meia hora antes; o dono o deixa público à mão."""
        self.cfg["publicacao"].update(youtube_privacidade="privado", youtube_antecedencia_min=30)
        reg = self._aprovar_e_publicar()
        slot = datetime.fromisoformat(reg["agendado_para"]).replace(tzinfo=ZoneInfo("America/Sao_Paulo"))
        self.assertGreater(slot, util.agora() + timedelta(minutes=50))  # folga para o YouTube subir antes

        def utc(d):
            return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

        criados = self.falso.consultas("createPost")
        self.assertEqual(len(criados), 3)
        yt = next(q for q in criados if '"c-youtube"' in q)
        self.assertIn(f'dueAt: "{utc(slot - timedelta(minutes=30))}"', yt)
        self.assertIn("privacy: private", yt)
        for q in criados:
            if q is not yt:
                self.assertIn(f'dueAt: "{utc(slot)}"', q)  # TikTok e Instagram no horário da grade
                self.assertNotIn("privacy", q)
        self.assertEqual(reg["publicacao"]["youtube"],
                         {"privacidade": "privado", "agendado_utc": utc(slot - timedelta(minutes=30))})
        aviso = publicacao.aviso_youtube(reg, self.cfg)
        self.assertIn(f"sobe em {slot - timedelta(minutes=30):%Y-%m-%d às %H:%M}", aviso)
        self.assertIn("como privado; deixe público no YouTube Studio", aviso)
        self.assertEqual(publicacao.descrever({"success": True, "post_url": "u"}, "privado"),
                         "enviado como privado u (o dono deixa público no YouTube Studio)")
        self.assertEqual(publicacao.descrever({"success": True, "post_url": "u"}), "publicado u")

    def test_youtube_publico_sem_aviso(self):
        reg = self._aprovar_e_publicar()
        self.assertEqual(reg["publicacao"]["youtube"], {"privacidade": "publico"})
        self.assertIsNone(publicacao.aviso_youtube(reg, self.cfg))
        self.assertNotIn("privacy", next(q for q in self.falso.consultas("createPost") if '"c-youtube"' in q))

    def test_horario_do_youtube_perto_demais(self):
        """Se a meia hora antes já passou, o YouTube vai o mais cedo possível, nunca depois das outras redes."""
        formato = "%Y-%m-%dT%H:%M:%S.000Z"
        agora = util.agora().astimezone(timezone.utc).replace(microsecond=0)
        daqui_15 = (agora + timedelta(minutes=15)).strftime(formato)
        yt = datetime.strptime(publicacao.horario_youtube(daqui_15, timedelta(minutes=30)), formato)
        yt = yt.replace(tzinfo=timezone.utc)
        self.assertGreaterEqual(yt, agora + timedelta(minutes=9))
        self.assertLessEqual(yt, agora + timedelta(minutes=15))
        daqui_7 = (agora + timedelta(minutes=7)).strftime(formato)
        self.assertEqual(publicacao.horario_youtube(daqui_7, timedelta(minutes=30)), daqui_7)
        daqui_2h = (agora + timedelta(hours=2)).strftime(formato)
        self.assertEqual(publicacao.horario_youtube(daqui_2h, timedelta(minutes=30)),
                         (agora + timedelta(minutes=90)).strftime(formato))

    def test_privacidade_invalida_nao_envia_nada(self):
        self.cfg["publicacao"]["youtube_privacidade"] = "secreto"
        with self.assertRaises(util.ErroAPI) as erro:
            self._aprovar_e_publicar()
        self.assertIn("youtube_privacidade", str(erro.exception))
        self.assertEqual(self.falso.chamadas, [])

    def test_status_e_metricas(self):
        self._aprovar_e_publicar()
        self.falso.enviar_todos(50, {
            "c-youtube": {"views": 1200, "likes": 80, "comments": 9, "shares": 5, "follows": 3},
            "c-tiktok": {"views": 3000, "likes": 150, "reactions": 999, "comments": 20, "shares": 40, "saves": 12,
                         "averageTimeWatched": 35.0, "reach": 2800},
            "c-instagram": {"views": 900, "reactions": 60, "saves": 7, "averageTimeWatched": 28.0},
        })
        n_antes = len(self.falso.chamadas)
        n, falhas = metricas.coletar(self.cfg)
        self.assertEqual((n, falhas), (3, []))
        self.assertEqual(len(self.falso.chamadas) - n_antes, 1)  # status e métricas numa consulta só
        reg = util.buscar(VID)
        self.assertEqual(reg["status"], "publicado")
        self.assertEqual(reg["publicacao"]["status"], "concluido")
        res = reg["publicacao"]["resultados"]
        self.assertEqual(res["youtube"]["platform_post_id"], "abcDEF12345")
        self.assertEqual(res["tiktok"]["platform_post_id"], "7451234567890123456")
        self.assertEqual(res["instagram"]["platform_post_id"], "DAbc123xyz")
        self.assertEqual(metricas.videos_do_youtube().get("abcDEF12345", {}).get("id"), VID)  # Windsor acha o vídeo
        linhas = {l["plataforma"]: l for l in metricas.ler()}
        self.assertEqual(linhas["tiktok"]["fonte"], "buffer")
        self.assertEqual(float(linhas["tiktok"]["likes"]), 150)  # "likes" antes de "reactions"
        self.assertEqual(float(linhas["instagram"]["likes"]), 60)
        self.assertEqual(float(linhas["tiktok"]["retencao_media_pct"]), 50.0)  # 35 s de 70 s
        self.assertEqual(float(linhas["youtube"]["inscritos_ganhos"]), 3)
        self.assertEqual(linhas["youtube"]["retencao_media_pct"], "")
        self.assertEqual(json.loads(linhas["tiktok"]["extras"]), {"reactions": 999, "reach": 2800})
        self.assertTrue(all(49 <= float(l["horas_desde_publicacao"]) <= 51 for l in linhas.values()))

    def test_metricas_param_depois_da_janela(self):
        self._aprovar_e_publicar()
        self.falso.enviar_todos(24 * 40, {c: {"views": 10} for c in ("c-youtube", "c-tiktok", "c-instagram")})
        n, _ = metricas.coletar(self.cfg)
        self.assertEqual(n, 1)  # 40 dias: o Buffer só atualiza o YouTube (até 90 dias)
        self.assertEqual(metricas.ler()[0]["plataforma"], "youtube")

    def test_status_mostra_erro_da_rede(self):
        self._aprovar_e_publicar()
        pid = next(p for p in self.falso.posts.values() if p["canal"] == "c-tiktok")["id"]
        self.falso.posts[pid].update(status="error", error={"message": "TikTok rejected the video"})
        reg = publicacao.atualizar_status(VID)
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(reg["publicacao"]["status"], "com_erro")
        self.assertEqual(publicacao.descrever(reg["publicacao"]["resultados"]["tiktok"]),
                         "falhou: TikTok rejected the video")
        self.assertEqual(publicacao.descrever(reg["publicacao"]["resultados"]["youtube"]), "agendado")

    def test_cancelar_e_publicar_de_novo(self):
        self._aprovar_e_publicar()
        reg = publicacao.cancelar(VID)
        self.assertEqual(reg["status"], "aprovado")
        self.assertEqual(self.falso.posts, {})
        self.assertEqual(len(self.falso.consultas("deletePost")), 3)
        self.assertNotIn("posts", reg["publicacao"])
        with self.assertRaises(util.ErroAPI):  # nada mais para cancelar
            publicacao.cancelar(VID)
        reg = publicacao.publicar(VID, self.cfg, "auto")
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(len(self.falso.envios()), 1)  # mesmo vídeo, sem novo envio

    def test_nao_cancela_o_que_ja_saiu(self):
        self._aprovar_e_publicar()
        pid = next(iter(self.falso.posts))
        self.falso.posts[pid]["status"] = "sent"
        with self.assertRaises(util.ErroAPI):
            publicacao.cancelar(VID)
        self.assertEqual(len(self.falso.posts), 3)
        self.assertEqual(self.falso.consultas("deletePost"), [])

    def test_nao_produz_por_cima_de_video_agendado(self):
        self._aprovar_e_publicar()
        rascunho = config.DADOS / "rascunhos" / f"{VID}.json"
        rascunho.parent.mkdir(parents=True, exist_ok=True)
        rascunho.write_text(json.dumps(self.roteiro, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(util.ErroAPI) as erro:
            producao.produzir(rascunho, self.cfg)
        self.assertIn("cancelar", str(erro.exception))

    def test_linha_de_comando(self):
        publicacao.aprovar(VID)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()), \
                mock.patch.object(config, "carregar", lambda caminho=None: self.cfg):
            self.assertEqual(cli.main(["canais"]), 0)
            self.assertEqual(cli.main(["publicar", VID, "--agendar", "auto"]), 0)
            self.assertEqual(cli.main(["status", VID]), 0)
            self.assertEqual(cli.main(["situacao"]), 0)
        texto = saida.getvalue()
        self.assertIn("Canal: planisferio (Planisfério, pt-BR, geografia)", texto)
        self.assertIn("youtube    Planisfério (youtube)", texto)
        self.assertIn("Posts no Buffer: youtube, tiktok, instagram", texto)
        self.assertIn("  tiktok: agendado", texto)


class TestBufferPartes(unittest.TestCase):
    def test_literal(self):
        texto = 'Diga "olá"\nao mundo 🌍 \\ fim'
        self.assertEqual(json.loads(buffer.literal(texto)), texto)
        self.assertEqual(buffer.literal({"mode": buffer.Enum("customScheduled"), "n": 3, "ok": False, "x": None,
                                         "lista": ["a", 1.5]}),
                         '{mode: customScheduled, n: 3, ok: false, x: null, lista: ["a", 1.5]}')
        with self.assertRaises(ValueError):
            buffer.literal(buffer.Enum("short } mutation {"))
        with self.assertRaises(ValueError):
            buffer.literal({"a b": 1})

    def test_cortar_como_as_redes_contam(self):
        self.assertEqual(buffer.cortar("abc", 3), "abc")
        self.assertEqual(buffer.cortar("🌍🌍", 3), "🌍…")  # emoji vale 2
        self.assertEqual(buffer._tamanho("a\nb", quebra=2), 4)  # no Instagram, a quebra de linha vale 2
        self.assertLessEqual(buffer._tamanho(buffer.cortar("x" * 3000, 2200)), 2200)

    def test_youtube_sem_menor_e_maior(self):
        cfg = config.carregar()
        roteiro = {"titulo": "Brasil > Europa? <sim>", "legenda": "a < b", "hashtags": ["#geo"], "fontes": []}
        entrada = buffer.montar_post("youtube", "c", roteiro, cfg, "asset")
        self.assertEqual(entrada["metadata"]["youtube"]["title"], "Brasil › Europa? ‹sim›")
        self.assertNotIn("<", entrada["text"])
        self.assertEqual(entrada["mode"], "shareNow")  # sem horário: publica na hora
        self.assertNotIn("dueAt", entrada)
        self.assertEqual(buffer.montar_post("youtube", "c", roteiro, cfg, "a", capa_ms=1500)["assets"],
                         [{"video": {"id": "a"}}])
        self.assertEqual(buffer.montar_post("instagram", "c", roteiro, cfg, "a", capa_ms=1500)["assets"],
                         [{"video": {"id": "a", "metadata": {"thumbnailOffset": 1500}}}])

    def test_id_na_rede(self):
        self.assertEqual(buffer.id_na_rede("youtube", "https://youtu.be/abcDEF12345"), "abcDEF12345")
        self.assertEqual(buffer.id_na_rede("youtube", "https://www.youtube.com/watch?v=abcDEF12345&t=1"), "abcDEF12345")
        self.assertIsNone(buffer.id_na_rede("youtube", None))
        self.assertIsNone(buffer.id_na_rede("tiktok", "https://www.tiktok.com/@x"))

    def test_para_utc(self):
        amanha = (util.agora() + timedelta(days=1)).astimezone(ZoneInfo("America/Sao_Paulo"))
        local = amanha.strftime("%Y-%m-%dT%H:%M:00")
        esperado = amanha.replace(second=0).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        self.assertEqual(buffer.para_utc(local, "America/Sao_Paulo"), esperado)
        with self.assertRaises(util.ErroAPI):
            buffer.para_utc("amanhã às 7", "America/Sao_Paulo")

    def test_erros_da_api(self):
        antes = buffer.http
        try:
            buffer.http = lambda *a, **kw: Resposta({"errors": [{"message": "Not authorized",
                                                                  "extensions": {"code": "UNAUTHORIZED"}}]})
            with self.assertRaises(buffer.Recusa) as erro:
                buffer.consulta("query { account { organizations { id } } }")
            self.assertIn("BUFFER_API_KEY", str(erro.exception))

            def http_429(*a, **kw):
                raise util.ErroAPI("POST https://api.buffer.com respondeu HTTP 429: RATE_LIMIT_EXCEEDED")
            buffer.http = http_429
            with self.assertRaises(buffer.Recusa) as erro:
                buffer.consulta("query { x }")
            self.assertIn("espere", str(erro.exception))
            # erro em parte de uma consulta com vários posts: devolve o que veio
            buffer.http = lambda *a, **kw: Resposta({"data": {"p0": {"id": "a", "status": "sent"}, "p1": None},
                                                     "errors": [{"message": "Post not found"}]})
            self.assertEqual(list(buffer.posts(["a", "b"])), ["a"])
        finally:
            buffer.http = antes


if __name__ == "__main__":
    unittest.main()
