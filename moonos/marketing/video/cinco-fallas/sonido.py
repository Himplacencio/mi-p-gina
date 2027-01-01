#!/usr/bin/env python3
"""Música y golpes de sonido propios, calzados con las escenas.   sonido.py <segundos> <salida.wav>
Cada parte cambia el ánimo: tranquila al principio, tensa en las fallas 2 y 1, y abierta desde el «cero»."""
import sys, wave, numpy as np
D, SR = float(sys.argv[1]), 48000; n = int(D * SR); az = np.random.default_rng(11); f = lambda m: 440 * 2 ** ((m - 69) / 12)
def pan(L, t0, x, p=.5, v=1.):
    i = int(t0 * SR); m = min(len(x), n - i)
    if m > 0: L[0, i:i+m] += x[:m] * np.sqrt(1 - p) * v; L[1, i:i+m] += x[:m] * np.sqrt(p) * v
T = lambda s: np.arange(int(s * SR)) / SR
# ---- música: [desde, acordes, pulso, brillo]
CAL = [[45, 57, 60, 64, 71], [41, 53, 60, 64, 67], [48, 55, 60, 64, 71], [43, 55, 59, 62, 69]]; TEN = [[38, 50, 57, 62, 65], [34, 50, 53, 58, 65], [41, 48, 53, 57, 64], [33, 49, 52, 57, 64]]; ABI = [[41, 53, 57, 60, 67], [43, 55, 59, 62, 69], [45, 57, 60, 64, 71], [48, 55, 60, 64, 72]]
SEC = [(0, CAL, .55, 1), (47.5, CAL, 1, 1), (123.5, TEN, 0, .7), (127.2, TEN, .55, .8), (137.4, TEN, 0, .7), (168, TEN, .8, .9), (183.6, CAL, .8, 1), (198.4, TEN, .9, .8), (229.7, TEN, .5, .8), (239.2, CAL, .8, 1), (268.1, ABI, 1, 1.15)]
M = np.zeros((2, n)); P = 6.0; t0 = 0.0; k = 0
while t0 < D:
    s = [q for q in SEC if q[0] <= t0 + .01][-1]; sig = min([q[0] for q in SEC if q[0] > t0 + .01] + [D]); dur = min(P, sig - t0) if sig - t0 > 1 else P; ac = s[1][k % 4]
    t = T(dur + 2.5); env = np.clip(t / 1.4, 0, 1) * np.clip((dur + 2.5 - t) / 2.5, 0, 1); env = env * env * (3 - 2 * env)
    for j, m in enumerate(ac):
        for d in (-.05, .05): pan(M, t0, sum(np.sin(2*np.pi*f(m + d)*h*t + j + h) / h ** 2.2 for h in (1, 2, 3)) * env * (.075 if j else .11), .5 + d * 6)
    b = .375                                                             # arpegio suave a 80 golpes por minuto
    for q in range(int(dur / b)):
        if s[2] and (q % 2 == 0 or az.random() < .45 * s[2]):
            t = T(1.6); m = ac[1:][[0, 2, 1, 3, 2, 1, 3, 2][q % 8]] + 12; x = np.sin(2*np.pi*f(m)*t + .5*np.sin(4*np.pi*f(m)*t)*np.exp(-t*7)) * np.exp(-t * 3.4) * np.clip(t / .006, 0, 1) * .055 * s[2] * s[3]; p = .3 + .4 * (q % 4) / 3
            for e, g in ((0, 1), (b * 1.5, .32), (b * 3, .14)): pan(M, t0 + q * b + e, x * g, p if not e else 1 - p)
        if s[2] >= .8 and q % 4 == 0: t = T(.5); pan(M, t0 + q * b, np.sin(2*np.pi*(46*t + 34*(1 - np.exp(-t*30))/30*2)) * np.exp(-t * 9) * .17)
    t0 += dur; k += 1
