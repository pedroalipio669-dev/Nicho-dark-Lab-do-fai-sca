"""Material sintético para testar a produção inteira sem chaves de API.

Gera imagens com o Pillow, uma "narração" e uma música com o ffmpeg e o tempo de cada palavra,
no formato que `python -m studio produzir --audio ... --tempos ...` espera, e uma "fala" sintética
para testar a sincronia (`produzir --audio` sem `--tempos`).
"""
from __future__ import annotations

import array
import json
import math
import random
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw

from studio import roteiro as rot, sincronia

CORES = [(28, 40, 70), (70, 30, 40), (30, 60, 50), (60, 50, 20), (40, 30, 70), (20, 55, 65), (65, 40, 25)]


def imagem(destino: Path, cor: tuple, rotulo: str, tamanho=(768, 1344)) -> None:
    w, h = tamanho
    img = Image.new("RGB", tamanho, cor)
    d = ImageDraw.Draw(img)
    clara = tuple(min(255, c + 45) for c in cor)
    for k in range(-h, w, 110):  # faixas diagonais deixam o movimento de câmera visível
        d.line([(k, 0), (k + h, h)], fill=clara, width=26)
    d.ellipse([w * 0.2, h * 0.3, w * 0.8, h * 0.3 + w * 0.6], outline=(235, 235, 235), width=12)
    d.text((40, 40), rotulo, fill=(255, 255, 255))
    img.save(destino)


def tempos(texto: str, por_palavra: float = 0.34, pausa: float = 0.04) -> list[dict]:
    palavras, t = [], 0.15
    for w in texto.split():
        palavras.append({"palavra": w, "inicio": round(t, 3), "fim": round(t + por_palavra, 3)})
        t += por_palavra + pausa + (0.25 if w.endswith((".", "?", "!")) else 0)
    return palavras


def tom(destino: Path, duracao: float, freq: int, volume: float = 0.5) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"sine=frequency={freq}:sample_rate=44100:duration={duracao:.3f}",
                    "-af", f"volume={volume}", "-c:a", "libmp3lame", "-q:a", "5", str(destino)], check=True)


def fala(texto: str, destino: Path, *, ritmo: float = 0.13, lentas: tuple = (), sem_pausa: tuple = (),
         pausa_extra: tuple = (), semente: int = 7, taxa: int = 16000) -> list[dict]:
    """Grava em `destino` (WAV) uma "fala" sintética do texto e devolve o tempo real de cada palavra.

    Cada sílaba vira um pulso de um tom com harmônicos (como uma vogal), cada letra que chia vira um
    chiado agudo curto, e há pausa depois de ponto (0,45 s) e de vírgula (0,25 s). Cada palavra dura
    conforme o tamanho dela, com até 15% de variação; as frases de número em `lentas` (0 = a primeira)
    saem 35% mais devagar. Depois das palavras de número em `sem_pausa`, a pontuação vira só uma micro-pausa
    (0,06 s, como na fala de verdade); depois das de `pausa_extra`, entra uma pausa de 0,2 s mesmo sem
    pontuação."""
    rnd = random.Random(semente)
    palavras = texto.split()
    pesos, sil, tipos = sincronia.medidas(palavras)
    periodo = taxa // 125  # tom de 125 Hz
    onda = [sum(math.sin(2 * math.pi * h * i / periodo) / h for h in range(1, 18)) for i in range(periodo)]
    maior = max(abs(v) for v in onda)
    amostras = [0.0] * int(0.3 * taxa)
    tempos, frase = [], 0
    for indice, (palavra, peso_, silabas_, tipo) in enumerate(zip(palavras, pesos, sil, tipos)):
        n = int(ritmo * peso_ * rnd.uniform(0.85, 1.15) * (1.35 if frase in lentas else 1.0) * taxa)
        ini, partes = len(amostras), max(round(silabas_), 1)
        for i in range(n):
            volume = 0.25 + 0.75 * math.sin(math.pi * (i * partes / n % 1.0)) ** 2
            amostras.append(0.5 * volume * onda[(ini + i) % periodo] / maior)
        meio = int(0.03 * taxa)
        for x in sincronia.fricativas(palavra):
            ruido = [rnd.gauss(0, 1) for _ in range(2 * meio + 2)]
            centro = ini + int(x * n)
            for k in range(2 * meio):  # segunda diferença do ruído: realça o agudo
                j = centro - meio + k
                if ini <= j < len(amostras):
                    amostras[j] = 0.15 * amostras[j] + 0.12 * (ruido[k + 2] - 2 * ruido[k + 1] + ruido[k])
        tempos.append({"palavra": palavra, "inicio": round(ini / taxa, 3), "fim": round(len(amostras) / taxa, 3)})
        frase += tipo == "fim"
        if indice in sem_pausa:  # sobra só uma micro-pausa, curta demais para contar como pausa
            pausa = 0.06
        else:
            pausa = {"fim": 0.45, "virgula": 0.25}.get(tipo, 0.2 if indice in pausa_extra else 0.0)
        amostras += [0.0] * int(pausa * taxa)
    amostras += [0.0] * int(0.5 * taxa)
    pcm = array.array("h", (int(max(-1.0, min(1.0, v)) * 32000) for v in amostras))
    with wave.open(str(destino), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(taxa)
        f.writeframes(pcm.tobytes())
    return tempos


def preparar(pasta: Path, base: Path, vid: str = "teste-sintetico") -> dict:
    """Cria em `pasta` um roteiro (a partir de `base`) com imagens locais, narração, tempos e música."""
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "img").mkdir(exist_ok=True)
    roteiro = rot.carregar(base)
    roteiro["id"] = vid
    for i, cena in enumerate(roteiro["cenas"], 1):
        if cena.get("mapa") is not None:
            continue  # mapas são desenhados de verdade: não dependem de chave nem de rede
        nome = f"img/cena_{i:02d}.png"
        imagem(pasta / nome, CORES[(i - 1) % len(CORES)], f"cena {i}")
        cena.pop("visual", None)
        cena["imagem"] = nome
    arq_roteiro = pasta / "roteiro.json"
    arq_roteiro.write_text(json.dumps(roteiro, ensure_ascii=False, indent=2), encoding="utf-8")
    palavras = tempos(rot.narracao(roteiro))
    arq_tempos = pasta / "tempos.json"
    arq_tempos.write_text(json.dumps(palavras, ensure_ascii=False), encoding="utf-8")
    narracao = pasta / "narracao.mp3"
    tom(narracao, palavras[-1]["fim"] + 0.2, 180)
    musica = pasta / "musica.mp3"
    tom(musica, 4.0, 440, 0.3)  # curta de propósito: a montagem precisa repetir a faixa
    return {"roteiro": arq_roteiro, "tempos": arq_tempos, "audio": narracao, "musica": musica,
            "palavras": palavras}
