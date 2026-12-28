#!/usr/bin/env python3
"""Hace el sonido de encendido de MoonOS desde cero (no usa grabaciones de nadie). Necesita numpy y ffmpeg.

Uso: hacer-sonido.py [eclipse|orbita|marea] [salida.ogg]

  eclipse  una nota grave que se desliza hacia arriba, se tapa un instante (el eclipse) y se abre en un acorde cálido
  orbita   tres notas graves de madera (Mo-on-OS) que dan una vuelta alrededor de quien escucha
  marea    una ola que crece y un gong profundo al llegar
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

F = 48000
CUAL = sys.argv[1] if len(sys.argv) > 1 else "eclipse"
SALIDA = sys.argv[2] if len(sys.argv) > 2 else str(
    Path(__file__).resolve().parents[1] / "profile/airootfs/usr/share/moonos/sonidos/encendido.ogg")
DURA = 3.8
t = np.arange(int(F * DURA)) / F
mezcla = np.zeros((2, len(t)))
azar = np.random.default_rng(2027)


def sumar(onda, lado=0.0):
    """lado: de -1 (izquierda) a 1 (derecha); puede cambiar en el tiempo."""
    a = (np.asarray(lado) + 1) * np.pi / 4
    mezcla[0] += onda * np.cos(a); mezcla[1] += onda * np.sin(a)


def curva(*puntos):
    x, y = zip(*puntos)
    return np.interp(t, x, y)


def suave(*puntos):
    """Como curva(), pero sin esquinas."""
    n = int(F * 0.06)
    return np.convolve(np.pad(curva(*puntos), n, "edge"), np.hanning(n) / np.hanning(n).sum(), "same")[n:-n]


def filtro(onda, corte):
    """Deja pasar solo lo que está por debajo de «corte» hercios, sin tocar el resto."""
    e = np.fft.rfft(onda); f = np.fft.rfftfreq(len(onda), 1 / F)
    return np.fft.irfft(e / (1 + (f / corte) ** 4), len(onda))


def calida(hz, brillo):
    """Nota con cuerpo: varias copias apenas desafinadas, con pocos tonos altos. hz puede cambiar en el tiempo."""
    fase = 2 * np.pi * np.cumsum(np.broadcast_to(hz, t.shape)) / F
    onda = 0
    for n in range(1, 7):
        for desafina in (0.9975, 1.0, 1.0028):
            onda = onda + np.sin(fase * n * desafina + n) * brillo ** (n - 1) / n
    return onda / 3


def golpe(empieza, baja):
    d = t - empieza
    return np.where(d > 0, np.clip(d / 0.01, 0, 1) * np.exp(-np.maximum(d, 0) * baja), 0)


if CUAL == "eclipse":
    # sube deslizándose de re grave a la, se tapa, y se abre
    hz = 73.42 * 2 ** (suave((0, 0), (.15, 0), (1.05, 7), (DURA, 7)) / 12)
    v = suave((0, 0), (.45, .8), (.95, 1), (1.12, .05), (1.3, 0), (DURA, 0))
    sumar(.55 * v * filtro(calida(hz * 2, .62), 900))
    abre = suave((0, 0), (1.18, 0), (1.42, 1), (1.9, .72), (DURA, 0))
    for nota, g, lado in ((73.42, .5, 0), (146.83, .5, -.35), (220.0, .42, .35), (277.18, .24, -.6), (329.63, .22, .6)):
        sumar(g * abre * filtro(calida(nota, .5), 1100), lado)
    sumar(.9 * golpe(1.2, 4.5) * np.sin(2 * np.pi * (52 * t + 7 * (1 - np.exp(-np.maximum(t - 1.2, 0) * 18)))))
elif CUAL == "orbita":
    for nota, cuando, g in ((146.83, .12, .9), (110.0, .62, .9), (164.81, 1.12, 1.0)):
        d = np.maximum(t - cuando, 0)
        madera = sum(a * np.sin(2 * np.pi * nota * m * d) * np.exp(-d * b)
                     for m, a, b in ((1, 1, 1.9), (2, .85, 2.4), (3, .3, 4), (3.93, .2, 9)))
        vuelta = np.sin(2 * np.pi * (t - cuando) / 1.5 + cuando * 4) * .8
        sumar(g * golpe(cuando, 0) * madera, vuelta)
    piso = suave((0, 0), (.9, .3), (1.5, .55), (2.2, .4), (DURA, 0))
    for nota, lado in ((55.0, 0), (110.0, -.4), (164.81, .4), (246.94, 0)):
        sumar(.4 * piso * filtro(calida(nota, .6), 900), lado)
else:
    ola = filtro(azar.normal(size=len(t)), 420) * 5
    sumar(.5 * ola * suave((0, 0), (.9, .75), (1.25, 1), (1.7, .28), (DURA, 0)), suave((0, -.7), (1.3, .1), (DURA, .7)))
    for nota, a, b, lado in ((65.41, 1, .9, 0), (98.7, .55, 1.1, -.3), (131.9, .7, 1.2, .3), (196.0, .8, 1.4, -.5),
                             (247.5, .55, 1.8, .5), (331.0, .3, 2.6, 0)):
        sumar(a * golpe(1.2, b) * np.sin(2 * np.pi * nota * t + .8 * np.sin(2 * np.pi * 1.3 * t)), lado)

# eco de sala: ruido que se apaga, sin tonos altos
n = int(F * 1.8); cola = np.exp(-np.arange(n) / F * 3.6); largo = 1 << int(np.ceil(np.log2(len(t) + n)))
for c in (0, 1):
    sala = filtro(azar.normal(size=n), 1400) * cola; sala /= np.sqrt((sala ** 2).sum())
    mezcla[c] += .28 * np.fft.irfft(np.fft.rfft(mezcla[c], largo) * np.fft.rfft(sala, largo), largo)[:len(t)]
mezcla *= np.clip((DURA - t) / .6, 0, 1) ** 1.5 * np.clip(t / .04, 0, 1)
mezcla = np.tanh(mezcla / np.abs(mezcla).max() * 1.3)   # un poco de calor, para que lo grave se oiga en parlantes chicos
mezcla *= .42 / np.abs(mezcla).max()                    # sin llegar arriba: es para encender el PC, no para asustar
crudo = (mezcla.T * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(F), "-ac", "2", "-i", "-"]
               + (["-c:a", "libvorbis", "-q:a", "5"] if SALIDA.endswith(".ogg") else ["-b:a", "256k"])
               + ["-map_metadata", "-1", "-metadata", "title=MoonOS: sonido de encendido", SALIDA], input=crudo, check=True)
