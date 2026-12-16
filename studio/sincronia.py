"""Tempo de cada palavra de uma narração própria (o MP3 que o dono manda), sem API e sem custo.

Serve para `python -m studio produzir <roteiro> --audio narracao.mp3`: a ElevenLabs pela API devolve o
tempo de cada palavra, mas um MP3 pronto não traz isso, e as legendas e as trocas de cena precisam dele.

Como funciona:
1. O ffmpeg acha as pausas do áudio. Entre duas pausas fica um trecho de fala.
2. Em cada trecho, mede a duração, os picos de volume da voz (mais ou menos um por sílaba) e a hora de
   cada chiado (s, ç, z, x, ch, j, f).
3. Uma programação dinâmica escolhe que palavras do texto caem em cada trecho, somando o quanto cada
   escolha é improvável:
   - a duração do trecho contra a esperada pelas sílabas e letras das palavras;
   - os picos contra as sílabas;
   - os chiados contra as letras que chiam, na ordem e na hora previstas;
   - a pausa no fim do trecho: depois de ponto ela costuma ser longa, depois de vírgula é média, e entre
     palavras sem pontuação é rara e curta.
4. Dentro de cada trecho, cada palavra ganha um tempo proporcional ao seu tamanho.

Os números do modelo saíram de 4 narrações com o tempo de cada palavra conhecido (2 da ElevenLabs, com o
tempo exato, e 2 da voz do canal, alinhadas a elas), em 2026-12-05. Nelas, toda troca de cena caiu a no
máximo 0,07 s da certa, e mudar qualquer um dos números em 30% não piorou isso.
"""
from __future__ import annotations

import array
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from .montagem import duracao
from .util import ErroAPI

PAUSA_MIN = 0.12      # s: silêncio mais curto que conta como pausa
ABAIXO_DO_PICO = 35   # dB abaixo do pico do áudio: daí para baixo é silêncio
PONTUACAO = ".,!?;:…"
FIM_DE_FRASE = ".!?…"
VOGAIS = "aeiouáéíóúâêôãõàü"

# Modelo (ver o começo do arquivo)
LETRAS = 0.12          # peso de cada letra, somado às sílabas, na duração esperada da palavra
JUNCAO = 0.5           # sílaba que some quando uma palavra acaba em vogal e a seguinte começa com vogal
MICROPAUSA = 1.0       # pontuação sem pausa no áudio ainda toma o tempo de uma sílaba
DUR_SIGMA, DUR_SIGMA_ABS = 0.10, 0.06  # erro da duração esperada de um trecho: em log, mais um fixo (s)
PICOS_SIGMA, PICOS_DESVIO = 0.12, 0.03  # erro (em log) dos picos de volume contra as sílabas
# chiado previsto pelo texto contra o chiado achado no áudio: erro na hora (s), chance de não aparecer e
# chiados que sobram (por segundo de fala)
CHIADO_SIGMA, CHIADO_PERDA, CHIADO_SOBRA = 0.09, 0.10, 0.25
CHIADO_LIMIAR = -4.5   # dB: agudo (acima de 4 kHz) contra a faixa das vogais; acima disso, é chiado
GRAUS = 5.0            # caudas pesadas (t de Student): uma frase dita mais devagar não derruba o resto
# pontuação antes da pausa: chance de haver pausa ali, mediana e espalhamento (log) da duração da pausa
PAUSAS = {"fim": (0.97, 0.44, 0.33), "virgula": (0.67, 0.24, 0.38), "nada": (0.018, 0.16, 0.28)}
PODA = 40.0            # descarta caminhos que já custam muito mais que o melhor (só para acelerar)
# Custo médio por trecho acima disso: o áudio não é a narração do texto. Nos testes, o par certo ficou
# entre -2,7 e -1,4; o texto de outro vídeo deu +5 e o texto sem uma cena, +1,6.
LIMITE_MEDIO = 0.0
LIMITE_TRECHO = 14.0   # um trecho com custo acima disso vira aviso para conferir a legenda ali

