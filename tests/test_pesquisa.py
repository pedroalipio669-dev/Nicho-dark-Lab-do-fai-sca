import json
import unittest
from datetime import datetime, timezone

from studio import config, pesquisa

MOMENTO = datetime(2026, 12, 3, tzinfo=timezone.utc)
CFG_P = config.carregar()["pesquisa"]


def _video(vid, canal, views, publicado, duracao="PT45S", likes=0, audio=None, titulo=None):
    snippet = {"publishedAt": publicado, "channelId": canal, "title": titulo or f"t{vid}", "channelTitle": canal}
    if audio:
        snippet["defaultAudioLanguage"] = audio
    return {"id": vid, "snippet": snippet,
            "statistics": {"viewCount": str(views), "likeCount": str(likes), "commentCount": "0"},
            "contentDetails": {"duration": duracao}}


CANAIS = {
    "pequeno": {"snippet": {"publishedAt": "2026-10-01T00:00:00Z"}, "statistics": {"subscriberCount": "5000"}},
    "grande": {"snippet": {"publishedAt": "2015-01-01T00:00:00Z"}, "statistics": {"subscriberCount": "2000000"}},
    "oculto": {"snippet": {"publishedAt": "2020-01-01T00:00:00Z"}, "statistics": {"hiddenSubscriberCount": True}},
}


