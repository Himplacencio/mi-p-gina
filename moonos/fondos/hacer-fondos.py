#!/usr/bin/env python3
"""Dibuja los fondos de MoonOS con código (nada copiado: montañas, dunas, bosque… salen de ruido matemático).

Uso: hacer-fondos.py <carpeta de salida> [nombre…]        (2560x1440, JPG)
Necesita numpy y Pillow.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

W, H = 2560, 1440
X, Y = np.meshgrid(np.linspace(0, 1, W, dtype=np.float32), np.linspace(0, 1, H, dtype=np.float32))


def ruido2(ax, ay, semilla):
    """Ruido suave de ax × ay celdas."""
    r = np.random.default_rng(semilla).random((ay + 3, ax + 3), dtype=np.float32)
    im = Image.fromarray(r, "F").resize((int(W * (ax + 3) / ax), int(H * (ay + 3) / ay)), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)[:H, :W]


def fbm(ax, ay, octavas, semilla, caida=0.5):
    t, amp, suma = np.zeros((H, W), np.float32), 1.0, 0.0
    for i in range(octavas):
        t += amp * ruido2(ax * 2 ** i, ay * 2 ** i, semilla + i); suma += amp; amp *= caida
    return t / suma


def linea(celdas, octavas, semilla, caida=0.5, filo=False):
    """Una silueta (una altura por columna), entre 0 y 1. Con filo=True sale con picos, como una montaña."""
    x, t, amp, suma = np.linspace(0, 1, W), np.zeros(W), 1.0, 0.0
    for i in range(octavas):
        n = celdas * 2 ** i
        r = np.random.default_rng(semilla + i).random(n + 3)
        p = x * n; k = p.astype(int); f = p - k
        if not filo or i < 1:
            f = f * f * (3 - 2 * f)
        v = r[k] * (1 - f) + r[k + 1] * f
        t += amp * (1 - np.abs(2 * v - 1) if filo and i < 3 else v); suma += amp; amp *= caida
    return t / suma


def color(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def degrade(t, *puntos):
    """puntos: (posición, «#rrggbb»)."""
    p = [a for a, _ in puntos]; c = np.array([color(b) for _, b in puntos])
    return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1).astype(np.float32)


def mezcla(a, b, k):
    return a + (b - a) * k[..., None]


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grano(im, fuerza=0.012, semilla=5):
    return im + np.random.default_rng(semilla).normal(0, fuerza, (H, W, 1)).astype(np.float32)


def vineta(im, fuerza=0.35):
    d = np.hypot((X - .5) * 1.15, (Y - .5) * 1.05)
    return im * (1 - fuerza * suave(.35, .85, d))[..., None]


def cordillera(cielo, niebla, roca, semilla, picos, neblina=1.0, base=.36, paso=.13, alto=.34, capas=5):
    """Capas de montañas: las de atrás se pierden en la niebla."""
    im = cielo.copy()
    for i in range(capas):
        k = i / (capas - 1)
        s = linea(picos + i, 9, semilla + 31 * i, .52, filo=True)
        borde = base + paso * i - alto * (1 - .45 * k) * (s - .55)
        dentro = np.clip((Y - borde[None, :]) * H / 1.6, 0, 1)
        prof = np.clip((Y - borde[None, :]) / .42, 0, 1)
        piedra = np.broadcast_to(color(roca), im.shape)
        v = np.clip((1 - k) * .74 + prof * (.62 - .25 * k) * neblina + .22 * (fbm(4, 3, 4, semilla + 90 + i) - .5), 0, 1)
        im = mezcla(im, mezcla(piedra, np.broadcast_to(niebla, im.shape), v), dentro)
    return im


def cumbre():
    nubes = fbm(4, 3, 6, 11)
    cielo = degrade(np.clip(Y * .9 + .75 * (nubes - .5), 0, 1), (0, "#8f9093"), (.35, "#c9cacb"), (1, "#e4e4e2"))
    im = cordillera(cielo, color("#c4c5c6"), "#17181a", 401, 3, .9)
    return vineta(im, .28)


