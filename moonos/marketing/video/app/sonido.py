"""Música y efectos propios del video de la app: python sonido.py salida.wav
Todo está hecho aquí con matemáticas: no usa ninguna grabación ni canción de otra persona. 124 golpes por minuto; los cortes del video caen en los golpes."""
import sys, os, numpy as np
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt, fftconvolve
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ritmo import T, DUR
SR = 48000; N = int(SR * (DUR + .05)); az = np.random.default_rng(124); PI2 = 2 * np.pi; b = lambda n: n * T
def vacio(): return np.zeros((N + 4 * SR, 2))
def pon(m, t, s, v=1., pan=0.):
    i = int(round(t * SR)); a = max(0, -i); i = max(0, i)
    if s.ndim == 1: s = np.stack([s * np.sqrt((1 - pan) / 2), s * np.sqrt((1 + pan) / 2)], 1) * 1.414
    s = s[a:a + len(m) - i]; m[i:i + len(s)] += s * v
def ti(d): return np.arange(int(d * SR)) / SR
def fil(x, f, tipo, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x, axis=0)
def banda(x, a, z, o=2): return fil(x, [a, z], 'bandpass', o)
def bajo(x, f, o=2): return fil(x, f, 'lowpass', o)
def alto(x, f, o=2): return fil(x, f, 'highpass', o)
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def ruido(d, c=1): r = az.standard_normal((int(d * SR), c)); return r[:, 0] if c == 1 else r
def corta(s, d=.006): n = min(len(s), int(d * SR)); s = s.copy(); e = np.linspace(1, 0, n); s[-n:] *= e if s.ndim == 1 else e[:, None]; return s


# ---------- batería ----------
def bombo(): t = ti(.40); return corta(np.tanh(2.3 * np.sin(PI2 * (47 * t + 2.9 * (1 - np.exp(-t * 36)) + .55 * (1 - np.exp(-t * 260)))) * np.exp(-t * 7.2)) * .92 + banda(ruido(.40), 1800, 7000) * np.exp(-t * 420) * .30, .03)
def palma():
    t = ti(.34); e = sum(np.where(t >= o, np.exp(-(t - o) * k), 0) * g for o, k, g in ((0, 300, .7), (.010, 300, .8), (.021, 34, 1.), (.021, 11, .16)))[:, None]; return corta(banda(ruido(.34, 2), 950, 6800) * e * .50, .02)
def chasquido(): t = ti(.16); return banda(ruido(.16), 1700, 5200) * np.exp(-t * 85) * .55 + np.sin(PI2 * 1980 * t) * np.exp(-t * 130) * .22
def metal(t): return sum(np.sign(np.sin(PI2 * f * t + i)) for i, f in enumerate((411.6, 608.8, 739.2, 1045.4, 1600., 1080.)))
def platillo(k=75, d=.10): t = ti(d); return corta(alto(metal(t) * .10 + ruido(d) * .45, 7600, 3) * np.exp(-t * k) * .55, .01)
def abierto(): t = ti(.30); return corta(alto(metal(t) * .10 + ruido(.30) * .42, 7000, 3) * np.exp(-t * 11) * .42, .04)
def maraca(): t = ti(.10); return banda(ruido(.10), 5200, 12500) * np.minimum(1, t / .016) * np.exp(-t * 46) * .55
def tok(f=1650): t = ti(.06); return (np.sin(PI2 * f * t) + .6 * np.sin(PI2 * f * 1.52 * t)) * np.exp(-t * 95) * .42
def choque(d=2.4): t = ti(d); return corta(alto(ruido(d, 2) * .5 + metal(t)[:, None] * .045, 3800, 2) * (np.exp(-t * 2.3) * np.minimum(1, t * 900))[:, None] * .42, .3)
def cascabel(): t = ti(.20); return sum(np.sin(PI2 * f * t + f) for f in (5230, 6170, 7340, 8410, 9870)) * np.exp(-t * 26) * (1 - np.exp(-t * 700)) * .055 + alto(ruido(.20), 8500) * np.exp(-t * 40) * .09
# ---------- instrumentos ----------
def bajo_(n, d):
    t = ti(d); f = hz(n); s = sum(np.sin(PI2 * f * h * t) / h * np.exp(-t * (h - 1) * 3.2) for h in range(1, 17)); s = np.tanh(1.5 * (s * .62 + .55 * np.sin(PI2 * f * t))); return s * np.minimum(1, t * 420) * np.clip((d - t) / .022, 0, 1) * .60
