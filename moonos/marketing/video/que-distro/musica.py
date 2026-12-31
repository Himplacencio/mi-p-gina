#!/usr/bin/env python3
"""Música de fondo propia, muy suave: acordes largos y unas notas sueltas.   musica.py <segundos> <salida.wav>"""
import sys, wave, numpy as np
D, SR = float(sys.argv[1]), 48000; n = int(D * SR); L = np.zeros((2, n)); az = np.random.default_rng(7); f = lambda m: 440 * 2 ** ((m - 69) / 12)
AC = [[45, 57, 60, 64, 71], [41, 53, 60, 64, 67], [48, 55, 60, 64, 71], [43, 55, 59, 62, 69]]; P = 8.0
def suma(t0, x, pan):
    i = int(t0 * SR); m = min(len(x), n - i)
    if m > 0: L[0, i:i+m] += x[:m] * np.sqrt(1 - pan); L[1, i:i+m] += x[:m] * np.sqrt(pan)
for k in range(int(D / P) + 1):
    t = np.arange(int((P + 3) * SR)) / SR; env = np.clip(t / 2.5, 0, 1) * np.clip((P + 3 - t) / 3, 0, 1); env = env * env * (3 - 2 * env)
    for j, m in enumerate(AC[k % 4]):
        for d in (-.06, .06): suma(k * P, sum(np.sin(2*np.pi*f(m + d)*h*t + j + h) / h ** 2.4 for h in (1, 2, 3)) * env * (.09 if j else .13), .5 + d * 5)
    for q in range(8):
        if az.random() < .5:
            t = np.arange(int(2.6 * SR)) / SR; m = int(az.choice(AC[k % 4][1:])) + 12; x = np.sin(2*np.pi*f(m)*t + .6*np.sin(4*np.pi*f(m)*t)*np.exp(-t*5)) * np.exp(-t * 2.2) * np.clip(t / .008, 0, 1) * .07; p = az.uniform(.3, .7)
            for e, g in ((0, 1), (.375, .4), (.75, .18)): suma(k * P + q + e, x * g, p if not e else 1 - p)
fu = np.clip(np.arange(n) / SR / 2, 0, 1) * np.clip((D - np.arange(n) / SR) / 4, 0, 1); L = L * fu; L *= .5 / np.abs(L).max()
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((L.T * 32767).astype('<i2').tobytes()); w.close()