class TestPesquisa(unittest.TestCase):
    def test_duracao(self):
        self.assertEqual(pesquisa.duracao_seg("PT1M5S"), 65)
        self.assertEqual(pesquisa.duracao_seg("PT45S"), 45)
        self.assertEqual(pesquisa.duracao_seg("PT2H"), 7200)
        self.assertEqual(pesquisa.duracao_seg(""), 0)

    def test_resumir(self):
        videos = [
            _video("a", "pequeno", 100_000, "2026-11-23T00:00:00Z", likes=5000),  # 10 dias
            _video("b", "grande", 1_000_000, "2026-11-13T00:00:00Z"),            # 20 dias
            _video("c", "oculto", 50_000, "2026-11-28T00:00:00Z"),               # 5 dias
            _video("d", "grande", 9_000_000, "2026-11-13T00:00:00Z", duracao="PT10M"),  # longo: fora
        ]
        r = pesquisa.resumir(videos, CANAIS, CFG_P, MOMENTO)
        self.assertEqual(r["videos"], 3)
        self.assertAlmostEqual(r["pct_canais_pequenos"], 0.5)   # só conta canais com inscritos visíveis
        self.assertAlmostEqual(r["pct_canais_novos"], 1 / 3)
        self.assertEqual(r["mediana_views_dia"], 10_000)        # 10 mil, 50 mil e 10 mil por dia
        self.assertEqual([e["id"] for e in r["exemplos"]], ["a"])

    def test_no_idioma(self):
        no = pesquisa.no_idioma
        self.assertTrue(no({"defaultAudioLanguage": "pt-BR", "title": "O oceano"}, "pt"))
        self.assertFalse(no({"defaultAudioLanguage": "es-419", "title": "¿Qué pasaría?"}, "pt"))
        # sem idioma do áudio, vale o do título; "zxx" (sem fala) não conta
        self.assertTrue(no({"defaultLanguage": "es", "title": "Famosos"}, "es-MX"))
        self.assertTrue(no({"defaultAudioLanguage": "zxx", "defaultLanguage": "en", "title": "Zebras"}, "en"))
        # sem marcação: decide pela escrita do título
        self.assertTrue(no({"title": "Why Warships Were Painted Like Zebras 🦓"}, "en"))
        self.assertFalse(no({"title": "ठंडा पानी से नहाने का फायदा #facts"}, "en"))
        # hindi com letras latinas marcado como inglês
        self.assertFalse(no({"defaultLanguage": "en", "title": "Subah Uthte Hi Aisa Kyun Hota Hai? #shorts"}, "en"))
        self.assertTrue(no({"defaultLanguage": "en", "title": "Why do we yawn? Science facts"}, "en"))

    def test_resumir_filtra_idioma(self):
        videos = [
            _video("a", "pequeno", 100_000, "2026-11-23T00:00:00Z", audio="en"),
            _video("b", "grande", 1_000_000, "2026-11-13T00:00:00Z", audio="hi"),
            _video("c", "grande", 2_000_000, "2026-11-13T00:00:00Z", titulo="Khidki Par Bhi Maa, Kya Hai?"),
        ]
        r = pesquisa.resumir(videos, CANAIS, CFG_P, MOMENTO, idioma="en")
        self.assertEqual((r["videos"], r["fora_do_idioma"]), (1, 2))
        self.assertEqual(r["mediana_views_dia"], 10_000)
        self.assertIsNone(pesquisa.resumir(videos[1:], CANAIS, CFG_P, MOMENTO, idioma="en"))

    def test_reprocessar_sem_rede(self):
        pasta = config.DADOS / "pesquisa" / "2026-12-01"
        pasta.mkdir(parents=True, exist_ok=True)
        bruto = {
            "_meta": {"momento": "2026-12-01T12:00:00+00:00", "gasto": 321},
            "historia|en-US": {"videos": [_video("a", "pequeno", 100_000, "2026-11-23T00:00:00Z", audio="en"),
                                          _video("b", "grande", 900_000, "2026-11-23T00:00:00Z", audio="hi")],
                               "canais": CANAIS},
            "historia|pt-BR": {"videos": [_video("c", "grande", 50_000, "2026-11-23T00:00:00Z", audio="pt-BR")],
                               "canais": CANAIS},
            "nicho-que-saiu|pt-BR": {"videos": [_video("d", "grande", 1, "2026-11-23T00:00:00Z")], "canais": CANAIS},
        }
        (pasta / "bruto.json").write_text(json.dumps(bruto), encoding="utf-8")
        rel = pesquisa.reprocessar(config.carregar(), config.carregar_nichos(), "2026-12-01")
        md = rel.read_text(encoding="utf-8")
        self.assertIn("# Pesquisa de nichos: 2026-12-01", md)
        self.assertIn("Cota usada: 321 unidades", md)
        self.assertIn("sem gastar cota", md)
        res = json.loads((pasta / "resultados.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(r["mercado"] for r in res["combinacoes"]), ["en-US", "pt-BR"])
        en = next(m for m in res["mercados"] if m["mercado"] == "en-US")
        self.assertAlmostEqual(en["pct_fora_do_idioma"], 0.5)
        with self.assertRaises(pesquisa.ErroAPI):
            pesquisa.reprocessar(config.carregar(), config.carregar_nichos(), "1999-01-01")

    def test_pontuar_e_mercados(self):
        base = {"pct_canais_pequenos": 0.5, "pct_canais_novos": 0.2, "diversidade": 0.8, "exemplos": [],
                "videos": 10, "fora_do_idioma": 0}
        res = [
            {"nicho": "x", "nome": "X", "mercado": "pt-BR", "rpm_shorts": 0.04, "mediana_views_dia": 1000, "mediana_viralidade": 2, **base},
            {"nicho": "y", "nome": "Y", "mercado": "en-US", "rpm_shorts": 0.20, "mediana_views_dia": 50000, "mediana_viralidade": 30, **base},
        ]
        p = pesquisa.pontuar(res, CFG_P["pesos"])
        self.assertEqual(p[0]["nicho"], "y")
        self.assertTrue(all(0 <= r["nota"] <= 100 for r in p))
        self.assertEqual(pesquisa.ranking_mercados(p)[0]["mercado"], "en-US")
        md = pesquisa.escrever_relatorio(p, pesquisa.ranking_mercados(p), MOMENTO, 1234, CFG_P)
        self.assertIn("Mercado recomendado", md)
        self.assertIn("**Recomendação:** en-US", md)

    def test_simular_nao_usa_rede(self):
        cfg = config.carregar()
        nichos = config.carregar_nichos()
        r = pesquisa.rodar(cfg, nichos, simular=True)
        self.assertEqual(r["buscas"], len(nichos) * len(cfg["pesquisa"]["mercados"]))
        self.assertLess(r["unidades_estimadas"], cfg["pesquisa"]["cota_max"])


if __name__ == "__main__":
    unittest.main()