UNIDADES = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze",
            "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
DEZENAS = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
CENTENAS = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos",
            "oitocentos", "novecentos"]
SIMBOLOS = {"%": "por cento", "km²": "quilômetros quadrados", "m²": "metros quadrados", "km": "quilômetros",
            "m": "metros", "°": "graus", "ºc": "graus", "°c": "graus", "º": "", "ª": "", "h": "horas",
            "x": "vezes", "mil": "mil", "mi": "milhões", "bi": "bilhões"}


class AudioNaoBate(ErroAPI):
    """O áudio não parece ser a narração do texto do roteiro."""


# --- texto -------------------------------------------------------------------------------------

def _ate_mil(n: int) -> str:
    if n < 20:
        return UNIDADES[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DEZENAS[d] + (f" e {UNIDADES[u]}" if u else "")
    if n == 100:
        return "cem"
    c, resto = divmod(n, 100)
    return CENTENAS[c] + (f" e {_ate_mil(resto)}" if resto else "")


def por_extenso(n: int) -> str:
    """Número inteiro por extenso (só para contar sílabas e chiados)."""
    grupos = []
    for valor, singular, plural in ((10 ** 9, "bilhão", "bilhões"), (10 ** 6, "milhão", "milhões"),
                                    (1000, "mil", "mil"), (1, "", "")):
        q, n = divmod(n, valor)
        if q:
            nome = singular if q == 1 else plural
            texto = nome if valor == 1000 and q == 1 else f"{por_extenso(q) if q >= 1000 else _ate_mil(q)} {nome}"
            grupos.append((q, texto.strip()))
    if not grupos:
        return UNIDADES[0]
    # "mil e trezentos", "dois mil e oito", mas "mil novecentos e treze"
    ultimo = grupos[-1][0]
    juntar = " e " if ultimo < 100 or ultimo % 100 == 0 else " "
    return " ".join(g for _, g in grupos[:-1]) + (juntar if len(grupos) > 1 else "") + grupos[-1][1]


def falado(palavra: str) -> str:
    """Como a palavra soa, em minúsculas: números por extenso e símbolos em palavras."""
    p = palavra.strip(PONTUACAO + "\"'()[]«»“”‘’—–-").lower()
    if p in SIMBOLOS and p not in ("x", "h", "m"):
        return SIMBOLOS[p]
    m = re.fullmatch(r"(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(\D*)", p)
    if not m:  # número no meio da palavra (1/3, 10h30): cada número por extenso
        return re.sub(r"\d+", lambda x: f" {por_extenso(int(x.group()))} ", p).strip()
    texto = por_extenso(int(m.group(1).replace(".", "")))
    if m.group(2):
        texto += " vírgula " + " ".join(UNIDADES[int(c)] for c in m.group(2))
    resto = m.group(3).strip()
    return f"{texto} {SIMBOLOS.get(resto, resto)}".strip()


def silabas(texto: str) -> int:
    """Sílabas aproximadas: grupos de vogais, contando hiato quando há í ou ú acentuado."""
    t = re.sub(r"([qg])u(?=[eiéêí])", r"\1", texto.lower())  # que, qui, gue, gui: o u não soa
    total = 0
    for grupo in re.findall(r"[aeiouáéíóúâêôãõàüy]+", t):
        n = 1 + sum(1 for c in grupo[1:] if c in "íú") + (1 if grupo[0] in "íú" and len(grupo) > 1 else 0)
        total += n + (1 if len(grupo) >= 3 else 0)
    return total


def fricativas(palavra: str) -> list[float]:
    """Onde a palavra deve chiar no áudio (0 = começo, 1 = fim): s, ss, ç, z, x, ch, j, f, e c ou g antes
    de e ou i."""
    f = re.sub(r"ss|s?c(?=[eiéêí])|xc|sç|ch|g(?=[eiéêí])", "S", falado(palavra))
    return [(m.start() + 0.5) / len(f) for m in re.finditer(r"[Sszçxjf]", f)]


def _tipo(palavra: str) -> str:
    """A pontuação depois da palavra: fim de frase, vírgula (ou parecida) ou nada."""
    if palavra.strip("—–-") == "":  # travessão solto costuma virar pausa, como a vírgula
        return "virgula"
    final = palavra.rstrip("\"'”’)»")[-1:]
    return "fim" if final in FIM_DE_FRASE else ("virgula" if final in PONTUACAO else "nada")


def medidas(palavras: list[str]) -> tuple[list[float], list[float], list[str]]:
    """Para cada palavra: peso (duração esperada, em sílabas), sílabas e a pontuação depois dela."""
    faladas = [falado(p) for p in palavras]
    tipos = [_tipo(p) for p in palavras]
    sil = [float(sum(silabas(x) for x in f.split())) for f in faladas]
    for i in range(len(palavras) - 1):  # "de oito" soa como "doito"
        a, b = faladas[i], faladas[i + 1]
        if tipos[i] == "nada" and a and b and a[-1] in VOGAIS and b.lstrip("h")[:1] in VOGAIS:
            sil[i] = max(sil[i] - JUNCAO, 0.5)
    letras = [sum(1 for c in unicodedata.normalize("NFD", f) if c.isalpha()) for f in faladas]
    pesos = [max(s + LETRAS * n, 0.2) for s, n in zip(sil, letras)]
    return pesos, sil, tipos


# --- áudio -------------------------------------------------------------------------------------

def _ffmpeg(args: list, binario: bool = False):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, args)], capture_output=True,
                       text=not binario)
    if r.returncode != 0:
        erro = r.stderr if not binario else r.stderr.decode("utf-8", "replace")
        raise ErroAPI(f"O ffmpeg não conseguiu ler o áudio:\n{erro.strip()[-800:]}")
    return r


