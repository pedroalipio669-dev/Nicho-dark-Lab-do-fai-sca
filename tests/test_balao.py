"""Legenda em balão de fala e a camada do canal (faixa escura, balões e mascote animado)."""
import copy
import json
import shutil
import subprocess
import unittest

from PIL import Image

from studio import balao, camada, config, producao, roteiro as rot, util
from tests import sintetico

TEM_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")

# o design do Lab do Faísca, num vídeo de 1080x1920
CFG_VIDEO = {
    "largura": 1080, "altura": 1920, "fps": 30, "legenda_estilo": "balao", "faixa_escura": 0.42,
    "balao": {"fonte": "Fredoka-Variable.ttf", "tamanho": 42, "tamanho_min": 30, "largura_max": 578,
              "borda": 612, "base": 1440, "ponta": [735, 1515], "cor_texto": "#1E1B2E", "destaque": "laranja"},
}
VERMELHO = (0xFD, 0x53, 0x32)


def _textos(grupos):
    return [" ".join(w["palavra"] for w in g) for g in grupos]


def _pixels(img):
    dados = img.convert("RGB").tobytes()
    return zip(dados[0::3], dados[1::3], dados[2::3])


def _tem_cor(img, cor, tolerancia=12):
    dados = img.convert("RGB").tobytes()
    return any(all(abs(a - b) <= tolerancia for a, b in zip(dados[i:i + 3], cor)) for i in range(0, len(dados), 3))


class TestTrechos(unittest.TestCase):
    def test_frases_curtas_e_longas(self):
        palavras = sintetico.tempos("Não: gasta mais! Engatado, o carro com injeção corta a gasolina na descida. "
                                    "E ainda é multa.")
        textos = _textos(balao.agrupar(palavras))
        # "Não:" é curto demais para um balão só: vai junto com a frase seguinte
        self.assertEqual(textos[0], "Não: gasta mais!")
        # a frase de 58 letras vira dois balões do mesmo tamanho, cortados entre palavras
        self.assertEqual(textos[1:3], ["Engatado, o carro com injeção", "corta a gasolina na descida."])
        self.assertEqual(textos[3], "E ainda é multa.")
        self.assertTrue(all(len(t) <= balao.LIMITE for t in textos))

    def test_pausa_longa_corta(self):
        palavras = sintetico.tempos("uma frase sem pontuação nenhuma continua aqui")
        for w in palavras[4:]:
            w["inicio"] += 1.0
            w["fim"] += 1.0
        self.assertEqual(_textos(balao.agrupar(palavras)), ["uma frase sem pontuação", "nenhuma continua aqui"])

    def test_reticencias_e_destaques(self):
        roteiro = {"cenas": [{"narracao": "x", "destaques": {"gasta mais": "vermelho", "injeção": "azul"}},
                             {"narracao": "y", "destaques": ["Gasolina"]}]}
        palavras = sintetico.tempos("Não: gasta mais! Engatado, o carro com injeção corta a gasolina na descida.")
        trechos = balao.trechos(palavras, CFG_VIDEO, balao.destaques(roteiro))
        primeiro = [p for linha in trechos[0]["linhas"] for p in linha]
        self.assertEqual(primeiro, [("Não:", None), ("gasta", "#FD5332"), ("mais!", "#FD5332")])
        segundo = [p for linha in trechos[1]["linhas"] for p in linha]
        terceiro = [p for linha in trechos[2]["linhas"] for p in linha]
        # a frase cortada no meio ganha reticências no fim de um balão e no começo do outro
        self.assertEqual(segundo[-1], ("injeção...", "#2C98ED"))
        self.assertEqual(terceiro[0], ("...corta", None))
        # destaque sem cor: a cor padrão do canal (laranja), sem diferença de maiúsculas
        self.assertIn(("gasolina", "#F08400"), terceiro)
        self.assertEqual((trechos[0]["inicio"], trechos[-1]["fim"]), (palavras[0]["inicio"], palavras[-1]["fim"]))

    def test_linhas(self):
        curta = [("Economiza", None), ("mesmo?", "#7A5AFD")]
        self.assertEqual(len(balao.linhas(curta, CFG_VIDEO)), 1)
        longa = [(p, None) for p in "o certo é descer engatado na mesma marcha da subida".split()]
        duas = balao.linhas(longa, CFG_VIDEO)
        self.assertEqual(len(duas), 2)
        self.assertNotIn(duas[0][-1][0], balao.CURTAS)  # a linha de cima não termina em "a", "na", "de"...

    def test_janelas(self):
        trechos = [{"inicio": 0.0, "fim": 1.0}, {"inicio": 1.3, "fim": 2.0}, {"inicio": 3.5, "fim": 4.0}]
        (e1, s1, emenda1, pula1), (e2, s2, emenda2, pula2), (e3, s3, emenda3, pula3) = balao.janelas(trechos, 4.1)
        self.assertEqual((e1, emenda1, pula1), (0.0, True, False))  # no primeiro quadro, sem pulinho
        self.assertAlmostEqual(s1, 1.26)  # fica até o seguinte entrar (pausa curta)
        self.assertAlmostEqual(s2, 2.3)  # pausa longa: sai 0,3 s depois da última palavra
        self.assertFalse(pula2)  # emendou no anterior
        self.assertTrue(pula3)  # entra depois de um momento sem balão
        self.assertAlmostEqual(s3, 4.1)  # nunca passa do fim das cenas (o cartão da capa)

    def test_cores(self):
        self.assertEqual(balao.cor("vermelho", CFG_VIDEO), "#FD5332")
        self.assertEqual(balao.cor(None, CFG_VIDEO), "#F08400")
        self.assertEqual(balao.cor("#123456", CFG_VIDEO), "#123456")
        self.assertTrue(balao.cor_valida("verde", CFG_VIDEO))
        self.assertFalse(balao.cor_valida("rosa", CFG_VIDEO))


