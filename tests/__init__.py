"""Os testes rodam no canal planisferio, com pastas temporárias para dados e vídeos.

Assim usam o config.toml de um canal de verdade sem tocar nos dados (canais/planisferio/data/) nem
nos vídeos (producao/) dele.
"""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="canal-dark-testes-")
os.environ["CANAL"] = "planisferio"
os.environ["CANAL_DADOS"] = os.path.join(_tmp, "data")
os.environ["CANAL_PRODUCAO"] = os.path.join(_tmp, "producao")