def atardecer():
    cielo = degrade(Y + .10 * (fbm(5, 9, 5, 21) - .5), (0, "#2b1640"), (.28, "#8d2f5b"), (.46, "#ef6a43"), (.62, "#ffc46b"), (1, "#ffd98f"))
    d = np.hypot((X - .62) * W / H, Y - .40)
    cielo = cielo + (np.exp(-(d / .20) ** 2) * .30)[..., None] * color("#ffdf9e")
    cielo = mezcla(cielo, np.broadcast_to(color("#fff2cf"), cielo.shape), 1 - suave(.074, .077, d))
    return vineta(cordillera(cielo, color("#f0824f"), "#1c0c22", 77, 3, .55, .50, .115, .26), .30)


def pinos(borde, semilla, ancho, alto):
    """Agrega copas de pino a una silueta."""
    r = np.random.default_rng(semilla); b = borde.copy(); x = np.arange(W)
    for c in np.arange(-ancho, W + ancho, ancho * .52):
        c0 = c + r.uniform(-.3, .3) * ancho; a = alto * r.uniform(.45, 1.15); w = ancho * r.uniform(.42, .7)
        u = np.abs(x - c0) / w; m = u < 1
        ramas = 1 - u[m] + .16 * np.abs(((u[m] * 7.3 + r.random()) % 1) - .5) * (u[m] > .06)
        i = int(np.clip(c0, 0, W - 1)); b[m] = np.minimum(b[m], borde[i] + .012 - a * np.clip(ramas, 0, 1))
    return b


def bosque():
    n = fbm(4, 4, 6, 33)
    im = degrade(np.clip(Y + .5 * (n - .5), 0, 1), (0, "#cfc9ae"), (.45, "#bfc0a8"), (1, "#7f9a98"))
    for i in range(6):
        k = i / 5
        s = .26 + .125 * i + .30 * (1 - .5 * k) * (linea(2 + i, 6, 610 + 17 * i, .5) - .5) + (X[0] - .5) * (-.42 if i % 2 == 0 else .20) * (1 - .4 * k)
        b = pinos(s, 700 + i, 16 + 15 * i, (.030 + .018 * i))
        dentro = np.clip((Y - b[None, :]) * H / 1.8, 0, 1)
        prof = np.clip((Y - s[None, :]) / .24, 0, 1)
        fr = np.broadcast_to(color("#a9b5a8") * (1 - k) + color("#5d7d80") * k, im.shape)
        os_ = np.broadcast_to(color("#4f7175") * (1 - k) + color("#0c2329") * k, im.shape)
        v = np.clip((1 - k) * .42 + prof * .85 * (1 - .45 * k) + .7 * (fbm(5, 4, 5, 800 + i) - .5), 0, 1)
        im = mezcla(im, mezcla(os_, fr, v), dentro)
    return vineta(im, .25)


def dunas_(c_cielo, c_luz, c_sombra, semilla, capas=8):
    n = fbm(3, 2, 4, semilla)
    im = degrade(np.clip(Y * 1.5 + .4 * (n - .5), 0, 1), *c_cielo)
    luz, sombra = color(c_luz), color(c_sombra)
    r = np.random.default_rng(semilla)
    for i in range(capas):
        k = i / (capas - 1)
        f1, f2, a1, a2 = r.uniform(.55, 1.1), r.uniform(1.4, 2.4), r.uniform(0, 6.28), r.uniform(0, 6.28)
        x = X[0]
        b = .40 + .075 * i + (.075 + .055 * k) * np.sin(6.283 * f1 * x + a1) + .030 * np.sin(6.283 * f2 * x + a2)
        d = (Y - b[None, :])
        dentro = np.clip(d * H / 1.5, 0, 1)
        gordo = .10 + .13 * k
        t = np.clip(d / gordo, 0, 1)
        # cada pliegue: filo claro, luz que cae y sombra profunda abajo
        lum = .80 * np.exp(-(t / .42) ** 2) + .30 * np.exp(-((t - .02) / .035) ** 2)
        pend = np.gradient(b) * W
        lum *= np.clip(.62 - .85 * pend / (np.abs(pend).max() + 1e-6), .10, 1.25)[None, :]
        lum *= (1 - .55 * k)
        im = mezcla(im * (1 - .55 * np.exp(-np.clip(-d, 0, 1) / (.018 + .02 * k)) * (d < 0))[..., None],
                    sombra + (luz - sombra) * np.clip(lum, 0, 1.15)[..., None], dentro)
    return vineta(im, .30)


