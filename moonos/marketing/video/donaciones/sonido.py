"""Música propia para el video de donaciones: bajo profundo, acordes cálidos y aire que sube antes de cada cambio.
El carácter (136 golpes por minuto, grave y oscura, un acorde cada 4 golpes) lo pidió el dueño con un video de referencia; los
acordes, la melodía y los sonidos son nuestros. El compás se cuenta desde E["c1"], cuando la luna llena la pantalla.
python3 sonido.py salida.wav [voz.wav]      Con voz, la música baja mientras se habla.
TIEMPOS=corto.json python3 sonido.py …      la misma música para el video corto (corto.js)."""
import json, os, subprocess, sys
import numpy as np
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("TIEMPOS", "tiempos.json")))); SR = 48000; N = int(E["fin"] * SR); M = N + SR * 6; az = np.random.default_rng(11)
G = 60 / 136; C = 4 * G; T = np.arange(M) / SR; hz = lambda n: 440 * 2 ** ((n - 69) / 12); lim = lambda x: np.clip(x, 0, 1); sua = lambda x: lim(x) ** 2 * (3 - 2 * lim(x))
seco, sala = np.zeros((M, 2)), np.zeros((M, 2))          # lo directo y lo que va al eco
def pon(x, t, pan=0.0, v=1.0, eco=.3):
    i = int(round(t * SR)); j = max(0, -i); i = max(0, i); x = x[j:j + M - i]
    if len(x) == 0: return
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
    seco[i:i + len(x)] += x * v; sala[i:i + len(x)] += x * v * eco
def cuerda(n, d, corte, sube=.35, baja=.6):          # un acorde cálido: varias ondas apenas desafinadas, sin agudos
    t = np.arange(int(d * SR)) / SR; x = np.zeros((len(t), 2)); f = hz(n)
    for des, pan in ((-.09, -.85), (-.03, .35), (.04, -.35), (.10, .85)):
        g = f * 2 ** (des / 12); fa = az.uniform(0, 6.28, 40); y = sum(np.sin(2 * np.pi * g * h * t + fa[h] + .25 * np.sin(2 * np.pi * .23 * t + pan)) / h ** 1.05 / (1 + (g * h / corte) ** 4) ** .5 for h in range(1, 24) if g * h < corte * 3.2)
        a = (pan + 1) * np.pi / 4; x += np.stack([y * np.cos(a), y * np.sin(a)], 1)
    return x * (sua(t / sube) * sua((d - t) / baja))[:, None]
def bajo(n, d):          # con algo de armónicos, para que también se note en el parlante de un celular
    t = np.arange(int(d * SR)) / SR; f = hz(n); y = np.sin(2 * np.pi * f * t) + .34 * np.sin(4 * np.pi * f * t + .4) + .16 * np.sin(6 * np.pi * f * t + 1) + .07 * np.sin(8 * np.pi * f * t); return y * sua(t / .035) * sua((d - t) / .09) * (.82 + .18 * np.exp(-t * 3))
def gota(n, d=1.6, brillo=.35): t = np.arange(int(d * SR)) / SR; f = hz(n); return (np.sin(2 * np.pi * f * t) + brillo * np.sin(4 * np.pi * f * t) * np.exp(-t * 7) + brillo * .4 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 14)) * np.exp(-t * 3.6) * np.minimum(1, t / .004) * sua((d - t) / .2)
def campana(n, d=4): t = np.arange(int(d * SR)) / SR; f = hz(n); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 1.3), (2.0, .4, 2.2), (3.01, .16, 4), (5.4, .06, 9))) * np.minimum(1, t / .006) * sua((d - t) / .5)
def bombo(): t = np.arange(int(.42 * SR)) / SR; return np.sin(2 * np.pi * (47 * t + 62 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-t * 9) * np.minimum(1, t / .003) + .12 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 60)
def ruido(d, lo, hi): n = int(d * SR); F = np.fft.rfft(az.normal(0, 1, (n, 2)), axis=0); f = np.fft.rfftfreq(n, 1 / SR); F *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4))[:, None]; y = np.fft.irfft(F, n, axis=0); return y / np.abs(y).max()
def aire(t0, v=1.0, antes=.85, despues=.55):          # el aire que crece y llega justo en el cambio
    d = antes + despues; t = np.arange(int(d * SR)) / SR; e = np.where(t < antes, (t / antes) ** 2.6, np.exp(-(t - antes) * 7)) * sua((d - t) / .1); g = np.sin(np.pi * lim(t / d)); a, b, c = (ruido(d, *q)[:len(t)] for q in ((90, 420), (300, 1500), (1200, 4200)))
    pon((a * .9 + b * (.55 * g)[:, None] + c * (.22 * g ** 3)[:, None]) * e[:, None], t0 - antes, 0, .30 * v, .5)
