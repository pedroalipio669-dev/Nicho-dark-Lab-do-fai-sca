import os
import tempfile
import unittest
from pathlib import Path

from studio import config


class TestEnv(unittest.TestCase):
    def test_le_env_com_comentarios_e_aspas(self):
        nomes = ["CANAL_T_A", "CANAL_T_B", "CANAL_T_C", "CANAL_T_D"]
        for n in nomes:
            os.environ.pop(n, None)
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / ".env"
            arq.write_text("# comentário\nCANAL_T_A=abc  # nota\nCANAL_T_B=\"x # y\"\nCANAL_T_C=\n"
                           "CANAL_T_D=sem-espaco#junto\n", encoding="utf-8")
            config.carregar_env(arq)
        try:
            self.assertEqual(os.environ["CANAL_T_A"], "abc")
            self.assertEqual(os.environ["CANAL_T_B"], "x # y")
            self.assertNotIn("CANAL_T_C", os.environ)
            self.assertEqual(os.environ["CANAL_T_D"], "sem-espaco#junto")
        finally:
            for n in nomes:
                os.environ.pop(n, None)

    def test_config_e_nichos(self):
        cfg = config.carregar()
        self.assertEqual(cfg["video"]["largura"], 1080)
        ids = [n["id"] for n in config.carregar_nichos()]
        self.assertEqual(len(ids), len(set(ids)))
        for n in config.carregar_nichos():
            for idioma in ("pt", "en", "es"):
                self.assertTrue(n.get(idioma), f"{n['id']} sem buscas em {idioma}")


if __name__ == "__main__":
    unittest.main()
