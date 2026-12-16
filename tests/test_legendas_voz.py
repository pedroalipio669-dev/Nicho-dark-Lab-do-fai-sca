import re
import tempfile
import unittest
from pathlib import Path

from studio import legendas, voz

FRASE = "Três faroleiros sumiram de uma ilha, e ninguém sabe o motivo verdadeiro."
PALAVRAS = [{"palavra": w, "inicio": round(i * 0.4, 3), "fim": round(i * 0.4 + 0.35, 3)}
            for i, w in enumerate(FRASE.split())]


def _seg(t: str) -> float:
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


class TestLegendas(unittest.TestCase):
    def test_blocos_curtos_e_quebra_na_pontuacao(self):
        grupos = legendas.blocos(PALAVRAS)
        for g in grupos:
            self.assertLessEqual(len(g), 3)
            self.assertTrue(len(g) == 1 or len(" ".join(p["palavra"] for p in g)) <= 16)
        self.assertTrue(any(g[-1]["palavra"] == "ilha," for g in grupos))

    def test_formatos(self):
        self.assertEqual(legendas.tempo_ass(3725.5), "1:02:05.50")
        self.assertEqual(legendas.cor_estilo("#FFD400"), "&H0000D4FF")
        self.assertEqual(legendas.cor_inline("#FFD400"), "&H00D4FF&")

    def test_um_evento_por_palavra_sem_sobreposicao(self):
        cfg = {"largura": 1080, "altura": 1920}
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "l.ass"
            n = legendas.gerar_ass(PALAVRAS, cfg, arq)
            texto = arq.read_text(encoding="utf-8")
        self.assertEqual(n, len(PALAVRAS))
        tempos = [(_seg(a), _seg(b)) for a, b in re.findall(r"Dialogue: 0,([^,]+),([^,]+),", texto)]
        for (ini, fim), (prox_ini, _) in zip(tempos, tempos[1:]):
            self.assertLess(ini, fim)
            self.assertLessEqual(fim, prox_ini + 1e-6)
        self.assertIn("{\\c&H00D4FF&}TRÊS", texto)


    def test_sem_legenda_antes_de_desde(self):
        cfg = {"largura": 1080, "altura": 1920}
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "l.ass"
            n = legendas.gerar_ass(PALAVRAS, cfg, arq, desde=PALAVRAS[4]["inicio"])
            texto = arq.read_text(encoding="utf-8")
        self.assertEqual(n, len(PALAVRAS) - 4)
        primeiro = re.search(r"Dialogue: 0,([^,]+),", texto).group(1)
        self.assertAlmostEqual(_seg(primeiro), PALAVRAS[4]["inicio"], places=2)
        self.assertNotIn("TRÊS", texto)


class TestVoz(unittest.TestCase):
    def test_tempos_por_palavra(self):
        chars = list("Olá mundo  bom")
        inicios = [i * 0.1 for i in range(len(chars))]
        fins = [x + 0.08 for x in inicios]
        p = voz.palavras_com_tempo(chars, inicios, fins)
        self.assertEqual([x["palavra"] for x in p], ["Olá", "mundo", "bom"])
        self.assertEqual((p[0]["inicio"], p[0]["fim"]), (0.0, 0.28))
        self.assertEqual((p[1]["inicio"], p[1]["fim"]), (0.4, 0.88))
        self.assertEqual(p[2]["inicio"], 1.1)


if __name__ == "__main__":
    unittest.main()
