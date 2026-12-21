"""Modo animação: o design do Lab do Faísca desenhado em código (studio/animacao.py e studio/efeitos.py)."""
import copy
import json
import shutil
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from studio import animacao, config, efeitos, producao, roteiro as rot, util
from studio.util import ErroAPI
from tests import sintetico

EXEMPLO = config.RAIZ / "exemplos" / "roteiro-animacao.json"
TEM_FFMPEG = shutil.which("ffmpeg") is not None


def _tem_svg() -> bool:
    try:
        animacao._comando_svg()
        return True
    except ErroAPI:
        return False


TEM_SVG = TEM_FFMPEG and _tem_svg()

MODULO = '''
BOLA = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
ImageDraw.Draw(BOLA).ellipse([10, 10, 190, 190], fill=rgb(LARANJA) + (255,), outline=OUTC + (255,), width=8)
FUNDO = tela_svg('<rect width="1080" height="1920" fill="#BFEAFF"/>')


def gancho(q, t, c):
    colar(q, BOLA, 540 + 40 * math.sin(t), 900)


def passo_1(q, t, c):
    q.alpha_composite(VEU)
    if t >= c.t("quente"):
        colar(q, BOLA, 540, 900, escala=pop(t, c.t("quente")))


def passo_2(q, t, c):
    setas(q, [((300, 900), (780, 900), 40, VERMELHO, None)])


def sons(por):
    por(blip(vol=0.05), PASSO[1].t("quente"))
'''


def roteiro_teste(**extra) -> dict:
    r = {
        "id": "teste-animacao",
        "idioma": "pt-BR",
        "nicho": "geografia",
        "formato": "pergunta-resposta",
        "tipo_gancho": "pergunta",
        "titulo": "Por que a panela fica tão quente?",
        "legenda": "O metal leva o calor do fogo rapidinho.",
        "hashtags": ["#ciencia"],
        "fontes": ["https://pt.wikipedia.org/wiki/Condu%C3%A7%C3%A3o_t%C3%A9rmica"],
        "tela": {
            "gancho": {"pilula": "VOCÊ JÁ PENSOU NISSO?", "pergunta": "ESQUENTA?", "no_final": "NO FINAL: O SEGREDO!"},
            "passos": [
                {"pilula": "CALOR", "titulo": "O CALOR", "descricao": ["O fogo *esquenta* o metal."],
                 "selo": {"texto": "QUENTE!", "quando": "quente"},
                 "rotulos": [{"texto": "metal", "quando": 0.3, "alvo": [540, 900]}]},
                {"pilula": "O CERTO", "titulo": "O CERTO", "cor": "verde",
                 "descricao": ["Use sempre um *pegador*.", "E cuidado com o cabo."]},
            ],
            "enquete": "VOCÊ JÁ SE QUEIMOU?",
            "fim": {"descricao": ["Manda pra quem *cozinha*!"]},
        },
        "cenas": [
            {"passo": 0, "narracao": "Por que a panela fica tão quente?", "pose": ["a", "b@panela"]},
            {"passo": 1, "narracao": "O metal fica quente muito rápido.", "pose": ["b", "a@quente"]},
            {"passo": 2, "narracao": "Use sempre um pegador."},
            {"passo": 2, "enquete": True, "narracao": "Você já se queimou? Comenta: sim ou não."},
            {"passo": "fim", "narracao": "Agora você sabe."},
        ],
    }
    r.update(extra)
    return r


def cfg_animacao() -> dict:
    cfg = copy.deepcopy(config.carregar())
    cfg["video"]["modo"] = "animacao"
    return cfg


def _pose(destino: Path, cor: tuple) -> Path:
    img = Image.new("RGBA", (200, 400), (0, 0, 0, 0))
    img.paste(cor + (255,), (20, 20, 180, 380))
    img.save(destino)
    return destino


