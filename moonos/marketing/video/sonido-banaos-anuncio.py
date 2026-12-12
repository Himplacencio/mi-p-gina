#!/usr/bin/env python3
"""Sonido del video de BanaOS, hecho aquí (sin música de nadie: no hay derechos que pedir).

Un colchón de acordes cálido, golpes y «whoosh» en cada cambio de escena, un «pop» por cada ícono del dock y
cada palabra, y un brillo final para «Próximamente». Los momentos salen de
banaos-anuncio-tiempos.json, los mismos que usa montar-banaos-anuncio.js.

Uso: python3 sonido-banaos-anuncio.py salida.wav
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
G = json.loads((Path(__file__).with_name("banaos-anuncio-tiempos.json")).read_text(encoding="utf-8"))
N = int(G["dur"] * SR)
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def poner(sonido, t, vol=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    s = sonido[: N - i] * vol
    L[i:i + len(s)] += s * (1 - max(0, pan))
    R[i:i + len(s)] += s * (1 + min(0, pan))


def paso_bajo(x, corte):
    """Filtro de un polo, suficiente para suavizar ruido."""
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def env(n, ataque, caida):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-np.maximum(0, t - ataque) / caida)


def nota(f, dur, ataque=0.6, caida=1.5, brillo=3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.0015 * (k % 2))) / k ** 1.6 for k in range(1, brillo + 1))
    return s * np.minimum(1, t / ataque) * np.minimum(1, (dur - t) / caida)


def golpe(dur=1.4, f0=110, f1=38):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 9)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)


def whoosh(dur=0.9, sube=True):
    n = int(dur * SR)
    ruido = paso_bajo(rng.standard_normal(n), 1800) * 2.2
    t = np.arange(n) / SR
    forma = (t / dur) ** 2.2 if sube else np.exp(-t * 5)
    if sube:
        forma *= np.minimum(1, (dur - t) / 0.06)
    return ruido * forma


def tecla():
    n = int(0.035 * SR)
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.5 + np.sin(2 * np.pi * 2400 * t)) * np.exp(-t * 180)


def clic():
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) + 0.6 * np.sin(2 * np.pi * 900 * t)) * np.exp(-t * 90)


def brillo(f, dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 3) * np.minimum(1, t / 0.005)


# colchón: Mi menor → Do → Sol → Re, cálido, que crece hacia el final
acordes = [(0.0, [82.4, 164.8, 196, 246.9]), (4.7, [130.8, 196, 261.6, 329.6]),
           (8.9, [98, 196, 246.9, 293.7]), (13.0, [146.8, 220, 293.7, 370, 440])]
for i, (t0, fs) in enumerate(acordes):
    dur = (acordes[i + 1][0] if i + 1 < len(acordes) else G["dur"]) - t0 + 1.0
    for j, f in enumerate(fs):
        poner(nota(f, dur, ataque=1.0 if i else 1.5, caida=1.2), t0, 0.055, pan=(-0.4, 0.4, -0.2, 0.2, 0)[j])
for t in (G["logo"], G["marca"], G["escritorio"], G["arch"], G["joven"], G["final"], G["prox"]):
    poner(golpe(f0=100, f1=40), t, 0.5)
for t, d in ((G["marca"], 0.4), (G["escritorio"], 0.5), (G["arch"], 0.45), (G["joven"], 0.45), (G["final"], 0.6)):
    poner(whoosh(d), t - d + 0.02, 0.15)
    poner(whoosh(0.6, sube=False), t, 0.07)
for i in range(6):   # letras de BanaOS
    poner(brillo(880 + 70 * i, 0.3), G["marca"] + i * 0.07, 0.04)
    poner(brillo(880 + 70 * i, 0.3), G["final"] + 0.3 + i * 0.07, 0.04)
for i in range(5):   # íconos del dock
    poner(brillo(660 + 110 * i, 0.25), G["escritorio"] + 0.5 + i * 0.08, 0.06, pan=(i - 2) * 0.25)
for t in (G["rapido"], G["ligero"], G["personal"]):
    poner(clic(), t, 0.18)
    poner(brillo(1318.5, 0.5), t, 0.05)
for i, f in enumerate((587.3, 740, 880, 1174.7, 1480)):
    poner(brillo(f, 1.6), G["prox"] + i * 0.09, 0.07, pan=(i % 2 - 0.5) * 0.6)

mezcla = np.stack([L, R], axis=1)
fin = int((G["dur"] - 0.6) * SR)
mezcla[fin:] *= np.linspace(1, 0, N - fin)[:, None]
mezcla[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
mezcla *= 0.89 / np.abs(mezcla).max()
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mezcla * 32767).astype("<i2").tobytes())
print("Sonido listo:", sys.argv[1])
