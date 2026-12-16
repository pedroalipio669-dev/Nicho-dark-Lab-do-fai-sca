"""Imagens pela Cloudflare Workers AI, sem rede: as chamadas são simuladas."""
import base64
import tempfile
import unittest
from pathlib import Path

from studio import imagens, util

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 32
CFG = {"provedor": "cloudflare", "conta_cloudflare": "conta123", "estilo_visual": "documentary photography"}


class Resposta:
    def __init__(self, dados, texto=""):
        self.dados, self.text = dados, texto

    def json(self):
        return self.dados


def _imagem(conteudo: bytes) -> Resposta:
    return Resposta({"result": {"image": base64.b64encode(conteudo).decode()}, "success": True})


class TestCloudflare(unittest.TestCase):
    def setUp(self):
        self._http = imagens.http
        self.chamadas = []
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self._tmp.name)

    def tearDown(self):
        imagens.http = self._http
        self._tmp.cleanup()

    def _responder(self, resposta):
        def falso(metodo, url, **kw):
            self.chamadas.append((metodo, url, kw))
            if isinstance(resposta, Exception):
                raise resposta
            return resposta
        imagens.http = falso

    def test_gera_e_salva_a_imagem(self):
        self._responder(_imagem(PNG))
        arq = imagens.gerar("A small island at dawn", CFG, self.pasta / "cena_01")
        self.assertEqual((arq.suffix, arq.read_bytes()), (".png", PNG))
        metodo, url, kw = self.chamadas[0]
        self.assertEqual(metodo, "POST")
        self.assertEqual(url, "https://api.cloudflare.com/client/v4/accounts/conta123/ai/run/"
                              "@cf/black-forest-labs/flux-1-schnell")
        self.assertTrue(kw["headers"]["Authorization"].startswith("Bearer "))
        self.assertEqual(kw["json"]["steps"], 4)
        prompt = kw["json"]["prompt"]
        self.assertTrue(prompt.startswith("A small island at dawn. documentary photography."))
        self.assertIn("central third", prompt)  # imagem quadrada: o assunto fica no centro do corte 9:16
        self.assertNotIn("9:16", prompt)

    def test_jpeg_ganha_extensao_jpg(self):
        self._responder(_imagem(JPEG))
        self.assertEqual(imagens.gerar("x", CFG, self.pasta / "cena_02").suffix, ".jpg")

    def test_modelo_e_passos_do_config(self):
        self._responder(_imagem(PNG))
        imagens.gerar("x", {**CFG, "modelo_cloudflare": "@cf/outro/modelo", "passos_cloudflare": 8},
                      self.pasta / "c")
        _, url, kw = self.chamadas[0]
        self.assertTrue(url.endswith("/ai/run/@cf/outro/modelo"))
        self.assertEqual(kw["json"]["steps"], 8)

    def test_sem_conta_avisa_antes_de_chamar(self):
        self._responder(_imagem(PNG))
        with self.assertRaisesRegex(util.ErroAPI, "conta_cloudflare"):
            imagens.gerar("x", {**CFG, "conta_cloudflare": ""}, self.pasta / "c")
        self.assertEqual(self.chamadas, [])

    def test_cota_do_dia_esgotada(self):
        self._responder(util.ErroAPI(
            'POST https://api.cloudflare.com/x respondeu HTTP 429: {"errors":[{"code":3036,'
            '"message":"You have used up your daily free allocation of 10,000 neurons."}],"success":false}'))
        with self.assertRaisesRegex(util.ErroAPI, "cota grátis do dia"):
            imagens.gerar("x", CFG, self.pasta / "c")

    def test_modelo_so_do_plano_pago(self):
        self._responder(util.ErroAPI('POST https://api.cloudflare.com/x respondeu HTTP 403: {"errors":[{"code":5035}]}'))
        with self.assertRaisesRegex(util.ErroAPI, "plano pago"):
            imagens.gerar("x", CFG, self.pasta / "c")

    def test_chave_recusada(self):
        self._responder(util.ErroAPI('POST https://api.cloudflare.com/x respondeu HTTP 401: {"errors":[{"code":10000}]}'))
        with self.assertRaisesRegex(util.ErroAPI, "CLOUDFLARE_API_TOKEN"):
            imagens.gerar("x", CFG, self.pasta / "c")

    def test_resposta_sem_imagem(self):
        self._responder(Resposta({"result": {}, "success": False}, '{"success":false}'))
        with self.assertRaisesRegex(util.ErroAPI, "não devolveu imagem"):
            imagens.gerar("x", CFG, self.pasta / "c")

    def test_outros_provedores_pedem_imagem_vertical(self):
        self.assertIn("Vertical 9:16", imagens.montar_prompt("x", {"provedor": "fal"}))
        self.assertIn("Vertical 9:16", imagens.montar_prompt("x", {}))


if __name__ == "__main__":
    unittest.main()
