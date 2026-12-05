"""Video vertical «Cómo hicimos la barra de juego» (1080x1920, unos 28 s, sin voz: la música se pone en TikTok).
Es el compañero del video de Quantum OS (la barra en acción): acá se cuenta cómo se hizo.
  1. Título · 2. El diseño (la ficha de Quantum, de arriba hacia abajo) · 3. El código (barra.py)
  4. Juntos (cómo se fue armando) · 5. El resultado (la barra abierta) · 6. «Diseñada por Quantum OS»
Uso: python3 montar-como-se-hizo.py <ficha-diseno.png> <barra.py> <grabacion.mp4> <salida.mp4>
  ficha-diseno.png: captura de página entera (1080 de ancho) de la ficha de diseño v3 de Quantum
  grabacion.mp4: la que sale de grabar.py (la barra se abre a los 2,0 s)"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import PythonLexer

FICHA, CODIGO, RAW, SALIDA = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def fuente(n, t): return ImageFont.truetype(F + n, t)
TINTA, GRIS, LILA = (29, 29, 31), (110, 110, 115), (150, 130, 255)
OSCURO = (14, 13, 22)


def degradado(a, b):
    y = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((np.array(a) * (1 - y) + np.array(b) * y).repeat(W, 1).astype(np.uint8))
CLARO = degradado((248, 248, 250), (236, 236, 241))
NOCHE = degradado((18, 16, 30), (8, 8, 12))
suave = lambda u: 0.5 - 0.5 * np.cos(np.pi * min(1, max(0, u)))
sale = lambda u: 1 - (1 - min(1, max(0, u))) ** 3


def texto(lineas, color, centro_y):
    """lineas: [(texto, fuente o (fuente, color), espacio_después)] → capa RGBA centrada en centro_y."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    alto = sum((f[0] if isinstance(f, tuple) else f).getbbox(t)[3] + e for t, f, e in lineas)
    y = centro_y - alto // 2
    for t, f, e in lineas:
        f, c = f if isinstance(f, tuple) else (f, color)
        d.text((W // 2, y), t, font=f, fill=c, anchor="mt"); y += f.getbbox(t)[3] + e
    return capa


def aparecer(base, capa, t, dur=0.6, sube=26):
    k = sale(t / dur)
    if k <= 0: return
    c = capa.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * k)))
    base.alpha_composite(c, (0, int(sube * (1 - k))))


