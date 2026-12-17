"""Montagem do vídeo vertical com ffmpeg: cenas com movimento, narração, música e legendas."""
from __future__ import annotations

import os
import random
import subprocess
import tempfile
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


def rodar_com_camada(cmd: list, camada, cwd: Path) -> None:
    """Roda o ffmpeg mandando os quadros da camada pela entrada padrão, enquanto ele monta o vídeo."""
    with tempfile.TemporaryFile() as erros:
        proc = subprocess.Popen([str(c) for c in cmd], cwd=cwd, stdin=subprocess.PIPE,
                                stdout=subprocess.DEVNULL, stderr=erros)
        try:
            for quadro in camada.quadros():
                proc.stdin.write(quadro)
        except BrokenPipeError:  # o ffmpeg parou de ler: o código de saída diz se foi erro
            pass
        finally:
            try:
                proc.stdin.close()
            except BrokenPipeError:
                pass
            proc.wait()
        if proc.returncode != 0:
            erros.seek(0)
            raise ErroAPI(f"ffmpeg falhou:\n{erros.read().decode('utf-8', 'replace')[-1500:]}")


def montar(pasta: Path, midias: list[Path], tipos: list[str], tempos: list[tuple[float, float]],
           narracao: Path, musica: Path | None, legendas: Path | None, cfg_video: dict, destino: Path,
           semente: str = "", gancho: tuple[Path, float] | None = None, camada=None) -> Path:
    """Junta as cenas, a narração, a música e as legendas em `destino`.

    `gancho`: (imagem PNG transparente, fim em segundos), posta por cima do vídeo desde o primeiro quadro.
    `camada`: a camada do canal (`camada.Camada`: faixa escura, balões de fala e mascote), desenhada quadro
    a quadro por cima das cenas. `legendas`: o arquivo .ass das legendas em faixa, por cima de tudo (None
    quando as legendas vão nos balões da camada).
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
    entradas = ["-i", "tmp/visual.mp4", "-i", "tmp/audio.m4a"]
    camadas, atual, n = [], "[0:v]", 2
    if gancho:
        imagem, fim = gancho
        entradas += ["-loop", "1", "-framerate", cfg_video["fps"], "-t", f"{fim:.3f}", "-i",
                     os.path.relpath(imagem, pasta)]
        camadas.append(f"{atual}[{n}:v]overlay=0:0:eof_action=pass[gancho]")
        atual, n = "[gancho]", n + 1
    if camada is not None and camada.vazia():
        camada = None
    if camada is not None:  # os quadros chegam pela entrada padrão, desenhados enquanto o ffmpeg monta
        entradas += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{camada.w}x{camada.altura}",
                     "-framerate", cfg_video["fps"], "-i", "pipe:0"]
        camadas.append(f"{atual}[{n}:v]overlay=0:{camada.y0}:eof_action=pass[camada]")
        atual, n = "[camada]", n + 1
    if legendas:  # as legendas em faixa vão por cima de tudo
        camadas.append(f"{atual}ass={legendas.name}:fontsdir={fontes}[legendas]")
        atual = "[legendas]"
    filtro = ["-filter_complex", ";".join(camadas), "-map", atual] if camadas else ["-map", "0:v"]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *entradas, *filtro, "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
           # teto de 8 Mb/s (o que o YouTube recomenda para 1080p): um vídeo de 90 s fica abaixo de 100 MB,
           # o máximo de um envio ao Buffer
           "-maxrate", "8M", "-bufsize", "16M",
           "-r", cfg_video["fps"], "-c:a", "copy", "-shortest", "-movflags", "+faststart", destino.name]
    if camada is not None:
        rodar_com_camada(cmd, camada, pasta)
    else:
        rodar(cmd, cwd=pasta)
    return destino
