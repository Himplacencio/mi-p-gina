"""Música y efectos propios del video de felices fiestas: python sonido.py salida.wav
La melodía es «Jingle Bells» (J. Pierpont, 1857: dominio público), tocada con instrumentos hechos aquí con matemáticas.
120 pulsos por minuto: cada pulso dura 0,5 s y los cortes del video caen en los pulsos."""
import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR, D = 48000, 23.5; N = int(SR * (D + 3)); az = np.random.default_rng(24)
def vacio(): return np.zeros((N, 2))
def pon(m, t, s, v=1., pan=0.):
    i = int(t * SR); a = max(0, -i); i = max(0, i); s = s[a:a + N - i]; m[i:i + len(s), 0] += s * v * np.sqrt((1 - pan) / 2) * 1.414; m[i:i + len(s), 1] += s * v * np.sqrt((1 + pan) / 2) * 1.414
def T(d): return np.arange(int(d * SR)) / SR
def banda(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)
def bajo(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def alto(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x, axis=0)
def nota(n): return 440 * 2 ** ((n - 69) / 12)
def ruido(d): return az.standard_normal(int(d * SR))
# ---- instrumentos
def cajita(n, d=1.3):                                               # caja de música
    t = T(d); f = nota(n); s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 4.2), (2.0, .22, 7), (3.01, .10, 12), (5.4, .13, 24), (8.9, .05, 45))); c = banda(ruido(d), 4000, 11000) * np.exp(-t * 600) * .22; return (s + c) * (1 - np.exp(-t * 3000)) * .5
def campana(n, d=1.6):                                              # campanitas brillantes
    t = T(d); f = nota(n); return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * q) for r, a, q, p in ((1, .7, 3, 0), (2, .5, 3.6, 1), (3, .25, 5, .4), (4.2, .3, 7, 2), (5.43, .18, 10, .7), (6.8, .09, 15, .2))) * (1 - np.exp(-t * 4000)) * .42
def punteo(n, d=.5, br=1.):                                         # sintetizador que lleva la melodía cuando entra el ritmo
    t = T(d); f = nota(n); s = sum(np.sin(2 * np.pi * f * h * (1 + c) * t + h) / h ** 1.15 * np.exp(-t * (3.5 + 2.6 * h / br)) for h in range(1, 13) for c in (-.0022, .0025)); return s * (1 - np.exp(-t * 1400)) * .30
def bajo_(n, d=.24):
    t = T(d); f = nota(n); s = np.tanh(1.7 * (np.sin(2 * np.pi * f * t) + .42 * np.sin(4 * np.pi * f * t) + .15 * np.sin(6 * np.pi * f * t))); return s * np.minimum(1, t * 500) * np.minimum(1, (d - t) / .03) * .55
def colchon(n, d):
    t = T(d + .7); e = np.minimum(1, t / .12) * np.minimum(1, (d + .7 - t) / .7); s = 0
    for de in (-.10, .0, .09): f = nota(n + de); s = s + sum(np.sin(2 * np.pi * f * h * t + az.uniform(0, 6)) / h ** 1.5 for h in range(1, 8))
    return s * e / 3