def tarjeta(img, radio=40):
    """img con esquinas redondeadas y sombra suave (RGBA, con 100 px de margen para la sombra)."""
    w, h = img.size
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=255)
    s = Image.new("RGBA", (w + 200, h + 200), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((100, 118, w + 99, h + 117), radio, fill=(20, 20, 40, 70))
    s = s.filter(ImageFilter.GaussianBlur(30))
    c = img.convert("RGBA"); c.putalpha(m); s.alpha_composite(c, (100, 100))
    return s


def titulo(num, t1, t2):
    return texto([(num, (fuente("Inter-Medium.otf", 34), LILA), 18),
                  (t1, fuente("InterDisplay-SemiBold.otf", 84), 22),
                  (t2, (fuente("Inter-Regular.otf", 38), GRIS), 0)], TINTA, 330)


escenas = []
def escena(dur):
    def r(f): escenas.append((dur, f)); return f
    return r


# Las duraciones de las escenas van calzadas con la voz (voz-como-se-hizo.wav, medida con silencedetect):
#   0,0 apertura · 5,9 diseño · 11,3 código · 16,3 juntos · 20,4 resultado · 25,0 cierre (fin a los 28,5 s)
# 1 · título
T1 = texto([("Cómo hicimos", (fuente("Inter-Regular.otf", 52), (190, 185, 210)), 14),
            ("la barra de juego", fuente("InterDisplay-SemiBold.otf", 108), 34),
            ("MoonOS  ×  Quantum OS", (fuente("Inter-Regular.otf", 40), LILA), 0)], (245, 245, 247), 920)
@escena(5.97)
def _(t):
    im = NOCHE.convert("RGBA"); aparecer(im, T1, t - 0.2, 0.9, 40); return im


# 2 · el diseño: la ficha de Quantum, bajando despacio
ficha = Image.open(FICHA).convert("RGB")
VW, VH = 900, 1180                               # ventana de la tarjeta en pantalla
esc = VW / ficha.width
ficha = ficha.resize((VW, int(ficha.height * esc)), Image.LANCZOS)
BAJA = min(ficha.height - VH, int(2600 * esc))   # hasta colores y tipografía
T2 = titulo("1 · EL DISEÑO", "Quantum OS", "dibujó cada detalle: colores, letras y medidas.")
@escena(5.67)
def _(t):
    im = CLARO.convert("RGBA")
    y = int(BAJA * suave((t - 0.6) / 4.6))
    card = tarjeta(ficha.crop((0, y, VW, y + VH)))
    k = sale(t / 0.7)
    card.putalpha(card.getchannel("A").point(lambda v: int(v * k)))
    im.alpha_composite(card, ((W - card.width) // 2, 640 - 100 + int(40 * (1 - k))))
    aparecer(im, T2, t - 0.1); return im


# 3 · el código: barra.py pasando, resaltado
fuente_cod = "JetBrains Mono"
cod = open(CODIGO, encoding="utf-8").read().splitlines()
desde = next(i for i, l in enumerate(cod) if l.startswith("def clips_activos"))
trozo = "\n".join(cod[desde:desde + 70])
png = highlight(trozo, PythonLexer(), ImageFormatter(style="dracula", font_name=fuente_cod, font_size=26,
                                                      line_numbers=False, image_pad=30, line_pad=8))
import io
codigo = Image.open(io.BytesIO(png)).convert("RGB")
fondo_cod = Image.new("RGB", (VW, max(codigo.height, VH) + 60), (40, 42, 54))
fondo_cod.paste(codigo.crop((0, 0, min(VW, codigo.width), codigo.height)), (0, 60))
barra_v = ImageDraw.Draw(fondo_cod)            # tres puntos y el nombre del archivo arriba
for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
    barra_v.ellipse((26 + i * 30, 22, 44 + i * 30, 40), fill=c)
barra_v.text((VW // 2, 31), "barra.py", font=fuente("Inter-Medium.otf", 24), fill=(170, 170, 190), anchor="mm")
BAJA_C = max(0, fondo_cod.height - VH)
T3 = titulo("2 · EL CÓDIGO", "MoonOS", f"lo pasó a Python y Qt: {len(cod):,} líneas.".replace(",", "."))
@escena(5.17)
def _(t):
    im = CLARO.convert("RGBA")
    y = int(min(BAJA_C, 1100) * suave((t - 0.6) / 4.2))
    card = tarjeta(fondo_cod.crop((0, y, VW, y + VH)) if y else fondo_cod.crop((0, 0, VW, VH)))
    k = sale(t / 0.7)
    card.putalpha(card.getchannel("A").point(lambda v: int(v * k)))
    im.alpha_composite(card, ((W - card.width) // 2, 640 - 100 + int(40 * (1 - k))))
    aparecer(im, T3, t - 0.1); return im


# 4 · juntos: cómo se fue armando
PASOS = [("Quantum OS", "Diseño v3 de la barra", (150, 110, 255)),
         ("MoonOS", "Primera versión en Python", (60, 60, 70)),
         ("Quantum OS", "Revisión y sugerencias", (150, 110, 255)),
         ("MoonOS", "Arreglos de la revisión", (60, 60, 70)),
         ("Quantum OS", "Clips de 30 s, Wayfire y animaciones", (150, 110, 255)),
         ("Los dos", "Todo unido en una sola barra", (40, 160, 110))]
T4 = titulo("3 · JUNTOS", "Paso a paso", "cada uno mejoró lo del otro.")
def fila(quien, que, color):
    capa = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.rounded_rectangle((110, 10, 970, 140), 30, fill=(255, 255, 255, 255))
    fq = fuente("Inter-SemiBold.otf", 28)
    ancho = int(fq.getlength(quien)) + 44
    d.rounded_rectangle((140, 28, 140 + ancho, 72), 22, fill=color)
    d.text((140 + ancho // 2, 50), quien, font=fq, fill=(255, 255, 255), anchor="mm")
    d.text((142, 86), que, font=fuente("Inter-Medium.otf", 34), fill=TINTA)
    s = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((110, 18, 970, 148), 30, fill=(20, 20, 40, 40))
    s = s.filter(ImageFilter.GaussianBlur(12)); s.alpha_composite(capa)
    return s
FILAS = [fila(*p) for p in PASOS]
@escena(4.47)
def _(t):
    im = CLARO.convert("RGBA")
    aparecer(im, T4, t - 0.1)
    for i, f in enumerate(FILAS):
        k = sale((t - 0.5 - i * 0.55) / 0.5)
        if k <= 0: continue
        c = f.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * k)))
        im.alpha_composite(c, (int(60 * (1 - k)), 660 + i * 172))
    return im


# 5 · el resultado: la barra abriéndose encima del juego
def leer(ini, dur):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-i", RAW, "-t", str(dur), "-r", str(FPS),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(1920 * 1080 * 3)
        if len(b) < 1920 * 1080 * 3: break
        out.append(Image.frombytes("RGB", (1920, 1080), b))
    return out
GRAB = leer(2.6, 5.6)             # la barra se abre a los 2,0 s (antes la pantalla virtual está negra)
T5 = titulo("4 · EL RESULTADO", "Super + G", "y aparece encima de tu juego.")
NOTA = texto([("Demostración con datos de ejemplo", fuente("Inter-Regular.otf", 26), 0)], (134, 134, 139), 1830)
@escena(4.87)
def _(t):
    im = CLARO.convert("RGBA")
    fr = GRAB[min(len(GRAB) - 1, int(t * FPS))]
    z = 1.0 + 0.06 * suave(t / 4.8)
    cw, ch = int(1180 / z), int(1180 / z * 900 / 1000)       # recorte del panel izquierdo (rendimiento y capturas)
    cx, cy = 690, 545
    rec = fr.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)).resize((1000, 900), Image.LANCZOS)
    card = tarjeta(rec)
    k = sale(t / 0.7)
    card.putalpha(card.getchannel("A").point(lambda v: int(v * k)))
    im.alpha_composite(card, ((W - card.width) // 2, 700 - 100 + int(40 * (1 - k))))
    aparecer(im, T5, t - 0.1); aparecer(im, NOTA, t - 0.6); return im


# 6 · cierre
T6 = texto([("Diseñada por", (fuente("Inter-Regular.otf", 44), (190, 185, 210)), 16),
            ("Quantum OS", fuente("InterDisplay-SemiBold.otf", 112), 30),
            ("Código: MoonOS · libre (GPL-3.0)", (fuente("Inter-Regular.otf", 36), (150, 150, 160)), 0)],
           (245, 245, 247), 820)
T6b = texto([("Mira el video de Quantum OS", (fuente("Inter-SemiBold.otf", 44), (245, 245, 247)), 14),
             ("para verla en acción", (fuente("Inter-Regular.otf", 40), LILA), 0)], (245, 245, 247), 1220)
@escena(4.7)
def _(t):
    im = NOCHE.convert("RGBA"); aparecer(im, T6, t - 0.2, 0.9, 40); aparecer(im, T6b, t - 1.2, 0.8, 30); return im


CRUCE = 8          # cuadros de fundido entre escenas
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
       "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SALIDA]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
previo = None
for i, (dur, f) in enumerate(escenas):
    n = int(dur * FPS)
    for k in range(n):
        im = f(k / FPS).convert("RGB")
        if previo is not None and k < CRUCE and i > 0:
            im = Image.blend(previo[k], im, (k + 1) / (CRUCE + 1))
        if i + 1 < len(escenas) and k >= n - CRUCE:
            continue                                   # se mezcla al empezar la escena siguiente
        p.stdin.write(im.tobytes())
    previo = [f((n - CRUCE + j) / FPS).convert("RGB") for j in range(CRUCE)] if i + 1 < len(escenas) else None
p.stdin.close(); p.wait()
print("listo", SALIDA, round(sum(d for d, _ in escenas) - CRUCE / FPS * (len(escenas) - 1), 2), "s")
