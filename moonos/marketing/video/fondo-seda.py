"""Fondo «Seda lunar» de MoonOS: capas curvas como seda, con luz y sombra, en colores de la luna.

Uso: fondo-seda.py salida.png [ancho] [alto] [clara]
Con «clara» sale «Seda clara»: las mismas curvas, de día (blanco y lavanda)."""
import sys, numpy as np
from PIL import Image, ImageFilter
W, H = int(sys.argv[2]) if len(sys.argv) > 3 else 2560, int(sys.argv[3]) if len(sys.argv) > 3 else 1440
CLARA = 'clara' in sys.argv
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / W, y / H
def mezcla(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]; return c1 * (1 - t) + c2 * t
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
# fondo: noche índigo con luz de luna arriba a la derecha
img = mezcla(C('#0d0b24'), C('#2a2266'), (u * 0.6 + (1 - v) * 0.7) / 1.3)
if CLARA: img = mezcla(C('#cfcdec'), C('#f3f2fb'), (u * 0.6 + (1 - v) * 0.7) / 1.3)
# estrellas muy suaves en el cielo (quedan solo donde no hay seda)
rng0 = np.random.default_rng(3)
for _ in range(0 if CLARA else int(W * H / 9000)):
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
if CLARA:
    capas = [(p, a, f, fa, c, o) for (p, a, f, fa, _, _), (c, o) in zip(capas, [
        ('#ffffff', '#bcb5ef'), ('#ebe6ff', '#7a69dc'), ('#ffffff', '#c3bcf6'), ('#fffaf0', '#b7acf1'), ('#faf8ff', '#cdc7f6')])]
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
    img = img * (1 - (0.22 if CLARA else 0.35) * sombra[..., None])
    img = np.where(dentro[..., None], color, img)
    # brillo fino en el borde (como el canto del papel)
    canto = np.exp(-(d / 0.0028) ** 2) * (0.55 + 0.45 * np.clip(1.2 - u, 0, 1))
    img = img + canto[..., None] * (255 - img) * 0.75
    if CLARA:   # una línea violeta fina bajo el canto, para que las curvas se lean de día
        hilo = np.exp(-((d - 0.0085) / 0.0032) ** 2) * (0.35 + 0.4 * np.clip(np.sin(1.3 * np.pi * u + fa), 0, 1)); img = mezcla(img, C('#6a50ea'), hilo)
        if k == 3:   # un pliegue más en la capa grande
            e = d - 0.33 - 0.05 * np.sin(1.9 * np.pi * u + 0.6); den = np.clip(e / 0.004, 0, 1)
            img = mezcla(img, C('#7d68e2'), 0.62 * den * np.exp(-np.clip(e, 0, 9) / 0.085)); img = mezcla(img, C('#ffffff'), 0.9 * np.exp(-(e / 0.0026) ** 2))
        for dd, gr, co, fu in ((0.075, 0.0022, '#ffffff', 0.7), (0.17, 0.0030, '#6a50ea', 0.45), (0.185, 0.0022, '#ffffff', 0.55)):
            img = mezcla(img, C(co), np.exp(-((d - dd - 0.02 * np.sin(1.7 * np.pi * u + fa)) / gr) ** 2) * fu * np.clip(np.sin(np.pi * (u * 0.9 + 0.1 * k)), 0, 1))
# grano suave para que no se vea plástico y viñeta
rng = np.random.default_rng(7)
img = img + rng.normal(0, 1.2, img.shape[:2])[..., None]
r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2)
img = img * (1 - (0.05 if CLARA else 0.25) * np.clip(r - 0.35, 0, 1)[..., None])
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
im.save(sys.argv[1], quality=95)
print('ok', im.size)
