"""Canais do projeto, o config.toml de cada um, o nichos.toml e o .env.

Cada canal tem a própria pasta em `canais/<canal>/`: `config.toml`, `data/` (playbook, pautas,
roteiros, vídeos e métricas) e `marca/`. O programa, as fontes, os mapas, as músicas e a lista de
nichos são de todos. O canal em uso vem da variável CANAL, do `python -m studio usar <canal>` ou,
se só houver um canal, é ele.
"""
from __future__ import annotations

import os
import re
import shutil
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# CANAL_CANAIS aponta para outra pasta de canais (os testes usam um canal de exemplo em tests/canais)
CANAIS = Path(os.environ.get("CANAL_CANAIS", RAIZ / "canais"))
MODELO_CANAL = RAIZ / "exemplos" / "canal-novo"
# canal escolhido nesta cópia do projeto; fica fora do git, então cada conversa escolhe o seu
ARQ_CANAL = RAIZ / ".canal"
NOME_CANAL = re.compile(r"[a-z0-9][a-z0-9-]{1,40}")


def canais_existentes(pasta: Path | None = None) -> list[str]:
    return sorted(p.parent.name for p in (pasta or CANAIS).glob("*/config.toml"))


def escolher_canal(env: dict | None = None, arquivo: Path | None = None, pasta: Path | None = None) -> str | None:
    """O canal em uso: o da variável CANAL, o de `python -m studio usar` ou, se só houver um, ele."""
    env = os.environ if env is None else env
    arquivo = arquivo or ARQ_CANAL
    nome = (env.get("CANAL") or "").strip()
    if not nome and arquivo.exists():
        nome = arquivo.read_text(encoding="utf-8").strip()
    if nome:
        return nome
    existentes = canais_existentes(pasta)
    return existentes[0] if len(existentes) == 1 else None


CANAL = escolher_canal()
PASTA_CANAL = CANAIS / (CANAL or "_nenhum")
# As variáveis permitem apontar dados e vídeos para outro lugar (os testes usam pastas temporárias).
DADOS = Path(os.environ.get("CANAL_DADOS", PASTA_CANAL / "data"))
PRODUCAO = Path(os.environ.get("CANAL_PRODUCAO", RAIZ / "producao" / (CANAL or "_nenhum")))
ASSETS = RAIZ / "assets"


class SemCanal(RuntimeError):
    """Nenhum canal escolhido, ou o escolhido não existe."""


def _lista(pasta: Path | None = None) -> str:
    return ", ".join(canais_existentes(pasta)) or "nenhum"


def exigir_canal() -> str:
    """O canal em uso; para com uma explicação se nenhum foi escolhido ou se ele não existe."""
    if CANAL is None:
        if not canais_existentes():
            raise SemCanal("O projeto ainda não tem nenhum canal. Para criar: python -m studio novo-canal <nome>.")
        raise SemCanal("Há mais de um canal: escolha o desta conversa com python -m studio usar <canal> "
                       f"(canais: {_lista()}).")
    if not NOME_CANAL.fullmatch(CANAL) or not (PASTA_CANAL / "config.toml").exists():
        raise SemCanal(f"O canal '{CANAL}' não existe (canais: {_lista()}). Para criar: "
                       "python -m studio novo-canal <nome>.")
    return CANAL


def carregar(caminho: Path | None = None) -> dict:
    """O config.toml do canal em uso (ou o do caminho dado)."""
    if caminho is None:
        exigir_canal()
        caminho = PASTA_CANAL / "config.toml"
    with open(caminho, "rb") as f:
        return tomllib.load(f)


def usar(nome: str, arquivo: Path | None = None, pasta: Path | None = None) -> None:
    """Grava o canal desta cópia do projeto (vale para os próximos comandos)."""
    if nome not in canais_existentes(pasta):
        raise SemCanal(f"O canal '{nome}' não existe (canais: {_lista(pasta)}).")
    (arquivo or ARQ_CANAL).write_text(nome + "\n", encoding="utf-8")


def criar_canal(nome: str, pasta: Path | None = None, modelo: Path | None = None) -> Path:
    """Cria `canais/<nome>/` a partir do modelo, com idioma e nicho a definir."""
    if not NOME_CANAL.fullmatch(nome):
        raise SemCanal("O nome do canal usa só letras minúsculas, números e hífen, de 2 a 41 caracteres "
                       "(ex.: historia).")
    destino = (pasta or CANAIS) / nome
    if destino.exists():
        raise SemCanal(f"O canal '{nome}' já existe.")
    shutil.copytree(modelo or MODELO_CANAL, destino)
    return destino


def carregar_nichos(caminho: Path | None = None) -> list[dict]:
    with open(caminho or RAIZ / "nichos.toml", "rb") as f:
        return tomllib.load(f)["nicho"]


def carregar_env(caminho: Path | None = None) -> None:
    """Lê chaves de um arquivo .env (formato NOME=valor) sem sobrescrever o ambiente."""
    caminho = caminho or RAIZ / ".env"
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        nome, valor = linha.split("=", 1)
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] in "\"'" and valor[-1] == valor[0]:
            valor = valor[1:-1]
        else:
            valor = re.split(r"\s+#", valor, maxsplit=1)[0].strip()  # comentário no fim da linha
        if valor:
            os.environ.setdefault(nome.strip(), valor)
