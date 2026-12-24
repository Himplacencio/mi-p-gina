"""Sonido propio del video de la bola (nada descargado): python sonido.py salida.wav
Todo cae en una grilla de 0,3 s y da la vuelta: el final empalma con el principio."""
import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR, D = 48000, 19.2; N = int(SR * D); az = np.random.default_rng(11)
def vacio(): return np.zeros((N, 2))
def pon(m, t, s, v=1., pan=0.):
    i = (int(t * SR) + np.arange(len(s))) % N; m[i, 0] += s * v * np.sqrt((1 - pan) / 2) * 1.414; m[i, 1] += s * v * np.sqrt((1 + pan) / 2) * 1.414
def T(d): return np.arange(int(d * SR)) / SR
def banda(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)
def bajo(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def nota(n): return 440 * 2 ** ((n - 69) / 12)
def vidrio(f, d=1.1, dur=1.):                                     # modos de una copa chica
    t = T(d); s = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * q / dur) for r, a, q, p in ((1, 1, 5.5, 0), (2.006, .28, 8, 1), (2.76, .34, 11, .4), (4.07, .16, 18, 2), (5.42, .11, 26, .7), (8.2, .05, 45, .2)))
    c = banda(az.standard_normal(len(t)), 3500, 11000) * np.exp(-t * 420) * .5; return (s * (1 - np.exp(-t * 2500)) + c) * .5
def tecla(grave=1.):                                              # la tecla que baja: golpe corto y seco
    t = T(.16); return np.sin(2 * np.pi * (95 * grave + 120 * np.exp(-t * 60)) * t) * np.exp(-t * 38) * .8 + banda(az.standard_normal(len(t)), 700, 3800) * np.exp(-t * 150) * .55
def clic():
    t = T(.03); return banda(az.standard_normal(len(t)), 1800, 8000) * np.exp(-t * 380)
def aire(d, f0, f1, forma):                                        # soplido con filtro que se mueve
    n = int(d * SR); x = az.standard_normal(n); y = np.zeros(n); lp = bp = 0.; s = np.linspace(0, 1, n); f = 2 * np.sin(np.pi * np.minimum(f0 * (f1 / f0) ** s, 9000) / SR)
    for i in range(n): lp += f[i] * bp; hp = x[i] - lp - .55 * bp; bp += f[i] * hp; y[i] = bp
    return y * forma(s) * .3
efe, mus = vacio(), vacio()
# ---- golpes de la bola
E = [62, 66, 69, 71, 74, 76, 78, 81, 86]                           # re mayor pentatónica, subiendo con el dock
for i, (t, n) in enumerate(zip((2.4, 3.0, 3.6, 3.9, 4.2, 4.8, 5.4, 6.0, 6.6), E)): pon(efe, t, vidrio(nota(n + 12)), .62, -.35 + .09 * i); pon(efe, t, tecla(1 + .03 * i), .75, -.3 + .08 * i)
pon(efe, .0 + 1.17, clic(), 1.0, -.2); pon(efe, 1.25, clic(), .55, -.2)
pon(efe, 1.36, aire(1.02, 2600, 420, lambda s: np.minimum(1, s * 9) * (1 - s) ** 1.3), .55, .1)
pon(efe, 6.62, aire(1.76, 380, 3000, lambda s: np.sin(np.pi * s ** .75) ** 1.4), .85, .15)
pon(efe, 8.4, vidrio(nota(93), .8), .5, .35); pon(efe, 8.4, clic(), .9, .35)
for k, n in enumerate((74, 78, 81, 83, 86, 88, 90, 93)): pon(efe, 8.50 + .038 * k, vidrio(nota(n + 5), .35, .35), .13, .1 + .05 * k)
pon(efe, 9.0, vidrio(nota(86)), .55, .3); pon(efe, 9.0, tecla(1.1), .55, .3); pon(efe, 9.3, vidrio(nota(90)), .5, .25); pon(efe, 9.3, tecla(1.25), .55, .25); pon(efe, 9.3, clic(), .6, .25)
pon(efe, 9.6, vidrio(nota(81), 1.4), .5, -.1)
# rueda y sube el volumen: el tono y la fuerza suben con la barra
t = T(2.4); s = t / 2.4; x = np.interp(t + 9.6, [9.6, 10.2, 10.6, 11.0, 11.4, 11.8, 12.0], [0, 0, .045, .20, .46, .82, 1]); v = np.gradient(x, t); v /= v.max()
rueda = banda(az.standard_normal(len(t)), 900, 5200) * v ** .7 * (.75 + .25 * np.sin(2 * np.pi * 17 * np.cumsum(v) / SR * 2.4)); pon(efe, 9.6, rueda, .30, .1)
fase = 2 * np.pi * np.cumsum(nota(62 + 12 * x)) / SR; pon(efe, 9.6, (np.sin(fase) + .4 * np.sin(2 * fase) + .2 * np.sin(3 * fase)) * x ** 1.3 * np.minimum(1, (2.4 - t) / .03), .12, .1)
for u in np.arange(.15, 1, .17): pon(efe, 9.6 + np.interp(u, x, t), clic(), .28, .1)
# salto con la palanca, dos rebotes y el botón de la luna
t = T(.5); pon(efe, 12.0, np.sin(2 * np.pi * (180 * t + 160 * t ** 2 + 6 * np.sin(2 * np.pi * 26 * t) / 26)) * np.exp(-t * 11), .42, .1); pon(efe, 12.0, tecla(.8), .8, .1); pon(efe, 12.02, aire(1.12, 900, 2300, lambda s: np.sin(np.pi * s) ** 1.6), .48, .1)
pon(efe, 13.2, vidrio(nota(86), 1.2), .62, -.1); pon(efe, 13.2, tecla(1.), .6, -.1); pon(efe, 13.62, vidrio(nota(86), .8, .7), .32, -.08); pon(efe, 13.86, vidrio(nota(86), .5, .5), .16, -.06)
pon(efe, 14.1, aire(.3, 500, 3800, lambda s: s ** 2.2), .35)
t = T(2.2); pon(efe, 14.4, np.sin(2 * np.pi * (43 * t - 22 * np.exp(-t * 9) / 9 * -1)) * np.exp(-t * 2.6) * np.minimum(1, t * 400), 1.05); pon(efe, 14.4, tecla(.6), 1.2); pon(efe, 14.4, clic(), 1.3); pon(efe, 14.43, aire(.7, 5200, 180, lambda s: (1 - s) ** 1.6), .55)
pon(efe, 14.46, vidrio(nota(62), 2.2, 2.4), .42)
pon(efe, 16.2, vidrio(nota(74), 2., 2.2), .30, -.2); pon(efe, 16.35, vidrio(nota(81), 2., 2.2), .24, .2); pon(efe, 16.5, vidrio(nota(86), 2.2, 2.4), .22, 0)
pon(efe, 18.0, clic(), .5, .3); pon(efe, 18.42, aire(.42, 500, 6500, lambda s: np.sin(np.pi * s) ** 1.2), .5); pon(efe, 18.46, vidrio(nota(98), .9), .16, .2)
# ---- música: ocho compases, dos vueltas de cuatro acordes; después de apagar la luz queda solo el colchón
ACO = [(38, (62, 66, 69, 73, 76)), (35, (62, 66, 69, 71, 78)), (43, (59, 62, 66, 69, 74)), (45, (61, 64, 69, 71, 76))]
def colchon(n, d):
    t = T(d + 1.2); e = np.minimum(1, t / .9) * np.minimum(1, (d + 1.2 - t) / 1.2); s = 0
    for de in (-.09, .0, .08): f = nota(n + de); s = s + sum(np.sin(2 * np.pi * f * h * t + az.uniform(0, 6)) / h ** 1.7 for h in range(1, 7))
    return s * e / 3