class TestTempos(unittest.TestCase):
    def setUp(self):
        self.r = roteiro_teste()
        self.palavras = sintetico.tempos(rot.narracao(self.r))
        self.L = animacao.Linha(self.palavras, self.r["cenas"])

    def test_passos_e_fim(self):
        L, p = self.L, self.palavras
        self.assertEqual(L.n_passos, 2)
        self.assertEqual(L.inicio_cena[0], 0.0)  # o gancho começa no primeiro quadro
        self.assertEqual(L.S[1], p[7]["inicio"])  # "O", a primeira palavra do passo 1
        self.assertEqual(L.faixa_passo[2], (13, 25))  # as duas cenas do passo 2 (a da enquete também)
        self.assertEqual(L.S["fim"], p[25]["inicio"])
        self.assertAlmostEqual(L.END, p[-1]["fim"] + 0.35)
        self.assertEqual(L.proximo(1), L.S[2])
        self.assertEqual(L.proximo(2), L.S["fim"])

    def test_marcas_de_tempo(self):
        L, p = self.L, self.palavras
        self.assertEqual(L.achar("quente"), p[6]["inicio"])  # "quente?", a 7ª palavra
        self.assertEqual(L.achar("QUENTE?"), p[6]["inicio"])  # sem diferença de maiúscula e pontuação
        self.assertEqual(L.achar("quente", fim=True), p[6]["fim"])
        self.assertEqual(L.achar("quente#2"), p[10]["inicio"])  # a segunda vez
        self.assertAlmostEqual(L.achar("quente+0.5"), p[6]["inicio"] + 0.5)
        self.assertAlmostEqual(L.achar("quente-0,2"), p[6]["inicio"] - 0.2)
        self.assertEqual(L.achar("quente", L.faixa_passo[1]), p[10]["inicio"])  # só na fala do passo 1
        self.assertEqual(L.achar("voce"), p[17]["inicio"])
        with self.assertRaises(ErroAPI) as e:
            L.achar("frigideira")
        self.assertIn('"frigideira" não aparece', str(e.exception))
        with self.assertRaises(ErroAPI):
            L.achar("pegador", L.faixa_passo[1])  # é do passo 2

    def test_poses_com_palavra(self):
        p = self.palavras
        linha = animacao.linha_de_poses(self.r, self.L, ["a", "b"])
        # a (do começo) → b em "panela" → continua b no passo 1 (junta) → a em "quente"; depois, a escolha padrão
        self.assertEqual(linha[0], (0.0, p[3]["inicio"], "a"))
        self.assertEqual(linha[1], (p[3]["inicio"], p[10]["inicio"], "b"))
        self.assertEqual((linha[2][0], linha[2][2]), (p[10]["inicio"], "a"))
        self.assertEqual(linha[-1][1], self.L.END)
        self.assertEqual(animacao.poses_por_cena(self.r, ["a", "b"])[0], ["a", "b (em “panela”)"])
        errado = roteiro_teste()
        errado["cenas"][1]["pose"] = ["b", "a@rápido", "b@metal"]  # "metal" vem antes de "rápido"
        with self.assertRaises(ErroAPI):
            animacao.linha_de_poses(errado, animacao.Linha(self.palavras, errado["cenas"]), ["a", "b"])


