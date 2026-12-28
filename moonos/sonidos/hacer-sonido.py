#!/usr/bin/env python3
"""Hace el sonido de encendido de MoonOS desde cero (no usa grabaciones de nadie): un fondo suave que sube y
tres notas de campana, como la luna saliendo. Necesita numpy y ffmpeg.

Uso: hacer-sonido.py [salida.ogg]
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

F = 48000
DURA = 3.6
SALIDA = sys.argv[1] if len(sys.argv) > 1 else str(
    Path(__file__).resolve().parents[1] / "profile/airootfs/usr/share/moonos/sonidos/encendido.ogg")
t = np.arange(int(F * DURA)) / F
mezcla = np.zeros((2, len(t)))


def sumar(onda, lado=0.0):
    mezcla[0] += onda * (1 - max(0, lado)); mezcla[1] += onda * (1 + min(0, lado))


def fondo(hz, fuerza, lado):
    """Nota larga y redonda que entra y sale despacio."""
    forma = np.sin(np.pi * np.clip(t / (DURA - 0.3), 0, 1)) ** 1.6
    sumar(fuerza * forma * (np.sin(2 * np.pi * hz * t) + 0.35 * np.sin(2 * np.pi * hz * 1.003 * t) + 0.12 * np.sin(4 * np.pi * hz * t)), lado)


def campana(hz, empieza, fuerza, lado):
    """Campana de cristal: los tonos de arriba se apagan antes que el de abajo."""
    d = t - empieza; e = np.where(d > 0, d, 0)
    entra = np.clip(e / 0.012, 0, 1)
    sumar((d > 0) * entra * fuerza * sum(g * np.sin(2 * np.pi * hz * m * e) * np.exp(-e * c)
                                         for m, g, c in ((1, 1, 1.9), (2.0, .28, 3.4), (3.01, .10, 5.5), (5.4, .035, 9))), lado)


for hz, g, lado in ((98.0, .20, 0), (146.83, .13, -.25), (220.0, .09, .25), (293.66, .05, 0)):
    fondo(hz, g, lado)
for hz, cuando, g, lado in ((440.0, .30, .20, -.3), (587.33, .62, .20, .3), (987.77, 1.02, .15, 0)):
    campana(hz, cuando, g, lado)
# eco de sala: ruido que se apaga, siempre el mismo
azar = np.random.default_rng(2027); n = int(F * 1.6); cola = np.exp(-np.arange(n) / F * 4.2)
for c in (0, 1):
    sala = azar.normal(size=n) * cola
    sala = np.convolve(sala, np.ones(24) / 24, "same"); sala /= np.sqrt((sala ** 2).sum())
    largo = 1 << int(np.ceil(np.log2(len(t) + n)))
    eco = np.fft.irfft(np.fft.rfft(mezcla[c], largo) * np.fft.rfft(sala, largo), largo)[:len(t)]
    mezcla[c] += 0.33 * eco
mezcla *= np.clip((DURA - t) / 0.5, 0, 1) ** 1.5 * np.clip(t / 0.05, 0, 1)
mezcla *= 0.33 / np.abs(mezcla).max()         # a un tercio: es para encender el PC, no para asustar
crudo = (mezcla.T * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(F), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5",
                "-map_metadata", "-1", "-metadata", "title=MoonOS: sonido de encendido", SALIDA], input=crudo, check=True)
