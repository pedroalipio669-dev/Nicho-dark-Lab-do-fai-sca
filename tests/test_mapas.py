"""Mapas das cenas: dados, validação, geometria e desenho (sem rede nem chaves)."""
import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from studio import config, mapas, roteiro as rot
from studio.util import ErroAPI

CFG = config.carregar()
VIDEO = {"largura": 270, "altura": 480, "tamanho_legenda": 22, "margem_inferior_legenda": 150}
GEOGRAFIA = rot.carregar(config.RAIZ / "exemplos" / "roteiro-geografia.json")


class TestDados(unittest.TestCase):
    def test_paises_e_estados(self):
        self.assertEqual(mapas.lugar("BRA")["nome"], "Brasil")
        self.assertEqual(mapas.lugar(" bra ")["nome"], "Brasil")
        self.assertEqual(mapas.lugar("BR-SP")["nome"], "São Paulo")
        self.assertEqual(mapas.lugar("IRN")["nome"], "Irã")  # grafia do Brasil, não a de Portugal
        self.assertIsNone(mapas.lugar("XYZ"))
        self.assertEqual(len(mapas.dados()["estados"]), 27)

    def test_codigo_iso_diferente_do_natural_earth(self):
        self.assertEqual(mapas.lugar("SSD")["nome"], "Sudão do Sul")  # no Natural Earth, SDS

    def test_buscar(self):
        self.assertEqual(mapas.buscar("japão"), [("JPN", "Japão")])
        self.assertIn(("BR-SP", "São Paulo"), mapas.buscar("paulo"))


class TestValidacao(unittest.TestCase):
    def test_mapa_completo_passa(self):
        spec = {"destacar": ["BRA", "BR-SP"], "mover": [{"pais": "BRA", "para": [100, 40]}],
                "ocultar": ["PRY"], "pontos": [{"lonlat": [-52.2, -3.2], "texto": "Altamira"}],
                "rotulos": [{"texto": "Brasil", "lugar": "BRA"}, {"texto": "Oceano", "lonlat": [-30, -10]}],
                "regiao": [-80, -35, -30, 10], "divisas": True, "projecao": "globo"}
        self.assertEqual(mapas.validar(spec), [])

    def test_erros(self):
        casos = [
            ("BRA", "objeto"),
            ({}, "precisa de"),
            ({"destacar": ["XYZ"]}, "python -m studio paises"),
            ({"destacar": ["BRA"], "cor": "azul"}, "desconhecidos"),
            ({"regiao": [10, 50, 20, 40]}, "sul menor que norte"),
            ({"destacar": ["BRA"], "projecao": "3d"}, "projecao"),
            ({"mover": [{"pais": "BRA"}]}, "'pais' e 'para'"),
            ({"mover": [{"pais": "BRA", "para": "Japão"}]}, "Japão"),
            ({"pontos": [{"lugar": "BRA", "texto": "x"}]}, "lonlat"),
            ({"destacar": ["BRA"], "rotulos": [{"lugar": "BRA"}]}, "texto"),
        ]
        for spec, trecho in casos:
            with self.subTest(spec=spec):
                erros = mapas.validar(spec)
                self.assertTrue(any(trecho in e for e in erros), erros)


class TestGeometria(unittest.TestCase):
    def test_mover_mantem_o_tamanho_real(self):
        quadrado = [[[(9.0, -1.0), (11.0, -1.0), (11.0, 1.0), (9.0, 1.0)]]]  # 2 x 2 graus no equador
        anel = mapas.mover_poligonos(quadrado, (10.0, 0.0), (-50.0, 60.0))[0][0]
        lons, lats = [p[0] for p in anel], [p[1] for p in anel]
        self.assertAlmostEqual((max(lons) + min(lons)) / 2, -50.0, delta=0.05)
        self.assertAlmostEqual((max(lats) + min(lats)) / 2, 60.0, delta=0.05)
        self.assertAlmostEqual(max(lats) - min(lats), 2.0, delta=0.05)
        # a 60 graus de latitude, a mesma largura em km ocupa o dobro de graus de longitude
        self.assertAlmostEqual(max(lons) - min(lons), 4.0, delta=0.15)

    def test_arco_mais_curto(self):
        a, b = mapas._arco([(112, 161), (-59, -50)])  # Brasil e Japão: pelo Pacífico é mais curto
        self.assertAlmostEqual(b - a, 198)
        self.assertAlmostEqual(a % 360, 112)
        a, b = mapas._arco([(170, 179), (-179, -170)])  # atravessa a linha de data
        self.assertAlmostEqual(b - a, 20)


