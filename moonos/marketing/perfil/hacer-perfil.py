"""Fotos de perfil de MoonOS (1080x1080), tres estilos con la luna creciente de siempre:
  noche   fondo casi negro con tono violeta, luna con brillo suave y una órbita fina (como la pantalla de bloqueo)
  vidrio  la luna en degradado lila → violeta, con borde de luz, sobre violeta profundo
  claro   fondo blanco perla y la luna en violeta oscuro (como el logo del video «MoonOS de cerca»)
Todo va centrado para que se vea bien recortado en círculo (TikTok, Discord, YouTube).
Uso: python3 hacer-perfil.py <carpeta-salida>"""
import os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
S = 4; L = 1080 * S          # se dibuja 4 veces más grande y se achica: bordes suaves
C = L // 2


def radial(c_centro, c_borde, cx=.5, cy=.42, r=.75):
    y, x = np.mgrid[0:L, 0:L] / L
    d = np.clip(np.hypot(x - cx, y - cy) / r, 0, 1)[..., None] ** 1.3
    return Image.fromarray((np.array(c_centro) * (1 - d) + np.array(c_borde) * d).astype(np.uint8))


def luna(radio=330, corte=(.42, -.30), r2=.86):
    """Máscara de la luna creciente (misma forma en las tres): un círculo menos otro corrido arriba a la derecha."""
    m = Image.new("L", (L, L), 0); d = ImageDraw.Draw(m)
    R = radio * S; cx, cy = C - 30 * S, C + 10 * S
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    ox, oy, Rc = cx + corte[0] * R, cy + corte[1] * R, R * r2
    d.ellipse((ox - Rc, oy - Rc, ox + Rc, oy + Rc), fill=0)
    return m


def estrellas(img, n, semilla, alfa=(60, 200), tam=(1, 3)):
    rng = random.Random(semilla); capa = Image.new("RGBA", (L, L), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for _ in range(n):
        x, y = rng.uniform(.08, .92) * L, rng.uniform(.08, .92) * L
        if np.hypot(x - C, y - C) < 420 * S: continue                     # no encima de la luna
        r = rng.uniform(*tam) * S / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rng.randint(*alfa)))
    img.alpha_composite(capa)


def brillo(img, mascara, color, radio, fuerza):
    g = Image.new("RGBA", (L, L), color + (0,)); g.putalpha(mascara.filter(ImageFilter.GaussianBlur(radio * S)).point(lambda v: int(v * fuerza)))
    img.alpha_composite(g)


def guardar(img, nombre):
    img.convert("RGB").resize((1080, 1080), Image.LANCZOS).save(os.path.join(OUT, nombre), quality=95)


m = luna()

# 1 · noche
img = radial((34, 24, 70), (6, 5, 14)).convert("RGBA")
anillo = Image.new("L", (L, L), 0); da = ImageDraw.Draw(anillo)          # órbita fina alrededor
R = 430 * S; da.ellipse((C - R, C - R, C + R, C + R), outline=255, width=3 * S)
brillo(img, anillo, (170, 150, 255), 10, .9)
img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (L, L), (200, 185, 255)).split(), anillo.point(lambda v: v * 55 // 100))))
estrellas(img, 40, 7, (40, 150))
brillo(img, m, (180, 160, 255), 60, .55)
cara = radial((250, 248, 255), (214, 204, 255), .38, .40, .5).convert("RGBA"); cara.putalpha(m)
img.alpha_composite(cara)
guardar(img, "perfil-noche.png")

# 2 · vidrio
img = radial((70, 45, 150), (14, 10, 36), .5, .45, .8).convert("RGBA")
estrellas(img, 55, 3, (50, 170))
brillo(img, m, (150, 110, 255), 80, .8)
cara = radial((255, 240, 255), (140, 110, 255), .30, .30, .9).convert("RGBA"); cara.putalpha(m)
img.alpha_composite(cara)
borde = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5 * S))
img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (L, L), (255, 255, 255)).split(), borde.point(lambda v: min(255, v * 2)))))
guardar(img, "perfil-vidrio.png")

# 3 · claro
img = radial((255, 255, 255), (232, 230, 242), .5, .4, .9).convert("RGBA")
sombra = Image.new("RGBA", (L, L), (40, 20, 110, 0)); sombra.putalpha(m.filter(ImageFilter.GaussianBlur(40 * S)).point(lambda v: v * 30 // 100))
img.alpha_composite(sombra, (0, 26 * S))
cara = radial((92, 70, 220), (30, 20, 80), .30, .30, .9).convert("RGBA"); cara.putalpha(m)
img.alpha_composite(cara)
guardar(img, "perfil-claro.png")
print("listo:", sorted(os.listdir(OUT)))
