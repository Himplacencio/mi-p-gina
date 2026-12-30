#!/usr/bin/env python3
"""Dibuja el fondo de PlanckOS y los marcos de ventana (claro y oscuro). Todo es propio.   python3 planck/arte/hacer.py  (necesita numpy y Pillow)"""
import os
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = AQUI + "/prototipo/"

def fondo(W=1920, H=1080):
    """las curvas de Planck de verdad, a tres temperaturas, como cerros de luz"""
    y, x = np.mgrid[0:H, 0:W].astype(float); im = np.dstack([9 + 10 * (y / H), 11 + 8 * (y / H), 24 + 20 * (y / H)])
    E = [(0, (92, 66, 255)), (.2, (64, 128, 255)), (.36, (150, 190, 255)), (.46, (255, 214, 160)), (.6, (255, 150, 66)), (.78, (255, 78, 62)), (1, (150, 26, 86))]
    col = np.dstack([np.interp(x / W, [k for k, _ in E], [v[i] for _, v in E]) for i in range(3)])
    f = lambda l: l ** -5 / (np.exp(4.965 / l) - 1)
    for T, alto, fuerza in ((1.0, .80, .50), (.80, .56, .42), (.62, .36, .40)):
        c = f(np.linspace(.22, 3.0, W) * T); c /= c.max(); top = H * (1.02 - alto * c); d = y - top[None, :]
        a = np.clip(d / 2 + .5, 0, 1) * fuerza * np.exp(-np.maximum(d, 0) / (H * .42)); im = im * (1 - a[..., None]) + col * a[..., None]
        dist = np.abs(d) / np.sqrt(1 + np.gradient(top) ** 2)[None, :]; luz = np.exp(-(dist / 2.2) ** 2) * 1.36 * fuerza + np.exp(-dist / 26) * .22
        im = im + (col * .55 + 255 * .45) * np.clip(luz, 0, 1)[..., None] * (1 - im / 300)
    im += np.random.default_rng(1).uniform(-1, 1, (H, W, 1))      # un poco de grano: sin esto se ven franjas
    Image.fromarray(np.clip(im, 0, 255).astype("uint8")).save(P + "comun/usr/share/planck/fondo.jpg", quality=93)

def marco(nombre, bg, borde, tinta, encima, apretado, letras):
    """botones grandes y a la derecha, como los que espera quien viene de Windows; cada color va como (activa, inactiva)"""
    D = f"{P}xfce/usr/share/themes/{nombre}/xfwm4/"; os.makedirs(D, exist_ok=True); A, S, R = 32, 8, 12; EST = ("active", "inactive")
    guarda = lambda n, i: i.save(D + n + ".png", optimize=True); voltea = lambda i: i.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    def liso(w, h, k): i = Image.new("RGBA", (w, h), bg[k] + (255,)); ImageDraw.Draw(i).line([0, 0, w, 0], fill=borde[k] + (255,)); return i
    for k, e in enumerate(EST):
        for n in range(1, 6): guarda(f"title-{n}-{e}", liso(8, A, k))
        def curva(m): g = Image.new("L", (R * S, A * S), 0); ImageDraw.Draw(g).rounded_rectangle([m * S, m * S, R * 2 * S, A * 2 * S], (R - m) * S, fill=255); return g.resize((R, A), Image.LANCZOS)
        # la esquina va llena: quien la recorta (redonda y suave, también abajo) es picom, con este mismo radio
        i = Image.composite(Image.new("RGBA", (R, A), bg[k] + (255,)), Image.new("RGBA", (R, A), borde[k] + (255,)), curva(1))
        l = Image.new("RGBA", (2, 8), bg[k] + (255,)); ImageDraw.Draw(l).line([0, 0, 0, 8], fill=borde[k] + (255,))
        c = Image.new("RGBA", (10, 2), bg[k] + (255,)); d = ImageDraw.Draw(c); d.line([0, 1, 10, 1], fill=borde[k] + (255,)); d.point((0, 0), fill=borde[k] + (255,))
        for n, im in ((f"top-%s-{e}", i), (f"%s-{e}", l), (f"bottom-%s-{e}", c)): guarda(n % "left", im); guarda(n % "right", voltea(im))
        b = Image.new("RGBA", (8, 2), bg[k] + (255,)); ImageDraw.Draw(b).line([0, 1, 8, 1], fill=borde[k] + (255,)); guarda(f"bottom-{e}", b); guarda(f"menu-{e}", liso(30, A, k))
    for n in ("close", "hide", "maximize", "maximize-toggled"):
        for est in ("active", "inactive", "prelight", "pressed"):
            k = est == "inactive"; w = 42; f, t = bg[k], tinta[k]
            if est == "prelight": f, t = ((232, 58, 54), (255,) * 3) if n == "close" else encima
            if est == "pressed": f, t = ((190, 38, 36), (255,) * 3) if n == "close" else apretado
            i = Image.new("RGBA", (w * S, A * S), f + (255,)); d = ImageDraw.Draw(i); cx, cy, r, g = w * S / 2, (A + 1) * S / 2, 5 * S, int(1.4 * S)
            if n == "close": [d.line([cx - r, cy - r * s, cx + r, cy + r * s], fill=t, width=g) for s in (1, -1)]
            elif n == "hide": d.line([cx - r, cy, cx + r, cy], fill=t, width=g)
            elif n == "maximize": d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], 1.5 * S, outline=t, width=g)
            else:
                d.rounded_rectangle([cx - r + 2 * S, cy - r - S, cx + r + S, cy + r - 2 * S], 1.5 * S, outline=t, width=g); d.rounded_rectangle([cx - r - S, cy - r + 2 * S, cx + r - 2 * S, cy + r + S], 1.5 * S, fill=f, outline=t, width=g)
            i = i.resize((w, A), Image.LANCZOS); ImageDraw.Draw(i).line([0, 0, w, 0], fill=borde[k] + (255,)); guarda(f"{n}-{est}", i)
    open(D + "themerc", "w").write(f"""active_text_color={letras[0]}
inactive_text_color={letras[1]}
button_offset=6
button_spacing=0
full_width_title=true
maximized_offset=0
show_app_icon=true
title_alignment=left
title_horizontal_offset=4
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=1
title_vertical_offset_inactive=1
""")

