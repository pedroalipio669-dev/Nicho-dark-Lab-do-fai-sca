"""Vários canais no mesmo projeto: escolha do canal, canal novo a partir do modelo e travas entre canais."""
import contextlib
import io
import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from studio import __main__ as cli
from studio import config, producao
from studio.util import ErroAPI


def _canal(pasta: Path, nome: str) -> None:
    (pasta / nome).mkdir(parents=True)
    (pasta / nome / "config.toml").write_text(f'[canal]\nnome = "{nome}"\n', encoding="utf-8")


def _chaves(dados, prefixo=""):
    """Todas as chaves de um TOML, com o caminho (ex.: video.capa_seg), sem os valores."""
    saida = set()
    if isinstance(dados, dict):
        for k, v in dados.items():
            saida.add(prefixo + k)
            saida |= _chaves(v, prefixo + k + ".")
    elif isinstance(dados, list) and dados and isinstance(dados[0], dict):
        saida |= _chaves(dados[0], prefixo)
    return saida


class TestEscolha(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="canais-"))
        self.pasta = self.tmp / "canais"
        self.pasta.mkdir()
        self.arquivo = self.tmp / ".canal"

    def _escolher(self, env=None):
        return config.escolher_canal(env or {}, self.arquivo, self.pasta)

    def test_ordem_da_escolha(self):
        self.assertIsNone(self._escolher())                       # nenhum canal
        _canal(self.pasta, "geo")
        self.assertEqual(self._escolher(), "geo")                 # um canal só: é ele
        _canal(self.pasta, "historia")
        self.assertIsNone(self._escolher())                       # dois canais: precisa escolher
        config.usar("historia", self.arquivo, self.pasta)
        self.assertEqual(self.arquivo.read_text(encoding="utf-8").strip(), "historia")
        self.assertEqual(self._escolher(), "historia")            # o do `usar`
        self.assertEqual(self._escolher({"CANAL": "geo"}), "geo")  # a variável vale mais
        self.assertEqual(self._escolher({"CANAL": " "}), "historia")

    def test_usar_canal_que_nao_existe(self):
        _canal(self.pasta, "geo")
        with self.assertRaises(config.SemCanal) as erro:
            config.usar("historia", self.arquivo, self.pasta)
        self.assertIn("canais: geo", str(erro.exception))
        self.assertFalse(self.arquivo.exists())

    def test_criar_canal_pelo_modelo(self):
        destino = config.criar_canal("historia", self.pasta)
        self.assertEqual(destino, self.pasta / "historia")
        for arq in ("config.toml", "data/playbook.md", "data/pautas.md", "data/rascunhos/.gitkeep",
                    "data/roteiros/.gitkeep", "data/pesquisa/.gitkeep", "data/aprendizados/.gitkeep",
                    "marca/.gitkeep"):
            self.assertTrue((destino / arq).exists(), arq)
        cfg = config.carregar(destino / "config.toml")
        self.assertEqual((cfg["canal"]["idioma"], cfg["canal"]["nicho"]), ("a-definir", "a-definir"))
        self.assertEqual(config.canais_existentes(self.pasta), ["historia"])
        with self.assertRaises(config.SemCanal):
            config.criar_canal("historia", self.pasta)            # já existe
        for ruim in ("Historia", "h", "../fora", "dois nomes", "-x", "a" * 42):
            with self.assertRaises(config.SemCanal, msg=ruim):
                config.criar_canal(ruim, self.pasta)
        self.assertEqual(config.canais_existentes(self.pasta), ["historia"])

    def test_sem_canal_escolhido_os_comandos_param(self):
        erro = io.StringIO()
        with mock.patch.object(config, "CANAL", None), contextlib.redirect_stderr(erro):
            self.assertEqual(cli.main(["situacao"]), 1)
        self.assertIn("python -m studio usar <canal>", erro.getvalue())
        erro = io.StringIO()
        with mock.patch.object(config, "CANAL", None), mock.patch.object(config, "CANAIS", self.pasta), \
                contextlib.redirect_stderr(erro):
            self.assertEqual(cli.main(["situacao"]), 1)          # projeto sem nenhum canal
        self.assertIn("python -m studio novo-canal <nome>", erro.getvalue())
        with mock.patch.object(config, "CANAL", "../exemplos/canal-novo"), \
                mock.patch.object(config, "PASTA_CANAL", config.CANAIS / "../exemplos/canal-novo"):
            with self.assertRaises(config.SemCanal):              # nome fora do padrão, mesmo com config.toml lá
                config.carregar()

    def test_linha_de_comando(self):
        saida, erro = io.StringIO(), io.StringIO()
        with mock.patch.object(config, "CANAIS", self.pasta), mock.patch.object(config, "ARQ_CANAL", self.arquivo), \
                mock.patch.object(config, "CANAL", None), contextlib.redirect_stdout(saida), \
                contextlib.redirect_stderr(erro):
            self.assertEqual(cli.main(["usar"]), 0)
            self.assertEqual(cli.main(["novo-canal", "historia"]), 0)
            self.assertEqual(cli.main(["novo-canal", "historia"]), 1)
            self.assertEqual(cli.main(["usar", "outro"]), 1)
            self.assertFalse(self.arquivo.exists())
            self.assertEqual(cli.main(["usar", "historia"]), 0)
            self.assertEqual(cli.main(["usar"]), 0)
        texto = saida.getvalue()
        self.assertIn("Nenhum canal ainda", texto)
        self.assertIn("Para trabalhar nele: python -m studio usar historia", texto)
        self.assertIn("Canal desta conversa: historia (a-definir, a-definir, a-definir)", texto)
        self.assertTrue(any(linha.startswith("historia ") for linha in texto.splitlines()))  # a lista de canais
        self.assertIn("Nenhum canal escolhido nesta conversa", texto)  # o processo começou sem canal
        self.assertIn("já existe", erro.getvalue())
        self.assertIn("'outro' não existe", erro.getvalue())
        self.assertEqual(self.arquivo.read_text(encoding="utf-8").strip(), "historia")