def _amostras(pcm: bytes) -> array.array:
    x = array.array("h")
    x.frombytes(pcm[: len(pcm) // 2 * 2])
    if sys.byteorder == "big":
        x.byteswap()
    return x


def trechos_de_fala(audio: Path) -> list[tuple[float, float]]:
    """Início e fim (s) de cada trecho de fala contínua, separados por pausas de pelo menos PAUSA_MIN."""
    vol = _ffmpeg(["-i", audio, "-af", "volumedetect", "-f", "null", "-"]).stderr
    pico = re.search(r"max_volume: (-?[\d.]+) dB", vol)
    limiar = (float(pico.group(1)) if pico else 0.0) - ABAIXO_DO_PICO
    saida = _ffmpeg(["-i", audio, "-af", f"silencedetect=noise={limiar:.1f}dB:d={PAUSA_MIN}", "-f", "null", "-"]).stderr
    total = duracao(audio)
    inicios = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", saida)]
    fins = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", saida)]
    fins += [total] * (len(inicios) - len(fins))  # silêncio até o fim do arquivo
    trechos, cursor = [], 0.0
    for a, b in zip(inicios, fins):
        if a - cursor > 0.02:
            trechos.append((cursor, a))
        cursor = max(cursor, b)
    if total - cursor > 0.02:
        trechos.append((cursor, total))
    return trechos


def envelope(audio: Path, taxa: int = 8000) -> list[float]:
    """Volume (dB) a cada 10 ms, na faixa da voz em que as vogais se destacam."""
    pcm = _ffmpeg(["-v", "error", "-i", audio, "-af", "highpass=f=300,lowpass=f=2500", "-ac", "1", "-ar", taxa,
                   "-f", "s16le", "-"], binario=True).stdout
    x = _amostras(pcm)
    q = taxa // 100
    db = [10 * math.log10(sum(v * v for v in x[i:i + q]) / q + 1.0) for i in range(0, len(x) - q + 1, q)]
    return [sum(db[max(0, i - 1):i + 2]) / len(db[max(0, i - 1):i + 2]) for i in range(len(db))]


def contar_picos(env: list[float], ini: float, fim: float, vale: float = 2.0, piso: float = 25.0) -> int:
    """Picos de volume (mais ou menos um por sílaba) num trecho de fala."""
    seg = env[int(ini * 100):int(fim * 100) + 1]
    if len(seg) < 3:
        return 0
    topo = max(seg)
    aceitos: list[int] = []
    for i in range(1, len(seg) - 1):
        if not (seg[i] >= seg[i - 1] and seg[i] > seg[i + 1] and seg[i] >= topo - piso):
            continue
        if aceitos and min(seg[aceitos[-1]], seg[i]) - min(seg[aceitos[-1]:i + 1]) < vale:
            if seg[i] > seg[aceitos[-1]]:
                aceitos[-1] = i
            continue
        aceitos.append(i)
    return len(aceitos)


def chiados(audio: Path, taxa: int = 16000) -> list[float]:
    """Meio (s) de cada chiado do áudio: trechos de pelo menos 30 ms em que o agudo domina."""
    filtro = ("[0:a]aformat=channel_layouts=mono,asplit=2[a][b];[a]highpass=f=4000,highpass=f=4000[h];"
              "[b]highpass=f=100,lowpass=f=2500,lowpass=f=2500[l];[h][l]amerge=inputs=2")
    pcm = _ffmpeg(["-v", "error", "-i", audio, "-filter_complex", filtro, "-ar", taxa, "-f", "s16le", "-"],
                  binario=True).stdout
    x = _amostras(pcm[: len(pcm) // 4 * 4])
    q = taxa // 100
    razao, volume = [], []
    for i in range(0, len(x) // 2 - q + 1, q):
        bloco = x[2 * i:2 * (i + q)]
        alto = sum(v * v for v in bloco[0::2]) / q + 1.0
        baixo = sum(v * v for v in bloco[1::2]) / q + 1.0
        razao.append(10 * math.log10(alto / baixo))
        volume.append(10 * math.log10(alto + baixo))
    if not volume:
        return []
    topo = max(volume)
    ligado = [r > CHIADO_LIMIAR and v > topo - 40 for r, v in zip(razao, volume)]
    blocos: list[tuple[int, int]] = []
    i = 0
    while i < len(ligado):
        if not ligado[i]:
            i += 1
            continue
        j = i
        while j < len(ligado) and ligado[j]:
            j += 1
        if j - i >= 3:
            if blocos and i - blocos[-1][1] <= 2:  # buraco de até 20 ms: é o mesmo chiado
                blocos[-1] = (blocos[-1][0], j)
            else:
                blocos.append((i, j))
        i = j
    return [(a + b) / 200 for a, b in blocos]


def medir(audio: Path) -> tuple[list[tuple[float, float]], list[int], list[list[float]]]:
    """Trechos de fala do áudio, com os picos de volume e a hora dos chiados de cada um."""
    audio = Path(audio)
    trechos = trechos_de_fala(audio)
    if not trechos:
        raise AudioNaoBate(f"Não achei fala no áudio {audio.name}.")
    env = envelope(audio)
    meios = chiados(audio)
    return (trechos, [contar_picos(env, a, b) for a, b in trechos],
            [[m for m in meios if a <= m <= b] for a, b in trechos])


# --- alinhamento -------------------------------------------------------------------------------

def _t(z: float) -> float:
    """Custo (menos log da chance) de um desvio de z vezes o espalhamento, com caudas pesadas."""
    return (GRAUS + 1) / 2 * math.log(1 + z * z / GRAUS)


def _custo_pausa(tipo: str, pausa: float) -> float:
    chance, mediana, espalhamento = PAUSAS[tipo]
    return -math.log(chance) + math.log(espalhamento) + _t(math.log(pausa / mediana) / espalhamento)


def alinhar_trechos(palavras: list[str], trechos: list[tuple[float, float]], picos: list[int] | None = None,
                    chiados_por_trecho: list[list[float]] | None = None
                    ) -> tuple[list[dict], list[tuple[int, int, int, float]]]:
    """Escolhe as palavras de cada trecho de fala e dá a cada uma o seu tempo.

    Devolve o tempo de cada palavra ({"palavra", "inicio", "fim"}) e, para cada trecho, (trecho,
    primeira palavra, fim exclusivo, custo); um trecho sem palavra tem primeira == fim."""
    n, k = len(palavras), len(trechos)
    if not n:
        raise ValueError("O roteiro não tem narração.")
    pesos, sil, tipos = medidas(palavras)
    acum_peso, acum_sil, acum_pont, acum_sem = [0.0], [0.0], [0], [0.0]
    for i in range(n):
        acum_peso.append(acum_peso[-1] + pesos[i])
        acum_sil.append(acum_sil[-1] + sil[i])
        acum_pont.append(acum_pont[-1] + (tipos[i] != "nada"))
        acum_sem.append(acum_sem[-1] - math.log(1 - PAUSAS[tipos[i]][0]))  # pontuação sem pausa no áudio
    duracoes = [b - a for a, b in trechos]
    corte = {t: [_custo_pausa(t, max(trechos[j + 1][0] - trechos[j][1], 0.01)) for j in range(k - 1)]
             for t in PAUSAS}
    # onde o texto deve chiar, em unidades contadas do começo do texto (com as micro-pausas)
    inicio_u = [acum_peso[i] + MICROPAUSA * acum_pont[i] for i in range(n + 1)]
    pos_fric: list[float] = []
    primeira_fric = []
    for i, p in enumerate(palavras):
        primeira_fric.append(len(pos_fric))
        pos_fric += [inicio_u[i] + x * pesos[i] for x in fricativas(p)]
    primeira_fric.append(len(pos_fric))
    casa = -math.log(1 - CHIADO_PERDA) + math.log(CHIADO_SIGMA * math.sqrt(2 * math.pi))
    perde, sobra = -math.log(CHIADO_PERDA), -math.log(CHIADO_SOBRA)
    janela = CHIADO_SIGMA * 4.5

    def unidades(a: int, b: int) -> float:
        return acum_peso[b] - acum_peso[a] + MICROPAUSA * (acum_pont[b - 1] - acum_pont[a])

    def custo_trecho(j: int, a: int, b: int, ritmo: float) -> float:
        """Custo de as palavras a..b-1 serem o trecho j (menos log da chance, somando os sinais)."""
        d, u = duracoes[j], unidades(a, b)
        esperado = ritmo * u
        espalhamento = math.sqrt(DUR_SIGMA ** 2 + (DUR_SIGMA_ABS / esperado) ** 2)
        c = math.log(espalhamento) + _t(math.log(d / esperado) / espalhamento)
        if picos is not None:
            c += _t((math.log((picos[j] + 1) / (acum_sil[b] - acum_sil[a] + 1)) - PICOS_DESVIO) / PICOS_SIGMA)
        if chiados_por_trecho is not None:
            # casa, em ordem, os chiados previstos com os do áudio, do jeito mais barato: cada um casa com
            # um chiado perto, ou fica sem par (previsto que não apareceu, chiado que sobrou)
            vistos = chiados_por_trecho[j]
            escala = d / u
            origem = trechos[j][0] - inicio_u[a] * escala
            linha = [v * sobra for v in range(len(vistos) + 1)]
            for f in range(primeira_fric[a], primeira_fric[b]):
                previsto = origem + pos_fric[f] * escala
                nova = [linha[0] + perde]
                for v, visto in enumerate(vistos):
                    melhor = min(linha[v + 1] + perde, nova[v] + sobra)
                    dt = previsto - visto
                    if -janela < dt < janela:
                        melhor = min(melhor, linha[v] + casa + _t(dt / CHIADO_SIGMA))
                    nova.append(melhor)
                linha = nova
            c += linha[-1]
        c += acum_sem[b - 1] - acum_sem[a]
        if b < n:
            c += corte[tipos[b - 1]][j]
        return c

    # ritmo (segundos por unidade): começa pela média do áudio e se ajusta ao alinhamento achado
    ritmo = sum(duracoes) / (acum_peso[n] + MICROPAUSA * max(acum_pont[n] - k, 0))
    inf = float("inf")
    for _ in range(3):
        custo = [[inf] * (n + 1) for _ in range(k + 1)]
        volta = [[0] * (n + 1) for _ in range(k + 1)]
        custo[0][0] = 0.0
        for j in range(k):
            d = duracoes[j]
            limite = min(custo[j]) + PODA
            vazio = 1.0 + 30.0 * max(d - 0.08, 0.0)  # trecho sem palavra (respiração, estalo): só se for curtinho
            for a in range(n + 1):
                base = custo[j][a]
                if base > limite:
                    continue
                if base + vazio < custo[j + 1][a]:
                    custo[j + 1][a], volta[j + 1][a] = base + vazio, a
                fins = range(a + 1, n + 1) if j < k - 1 else ([n] if a < n else [])
                for b in fins:  # o último trecho fica com o que sobrou do texto
                    c = base + custo_trecho(j, a, b, ritmo)
                    if c < custo[j + 1][b]:
                        custo[j + 1][b], volta[j + 1][b] = c, a
                    if ritmo * unidades(a, b) > 4 * d + 1:
                        break
        grupos, b = [], n
        for j in range(k, 0, -1):
            a = volta[j][b]
            grupos.append((j - 1, a, b, custo[j][b] - custo[j - 1][a]))
            b = a
        grupos.reverse()
        cheios = [(j, a, b) for j, a, b, _ in grupos if b > a]
        novo = sum(duracoes[j] for j, _, _ in cheios) / sum(unidades(a, b) for _, a, b in cheios)
        if abs(novo / ritmo - 1) < 0.005:
            break
        ritmo = novo

    tempos: list[dict] = [{} for _ in range(n)]
    for j, a, b, _ in grupos:
        if a == b:
            continue
        ini, fim = trechos[j]
        partes = [pesos[i] + (MICROPAUSA if tipos[i] != "nada" and i < b - 1 else 0.0) for i in range(a, b)]
        escala, cursor = (fim - ini) / sum(partes), ini
        for i, w in zip(range(a, b), partes):
            fala = pesos[i] * escala  # a micro-pausa depois da pontuação fica fora da palavra
            tempos[i] = {"palavra": palavras[i], "inicio": round(cursor, 3), "fim": round(cursor + fala, 3)}
            cursor += w * escala
    return tempos, grupos


def _minutos(s: float) -> str:
    return f"{int(s // 60)}:{int(s % 60):02d}"


def alinhar(audio: Path, texto: str) -> tuple[list[dict], list[str]]:
    """Tempo de cada palavra do texto (separadas por espaço, como nas legendas) dentro do áudio, e avisos
    para a revisão. Para com AudioNaoBate se o áudio não parecer a narração do texto."""
    palavras = texto.split()
    trechos, picos, chiados_por_trecho = medir(Path(audio))
    tempos, grupos = alinhar_trechos(palavras, trechos, picos, chiados_por_trecho)
    medio = sum(c for *_, c in grupos) / len(grupos)
    if medio > LIMITE_MEDIO:
        raise AudioNaoBate(
            f"O áudio {Path(audio).name} não parece ser a narração deste roteiro (as pausas, a duração e os "
            f"sons não batem com o texto; nota {medio:.1f}, o normal é abaixo de {LIMITE_MEDIO:.0f}). Confira se "
            "o MP3 é do vídeo certo e se o texto não mudou depois da gravação.")
    avisos = []
    for j, a, b, c in grupos:
        if b > a and c > LIMITE_TRECHO:
            trecho = " ".join(palavras[a:b])
            trecho = trecho if len(trecho) <= 60 else trecho[:57] + "..."
            avisos.append(f"Legenda: confira em {_minutos(trechos[j][0])} (\"{trecho}\"): ali o áudio e o texto "
                          "não batem bem.")
    return tempos, avisos
