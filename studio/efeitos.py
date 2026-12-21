"""Efeitos sonoros sintetizados e a mixagem do modo animação, como no kit do Lab do Faísca.

Nenhum arquivo de som: cada efeito é gerado aqui (bipes, varreduras, estalos, chiados...) e posto no
instante certo. Sem música. A voz fica sempre na frente: os efeitos baixam quando ela fala (ducking), e
o resultado passa por um limitador e pela normalização de volume das redes (-14 LUFS).

Os efeitos de cada vídeo vêm da função `sons(por)` do módulo do vídeo, com as funções daqui.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np

from .util import ErroAPI

SR = 44100
VOZ_REFERENCIA_DB = -21.6  # volume da fala na narração do kit (média dos trechos com voz)
rng = np.random.default_rng(127)


def reiniciar(semente: int = 127) -> None:
    """Volta o sorteio dos ruídos ao começo: o mesmo vídeo sempre sai com os mesmos sons."""
    global rng
    rng = np.random.default_rng(semente)


# ---------------------------------------------------------------- filtros e envelopes
def lp(x, fc):
    """Passa-baixa de um polo (o mesmo do kit), em listas do Python, que são mais rápidas que o numpy aqui."""
    a = math.exp(-2 * math.pi * fc / SR)
    b = 1 - a
    s = 0.0
    y = []
    for v in np.asarray(x, np.float64).tolist():
        s = b * v + a * s
        y.append(s)
    return np.array(y, dtype=np.asarray(x).dtype)


def lp_var(x, fc):
    s = 0.0
    y = []
    for v, f in zip(np.asarray(x, np.float64).tolist(), np.asarray(fc, np.float64).tolist()):
        a = math.exp(-2 * math.pi * f / SR)
        s = (1 - a) * v + a * s
        y.append(s)
    return np.array(y, dtype=np.asarray(x).dtype)


def bp(x, lo, hi):
    return lp(x, hi) - lp(x, lo)


def env(n, att, rel):
    t = np.arange(n) / SR
    d = n / SR
    return (np.clip(t / max(att, 1e-4), 0, 1) * np.clip((d - t) / max(rel, 1e-4), 0, 1)).astype(np.float32)


def _ruido(n):
    return rng.standard_normal(n).astype(np.float32)


# ---------------------------------------------------------------- interface
def blip(f0=650, f1=1500, dur=0.09, vol=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.04) * vol).astype(np.float32)


def click(vol=0.06):
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    s = _ruido(n) * np.exp(-t / 0.004) + np.sin(2 * np.pi * 2300 * t) * np.exp(-t / 0.018)
    return (s * vol).astype(np.float32)


def chime(vol=0.12):
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.25) / (k + 1) for k, f in enumerate((1318, 1975, 2637)))
    return (s * vol).astype(np.float32)


def ding2(vol=0.07):
    out = np.zeros(int(1.2 * SR), np.float32)
    n1 = int(0.8 * SR)
    t = np.arange(n1) / SR
    s1 = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.35) / (k + 1) for k, f in enumerate((1319, 2637)))
    s2 = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.45) / (k + 1) for k, f in enumerate((1047, 2093)))
    out[:n1] += s1 * vol
    out[int(0.28 * SR):int(0.28 * SR) + n1] += s2 * vol
    return out


def ping(vol=0.06):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1350 * t) * np.exp(-t / 0.35) + 0.3 * np.sin(2 * np.pi * 2700 * t) * np.exp(-t / 0.12)
    out = s.copy()
    d = int(0.28 * SR)
    out[d:] += 0.35 * s[:-d]
    d2 = int(0.56 * SR)
    out[d2:] += 0.12 * s[:-d2]
    return (out * vol).astype(np.float32)


def shimmer(dur=0.9, vol=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * (6 + k) * t))
            for k, f in enumerate((1568, 2093, 2637, 3136, 3951)))
    return (s * env(n, 0.15, 0.35) * vol).astype(np.float32)


def scanner(dur, vol=0.045):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 620 + 480 * t / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * (0.65 + 0.35 * np.sin(2 * np.pi * 28 * t))
    return (s * env(n, 0.15, 0.2) * vol).astype(np.float32)


def zip_(dur=0.9, f0=400, f1=1700, vol=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.05, 0.2) * vol).astype(np.float32)


def noise_sweep(dur, f0, f1, vol):
    n = int(dur * SR)
    x = _ruido(n).astype(np.float64).tolist()
    cortes = np.exp(-2 * np.pi * (f0 * (f1 / f0) ** (np.arange(n) / max(n, 1))) / SR).tolist()
    y = []
    s1 = s2 = 0.0
    for v, a in zip(x, cortes):
        s1 = (1 - a) * v + a * s1
        s2 = (1 - a) * s1 + a * s2
        y.append(s1 - 0.6 * s2)
    return (np.array(y, np.float32) * np.sin(np.pi * np.arange(n) / n) ** 1.5 * vol * 4).astype(np.float32)


def buzzer(dur=0.28, vol=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.6 + np.sign(np.sin(2 * np.pi * 151.5 * t)) * 0.4
    return (lp(s.astype(np.float32), 1800) * env(n, 0.01, 0.06) * vol).astype(np.float32)


def tick(vol=0.03):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 3200 * t) + _ruido(n) * 0.4) * np.exp(-t / 0.004) * vol).astype(np.float32)


# ---------------------------------------------------------------- impacto
def thump(vol=0.07, f0=62):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - 0.25 * t / 0.16)) * np.exp(-t / 0.045) * vol).astype(np.float32)


def boom(vol=0.07, dec=0.55):
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    low = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t / 0.25) + 38) / SR) * np.exp(-t / dec)
    nz = lp(_ruido(n), 900) * np.exp(-t / 0.18) * 2.2
    return ((low + nz) * vol).astype(np.float32)


def womp(vol=0.05):
    out = np.zeros(int(0.9 * SR), np.float32)
    for f0, st in ((330, 0.0), (262, 0.32)):
        n = int(0.42 * SR)
        t = np.arange(n) / SR
        f = f0 * (1 - 0.06 * t / 0.42) + 6 * np.sin(2 * np.pi * 6 * t)
        saw = (2 * ((np.cumsum(f) / SR) % 1) - 1).astype(np.float32)
        out[int(st * SR):int(st * SR) + n] += lp(saw, 900) * env(n, 0.02, 0.2) * vol
    return out


def whoomp(vol=0.04):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 90 + 120 * np.exp(-t / 0.08)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * vol).astype(np.float32)


def twang(vol=0.08, f0=900, f1=260, dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.06)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.3 * np.sin(3.03 * ph)) * np.exp(-t / 0.12)
    nz = bp(_ruido(n), 1500, 7000) * np.exp(-t / 0.02) * 2.5
    return ((s + nz) * vol).astype(np.float32)


def clang(vol=0.10):
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) * a for f, d, a in
            ((523, 0.45, 1.0), (1312, 0.25, 0.6), (2153, 0.18, 0.45), (3409, 0.10, 0.3), (4720, 0.06, 0.2)))
    return (s * vol).astype(np.float32)


# ---------------------------------------------------------------- máquinas e ambiente
def hum(dur=1.4, vol=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((120, 1.0), (240, 0.6), (360, 0.35), (480, 0.2)))
    return (s * env(n, 0.05, 0.7) * vol).astype(np.float32)


def hiss(dur=0.5, vol=0.03, lo=2000, hi=7000):
    n = int(dur * SR)
    return (bp(_ruido(n), lo, hi) * env(n, 0.03, dur * 0.5) * vol * 4).astype(np.float32)


def whirr(dur, f0, f1, vol):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = f0 + (f1 - f0) * u ** 1.3
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(f / 6) / SR))
    return (s * env(n, 0.2, 0.05) * vol).astype(np.float32)


def jet(dur, w0, w1, cut0, cut1, vol, att=0.3, rel=0.4):
    """Turbina: assobio de w0 a w1 Hz e ronco de ruído com o corte de cut0 a cut1 Hz."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = w0 + (w1 - w0) * u ** 0.8
    ph = 2 * np.pi * np.cumsum(f) / SR
    wh = (np.sin(ph) + 0.4 * np.sin(1.5 * ph + 0.3) + 0.25 * np.sin(2.01 * ph)) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t))
    nz = lp_var(_ruido(n), cut0 + (cut1 - cut0) * u) * 5
    return ((wh * 0.18 + nz) * env(n, att, rel) * vol).astype(np.float32)


