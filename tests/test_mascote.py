"""O mascote do canal por cima das cenas: posição, poses em rodízio, fundo transparente e cartão da capa."""
import copy
import json
import shutil
import subprocess
import unittest

from PIL import Image

from studio import camada, config, montagem, producao, util
from tests import sintetico

TEM_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")
VID = "teste-mascote"
MAGENTA, CIANO = (255, 0, 255), (0, 255, 255)


def _pose(destino, cor, tamanho=(100, 200), borda=10):
    """Uma pose de teste: retângulo de uma cor só, com uma borda transparente em volta."""
    img = Image.new("RGBA", tamanho, (0, 0, 0, 0))
    img.paste(cor + (255,), (borda, borda, tamanho[0] - borda, tamanho[1] - borda))
    img.save(destino)
    return destino


def _cor(video, segundo, xy, destino):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{segundo:.3f}", "-i", str(video),
                    "-frames:v", "1", str(destino)], check=True)
    with Image.open(destino) as img:
        return img.convert("RGB").getpixel(xy)


def _parecida(cor, alvo, tolerancia=70):
    return all(abs(a - b) <= tolerancia for a, b in zip(cor, alvo))


class TestAvisos(unittest.TestCase):
    def test_sem_fundo_transparente(self):
        pasta = config.DADOS.parent / "mascote-avisos"
        pasta.mkdir(parents=True, exist_ok=True)
        opaca = pasta / "opaca.png"
        Image.new("RGB", (50, 80), (200, 30, 30)).save(opaca)
        transparente = _pose(pasta / "transparente.png", MAGENTA)
        self.assertEqual(montagem.avisos_do_mascote([transparente]), [])
        avisos = montagem.avisos_do_mascote([opaca, transparente])
        self.assertEqual(len(avisos), 1)
        self.assertIn("opaca.png", avisos[0])

    def test_posicao(self):
        v = {"largura": 1080, "altura": 1920, "tamanho_legenda": 88, "margem_inferior_legenda": 600,
             "mascote": {"altura": 0.24}}
        k, x, y = camada.geometria_mascote((100, 200), v)
        self.assertAlmostEqual(200 * k, 460.8)  # a proporção da pose não muda
        self.assertAlmostEqual(x, 32.4)  # à esquerda, longe dos botões das redes
        # os pés ficam acima de duas linhas de legenda (o pé da legenda fica 600 px acima da base do vídeo)
        self.assertAlmostEqual(y + 200 * k, 1920 - 600 - 229)
        v["mascote"]["lado"] = "direita"
        _, x, _ = camada.geometria_mascote((100, 200), v)
        self.assertAlmostEqual(x, 1080 - 32.4 - 100 * k)
        # como no kit do Lab do Faísca: a imagem passa da borda direita e o corpo sai pela borda de baixo
        v["mascote"].update(altura=0.4473, margem=-0.0676, base=1.0707)
        k, x, y = camada.geometria_mascote((729, 817), v)
        self.assertAlmostEqual(k, 1.0512, places=3)
        self.assertAlmostEqual(x, 386.7, places=0)
        self.assertAlmostEqual(y, 1196.8, places=0)
        v["mascote"]["lado"] = "centro"
        with self.assertRaises(util.ErroAPI):
            camada.geometria_mascote((100, 200), v)


class TestSemImagem(unittest.TestCase):
    def test_para_antes_de_gastar(self):
        cfg = copy.deepcopy(config.carregar())
        cfg["video"]["mascote"] = {"imagens": ["marca/nao-existe.png"]}
        entrada = config.DADOS.parent / "entrada-mascote-sem-imagem"
        arqs = sintetico.preparar(entrada, config.RAIZ / "exemplos" / "roteiro-geografia.json", "teste-sem-mascote")
        with self.assertRaises(util.ErroAPI) as erro:
            producao.produzir(arqs["roteiro"], cfg, audio=str(arqs["audio"]), tempos=str(arqs["tempos"]))
        self.assertIn("mascote", str(erro.exception))
        self.assertIsNone(util.buscar("teste-sem-mascote"))