def punteo(n, d=.55, br=1.):
    t = ti(d); f = hz(n); L = [sum(np.sin(PI2 * f * h * (1 + c) * t + h * k) / h ** 1.05 * np.exp(-t * (4.2 + 2.9 * h / br)) for h in range(1, 15) if f * h < 15000) for k, c in ((1, -.0028), (2, .0031))]; return corta(np.stack(L, 1) * (1 - np.exp(-t * 1600))[:, None] * .34, .03)
def electrico(n, d=.9):                                                     # piano eléctrico
    t = ti(d); f = hz(n); m = np.sin(PI2 * f * t) * 1.5 * np.exp(-t * 5.5) + np.sin(PI2 * f * 7.0 * t) * .16 * np.exp(-t * 22); s = np.sin(PI2 * f * t + m) + .35 * np.sin(PI2 * f * 2 * t + .6 * m) * np.exp(-t * 4); return corta(s * np.exp(-t * 2.6) * (1 - np.exp(-t * 900)) * .34, .05)
def cuerdas(n, d, br=1., sube=.10):
    t = ti(d + .5); e = np.minimum(1, t / sube) * np.clip((d + .5 - t) / .5, 0, 1); L = []
    for k in (0, 1): L.append(sum(sum(np.sin(PI2 * hz(n + de * (1 if k else -1)) * h * t + az.uniform(0, 6)) / h ** (1.5 / br) for h in range(1, 12) if hz(n) * h < 12000) for de in (-.11, .04, .13)))
    return np.stack(L, 1) * e[:, None] * .20
def coro(n, d):                                                             # voces que dicen «a»
    t = ti(d + .6); e = np.minimum(1, t / .22) * np.clip((d + .6 - t) / .6, 0, 1); L = []
    for k in (0, 1):
        s = 0
        for v in range(3):
            f = hz(n + az.uniform(-.09, .09)); ph = PI2 * f * t + .55 * f / 220 * np.sin(PI2 * az.uniform(4.6, 5.6) * t + az.uniform(0, 6)); s = s + sum(np.sin(h * ph + h * v) / h * (np.exp(-((f * h - 730) / 190) ** 2) + .55 * np.exp(-((f * h - 1120) / 240) ** 2) + .26 * np.exp(-((f * h - 2700) / 420) ** 2) + .05) for h in range(1, 20) if f * h < 9000)
        L.append(s)
    return np.stack(L, 1) * e[:, None] * .34
def campana(n, d=2.):
    t = ti(d); f = hz(n); return corta(sum(a * np.sin(PI2 * f * r * t + p) * np.exp(-t * q) for r, a, q, p in ((1, .7, 2.4, 0), (2, .5, 3., 1), (3, .22, 4.6, .4), (4.2, .26, 6.5, 2), (5.43, .15, 9, .7), (6.8, .08, 14, .2))) * (1 - np.exp(-t * 4000)) * .42, .1)
def marimba(n, d=.5): t = ti(d); f = hz(n); return (np.sin(PI2 * f * t) * np.exp(-t * 9) + .34 * np.sin(PI2 * f * 3.93 * t) * np.exp(-t * 26) + .12 * np.sin(PI2 * f * 9.2 * t) * np.exp(-t * 60)) * (1 - np.exp(-t * 2500)) * .60
# ---------- efectos ----------
def aire(d, f0, f1, forma, q=.55):
    """Un soplido que sube o baja: ruido por un filtro que se mueve."""
    n = int(d * SR); s = np.linspace(0, 1, n); x = ruido(d, 2)[:n]; out = np.zeros((n, 2)); f = 2 * np.sin(np.pi * np.minimum(f0 * (f1 / f0) ** s, 11000) / SR)
    for c in (0, 1):
        lp = bp = 0.; y = np.zeros(n); xc = x[:, c].tolist(); fl = f.tolist()
        for i in range(n): lp += fl[i] * bp; hp = xc[i] - lp - q * bp; bp += fl[i] * hp; y[i] = bp
        out[:, c] = y
    return corta(out * forma(s)[:, None] * .30, .01)