class TestValidar(unittest.TestCase):
    def setUp(self):
        self.cfg = cfg_animacao()

    def test_roteiro_bom(self):
        self.assertEqual(animacao.validar(roteiro_teste(), self.cfg)[0], [])
        exemplo = json.loads(EXEMPLO.read_text(encoding="utf-8"))
        self.assertEqual(animacao.validar(exemplo, self.cfg)[0], [])

    def test_sem_tela(self):
        erros, _ = animacao.validar(roteiro_teste(tela=None), self.cfg)
        self.assertIn('"tela"', erros[0])

    def test_textos_que_nao_cabem(self):
        r = roteiro_teste()
        r["tela"]["passos"][0]["descricao"] = ["Uma linha muito comprida que não cabe de jeito nenhum no cartão branco"]
        r["tela"]["passos"][1]["descricao"] = ["Destaque *sem par"]
        r["tela"]["passos"][1]["titulo"] = "UM TÍTULO COMPRIDO DEMAIS PARA O CABEÇALHO"
        erros, _ = animacao.validar(r, self.cfg)
        texto = "\n".join(erros)
        self.assertIn("não cabe no cartão", texto)
        self.assertIn("* sem par", texto)
        self.assertIn("não cabe no cabeçalho", texto)

    def test_ordem_e_passos_das_cenas(self):
        r = roteiro_teste()
        r["cenas"][1]["passo"], r["cenas"][2]["passo"] = 2, 1
        self.assertIn("ordem", animacao.validar(r, self.cfg)[0][0])
        r = roteiro_teste()
        del r["cenas"][0]["passo"]
        self.assertIn('"passo": 0', animacao.validar(r, self.cfg)[0][0])
        r = roteiro_teste()
        r["cenas"][3]["enquete"] = False
        r["cenas"][1]["enquete"] = True
        self.assertIn("último passo", "\n".join(animacao.validar(r, self.cfg)[0]))

    def test_palavras_das_marcas(self):
        r = roteiro_teste()
        r["tela"]["passos"][0]["selo"]["quando"] = "pegador"  # é do passo 2
        r["cenas"][0]["pose"] = ["a", "b@frigideira"]
        texto = "\n".join(animacao.validar(r, self.cfg, poses={"a": None, "b": None})[0])
        self.assertIn('Passo 1, selo: A palavra "pegador" não aparece nesse trecho', texto)
        self.assertIn("Cena 1, pose b@frigideira", texto)

    def test_roteiro_sem_visual(self):
        """No modo animação, as cenas não precisam de visual (os desenhos ficam no módulo do vídeo)."""
        r = roteiro_teste()
        erros, _ = rot.validar(r, self.cfg)
        self.assertFalse([e for e in erros if "sem visual" in e])
        erros, _ = rot.validar(r, config.carregar())
        self.assertTrue([e for e in erros if "sem visual" in e])

    def test_pose_com_palavra(self):
        v = {"mascote": {"imagens": ["marca/a.png", "marca/b.png"]}}
        cenas = [{"narracao": "x", "pose": ["a", "b@x"]}, {"narracao": "y", "pose": "c@y"}]
        erros, _ = rot.validar_poses_e_destaques(cenas, v)
        self.assertEqual(len(erros), 1)
        self.assertIn("a pose c não existe", erros[0])


