"""Video vertical (1080x1920) del rediseño de MoonOS (estilo macOS), con el mismo estilo limpio
del video de la barra de juego: fondo claro, letras grandes, la grabación en marcos redondeados
con sombra suave y fundidos cruzados.

Uso: python3 montar.py rediseno-4k.mp4 carpeta-sddm salida.mp4 [musica.wav]
  rediseno-4k.mp4 grabación real de la VM en 4K (workflow «Grabar el arranque», modo «rediseno»);
                 al lado tiene que estar tiempos-rediseno-4k.json (de ahí salen los segundos de cada toma)
  carpeta-sddm   cuadros s_0000.png… del inicio de sesión (sddm-clip.py: el tema real de SDDM
                 con datos de ejemplo, escribiendo la contraseña)
Las duraciones de ESCENAS van calzadas con la voz (voz-rediseno.wav, medida con ffmpeg silencedetect):
  0,0 cambió de cara · 2,7 pantalla de inicio · 10,5 barra y dock · 17,2 isla · 22,3 panel
  28,5 botones e íconos · 34,9 Hazlo tuyo · 39,5 gratis y hecho para jugar (fin ~46 s).
Cada escena dura lo que hay hasta la frase siguiente + 0,4 s (el fundido cruzado se come 0,4 s por corte)."""
import glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAW, SDDM, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3]
MUSICA = sys.argv[4] if len(sys.argv) > 4 else None
_ac = json.load(open(os.path.join(os.path.dirname(RAW), "tiempos-" + os.path.basename(RAW)[:-4] + ".json")))["acciones"]
def cuando(accion, n=0):
    """segundo de la grabación en que se hizo la acción (n = cuál, si se repite)."""
    return [a["t"] for a in _ac if a["accion"] == accion][n]
_ancho = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width",
                                      "-of", "csv=p=0", RAW]).decode().strip())
S = _ancho / 1920                     # las coordenadas van en 1920x1080; la grabación puede ser 4K
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
def fuente(n, t): return ImageFont.truetype(F + n, t)
TINTA, GRIS, GRIS2, LILA = (29, 29, 31), (110, 110, 115), (134, 134, 139), (200, 190, 255)
BLANCO = (245, 245, 247)

def degradado(a, b):
    y = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((np.array(a) * (1 - y) + np.array(b) * y).repeat(W, 1).astype(np.uint8))
CLARO = degradado((248, 248, 250), (236, 236, 241))
NEGRO = Image.new("RGB", (W, H), (0, 0, 0))

def texto(lineas, color, centro_y):
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    lineas = [(t, f, e) if isinstance(f, tuple) else (t, (f, color), e) for t, f, e in lineas]
    alto = sum(f[0].getbbox(t)[3] + e for t, f, e in lineas); y = centro_y - alto // 2
    for t, (f, c), e in lineas:
        d.text((W // 2, y), t, font=f, fill=c, anchor="mt"); y += f.getbbox(t)[3] + e
    return capa

def aparecer(capa, t, dur=0.7, sube=28):
    k = min(1.0, max(0.0, t / dur)); k = 1 - (1 - k) ** 3
    if k <= 0: return None
    c = capa.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * k)))
    return c, int((1 - k) * sube)

def leer(ini, dur):
    """cuadros de la grabación de la VM entre ini y ini+dur (a 30 fps)."""
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-i", RAW, "-t", str(dur), "-r", str(FPS),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    w, h = int(1920 * S), int(1080 * S)
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3:
        yield Image.frombytes("RGB", (w, h), b)

def leer_sddm(ini, dur):
    archivos = sorted(glob.glob(SDDM + "/s_*.png"))[int(ini * FPS):]
    for a in archivos[:int(dur * FPS) + 15]:
        yield Image.open(a).convert("RGB").resize((int(1920 * S), int(1080 * S)), Image.LANCZOS)

