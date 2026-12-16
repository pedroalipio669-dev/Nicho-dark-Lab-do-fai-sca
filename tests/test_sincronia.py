"""Sincronia das legendas com uma narração própria, sem API (studio/sincronia.py).

Usa uma "fala" sintética (tests/sintetico.py), em que se sabe a hora exata de cada palavra."""
import copy
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import config, producao, roteiro as rot, sincronia, util
from tests import sintetico

TEM_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")

TEXTO = ("Por que o mar é salgado? A chuva cai, escorre pelas rochas e leva sais minerais até os rios. "
         "Os rios desembocam no mar, e lá a água evapora. O sal fica. Depois de milhões de anos, cada litro "
         "tem uns 35 gramas de sal.")
OUTRO = ("O Brasil tem 26 estados e um Distrito Federal. A capital fica no Planalto Central, a mais de mil "
         "metros de altitude. Ela foi inaugurada em 1960, depois de pouco mais de três anos de obras.")


def _inicios_de_frase(palavras: list[str]) -> list[int]:
    return [0] + [i + 1 for i, p in enumerate(palavras[:-1]) if p[-1] in ".?!"]


class TestTexto(unittest.TestCase):
    def test_numeros_por_extenso(self):
        self.assertEqual(sincronia.por_extenso(21), "vinte e um")
        self.assertEqual(sincronia.por_extenso(100), "cem")
        self.assertEqual(sincronia.por_extenso(1913), "mil novecentos e treze")
        self.assertEqual(sincronia.por_extenso(4300), "quatro mil e trezentos")
        self.assertEqual(sincronia.por_extenso(8_000_000_000), "oito bilhões")

    def test_como_soa(self):
        self.assertEqual(sincronia.falado("57%"), "cinquenta e sete por cento")
        self.assertEqual(sincronia.falado("4.300"), "quatro mil e trezentos")
        self.assertEqual(sincronia.falado("2,5"), "dois vírgula cinco")
        self.assertEqual(sincronia.falado("Brasil?"), "brasil")
        self.assertEqual(sincronia.falado("km²"), "quilômetros quadrados")
        self.assertEqual(sincronia.falado("1/3"), "um / três")

    def test_silabas(self):
        for palavra, n in [("população", 4), ("países", 3), ("quilômetros", 4), ("Paraíba", 4), ("Roraima", 3),
                           ("mar", 1)]:
            self.assertEqual(sincronia.silabas(palavra), n, palavra)

    def test_chiados_previstos(self):
        self.assertEqual(len(sincronia.fricativas("pessoas,")), 2)  # ss e o s do fim
        self.assertEqual(len(sincronia.fricativas("Imagina:")), 1)  # gi
        self.assertEqual(len(sincronia.fricativas("exceção")), 2)
        self.assertEqual(sincronia.fricativas("toda"), [])
        self.assertLess(sincronia.fricativas("salgado")[0], 0.2)  # o chiado vem no começo da palavra

    def test_pontuacao(self):
        _, _, tipos = sincronia.medidas(["Brasil?", "Imagina:", "toda", "—", '"aqui."'])
        self.assertEqual(tipos, ["fim", "virgula", "nada", "virgula", "fim"])