panza = lambda c=.5, p=1.6: (lambda s: np.exp(-((s - c) / .22) ** 2 / p * 1.6)); sube = lambda p=2.2: (lambda s: s ** p * np.minimum(1, (1 - s) / .02)); baja_ = lambda p=2.2: (lambda s: (1 - s) ** p * np.minimum(1, s / .03))
def trueno(d=1.7, g=1.): t = ti(d); return corta(np.tanh(2.1 * np.sin(PI2 * (38 * g * t + 3.6 * (1 - np.exp(-t * 16)))) * np.exp(-t * 2.8)) * .85 + bajo(ruido(d), 1300) * np.exp(-t * 7.5) * .75, .2) * np.minimum(1, t * 900)
def sube_tono(d, n0, n1): t = ti(d); s = t / d; f = hz(n0 + (n1 - n0) * s ** 1.7); p = PI2 * np.cumsum(f) / SR; return np.stack([sum(np.sin(h * p * (1 + c)) / h for h in range(1, 9)) for c in (-.002, .002)], 1) * (s ** 2.2 * np.minimum(1, (1 - s) / .02))[:, None] * .16
def clac(k=1.): t = ti(.09); return sum(np.sin(PI2 * f * k * t + f) * np.exp(-t * q) * a for f, q, a in ((2310, 90, .4), (3740, 130, .34), (5230, 170, .26), (940, 60, .22))) + banda(ruido(.09), 2500, 9000) * np.exp(-t * 330) * .55
def tic(f=1900): t = ti(.05); return np.sin(PI2 * f * t) * np.exp(-t * 125) * .42 + alto(ruido(.05), 5000) * np.exp(-t * 520) * .16
def pop(f=430, v=1.): t = ti(.12); return np.sin(PI2 * (f * t + f * .9 * t ** 2 * 6 * v)) * np.exp(-t * 40) * .62
def tecla(): g = az.uniform(.9, 1.12); t = ti(.06); return banda(ruido(.06), 1300 * g, 5600 * g) * np.exp(-t * 150) * .60 + np.sin(PI2 * 205 * g * t) * np.exp(-t * 85) * .20
def chispas(d=1.1, k=.010): t = ti(d); return alto(ruido(d, 2), 5200) * ((az.random((len(t), 2)) < (k * np.exp(-t * 2.2))[:, None]) * 2.2)
def brillo(n, d=1.5):                                                       # campanitas que suben en cascada
    o = np.zeros((int((d + 1.6) * SR), 2)); E = (0, 3, 7, 10, 12, 15, 19, 22, 24)
    for i, e in enumerate(E): s = campana(n + e, 1.4) * .5; pon(o, .045 * i, s, .6, .7 * np.sin(i * 2.1))
    return o
def vidrio():
    """Un vidrio que se rompe: el golpe, y los pedacitos que tintinean."""
    d = 1.5; t = ti(d); o = alto(ruido(d, 2), 2600) * (np.exp(-t * 26) * .85 + np.exp(-t * 5.5) * .14)[:, None]
    for i in range(130):
        t0 = az.exponential(.13) if i > 34 else az.uniform(0, .02); dd = az.uniform(.05, .22); u = ti(dd); f = az.uniform(2100, 11500); s = np.sin(PI2 * f * u + az.uniform(0, 6)) * np.exp(-u * az.uniform(26, 80)) * az.uniform(.05, .22) * np.exp(-t0 * 1.4)
        if t0 + dd < d: pon(o, t0, s, 1, az.uniform(-.9, .9))
    return corta(o * .8, .2)
def crujido(): t = ti(.16); return alto(ruido(.16, 2), 1800) * ((az.random((len(t), 2)) < .045) * np.exp(-t * 9)[:, None]) * 1.5