def power_down(dur=0.7, vol=0.04):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 240 * np.exp(-t / 0.25) + 30
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    return (s * np.exp(-t / (dur * 0.5)) * vol).astype(np.float32)


def rumble(dur, vol, fc=220):
    n = int(dur * SR)
    return (lp(_ruido(n), fc) * 6 * env(n, 0.3, 0.4) * vol).astype(np.float32)


def grind(dur=0.6, vol=0.05, f=70):
    n = int(dur * SR)
    t = np.arange(n) / SR
    saw = (2 * ((f * t) % 1) - 1).astype(np.float32)
    nz = lp(_ruido(n), 1200) * 2
    return ((lp(saw, 900) * 0.8 + nz * 0.4) * env(n, 0.05, 0.15) * vol).astype(np.float32)


def zap(dur=0.35, vol=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = bp(_ruido(n), 1800, 7000)
    crack = (rng.random(n) < 0.004).astype(np.float32)
    crack = np.convolve(crack, np.exp(-np.arange(200) / 30), mode="same")
    f = 1300 * np.exp(-t / 0.12) + 220
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25
    return ((nz * 3 * (0.4 + crack) + tone) * np.exp(-t / (dur * 0.45)) * vol).astype(np.float32)


def sizzle(dur=1.2, vol=0.03):
    n = int(dur * SR)
    y = bp(_ruido(n), 3000, 9000)
    am = 0.6 + 0.4 * (rng.random(n) < 0.02)
    am = np.convolve(am, np.ones(300) / 300, mode="same")
    return (y * am * env(n, 0.08, 0.5) * vol * 4).astype(np.float32)


def crackle(dur=0.9, vol=0.02):
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    for _ in range(int(dur * 70)):
        i = int(rng.integers(0, n - 400))
        m = int(rng.integers(60, 300))
        y[i:i + m] += (rng.standard_normal(m) * np.exp(-np.arange(m) / (m / 5)) * rng.uniform(0.4, 1.0)).astype(np.float32)
    return (bp(y, 1200, 8000) * env(n, 0.02, dur * 0.6) * vol * 3).astype(np.float32)


def creak(dur, vol):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 55 + 12 * np.sin(2 * np.pi * 0.9 * t)
    saw = (2 * ((np.cumsum(f) / SR) % 1) - 1).astype(np.float32)
    return (lp(saw, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * t)) * env(n, 0.2, 0.3) * vol).astype(np.float32)