class TestEfeitos(unittest.TestCase):
    def test_trilha(self):
        tr = efeitos.Trilha(2.0)
        tr.por(efeitos.blip(), -0.05)  # começa antes do vídeo: entra cortado
        tr.por(efeitos.hiss(1.0), 1.5)  # passa do fim: sai cortado
        tr.por(efeitos.thump(), 5.0)  # depois do fim: nada
        self.assertEqual(len(tr.amostras), int(2.0 * efeitos.SR))
        self.assertGreater(np.abs(tr.amostras[:2000]).max(), 0)
        self.assertGreater(np.abs(tr.amostras[-2000:]).max(), 0)

    def test_sons_do_kit(self):
        efeitos.reiniciar()
        for nome, f in efeitos.EFEITOS.items():
            if nome in ("scanner", "noise_sweep", "whirr", "jet", "creak", "rumble", "water", "rain_snd", "ocean",
                        "crowd"):
                continue  # pedem a duração
            som = f()
            self.assertGreater(len(som), 100, nome)
            self.assertTrue(np.isfinite(som).all(), nome)
            self.assertLess(np.abs(som).max(), 1.0, nome)
        self.assertEqual(len(efeitos.scanner(0.5)), int(0.5 * efeitos.SR))
        self.assertEqual(len(efeitos.jet(1.0, 180, 180, 700, 700, 0.006)), int(1.0 * efeitos.SR))

    def test_igualar_voz(self):
        t = np.arange(int(2 * efeitos.SR)) / efeitos.SR
        voz = (0.05 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
        igual = efeitos.igualar_voz(voz)
        self.assertAlmostEqual(efeitos.volume_da_fala(igual), efeitos.VOZ_REFERENCIA_DB, delta=0.5)
        baixa = efeitos.igualar_voz(voz * 0.001)  # muito baixa: sobe no máximo 12 dB
        self.assertAlmostEqual(efeitos.volume_da_fala(baixa) - efeitos.volume_da_fala(voz * 0.001), 12, delta=0.5)

    @unittest.skipUnless(TEM_FFMPEG, "precisa do ffmpeg")
    def test_mixar(self):
        pasta = config.PRODUCAO / "teste-mixagem"
        pasta.mkdir(parents=True, exist_ok=True)
        n = int(3 * efeitos.SR)
        t = np.arange(n) / efeitos.SR
        voz = efeitos.igualar_voz((0.1 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 3 * t) > 0)).astype(np.float32))
        tr = efeitos.Trilha(3.0)
        tr.por(efeitos.blip(vol=0.05), 1.0)
        r = efeitos.mixar(voz, tr.amostras, pasta / "mix.wav")
        self.assertTrue((pasta / "mix.wav").exists())
        self.assertGreater(r["voz_sobre_efeitos"][0], 10)


