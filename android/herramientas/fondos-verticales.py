#!/usr/bin/env python3
"""Los fondos de MoonOS en vertical, para el celular. Usa las mismas funciones que moonos/fondos/hacer-fondos.py.

Uso: fondos-verticales.py <carpeta de salida> [nombre…]        (1260x2700, JPG)

Cada escena se dibuja más ancha que el celular y se recorta la mejor parte: así las montañas y las dunas
no salen estiradas hacia arriba.
"""
import importlib.util
import sys
from pathlib import Path
import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fondos", AQUI.parent.parent / "moonos/fondos/hacer-fondos.py")
f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)

ANCHO, ALTO, TOTAL = 1260, 2700, 3000


def eclipse():
    """El anillo de luz del inicio de sesión de MoonOS."""
    asp = f.W / f.H
    im = f.degrade(f.Y, (0, "#080a2a"), (.45, "#0d1448"), (1, "#05061a"))
    d = np.hypot((f.X - .5) * asp, f.Y - .40); r = .155
    halo = np.exp(-np.clip(d - r, 0, 9) / .10) * (d > r)
    ang = np.arctan2(f.Y - .40, (f.X - .5) * asp)
    lado = .55 + .45 * np.cos(ang + .8)
    im = im + (halo * (.30 + .60 * lado))[..., None] * f.color("#2f57e6")
    im = f.mezcla(im, np.broadcast_to(f.color("#080c33"), im.shape), 1 - f.suave(r - .012, r + .002, d))
    aro = np.exp(-((d - r) / .0075) ** 2) * (.45 + .55 * lado)
    im = im + aro[..., None] * f.color("#cdc3ff") * .75
    for amp, base, fase, c, g in ((.035, .745, .4, "#8a72ff", .012), (.05, .80, 2.1, "#5a3fd8", .020)):
        b = base + amp * np.sin(6.283 * 1.15 * f.X[0] + fase)
        dy = f.Y - b[None, :]
        im = im * (1 - .50 * f.suave(0, .02, dy))[..., None] + (np.exp(-np.clip(dy, 0, 9) / .10) * (dy > 0) * .16 + np.exp(-(dy / g) ** 2) * .50)[..., None] * f.color(c)
    r_ = np.random.default_rng(12)
    for _ in range(260):
        x, y, a = r_.integers(2, f.W - 3), int(r_.random() * f.H * .66), r_.random() ** 3
        if d[y, x] > r + .02:
            im[y, x] += .25 + .6 * a
            if a > .5: im[y - 1:y + 2, x - 1:x + 2] += .16 * a
    return f.vineta(im, .25)


# nombre: (función, qué parte del ancho se queda)
ESCENAS = {"Dunas": (f.dunas, .30), "Cumbre": (f.cumbre, .5), "Panal": (f.panal, .75), "Bosque": (f.bosque, .5), "Rojo": (f.rojo, .45),
           "Aurora": (f.aurora, .5), "Atardecer": (f.atardecer, .70), "Abismo": (f.abismo, .56), "Eclipse": (eclipse, .5)}

if __name__ == "__main__":
    f.W, f.H = TOTAL, ALTO
    f.X, f.Y = np.meshgrid(np.linspace(0, 1, f.W, dtype=np.float32), np.linspace(0, 1, f.H, dtype=np.float32))
    salida = Path(sys.argv[1]); salida.mkdir(parents=True, exist_ok=True)
    for nombre in sys.argv[2:] or ESCENAS:
        hacer, centro = ESCENAS[nombre]
        im = f.grano(np.clip(hacer(), 0, 1), .007)
        x = int(np.clip(centro * TOTAL - ANCHO / 2, 0, TOTAL - ANCHO))
        im = (np.clip(im[:, x:x + ANCHO], 0, 1) * 255 + .5).astype(np.uint8)
        Image.fromarray(im).save(salida / f"{nombre.lower()}.jpg", quality=86, optimize=True, progressive=True)
        print(nombre, (salida / f"{nombre.lower()}.jpg").stat().st_size // 1024, "KB", flush=True)
