#!/usr/bin/env python3
"""Sonido del video «Hecho con Eclipse», hecho aquí (sin música de nadie: no hay derechos que pedir).

Un colchón de acordes suave, golpes graves y «whoosh» en cada cambio de escena, el teclado cuando se escribe
la pregunta, los clics del mouse y un brillo final para «Hecho con Eclipse.». Los momentos salen de
eclipse-anuncio-tiempos.json, los mismos que usa montar-eclipse-anuncio.js.

Uso: python3 sonido-eclipse-anuncio.py salida.wav
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
G = json.loads((Path(__file__).with_name("eclipse-anuncio-tiempos.json")).read_text(encoding="utf-8"))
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


# colchón: La menor → Fa → Do → Sol, que crece y se apaga al cierre
acordes = [(0.0, [110, 220, 261.6, 329.6]), (4.0, [87.3, 174.6, 220, 261.6]),
           (8.0, [130.8, 196, 261.6, 329.6]), (12.0, [98, 196, 246.9, 293.7])]
for i, (t0, fs) in enumerate(acordes):
    dur = (acordes[i + 1][0] if i + 1 < len(acordes) else G["dur"]) - t0 + 1.0
    for j, f in enumerate(fs):
        poner(nota(f, dur, ataque=1.0 if i else 2.0, caida=1.2), t0, 0.06, pan=(-0.4, 0.4, -0.2, 0.2)[j])

for t in (G["eclipse"], G["chips"], G["codigo"], G["tarjeta1"], G["tarjeta2"], G["fin"]):
    poner(golpe(), t, 0.55)
for t, d in ((G["chips"], 0.5), (G["escribe1"], 0.35), (G["codigo"], 0.5), (G["sube"], 0.45), (G["tarjeta2"], 0.4), (G["fin"], 0.6)):
    poner(whoosh(d), t - d + 0.02, 0.16)
    poner(whoosh(0.6, sube=False), t, 0.08)

for frase, t0, vel in ((G["frase1"], G["escribe1"], G["vel1"]), (G["frase2"], G["escribe2"], G["vel2"])):
    for i, c in enumerate(frase):
        if c != " ":
            poner(tecla(), t0 + i * vel, 0.10 + 0.04 * rng.random(), pan=rng.uniform(-0.3, 0.3))

for t in (G["clic1"], G["clic2"], G["envia1"], G["envia2"]):
    poner(clic(), t, 0.22)
# las herramientas: un tic agudo por línea
for i in range(13):
    poner(brillo(1320 + 80 * (i % 4), 0.25), G["codigo"] + i * 0.07, 0.035, pan=((i % 3) - 1) * 0.5)
# listo («✓ Discord instalado») y el cierre
for k, f in enumerate((659.3, 880, 1318.5)):
    poner(brillo(f, 1.0), G["instalado"] + k * 0.07, 0.10)
for i, f in enumerate((440, 523.3, 659.3, 880, 1046.5, 1318.5)):
    poner(brillo(f, 1.6), G["letras"] + i * 0.11, 0.07, pan=(i % 2 - 0.5) * 0.6)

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