class TestDesenho(unittest.TestCase):
    def test_balao_do_kit(self):
        linhas = [[("Você", None), ("desce", None), ("a", None), ("serra", None)],
                  [("na", None), ("banguela...", "#FD5332")]]
        img, (x, y), ponta = balao.desenhar(linhas, CFG_VIDEO, "direita")
        self.assertEqual(ponta, (735, 1515))
        branco = img.getchannel("A").point(lambda a: 255 if a > 250 else 0)
        # o balão termina na borda do kit (x 612, base 1440), com o rabinho indo até a ponta
        alfa = img.getchannel("A")
        self.assertEqual(img.convert("RGB").getpixel((600 - x, 1420 - y)), (255, 255, 255))
        self.assertGreater(alfa.getpixel((730 - x, 1512 - y)), 0)
        self.assertEqual(alfa.getpixel((700 - x, 1300 - y)), 0)  # acima do rabinho, fora do balão: transparente
        self.assertIsNotNone(branco.getbbox())
        self.assertTrue(_tem_cor(img, VERMELHO))

    def test_espelhado_com_o_mascote_a_esquerda(self):
        linhas = [[("Oi", None), ("gente!", None)]]
        img, (x, y), ponta = balao.desenhar(linhas, CFG_VIDEO, "esquerda")
        self.assertEqual(ponta, (1080 - 735, 1515))
        self.assertEqual(img.convert("RGB").getpixel((1080 - 600 - x, 1420 - y)), (255, 255, 255))
        self.assertGreater(img.getchannel("A").getpixel((1080 - 730 - x, 1512 - y)), 0)


def _pose(cor, tamanho=(100, 200), borda=10):
    img = Image.new("RGBA", tamanho, (0, 0, 0, 0))
    img.paste(cor + (255,), (borda, borda, tamanho[0] - borda, tamanho[1] - borda))
    return img


class TestPoses(unittest.TestCase):
    KIT = ["apontando", "explicando", "surpreso", "joinha", "pensando", "acenando", "nervoso", "olhala"]

    def test_escolha_do_kit(self):
        cenas = [{"narracao": "Você desce a serra na banguela?"}, {"narracao": "Não: gasta mais!"},
                 {"narracao": "Engatado, corta a gasolina."}, {"narracao": "E ainda é multa."},
                 {"narracao": "Já desceu assim?"}, {"narracao": "Comenta aí.", "pose": ["joinha", "olhala"]},
                 {"narracao": "Agora você sabe."}]
        self.assertEqual(camada.poses_das_cenas(cenas, self.KIT),
                         [["apontando"], ["surpreso"], ["explicando"], ["apontando"], ["pensando"],
                          ["joinha", "olhala"], ["acenando"]])

    def test_outras_poses_em_rodizio(self):
        cenas = [{"narracao": "a"}, {"narracao": "b"}, {"narracao": "c", "pose": "b"}]
        self.assertEqual(camada.poses_das_cenas(cenas, ["a", "b"]), [["a"], ["b"], ["b"]])
        self.assertEqual(camada.poses_das_cenas(cenas, []), [[], [], []])

    def test_linha_do_tempo(self):
        linha = camada.linha_do_tempo([["a", "b"], ["b"], ["c"]], [(0, 4), (4, 6), (6, 9)])
        # a cena 1 se divide em duas; a pose "b" seguida vira um trecho só (sem pulinho no meio)
        self.assertEqual(linha, [(0, 2, "a"), (2, 6, "b"), (6, 9, "c")])
        # com o gancho na tela até 4,5 s, o mascote só entra quando ele sai
        linha = camada.linha_do_tempo([["a", "b"], ["b"], ["c"]], [(0, 4), (4, 6), (6, 9)], desde=4.5)
        self.assertEqual(linha, [(4.5, 6, "b"), (6, 9, "c")])