@unittest.skipUnless(TEM_FFMPEG, "precisa do ffmpeg")
class TestMascoteNoVideo(unittest.TestCase):
    """Um vídeo curto, de três cenas sem mapa, com duas poses de cores diferentes."""

    @classmethod
    def setUpClass(cls):
        entrada = config.DADOS.parent / "entrada-mascote"
        entrada.mkdir(parents=True, exist_ok=True)
        base = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))
        base["cenas"] = [c for c in base["cenas"] if c.get("mapa") is None][:3]
        arq_base = entrada / "base.json"
        arq_base.write_text(json.dumps(base, ensure_ascii=False), encoding="utf-8")
        arqs = sintetico.preparar(entrada, arq_base, VID)
        cls.palavras = arqs["palavras"]
        cls.n_cena = [len(c["narracao"].split()) for c in base["cenas"]]
        cls.cfg = copy.deepcopy(config.carregar())
        cls.cfg["video"].update(largura=540, altura=960, fps=24, tamanho_legenda=44, margem_inferior_legenda=300,
                                gancho_na_tela=False)
        cls.cfg["video"]["mascote"] = {"imagens": [str(_pose(entrada / "pose_a.png", MAGENTA)),
                                                   str(_pose(entrada / "pose_b.png", CIANO))],
                                       "altura": 0.24, "lado": "esquerda", "balanco": True}
        cls.resultado = producao.produzir(arqs["roteiro"], cls.cfg, audio=str(arqs["audio"]),
                                          tempos=str(arqs["tempos"]), sem_musica=True, forcar=True)
        cls.pasta = config.PRODUCAO / VID
        # a pose de 100x200 vira 115x230; o retângulo colorido vai de 12 a 103 na largura e de 12 a 219 na altura
        cls.x, cls.y = 16, 960 - 300 - 114 - 230

    def _inicio(self, cena):
        """Quando a narração chega à primeira palavra da cena (0 = a primeira)."""
        return self.palavras[sum(self.n_cena[:cena])]["inicio"] if cena else 0.0

    def test_registro_e_aviso(self):
        reg = util.buscar(VID)
        self.assertTrue(reg["mascote"])
        self.assertFalse(any("mascote" in a for a in self.resultado["avisos"]))

    def test_uma_pose_por_cena(self):
        meio1 = self._inicio(1) / 2
        meio2 = (self._inicio(1) + self._inicio(2)) / 2
        centro = (self.x + 57, self.y + 115)
        self.assertTrue(_parecida(_cor(self.resultado["video"], meio1, centro, self.pasta / "m1.png"), MAGENTA))
        self.assertTrue(_parecida(_cor(self.resultado["video"], meio2, centro, self.pasta / "m2.png"), CIANO))
        # a borda transparente da pose deixa ver a cena; longe dele, a cena também não muda
        canto = (self.x + 3, self.y + 115)
        self.assertFalse(_parecida(_cor(self.resultado["video"], meio1, canto, self.pasta / "m3.png"), MAGENTA))
        self.assertFalse(_parecida(_cor(self.resultado["video"], meio1, (400, self.y + 115), self.pasta / "m4.png"),
                                   MAGENTA))

    def test_some_no_cartao_da_capa(self):
        reg = util.buscar(VID)
        centro = (self.x + 57, self.y + 115)
        cor = _cor(self.resultado["video"], reg["capa_ms"] / 1000, centro, self.pasta / "m5.png")
        with Image.open(self.resultado["capa"]) as img:
            capa = img.convert("RGB").getpixel(centro)
        self.assertTrue(_parecida(cor, capa, 25))
        self.assertFalse(_parecida(cor, MAGENTA) or _parecida(cor, CIANO))