def dunas():
    return dunas_(((0, "#8d8d89"), (.6, "#b9b9b3"), (1, "#a8a8a3")), "#dcdbd5", "#0b0b0c", 1207)


def rojo():
    return dunas_(((0, "#d3141b"), (.45, "#a50a12"), (1, "#5a0509")), "#ff3a36", "#120103", 95)


def abismo():
    n = fbm(5, 3, 6, 55)
    im = degrade(np.clip(Y * 1.02 + .30 * (n - .5), 0, 1), (0, "#a9e3ea"), (.22, "#4fb2c6"), (.55, "#13606f"), (1, "#04161d"))
    ang = np.arctan2(X - .56, Y + .32)
    r = np.random.default_rng(8).random(260); p = (ang + 1.3) / 2.6 * 250; k = np.clip(p.astype(int), 0, 257); f = p - k; f = f * f * (3 - 2 * f)
    rayos = np.clip((r[k] * (1 - f) + r[k + 1] * f) - .52, 0, 1) * np.exp(-Y * 2.6) * np.exp(-((X - .54) / .34) ** 2)
    im = im + (rayos * .75)[..., None] * color("#d8fbff")
    for i in range(3):
        b = .70 + .09 * i - .20 * (linea(4 + 2 * i, 8, 930 + 9 * i, .5, True) - .5)
        dentro = np.clip((Y - b[None, :]) * H / 2, 0, 1)
        t = fbm(16, 12, 6, 940 + i, .6); rel = np.clip(.45 + 1.1 * np.gradient(t, axis=0) * H / 60, 0, 1)
        fondo = np.broadcast_to(color("#0f4b58") * (1 - i / 2) + color("#020b10") * (i / 2), im.shape)
        im = mezcla(im, fondo * (.55 + .8 * rel)[..., None], dentro)
    return vineta(im, .30)