def squeal(dur=0.8, vol=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 950 * np.exp(-t / 0.6) + 260 + 40 * np.sin(2 * np.pi * 14 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return (s * env(n, 0.03, 0.2) * vol).astype(np.float32)


def screech(dur=0.45, vol=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 2600 + 300 * np.sin(2 * np.pi * 9 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(_ruido(n), 2000, 7000) * 2
    return (s * env(n, 0.02, 0.15) * vol).astype(np.float32)


def whistle(dur=0.5, f0=900, f1=2400, vol=0.02):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur) ** 0.8
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * bp(_ruido(n), 2000, 7000)
    return (s * env(n, 0.05, 0.08) * vol).astype(np.float32)


def horn(dur=1.3, vol=0.10):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
    s = sum(a * np.sin(2 * np.pi * f * vib * t) for f, a in ((98, 1.0), (147, 0.7), (196, 0.5), (294, 0.25), (392, 0.12)))
    return (np.tanh(s * 1.3) * env(n, 0.08, 0.35) * vol).astype(np.float32)


# ---------------------------------------------------------------- água e pessoas
def water(dur, vol, lo=250, hi=2500, att=0.3, rel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(_ruido(n), lo, hi)
    am = 0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t) * np.sin(2 * np.pi * 0.23 * t + 1)
    return (y * am * env(n, att, rel) * vol * 4).astype(np.float32)


def rain_snd(dur, vol):
    n = int(dur * SR)
    y = bp(_ruido(n), 1500, 7000) * 0.6
    for _ in range(int(dur * 45)):
        i = int(rng.integers(0, n - 2000))
        m = int(600 + rng.integers(0, 600))
        tt = np.arange(m) / SR
        f = rng.uniform(2500, 5000)
        y[i:i + m] += (np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.004) * rng.uniform(0.2, 0.6)).astype(np.float32)
    return (y * env(n, 0.3, 0.5) * vol * 3).astype(np.float32)


def ocean(dur, vol):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = lp(_ruido(n), 500) * 4
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 0.16 * t) ** 2
    return (x * am * env(n, 0.8, 1.0) * vol).astype(np.float32)


def plop(vol=0.12, f0=700, f1=180, dur=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06) * vol).astype(np.float32)


