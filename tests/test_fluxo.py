"""Fluxo completo sem rede: produzir -> aprovar -> publicar -> status -> métricas -> aprendizado.

A produção roda de verdade (ffmpeg) com material sintético; as chamadas ao Upload-Post são simuladas.
A publicação pelo Buffer tem os próprios testes, em test_buffer.py.
"""
import copy
import json
import re
import shutil
import subprocess
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from studio import aprendizado, config, metricas, producao, publicacao, util
from tests import sintetico

TEM_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")
VID = "teste-fluxo"


class RespostaFalsa:
    def __init__(self, dados):
        self.dados = dados

    def json(self):
        return self.dados


class HttpFalso:
    """Guarda cada chamada e responde conforme a rota."""

    def __init__(self, rotas):
        self.rotas, self.chamadas = rotas, []

    def __call__(self, metodo, url, **kw):
        self.chamadas.append((metodo, url, kw))
        for trecho, resposta in self.rotas.items():
            if trecho in url:
                if isinstance(resposta, Exception):
                    raise resposta
                return RespostaFalsa(resposta(kw) if callable(resposta) else resposta)
        raise AssertionError(f"rota inesperada: {metodo} {url}")


def _cfg_rapida():
    """Configuração real com vídeo menor, para o teste rodar em poucos segundos."""
    cfg = copy.deepcopy(config.carregar())
    cfg["video"].update(largura=540, altura=960, fps=24, tamanho_legenda=44, margem_inferior_legenda=300,
                        gancho_na_tela=True)
    cfg["publicacao"].update(servico="upload-post", perfil="perfil-teste")
    return cfg