M *= np.clip(np.arange(n) / SR / 1.5, 0, 1) * np.clip((D - np.arange(n) / SR) / 3.5, 0, 1); M *= .5 / np.abs(M).max()
# ---- golpes de sonido
G = np.zeros((2, n))
def ruido(s): return az.standard_normal(int(s * SR))
def banda(x, a, b): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (q / b) ** 4) * (1 - 1 / (1 + (q / a) ** 4)); return np.fft.irfft(X, len(x))
def soplo(a, v=.5): t = T(.7); e = np.sin(np.pi * np.clip(t / .7, 0, 1)) ** 2; pan(G, a - .35, banda(ruido(.7), 300, 3800) * e * .24, .5, v)
def grave(a, v=1): t = T(1.4); pan(G, a, np.sin(2*np.pi*(38*t + 60*(1 - np.exp(-t*14))/14)) * np.exp(-t * 3.2) * .5, .5, v)
def pop(a, v=1, m=76): t = T(.16); pan(G, a, np.sin(2*np.pi*(f(m)*t + 120*(1 - np.exp(-t*50))/50)) * np.exp(-t * 34) * .2, .5 + .2 * (az.random() - .5), v)
def bien(a, v=1):
    for i, m in enumerate((76, 83)): t = T(.9); pan(G, a + i * .085, np.sin(2*np.pi*f(m)*t) * np.exp(-t * 6) * np.clip(t / .004, 0, 1) * .12, .45 + i * .1, v)
def mal(a, v=1): t = T(.42); x = np.sign(np.sin(2*np.pi*104*t)) * .5 + np.sign(np.sin(2*np.pi*110*t)) * .5; pan(G, a, banda(x * np.exp(-t * 6) * np.clip(t / .005, 0, 1), 60, 900) * .16, .5, v)
def tecla(a, v=1): t = T(.03); pan(G, a, banda(ruido(.03) * np.exp(-t * 190), 1200, 6000) * .3, .5 + .2 * (az.random() - .5), v)
def corte(a, v=1): t = T(.5); x = banda(ruido(.5), 900, 7000) * (np.sin(2*np.pi*31*t) > 0) * np.exp(-t * 7) * .2; pan(G, a, x, .5, v)
def cae(a, v=1): t = T(.35); pan(G, a, (np.sin(2*np.pi*(70*t + 90*(1 - np.exp(-t*22))/22)) * np.exp(-t * 14) * .5 + banda(ruido(.35), 200, 2200) * np.exp(-t * 26) * .2), .3 + .4 * az.random(), v)
def campana(a, v=1):
    for i, m in enumerate((65, 72, 77, 81, 84)): t = T(3.2); pan(G, a + i * .03, (np.sin(2*np.pi*f(m)*t) + .3*np.sin(2*np.pi*f(m)*2.01*t)*np.exp(-t*3)) * np.exp(-t * 1.7) * np.clip(t / .004, 0, 1) * .1, .3 + .1 * i, v)
for a in (5.98, 7.78, 9.98, 15.9, 22.35, 26.95, 33.63, 38.2, 51.75, 62.1, 68.4, 76.1, 83.75, 89.8, 92.4, 102.6, 106.2, 120.3, 129.7, 143.6, 152, 160.4, 180, 185.9, 214.9, 219.25, 232.1, 239.2, 249.7, 256.3, 261.9, 269.8, 283.1, 288.3, 297.65, 304.55): soplo(a, .42)
for a in (47.75, 71.55, 98.8, 127.3, 199.0): soplo(a, .8); grave(a, .85)
for a in (4.3, 11.35, 11.8, 12.25, 13.0, 53.98, 58.25, 107.45, 109.0, 120.55, 121.25, 240.65, 259.2, 259.55, 260.15, 260.5, 261.1, 292.7): pop(a, .8)
for i in range(5): pop(17 + i * .22, .8, 69 + i * 3)
for a in (32.7, 57.2, 60.9, 65, 87, 88.15, 111.5, 178.6, 182, 193.05, 251.45): mal(a, .9)
for a in (13.75, 60.35, 81.55, 134.0, 207.1, 303.27): corte(a, .9)
for a in (13.75, 81.6, 194.2, 253.75, 254.9): grave(a, .8)
for a in (70.05, 97.1, 118.5, 163.45, 174.6, 183.65, 213.8, 248.0, 258.6): bien(a, .85)
for i in range(4): bien(190.6 + i * .25, .45)
for i in range(60): tecla(27.25 + i * .073, .45)
for i in range(22): tecla(292.62 + i / 16, .5)
for i in range(22): pop(221.2 + i * .055, .3, 72 + i % 5)
for i in range(9): cae(224.35 + i * .11, .8)
for i in range(32): pop(262.5 + i * .045, .3, 74 + i % 5)
for i in range(9): pop(149.4 + i * .24, .6, 70 + i % 3)
for i in range(12): tecla(160.45 + i * .24, .7)
campana(268.07, 1); campana(286.45, .5); grave(156.2, .6)
G *= .55 / max(.55, np.abs(G).max())
for nom, L in (('musica', M), ('golpes', G)):
    w = wave.open(sys.argv[2].replace('.wav', f'-{nom}.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(L, -1, 1).T * 32767).astype('<i2').tobytes()); w.close()