@unittest.skipUnless(TEM_SVG, "precisa do ffmpeg com librsvg (ou do rsvg-convert)")
class TestDesenho(unittest.TestCase):
    """Um vídeo de dois passos, desenhado quadro a quadro com o módulo de teste."""

    @classmethod
    def setUpClass(cls):
        cls.pasta = config.DADOS.parent / "entrada-animacao"
        cls.pasta.mkdir(parents=True, exist_ok=True)
        cls.cfg = cfg_animacao()
        cls.cfg["video"]["mascote"] = {"imagens": [str(_pose(cls.pasta / "a.png", (255, 0, 255))),
                                                   str(_pose(cls.pasta / "b.png", (0, 200, 255)))],
                                       "altura": 0.3, "base": 1.02}
        cls.poses = producao.poses_por_nome(producao.mascote_do_canal(cls.cfg, cls.pasta))
        cls.r = roteiro_teste()
        cls.arq = cls.pasta / "teste-animacao.json"
        cls.arq.write_text(json.dumps(cls.r, ensure_ascii=False), encoding="utf-8")
        (cls.pasta / "teste-animacao.py").write_text(MODULO, encoding="utf-8")
        cls.palavras = sintetico.tempos(rot.narracao(cls.r))
        cls.v = animacao.Video(cls.r, cls.arq, cls.cfg, cls.palavras, config.PRODUCAO / "teste-animacao", cls.poses)
        cls.fundo = np.asarray(cls.v.fundo.convert("RGB")).astype(int)

    def _diferente(self, q, caixa, outro=None) -> float:
        """Quanto a região do quadro difere do fundo, ou de `outro` quadro (0 = igual)."""
        x0, y0, x1, y1 = caixa
        a = np.asarray(q.convert("RGB")).astype(int)[y0:y1, x0:x1]
        b = self.fundo if outro is None else np.asarray(outro.convert("RGB")).astype(int)
        return float(np.abs(a - b[y0:y1, x0:x1]).mean())

    @staticmethod
    def _branco(q, caixa) -> float:
        """A fração da região que é branca (os cartões)."""
        a = np.asarray(q.convert("RGB").crop(caixa))
        return float((a.min(axis=2) >= 250).mean())

    def test_primeiro_quadro_ja_tem_o_gancho(self):
        """A capa é o primeiro quadro: o gancho já está inteiro nele, sem animação de entrada."""
        q0, q1 = self.v.quadro(0.0), self.v.quadro(1.0)
        self.assertEqual(q0.size, (1080, 1920))
        pergunta = (300, 330, 780, 470)
        self.assertGreater(self._diferente(q0, pergunta), 30)
        self.assertLess(self._diferente(q0, pergunta, q1), 1)

    def test_passos(self):
        S, L = self.v.S, self.v.linha
        pilulas = (40, animacao.PY, 1040, animacao.PY + 48)
        antes, depois = self.v.quadro(S[1] - 0.6), self.v.quadro(S[1] + 1.0)
        self.assertGreater(self._diferente(depois, pilulas, antes), 10)  # as pílulas dos passos entram
        centro = (440, 800, 640, 1000)
        q = self.v.quadro(L.achar("quente#2") - 0.1)
        self.assertLess(self._diferente(q, centro), 30)  # só o véu sobre o fundo
        q = self.v.quadro(L.achar("quente#2") + 0.5)
        self.assertGreater(self._diferente(q, centro), 60)  # a bola do passo 1, na palavra "quente"
        # o selo entra na palavra "quente" do passo 1 e o rótulo 0,3 s depois do início do passo
        self.assertEqual(self.v.selos[1][1], L.achar("quente", L.faixa_passo[1]) + 0.05)
        self.assertAlmostEqual(self.v.rotulos[1][0][1], S[1] + 0.3)
        cartao = (220, 760, 860, 1040)
        self.assertLess(self._branco(self.v.quadro(self.v.enquete[2] - 0.2), cartao), 0.05)
        self.assertGreater(self._branco(self.v.quadro(self.v.enquete[2] + 0.5), cartao), 0.4)  # o cartão da enquete
        self.assertTrue(self.v.textos_da_tela()[-1].startswith("Fim: MANDA ESSE VÍDEO!"))

    def test_loop(self):
        primeiro = np.asarray(self.v.quadro(0.0).convert("RGB")).astype(int)
        ultimo = np.asarray(self.v.quadro((self.v.n_quadros - 1) / self.v.fps).convert("RGB")).astype(int)
        self.assertLess(float(np.abs(primeiro - ultimo).mean()), 3.0)

    def test_transicoes(self):
        tipos = [t[0] for t in self.v.transicoes]
        self.assertEqual(tipos, ["varredura", "iris", "mistura"])
        for t in (self.v.S[1] - 0.1, self.v.S[2] - 0.1, self.v.S["fim"]):
            self.assertEqual(self.v.quadro(t).size, (1080, 1920))

    def test_sons(self):
        tr = self.v.sons()
        self.assertEqual(len(tr.amostras), int(self.v.END * efeitos.SR))
        i = int(self.v.S[1] * efeitos.SR)
        self.assertGreater(np.abs(tr.amostras[i:i + 4000]).max(), 0.01)

    def test_erros_do_modulo(self):
        ruim = self.pasta / "ruim.json"
        ruim.write_text(json.dumps(self.r, ensure_ascii=False), encoding="utf-8")
        (self.pasta / "ruim.py").write_text(MODULO.replace("def passo_2(q, t, c):\n",
                                                           "def passo_2(q, t, c):\n    1 / 0\n"), encoding="utf-8")
        v = animacao.Video(self.r, ruim, self.cfg, self.palavras, config.PRODUCAO / "ruim", self.poses)
        with self.assertRaises(ErroAPI) as e:
            v.quadro(self.v.S[2] + 0.5)
        self.assertIn("passo_2()", str(e.exception))
        self.assertIn("ruim.py, linha", str(e.exception))
        (self.pasta / "ruim.py").write_text(MODULO.replace("def passo_2(", "def outro("), encoding="utf-8")
        with self.assertRaises(ErroAPI) as e:
            animacao.Video(self.r, ruim, self.cfg, self.palavras, config.PRODUCAO / "ruim", self.poses)
        self.assertIn("passo_2", str(e.exception))
        (self.pasta / "ruim.py").unlink()
        with self.assertRaises(ErroAPI) as e:
            animacao.Video(self.r, ruim, self.cfg, self.palavras, config.PRODUCAO / "ruim", self.poses)
        self.assertIn("Falta o módulo", str(e.exception))

    def test_ensaio_e_previa(self):
        erros, _ = animacao.validar(self.r, self.cfg, self.arq, self.poses, ensaio=True)
        self.assertEqual(erros, [])
        res = animacao.previa(self.r, self.arq, self.cfg, self.poses, config.PRODUCAO / "teste-animacao" / "previa",
                              instantes=[0, 2.5, 99])
        self.assertTrue(res["folha"].exists())
        self.assertEqual(res["instantes"][-1], round(res["duracao"] - 0.01, 2))  # depois do fim: o último quadro


