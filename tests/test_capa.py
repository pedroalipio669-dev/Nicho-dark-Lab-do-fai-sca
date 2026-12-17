"""Capa: destaque, quebra de linhas, desenho e validação do campo "capa" do roteiro."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageFont

from studio import capa, config, roteiro as rot
from tests import sintetico

CFG_VIDEO = {"largura": 540, "altura": 960, "cor_legenda": "#FFFFFF", "cor_destaque": "#FFD400",
             "legenda_maiusculas": True}


def _pixels(img):
    """(r, g, b) de cada pixel de uma imagem RGB (sem getdata, que some no Pillow 14)."""
    dados = img.tobytes()
    return zip(dados[0::3], dados[1::3], dados[2::3])


def _destacadas(texto):
    return [p for p, d in capa.partes(texto) if d]


class TestTexto(unittest.TestCase):
    def test_destaque_marcado(self):
        self.assertEqual(_destacadas("Por que o Brasil tem *4 fusos* horários?"), ["4", "fusos"])
        self.assertEqual(_destacadas("*Tudo* em destaque e *aqui*"), ["Tudo", "aqui"])
        self.assertEqual([p for p, _ in capa.partes("Por que o Brasil tem *4 fusos* horários?")],
                         ["Por", "que", "o", "Brasil", "tem", "4", "fusos", "horários?"])

    def test_destaque_automatico(self):
        self.assertEqual(_destacadas("Por que o Brasil tem 4 fusos horários?"), ["4", "fusos"])
        self.assertEqual(_destacadas("E se o mundo morasse no Brasil?"), ["Brasil?"])  # "no" é curta
        self.assertEqual(_destacadas("O país mais isolado do planeta inteiro"), ["planeta", "inteiro"])
        self.assertEqual(_destacadas("Brasil"), ["Brasil"])
        self.assertEqual(capa.partes(""), [])

    def test_pontuacao_colada_no_destaque(self):
        # "*economiza*?": a interrogação fica junto da palavra (e não sozinha numa linha)
        self.assertEqual(capa.partes("Banguela na serra *economiza*?"),
                         [("Banguela", False), ("na", False), ("serra", False), ("economiza?", True)])
        self.assertEqual(capa.partes("Por que *4 fusos*, afinal?")[3:], [("fusos,", True), ("afinal?", False)])
        self.assertEqual(capa.partes("*Sim* ?"), [("Sim", True), ("?", False)])  # com espaço, fica como escrito
        self.assertEqual(capa.partes("o*Brasil*"), [("o", False), ("Brasil", True)])

    def test_texto_da_capa(self):
        self.assertEqual(capa.texto({"titulo": " Título "}), "Título")
        self.assertEqual(capa.texto({"titulo": "Título", "capa": {"texto": "Curto"}}), "Curto")
        self.assertEqual(capa.texto({"titulo": "Título", "capa": {"cena": 2}}), "Título")

    def test_quebra_equilibrada(self):
        fonte = ImageFont.truetype(str(capa.FONTE), 60)
        palavras = capa.partes("E SE TODA A POPULAÇÃO DO MUNDO MORASSE NO BRASIL?")
        linhas = capa.quebrar(palavras, fonte, 450)
        self.assertEqual([p for linha in linhas for p, _ in linha], [p for p, _ in palavras])  # nada se perde
        larguras = [fonte.getlength(" ".join(p for p, _ in linha)) for linha in linhas]
        self.assertTrue(all(lw <= 450 for lw in larguras))
        self.assertGreater(min(larguras), max(larguras) * 0.5)  # sem palavra sozinha e curta numa linha
        self.assertIsNone(capa.quebrar(capa.partes("ANTICONSTITUCIONALISSIMAMENTE"), fonte, 200))

    def test_quebra_sem_artigo_solto_e_destaque_junto(self):
        fonte = ImageFont.truetype(str(capa.FONTE), 120)
        linhas = capa.quebrar(capa.partes("POR QUE O BRASIL TEM 4 FUSOS HORÁRIOS?"), fonte, 896)
        texto = [" ".join(p for p, _ in linha) for linha in linhas]
        self.assertEqual(texto, ["POR QUE", "O BRASIL", "TEM 4 FUSOS", "HORÁRIOS?"])
        self.assertEqual(capa.penalidade(linhas), 0)
        ruim = [[("POR", False), ("QUE", False), ("O", False)], [("TEM", False), ("4", True)], [("FUSOS", True)]]
        self.assertEqual(capa.penalidade(ruim), capa.CURTA + capa.SEPARA)


class TestDesenho(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pasta = Path(tempfile.mkdtemp(prefix="capa-"))
        cls.fundo = cls.pasta / "fundo.png"
        sintetico.imagem(cls.fundo, (40, 90, 60), "fundo", tamanho=(1024, 1024))  # quadrada: recorta para 9:16

    def _amarelos_e_brancos(self, img, faixa):
        """Pixels amarelos e brancos (texto) dentro da faixa vertical (y0, y1)."""
        amarelos = brancos = 0
        for r, g, b in _pixels(img.crop((0, faixa[0], img.width, faixa[1]))):
            if r > 230 and g > 190 and b < 60:
                amarelos += 1
            elif r > 235 and g > 235 and b > 235:
                brancos += 1
        return amarelos, brancos

    def test_capa_no_tamanho_do_video_com_texto_no_meio(self):
        destino = capa.desenhar(self.fundo, "Por que o Brasil tem 4 fusos horários?", CFG_VIDEO,
                                self.pasta / "capa.png")
        img = Image.open(destino).convert("RGB")
        self.assertEqual(img.size, (540, 960))
        # o texto fica no quadrado do meio, que aparece nas grades de perfil (recorte 1:1)
        quadrado = (960 - 540) // 2, (960 + 540) // 2
        amarelos, brancos = self._amarelos_e_brancos(img, quadrado)
        self.assertGreater(amarelos, 1500)  # "4 FUSOS" em amarelo
        self.assertGreater(brancos, 3000)
        fora = self._amarelos_e_brancos(img, (0, quadrado[0])), self._amarelos_e_brancos(img, (quadrado[1], 960))
        self.assertEqual(sum(a + b for a, b in fora), 0)

    def test_titulo_comprido_cabe(self):
        titulo = "Qual é a cidade mais distante do mar em todo o território brasileiro e por que ela cresceu?"
        destino = capa.desenhar(self.fundo, titulo, CFG_VIDEO, self.pasta / "longa.png")
        img = Image.open(destino).convert("RGB")
        amarelos, brancos = self._amarelos_e_brancos(img, (0, 960))
        self.assertGreater(amarelos + brancos, 2000)
        # nenhuma letra encosta nas bordas
        bordas = [img.crop((0, 0, 8, 960)), img.crop((532, 0, 540, 960))]
        self.assertTrue(all(max(max(px) for px in _pixels(b)) < 200 for b in bordas))

    def test_capa_com_mascote_e_letra_do_canal(self):
        v = dict(CFG_VIDEO, fonte_titulo="LuckiestGuy-Regular.ttf", cor_contorno="#1E1B2E", sombra_titulo="dura",
                 mascote={"altura": 0.4473, "lado": "direita", "margem": -0.0676, "base": 1.0707})
        pose = self.pasta / "pose.png"
        figura = Image.new("RGBA", (100, 200), (0, 0, 0, 0))
        figura.paste((255, 0, 255, 255), (10, 10, 90, 190))
        figura.save(pose)
        destino = capa.desenhar(self.fundo, "Banguela na serra *economiza*?", v, self.pasta / "mascote.png",
                                mascote=pose)
        img = Image.open(destino).convert("RGB")
        # o mascote fica no mesmo lugar do vídeo: à direita, com o corpo saindo pela borda de baixo
        self.assertEqual(img.getpixel((469, 840)), (255, 0, 255))
        self.assertNotEqual(img.getpixel((370, 840)), (255, 0, 255))  # a borda transparente da pose
        # o texto sobe para não cobrir o mascote (o desenho dele começa em y 620) e fica no recorte quadrado
        amarelos, brancos = self._amarelos_e_brancos(img, (0, 960))
        self.assertGreater(amarelos, 800)  # "ECONOMIZA?"
        self.assertGreater(brancos, 1500)
        self.assertEqual(sum(self._amarelos_e_brancos(img, (612, 960))), 0)
        self.assertEqual(sum(self._amarelos_e_brancos(img, (0, 205))), 0)
        # a letra do canal, com o contorno e a sombra dura na cor do canal
        self.assertEqual(capa.fonte_titulo(v), config.ASSETS / "fontes" / "LuckiestGuy-Regular.ttf")
        self.assertTrue(capa.fonte_titulo(v).exists())
        self.assertGreater(sum(1 for px in _pixels(img) if px == (30, 27, 46)), 2000)


class TestGancho(unittest.TestCase):
    TEXTO = "Por que o Brasil tem 4 fusos horários?"

    def test_pergunta_acima_do_meio_com_fundo_transparente(self):
        pasta = Path(tempfile.mkdtemp(prefix="gancho-"))
        img = Image.open(capa.desenhar_gancho(self.TEXTO, CFG_VIDEO, pasta / "gancho.png"))
        self.assertEqual((img.mode, img.size), ("RGBA", (540, 960)))
        alfa = img.getchannel("A")
        self.assertEqual(alfa.getpixel((0, 0)), 0)  # fora do texto, a cena aparece inteira
        self.assertEqual(alfa.crop((0, round(960 * 0.6), 540, 960)).getbbox(), None)  # nada na parte de baixo
        x0, y0, x1, y1 = capa.area_do_gancho(self.TEXTO, CFG_VIDEO)
        self.assertLess((y0 + y1) / 2, 960 * 0.45)  # acima do meio
        self.assertGreater(y0, 960 * 0.15)
        self.assertGreater(x0, 540 * 0.05)  # longe das bordas e dos botões das redes, à direita
        self.assertLess(x1, 540 * 0.95)
        # as cores da capa: "4 FUSOS" em amarelo e o resto em branco
        fundo = Image.new("RGBA", img.size, (0, 0, 0, 255))
        amarelos = brancos = 0
        for r, g, b in _pixels(Image.alpha_composite(fundo, img).convert("RGB")):
            if r > 230 and g > 190 and b < 60:
                amarelos += 1
            elif r > 235 and g > 235 and b > 235:
                brancos += 1
        self.assertGreater(amarelos, 800)
        self.assertGreater(brancos, 2000)

    def test_sem_texto(self):
        with self.assertRaises(ValueError):
            capa.desenhar_gancho("  ", CFG_VIDEO, Path(tempfile.mkdtemp()) / "g.png")


class TestValidacao(unittest.TestCase):
    def setUp(self):
        self.cfg = copy.deepcopy(config.carregar())
        self.roteiro = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))

    def _validar(self, capa_campo):
        r = dict(self.roteiro, capa=capa_campo)
        return rot.validar(r, self.cfg)

    def test_campo_capa(self):
        erros, _ = self._validar({"texto": "Ilhas *a 4 km* e 21 horas", "cena": 2})
        self.assertEqual(erros, [])
        for ruim in ({"cena": 0}, {"cena": 99}, {"cena": "2"}, {"cena": True}, {"texto": " * "},
                     {"texto": "*4 fusos horários"}, "texto solto"):
            erros, _ = self._validar(ruim)
            self.assertTrue(erros, ruim)

    def test_aviso_de_texto_comprido(self):
        _, avisos = self._validar({"texto": "x" * 60})
        self.assertTrue(any("capa" in a for a in avisos))
        _, avisos = self._validar({"texto": "Curto e bom"})
        self.assertFalse(any("capa" in a for a in avisos))
        self.cfg["video"]["capa_seg"] = 0  # sem cartão de capa, não avisa
        _, avisos = self._validar({"texto": "x" * 60})
        self.assertFalse(any("capa" in a for a in avisos))


if __name__ == "__main__":
    unittest.main()