class TestCamada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pasta = config.DADOS.parent / "camada"
        pasta.mkdir(parents=True, exist_ok=True)
        cls.poses = {}
        for nome, cor in (("a", (255, 0, 255)), ("b", (0, 255, 255))):
            arq = pasta / f"{nome}.png"
            _pose(cor).save(arq)
            cls.poses[nome] = arq
        cls.v = copy.deepcopy(CFG_VIDEO)
        cls.v.update(largura=540, altura=960, fps=10)
        cls.v["mascote"] = {"altura": 0.24, "lado": "direita", "base": 1.0, "margem": 0.0}
        img, pos, ponta = balao.desenhar([[("Oi", None)]], cls.v, "direita")
        cls.camada = camada.Camada(cls.v, 3.0, cls.poses, [(0.0, 1.0, "a"), (1.0, 2.5, "b")],
                                   [(img, pos, ponta, 0.5, 1.5, False, True)], esconder=(2.5, 3.0))
        cls.quadros = list(cls.camada.quadros())

    def _quadro(self, i):
        return Image.frombytes("RGBA", (self.camada.w, self.camada.altura), self.quadros[i])

    def test_tamanho_e_capa(self):
        self.assertEqual(len(self.quadros), 30)
        self.assertEqual(self.camada.y0 % 2, 0)
        # no cartão da capa, a camada some
        self.assertIsNone(self._quadro(26).getbbox())

    def test_faixa_escura(self):
        q = self._quadro(0)
        self.assertAlmostEqual(q.getpixel((10, self.camada.altura - 1))[3], round(255 * 0.42), delta=2)
        y_inicio = round(960 * 1500 / 1920) - self.camada.y0
        self.assertEqual(q.getpixel((10, y_inicio - 2))[3], 0)

    def test_mascote_e_troca_de_pose(self):
        # a pose de 100x200 fica com 230,4 px de altura, de pé na base, encostada na borda direita
        meio = (540 - 58, 960 - 115 - self.camada.y0)
        self.assertEqual(self._quadro(3).getpixel(meio)[:3], (255, 0, 255))
        self.assertEqual(self._quadro(15).getpixel(meio)[:3], (0, 255, 255))
        # no pulinho da troca (1,1 s), a pose fica maior que no resto do tempo
        def largura(i):
            q = self._quadro(i).getchannel("A").point(lambda a: 255 if a == 255 else 0)
            caixa = q.crop((300, 0, 540, self.camada.altura - 2)).getbbox()
            return caixa[2] - caixa[0]
        self.assertGreater(largura(11), largura(18))

    def test_balao_entra_e_sai(self):
        def branco(i):
            q = self._quadro(i)
            return any(q.getpixel((x, y))[:3] == (255, 255, 255) and q.getpixel((x, y))[3] == 255
                       for x in range(0, 300, 3) for y in range(0, self.camada.altura - 120, 3))
        self.assertFalse(branco(2))   # antes de entrar
        self.assertTrue(branco(10))   # no meio
        self.assertFalse(branco(18))  # depois de sair

    def test_sem_nada_fica_vazia(self):
        v = dict(self.v, faixa_escura=0)
        self.assertTrue(camada.Camada(v, 1.0).vazia())


def _quadro_do_video(video, segundo, destino):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{segundo:.3f}", "-i", str(video),
                    "-frames:v", "1", str(destino)], check=True)
    with Image.open(destino) as img:
        return img.convert("RGB")


