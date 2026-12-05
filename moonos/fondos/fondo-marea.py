"""Fondo «Marea lunar» de MoonOS: un halo de luz azul y violeta que se curva sobre la noche.

Uso: python3 fondo-marea.py salida.jpg [ancho alto [x y radio]]
     x, y y radio ubican el halo (por defecto 0.64 0.25 0.165; el inicio de sesión usa 0.80 0.25 0.13).
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (2560, 1440)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, (y - H / 2) / W + 0.5 * H / W          # coordenadas sin deformar (proporción real)
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def mezcla(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return c1 * (1 - t) + c2 * t


# noche: azul marino profundo, más claro arriba a la derecha
img = mezcla(C("#050818"), C("#141a52"), np.clip(u * 0.7 + (1 - y / H) * 0.6, 0, 1.3) / 1.3)

# halo principal: anillo de luz alrededor de un círculo grande, corrido a la derecha
cx, cy, r = (float(a) for a in sys.argv[4:7]) if len(sys.argv) > 6 else (0.64, 0.25, 0.165)
d = np.sqrt((u - cx) ** 2 + (v - cy) ** 2)
angulo = np.arctan2(v - cy, u - cx)
borde = d - r * (1 + 0.015 * np.sin(3 * angulo + 0.6))           # anillo apenas ondulado
anillo = np.exp(-(borde / 0.008) ** 2)                           # canto brillante
resplandor = np.exp(-np.clip(borde, 0, None) / 0.07) * (borde > 0)
interior = np.clip(1 - d / r, 0, 1) ** 0.6 * (borde < 0)
lado = 0.5 + 0.5 * np.cos(angulo + 2.3)                          # luz que viene de arriba a la izquierda
img = mezcla(img, C("#1b2a8f"), interior * 0.55)
img = mezcla(img, C("#3a6bff"), resplandor * (0.35 + 0.45 * lado))
img = mezcla(img, C("#b9a8ff"), anillo * (0.25 + 0.75 * lado))
img = mezcla(img, C("#eaf2ff"), anillo ** 3 * lado * 0.9)

# ola de luz que cruza por abajo (como marea), en violeta
ola = 0.78 + 0.07 * np.sin(2.4 * np.pi * u + 0.8) - 0.18 * (u - 0.5)
dist = (y / H) - ola
cresta = np.exp(-(dist / 0.018) ** 2)
agua = np.clip(dist, 0, None)
img = mezcla(img, C("#0a0c2e"), np.clip(agua * 14, 0, 0.93))
img = mezcla(img, C("#7b63ff"), cresta * (0.45 + 0.35 * np.sin(1.6 * np.pi * u + 1.2)))
img = mezcla(img, C("#d8ceff"), cresta ** 4 * 0.6)

# estrellas pequeñas, solo en el cielo oscuro
rng = np.random.default_rng(7)
for _ in range(W * H // 7000):
    sx, sy = rng.integers(0, W), rng.integers(0, int(H * 0.75))
    if borde[sy, sx] > 0.02:
        img[sy, sx] += rng.uniform(0.15, 0.55) * (1 - sy / H)

# grano muy fino para que el degradado no tenga escalones
img += rng.normal(0, 0.006, img.shape).astype(np.float32)
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
im = im.filter(ImageFilter.GaussianBlur(0.6))
im.save(sys.argv[1] if len(sys.argv) > 1 else "marea.jpg", quality=92, optimize=True, progressive=True)