@unittest.skipUnless(TEM_SVG, "precisa do ffmpeg com librsvg (ou do rsvg-convert)")
class TestProduzirAnimacao(unittest.TestCase):
    """produzir no modo animação: vídeo, capa no primeiro quadro, revisão e registro."""

    @classmethod
    def setUpClass(cls):
        pasta = config.DADOS.parent / "entrada-produzir-animacao"
        pasta.mkdir(parents=True, exist_ok=True)
        cls.cfg = cfg_animacao()
        cls.cfg["video"]["fps"] = 8  # poucos quadros: o teste fica rápido
        r = roteiro_teste(id="teste-produzir-animacao")
        for c in r["cenas"]:
            c.pop("pose", None)
        arq = pasta / "teste-produzir-animacao.json"
        arq.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        (pasta / "teste-produzir-animacao.py").write_text(MODULO, encoding="utf-8")
        palavras = sintetico.tempos(rot.narracao(r))
        (pasta / "tempos.json").write_text(json.dumps(palavras), encoding="utf-8")
        sintetico.tom(pasta / "voz.mp3", palavras[-1]["fim"] + 0.2, 220)
        cls.res = producao.produzir(arq, cls.cfg, audio=str(pasta / "voz.mp3"), tempos=str(pasta / "tempos.json"),
                                    musica=str(pasta / "voz.mp3"), forcar=True)  # forcar: a duração é curta

    def test_video_e_capa(self):
        self.assertTrue(self.res["video"].exists())
        with Image.open(self.res["capa"]) as capa:
            self.assertEqual(capa.size, (1080, 1920))
        self.assertIn("não usa música", "\n".join(self.res["avisos"]))

    def test_registro(self):
        reg = util.buscar("teste-produzir-animacao")
        self.assertEqual(reg["status"], "aguardando_aprovacao")
        self.assertEqual(reg["modo"], "animacao")
        self.assertEqual(reg["capa_ms"], 0)
        self.assertIsNone(reg["musica"])
        self.assertEqual(reg["n_passos"], 2)
        self.assertTrue((producao.ROTEIROS / "teste-produzir-animacao.py").exists())

    def test_revisao(self):
        texto = self.res["revisao"].read_text(encoding="utf-8")
        self.assertIn("## Escrito na tela", texto)
        self.assertIn("Passo 1 (CALOR): O CALOR: O fogo esquenta o metal. · Selo: QUENTE!", texto)
        self.assertIn("_Na tela: passo 2 (enquete)", texto)
        self.assertIn("o primeiro quadro do vídeo", texto)


class TestTravas(unittest.TestCase):
    def test_exemplo_nao_vai_ao_ar(self):
        with self.assertRaises(ErroAPI) as e:
            producao.produzir(EXEMPLO, cfg_animacao())
        self.assertIn("exemplo", str(e.exception))

    def test_modo_invalido(self):
        cfg = cfg_animacao()
        cfg["video"]["modo"] = "desenho"
        with self.assertRaises(ErroAPI):
            producao.modo(cfg)
        cfg["video"].pop("modo")
        self.assertEqual(producao.modo(cfg), "imagens")


if __name__ == "__main__":
    unittest.main()