def splash_snd(vol=0.08, dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (bp(_ruido(n), 900, 5000) * np.exp(-t / 0.12) * vol * 4).astype(np.float32)


def blub(vol=0.05):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    f = 300 * 2.4 ** (t / 0.09)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.09) * vol).astype(np.float32)


def crowd(dur, vol, lo=300, hi=2200):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(_ruido(n), lo, hi)
    am = 0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t) * np.sin(2 * np.pi * 0.31 * t + 1)
    return (y * am * env(n, 0.4, 0.6) * vol * 4).astype(np.float32)


def cheer(dur=1.6, vol=0.04):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(_ruido(n), 500, 4000)
    am = (0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * t)) * np.clip(t / 0.15, 0, 1) * np.exp(-np.maximum(0, t - 0.5) / 0.7)
    return (y * am * vol * 4).astype(np.float32)


def gasp(vol=0.03, dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(_ruido(n), 700, 3200)
    return (y * np.clip(t / 0.08, 0, 1) * np.exp(-t / 0.18) * vol * 4).astype(np.float32)


# ---------------------------------------------------------------- outros
def crinkle(dur=0.9, vol=0.03):
    n = int(dur * SR)
    y = np.zeros(n, np.float32)
    for _ in range(int(dur * 60)):
        i = int(rng.integers(0, n - 800))
        m = int(rng.integers(150, 700))
        y[i:i + m] += (rng.standard_normal(m) * np.exp(-np.arange(m) / (m / 4))).astype(np.float32)
    return (bp(y, 1500, 8000) * env(n, 0.05, 0.25) * vol * 3).astype(np.float32)


def bell_ring(dur=1.4, vol=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    strike = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 22 * t))
    s = (np.sin(2 * np.pi * 1180 * t) + 0.6 * np.sin(2 * np.pi * 2360 * t + 0.5) + 0.3 * np.sin(2 * np.pi * 3420 * t)) * strike
    return (s * env(n, 0.01, 0.15) * vol).astype(np.float32)


def lubdub(vol=0.07):
    a, b = thump(vol, 62), thump(vol * 0.75, 78)
    out = np.zeros(int(0.42 * SR), np.float32)
    out[:len(a)] += a
    s = int(0.17 * SR)
    out[s:s + len(b)] += b
    return out


def dizzy(dur=2.8, vol=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (110 + 8 * np.sin(2 * np.pi * 0.9 * t)) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t))
    s += 0.35 * np.sin(2 * np.pi * (164 + 10 * np.sin(2 * np.pi * 0.7 * t)) * t)
    return (s * env(n, 0.4, 0.6) * vol).astype(np.float32)


EFEITOS = {nome: globals()[nome] for nome in (
    "blip", "click", "chime", "ding2", "ping", "shimmer", "scanner", "zip_", "noise_sweep", "buzzer", "tick",
    "thump", "boom", "womp", "whoomp", "twang", "clang",
    "hum", "hiss", "whirr", "jet", "power_down", "rumble", "grind", "zap", "sizzle", "crackle", "creak", "squeal",
    "screech", "whistle", "horn",
    "water", "rain_snd", "ocean", "plop", "splash_snd", "blub", "crowd", "cheer", "gasp",
    "crinkle", "bell_ring", "lubdub", "dizzy")}


# ---------------------------------------------------------------- trilha e mixagem
class Trilha:
    """A faixa dos efeitos de um vídeo: `por(som, segundos)` soma o som a partir daquele instante."""

    def __init__(self, duracao: float):
        self.n = max(int(duracao * SR), 1)
        self.amostras = np.zeros(self.n, np.float32)

    def por(self, sinal, t0: float, g: float = 1.0) -> None:
        if t0 < 0:  # começa antes do vídeo: entra a parte que cabe
            sinal = sinal[int(-t0 * SR):]
            t0 = 0.0
        i0 = int(t0 * SR)
        i1 = min(self.n, i0 + len(sinal))
        if i1 > i0:
            self.amostras[i0:i1] += sinal[:i1 - i0] * g


