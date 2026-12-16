"""Imagens das cenas, geradas pela Cloudflare Workers AI (Flux, cota grátis diária), pela fal.ai (Flux) ou pela OpenAI."""
from __future__ import annotations

import base64
from pathlib import Path

from .util import ErroAPI, chave, http

PROIBIDO = "No text, no letters, no captions, no watermark, no logos."
REGRAS = "Vertical 9:16 composition. " + PROIBIDO
# O Flux schnell da Cloudflare só faz imagens quadradas; a montagem corta as laterais para o 9:16.
REGRAS_QUADRADA = ("Main subject in the central third of the frame, nothing important near the left or right "
                   "edges. " + PROIBIDO)
MODELO_CLOUDFLARE = "@cf/black-forest-labs/flux-1-schnell"


def montar_prompt(visual: str, cfg_img: dict) -> str:
    estilo = cfg_img.get("estilo_visual", "").strip().rstrip(".")
    partes = [visual.strip().rstrip(".") + "."]
    if estilo:
        partes.append(estilo + ".")
    partes.append(REGRAS_QUADRADA if cfg_img.get("provedor") == "cloudflare" else REGRAS)
    return " ".join(partes)


def _extensao(tipo: str) -> str:
    return {"image/png": ".png", "image/webp": ".webp"}.get(tipo.split(";")[0].strip(), ".jpg")


def _extensao_dos_bytes(conteudo: bytes) -> str:
    if conteudo.startswith(b"\x89PNG"):
        return ".png"
    if conteudo[:4] == b"RIFF" and conteudo[8:12] == b"WEBP":
        return ".webp"
    return ".jpg"


def _cloudflare(prompt: str, cfg_img: dict, destino_sem_extensao: Path) -> Path:
    conta = str(cfg_img.get("conta_cloudflare") or "").strip()
    if not conta:
        raise ErroAPI("Falta o Account ID da Cloudflare: preencha [imagens] conta_cloudflare no config.toml.")
    modelo = cfg_img.get("modelo_cloudflare") or MODELO_CLOUDFLARE
    try:
        r = http("POST", f"https://api.cloudflare.com/client/v4/accounts/{conta}/ai/run/{modelo}",
                 json={"prompt": prompt, "steps": int(cfg_img.get("passos_cloudflare", 4))},
                 headers={"Authorization": "Bearer " + chave("CLOUDFLARE_API_TOKEN")}, tentativas=2, timeout=300)
    except ErroAPI as e:
        texto = str(e)
        if "3036" in texto:  # cota grátis do dia usada (HTTP 429)
            raise ErroAPI("Acabou a cota grátis do dia na Cloudflare (10 mil neurons). Ela volta às 00:00 UTC "
                          "(21h em Brasília); as imagens já feitas ficam guardadas e não são geradas de novo. "
                          + texto[:300]) from e
        if "5035" in texto:  # modelo restrito ao plano pago (HTTP 403)
            raise ErroAPI(f"A Cloudflare só libera o modelo {modelo} no plano pago; use {MODELO_CLOUDFLARE} "
                          "em [imagens] modelo_cloudflare. " + texto[:300]) from e
        if "HTTP 401" in texto or "HTTP 403" in texto:
            raise ErroAPI(texto + " Confira a chave CLOUDFLARE_API_TOKEN (permissão Workers AI) e o "
                          "[imagens] conta_cloudflare.") from e
        raise
    dados = r.json()
    b64 = (dados.get("result") or {}).get("image") if isinstance(dados, dict) else None
    if not b64:
        raise ErroAPI(f"A Cloudflare não devolveu imagem: {r.text[:300]}")
    conteudo = base64.b64decode(b64)
    destino = destino_sem_extensao.with_suffix(_extensao_dos_bytes(conteudo))
    destino.write_bytes(conteudo)
    return destino


def gerar(visual: str, cfg_img: dict, destino_sem_extensao: Path) -> Path:
    prompt = montar_prompt(visual, cfg_img)
    provedor = cfg_img.get("provedor", "fal")
    if provedor == "cloudflare":
        return _cloudflare(prompt, cfg_img, destino_sem_extensao)
    if provedor == "fal":
        modelo = cfg_img.get("modelo_fal", "fal-ai/flux/schnell")
        r = http("POST", f"https://fal.run/{modelo}",
                 json={"prompt": prompt, "image_size": {"width": 768, "height": 1344},
                       "num_images": 1, "enable_safety_checker": True},
                 headers={"Authorization": "Key " + chave("FAL_KEY")}, tentativas=2, timeout=300)
        dados = r.json()
        if any(dados.get("has_nsfw_concepts") or []):
            raise ErroAPI(f"A fal.ai bloqueou a imagem por segurança; reescreva o visual: {visual!r}")
        imgs = dados.get("images") or []
        if not imgs:
            raise ErroAPI(f"A fal.ai não devolveu imagem: {r.text[:300]}")
        img = http("GET", imgs[0]["url"], timeout=120)
        destino = destino_sem_extensao.with_suffix(_extensao(img.headers.get("content-type", "image/jpeg")))
        destino.write_bytes(img.content)
        return destino
    if provedor == "openai":
        r = http("POST", "https://api.openai.com/v1/images/generations",
                 json={"model": cfg_img.get("modelo_openai", "gpt-image-1"), "prompt": prompt,
                       "size": "1024x1536", "quality": cfg_img.get("qualidade_openai", "medium"), "n": 1},
                 headers={"Authorization": "Bearer " + chave("OPENAI_API_KEY")}, tentativas=2, timeout=300)
        destino = destino_sem_extensao.with_suffix(".png")
        destino.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
        return destino
    raise ErroAPI(f"Provedor de imagens '{provedor}' desconhecido; use 'cloudflare', 'fal' ou 'openai'.")
