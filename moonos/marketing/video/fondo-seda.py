"""Fondo «Seda lunar» de MoonOS: capas curvas como seda, con luz y sombra, en colores de la luna."""
import sys, numpy as np
from PIL import Image, ImageFilter
W, H = int(sys.argv[2]) if len(sys.argv) > 2 else 2560, int(sys.argv[3]) if len(sys.argv) > 3 else 1440
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, y / H
def mezcla(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]; return c1 * (1 - t) + c2 * t
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
# fondo: noche índigo con luz de luna arriba a la derecha
img = mezcla(C('#0d0b24'), C('#2a2266'), (u * 0.6 + (1 - v) * 0.7) / 1.3)
# estrellas muy suaves en el cielo (quedan solo donde no hay seda)
rng0 = np.random.default_rng(3)
for _ in range(int(W * H / 9000)):
    sx, sy = rng0.integers(0, W), rng0.integers(0, H)
    b = rng0.uniform(60, 190) * (1 - sy / H)
    r = 1 if rng0.random() < 0.85 else 2
    img[max(0, sy - r + 1):sy + r, max(0, sx - r + 1):sx + r] += b * 0.5
# capas de seda (de atrás hacia adelante): (posición, amplitud, frecuencia, fase, color claro, color oscuro)
capas = [
    (0.10, 0.20, 0.9, 0.2, '#4e3fa6', '#16123c'),
    (0.30, 0.22, 0.8, 1.3, '#8473db', '#241d5c'),
    (0.50, 0.20, 0.9, 2.5, '#cbbdff', '#33287a'),
    (0.68, 0.21, 0.8, 3.6, '#f3e8d2', '#4f40a0'),   # luz de luna (crema)
    (0.88, 0.18, 0.9, 4.8, '#a594ef', '#1f1950'),
]
for k, (pos, amp, fr, fa, claro, oscuro) in enumerate(capas):
    # borde de la capa: curva diagonal (de abajo a la izquierda hacia arriba a la derecha)
    borde = pos + amp * np.sin(fr * np.pi * u + fa) - 0.85 * (u - 0.5)
    d = (v - borde)                       # > 0: dentro de la capa (debajo del borde)
    dentro = d > 0
    # sombreado tipo tela: más claro cerca del borde, se oscurece hacia adentro, con ondulación suave
    # como tela enrollada: brillo cerca del canto, sombra suave y un segundo brillo más adentro
    luz = 0.78 * np.exp(-d / 0.11) + 0.32 * np.exp(-((d - 0.16) / 0.07) ** 2) * (0.6 + 0.4 * np.sin(2.2 * np.pi * u + fa))
    color = mezcla(C(oscuro), C(claro), luz)
    # sombra que la capa proyecta sobre lo de atrás (justo encima del borde)
    sombra = np.clip(1 - (-d) / 0.035, 0, 1) * (~dentro)
    img = img * (1 - 0.35 * sombra[..., None])
    img = np.where(dentro[..., None], color, img)
    # brillo fino en el borde (como el canto del papel)
    canto = np.exp(-(d / 0.0028) ** 2) * (0.55 + 0.45 * np.clip(1.2 - u, 0, 1))
    img = img + canto[..., None] * (255 - img) * 0.75
# grano suave para que no se vea plástico y viñeta
rng = np.random.default_rng(7)
img = img + rng.normal(0, 1.2, img.shape[:2])[..., None]
r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2)
img = img * (1 - 0.25 * np.clip(r - 0.35, 0, 1)[..., None])
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
im.save(sys.argv[1], quality=95)
print('ok', im.size)
