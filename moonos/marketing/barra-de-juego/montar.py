"""Video vertical (1080x1920, 30 s) de la barra de juego, estilo limpio y elegante:
fondo claro, letras grandes, la grabación en marcos redondeados con sombra suave y fundidos.
Uso: python3 montar.py grabacion.mp4 salida.mp4 [musica.wav]
Las duraciones de las escenas van calzadas con la voz (voz.wav, medida con ffmpeg silencedetect):
  0,0 Barra de juego · 5,7 Super + G · 10,5 procesador · 14,6 últimos 30 s · 18,2 volumen
  22,9 sin salir del juego · 26,2 diseño y código · 30,6 gratis y libre (fin a los 36 s)
La grabación sale de grabar.py (la barra con datos de ejemplo encima de juego.png)."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAW, SALIDA = sys.argv[1], sys.argv[2]
import os
# la escena «del juego» que va detrás: en la pantalla virtual la dibuja la barra, así que cuando
# la barra está cerrada la grabación queda negra y se pone esta imagen en su lugar
JUEGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "juego.png")).convert("RGB").resize((1920, 1080))
ABRIR, CERRAR = 2.0, 22.51   # marcas de grabar.py: cuándo se abre y cuándo se cierra la barra
MUSICA = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def fuente(n, t): return ImageFont.truetype(F + n, t)
TINTA, GRIS, GRIS2 = (29, 29, 31), (110, 110, 115), (134, 134, 139)

def fondo_claro():
    y = np.linspace(0, 1, H)[:, None, None]
    a, b = np.array([248, 248, 250]), np.array([236, 236, 241])
    return Image.fromarray((a * (1 - y) + b * y).repeat(W, 1).astype(np.uint8))
CLARO = fondo_claro()
NEGRO = Image.new("RGB", (W, H), (0, 0, 0))

def texto(lineas, color, centro_y):
    """lineas: [(texto, fuente, espacio_después)] → capa RGBA centrada."""
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    lineas = [(t, f, e) if isinstance(f, tuple) else (t, (f, color), e) for t, f, e in lineas]
    alto = sum(f[0].getbbox(t)[3] + e for t, f, e in lineas); y = centro_y - alto // 2
    for t, f, e in lineas:
        f, c = f
        d.text((W // 2, y), t, font=f, fill=c, anchor="mt"); y += f.getbbox(t)[3] + e
    return capa

def aparecer(capa, t, dur=0.7, sube=28):
    """capa que aparece con fundido y subiendo un poco (t en segundos desde que empieza)."""
    k = min(1.0, max(0.0, t / dur)); k = 1 - (1 - k) ** 3
    if k <= 0: return None
    c = capa.copy(); a = c.getchannel("A").point(lambda v: int(v * k)); c.putalpha(a)
    return c, int((1 - k) * sube)

def leer(ini, dur):
    """cuadros de la grabación entre ini y ini+dur (a 30 fps)."""
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-i", RAW, "-t", str(dur), "-r", str(FPS),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = 0
    while True:
        b = p.stdout.read(1920 * 1080 * 3)
        if len(b) < 1920 * 1080 * 3: break
        img = Image.frombytes("RGB", (1920, 1080), b); t = ini + n / FPS; n += 1
        if t < ABRIR:
            img = JUEGO
        elif t > CERRAR:
            img = Image.blend(img, JUEGO, min(1.0, (t - CERRAR) / 0.35))
        yield img

def marco(tam, radio=44):
    m = Image.new("L", tam, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tam[0] - 1, tam[1] - 1), radio, fill=255)
    s = Image.new("RGBA", (tam[0] + 200, tam[1] + 200), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((100, 130, tam[0] + 100, tam[1] + 120), radio, fill=(20, 20, 40, 70))
    return m, s.filter(ImageFilter.GaussianBlur(36))

NOTA = texto([("Demostración con datos de ejemplo", fuente("Inter-Regular.otf", 26), 0)], GRIS2, 1830)

# ---------------- escenas: (duración, función que dibuja el cuadro i)
escenas = []
def escena(dur):
    def r(f): escenas.append((dur, f)); return f
    return r

def portada(dur, fondo, capas, i, salida=True):
    img = fondo.copy(); t = i / FPS
    for capa, retraso in capas:
        r = aparecer(capa, t - retraso)
        if r: img.paste(r[0], (0, r[1]), r[0])
    return img

T1 = texto([("Barra de juego", fuente("InterDisplay-SemiBold.otf", 118), 26),
            ("MoonOS  ×  Quantum Linux", fuente("Inter-Regular.otf", 40), 0)], (245, 245, 247), 900)
T1b = texto([("Para Linux. Gratis y libre.", fuente("Inter-Regular.otf", 34), 0)], (150, 150, 158), 1080)
escena(5.8)(lambda i: portada(5.8, NEGRO, [(T1, 0.15), (T1b, 1.6)], i))

def con_video(titulo, sub, ini, dur, recorte, zoom=(1.0, 1.06), caja=(960, 860), centro_y=1080):
    """titulo arriba y la grabación recortada en un marco redondeado, con acercamiento lento."""
    capas = [(texto([(titulo, fuente("InterDisplay-SemiBold.otf", 84), 22),
                     (sub, (fuente("Inter-Regular.otf", 38), GRIS), 0)], TINTA, 400), 0.15), (NOTA, 0.6)]
    x0, y0, x1, y1 = recorte; rw, rh = x1 - x0, y1 - y0
    esc = min(caja[0] / rw, caja[1] / rh); tam = (int(rw * esc), int(rh * esc))
    m, sombra = marco(tam); pos = ((W - tam[0]) // 2, centro_y - tam[1] // 2)
    cuadros = leer(ini, dur + 0.5); ultimo = [None]
    def f(i):
        img = CLARO.copy(); t = i / FPS
        for capa, retraso in capas:
            r = aparecer(capa, t - retraso)
            if r: img.paste(r[0], (0, r[1]), r[0])
        try: ultimo[0] = next(cuadros)
        except StopIteration: pass
        z = zoom[0] + (zoom[1] - zoom[0]) * (t / dur)
        cw, ch = rw / z, rh / z; cx, cy = x0 + rw / 2, y0 + rh / 2
        v = ultimo[0].crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize(tam, Image.LANCZOS)
        k = min(1, max(0, (t - 0.1) / 0.6)); k = 1 - (1 - k) ** 3; dy = int((1 - k) * 60)
        s = sombra.copy(); s.putalpha(s.getchannel("A").point(lambda a: int(a * k)))
        img.paste(s, (pos[0] - 100, pos[1] - 100 + dy), s)
        mk = m.point(lambda a: int(a * k)); img.paste(v, (pos[0], pos[1] + dy), mk)
        return img
    return f

# (los segundos salen de las marcas que imprime grabar.py)
for args in [
    ("Super + G", "y aparece encima de tu juego.", 1.7, 5.2, (60, 0, 1260, 620), (1.0, 1.05), (1000, 760), 1040),
    ("Todo a la vista", "Procesador, gráfica y memoria.", 9.2, 4.5, (90, 130, 670, 590), (1.0, 1.06), (940, 860), 1080),
    ("Los últimos 30 s", "guardados con un clic.", 8.6, 4.0, (690, 130, 1230, 520), (1.0, 1.05), (960, 860), 1060),
    ("Volumen por app", "Juego, Discord y música por separado.", 15.15, 5.1, (1270, 130, 1830, 470), (1.0, 1.05), (960, 860), 1040),
    ("Sin salir del juego", "Esc o Super + G para volver.", 20.8, 3.7, (0, 0, 1920, 1080), (1.0, 1.08), (1040, 760), 1020),
]:
    dur = args[3]; escena(dur)(con_video(*args))

T7 = texto([("Diseño", (fuente("Inter-Regular.otf", 36), GRIS), 10),
            ("Quantum Linux", fuente("InterDisplay-SemiBold.otf", 76), 70),
            ("Código", (fuente("Inter-Regular.otf", 36), GRIS), 10),
            ("MoonOS", fuente("InterDisplay-SemiBold.otf", 76), 0)], TINTA, 900)
escena(4.8)(lambda i: portada(4.8, CLARO, [(T7, 0.15)], i))
T8 = texto([("Barra de juego", fuente("InterDisplay-SemiBold.otf", 96), 30),
            ("Código libre · GPL-3.0", fuente("Inter-Regular.otf", 38), 18),
            ("moonoslinux.com", (fuente("Inter-Medium.otf", 40), (200, 190, 255)), 0)], (245, 245, 247), 940)
escena(5.7)(lambda i: portada(5.7, NEGRO, [(T8, 0.15)], i))

# ---------------- render con fundidos cruzados de 0,4 s entre escenas
cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if MUSICA: cmd += ["-i", MUSICA, "-shortest", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SALIDA]
out = subprocess.Popen(cmd, stdin=subprocess.PIPE)
CRUCE = int(0.4 * FPS); cola = []
for n, (dur, f) in enumerate(escenas):
    total = int(dur * FPS); nueva = []
    for i in range(total):
        img = f(i)
        if cola and i < CRUCE:
            img = Image.blend(cola[i], img, (i + 1) / (CRUCE + 1))
        if i >= total - CRUCE and n < len(escenas) - 1:
            nueva.append(img)       # se mezcla con el comienzo de la escena siguiente
        else:
            out.stdin.write(img.tobytes())
    cola = nueva
out.stdin.close(); out.wait()
print("listo", SALIDA, sum(d for d, _ in escenas) - CRUCE / FPS * (len(escenas) - 1), "s")
# Mezcla final con la voz (la música queda bajita debajo):
#   ffmpeg -i sin-voz.mp4 -i voz-barra.wav -filter_complex "[0:a]volume=0.22[m];[1:a]aresample=44100,
#     pan=stereo|c0=c0|c1=c0[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
#     -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k barra-de-juego-tiktok.mp4
