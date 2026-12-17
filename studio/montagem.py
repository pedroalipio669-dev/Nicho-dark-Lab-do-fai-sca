"""Montagem do vídeo vertical com ffmpeg: cenas com movimento, narração, música e legendas."""
from __future__ import annotations

import os
import random
import subprocess
from pathlib import Path

from PIL import Image

from .config import ASSETS
from .util import ErroAPI

MOVIMENTOS = ("zoom_in", "pan_baixo", "zoom_out", "pan_cima")


def rodar(cmd: list, cwd: Path | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroAPI(f"{cmd[0]} falhou:\n{r.stderr[-1500:]}")
    return r


def duracao(caminho: Path) -> float:
    r = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", caminho])
    return float(r.stdout.strip())


def tempos_das_cenas(palavras: list[dict], palavras_por_cena: list[int], total: float) -> list[tuple[float, float]]:
    """Início e fim de cada cena: cada cena começa quando a narração chega à sua primeira palavra."""
    esperado = sum(palavras_por_cena)
    n = len(palavras)
    inicios, acumulado = [0.0], 0
    for k in palavras_por_cena[:-1]:
        acumulado += k
        idx = min(round(acumulado * n / esperado), n - 1) if esperado else 0
        inicios.append(max(palavras[idx]["inicio"] - 0.05, inicios[-1] + 0.3))
    return list(zip(inicios, inicios[1:] + [total]))


def clipe_de_imagem(imagem: Path, dur: float, destino: Path, cfg_video: dict, movimento: str) -> None:
    w, h, fps = cfg_video["largura"], cfg_video["altura"], cfg_video["fps"]
    quadros = max(int(round(dur * fps)), 1)
    sw, sh = int(w * 1.5) // 2 * 2, int(h * 1.5) // 2 * 2  # ampliar antes evita tremido no zoom
    z = 0.12
    centro_x, centro_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    expressoes = {
        "zoom_in": (f"1+{z}*on/{quadros}", centro_x, centro_y),
        "zoom_out": (f"{1 + z}-{z}*on/{quadros}", centro_x, centro_y),
        "pan_cima": (f"{1 + z}", centro_x, f"(ih-ih/zoom)*(1-on/{quadros})"),
        "pan_baixo": (f"{1 + z}", centro_x, f"(ih-ih/zoom)*on/{quadros}"),
    }
    zoom, x, y = expressoes[movimento]
    filtro = (f"scale={sw}:{sh}:force_original_aspect_ratio=increase,crop={sw}:{sh},"
              f"zoompan=z='{zoom}':x='{x}':y='{y}':d={quadros}:s={w}x{h}:fps={fps},format=yuv420p")
    rodar(["ffmpeg", "-y", "-loglevel", "error", "-i", imagem, "-vf", filtro, "-frames:v", quadros,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", fps, destino])


def clipe_de_video(video: Path, dur: float, destino: Path, cfg_video: dict) -> None:
    w, h, fps = cfg_video["largura"], cfg_video["altura"], cfg_video["fps"]
    rodar(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", video, "-t", f"{dur:.3f}",
           "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},format=yuv420p",
           "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", destino])


def clipe_parado(imagem: Path, dur: float, destino: Path, cfg_video: dict) -> None:
    """A imagem parada, sem movimento (o cartão da capa)."""
    w, h, fps = cfg_video["largura"], cfg_video["altura"], cfg_video["fps"]
    quadros = max(int(round(dur * fps)), 1)
    rodar(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", fps, "-i", imagem,
           "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p",
           "-frames:v", quadros, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", fps, destino])


def quadro(video: Path, destino: Path, segundo: float = 1.0) -> Path:
    """Um quadro de um vídeo, como imagem (para a capa de uma cena em vídeo)."""
    segundo = min(segundo, max(duracao(video) / 2, 0))
    rodar(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{segundo:.3f}", "-i", video, "-frames:v", "1", destino])
    return destino


def mascote_posicionado(imagens: list[Path], cfg_video: dict, pasta: Path) -> list[tuple[Path, int, int]]:
    """Cada pose do mascote na altura certa, com a posição do canto de cima à esquerda no vídeo.

    O mascote fica de pé logo acima da faixa das legendas (cabem duas linhas embaixo dele), do lado
    escolhido: longe dos botões das redes, que ficam à direita, da metade da tela para baixo, e do título e
    do nome do canal, que ficam no rodapé.
    """
    m = cfg_video.get("mascote") or {}
    lado = m.get("lado", "esquerda")
    if lado not in ("esquerda", "direita"):
        raise ErroAPI(f"[video.mascote] lado = \"{lado}\" no config.toml: use \"esquerda\" ou \"direita\".")
    w, h = cfg_video["largura"], cfg_video["altura"]
    alto = max(round(h * float(m.get("altura", 0.24))), 2)
    if m.get("base") is not None:  # fração da altura do vídeo onde ficam os pés
        base = round(h * float(m["base"]))
    else:
        base = h - cfg_video.get("margem_inferior_legenda", 600) - round(2.6 * cfg_video.get("tamanho_legenda", 88))
    margem = round(w * 0.03)
    saida = []
    for i, arq in enumerate(imagens):
        with Image.open(arq) as img:
            pose = img.convert("RGBA")
        largura = max(round(pose.width * alto / pose.height), 2)
        pose = pose.resize((largura, alto), Image.LANCZOS)
        destino = pasta / f"mascote_{i}.png"
        pose.save(destino)
        x = w - margem - largura if lado == "direita" else margem
        saida.append((destino, x, base - alto))
    return saida


def avisos_do_mascote(imagens: list[Path]) -> list[str]:
    """Avisa quando uma pose não tem fundo transparente: o mascote apareceria dentro de um retângulo."""
    avisos = []
    for arq in imagens:
        with Image.open(arq) as img:
            rgba = img.convert("RGBA")
        w, h = rgba.size
        if min(rgba.getpixel(p)[3] for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))) == 255:
            avisos.append(f"A imagem do mascote {Path(arq).name} não tem fundo transparente: ele aparece dentro de "
                          "um retângulo. Peça ao dono a versão em PNG com fundo transparente.")
    return avisos


def juntar(clipes: list[Path], destino: Path) -> None:
    lista = destino.with_suffix(".txt")
    lista.write_text("".join(f"file '{c.resolve()}'\n" for c in clipes), encoding="utf-8")
    rodar(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", destino])


def mixar_audio(narracao: Path, musica: Path | None, destino: Path, cfg_video: dict, total: float) -> None:
    """Narração + música que abaixa sozinha quando há fala, normalizada a -14 LUFS (padrão das redes).

    A narração ganha silêncio no fim até `total` (a sobra final e o cartão da capa).
    """
    normalizar = "loudnorm=I=-14:TP=-1.5:LRA=11"
    if musica:
        vol = cfg_video.get("volume_musica", 0.16)
        filtro = (f"[1:a]volume={vol}[m];[0:a]apad=whole_dur={total:.3f},asplit=2[n1][n2];"
                  "[m][n1]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[fundo];"
                  f"[n2][fundo]amix=inputs=2:duration=first:normalize=0,{normalizar}[a]")
        entradas = ["-i", narracao, "-stream_loop", "-1", "-i", musica]
    else:
        filtro = f"[0:a]apad=whole_dur={total:.3f},{normalizar}[a]"
        entradas = ["-i", narracao]
    rodar(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", filtro, "-map", "[a]",
           "-t", f"{total:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", destino])


def montar(pasta: Path, midias: list[Path], tipos: list[str], tempos: list[tuple[float, float]],
           narracao: Path, musica: Path | None, legendas: Path, cfg_video: dict, destino: Path,
           semente: str = "", gancho: tuple[Path, float] | None = None,
           mascote: list[Path] | None = None) -> Path:
    """Junta as cenas, a narração, a música e as legendas em `destino`.

    `gancho`: (imagem PNG transparente, fim em segundos), posta por cima do vídeo desde o primeiro quadro.
    `mascote`: as poses do mascote do canal (PNG transparentes), por cima das cenas e por baixo das legendas,
    uma pose por cena, em rodízio. Ele entra quando o gancho sai (ou no primeiro quadro) e some no cartão da
    capa, que vira a capa no TikTok e no Instagram.
    """
    tmp = pasta / "tmp"
    tmp.mkdir(exist_ok=True)
    movimentos = list(MOVIMENTOS)
    random.Random(semente).shuffle(movimentos)  # cada vídeo com uma ordem de movimentos diferente
    clipes = []
    for i, ((ini, fim), midia, tipo) in enumerate(zip(tempos, midias, tipos)):
        clipe = tmp / f"clipe_{i:02d}.mp4"
        if tipo == "video":
            clipe_de_video(midia, fim - ini, clipe, cfg_video)
        elif tipo == "capa":
            clipe_parado(midia, fim - ini, clipe, cfg_video)
        else:
            clipe_de_imagem(midia, fim - ini, clipe, cfg_video, movimentos[i % len(movimentos)])
        clipes.append(clipe)
    total = tempos[-1][1]
    juntar(clipes, tmp / "visual.mp4")
    mixar_audio(narracao, musica, tmp / "audio.m4a", cfg_video, total)
    fontes = os.path.relpath(ASSETS / "fontes", pasta).replace("\\", "/")
    legenda = f"ass={legendas.name}:fontsdir={fontes}"
    entradas = ["-i", "tmp/visual.mp4", "-i", "tmp/audio.m4a"]
    camadas, atual, n, inicio_mascote = [], "[0:v]", 2, 0.0
    if gancho:
        imagem, fim = gancho
        entradas += ["-loop", "1", "-framerate", cfg_video["fps"], "-t", f"{fim:.3f}", "-i",
                     os.path.relpath(imagem, pasta)]
        camadas.append(f"{atual}[{n}:v]overlay=0:0:eof_action=pass[gancho]")
        atual, n, inicio_mascote = "[gancho]", n + 1, fim
    if mascote:
        cenas = [(max(ini, inicio_mascote), fim) for (ini, fim), tipo in zip(tempos, tipos) if tipo != "capa"]
        poses = mascote_posicionado(mascote, cfg_video, tmp)
        # sobe e desce de leve (0,6% da altura, a cada 2,4 s), para não parecer colado na imagem
        balanca = (cfg_video.get("mascote") or {}).get("balanco", True)
        amplitude = max(round(cfg_video["altura"] * 0.006), 1)
        for j, (arq, x, y) in enumerate(poses):
            janelas = [(a, b) for k, (a, b) in enumerate(cenas) if k % len(poses) == j and b > a]
            if not janelas:
                continue
            quando = "+".join(f"gte(t,{a:.3f})*lt(t,{b:.3f})" for a, b in janelas)
            altura_y = f"{y}+{amplitude}*sin(2*PI*t/2.4)" if balanca else f"{y}"
            entradas += ["-loop", "1", "-framerate", cfg_video["fps"], "-t", f"{total:.3f}", "-i",
                         os.path.relpath(arq, pasta)]
            camadas.append(f"{atual}[{n}:v]overlay=x={x}:y='{altura_y}':enable='{quando}':eof_action=pass[mascote{j}]")
            atual, n = f"[mascote{j}]", n + 1
    if camadas:  # as legendas vão por cima de tudo
        filtro = ["-filter_complex", ";".join(camadas + [f"{atual}{legenda}[v]"]), "-map", "[v]"]
    else:
        filtro = ["-vf", legenda, "-map", "0:v"]
    rodar(["ffmpeg", "-y", "-loglevel", "error", *entradas, *filtro, "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
           # teto de 8 Mb/s (o que o YouTube recomenda para 1080p): um vídeo de 90 s fica abaixo de 100 MB,
           # o máximo de um envio ao Buffer
           "-maxrate", "8M", "-bufsize", "16M",
           "-r", cfg_video["fps"], "-c:a", "copy", "-shortest", "-movflags", "+faststart", destino.name], cwd=pasta)
    return destino