@unittest.skipUnless(TEM_FFMPEG, "precisa do ffmpeg")
class TestAudio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pasta = Path(tempfile.mkdtemp(prefix="sincronia-"))
        cls.audio = cls.pasta / "fala.wav"
        cls.verdade = sintetico.fala(TEXTO, cls.audio)

    def _conferir(self, tempos, verdade, tolerancia=0.15):
        self.assertEqual([p["palavra"] for p in tempos], [p["palavra"] for p in verdade])
        for a, b in zip(tempos, verdade):
            self.assertLess(abs(a["inicio"] - b["inicio"]), tolerancia, a["palavra"])
            self.assertLess(a["inicio"], a["fim"])
        for i in _inicios_de_frase(TEXTO.split()):  # as cenas trocam no começo das frases
            self.assertLess(abs(tempos[i]["inicio"] - verdade[i]["inicio"]), 0.08, tempos[i]["palavra"])

    def test_acha_pausas_e_chiados(self):
        trechos, picos, chiados = sincronia.medir(self.audio)
        pausas = sum(1 for p in TEXTO.split()[:-1] if p[-1] in ".,?")
        self.assertEqual(len(trechos), pausas + 1)
        previstos = sum(len(sincronia.fricativas(p)) for p in TEXTO.split())
        self.assertAlmostEqual(sum(map(len, chiados)), previstos, delta=2)
        self.assertAlmostEqual(sum(picos), sum(sincronia.medidas(TEXTO.split())[1]), delta=8)

    def test_tempo_de_cada_palavra(self):
        tempos, avisos = sincronia.alinhar(self.audio, TEXTO)
        self._conferir(tempos, self.verdade)
        self.assertEqual(avisos, [])

    def test_frase_lenta_virgula_sem_pausa_e_pausa_sem_pontuacao(self):
        palavras = TEXTO.split()
        virgula = palavras.index("cai,")
        extra = palavras.index("minerais")
        arq = self.pasta / "dificil.wav"
        verdade = sintetico.fala(TEXTO, arq, lentas=(1,), sem_pausa=(virgula,), pausa_extra=(extra,))
        self._conferir(sincronia.alinhar(arq, TEXTO)[0], verdade)

    def test_mp3_estereo(self):
        arq = self.pasta / "fala.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(self.audio), "-ac", "2", "-ar", "44100",
                        "-c:a", "libmp3lame", "-q:a", "4", str(arq)], check=True)
        self._conferir(sincronia.alinhar(arq, TEXTO)[0], self.verdade)

    def test_audio_de_outro_texto(self):
        with self.assertRaises(sincronia.AudioNaoBate):
            sincronia.alinhar(self.audio, OUTRO)

    def test_texto_sem_uma_frase(self):
        sem_frase = TEXTO.replace(" O sal fica.", "").replace("Os rios desembocam no mar, e lá a água evapora. ", "")
        with self.assertRaises(sincronia.AudioNaoBate):
            sincronia.alinhar(self.audio, sem_frase)

    def test_audio_sem_fala(self):
        arq = self.pasta / "silencio.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono",
                        "-t", "2", str(arq)], check=True)
        with self.assertRaises(sincronia.AudioNaoBate):
            sincronia.alinhar(arq, TEXTO)

    def test_produzir_com_audio_sem_tempos(self):
        cfg = copy.deepcopy(config.carregar())
        cfg["video"].update(largura=360, altura=640, fps=12, tamanho_legenda=30, margem_inferior_legenda=200)
        vid = "teste-sincronia"
        entrada = self.pasta / "entrada"
        arqs = sintetico.preparar(entrada, config.RAIZ / "exemplos" / "roteiro-geografia.json", vid)
        roteiro = json.loads(arqs["roteiro"].read_text(encoding="utf-8"))
        roteiro["cenas"] = roteiro["cenas"][:3]
        arqs["roteiro"].write_text(json.dumps(roteiro, ensure_ascii=False), encoding="utf-8")
        verdade = sintetico.fala(rot.narracao(roteiro), entrada / "fala.wav")
        r = producao.produzir(arqs["roteiro"], cfg, audio=str(entrada / "fala.wav"), sem_musica=True, forcar=True)
        tempos = json.loads((config.PRODUCAO / vid / "tempos.json").read_text(encoding="utf-8"))
        self.assertEqual([p["palavra"] for p in tempos], [p["palavra"] for p in verdade])
        self.assertLess(max(abs(a["inicio"] - b["inicio"]) for a, b in zip(tempos, verdade)), 0.2)
        self.assertTrue((config.PRODUCAO / vid / "narracao.wav").exists())
        self.assertTrue(Path(r["video"]).exists())
        self.assertEqual(util.buscar(vid)["voz"], "propria")

    def test_plano_gratis_pede_o_mp3(self):
        cfg = copy.deepcopy(config.carregar())
        cfg["voz"]["plano"] = "gratis"
        vid = "teste-plano-gratis"
        arqs = sintetico.preparar(self.pasta / "gratis", config.RAIZ / "exemplos" / "roteiro-geografia.json", vid)
        with self.assertRaises(util.ErroAPI) as erro:
            producao.produzir(arqs["roteiro"], cfg, forcar=True)
        self.assertIn("--audio", str(erro.exception))
        self.assertFalse((config.PRODUCAO / vid).exists())  # parou antes de criar qualquer coisa


if __name__ == "__main__":
    unittest.main()