@unittest.skipUnless(TEM_FFMPEG, "precisa do ffmpeg")
class TestBalaoNoVideo(unittest.TestCase):
    """A produção inteira com a legenda em balão: três cenas, o mascote de uma cor só e um destaque."""
    VID = "teste-balao"

    @classmethod
    def setUpClass(cls):
        entrada = config.DADOS.parent / "entrada-balao"
        entrada.mkdir(parents=True, exist_ok=True)
        base = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))
        base["cenas"] = [c for c in base["cenas"] if c.get("mapa") is None][:3]
        base["cenas"][0]["destaques"] = {"fronteira": "vermelho"}
        arq_base = entrada / "base.json"
        arq_base.write_text(json.dumps(base, ensure_ascii=False), encoding="utf-8")
        arqs = sintetico.preparar(entrada, arq_base, cls.VID)
        arq_pose = entrada / "surpreso.png"
        _pose((255, 0, 255)).save(arq_pose)
        cls.cfg = copy.deepcopy(config.carregar())
        cls.cfg["video"].update(copy.deepcopy(CFG_VIDEO))
        cls.cfg["video"].update(largura=540, altura=960, fps=24, gancho_na_tela=False)
        # a geometria do kit do Lab do Faísca: à direita, com o corpo saindo pela borda de baixo
        cls.cfg["video"]["mascote"] = {"imagens": [str(arq_pose)], "altura": 0.4473, "lado": "direita",
                                       "margem": -0.0676, "base": 1.0707, "pose_capa": "surpreso"}
        cls.resultado = producao.produzir(arqs["roteiro"], cls.cfg, audio=str(arqs["audio"]),
                                          tempos=str(arqs["tempos"]), sem_musica=True, forcar=True)
        cls.pasta = config.PRODUCAO / cls.VID
        trechos = balao.trechos(arqs["palavras"], cls.cfg["video"], balao.destaques(base))
        entra, sai, _, _ = balao.janelas(trechos, 999)[0]
        cls.meio_balao = (entra + sai) / 2  # o primeiro balão, já parado (sem o pulinho de entrada)

    def test_registro_sem_arquivo_de_legendas(self):
        self.assertEqual(util.buscar(self.VID)["legenda_estilo"], "balao")
        self.assertFalse((self.pasta / "legendas.ass").exists())
        self.assertIn("Mascote: surpreso", (self.pasta / "revisao.md").read_text(encoding="utf-8"))

    def test_balao_com_destaque_e_mascote(self):
        q = _quadro_do_video(self.resultado["video"], self.meio_balao, self.pasta / "b1.png")
        # o balão branco termina na borda do kit (x 306 e base 720 num vídeo de 540x960)
        self.assertTrue(all(c > 225 for c in q.getpixel((298, 700))))
        vermelhos = sum(1 for r, g, b in _pixels(q.crop((0, 630, 320, 725))) if r > 170 and g < 150 and b < 130)
        self.assertGreater(vermelhos, 15)  # "fronteira" em vermelho
        self.assertTrue(all(abs(a - b) < 60 for a, b in zip(q.getpixel((469, 840)), (255, 0, 255))))

    def test_cartao_da_capa_com_o_mascote(self):
        reg = util.buscar(self.VID)
        q = _quadro_do_video(self.resultado["video"], reg["capa_ms"] / 1000, self.pasta / "b2.png")
        with Image.open(self.resultado["capa"]) as img:
            capa = img.convert("RGB")
        # o balão some no cartão, e o mascote da capa fica no mesmo lugar do vídeo
        for ponto in ((298, 700), (469, 840)):
            self.assertTrue(all(abs(a - b) <= 25 for a, b in zip(q.getpixel(ponto), capa.getpixel(ponto))), ponto)
        self.assertTrue(all(abs(a - b) < 60 for a, b in zip(capa.getpixel((469, 840)), (255, 0, 255))))


class TestValidacao(unittest.TestCase):
    def setUp(self):
        self.cfg = copy.deepcopy(config.carregar())
        self.cfg["video"]["legenda_estilo"] = "balao"
        self.cfg["video"]["mascote"] = {"imagens": ["marca/faisca/surpreso.png", "marca/faisca/pensando.png"]}
        self.r = rot.carregar(config.RAIZ / "exemplos" / "roteiro-exemplo.json")

    def test_pose(self):
        self.r["cenas"][0]["pose"] = ["pensando", "surpreso"]
        erros, _ = rot.validar(self.r, self.cfg)
        self.assertEqual(erros, [])
        self.r["cenas"][1]["pose"] = "dancando"
        erros, _ = rot.validar(self.r, self.cfg)
        self.assertTrue(any("dancando" in e and "surpreso" in e for e in erros))
        self.r["cenas"][1]["pose"] = 3
        erros, _ = rot.validar(self.r, self.cfg)
        self.assertTrue(any('"pose"' in e for e in erros))

    def test_destaques(self):
        palavra = self.r["cenas"][0]["narracao"].split()[1].strip(".,!?")
        self.r["cenas"][0]["destaques"] = {palavra: "verde"}
        erros, avisos = rot.validar(self.r, self.cfg)
        self.assertEqual(erros, [])
        self.assertFalse(any("destaque" in a for a in avisos))
        self.r["cenas"][0]["destaques"] = {palavra: "rosa", "palavra que não existe": "azul"}
        erros, avisos = rot.validar(self.r, self.cfg)
        self.assertTrue(any("rosa" in e for e in erros))
        self.assertTrue(any("palavra que não existe" in a for a in avisos))
        self.r["cenas"][0]["destaques"] = "texto solto"
        erros, _ = rot.validar(self.r, self.cfg)
        self.assertTrue(any('"destaques"' in e for e in erros))

    def test_destaques_sem_balao(self):
        self.cfg["video"]["legenda_estilo"] = "faixa"
        self.r["cenas"][0]["destaques"] = [self.r["cenas"][0]["narracao"].split()[0]]
        _, avisos = rot.validar(self.r, self.cfg)
        self.assertTrue(any("balao" in a for a in avisos))


if __name__ == "__main__":
    unittest.main()
