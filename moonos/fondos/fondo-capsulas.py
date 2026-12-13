#!/usr/bin/env python3
"""Fondo «Cápsulas» de MoonOS: diez cápsulas verticales que van de casi blanco a gris oscuro sobre negro,
cada una encima de la siguiente (la más clara adelante). Con un toque lila muy suave, el de MoonOS.

Uso: python3 fondo-capsulas.py <carpeta-del-fondo>   (escribe contents/images/2560x1440.jpg y contents/screenshot.jpg)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H, S = 2560, 1440, 3          # se dibuja 3 veces más grande y se achica: bordes suaves
FONDO = (18, 17, 21)
CLARO, OSCURO = (230, 228, 236), (44, 42, 50)
N = 10


def mezcla(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def dibujar():
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), FONDO)
    ancho = round(0.105 * w)              # ancho de cada cápsula
    paso = round(0.0655 * w)              # cuánto se corre la siguiente
    total = ancho + paso * (N - 1)
    x0 = (w - total) // 2
    y0, y1 = round(0.17 * h), round(0.83 * h)
    # sombra suave debajo de cada cápsula (hacia la derecha), en una capa aparte y difuminada
    sombra = Image.new("L", (w, h), 0)
    ds = ImageDraw.Draw(sombra)
    for i in range(N - 1, -1, -1):
        x = x0 + i * paso
        ds.rounded_rectangle((x + 10 * S, y0, x + ancho + 18 * S, y1), radius=ancho // 2, fill=70)
    sombra = sombra.filter(ImageFilter.GaussianBlur(14 * S))
    img.paste(Image.new("RGB", (w, h), (0, 0, 0)), (0, 0), sombra)
    d = ImageDraw.Draw(img)
    for i in range(N - 1, -1, -1):        # de la más oscura (atrás) a la más clara (adelante)
        x = x0 + i * paso
        d.rounded_rectangle((x, y0, x + ancho, y1), radius=ancho // 2, fill=mezcla(CLARO, OSCURO, i / (N - 1)))
    return img.resize((W, H), Image.Resampling.LANCZOS)


def main():
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    (dest / "contents" / "images").mkdir(parents=True, exist_ok=True)
    img = dibujar()
    img.save(dest / "contents" / "images" / "2560x1440.jpg", quality=93)
    img.resize((400, 225), Image.Resampling.LANCZOS).save(dest / "contents" / "screenshot.jpg", quality=88)


if __name__ == "__main__":
    main()