bat, mus, baj, efe, eco, ret = vacio(), vacio(), vacio(), vacio(), vacio(), vacio()          # batería, armonía, bajo, efectos, al salón, al retardo
BO, PA, CH, PL, AB, MA = bombo(), palma(), chasquido(), [platillo() for _ in range(4)], abierto(), [maraca() for _ in range(3)]
AC = {'Db': (37, (65, 68, 72, 75)), 'Eb': (39, (67, 70, 74, 77)), 'Fm': (41, (68, 72, 75, 79)), 'Ab': (44, (67, 72, 75, 79)), 'C': (36, (67, 70, 76, 79)), 'AbM': (44, (68, 72, 75, 80)), 'DbM': (37, (68, 73, 77, 80)), 'EbM': (39, (67, 70, 75, 79))}
CAMBIOS = [(8, 'Db'), (12, 'Eb'), (16, 'Fm'), (20, 'Ab'), (24, 'Db'), (28, 'Eb'), (30, 'Fm'), (32, 'Fm'), (34.5, 'C'), (36, 'Db'), (40, 'Eb'), (44, 'Fm'), (48, 'Ab'), (52, 'Db'), (56, 'Eb'), (60, 'Fm'), (62, 'C'), (64, 'AbM'), (68, 'DbM'), (70, 'EbM'), (72, 'AbM'), (99, 'AbM')]
def acorde(n): return [a for x, a in CAMBIOS if x <= n + 1e-6][-1]
def golpe(t, a, v=1., d=.9, oct=0): B, V = AC[a]; [pon(mus, t, electrico(n + oct, d), .34 * v, p) for n, p in zip(V, (-.5, .35, -.2, .5))]; [pon(eco, t, electrico(n + oct, d), .17 * v, -p) for n, p in zip(V, (-.5, .35, -.2, .5))]; pon(mus, t, electrico(B + 12, d), .26 * v)

