#!/usr/bin/env python3
"""Música y golpes de sonido propios de este video.   sonido.py <segundos> <salida.wav>   → salida-musica.wav y salida-golpes.wav
Cuerdas punteadas, bajo y una maraca, con ánimo de curiosidad. Se corta justo cuando la ratonera se cierra."""
import sys, wave, numpy as np
D, SR = float(sys.argv[1]), 48000; n = int(D * SR); az = np.random.default_rng(7); f = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda s: np.arange(int(s * SR)) / SR
def pan(L, t0, x, p=.5, v=1.):
    i = int(t0 * SR); m = min(len(x), n - i)
    if i >= 0 and m > 0: L[0, i:i+m] += x[:m] * np.sqrt(1 - p) * v; L[1, i:i+m] += x[:m] * np.sqrt(p) * v
def banda(x, a, b): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (q / b) ** 4) * (1 - 1 / (1 + (q / a) ** 4)); return np.fft.irfft(X, len(x))
def ruido(s): return az.standard_normal(int(s * SR))
def punteo(m, v=1): t = T(.75); return sum(np.sin(2*np.pi*f(m)*h*t) * np.exp(-t * (5 + 3.2 * h)) / h ** 1.25 for h in range(1, 7)) * np.clip(t / .003, 0, 1) * .11 * v
def bajo(m): t = T(.55); return (np.sin(2*np.pi*f(m)*t) + .35*np.sin(4*np.pi*f(m)*t)) * np.exp(-t * 5) * np.clip(t / .006, 0, 1) * .2
def marac(v): t = T(.07); return banda(ruido(.07), 4500, 12000) * np.exp(-t * 60) * .055 * v
def colchon(ac, d): t = T(d + 1.5); e = np.clip(t / .9, 0, 1) * np.clip((d + 1.5 - t) / 1.5, 0, 1); return sum(np.sin(2*np.pi*f(m + k)*t + m) for m in ac for k in (-.04, .04)) * e * e * .018
# cada parte: [desde, acordes, cuánto pulso (0 a 1)]
C, Am, F_, G, Dm, Em = (48, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [57, 60, 65, 69]), (43, [59, 62, 67, 71]), (38, [57, 62, 65, 69]), (40, [59, 64, 67, 71])
ALE, CUR, TEN, FIN = [C, Am, F_, G], [Am, F_, C, G], [Am, Dm, Am, Em], [F_, G, Em, Am, F_, G, C, C]
SEC = [(0, ALE, .7), (13.5, CUR, .45), (20.2, ALE, .7), (29.4, CUR, .5), (38.5, TEN, 0), (43.1, TEN, .45), (53.5, CUR, .55), (55.9, ALE, .75), (69.5, CUR, .3), (70.9, ALE, 1), (90.9, CUR, .7), (110.9, ALE, 1), (130.9, TEN, .45), (134.8, ALE, .7), (143.4, CUR, .45), (151.4, CUR, .4), (162.5, CUR, .3), (192.1, FIN, .45), (209.7, None, 0), (216.6, TEN, .5), (240.5, TEN, 0), (248.1, FIN, .55), (265.7, CUR, .55), (283.3, ALE, .8), (296.1, FIN, .8), (310.7, ALE, .8), (319.4, ALE, 1)]
M = np.zeros((2, n)); b = 60 / 108; paso = b / 2
for k, (a, ac, v) in enumerate(SEC):
    z = SEC[k + 1][0] if k + 1 < len(SEC) else D
    if not ac: continue
    i = 0
    while a + i * paso < z - .05:
        t0 = a + i * paso; c = ac[(i // 8) % len(ac)]; q = i % 8
        if q == 0: pan(M, t0, colchon([c[0] + 12] + c[1], min(8 * paso, z - t0)), .5, 1.25 if v < .2 else 1)
        if v >= .3 and q in (0, 3, 6): pan(M, t0, bajo(c[0] - (0 if c[0] < 42 else 12) + (7 if q == 6 else 0)), .5, .8 + .3 * v)
        if v and [1, .35, .8, .9, .3, .85, .7, .4][q] * (.45 + v * .6) > .36 + .2 * az.random():
            m = c[1][[0, 2, 1, 3, 2, 1, 3, 0][(q + i // 16) % 8]] + 12; x = punteo(m, .8 + .25 * (q == 0)); p = .32 + .36 * ((q * 3) % 4) / 3; pan(M, t0, x, p); pan(M, t0 + paso * 1.5, x, 1 - p, .24)
        if v >= .7: pan(M, t0 + (.012 if q % 2 else 0), marac(1 if q % 2 else .5), .62)
        if v >= .7 and q in (2, 6): t = T(.11); pan(M, t0, banda(ruido(.11), 900, 4200) * np.exp(-t * 45) * .085, .45)
        i += 1
M *= np.clip(np.arange(n) / SR / .8, 0, 1) * np.clip((D - np.arange(n) / SR) / 4, 0, 1); M *= .5 / np.abs(M).max()
G_ = np.zeros((2, n))
def soplo(a, v=.45): t = T(.6); pan(G_, a - .3, banda(ruido(.6), 300, 3600) * np.sin(np.pi * np.clip(t / .6, 0, 1)) ** 2 * .22, .5, v)
def pop(a, v=.7, m=76): t = T(.16); pan(G_, a, np.sin(2*np.pi*(f(m)*t + 120*(1 - np.exp(-t*50))/50)) * np.exp(-t * 34) * .2, .5 + .2 * (az.random() - .5), v)
def bien(a, v=.75):
    for i, m in enumerate((76, 83)): t = T(.9); pan(G_, a + i * .085, np.sin(2*np.pi*f(m)*t) * np.exp(-t * 6) * np.clip(t / .004, 0, 1) * .12, .45 + i * .1, v)
def mal(a, v=.8): t = T(.42); pan(G_, a, banda((np.sign(np.sin(2*np.pi*104*t)) + np.sign(np.sin(2*np.pi*110*t))) * .5 * np.exp(-t * 6) * np.clip(t / .005, 0, 1), 60, 900) * .16, .5, v)
def tecla(a, v=.45): t = T(.03); pan(G_, a, banda(ruido(.03) * np.exp(-t * 190), 1200, 6000) * .3, .5 + .2 * (az.random() - .5), v)
def moned(a, v=.5):
    for i, m in enumerate((95, 100)): t = T(.5); pan(G_, a + i * .06, (np.sin(2*np.pi*f(m)*t) + .4*np.sin(2*np.pi*f(m)*2.41*t)) * np.exp(-t * 11) * .07, .3 + .4 * az.random(), v)
def llav(a):
    for i in range(7): t = T(.2); m = 98 + az.random() * 12; pan(G_, a + i * .05 * (1 + az.random() * .4), np.sin(2*np.pi*f(m)*t) * np.exp(-t * 26) * .06, .35 + .3 * az.random())
def grave(a, v=.8): t = T(1.3); pan(G_, a, np.sin(2*np.pi*(38*t + 60*(1 - np.exp(-t*14))/14)) * np.exp(-t * 3.2) * .5, .5, v)
def tic(a, v=1): t = T(.05); pan(G_, a, banda(ruido(.05) * np.exp(-t * 130), 1400 if round(a * 2) % 2 else 2100, 7000) * .34, .5, v)
def trampa(a): t = T(.5); pan(G_, a, banda(ruido(.5), 200, 8000) * np.exp(-t * 42) * .9 + np.sin(2*np.pi*92*t) * np.exp(-t * 16) * .5, .5, 1.1); t = T(.7); pan(G_, a + .01, np.sin(2*np.pi*640*t + 6*np.sin(2*np.pi*31*t)) * np.exp(-t * 9) * .1, .5)
def motor(a, d): t = T(d); e = np.clip(t / .3, 0, 1) * np.clip((d - t) / .9, 0, 1); ph = 2*np.pi*np.cumsum(46 + 46 * t / d) / SR; pan(G_, a, banda(np.sign(np.sin(ph)) * .5 + np.sin(2 * ph) * .4 + ruido(d) * .12, 50, 700) * e * .17, .6)
for a in (8.1, 13.4, 14.6, 18.1, 20.2, 25.0, 29.4, 33.7, 37.3, 40.8, 43.1, 50, 55.96, 58.9, 61.7, 70.8, 77.6, 82.8, 90.9, 105.96, 111.05, 124.06, 130.9, 134.8, 143.4, 151.4, 155.3, 162.5, 167.7, 170.35, 175.3, 181.85, 185.6, 192.05, 198.45, 201.6, 228, 236.2, 248.05, 257.3, 265.7, 276.25, 283.3, 291.35, 296.1, 305, 310.65, 319.35, 330.2): soplo(a)
for a in (1.55, 5.5, 6.1, 23.2, 34.85, 45.5, 47.0, 51.3, 52.25, 52.5, 52.75, 54.25, 59.55, 60.4, 74.5, 75.6, 93.05, 94.2, 95.4, 96.4, 98.8, 126.4, 127.8, 128.95, 138.65, 142, 142.15, 142.3, 176.4, 187.4, 190.3, 219, 219.45, 219.9, 233.5, 233.7, 233.9, 249.8, 250.6, 252.3, 253.4, 254.9, 281.85, 309.1, 316.45, 317.75): pop(a)
for a in (8.2, 9.4, 48.6, 69.6, 81.0, 86.85, 104.8, 155.6, 156.9, 160.5, 196.0 - 2, 207.9, 264.3, 271.9, 284.85, 290.5, 294.5, 303.2): bien(a)
for a in (47.6, 146.85, 168.5, 195.3, 214.6, 231.7, 239.3, 245.45, 259.2, 300.9): mal(a)
for a in (39.4, 77.9, 88.4, 150.5, 212.3): grave(a, .7)
for a in (10.95, 32.35, 323.0): llav(a)
for i in range(11): moned(101.9 + i * .33, .4); moned(121.3 + i * .12, .3)
moned(53.7); moned(159.2)
for a, d, v in ((61.9 + 1.6, .7, 30), (64.25, .6, 30), (65.9, .7, 30), (67.3, .75, 30), (68.2, .5, 30), (222.6, 1.9, 9), (255.4, 1, 18), (311.9, .7, 20), (314, 1.35, 20)):
    for i in range(int(d * v)): tecla(a + i / v)
for i in range(40): tecla(77.9 + 2.2 * (i / 40) ** 1.5, .3)
trampa(212.93)
for i in range(8): tic(213.9 + i * .5, .35 + .09 * i)
for i in range(4): tic(325.8 + i * .5, .6)
motor(327.3, 3.0); motor(2.9, 1.8)
G_ *= .55 / max(.55, np.abs(G_).max())
for nom, L in (('musica', M), ('golpes', G_)):
    w = wave.open(sys.argv[2].replace('.wav', f'-{nom}.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(L, -1, 1).T * 32767).astype('<i2').tobytes()); w.close()