def ler_audio(arquivo: Path, inicio: float = 0.0) -> np.ndarray:
    """O áudio em mono, 44,1 kHz, a partir de `inicio` segundos."""
    cmd = ["ffmpeg", "-v", "error", *(["-ss", f"{inicio:.3f}"] if inicio > 0 else []), "-i", str(arquivo),
           "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise ErroAPI(f"Não consegui ler o áudio {arquivo}:\n{r.stderr.decode(errors='replace')[-800:]}")
    return np.frombuffer(r.stdout, np.float32).copy()


def volume_da_fala(voz: np.ndarray) -> float:
    """Volume médio dos trechos com fala, em dB (os 30 dB abaixo do trecho mais alto)."""
    n = int(0.03 * SR)
    if len(voz) < n:
        return -90.0
    quadros = voz[:len(voz) // n * n].reshape(-1, n).astype(np.float64)
    rms = np.sqrt((quadros ** 2).mean(1)) + 1e-9
    db = 20 * np.log10(rms)
    ativo = rms[db > db.max() - 30]
    return float(20 * np.log10(np.sqrt((ativo ** 2).mean())))


def igualar_voz(voz: np.ndarray) -> np.ndarray:
    """A voz no volume da narração do kit (até 12 dB a mais ou a menos), para os efeitos ficarem na
    mesma proporção com qualquer gravação."""
    ganho_db = max(-12.0, min(12.0, VOZ_REFERENCIA_DB - volume_da_fala(voz)))
    return (voz * 10 ** (ganho_db / 20)).astype(np.float32)


def mixar(voz: np.ndarray, efeitos: np.ndarray, destino: Path) -> dict:
    """Voz + efeitos, como no kit: os efeitos baixam quando a voz fala, 0,1 s de fade no fim, limitador e
    -14 LUFS. Grava `destino` (WAV estéreo) e devolve a medida da voz sobre os efeitos."""
    n = len(efeitos)
    V = np.zeros(n, np.float32)
    V[:min(n, len(voz))] = voz[:n]
    S = efeitos
    janela = int(0.03 * SR)
    e = np.sqrt(np.convolve(V.astype(np.float64) ** 2, np.ones(janela) / janela, mode="same"))
    alvo = np.clip((20 * np.log10(e + 1e-6) + 42) / 14, 0, 1)
    s = 0.0
    ataque, soltura = math.exp(-1 / (0.02 * SR)), math.exp(-1 / (0.35 * SR))
    lista = []
    for c in alvo.tolist():
        a = ataque if c > s else soltura
        s = a * s + (1 - a) * c
        lista.append(s)
    g = np.array(lista, np.float64)
    parte_voz = V * 1.8
    parte_efeitos = (S * 0.85 * (1 - 0.55 * g)).astype(np.float32)
    mix = (parte_voz + parte_efeitos).astype(np.float32)
    fo = min(int(0.10 * SR), n)
    if fo:
        mix[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
    destino.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
           "-af", "alimiter=limit=0.89:attack=3:release=60,loudnorm=I=-14:TP=-1.5:LRA=11",
           "-ar", str(SR), "-ac", "2", str(destino)]
    r = subprocess.run(cmd, input=mix.tobytes(), capture_output=True)
    if r.returncode != 0:
        raise ErroAPI(f"A mixagem falhou:\n{r.stderr.decode(errors='replace')[-800:]}")
    return {"voz_sobre_efeitos": voz_sobre_efeitos(parte_voz, parte_efeitos)}


def voz_sobre_efeitos(voz: np.ndarray, efeitos: np.ndarray) -> tuple[float, float]:
    """(menor diferença em dB entre a voz e os efeitos numa janela de 3 s com fala, segundo do vídeo).
    O kit pede pelo menos +10 dB."""
    w = 3 * SR
    pior = (99.0, 0.0)
    for i0 in range(0, max(len(voz) - w, 0), w // 2):
        v = 20 * np.log10(np.sqrt(np.mean(voz[i0:i0 + w].astype(np.float64) ** 2)) + 1e-9)
        s = 20 * np.log10(np.sqrt(np.mean(efeitos[i0:i0 + w].astype(np.float64) ** 2)) + 1e-9)
        if v > -40 and v - s < pior[0]:
            pior = (float(v - s), i0 / SR)
    return pior
