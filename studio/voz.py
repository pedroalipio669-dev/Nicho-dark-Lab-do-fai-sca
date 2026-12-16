"""Narração com a ElevenLabs, já com o tempo de cada palavra (usado nas legendas e nos cortes)."""
from __future__ import annotations

import base64
from pathlib import Path

from .util import ErroAPI, chave, http

URL = "https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps"


def palavras_com_tempo(caracteres: list[str], inicios: list[float], fins: list[float]) -> list[dict]:
    """Junta os tempos por caractere da ElevenLabs em tempos por palavra."""
    palavras, atual, ini, fim = [], "", 0.0, 0.0
    for c, a, b in zip(caracteres, inicios, fins):
        if c.isspace():
            if atual:
                palavras.append({"palavra": atual, "inicio": round(ini, 3), "fim": round(fim, 3)})
                atual = ""
            continue
        if not atual:
            ini = a
        atual += c
        fim = b
    if atual:
        palavras.append({"palavra": atual, "inicio": round(ini, 3), "fim": round(fim, 3)})
    return palavras


def sintetizar(texto: str, cfg_voz: dict, destino: Path) -> list[dict]:
    if cfg_voz.get("provedor", "elevenlabs") != "elevenlabs":
        raise ErroAPI("Só a ElevenLabs está implementada. Para usar sua própria narração, "
                      "rode 'produzir' com --audio.")
    voz = cfg_voz.get("voice_id")
    if not voz:
        raise ErroAPI("Defina [voz].voice_id no config.toml (o ID de uma voz da biblioteca da ElevenLabs).")
    payload = {
        "text": texto,
        "model_id": cfg_voz.get("modelo", "eleven_multilingual_v2"),
        "voice_settings": {
            "stability": cfg_voz.get("estabilidade", 0.45),
            "similarity_boost": cfg_voz.get("similaridade", 0.8),
            "style": cfg_voz.get("estilo", 0.15),
            "use_speaker_boost": True,
        },
    }
    r = http("POST", URL.format(voz=voz), params={"output_format": "mp3_44100_128"}, json=payload,
             headers={"xi-api-key": chave("ELEVENLABS_API_KEY")}, tentativas=2, timeout=300)
    dados = r.json()
    destino.write_bytes(base64.b64decode(dados["audio_base64"]))
    alinhamento = dados.get("alignment") or dados.get("normalized_alignment")
    if not alinhamento:
        raise ErroAPI("A ElevenLabs não devolveu o tempo das palavras.")
    return palavras_com_tempo(alinhamento["characters"], alinhamento["character_start_times_seconds"],
                              alinhamento["character_end_times_seconds"])
