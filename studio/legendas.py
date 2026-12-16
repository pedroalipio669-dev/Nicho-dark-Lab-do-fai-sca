"""Legendas no estilo dos Shorts: poucas palavras por vez, com a palavra falada em destaque."""
from __future__ import annotations

from pathlib import Path

PONTUACAO = tuple(".,!?;:…")


def blocos(palavras: list[dict], max_palavras: int = 3, max_caracteres: int = 16) -> list[list[dict]]:
    """Agrupa as palavras em blocos curtos, quebrando também na pontuação."""
    saida, atual = [], []
    for p in palavras:
        candidato = atual + [p]
        texto = " ".join(x["palavra"] for x in candidato)
        if atual and (len(candidato) > max_palavras or len(texto) > max_caracteres):
            saida.append(atual)
            atual = [p]
        else:
            atual = candidato
        if atual and atual[-1]["palavra"].endswith(PONTUACAO):
            saida.append(atual)
            atual = []
    if atual:
        saida.append(atual)
    return saida


def tempo_ass(segundos: float) -> str:
    cs = max(int(round(segundos * 100)), 0)
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _bgr(hex_rgb: str) -> str:
    h = hex_rgb.lstrip("#").upper()
    return h[4:6] + h[2:4] + h[0:2]


def cor_estilo(hex_rgb: str) -> str:
    """'#FFD400' -> '&H0000D4FF' (o ASS usa alfa + azul, verde, vermelho)."""
    return f"&H00{_bgr(hex_rgb)}"


def cor_inline(hex_rgb: str) -> str:
    return f"&H{_bgr(hex_rgb)}&"


def _limpar(texto: str) -> str:
    return texto.replace("\\", "/").replace("{", "(").replace("}", ")")


def gerar_ass(palavras: list[dict], cfg_video: dict, destino: Path, desde: float = 0.0) -> int:
    """Escreve o arquivo .ass e devolve quantos eventos de legenda foram criados.

    As palavras que começam antes de `desde` ficam sem legenda: com o gancho, a pergunta da cena 1 já
    está escrita inteira na tela.
    """
    palavras = [p for p in palavras if p["inicio"] >= desde]
    largura, altura = cfg_video["largura"], cfg_video["altura"]
    fonte = cfg_video.get("fonte", "Inter Display Black")
    tamanho = cfg_video.get("tamanho_legenda", 88)
    base = cfg_video.get("cor_legenda", "#FFFFFF")
    destaque = cor_inline(cfg_video.get("cor_destaque", "#FFD400"))
    margem = cfg_video.get("margem_inferior_legenda", 600)
    maiusculas = cfg_video.get("legenda_maiusculas", True)
    cabecalho = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {largura}\nPlayResY: {altura}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
        "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Legenda,{fonte},{tamanho},{cor_estilo(base)},&H000000FF,&H00000000,&H80000000,"
        f"0,0,0,0,100,100,0,0,1,7,3,2,80,80,{margem},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    eventos = []
    grupos = blocos(palavras)
    for g, bloco in enumerate(grupos):
        proximo = grupos[g + 1][0]["inicio"] if g + 1 < len(grupos) else None
        textos = [_limpar(p["palavra"]).upper() if maiusculas else _limpar(p["palavra"]) for p in bloco]
        for i, p in enumerate(bloco):
            ini = p["inicio"]
            if i + 1 < len(bloco):
                fim = bloco[i + 1]["inicio"]
            else:
                fim = p["fim"] + 0.3
                if proximo is not None:
                    fim = min(fim, proximo)
            fim = max(fim, ini + 0.05)
            partes = [f"{{\\c{destaque}}}{t}{{\\c{cor_inline(base)}}}" if j == i else t
                      for j, t in enumerate(textos)]
            eventos.append(f"Dialogue: 0,{tempo_ass(ini)},{tempo_ass(fim)},Legenda,,0,0,0,,{' '.join(partes)}")
    destino.write_text(cabecalho + "\n".join(eventos) + "\n", encoding="utf-8")
    return len(eventos)
