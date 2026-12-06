# Dibuja el ícono de Eclipse (la IA de Luna): círculo negro con un eclipse total al centro,
# la corona dorada brillando alrededor y el «anillo de diamante» (destello) arriba a la derecha.
# Uso: python3 hacer-eclipse.py salida.png
import sys, math
import numpy as np
from PIL import Image

N = 512; S = 4 * N                      # se dibuja 4 veces más grande y se achica (bordes suaves)
y, x = np.mgrid[0:S, 0:S].astype(np.float32)
cx = cy = S / 2
d = np.hypot(x - cx, y - cy)
ang = np.arctan2(y - cy, x - cx)
img = np.zeros((S, S, 4), np.float32)

# fondo: círculo negro con un poco de azul noche al centro
R0 = S * 0.45
dentro = np.clip((R0 - d) / 3, 0, 1)
fondo = np.stack([np.full_like(d, 10), np.full_like(d, 9), np.full_like(d, 16)], -1)
fondo += (np.clip(1 - d / R0, 0, 1) ** 2)[..., None] * np.array([18, 14, 34], np.float32)
img[..., :3] = fondo; img[..., 3] = dentro * 255

# corona: brillo dorado que cae hacia afuera, con rayos suaves
Rl = S * 0.20                            # radio de la luna
fuera = np.clip(d - Rl, 0, None)
rayos = 1 + 0.35 * np.sin(ang * 9) * np.sin(ang * 4 + 1) 
corona = np.exp(-fuera / (S * 0.055)) * rayos + 0.5 * np.exp(-fuera / (S * 0.012))
corona *= (d > Rl - 2)
col = np.array([255, 196, 110], np.float32); blanco = np.array([255, 248, 230], np.float32)
cerca = np.exp(-fuera / (S * 0.01))[..., None]
luz = (col * (1 - cerca) + blanco * cerca) * np.clip(corona, 0, 1.6)[..., None]
img[..., :3] = img[..., :3] + luz * (dentro[..., None])

# anillo fino brillante justo en el borde de la luna
anillo = np.exp(-((d - Rl) / (S * 0.006)) ** 2)
img[..., :3] += blanco * anillo[..., None] * 0.9

# destello («anillo de diamante») arriba a la derecha
a0 = -math.pi / 4
px, py = cx + Rl * math.cos(a0), cy + Rl * math.sin(a0)
dd = np.hypot(x - px, y - py)
img[..., :3] += blanco * (np.exp(-dd / (S * 0.022)) * 1.3)[..., None]
for th in (a0, a0 + math.pi / 2):        # dos rayitos en cruz
    u = (x - px) * math.cos(th) + (y - py) * math.sin(th)
    v = -(x - px) * math.sin(th) + (y - py) * math.cos(th)
    img[..., :3] += blanco * (np.exp(-np.abs(v) / (S * 0.004)) * np.exp(-np.abs(u) / (S * 0.07)) * 0.9)[..., None]

# la luna: disco negro que tapa el sol (encima de todo, salvo el destello del borde)
luna = np.clip((Rl - d) / 3, 0, 1)
img[..., :3] = img[..., :3] * (1 - luna[..., None]) + np.array([4, 4, 8], np.float32) * luna[..., None]

img[..., :3] = np.clip(img[..., :3], 0, 255)
out = Image.fromarray(img.astype(np.uint8), "RGBA").resize((N, N), Image.LANCZOS)
out.save(sys.argv[1] if len(sys.argv) > 1 else "moonos-eclipse.png")