# ---------- 0 a 3,87: cada palabra, un golpe ----------
for n, a, o in ((0, 'Db', 0), (1, 'Eb', 0), (1.75, 'Fm', 0), (2.75, 'Eb', 0), (3.25, 'Fm', 0), (4.25, 'Ab', 0)): golpe(b(n), a, .95, 1.5 if n in (0, 4.25) else .55, o); pon(bat, b(n), CH, .55, .15); pon(eco, b(n), CH, .30); pon(baj, b(n), bajo_(AC[a][0], .20), .55); pon(ret, b(n), punteo(AC[a][1][2] + 12, .3), .16)
for k in range(28): pon(bat, b(k * .25), PL[k % 4], (.17, .05, .11, .06)[k % 4] * (1 + k / 40), .3)
[pon(bat, b(n), BO, .52) for n in (0, 1.75, 3.25, 4.25)]; [pon(mus, b(4.25), cuerdas(n, 1.45, .9, .8), .10) for n in AC['Ab'][1]]
pon(efe, 2.48, aire(1.33, 260, 8200, sube(2.0)), .80); pon(efe, 2.75, sube_tono(1.06, 53, 77), .55); [pon(efe, t, aire(.24, 700, 3400, panza()), .42 + .08 * i, (-.7, .7)[i % 2]) for i, t in enumerate((3.27, 3.42, 3.53, 3.62, 3.69, 3.75))]; [pon(bat, b(7 + k * .125), PA, .10 + .035 * k) for k in range(7)]
# ---------- la base: bombo, palmas, platillos y bajo ----------
def suena(n): return 8 <= n < 29.99 or 36 <= n < 42.45 or 44 <= n < 62 or 64 <= n < 72      # dónde hay ritmo
RIFF = ((0, 0, 1.6, 1.), (3, 0, 1.6, .85), (6, 12, .9, .75), (7, 0, 1.6, .9), (10, 0, 1.6, .95), (12, 7, .9, .7), (13, 12, .9, .8), (14, 10, 1.7, .8))
kicks = []
for k in range(8 * 4, 74 * 4):
    n = k / 4; t = b(n)
    if not suena(n): continue
    fin = n >= 64; claro = 12 <= n < 16 or 24 <= n < 29                     # partes más abiertas: el cielo y los celulares cruzados
    if k % 4 == 0 and not (fin and n >= 72): pon(bat, t, BO, .70 if not fin else .50); kicks.append(t)
    if k % 8 == 4: pon(bat, t, PA, (.82 if not claro else .58) if not fin else .40); pon(eco, t, PA, .20)
    if not fin: pon(bat, t + (.012 if k % 2 else 0), PL[k % 4], (.52, .22, .38, .27)[k % 4] * (1 if not claro else .7), .32)
    if k % 4 == 2 and not claro and not fin: pon(bat, t, AB, .62 if n < 44 else .78, -.18)
    if n >= 36 and not fin: pon(bat, t, MA[k % 3], (.34, .50, .42, .55)[k % 4], -.45)
    if fin and k % 2 == 0: pon(bat, t, cascabel(), (.75, .42)[k % 4 == 2], .3 * (-1) ** (k // 2))
for x in range(8, 72, 4):
    for p, iv, d, v in RIFF:
        n = x + p / 4
        if not suena(n) or n >= 64 or 56 <= n: continue
        pon(baj, b(n), bajo_(AC[acorde(n)][0] + iv, d * T / 4), .78 * v)
for n, d in ((56, .9), (57, .9), (58, 1.6), (60, .9), (61, .9), (64, 3.6), (68, 1.9), (70, 1.9), (72, 2.)): pon(baj, b(n), bajo_(AC[acorde(n)][0], d * T) * np.exp(-ti(d * T) * 1.2), .62)
# ---------- armonía ----------
for n, a in CAMBIOS[:-1]:
    z = [x for x, _ in CAMBIOS if x > n][0]; z = min(z, 74)
    if n in (30, 32, 34.5, 62): continue
    if n == 40: z = 42.4
    v = .085 if n < 24 else .10
    if n == 12: v = .13
    if n >= 64: v = .12
    [pon(mus, b(n), cuerdas(m, (z - n) * T - .12, 1.0 if n < 36 else 1.12), v, p) for m, p in zip(AC[a][1], (-.4, .3, -.15, .45))]
    if n in (12, 24, 28, 64, 68, 70, 72): [pon(mus, b(n), coro(m, (z - n) * T - .1), .16 if n < 64 else .11, p) for m, p in zip(AC[a][1][:3], (-.5, .5, 0))]; [pon(eco, b(n), coro(m, (z - n) * T - .1), .10) for m in AC[a][1][:3]]
for x in range(8, 60, 4):                                                 # acordes cortos a contratiempo
    if x in (32,): continue
    for p, v in ((3, .55), (6, .75), (11, .65)):
        n = x + p / 4
        if suena(n) and not 40 <= n < 44 and n < 56: golpe(b(n), acorde(n), .50 * v, .22)
# la melodía: (semicorcheas, nota) para cada acorde
ME = {'Db': ((0, 80), (3, 77), (6, 80), (8, 84), (11, 80), (14, 77)), 'Eb': ((0, 79), (3, 75), (6, 79), (8, 82), (11, 79), (14, 82)), 'Fm': ((0, 80), (3, 84), (6, 87), (8, 84), (11, 80), (14, 79)), 'Ab': ((0, 75), (3, 79), (6, 84), (8, 82), (10, 80), (12, 79), (14, 75))}
for x in (8, 16, 20, 36, 44, 48, 52):
    for p, m in ME[acorde(x)]:
        n = x + p / 4; v = (.34 if x < 16 else .46) if x < 44 else .52
        if 47.7 < n < 52: v *= .55                                          # ahí mandan los sonidos del dock y de los íconos
        pon(mus, b(n), punteo(m, .5, 1.0 if x < 44 else 1.25), v, .12); pon(ret, b(n), punteo(m, .4), v * .30); pon(eco, b(n), punteo(m, .4), v * .22)
        if x >= 44: pon(mus, b(n), punteo(m + 12, .3, .8), v * .22, -.4)
# ---------- 3,87 a 7,74: la lente, la cámara, el cielo ----------
def corte(n, v=1.): pon(efe, b(n), trueno(1.5), .62 * v); pon(efe, b(n), choque(1.9), .34 * v); pon(eco, b(n), trueno(.6), .16 * v)
corte(8); [pon(efe, t, aire(.34, 900, 3800, panza()), .40, p) for t, p in ((3.92, -.7), (4.02, .7))]; [pon(efe, t, clac(k), v, p) for t, k, v, p in ((4.300, 1.15, .42, -.4), (4.330, .95, .50, .4), (b(9), .8, .72, 0))]; pon(eco, b(9), clac(.8), .35)
pon(efe, 4.40, aire(.24, 4200, 700, panza(.35)), .55); pon(efe, b(9.5), trueno(.8, 1.2), .50); pon(efe, 4.98, aire(.30, 1500, 8500, panza(.55)), .62, -.3); pon(efe, 5.09, aire(.26, 2100, 9000, panza(.5)), .42, .4)
for i, n in enumerate((10.54, 10.64, 10.75, 11)): m = (72, 75, 79, 84)[i]; pon(mus, b(n), punteo(m, .5), .40, (-.3, -.1, .1, .3)[i]); pon(eco, b(n), punteo(m, .4), .16)
pon(efe, 5.42, aire(.42, 420, 7600, sube(2.4)), .95); corte(12, .75)
for i in range(6): n = 12.5 + i / 2; m = (77, 79, 80, 82, 84, 87)[i]; pon(efe, b(n), tic(1500 + 90 * i), .50, .3 * (-1) ** i); pon(mus, b(n), marimba(m, .6), .40, .3 * (-1) ** i); pon(ret, b(n), marimba(m, .5), .16); pon(eco, b(n), marimba(m, .5), .20)
pon(efe, 7.30, aire(.46, 900, 9500, sube(2.6)), .55)
# ---------- 7,55 a 14,52: los fondos y los tres celulares ----------
[pon(efe, t, aire(d, 600, 2600, panza()), v, p) for t, d, v, p in ((7.52, .20, .50, -.6), (7.66, .22, .50, .6), (7.82, .25, .46, -.6), (8.00, .29, .42, .6), (8.21, .33, .36, -.5), (8.46, .40, .32, .5))]
for n, m in ((17, 72), (18, 75), (19, 79)): pon(efe, b(n), pop(380 + 60 * (n - 17)), .60); golpe(b(n), acorde(n), .55, .5, 12 if n == 19 else 0)
for n in (20, 21, 22): pon(efe, b(n) - .11, aire(.32, 900, 4200, panza(.45)), .62, (-1) ** n * .35); pon(efe, b(n) + .15, pop(300), .34); pon(efe, b(n) + .10, clac(1.3), .16)
pon(efe, b(21), brillo(80), .34); pon(efe, b(21), chispas(1.), .50); pon(efe, 11.10, aire(.56, 380, 6400, panza(.72)), .85); corte(24, .55)
pon(efe, 11.62, aire(1.5, 5200, 500, baja_(1.4)), .30); pon(efe, 13.30, aire(1.22, 300, 5600, sube(1.6)), .95); pon(efe, 13.1, sube_tono(1.42, 53, 80), .52); [pon(bat, b(29 + k / 8), PA, .12 + .04 * k) for k in range(8)]
# ---------- 14,52 a 17,42: los destellos, la escalera y «MoonOS» ----------
for n in (30, 30.25, 30.5, 31, 31.5): golpe(b(n), 'Fm', 1.15, .16 if n < 31.5 else .4, 12 if n in (30.25, 31) else 0); pon(bat, b(n), BO, .85); pon(bat, b(n), PA, .42); pon(baj, b(n), bajo_(41, .16), .80); pon(eco, b(n), PA, .16)
for n, m, a in ((32, 77, 'Db'), (32.5, 80, 'Eb'), (33, 84, 'Fm'), (33.75, 87, 'Ab')): golpe(b(n), a, .80, .55); pon(mus, b(n), punteo(m, .7, 1.2), .52); pon(ret, b(n), punteo(m, .5), .26); pon(bat, b(n), BO, .60); pon(bat, b(n), CH, .42); pon(baj, b(n), bajo_(AC[a][0], .30), .62); pon(efe, b(n) - .05, aire(.24, 700, 2900, panza(.4)), .26)
pon(efe, b(33.6), aire(.44, 700, 8000, sube(2.)), .45); golpe(b(34.5), 'C', .8, .5); pon(bat, b(34.5), CH, .5); pon(baj, b(34.5), bajo_(36, .22), .6)
golpe(b(35), 'C', 1.1, 1.0, 12); pon(efe, b(35), brillo(84), .52); pon(efe, b(35), chispas(.8, .016), .60); pon(efe, b(35), trueno(.9, 1.1), .55); [pon(mus, b(35), coro(m, .40), .24) for m in (67, 72, 76, 79)]; pon(efe, b(35), aire(.46, 1200, 9800, sube(1.5)), .55)
# ---------- 17,42 a 21,29: la fila y el vidrio ----------
corte(36); [pon(efe, b(36) + .05 + .055 * i, clac(1.5 + .1 * i), .20 + .02 * i, -.6 + .3 * i) for i in range(5)]; pon(efe, 18.55, aire(.84, 320, 6800, sube(1.9)), .85); corte(40, .7)
for i in range(5): t = b(40 + i / 2); pon(efe, t, tic((1300, 1550, 1750, 1950, 2300)[i]), .50, .25); golpe(t, 'Eb', .75, .20, 12 if i % 2 else 0); pon(ret, t, marimba((75, 79, 82, 86, 87)[i], .4), .30); pon(mus, t, marimba((75, 79, 82, 86, 87)[i], .4), .42, .3)
pon(efe, b(42.5) - .05, crujido(), .95, .3); pon(efe, b(42.5) + .03, vidrio(), 1.05); pon(eco, b(42.5) + .03, vidrio(), .30); pon(efe, b(42.5) + .03, trueno(1.6, .9), 1.0); pon(efe, b(43), aire(.50, 300, 7600, sube(2.2)), .72); [pon(bat, b(43.25 + k / 8), PA, .12 + .06 * k) for k in range(6)]
# ---------- 21,29 a 27,10: los acercamientos ----------
def salto(n, v=1.): pon(efe, b(n) - .20, aire(.36, 520, 5200, panza(.52)), .72 * v); pon(efe, b(n), trueno(.7, 1.3), .30 * v)
corte(44, .9); pon(efe, b(44) + .05, aire(.36, 700, 2400, panza(.4)), .34); pon(efe, b(45.25), tic(1700), .75); pon(efe, b(45.25) + .03, pop(520), .28); [pon(efe, b(45.5) + .09 * i, marimba(m, .4), .26, -.4 + .4 * i) for i, m in enumerate((80, 84, 87))]
salto(47.75)
for t, m in ((.17, 77), (.27, 80), (.36, 82), (.44, 84), (.52, 87), (.61, 89), (.82, 87), (.92, 84), (1.02, 82)): pon(mus, b(47.75) + t, marimba(m, .5), .62, (t - .5) * .9); pon(eco, b(47.75) + t, marimba(m, .4), .20); pon(efe, b(47.75) + t, tic(2100), .14)
salto(50); [pon(efe, b(50) + .06 + .034 * i, pop(330 + 34 * i, .8), .30 + .006 * i, .8 * np.sin(i * 1.9)) for i in range(16)]; salto(52)
for i in range(4): pon(efe, b(52.25 + i / 2), tecla(), .85, -.1 + .1 * i); pon(mus, b(52.25 + i / 2), punteo((80, 84, 87, 92)[i], .3), .20)
salto(54); pon(efe, b(54.25), pop(260, .7), .70); pon(efe, b(54.25) + .05, aire(.36, 380, 2300, panza(.4)), .45); pon(eco, b(54.5), campana(87, 1.2), .30); pon(efe, b(54.5), campana(87, 1.2), .22); pon(efe, 26.62, aire(.48, 800, 9500, sube(2.2)), .60)
# ---------- 27,10 a 30,97: «Fluido. Elegante. Tuyo.» ----------
for n, a, o in ((56, 'Eb', 0), (57, 'Eb', 0), (58, 'Fm', 0), (60, 'Fm', 0), (61, 'Ab', 0)): golpe(b(n), a, .95, .9, o); pon(efe, b(n) - .03, aire(.26, 900, 3600, panza(.35)), .28); pon(bat, b(n), CH, .40); pon(ret, b(n), punteo(AC[a][1][3] + 12, .4), .26)
pon(efe, b(61), brillo(80), .36); pon(efe, b(61), chispas(.9), .45)
for n, o in ((62, 0), (62.25, 12), (62.5, 0), (63, 0), (63.5, 12)): golpe(b(n), 'C', 1.0, .20 if n < 63.5 else .30, o); pon(bat, b(n), BO, .80); pon(bat, b(n), PA, .34); pon(baj, b(n), bajo_(36, .16), .72)
pon(efe, b(62.9), aire(.50, 500, 8800, sube(2.2)), .55)
# ---------- 30,97 a 35,8: el regalo ----------
corte(64, .85); pon(efe, b(64), brillo(80), .55); pon(efe, b(64) + .30, pop(460), .42)
for n, m in ((64.5, 87), (65, 84), (65.5, 80), (66, 87), (66.75, 89), (67.25, 87), (68, 85), (68.75, 84), (69.25, 80), (70, 82), (70.75, 84), (71.25, 79), (72, 80)): v = campana(m, 1.8); pon(mus, b(n), v, .36, .25 * np.sin(n)); pon(eco, b(n), v, .24); pon(ret, b(n), v, .12)
for n, a in ((64, 'AbM'), (68, 'DbM'), (70, 'EbM'), (72, 'AbM')): golpe(b(n), a, .85, 2.0)
pon(bat, b(72), BO, .60); pon(efe, b(72), choque(2.2), .20); pon(efe, b(72), brillo(92), .22)

# ---------- mezcla ----------
def salon(x, d=2.0):
    t = ti(d); r = az.standard_normal((len(t), 2)) * (np.exp(-t * 3.4) * np.minimum(1, t / .004))[:, None]; r = bajo(alto(r, 260), 7800); r /= np.sqrt((r ** 2).sum(0)); r = np.concatenate([np.zeros((int(.018 * SR), 2)), r]); return np.stack([fftconvolve(x[:, c], r[:, c])[:len(x)] for c in (0, 1)], 1)
def retardo(x, seg=.75 * T, vueltas=5, k=.46):
    o = np.zeros_like(x); s = x; g = 1.
    for i in range(vueltas): n = int(seg * (i + 1) * SR); s = bajo(s, 5200)[:, ::-1]; g *= k; o[n:] += s[:-n] * g
    return o
duck = np.ones(len(bat)); t = ti(.30)
for k in kicks: i = int(k * SR); e = 1 - .62 * np.exp(-t * 15) * np.minimum(1, t * 700); duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[:len(duck) - i])
duck = duck[:, None]; mezcla = bat * .92 + alto(baj, 36) * (.25 + .75 * duck) * .56 + alto(mus, 120) * (.45 + .55 * duck) * 1.55 + alto(retardo(ret), 300) * (.4 + .6 * duck) + salon(eco + ret * .3) * .85 * (.55 + .45 * duck) + efe * .84
mezcla = alto(mezcla[:N], 27); fin = np.clip((DUR - np.arange(N) / SR) / .55, 0, 1)[:, None]; mezcla *= fin * fin * (3 - 2 * fin)
def lufs(x):
    """Volumen percibido (ITU-R BS.1770, con las dos puertas)."""
    y = sosfilt([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1., -2., 1., 1, -1.99004745483398, .99007225036621]], x, axis=0); w = int(.4 * SR); p = np.array([(y[i:i + w] ** 2).mean(0).sum() for i in range(0, len(y) - w, w // 4)]); l = -.691 + 10 * np.log10(p + 1e-12); q = p[l > -70]; u = -.691 + 10 * np.log10(q.mean()) - 10; return -.691 + 10 * np.log10(p[(l > -70) & (l > u)].mean())
def limita(x, techo=.86):
    """Baja solo los picos. Los busca entre muestra y muestra (4 veces más fino): ahí se esconden los que después distorsionan al comprimir."""
    p = np.abs(resample_poly(x, 4, 1, axis=0)[:4 * len(x)]).reshape(len(x), 4, -1).max((1, 2)); w = int(.004 * SR); g = np.minimum(1, techo / np.maximum(p, 1e-9)); g = minimum_filter1d(g, 2 * w + 1); g = uniform_filter1d(g, 2 * w + 1); r = np.empty_like(g); v = 1.; k = 1 - np.exp(-1 / (.060 * SR)); gl = g.tolist()
    for i, a in enumerate(gl): v = a if a < v else v + (a - v) * k; r[i] = v
    return x * r[:, None]
meta = float(os.environ.get('LUFS', -13.5))
cruda, g = mezcla, 10 ** ((meta - lufs(mezcla)) / 20)
for _ in range(4): mezcla = limita(np.tanh(cruda * g * .8) / .8); g *= 10 ** ((meta - lufs(mezcla)) / 20)
print('volumen %.1f LUFS, pico %.2f dB, dura %.2f s' % (lufs(mezcla), 20 * np.log10(np.abs(mezcla).max()), len(mezcla) / SR)); wavfile.write(sys.argv[1], SR, (np.clip(mezcla, -1, 1) * 32767).astype(np.int16))
if len(sys.argv) > 2: [wavfile.write(os.path.join(sys.argv[2], n + '.wav'), SR, (np.clip(x[:N] * .6, -1, 1) * 32767).astype(np.int16)) for n, x in (('bateria', bat), ('armonia', mus), ('bajo', baj), ('efectos', efe))]