def marco(tam, radio=40):
    m = Image.new("L", tam, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tam[0] - 1, tam[1] - 1), radio, fill=255)
    s = Image.new("RGBA", (tam[0] + 200, tam[1] + 200), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((100, 130, tam[0] + 100, tam[1] + 120), radio, fill=(20, 20, 40, 70))
    return m, s.filter(ImageFilter.GaussianBlur(36))

def portada(fondo, capas):
    def f(i):
        img = fondo.copy(); t = i / FPS
        for capa, retraso in capas:
            r = aparecer(capa, t - retraso)
            if r: img.paste(r[0], (0, r[1]), r[0])
        return img
    return f

def con_video(titulo, sub, fuente_cuadros, dur, recorte, zoom=(1.0, 1.06), caja=(980, 900), centro_y=1080):
    capas = [(texto([(titulo, fuente("InterDisplay-SemiBold.otf", 84), 22),
                     (sub, (fuente("Inter-Regular.otf", 38), GRIS), 0)], TINTA, 400), 0.15)]
    x0, y0, x1, y1 = recorte; rw, rh = x1 - x0, y1 - y0
    esc = min(caja[0] / rw, caja[1] / rh); tam = (int(rw * esc), int(rh * esc))
    m, sombra = marco(tam); pos = ((W - tam[0]) // 2, centro_y - tam[1] // 2)
    cuadros = fuente_cuadros; ultimo = [None]
    def f(i):
        img = CLARO.copy(); t = i / FPS
        for capa, retraso in capas:
            r = aparecer(capa, t - retraso)
            if r: img.paste(r[0], (0, r[1]), r[0])
        try: ultimo[0] = next(cuadros)
        except StopIteration: pass
        z = zoom[0] + (zoom[1] - zoom[0]) * (t / dur)
        cw, ch = rw / z, rh / z; cx, cy = x0 + rw / 2, y0 + rh / 2
        v = ultimo[0].crop((int((cx - cw / 2) * S), int((cy - ch / 2) * S), int((cx + cw / 2) * S),
                            int((cy + ch / 2) * S))).resize(tam, Image.LANCZOS)
        k = min(1, max(0, (t - 0.1) / 0.6)); k = 1 - (1 - k) ** 3; dy = int((1 - k) * 60)
        s = sombra.copy(); s.putalpha(s.getchannel("A").point(lambda a: int(a * k)))
        img.paste(s, (pos[0] - 100, pos[1] - 100 + dy), s)
        img.paste(v, (pos[0], pos[1] + dy), m.point(lambda a: int(a * k)))
        return img
    return f

# ---------------- escenas (los segundos de la grabación salen de tiempos-rediseno.json)
ESCENAS = [
    (2.8, lambda d: portada(NEGRO, [(texto([("MoonOS", fuente("Inter-Regular.otf", 44), 26),
                                            ("cambió de cara", fuente("InterDisplay-SemiBold.otf", 112), 0)], BLANCO, 930), 0.15)])),
    (8.2, lambda d: con_video("Inicio de sesión", "Tu foto, tu contraseña y listo.", leer_sddm(0.3, d), d,
                              (360, 120, 1560, 1020), (1.0, 1.08))),
    (7.1, lambda d: con_video("Barra arriba, dock abajo", "Los íconos crecen al pasar el mouse.",
                              leer(cuando("@800,1044") - 2.2, d + 0.5), d, (0, 0, 1920, 1080), (1.0, 1.05), (1040, 800))),
    (5.5, lambda d: con_video("Isla dinámica", "Tu música y el volumen, a la vista.",
                              leer(cuando("audionext") - 0.6, d + 0.5), d, (790, 0, 1130, 120), (1.0, 1.03))),
    (6.5, lambda d: con_video("Tócala y se abre", "Música, volumen, Wi-Fi y accesos rápidos.",
                              leer(cuando("c@960,18") - 0.6, d + 0.5), d, (690, 0, 1230, 460), (1.0, 1.04))),
    (6.8, lambda d: con_video("Botones a la izquierda", "e íconos nuevos en todo el sistema.",
                              leer(cuando("meta_l-e") + 0.9, d + 0.5), d, (520, 170, 1400, 870), (1.0, 1.05))),
    (5.1, lambda d: con_video("¿No te convence?", "Lo quitas con un clic en «Hazlo tuyo».",
                              leer(cuando("c@300,248") + 0.3, d + 0.5), d, (200, 70, 1220, 740), (1.0, 1.04))),
    (7.4, lambda d: portada(NEGRO, [(texto([("MoonOS", fuente("InterDisplay-SemiBold.otf", 110), 30),
                                            ("Llega pronto como actualización.", fuente("Inter-Regular.otf", 38), 16),
                                            ("Gratis y hecho para jugar.", fuente("Inter-Regular.otf", 38), 40),
                                            ("moonoslinux.com", (fuente("Inter-Medium.otf", 42), LILA), 0)], BLANCO, 930), 0.15)])),
]

cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if MUSICA: cmd += ["-i", MUSICA, "-shortest", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SALIDA]
out = subprocess.Popen(cmd, stdin=subprocess.PIPE)
CRUCE = int(0.4 * FPS); cola = []
for n, (dur, hacer) in enumerate(ESCENAS):
    f = hacer(dur); total = int(dur * FPS); nueva = []
    for i in range(total):
        img = f(i)
        if cola and i < CRUCE:
            img = Image.blend(cola[i], img, (i + 1) / (CRUCE + 1))
        if i >= total - CRUCE and n < len(ESCENAS) - 1:
            nueva.append(img)
        else:
            out.stdin.write(img.tobytes())
    cola = nueva
out.stdin.close(); out.wait()
print("listo", SALIDA, round(sum(d for d, _ in ESCENAS) - CRUCE / FPS * (len(ESCENAS) - 1), 2), "s")
