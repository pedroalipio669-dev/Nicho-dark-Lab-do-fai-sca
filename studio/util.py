"""Utilidades: chamadas HTTP com nova tentativa, chaves de API e o registro de vídeos."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .config import DADOS

REGISTRO = DADOS / "videos.jsonl"

# Na nuvem do Claude as chaves ficam salvas no ambiente e o proxy de rede as coloca
# nas requisições. O código manda este valor provisório, que o proxy substitui.
CHAVE_PROVISORIA = "chave-injetada-pelo-proxy"


class ErroAPI(RuntimeError):
    pass


def chave(nome_env: str) -> str:
    return os.environ.get(nome_env) or CHAVE_PROVISORIA


def sha1_arquivo(caminho: Path) -> str:
    h = hashlib.sha1()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def agora() -> datetime:
    return datetime.now(timezone.utc)


def agora_iso() -> str:
    return agora().isoformat(timespec="seconds")


def data_iso(texto: str) -> datetime:
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


def http(metodo: str, url: str, *, tentativas: int | None = None, sessao=None, **kw) -> requests.Response:
    """Faz a requisição; repete só quando é seguro (GET, ou quando pedido) e em erros temporários."""
    if tentativas is None:
        tentativas = 3 if metodo.upper() == "GET" else 1
    kw.setdefault("timeout", 120)
    cliente = sessao or requests
    for i in range(tentativas):
        try:
            r = cliente.request(metodo, url, **kw)
        except requests.RequestException as e:
            if i == tentativas - 1:
                raise ErroAPI(f"{metodo} {url}: {e}") from e
            time.sleep(2 ** i)
            continue
        if r.status_code in (429, 500, 502, 503, 504) and i < tentativas - 1:
            time.sleep(2 ** (i + 1))
            continue
        if r.status_code >= 400:
            raise ErroAPI(f"{metodo} {url} respondeu HTTP {r.status_code}: {r.text[:600]}")
        return r
    raise ErroAPI(f"{metodo} {url}: sem resposta")


# --- registro de vídeos (data/videos.jsonl do canal, um vídeo por linha) -----------------

def ler_registro() -> list[dict]:
    if not REGISTRO.exists():
        return []
    return [json.loads(l) for l in REGISTRO.read_text(encoding="utf-8").splitlines() if l.strip()]


def buscar(video_id: str) -> dict | None:
    return next((r for r in ler_registro() if r["id"] == video_id), None)


def salvar(registro: dict) -> None:
    """Insere ou atualiza o vídeo pelo id, gravando o arquivo de forma atômica."""
    todos = ler_registro()
    for i, r in enumerate(todos):
        if r["id"] == registro["id"]:
            todos[i] = registro
            break
    else:
        todos.append(registro)
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=REGISTRO.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        for r in todos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, REGISTRO)