def bombo(): t = T(.36); return np.tanh(1.8 * np.sin(2 * np.pi * (46 * t + 7.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9.5)) * .95 + banda(ruido(.36), 1500, 6000) * np.exp(-t * 320) * .22
def palma():
    t = T(.22); e = sum(np.where(t >= o, np.exp(-(t - o) * k), 0) for o, k in ((0, 260), (.011, 260), (.022, 26))); return banda(ruido(.22), 900, 5200) * e * .42
def platillo(d=.045, k=95): t = T(d); return alto(ruido(d), 7500) * np.exp(-t * k) * .32
def cascabel(): t = T(.15); return sum(np.sin(2 * np.pi * f * t + f) for f in (5230, 6170, 7340, 8410, 9870)) * np.exp(-t * 34) * (1 - np.exp(-t * 900)) * .055 + alto(ruido(.15), 8500) * np.exp(-t * 48) * .10
# ---- efectos
def aire(d, f0, f1, forma):
    n = int(d * SR); x = ruido(d)[:n]; y = np.zeros(n); lp = bp = 0.; s = np.linspace(0, 1, n); f = 2 * np.sin(np.pi * np.minimum(f0 * (f1 / f0) ** s, 9000) / SR)
    for i in range(n): lp += f[i] * bp; hp = x[i] - lp - .55 * bp; bp += f[i] * hp; y[i] = bp
    return y * forma(s) * .3
def pop(f=420): t = T(.11); return np.sin(2 * np.pi * (f * t + f * .9 * t ** 2 * 6)) * np.exp(-t * 42) * .6
def clic(k=1.): t = T(.03); return banda(ruido(.03), 1800 * k, min(9000, 8000 * k)) * np.exp(-t * 380) * .8
def tecla(): t = T(.05); g = az.uniform(.85, 1.2); return banda(ruido(.05), 1400 * g, 5200 * g) * np.exp(-t * 160) * .42 + np.sin(2 * np.pi * 190 * g * t) * np.exp(-t * 90) * .12
def tic(f=1900): t = T(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * .4
def trueno(d=2.4, g=1.): t = T(d); return (np.tanh(2 * np.sin(2 * np.pi * (40 * g * t + 5 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.4)) * .9 + bajo(ruido(d), 900) * np.exp(-t * 4.2) * 1.1) * np.minimum(1, t * 600)
def chispas(d=1.5): t = T(d); return alto(ruido(d), 4200) * (az.random(len(t)) < .010 * np.exp(-t * 1.4)).astype(float) * 2.4 * np.minimum(1, t / .16)
mus, efe, eco = vacio(), vacio(), vacio()
# ---- la canción: (pulso, nota, dura). Re mayor.
A = [(0, 66, 1), (1, 66, 1), (2, 66, 2), (4, 66, 1), (5, 66, 1), (6, 66, 2), (8, 66, 1), (9, 69, 1), (10, 62, 1.5), (11.5, 64, .5), (12, 66, 4)]
B1 = [(0, 67, 1), (1, 67, 1), (2, 67, 1.5), (3.5, 67, .5), (4, 67, 1), (5, 66, 1), (6, 66, 1), (7, 66, .5), (7.5, 66, .5), (8, 66, 1), (9, 64, 1), (10, 64, 1), (11, 66, 1), (12, 64, 2), (14, 69, 2)]
B2 = B1[:8] + [(8, 69, 1), (9, 69, 1), (10, 67, 1), (11, 64, 1), (12, 62, 4)]
AC = {'D': (38, (62, 66, 69, 74)), 'G': (43, (59, 62, 67, 71)), 'A': (45, (61, 64, 69, 73)), 'E': (40, (59, 64, 68, 71)), 'Bm': (47, (59, 62, 66, 71))}
u = .25                                                            # la melodía va al doble: cada tiempo de la partitura dura 0,25 s
# 0-4 s: solo la caja de música, con cascabeles suaves
for p, n, d in A: pon(eco, .02 + p * u, cajita(n + 12, 1.6), .50, .25 * np.sin(p)); pon(eco, .02 + p * u, cajita(n, 1.4), .16, -.2)
for c, a in enumerate(('D', 'D', 'Bm', 'A')):
    for j, n in enumerate(AC[a][1]): pon(mus, c * 1., colchon(n, 1.), .030, (-.5, .4, -.2, .3)[j])
    pon(mus, c * 1., colchon(AC[a][0] + 12, 1.), .040)
for k in range(16): pon(mus, k * .25, cascabel(), .22 + .16 * (k % 2 == 0) + .02 * k, .3 * (-1) ** k)
pon(efe, 3.0, aire(1.0, 500, 7000, lambda s: s ** 2.4), .42); [pon(mus, 3.5 + .0625 * i, palma(), .10 + .05 * i) for i in range(8)]
# 4-18 s: entra el ritmo
FR = [(4, B1, ('G', 'D', 'A', 'A')), (8, A, ('D', 'D', 'Bm', 'D')), (12, B2, ('G', 'D', 'A', 'D'))]
def callado(t): return 13.45 <= t < 14.98 or 17.0 <= t < 18                # al bajar la luz queda solo el bajo; antes del cero, solo el reloj
for t0, me, ac in FR:
    for p, n, d in me:
        t = t0 + p * u
        if t >= 15.99 or callado(t): continue
        pon(mus, t, punteo(n + 12, .30 + .2 * d, 1.1), .40, .12); pon(eco, t, campana(n + 24, .9), .085, -.25); pon(mus, t, punteo(n, .3, .7), .16, -.12)
for k in range(28):                                                 # compases de un segundo entre 4 y 18
    pass
for s in range(4, 18):
    ac = {4: 'G', 5: 'D', 6: 'A', 7: 'A', 8: 'D', 9: 'D', 10: 'Bm', 11: 'D', 12: 'G', 13: 'D', 14: 'Bm', 15: 'G', 16: 'A', 17: 'A'}[s]; b, a = AC[ac]
    for q in range(2):
        t = s + .5 * q
        if not callado(t): pon(mus, t, bombo(), .80); pon(mus, t + .25, platillo(.12, 26), .30, .2)
        if q == 1 and not callado(t): pon(mus, t, palma(), .55)
        for h in range(4): pon(mus, t + .125 * h, platillo(), (.20, .09, .16, .09)[h] * (1 if not callado(t) else .5), .35)
        for h in (0, .25): pon(mus, t + h, cascabel(), .42 if not callado(t) else .22, -.3)
    for h in range(8):
        if h % 2 == 0 and not callado(s + h * .125): continue              # el bajo entra a contratiempo del bombo
        if s < 17: pon(mus, s + h * .125, bajo_(b + (12 if h in (3, 7) else 0), .13), .46 if not callado(s) else .34)
    if s < 17:
        for j, n in enumerate(a): pon(mus, s, colchon(n, .95), .034 if not callado(s) else .026, (-.6, .5, -.3, .4)[j])
for i in range(8): pon(mus, 7.5 + .0625 * i, palma(), .12 + .04 * i)
# 16-18 s: la cuenta regresiva. Los números bajan rápido, después 3, 2, 1
for i, x in enumerate(np.cumsum(np.concatenate([[0], np.linspace(.030, .085, 15)]))): pon(efe, 16.0 + x, tic(1500 + 40 * (15 - i)), .42, .4 * np.sin(i))
for i, t in enumerate((16.9, 17.25, 17.6)): pon(efe, t, campana((74, 74, 74)[i], .8), .50); pon(efe, t, bombo(), .62); pon(efe, t, tic(1100), .5)
pon(efe, 16.7, aire(1.3, 300, 6500, lambda s: s ** 2.2), .75)
# 18 s: «2027» y fuegos artificiales
pon(efe, 18.0, trueno(3.0), 1.0)
for t, g, p, v in ((18.18, 1.3, -.5, .42), (18.42, 1.15, .5, .48), (18.72, 1.4, -.6, .36), (18.95, 1.25, .6, .42), (19.25, 1.05, 0, .48), (19.5, 1.35, -.4, .34)): pon(efe, t, trueno(1.4, g), v, p); pon(efe, t + .12, chispas(1.4), .34, p)
pon(efe, 18.1, chispas(1.8), .42, .1)
for c, a in enumerate(('D', 'G', 'A', 'D')):                         # final: campanas y acordes largos
    t = 18 + c * .5
    for j, n in enumerate(AC[a][1]): pon(mus, t, colchon(n, .5), .060, (-.6, .5, -.3, .4)[j]); pon(eco, t, campana(n + 12, 2.0), .13, (-.6, .5, -.3, .4)[j])
    pon(mus, t, bajo_(AC[a][0], .46), .55); pon(mus, t, bombo(), .6)
    for h in range(4): pon(mus, t + h * .125, cascabel(), .42, .3 * (-1) ** h)
for p, n in enumerate((78, 78, 78, 78, 78, 78, 78, 81, 74, 76, 78)): pass
for t, n in ((18.0, 78), (18.25, 78), (18.5, 78), (18.75, 79), (19.0, 81), (19.25, 79), (19.5, 78), (19.75, 76)): pon(eco, t, campana(n + 12, 1.6), .20)
for c, (a, d) in enumerate((('D', 1.), ('Bm', 1.), ('G', .5), ('A', .5))):   # 20-23: queda la caja de música, como al principio
    t = 20 + (0, 1, 2, 2.5)[c] - (0 if c < 2 else 1.0) * 0
    for j, n in enumerate(AC[a][1]): pon(mus, 20 + (0, .75, 1.25, 1.625)[c], colchon(n, (.75, .5, .375, .375)[c]), .030, (-.5, .4, -.2, .3)[j])
for p, n in ((0, 66), (.25, 66), (.5, 66), (1.0, 66), (1.25, 69), (1.5, 62), (1.75, 64)): pon(eco, 20 + p, cajita(n + 12, 1.5), .46, .2 * np.sin(p * 5))
for j, n in enumerate((50, 57, 62, 66, 69, 74)): pon(mus, 22.0, colchon(n, 1.4), .040, (-.6, .5, -.3, .4, 0, .2)[j]); pon(eco, 22.0 + .045 * j, cajita(n + 24, 2.4), .34, (-.5, .4, -.2, .3, 0, .1)[j])
pon(mus, 22.0, bombo(), .7); pon(mus, 22.0, bajo_(38, .9), .5); pon(eco, 22.5, campana(90, 2.), .10, .3)
# ---- efectos calzados con la imagen
for t, f in ((1.50, 380), (1.74, 440), (1.98, 500), (2.22, 560), (2.46, 640)): pon(efe, t, pop(f), .40, .3 * np.sin(f)); pon(efe, t, clic(.8), .16)
pon(efe, 3.95, aire(.55, 400, 3600, lambda s: np.sin(np.pi * s) ** 1.3), .62); [pon(efe, 4.0 + .055 * i, pop(330 + 45 * i), .22, -.4 + .13 * i) for i in range(7)]
for t in (4.34, 4.71): pon(efe, t, pop(260), .34, .5)
pon(efe, 5.42, aire(.66, 350, 6500, lambda s: s ** 1.7 * np.minimum(1, (1 - s) * 14)), .95)
for i in range(6): pon(efe, 6.02 + .055 * i, pop(520 + 70 * i), .26, -.3 + .12 * i)
pon(efe, 6.6, campana(86, 1.2), .16, .1); pon(efe, 7.12, aire(.36, 2200, 600, lambda s: np.sin(np.pi * s)), .34); pon(efe, 7.42, campana(93, 1.2), .20); pon(efe, 7.66, aire(.42, 500, 6000, lambda s: s ** 1.6 * np.minimum(1, (1 - s) * 14)), .75)
for i in range(10): pon(efe, 7.98 + .045 * i, pop(300 + 24 * ((i * 7) % 10)), .15, -.5 + .1 * i)
pon(efe, 8.93, clic(), .55, .3); pon(efe, 9.44, aire(.4, 700, 2300, lambda s: np.sin(np.pi * s)), .32); pon(efe, 9.85, pop(470), .55); pon(efe, 9.85, clic(.9), .5); pon(efe, 9.87, campana(81, 1.), .20); pon(efe, 10.13, aire(.34, 900, 3000, lambda s: np.sin(np.pi * s) ** 1.4), .34)
pon(efe, 10.98, aire(.56, 420, 5200, lambda s: np.sin(np.pi * s ** .9) ** 1.3), .70); pon(efe, 11.5, pop(240), .5)
for t in np.arange(11.98, 12.74, .058): pon(efe, t + az.uniform(-.01, .01), tecla(), .34, .1)
pon(efe, 12.2, pop(620), .22, .3); pon(efe, 13.2, aire(.32, 2600, 300, lambda s: np.sin(np.pi * s)), .6); pon(efe, 13.5, trueno(1.2, 1.1), .34)
for t in np.arange(13.55, 14.74, .064): pon(efe, t + az.uniform(-.014, .014), tecla(), .50, -.1)
for i in range(30): pon(efe, 14.98 + .30 * az.random() + .006 * i, clic(az.uniform(.7, 1.1)), .16, az.uniform(-.5, .5))
pon(efe, 15.7, aire(.34, 500, 5600, lambda s: s ** 1.7 * np.minimum(1, (1 - s) * 14)), .7); pon(efe, 19.72, aire(.30, 3000, 300, lambda s: np.sin(np.pi * s)), .5)
for t in np.linspace(20.03, 20.4, 14): pon(efe, t, tecla(), .46)
for t in (20.74, 21.06): [pon(efe, t + .018 * i, pop(500 + 60 * ((i * 5) % 9)), .13, az.uniform(-.5, .5)) for i in range(13)]
[pon(efe, 21.62 + .014 * i, pop(480 + 50 * ((i * 5) % 9)), .10, az.uniform(-.5, .5)) for i in range(12)]
# ---- sala y salida
def sala(x, d, brillo):
    n = int(SR * d * 1.2); t = np.arange(n) / SR; r = az.standard_normal((n, 2)) * np.exp(-t * 6.9 / d)[:, None]; r = alto(bajo(r, brillo), 180); r /= np.sqrt((r ** 2).sum(0)); m = N + n; return np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(r, m, axis=0), m, axis=0)[:N]
final = mus + .16 * sala(mus, 1.1, 6500) + eco + .55 * sala(eco, 2.4, 6500) + efe * .92 + .20 * sala(efe, 1.5, 6000)
final = final[:int(SR * D)]; t = np.arange(len(final)) / SR; final *= np.minimum(1, (D - t) / .9)[:, None] * np.minimum(1, t / .01)[:, None]
final = alto(final, 28); niv = np.percentile(np.abs(final), 99.7); final = np.tanh(final / niv * .92) * .90
wavfile.write(sys.argv[1], SR, (final * 32767).astype('int16')); print('nivel por segundo (dB)', [round(float(20 * np.log10(np.sqrt((final[i * SR:(i + 1) * SR] ** 2).mean()) + 1e-6)), 1) for i in range(int(D))], 'pico', round(float(np.abs(final).max()), 3))