def apoyos():
    """lo que se ve antes del escritorio: menú de arranque, encendido, entrada e instalador"""
    from PIL import ImageFilter
    C = P + "comun/usr/share/planck/"; f = Image.open(C + "fondo.jpg"); logo = Image.open(C + "planck.png").convert("RGBA")
    f.filter(ImageFilter.GaussianBlur(26)).save(C + "entrada.jpg", quality=88)
    T = P + "xfce/usr/share/planck/arranque/"; os.makedirs(T, exist_ok=True)
    Image.blend(f.resize((1280, 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (1280, 720), (9, 11, 24)), .5).save(T + "fondo.png", optimize=True); logo.resize((120, 120), Image.LANCZOS).save(T + "logo.png")
    g = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([0, 0, 95, 95], 36, fill=(255, 255, 255, 46), outline=(255, 255, 255, 90), width=4); g = g.resize((24, 24), Image.LANCZOS)      # en nueve partes: así crece sin deformarse
    for n, z in dict(nw=(0, 0, 10, 10), n=(10, 0, 14, 10), ne=(14, 0, 24, 10), w=(0, 10, 10, 14), c=(10, 10, 14, 14), e=(14, 10, 24, 14), sw=(0, 14, 10, 24), s=(10, 14, 14, 24), se=(14, 14, 24, 24)).items(): g.crop(z).save(T + f"elegido_{n}.png"); Image.new("RGBA", (z[2] - z[0], z[3] - z[1]), (0, 0, 0, 0)).save(T + f"otro_{n}.png")
    Y = P + "xfce/usr/share/plymouth/themes/planck/"; os.makedirs(Y, exist_ok=True); logo.resize((168, 168), Image.LANCZOS).save(Y + "logo.png")
    g = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([2, 2, 126, 126], fill=(238, 241, 248, 255)); g.resize((10, 10), Image.LANCZOS).save(Y + "punto.png")
    logo.resize((128, 128), Image.LANCZOS).save(P + "xfce/etc/calamares/branding/planck/logo.png"); logo.save(P + "xfce/etc/calamares/branding/planck/hola.png")
    from PIL import ImageFont; L = "/usr/share/fonts/opentype/inter/Inter"
    for n, (t, d) in enumerate((("Un sistema simple", "Un botón de inicio, una barra y tus programas donde esperas encontrarlos."), ("Liviano de verdad", "Usa muy poca memoria, también en computadores antiguos."),
                                ("Tus apps, con un clic", "La Tienda trae navegadores, música, oficina y juegos.")), 1):
        i = Image.blend(f.resize((1494, 840), Image.LANCZOS).crop((40, 0, 1454, 840)).filter(ImageFilter.GaussianBlur(22)), Image.new("RGB", (1414, 840), (9, 11, 24)), .45); i.paste(logo.resize((150, 150), Image.LANCZOS), (90, 90), logo.resize((150, 150), Image.LANCZOS))
        g = ImageDraw.Draw(i); g.text((90, 285), t, font=ImageFont.truetype(L + "-Bold.otf", 64), fill=(255, 255, 255)); g.text((92, 375), d, font=ImageFont.truetype(L + "-Regular.otf", 29), fill=(214, 220, 236))
        i = i.resize((808, 480), Image.LANCZOS)      # el instalador no achica las láminas: las corta
        i.save(P + f"xfce/etc/calamares/branding/planck/{n}.png", optimize=True)

fondo()
apoyos()
marco("Planck", ((231, 232, 235), (240, 241, 243)), ((176, 180, 190), (205, 208, 214)), ((60, 66, 80), (150, 155, 166)), ((212, 215, 221), (30, 34, 44)), ((194, 198, 206), (30, 34, 44)), ("#2b3040", "#8a909c"))
marco("Planck-Oscuro", ((47, 52, 63), (56, 60, 74)), ((26, 28, 36), (38, 41, 51)), ((214, 219, 230), (128, 134, 150)), ((72, 78, 94), (255,) * 3), ((88, 95, 113), (255,) * 3), ("#e6e9f2", "#8b91a3"))