def punteo(n, br):
    t = T(.7); f = nota(n); return sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (6 + 4 * h)) / h ** (2.2 - br) for h in range(1, 9)) * (1 - np.exp(-t * 900))
for c in range(8):
    b, a = ACO[c % 4]; t0 = c * 2.4; osc = 14.4 <= t0 + .01 < 19.2
    for j, n in enumerate(a): pon(mus, t0 - .25, colchon(n, 2.4), .050 if not osc else .062, (-.6, .5, -.3, .3, 0)[j])
    pon(mus, t0 - .05, colchon(b, 2.4), .11)
    if 2.4 <= t0 < 14.3:
        for k in range(8):
            if t0 + k * .3 > 14.0 or (6.6 < t0 + k * .3 < 8.3) or 12.0 <= t0 + k * .3 < 13.1: continue
            pon(mus, t0 + k * .3, punteo(a[(k * 2 + c) % 5] + 12 * (k % 3 == 2), .5), .085, .5 * np.sin(k * 2.1 + c))
        for k in range(4):
            tt = t0 + k * .6
            if (6.6 < tt < 8.4) or (12.0 < tt < 13.2) or tt > 13.9: continue
            t = T(.32); pon(mus, tt, np.sin(2 * np.pi * (48 * t + 5.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 13) * np.minimum(1, t * 900), .46)
            q = T(.05); pon(mus, tt + .3, banda(az.standard_normal(len(q)), 6000, 14000) * np.exp(-q * 110), .10, .2)
# eco de sala, que da la vuelta con el video
def sala(x, d, brillo):
    t = np.arange(N) / SR; r = np.stack([az.standard_normal(N), az.standard_normal(N)], 1) * np.exp(-t * 6.9 / d)[:, None]; r = bajo(r, brillo); r /= np.sqrt((r ** 2).sum(0)); return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(r, axis=0), N, axis=0)
final = efe + .22 * sala(efe, 1.6, 7000) + mus + .45 * sala(mus, 2.4, 4200)
final = np.tanh(final / np.abs(final).max() * 1.75) / np.tanh(1.75) * .89
wavfile.write(sys.argv[1], SR, (final * 32767).astype('int16')); r = np.sqrt((final ** 2).mean(1))
print('rms por segundo', [round(float(np.sqrt((final[i * SR:(i + 1) * SR] ** 2).mean())), 3) for i in range(19)], 'salto del bucle', round(float(np.abs(final[0] - final[-1]).max()), 4))