class TestDesenho(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())

    def test_plana_com_destaque(self):
        arq = mapas.desenhar({"destacar": ["BRA"], "pontos": [{"lonlat": [-47.9, -15.8], "texto": "Brasília"}]},
                             VIDEO, self.pasta / "brasil.png")
        img = Image.open(arq).convert("RGB")
        self.assertEqual(img.size, (540, 960))  # o dobro do vídeo
        amarelos = dict((cor, n) for n, cor in img.getcolors(1 << 20)).get(mapas.DESTAQUES[0], 0)
        self.assertGreater(amarelos, 0.05 * 540 * 960)

    def test_globo_e_mover(self):
        arq = mapas.desenhar({"projecao": "globo", "mover": [{"pais": "BRA", "para": "RUS"}]},
                             VIDEO, self.pasta / "globo.png")
        img = Image.open(arq).convert("RGB")
        self.assertEqual(img.getpixel((0, 0)), mapas.ESPACO)  # fora do globo, o espaço

    def test_nomes_desviam_da_area_reservada(self):
        spec = {"destacar": ["BRA"], "rotulos": [], "pontos": [{"lonlat": [-47.9, -15.8], "texto": "Brasília"}]}
        caixas, original = [], mapas._escrever

        def espiao(d, texto, *args):
            ok = original(d, texto, *args)
            if ok:
                caixas.append(args[-1][-1])  # a caixa do nome, a última posta em `ocupado`
            return ok

        mapas._escrever = espiao
        try:
            mapas.desenhar(spec, VIDEO, self.pasta / "livre.png")
            livre = caixas.pop()
            reserva = tuple(c / mapas.ESCALA for c in livre)  # reserva o lugar onde o nome ficou, em pixels do vídeo
            mapas.desenhar(spec, VIDEO, self.pasta / "reservado.png", reservar=reserva)
        finally:
            mapas._escrever = original
        self.assertEqual(len(caixas), 1)  # o nome foi para outro lugar
        self.assertFalse(mapas._cruza(caixas[0], livre))

    def test_mapa_invalido_nao_desenha(self):
        with self.assertRaises(ErroAPI):
            mapas.desenhar({"destacar": ["XYZ"]}, VIDEO, self.pasta / "x.png")
        self.assertFalse((self.pasta / "x.png").exists())


class TestRoteiroComMapa(unittest.TestCase):
    def test_exemplo_de_geografia_passa(self):
        erros, _ = rot.validar(GEOGRAFIA, CFG, [])
        self.assertEqual(erros, [])
        self.assertTrue(any("mapa" in c for c in GEOGRAFIA["cenas"]))

    def test_codigo_errado_no_mapa(self):
        r = copy.deepcopy(GEOGRAFIA)
        r["cenas"][0]["mapa"]["destacar"] = ["RUSSIA"]
        erros, _ = rot.validar(r, CFG)
        self.assertTrue(any(e.startswith("Cena 1:") and "RUSSIA" in e for e in erros), erros)

    def test_nao_pede_mapa_ao_gerador_de_imagens(self):
        for visual in ("A world map with Brazil in yellow", "Flags of Russia and the USA",
                       "Um mapa antigo do Brasil", "The border between two countries"):
            with self.subTest(visual=visual):
                r = copy.deepcopy(GEOGRAFIA)
                r["cenas"][3]["visual"] = visual
                erros, _ = rot.validar(r, CFG)
                self.assertTrue(any("campo 'mapa'" in e for e in erros), erros)
        r = copy.deepcopy(GEOGRAFIA)
        r["cenas"][3]["visual"] = "A raccoon (mapache) on a mapped trail"  # palavra parecida não conta
        self.assertEqual(rot.validar(r, CFG)[0], [])


if __name__ == "__main__":
    unittest.main()