def panal():
    lado = 150.0
    px, py = X * W, Y * H
    alt = np.zeros((H, W), np.float32); borde = np.zeros((H, W), np.float32); ident = np.zeros((H, W), np.int64)
    dx, dy = lado * np.sqrt(3), lado * 1.5
    mejor = np.full((H, W), 1e9, np.float32); cx = np.zeros_like(px); cy = np.zeros_like(py)
    fila = np.round(py / dy)
    for df in (-1, 0, 1):
        f = fila + df; des = (np.mod(f, 2) * dx / 2)
        c = np.round((px - des) / dx)
        x0, y0 = c * dx + des, f * dy
        d = np.hypot(px - x0, py - y0)
        m = d < mejor
        mejor = np.where(m, d, mejor); cx = np.where(m, x0, cx); cy = np.where(m, y0, cy)
        ident = np.where(m, (c.astype(np.int64) + 50) * 977 + (f.astype(np.int64) + 50) * 131, ident)
    qx, qy = px - cx, py - cy
    ap = lado * np.sqrt(3) / 2
    ds = np.stack([np.abs(qx), np.abs(qx * .5 + qy * np.sqrt(3) / 2), np.abs(qx * .5 - qy * np.sqrt(3) / 2)])
    dist = ap - ds.max(0)                                    # distancia al borde de la celda
    azar = np.random.default_rng(3).random(1 << 16)[ident % (1 << 16)].astype(np.float32)
    tapa = suave(3, 6, dist)
    bisel = 1 - suave(6, 17, dist)
    ladox = np.where(ds.argmax(0) == 0, np.sign(qx), np.where(ds.argmax(0) == 1, .5 * np.sign(qx * .5 + qy * .866), .5 * np.sign(qx * .5 - qy * .866)))
    ladoy = np.where(ds.argmax(0) == 0, 0, np.where(ds.argmax(0) == 1, .866 * np.sign(qx * .5 + qy * .866), -.866 * np.sign(qx * .5 - qy * .866)))
    luz = -(ladox * .55 + ladoy * .83)
    foco = np.exp(-(np.hypot((X - .66) * W / H, Y - .20) / .75) ** 2)
    textura = fbm(40, 24, 4, 71, .7) - .5
    v = (.055 + .24 * azar * (.25 + foco) + .10 * foco + .05 * textura) + bisel * luz * (.10 + .34 * foco)
    v += .05 * (-(qy / lado)) * (.4 + foco)
    v = np.clip(v, .012, 1) * tapa + .006 * (1 - tapa)
    return vineta(np.stack([v * .97, v * .985, v * 1.04], -1).astype(np.float32), .35)


def aurora():
    im = degrade(Y, (0, "#050a1c"), (.55, "#0b2338"), (.8, "#134050"), (1, "#0a1a22"))
    r = np.random.default_rng(2)
    est = np.zeros((H, W), np.float32)
    for _ in range(900):
        x, y, a = r.integers(1, W - 2), int(r.random() ** 1.2 * H * .7), r.random() ** 3
        est[y, x] += .35 + a
        if a > .55: est[y - 1:y + 2, x - 1:x + 2] += .22 * a
    im = im + est[..., None] * color("#dbe9ff")
    for i, (c1, c2, yb, am) in enumerate([("#37ffa8", "#7a5cff", .52, 1.0), ("#2be7d0", "#b04dff", .40, .75), ("#6dff8a", "#3c8bff", .60, .55)]):
        x = X[0]
        b = yb + .13 * np.sin(6.283 * (.62 + .25 * i) * x + 1.7 * i + .6) + .10 * (linea(5 + i, 4, 300 + i) - .5)
        d = (b[None, :] - Y)
        cort = linea(110 + 30 * i, 3, 310 + i)[None, :] * .75 + linea(9, 3, 320 + i)[None, :] * .9
        largo = .16 + .22 * linea(6, 3, 330 + i)[None, :]
        k = np.where(d > 0, np.exp(-d / largo), np.exp(d / .012)) * np.clip(cort - .35, 0, 1.3) * am
        im = im + (k * np.exp(-np.clip(d, 0, 1) / .16))[..., None] * color(c1) * .80 + (k * suave(.02, .30, d))[..., None] * color(c2) * .75
    im = cordillera(np.clip(im, 0, 1), color("#123944"), "#03080d", 515, 3, .35, .72, .10, .20, 3)
    return vineta(im, .25)


FONDOS = {"Dunas": dunas, "Cumbre": cumbre, "Panal": panal, "Bosque": bosque, "Rojo": rojo, "Aurora": aurora,
          "Atardecer": atardecer, "Abismo": abismo}

if __name__ == "__main__":
    salida = Path(sys.argv[1]); salida.mkdir(parents=True, exist_ok=True)
    for nombre in sys.argv[2:] or FONDOS:
        im = grano(np.clip(FONDOS[nombre](), 0, 1), .008 if nombre != "Cumbre" else .012)
        Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(salida / f"{nombre}.jpg", quality=88, optimize=True)
        print(nombre, (salida / f"{nombre}.jpg").stat().st_size // 1024, "KB", flush=True)