class TestModelo(unittest.TestCase):
    def test_modelo_tem_as_mesmas_chaves_do_canal(self):
        """Um canal novo nasce com todas as opções que o programa usa (as do Planisfério)."""
        with open(config.MODELO_CANAL / "config.toml", "rb") as f:
            modelo = tomllib.load(f)
        with open(config.CANAIS / "planisferio" / "config.toml", "rb") as f:
            planisferio = tomllib.load(f)
        self.assertEqual(_chaves(modelo), _chaves(planisferio))
        self.assertEqual(modelo["voz"]["voice_id"], "")
        self.assertEqual(modelo["publicacao"]["buffer_organizacao"], "")
        self.assertEqual(set(modelo["publicacao"]["buffer_canais"].values()), {""})
        self.assertEqual(modelo["metricas"]["windsor_conta_youtube"], "")
        self.assertTrue(modelo["publicacao"]["divulgar_ia"])


class TestTravaEntreCanais(unittest.TestCase):
    def setUp(self):
        self.cfg = config.carregar()
        self.roteiro = json.loads((config.RAIZ / "exemplos" / "roteiro-geografia.json").read_text(encoding="utf-8"))

    def test_roteiro_do_canal(self):
        fora = Path(tempfile.mkdtemp()) / "r.json"
        self.assertEqual(producao.erros_de_canal(self.roteiro, fora, self.cfg), [])
        proprio = config.CANAIS / "planisferio" / "data" / "rascunhos" / "x.json"
        self.assertEqual(producao.erros_de_canal(self.roteiro, proprio, self.cfg), [])

    def test_roteiro_de_outro_canal(self):
        outro = config.CANAIS / "historia" / "data" / "rascunhos" / "x.json"
        erros = producao.erros_de_canal(self.roteiro, outro, self.cfg)
        self.assertEqual(len(erros), 1)
        self.assertIn("python -m studio usar historia", erros[0])
        r = dict(self.roteiro, nicho="historia", idioma="en-US")
        erros = producao.erros_de_canal(r, Path("r.json"), self.cfg)
        self.assertEqual(len(erros), 2)
        self.assertIn("nicho 'historia'", erros[1])

    def test_canal_sem_idioma_e_nicho(self):
        cfg = dict(self.cfg, canal=dict(self.cfg["canal"], nicho="a-definir"))
        erros = producao.erros_de_canal(self.roteiro, Path("r.json"), cfg)
        self.assertIn("a-definir", erros[0])

    def test_produzir_para_mesmo_com_forcar(self):
        pasta = Path(tempfile.mkdtemp())
        arq = pasta / "r.json"
        arq.write_text(json.dumps(dict(self.roteiro, id="de-outro-canal", nicho="misterios")), encoding="utf-8")
        with self.assertRaises(ErroAPI) as erro:
            producao.produzir(arq, self.cfg, forcar=True)
        self.assertIn("nicho 'misterios'", str(erro.exception))
        self.assertFalse((config.PRODUCAO / "de-outro-canal").exists())


class TestMusica(unittest.TestCase):
    def test_musica_do_canal_antes_da_de_todos(self):
        tmp = Path(tempfile.mkdtemp())
        do_canal, de_todos = tmp / "canal", tmp / "todos"
        for pasta in (do_canal, de_todos):
            pasta.mkdir()
        (do_canal / "LEIA-ME.md").write_text("x", encoding="utf-8")
        self.assertIsNone(producao.escolher_musica("v", (do_canal, de_todos)))
        (de_todos / "a.mp3").write_bytes(b"x")
        self.assertEqual(producao.escolher_musica("v", (do_canal, de_todos)), de_todos / "a.mp3")
        (do_canal / "b.mp3").write_bytes(b"x")
        (do_canal / "c.m4a").write_bytes(b"x")
        escolhas = {producao.escolher_musica(f"v{i}", (do_canal, de_todos)).name for i in range(20)}
        self.assertEqual(escolhas, {"b.mp3", "c.m4a"})
        self.assertEqual(producao.escolher_musica("v1", (do_canal, de_todos)),
                         producao.escolher_musica("v1", (do_canal, de_todos)))  # sempre a mesma para o mesmo vídeo


if __name__ == "__main__":
    unittest.main()
