import copy
import unittest

from studio import config, roteiro as rot

CFG = config.carregar()
EXEMPLO = rot.carregar(config.RAIZ / "exemplos" / "roteiro-exemplo.json")


def _diferente() -> dict:
    """Roteiro com o mesmo tamanho do exemplo, mas sem nenhuma palavra em comum."""
    r = copy.deepcopy(EXEMPLO)
    r["id"] = "outro-video"
    r["titulo"] = "Polvos têm três corações e sangue azul"
    for i, cena in enumerate(r["cenas"]):
        cena["narracao"] = " ".join(f"termo{i}x{j}" for j in range(len(cena["narracao"].split())))
    return r


class TestValidacao(unittest.TestCase):
    def test_exemplo_passa(self):
        erros, _ = rot.validar(EXEMPLO, CFG, [])
        self.assertEqual(erros, [])

    def test_exemplos_diferentes_entre_si(self):
        geografia = rot.carregar(config.RAIZ / "exemplos" / "roteiro-geografia.json")
        erros, _ = rot.validar(geografia, CFG, [EXEMPLO])
        self.assertEqual(erros, [])

    def test_campo_faltando(self):
        r = copy.deepcopy(EXEMPLO)
        del r["titulo"]
        erros, _ = rot.validar(r, CFG)
        self.assertIn("titulo", erros[0])

    def test_gancho_longo(self):
        r = copy.deepcopy(EXEMPLO)
        r["cenas"][0]["narracao"] = " ".join(["palavra"] * 25)
        erros, _ = rot.validar(r, CFG)
        self.assertTrue(any("gancho" in e.lower() for e in erros))

    def test_fontes_obrigatorias_exceto_ficcao(self):
        r = copy.deepcopy(EXEMPLO)
        r["fontes"] = []
        erros, _ = rot.validar(r, CFG)
        self.assertTrue(any("fontes" in e for e in erros))
        r["ficcao"] = True
        erros, _ = rot.validar(r, CFG)
        self.assertFalse(any("fontes" in e for e in erros))

    def test_duracao_fora_da_faixa(self):
        r = copy.deepcopy(EXEMPLO)
        r["cenas"] = r["cenas"][:3]
        erros, _ = rot.validar(r, CFG)
        self.assertTrue(any("Duração" in e for e in erros))

    def test_formato_invalido(self):
        r = copy.deepcopy(EXEMPLO)
        r["formato"] = "qualquer"
        erros, _ = rot.validar(r, CFG)
        self.assertTrue(any("Formato" in e for e in erros))


class TestTravaDeVariacao(unittest.TestCase):
    def test_barra_copia(self):
        r = copy.deepcopy(EXEMPLO)
        r["id"] = "copia"
        erros, _ = rot.validar(r, CFG, [EXEMPLO])
        self.assertTrue(any("igual" in e for e in erros))

    def test_aceita_roteiro_diferente(self):
        erros, avisos = rot.validar(_diferente(), CFG, [EXEMPLO])
        self.assertEqual(erros, [])
        self.assertFalse(any("lembra" in a for a in avisos))

    def test_avisa_formato_repetido(self):
        anteriores = []
        for i in range(3):
            a = _diferente()
            a["id"] = f"anterior-{i}"
            a["titulo"] = f"Título único número {i} sobre outro tema"
            for j, cena in enumerate(a["cenas"]):
                cena["narracao"] = " ".join(f"ant{i}p{j}w{k}" for k in range(len(cena["narracao"].split())))
            anteriores.append(a)
        novo = _diferente()
        _, avisos = rot.validar(novo, CFG, anteriores)
        self.assertTrue(any("Mesmo formato" in a for a in avisos))

    def test_similaridade(self):
        self.assertEqual(rot.similaridade("a b c d", "a b c d"), 1.0)
        self.assertEqual(rot.similaridade("a b c d", "e f g h"), 0.0)


if __name__ == "__main__":
    unittest.main()