# acordes: Si bemol, Fa con bajo en La, Sol menor y Do suspendido que resuelve (tono de Fa mayor)
AC = [(34, (58, 65, 69, 72, 74)), (33, (57, 60, 65, 69, 72)), (31, (58, 62, 65, 69, 74)), (36, (55, 60, 65, 67, 74))]
ME = {0: [(0, 81), (1.5, 77), (3, 74)], 1: [(0, 76), (2, 72)], 2: [(.5, 77), (2, 74), (3, 72)], 3: [(0, 79), (1.5, 76), (2.5, 72)]}
c1, f1, g1 = E["c1"], E["f1"], E["g1"]; k0 = -int(np.ceil(c1 / C)); golpes = []
for k in range(k0, int((E["fin"] - c1) / C) + 1):
    t = c1 + k * C; j = (k + E.get("giro", 0)) % 4; b, ns = AC[j]; lleno = k >= 0; quieto = f1 - .3 <= t < g1 - .3; final = t >= g1 - .3
    corte = 1500 if lleno and not quieto else 620 + 45 * (k - k0)
    if quieto: corte = 780
    for n in ns: pon(cuerda(n, C + .55, corte), t - .12, 0, (.040 if lleno and not quieto else .031) * (1.0 if n < 70 else .7), .35)
    if lleno or t > E["b1"] - .3: pon(bajo(b, C - .02), t, 0, .235 if lleno and not quieto else .13, .02)
    for i, (q, n) in enumerate(ME[j]):          # la melodía: suelta al principio, completa después del cambio
        if (not lleno or quieto) and i == 1: continue
        for r, (dt, v) in enumerate(((0, 1), (.75 * G, .36), (1.5 * G, .16))): pon(gota(n, 1.6, .35 if lleno else .15), t + q * G + dt, (-.35, .55, -.6)[r] if i % 2 else (.35, -.55, .6)[r], v * (.075 if lleno and not final else .06), .7)
    if lleno and not quieto and not final:
        for q in (0, 2, 2.75) if k % 2 else (0, 2):
            golpes.append(t + q * G); pon(bombo(), t + q * G, 0, .29 if q != 2.75 else .17, .03)
        for q in np.arange(.5, 4, 1): pon(ruido(.09, 2500, 6500) * np.exp(-np.arange(int(.09 * SR)) / SR * 70)[:, None], t + q * G, 0, .020 * (1.25 if q in (1.5, 3.5) else 1), .5)
# el acorde respira con cada golpe del bombo
resp = np.ones(M)
for t in golpes: i = int(t * SR); u = np.arange(min(int(.4 * SR), M - i)) / SR; resp[i:i + len(u)] = np.minimum(resp[i:i + len(u)], 1 - .30 * np.exp(-u * 11))
seco *= resp[:, None]; sala *= resp[:, None]
for t, v in E.get("aire") or [(E[q], v) for q, v in (("b1", .55), ("c1", 1.25), ("d1", .7), ("e1", .8), ("f1", .6), ("g1", 1.0))]: aire(t, v)
u = np.arange(int(2.2 * SR)) / SR; pon(np.sin(2 * np.pi * (43.6 * u + 34 * (1 - np.exp(-u * 10)) / 10)) * np.exp(-u * 2.2) * np.minimum(1, u / .004), c1, 0, .42, .1)
for n in (77, 81, 84): pon(campana(n), c1 + (n - 77) * .012, (n - 80) / 8, .05, .9)
for i, q in enumerate(("l1", "l2", "l3")): pon(campana((72, 77, 81)[i], 3), E[q], (-.3, 0, .3)[i], .085, .8)
for i in range(4): pon(gota(84 + (0, 2, 5, 9)[i], .7, .1), E.get("pruebas", E["b1"] + .95) + i * E.get("cada", .22), -.3 + i * .2, .04, .6)          # las cuatro pruebas que se marcan
pon(gota(89, .5, .5), E["toca"], .1, .11, .4); pon(gota(96, .7, .3), E["toca"] + .075, .1, .08, .6)
for n in (65, 72, 77, 81, 88): pon(campana(n, 5), g1 + (n - 65) * .010, (n - 77) / 14, .062, .9)
# sala
R = int(2.8 * SR); u = np.arange(R) / SR; H = az.normal(0, 1, (R, 2)) * (np.exp(-u * 2.3) * np.minimum(1, u / .02))[:, None]; n = 1 << int(np.ceil(np.log2(M + R))); ff = np.fft.rfftfreq(n, 1 / SR); hu = np.fft.rfft(H, n, axis=0) * (np.exp(-(ff / 3600) ** 2) / (1 + (220 / np.maximum(ff, 1)) ** 4))[:, None]
S = np.fft.irfft(np.fft.rfft(sala, n, axis=0) * hu, n, axis=0)[:M]; L = seco + S / np.sqrt((H ** 2).sum(0).mean()) * .95
L = L[:N] * sua((N - np.arange(N)) / (2.4 * SR))[:, None] * sua(np.arange(N) / (.05 * SR))[:, None]
L *= 10 ** (-3.2 / 20) / np.percentile(np.abs(L), 99.9)
if len(sys.argv) > 2:
    v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-af", "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float); v = np.pad(v, (0, max(0, N - len(v))))[:N]
    e = np.convolve(np.abs(v), np.ones(SR // 5) / (SR // 5), "same"); e = np.clip(e / .03, 0, 1); L = L * (1 - .66 * e)[:, None] + v[:, None]
L = np.tanh(L * 1.1) / 1.1; L *= min(1, .89 / np.abs(L).max())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sys.argv[1]], input=L.astype("<f4").tobytes(), check=True); print("pico", round(float(np.abs(L).max()), 3), "segundos", N / SR)
