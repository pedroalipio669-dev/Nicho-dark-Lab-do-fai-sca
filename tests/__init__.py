"""Os testes rodam num canal de exemplo, com pastas temporárias para dados e vídeos.

O canal de exemplo (tests/canais/planisferio/config.toml) é uma cópia da configuração do Planisfério,
que tem o seu próprio repositório. Assim os testes usam a configuração de um canal de verdade sem
depender dos canais deste repositório nem tocar nos dados (canais/<canal>/data/) e vídeos (producao/).
"""
import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="canal-dark-testes-")
os.environ["CANAL_CANAIS"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canais")
os.environ["CANAL"] = "planisferio"
os.environ["CANAL_DADOS"] = os.path.join(_tmp, "data")
os.environ["CANAL_PRODUCAO"] = os.path.join(_tmp, "producao")