def _quadro(video, ms, destino):
    """O quadro do vídeo em `ms` milissegundos, como imagem RGB."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ms / 1000:.3f}", "-i", str(video),
                    "-frames:v", "1", str(destino)], check=True)
    return Image.open(destino).convert("RGB")


def _diferenca(a, b):
    """Diferença média por canal entre duas imagens (0 = iguais, 255 = opostas)."""
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def _limpar_dados():
    shutil.rmtree(config.DADOS, ignore_errors=True)
    shutil.rmtree(config.PRODUCAO, ignore_errors=True)


@unittest.skipUnless(TEM_FFMPEG, "precisa do ffmpeg")
class TestFluxo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _limpar_dados()
        cls.cfg = _cfg_rapida()
        cls.entrada = config.DADOS.parent / "entrada"
        arqs = sintetico.preparar(cls.entrada, config.RAIZ / "exemplos" / "roteiro-geografia.json", VID)
        cls.palavras = arqs["palavras"]
        cls.resultado = producao.produzir(arqs["roteiro"], cls.cfg, audio=str(arqs["audio"]),
                                          tempos=str(arqs["tempos"]), musica=str(arqs["musica"]))

    def setUp(self):
        self._http_pub, self._http_met = publicacao.http, metricas.http

    def tearDown(self):
        publicacao.http, metricas.http = self._http_pub, self._http_met

    def _falso(self, rotas):
        falso = HttpFalso(rotas)
        publicacao.http = metricas.http = falso
        return falso

    def test_1_video_final(self):
        final = self.resultado["video"]
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,channels",
                            "-of", "json", str(final)], capture_output=True, text=True, check=True)
        streams = json.loads(r.stdout)["streams"]
        video = next(s for s in streams if s["codec_type"] == "video")
        audio = next(s for s in streams if s["codec_type"] == "audio")
        self.assertEqual((video["width"], video["height"]), (540, 960))
        self.assertEqual(audio["channels"], 2)
        esperado = self.palavras[-1]["fim"] + 0.2 + self.cfg["video"]["sobra_final_seg"]
        self.assertAlmostEqual(self.resultado["duracao"], esperado, delta=0.3)
        reg = util.buscar(VID)
        self.assertEqual(reg["status"], "aguardando_aprovacao")
        revisao = (config.PRODUCAO / VID / "revisao.md").read_text(encoding="utf-8")
        self.assertIn(f"aprovado {VID}", revisao)
        self.assertIn("Mapa (globo)", revisao)  # as cenas com mapa aparecem descritas na revisão
        self.assertEqual(len(list((config.PRODUCAO / VID).glob("cena_*_mapa_*.png"))), 4)

    def test_1b_capa_fecha_o_video(self):
        pasta = config.PRODUCAO / VID
        capa = Image.open(self.resultado["capa"]).convert("RGB")
        self.assertEqual(capa.size, (540, 960))
        reg = util.buscar(VID)
        meio = (self.resultado["duracao"] - self.cfg["video"]["capa_seg"] / 2) * 1000
        self.assertAlmostEqual(reg["capa_ms"], meio, delta=1)
        # o quadro que o Buffer manda usar como capa é a capa, sem legenda por cima
        self.assertLess(_diferenca(_quadro(self.resultado["video"], reg["capa_ms"], pasta / "q_capa.png"), capa), 4)
        # o cartão dura capa_seg: pouco antes do começo dele ainda é a última cena
        inicio = reg["capa_ms"] / 1000 - self.cfg["video"]["capa_seg"] / 2
        antes = _quadro(self.resultado["video"], (inicio - 0.12) * 1000, pasta / "q_antes.png")
        self.assertGreater(_diferenca(antes, capa), 15)
        # a legenda da última palavra (que some 0,3 s depois dela) termina antes do cartão
        self.assertLess(self.palavras[-1]["fim"] + 0.3, inicio)
        self.assertIn("**Capa:**", (pasta / "revisao.md").read_text(encoding="utf-8"))

    def test_1c_pergunta_escrita_no_comeco(self):
        pasta = config.PRODUCAO / VID
        self.assertTrue(util.buscar(VID)["gancho_na_tela"])
        self.assertIn("Escrito na tela na cena 1", (pasta / "revisao.md").read_text(encoding="utf-8"))
        gancho = Image.open(pasta / "gancho.png")
        dados = gancho.tobytes()  # RGBA
        letras = [(i // 4) for i in range(0, len(dados), 4)
                  if dados[i + 3] == 255 and min(dados[i], dados[i + 1], dados[i + 2]) > 235]
        self.assertGreater(len(letras), 500)
        amostra = letras[::max(len(letras) // 400, 1)]

        def brilho(quadro):  # mediana do brilho do quadro nos pixels das letras brancas do gancho
            px = quadro.load()
            valores = sorted(min(px[k % 540, k // 540]) for k in amostra)
            return valores[len(valores) // 2]

        roteiro = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))
        n1 = len(roteiro["cenas"][0]["narracao"].split())
        cena2 = self.palavras[n1]["inicio"]
        # do primeiro quadro até o fim da cena 1, a pergunta está escrita na tela; depois, some
        self.assertGreater(brilho(_quadro(self.resultado["video"], 40, pasta / "q_g0.png")), 200)
        self.assertGreater(brilho(_quadro(self.resultado["video"], (cena2 - 0.3) * 1000, pasta / "q_g1.png")), 200)
        self.assertLess(brilho(_quadro(self.resultado["video"], (cena2 + 0.4) * 1000, pasta / "q_g2.png")), 150)
        # a legenda começa na cena 2: a pergunta da cena 1 não aparece duas vezes
        ass = (pasta / "legendas.ass").read_text(encoding="utf-8")
        h, m, s = re.search(r"Dialogue: 0,([^,]+),", ass).group(1).split(":")
        self.assertAlmostEqual(int(h) * 3600 + int(m) * 60 + float(s), cena2, delta=0.06)

    def test_2_nao_publica_sem_aprovacao(self):
        falso = self._falso({})
        with self.assertRaises(util.ErroAPI):
            publicacao.publicar(VID, self.cfg)
        self.assertEqual(falso.chamadas, [])

    def test_3_aprovar_e_agendar(self):
        final = config.PRODUCAO / VID / "final.mp4"
        original = final.read_bytes()
        final.write_bytes(original + b"x")  # arquivo diferente do produzido: não aprova
        with self.assertRaises(util.ErroAPI):
            publicacao.aprovar(VID)
        final.write_bytes(original)
        publicacao.aprovar(VID, "ok")
        with self.assertRaises(util.ErroAPI):  # aprovar de novo não pode
            publicacao.aprovar(VID)
        falso = self._falso({"/upload": {"success": True, "job_id": "job-123", "scheduled_date": "x"}})
        reg = publicacao.publicar(VID, self.cfg, agendar="auto")
        self.assertEqual(len(falso.chamadas), 1)
        metodo, url, kw = falso.chamadas[0]
        self.assertEqual((metodo, kw["tentativas"]), ("POST", 1))  # nunca repete um envio
        campos = dict(kw["data"])
        self.assertEqual(campos["is_ai_generated"], "true")
        self.assertEqual(campos["user"], "perfil-teste")
        self.assertEqual(campos["timezone"], "America/Sao_Paulo")
        self.assertIn("Fontes:", campos["youtube_description"])
        self.assertEqual(sorted(v for k, v in kw["data"] if k == "platform[]"), ["instagram", "tiktok", "youtube"])
        self.assertEqual(reg["status"], "agendado")
        self.assertEqual(reg["publicacao"]["job_id"], "job-123")

    def test_4_status_e_metricas(self):
        publicado = (util.agora() - timedelta(hours=50)).isoformat(timespec="seconds")
        status = {"status": "completed", "job_id": "job-123", "results": [
            {"platform": p, "success": True, "platform_post_id": f"{p}-id", "post_url": f"https://x/{p}",
             "upload_timestamp": publicado} for p in ("youtube", "tiktok", "instagram")]}

        def analytics(kw):
            p = kw["params"]["platform"]
            return {"success": True, "platforms": {p: {"post_metrics": {"views": 1000, "likes": 50, "comments": 4,
                                                                         "shares": 6}}}}
        retencao = {"column_headers": [{"name": "video"}, {"name": "views"}, {"name": "averageViewPercentage"}],
                    "rows": [["youtube-id", 1100, 77.0], ["video-de-outro-canal", 5, 10.0]]}
        falso = self._falso({"/uploadposts/status": status, "/uploadposts/post-analytics": analytics,
                             "/youtube/analytics/query": retencao})
        n, falhas = metricas.coletar(self.cfg)
        self.assertEqual((n, falhas), (4, []))  # 3 redes + a retenção do YouTube
        reg = util.buscar(VID)
        self.assertEqual(reg["status"], "publicado")
        self.assertEqual(reg["publicacao"]["resultados"]["youtube"]["platform_post_id"], "youtube-id")
        consultas = [kw["params"] for _, url, kw in falso.chamadas if "post-analytics" in url]
        self.assertEqual({c["user"] for c in consultas}, {"perfil-teste"})  # posts agendados: busca pelo id do post
        self.assertEqual(metricas.registrar_youtube([{"video": "youtube-id", "views": 1200,
                                                       "average_view_percentage": 81.5}]), 1)
        linhas = metricas.ler()
        self.assertEqual(len(linhas), 5)
        # recurso ainda não liberado no Upload-Post: segue sem erro
        self._falso({"/youtube/analytics/query": util.ErroAPI("GET x respondeu HTTP 503: youtube_analytics_disabled")})
        n, obs = metricas.retencao_youtube(self.cfg)
        self.assertEqual(n, 0)
        self.assertIn("indisponível", obs)
        self.assertTrue(all(float(l["horas_desde_publicacao"]) >= 49 for l in linhas))

    def test_5_aprendizado(self):
        # mais 8 vídeos fictícios: os de gancho "pergunta" vão bem, os de "numero" vão mal
        base = util.agora() - timedelta(days=4)
        linhas = []
        for i in range(8):
            vid = f"ficticio-{i}"
            gancho = "pergunta" if i % 2 == 0 else "numero"
            util.salvar({"id": vid, "status": "publicado", "publicado_em": base.isoformat(timespec="seconds"),
                         "nicho": "misterios", "formato": "lista", "tipo_gancho": gancho, "duracao_seg": 45,
                         "idioma": "pt-BR", "musica": "a.mp3"})
            for horas, fator in ((30, 0.5), (52, 1), (90, 3)):
                linhas.append({"video_id": vid, "plataforma": "tiktok", "coletado_em": f"2026-12-0{horas // 30}",
                               "horas_desde_publicacao": horas, "views": (20000 if gancho == "pergunta" else 800) * fator,
                               "likes": 10, "fonte": "upload-post"})
        metricas.anexar(linhas)
        leituras = aprendizado.leituras_comparaveis(metricas.ler(), 48)
        self.assertEqual(float(leituras[("ficticio-0", "tiktok")]["horas_desde_publicacao"]), 52)  # a primeira após 48 h
        self.assertEqual(leituras[(VID, "youtube")]["fonte"], "windsor")
        texto = aprendizado.relatorio(self.cfg, 48).read_text(encoding="utf-8")
        self.assertIn("Fazer mais: tipo de gancho = pergunta", texto)
        self.assertIn("Evitar: tipo de gancho = numero", texto)
        self.assertIn("retenção 82%", texto)


class TestHorarios(unittest.TestCase):
    def setUp(self):
        _limpar_dados()

    def test_proximo_horario_livre(self):
        cfg = config.carregar()
        depois = datetime(2026, 12, 3, 14, 0, tzinfo=timezone.utc)  # 11:00 em São Paulo
        self.assertEqual(publicacao.proximo_horario(cfg, depois), "2026-12-03T12:00:00")
        util.salvar({"id": "x", "status": "agendado", "agendado_para": "2026-12-03T12:00:00"})
        self.assertEqual(publicacao.proximo_horario(cfg, depois), "2026-12-03T19:00:00")
        tarde = datetime(2026, 12, 3, 21, 50, tzinfo=timezone.utc)  # 18:50, menos de 20 min antes das 19:00
        self.assertEqual(publicacao.proximo_horario(cfg, tarde), "2026-12-04T12:00:00")


if __name__ == "__main__":
    unittest.main()
