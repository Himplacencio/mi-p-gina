"""Música propia para el video de donaciones: piano suave y un acorde que se abre cuando la luna llena la pantalla.
python3 sonido.py salida.wav [voz.wav]      Con voz, la música baja mientras se habla."""
import json, os, subprocess, sys
import numpy as np
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiempos.json"))); SR = 48000; N = int(E["fin"] * SR); L = np.zeros((N + SR * 8, 2)); az = np.random.default_rng(7)
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def pon(x, t, pan=0.0, v=1.0):
    i = int(t * SR); x = x[:len(L) - i]; a = (pan + 1) * np.pi / 4; L[i:i + len(x), 0] += x * v * np.cos(a); L[i:i + len(x), 1] += x * v * np.sin(a)
def piano(n, d=4.5, fuerza=.6):
    t = np.arange(int(d * SR)) / SR; f = hz(n); x = sum((fuerza ** (k * .55)) / k ** 1.25 * np.sin(2 * np.pi * f * k * np.sqrt(1 + .00035 * k * k) * t + k) * np.exp(-t * (.75 + .42 * k) * (f / 262) ** .35) for k in range(1, 9) if f * k < 9000)
    m = az.normal(0, 1, len(t)) * np.exp(-t * 90) * .05; return (x + m) * np.minimum(1, t / .006) * np.minimum(1, (d - t) / .3)
def colchon(ns, d, sube=1.6, brillo=.5):
    t = np.arange(int(d * SR)) / SR; x = np.zeros((len(t), 2))
    for n in ns:
        for k, (des, pan) in enumerate([(-.06, -.7), (.05, .7), (0, 0)]):
            f = hz(n + des); y = sum(brillo ** (h - 1) / h * np.sin(2 * np.pi * f * h * t + k * 2 + n) for h in range(1, 6)) * (1 + .12 * np.sin(2 * np.pi * (.11 + .03 * k) * t + n)); a = (pan + 1) * np.pi / 4; x[:, 0] += y * np.cos(a); x[:, 1] += y * np.sin(a)
    return x * (np.minimum(1, t / sube) * np.minimum(1, (d - t) / 1.8))[:, None]
def capa(x, t, v): i = int(t * SR); x = x[:len(L) - i]; L[i:i + len(x)] += x * v
P = 60 / 76          # un tiempo
AC = [(48, [60, 64, 67, 71]), (43, [59, 62, 67, 74]), (45, [60, 64, 69, 71]), (41, [57, 60, 64, 72])]
antes = E["c1"] - .1; k = 0; t = antes - 4 * P * int(antes / (4 * P)) - 4 * P
while t < E["fin"] - 1.5:
    b, ns = AC[k % 4]; abierto = t >= antes - .01; fin = t > E["g1"] - 2
    if t + 4 * P > 0:
        capa(colchon([b + 12] + ns[:3], 4 * P + 1.8, 1.2, .55 if abierto else .3), max(0, t), .030 if abierto else .020)
        for j, n in enumerate([ns[0], ns[2], ns[1], ns[3], ns[2], ns[1], ns[3], ns[2]]):
            u = t + j * P / 2
            if u < 0 or (not abierto and j % 2) or (fin and j % 2): continue
            pon(piano(n + (12 if abierto and j in (3, 6) else 0), 3.6, .5 + .2 * (j == 0)), u + az.uniform(0, .012), .5 * np.sin(j * 1.7), .105 * (1.15 if j == 0 else .8))
        if t >= 0: pon(piano(b, 5, .7), t, 0, .19); (abierto and pon(piano(b - 12, 5, .7), t, 0, .12))
    t += 4 * P; k += 1
# la luna que se acerca: aire que crece y un golpe suave al llenar la pantalla
d = 1.5; u = np.arange(int(d * SR)) / SR; r = az.normal(0, 1, len(u)); F = np.fft.rfft(r); w = np.fft.rfftfreq(len(u), 1 / SR); F *= np.exp(-(w / 1500) ** 2) * (w > 90); r = np.fft.irfft(F, len(u)); r /= np.abs(r).max(); pon(r * (u / d) ** 3 * np.minimum(1, (d - u) / .05), E["c1"] - 1.6, 0, .20)
u = np.arange(int(2.6 * SR)) / SR; pon(np.sin(2 * np.pi * (46 * u + 26 * (1 - np.exp(-u * 9)) / 9)) * np.exp(-u * 2.1), E["c1"] - .1, 0, .34)
def toque(t, f=1900, v=.05): u = np.arange(int(.12 * SR)) / SR; pon(np.sin(2 * np.pi * f * u) * np.exp(-u * 60), t, .1, v)
toque(E["toca"], 1500, .10); toque(E["toca"] + .07, 2250, .07)
for i in range(4): toque(E["b1"] + .95 + i * .22, 1250 + i * 140, .028)
for i, q in enumerate(("l1", "l2", "l3")): pon(piano(79 + [0, 4, 7][i], 3), E[q] - .05, .2, .10)
for n in (72, 76, 79, 84): pon(piano(n, 6), E["g1"] + (n - 72) * .02, (n - 78) / 12, .12)
# sala: ecos difusos
R = int(2.4 * SR); u = np.arange(R) / SR; H = az.normal(0, 1, (R, 2)) * (np.exp(-u * 2.7) * np.minimum(1, u / .012))[:, None]; n = 1 << int(np.ceil(np.log2(len(L) + R))); hu = np.fft.rfft(H, n, axis=0); ff = np.fft.rfftfreq(n, 1 / SR); hu *= (np.exp(-(ff / 5200) ** 2) * (ff > 180))[:, None]
S = np.fft.irfft(np.fft.rfft(L, n, axis=0) * hu, n, axis=0)[:len(L)]; L = L + S * (.20 * np.sqrt((L ** 2).mean()) / np.sqrt((S ** 2).mean()) * 2.2)
L = L[:N]; L *= np.minimum(1, (N - np.arange(N)) / (1.6 * SR))[:, None]; L *= .5 / np.abs(L).max()
if len(sys.argv) > 2:
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-af", "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float); v = np.pad(v, (0, max(0, N - len(v))))[:N]
    e = np.convolve(np.abs(v), np.ones(SR // 5) / (SR // 5), "same"); e = np.clip(e / .03, 0, 1); L = L * (1 - .62 * e)[:, None] + v[:, None]
L = np.tanh(L * 1.05) / 1.05
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sys.argv[1]], input=L.astype("<f4").tobytes(), check=True); print("pico", round(float(np.abs(L).max()), 3), "segundos", N / SR)
