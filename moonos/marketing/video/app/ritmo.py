# El ritmo y las curvas de movimiento que comparten las tomas 3D, el montaje y la música.
import math
import numpy as np
T = 60 / 124                                                                # un golpe: 0,4839 s
DUR = 74 * T                                                                # todo el video: 35,8 s


def rejilla(fps):
    """Con cuántos cuadros por segundo se numeran los cuadros 3D y se graban las pantallas: 60, o más si el video lleva más. La estela del movimiento se acorta igual."""
    return max(60, int(fps))


def lim(x): return min(1., max(0., x))
def suave(a, b, t): s = lim((t - a) / (b - a)); return s * s * (3 - 2 * s)
def sale(a, b, t, p=4): return 1 - (1 - lim((t - a) / (b - a))) ** p
def entra(a, b, t, p=3): return lim((t - a) / (b - a)) ** p
def mez(a, b, u): return a + (b - a) * u


def resorte(s, w=13., z=.62):
    """0 → 1 con un pequeño rebote."""
    if s <= 0: return 0.
    d = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * s) * (math.cos(d * s) + z * w / d * math.sin(d * s))


def claves(t, K):
    """Pasa suave por los valores K = [(tiempo, valor o lista), …] sin pasarse (Hermite monótona)."""
    x = [k[0] for k in K]; Y = np.array([np.atleast_1d(k[1]) for k in K], float); n = len(x); uno = Y.shape[1] == 1
    if t <= x[0]: v = Y[0]
    elif t >= x[-1]: v = Y[-1]
    else:
        i = max(j for j in range(n - 1) if x[j] <= t); h = np.diff(x)[:, None]; d = np.diff(Y, axis=0) / h
        def m(j):
            if j == 0 or j == n - 1: return d[0 if j == 0 else -1] * (0 if n > 2 else 1)
            a, b = d[j - 1], d[j]; w1, w2 = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]
            with np.errstate(divide='ignore', invalid='ignore'): q = (w1 + w2) / (w1 / a + w2 / b)
            return np.where(a * b > 0, q, 0)
        s = (t - x[i]) / h[i]; v = Y[i] * (1 + 2 * s) * (1 - s) ** 2 + h[i] * m(i) * s * (1 - s) ** 2 + Y[i + 1] * s * s * (3 - 2 * s) + h[i] * m(i + 1) * s * s * (s - 1)
    return float(v[0]) if uno else v
