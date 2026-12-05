"""Video vertical «MoonOS de cerca» (1080x1920, 30 fps, ~20 s): fondo blanco, notebook plateada y
tomas muy cercanas de cada parte del sistema, cortadas al ritmo de la música (el video sale sin
sonido; la canción se elige en TikTok).

Entradas:
  moonos/marketing/arranque-real/cerca-4k.mp4 y tiempos-cerca-4k.json (grabación, modo «cerca»)
  carpeta con la notebook renderizada (notebook-blanca-3d.py): frente.png, lado.png, giro_NN.png,
  esquinas.json
Uso: python3 montar-cerca.py <carpeta-notebook> <salida.mp4> [--musica musica.wav] [--desde s --hasta s]
     [--grabacion otra.mp4 --tiempos otros.json]
Requiere: ffmpeg, Pillow y numpy.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
NB, SALIDA = sys.argv[1], sys.argv[2]
OP = {sys.argv[i][2:]: sys.argv[i + 1] for i in range(3, len(sys.argv) - 1) if sys.argv[i].startswith('--')}
REC = OP.get('grabacion', os.path.join(AQUI, '..', 'arranque-real', 'cerca-4k.mp4'))
TIEMPOS = json.load(open(OP.get('tiempos', os.path.join(AQUI, '..', 'arranque-real', 'tiempos-cerca-4k.json'))))
W, H, FPS = 1080, 1920, 30
RW, RH = 3840, 2160                       # la grabación
S = RW / 1920                             # coordenadas de 1920x1080 → grabación
ESQ = json.load(open(os.path.join(NB, 'esquinas.json')))
F = '/usr/share/fonts/opentype/inter/'
BLANCO = (255, 255, 255)
TINTA = (24, 20, 48)


def fuente(n, t): return ImageFont.truetype(F + n, t)


def cuando(accion, n=0):
    ts = [a['t'] for a in TIEMPOS['acciones'] if a['accion'] == accion]
    return ts[n]


def suave(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def sale(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


# ------------------------------------------------------------------ grabación
_cache = {}


def cuadros(t0, dur, caja=None, ancho=None):
    """Cuadros de la grabación desde t0 (s) durante dur, a 30 fps. caja = (x, y, w, h) en 1920x1080."""
    clave = (round(t0, 3), round(dur, 3), caja, ancho)
    if clave in _cache: return _cache[clave]
    x, y, w, h = caja or (0, 0, 1920, 1080)
    cw, ch = int(w * S) // 2 * 2, int(h * S) // 2 * 2
    ow = ancho or cw; oh = int(round(ow * ch / cw / 2)) * 2
    vf = f'fps={FPS},crop={cw}:{ch}:{int(x * S)}:{int(y * S)},scale={ow}:{oh}:flags=lanczos'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t0):.3f}', '-i', REC, '-t', f'{dur + .2:.3f}',
                        '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    n = len(p) // (ow * oh * 3)
    lista = [Image.frombuffer('RGB', (ow, oh), p[i * ow * oh * 3:(i + 1) * ow * oh * 3]) for i in range(n)]
    _cache.clear(); _cache[clave] = lista
    return lista


def cuadro_en(lista, i):
    return lista[max(0, min(len(lista) - 1, i))]


# ------------------------------------------------------------------ notebook
_cuerpos = {}


def cuerpo(nombre):
    if nombre not in _cuerpos:
        _cuerpos[nombre] = Image.open(os.path.join(NB, nombre + '.png')).convert('RGBA')
    return _cuerpos[nombre]


def coefs(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return list(np.linalg.solve(np.array(A, float), np.array(B, float)))


def notebook(nombre, pantalla, zoom=1.0, cx=540, cy=960, fondo=BLANCO, borroso=0):
    """La notebook (render) con `pantalla` puesta en perspectiva. zoom/cx/cy: encuadre (cx, cy en el
    cuadro original de 1080x1920 que queda en el centro)."""
    cu = cuerpo(nombre); s = cu.width / W
    a = s / zoom
    capa = cu.transform((W, H), Image.AFFINE, (a, 0, (cx - 540 / zoom) * s, 0, a, (cy - 960 / zoom) * s), Image.BICUBIC)
    base = Image.new('RGBA', (W, H), fondo + (255,)); base.alpha_composite(capa); base = base.convert('RGB')
    esq = [((x - cx) * zoom + 540, (y - cy) * zoom + 960) for x, y in ESQ[nombre]]
    src = [(0, 0), (pantalla.width, 0), (pantalla.width, pantalla.height), (0, pantalla.height)]
    pw = pantalla.transform((W, H), Image.PERSPECTIVE, coefs(src, esq), Image.BICUBIC)
    m = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in esq], fill=255)
    base.paste(pw, (0, 0), m.resize((W, H), Image.LANCZOS))
    return base.filter(ImageFilter.GaussianBlur(borroso)) if borroso > .3 else base


def cerca(t0, d, t, desde, hasta, curva=None):
    """Toma cercana a pantalla completa: de la grabación (desde t0) recorta una ventana 9:16 que va
    de `desde` a `hasta` = (cx, cy, ancho) en coordenadas de 1920x1080."""
    x0 = min(desde[0] - desde[2] / 2, hasta[0] - hasta[2] / 2); x1 = max(desde[0] + desde[2] / 2, hasta[0] + hasta[2] / 2)
    hy = lambda v: v[2] * H / W / 2
    y0 = min(desde[1] - hy(desde), hasta[1] - hy(hasta)); y1 = max(desde[1] + hy(desde), hasta[1] + hy(hasta))
    x0, y0 = max(0, int(x0) - 2), max(0, int(y0) - 2); x1, y1 = min(1920, int(x1) + 2), min(1080, int(y1) + 2)
    ancho = min(int((x1 - x0) * S), int((x1 - x0) * W / min(desde[2], hasta[2]) * 1.3)) // 2 * 2
    lista = cuadros(t0, d + .1, caja=(x0, y0, x1 - x0, y1 - y0), ancho=ancho)
    k = lista[0].width / (x1 - x0)
    im = cuadro_en(lista, int(t * FPS))
    u = (curva or suave)(t / d)
    cx, cy, a = [p + (q - p) * u for p, q in zip(desde, hasta)]
    al = a * H / W
    caja = ((cx - a / 2 - x0) * k, (cy - al / 2 - y0) * k, (cx + a / 2 - x0) * k, (cy + al / 2 - y0) * k)
    return im.transform((W, H), Image.EXTENT, caja, Image.BICUBIC)


# ------------------------------------------------------------------ textos y logo
def luna(lado, color, sombra=None):
    """La luna creciente del logo de MoonOS."""
    k = 4; L = lado * k
    m = Image.new('L', (L, L), 0); d = ImageDraw.Draw(m)
    r = L * .36; cx, cy = L * .46, L * .5
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    d.ellipse((cx - r + L * .2, cy - r - L * .12, cx + r + L * .2, cy + r - L * .12), fill=0)
    m = m.resize((lado, lado), Image.LANCZOS)
    im = Image.new('RGBA', (lado, lado), color + (0,)); im.putalpha(m)
    return im


def marca(alto_letra, color_luna, color_texto, separa=1.0):
    """Logo: luna + «MoonOS». separa (0..1) abre el texto desde detrás de la luna."""
    f = fuente('InterDisplay-SemiBold.otf', alto_letra)
    txt = 'MoonOS'; tw = f.getbbox(txt)[2]
    lado = int(alto_letra * 1.55)
    ancho = lado + int(alto_letra * .25) + tw
    im = Image.new('RGBA', (ancho, lado), (0, 0, 0, 0))
    t = Image.new('RGBA', (tw + 10, lado), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((0, lado / 2), txt, font=f, fill=color_texto + (255,), anchor='lm')
    if separa < 1:
        a = t.getchannel('A').point(lambda v: int(v * suave(separa))); t.putalpha(a)
    off = int((1 - sale(separa)) * -tw * .35)
    im.alpha_composite(t, (lado + int(alto_letra * .25) + off, 0))
    im.alpha_composite(luna(lado, color_luna), (0, 0))
    return im


def etiqueta(texto):
    """Cartel blanco con texto negro, como los textos de TikTok (con emoji)."""
    f = fuente('Inter-SemiBold.otf', 46)
    emo = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    tw = f.getbbox(texto)[2]
    ojos = Image.new('RGBA', (140, 140)); ImageDraw.Draw(ojos).text((0, 0), '👀', font=emo, embedded_color=True)
    ojos = ojos.crop(ojos.getbbox()).resize((52, 52), Image.LANCZOS)
    m = 24                                 # margen para la sombra
    cw, chh = tw + 40 + 62, 76
    im = Image.new('RGBA', (cw + 2 * m, chh + 2 * m), (0, 0, 0, 0))
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((m, m + 4, m + cw, m + chh + 4), 12, fill=(30, 20, 60, 70))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rounded_rectangle((m, m, m + cw - 1, m + chh - 1), 12, fill=(255, 255, 255, 255), outline=(225, 222, 235, 255), width=2)
    ImageDraw.Draw(im).text((m + 20, m + 38), texto, font=f, fill=(0, 0, 0), anchor='lm')
    im.alpha_composite(ojos, (m + tw + 30, m + 12))
    return im


ETIQUETA = etiqueta('MoonOS de cerca')

# Encuadres (cx, cy, ancho) en 1920x1080 medidos sobre la grabación
MUSICA_C = (960, 540, 1150)      # la ventana de Música entera
LISTA_C = (480, 420, 420)        # la lista de canciones
LETRA_C = (600, 560, 600)        # la letra en grande


def con_etiqueta(im, alfa=1.0):
    im = im.convert('RGBA'); e = ETIQUETA.copy()
    if alfa < 1: e.putalpha(e.getchannel('A').point(lambda v: int(v * alfa)))
    im.alpha_composite(e, ((W - e.width) // 2, 300))
    return im.convert('RGB')


def degradado(arriba, abajo):
    g = np.linspace(0, 1, H)[:, None, None]
    a = np.array(arriba, float)[None, None]; b = np.array(abajo, float)[None, None]
    return Image.fromarray(np.repeat((a + (b - a) * g).astype(np.uint8), W, axis=1))


FONDO_FINAL = degradado((10, 8, 26), (58, 30, 120))
_brillo = Image.new('L', (W, H)); ImageDraw.Draw(_brillo).ellipse((-200, 1150, W + 200, 2500), fill=150)
FONDO_FINAL = Image.composite(Image.new('RGB', (W, H), (120, 80, 230)), FONDO_FINAL, _brillo.filter(ImageFilter.GaussianBlur(160)))
_r = np.random.default_rng(7)
ESTRELLAS = [(_r.uniform(60, W - 60), _r.uniform(200, 1450), i) for i in range(26)]


# ------------------------------------------------------------------ las tomas
# Cortes al ritmo del video de referencia (segundos del video final).
CORTES = [0.0, 0.25, 2.80, 3.35, 3.96, 5.00, 6.00, 8.36, 8.93, 9.48, 10.20, 10.64, 11.11, 12.26, 13.37, 15.25, 15.75,
          17.00, 18.45, 20.0]

LOCK = cuando('meta_l-l')
CLIMA_MAX = cuando('meta_l-pgup', 0)                 # Clima a pantalla completa
IZQ = cuando('meta_l-left')                           # Música a la mitad izquierda
MUSICA_PLAY = IZQ - 4.0                               # play (la ventana todavía en el centro)
DOS = cuando('meta_l-right') + 1.0                    # Música y explorador lado a lado
LETRA_MAX = cuando('meta_l-pgup', 1)                  # la letra a pantalla completa
ACERCA_FIN = cuando('alt-f4', 4)
ESCRITORIO = ACERCA_FIN + 1.5                         # escritorio limpio (al final de la grabación)


def toma_inicio(t, d):
    """Un instante de la notebook de frente (como el final del video, para que se repita en bucle)."""
    pant = cuadro_en(cuadros(ESCRITORIO, .4, ancho=1920), int(t * FPS))
    return con_etiqueta(notebook('frente', pant, zoom=1.0))


def toma_logo(t, d):
    """Destello gris, el logo aparece en blanco; al final entra la notebook y el logo se va a la izquierda."""
    base = Image.new('RGB', (W, H), BLANCO)
    lg = marca(120, (40, 30, 110), TINTA)
    u_in = suave((t - .1) / .6)
    entra = suave((t - 1.75) / .8)                       # la notebook entra desde la derecha
    if entra > 0:
        pant = cuadro_en(cuadros(ESCRITORIO, 1.2, ancho=1920), int(t * FPS) % 30)
        base = notebook('frente', pant, zoom=.82 + .18 * entra, cx=540 - (1 - entra) * 1100)
    capa = base.convert('RGBA')
    l2 = lg.copy(); l2.putalpha(l2.getchannel('A').point(lambda v: int(v * u_in * (1 - entra))))
    if u_in < 1: l2 = l2.filter(ImageFilter.GaussianBlur((1 - u_in) * 14))
    capa.alpha_composite(l2, (int((W - lg.width) / 2 - entra * 900), int(H / 2 - lg.height / 2)))
    gris = 1 - suave(t / .2)                             # destello gris al empezar
    if gris > 0:
        capa = Image.blend(capa, Image.new('RGBA', (W, H), (110, 110, 112, 255)), .55 * gris)
    return con_etiqueta(capa)


def toma_reloj(t, d):
    """El reloj de la pantalla de bloqueo, muy de cerca (arriba) con el anillo de luz abajo."""
    return cerca(LOCK + 3.0, d, t, (960, 430, 500), (960, 400, 420))


def toma_abajo(t, d):
    """Muy cerca de la notebook: la parte de abajo de la pantalla (dock) y el teclado."""
    pant = cuadro_en(cuadros(ESCRITORIO + 2.0, d + .1, ancho=1920), int(t * FPS))
    u = t / d
    return notebook('abajo', pant, zoom=1.12 + .06 * u, cx=540 + 40 - 80 * u)


def toma_giro(t, d):
    """La notebook gira de 3/4 a de frente, con la pantalla de bloqueo."""
    lista = cuadros(LOCK + 3.0, d + .1, ancho=1920)
    k = min(23, int(t / d * 24))
    return notebook(f'giro_{k:02d}', cuadro_en(lista, int(t * FPS)), zoom=1.05)


def toma_fondo(t, d):
    """De frente: la pantalla se aclara de borrosa a nítida con el escritorio."""
    lista = cuadros(ESCRITORIO + 1.5, d + .1, ancho=1920)
    pant = cuadro_en(lista, int(t * FPS))
    b = 1 - sale(t / .6)
    if b > 0:
        pant = Image.blend(pant.filter(ImageFilter.GaussianBlur(30 * b)), Image.new('RGB', pant.size, (8, 8, 20)), .6 * b)
    return notebook('frente', pant, zoom=1.05 + .05 * t / d)


def toma_clima(t, d):
    """Clima a pantalla completa en la notebook, acercándose despacio."""
    lista = cuadros(CLIMA_MAX + 2.0, d + .1, ancho=1920)
    u = suave(t / d)
    return notebook('frente', cuadro_en(lista, int(t * FPS)), zoom=1.12 + .3 * u, cy=960 - 50 * u)


def toma_dos_izq(t, d):
    """De cerca y en ángulo: Música y el explorador lado a lado."""
    pant = cuadro_en(cuadros(DOS, d + .1, ancho=1920), int(t * FPS))
    return notebook('cerca_izq', pant, zoom=1.0 + .08 * t / d)


def toma_dos_der(t, d):
    pant = cuadro_en(cuadros(DOS + .6, d + .1, ancho=1920), int(t * FPS))
    return notebook('cerca_der', pant, zoom=1.08 - .08 * t / d)


def toma_lado(t, d):
    """La notebook de costado, chica, crece con las dos ventanas en la pantalla."""
    lista = cuadros(DOS + 1.2, d + .1, ancho=1920)
    u = sale(t / d)
    return notebook('lado', cuadro_en(lista, int(t * FPS)), zoom=.62 + .6 * u, cx=560 - 60 * (1 - u), cy=930)


def toma_reproductor(t, d):
    """El reproductor flotando sobre el fondo (la ventana entera, con fondo alrededor)."""
    return cerca(MUSICA_PLAY + 1.0, d, t, MUSICA_C[:2] + (MUSICA_C[2],), MUSICA_C[:2] + (MUSICA_C[2] * .9,))


def toma_lista(t, d):
    """La lista de canciones, de cerca."""
    return cerca(MUSICA_PLAY + 1.6, d, t, LISTA_C, (LISTA_C[0], LISTA_C[1] + 20, LISTA_C[2] * .92))


def toma_letra_nb(t, d):
    """La notebook de frente con la letra a pantalla completa, acercándose."""
    lista = cuadros(LETRA_MAX + 1.5, d + .1, ancho=1920)
    u = suave(t / d)
    return notebook('frente', cuadro_en(lista, int(t * FPS)), zoom=1.0 + .62 * u, cy=960 - 68 * u)


def toma_letra_grande(t, d):
    return cerca(LETRA_MAX + 3.0, d, t, LETRA_C, (LETRA_C[0], LETRA_C[1] + 15, LETRA_C[2] * .93), curva=lambda u: u)


def toma_acerca(t, d):
    """«Acerca de MoonOS»: empieza en el logo y se aleja para ver los datos del PC."""
    return cerca(ACERCA_FIN - 4.5, d, t, (960, 400, 420), (960, 540, 600), curva=sale)


def toma_blanco(t, d, previo):
    return Image.blend(previo, Image.new('RGB', (W, H), BLANCO), suave(t / d))


def toma_texto(t, d):
    base = degradado((255, 255, 255), (226, 222, 255))
    capa = base.convert('RGBA'); dr = ImageDraw.Draw(capa)
    f = fuente('InterDisplay-SemiBold.otf', 70)
    lineas = [['Un', 'Linux', 'para', 'jugar,'], ['ahora', 'más', 'elegante.']]
    n = 0; total = sum(len(l) for l in lineas)
    for li, pal in enumerate(lineas):
        anchos = [f.getbbox(p + ' ')[2] for p in pal]; x = (W - sum(anchos)) / 2
        for p, a in zip(pal, anchos):
            v = suave((t - n * (d * .7 / total)) / .18)
            if v > 0:
                dr.text((x, 880 + li * 96 + (1 - v) * 14), p, font=f, fill=TINTA + (int(255 * v),))
            x += a; n += 1
    return capa.convert('RGB')


def toma_luna(t, d):
    """La luna llega grande, se achica y queda como el logo; brillan estrellas."""
    capa = FONDO_FINAL.copy().convert('RGBA')
    dr = ImageDraw.Draw(capa)
    for x, y, i in ESTRELLAS:
        b = .5 + .5 * math.sin(t * 5 + i)
        r = 2 + (i % 3)
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(120 * b * suave(t / .6))))
    u = sale(t / (d * .75))
    lado = int(2400 * (1 - u) + 260 * u)
    l = luna(lado, (236, 232, 255)).rotate(-40 * (1 - u), resample=Image.BICUBIC)
    capa.alpha_composite(l, (int(W / 2 - lado / 2), int(H / 2 - lado / 2)))
    return capa.convert('RGB')


def toma_final(t, d):
    capa = FONDO_FINAL.copy().convert('RGBA')
    dr = ImageDraw.Draw(capa)
    for x, y, i in ESTRELLAS:
        b = .5 + .5 * math.sin((t + 1.45) * 5 + i)
        r = 2 + (i % 3)
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(120 * b)))
    sep = sale(t / .7)
    lg = marca(120, (236, 232, 255), (255, 255, 255), separa=sep)
    lado = lg.height
    x0 = W / 2 - lado / 2 + (W / 2 - lg.width / 2 - (W / 2 - lado / 2)) * sep
    capa.alpha_composite(lg, (int(x0), int(H / 2 - lado / 2)))
    w = suave((t - .7) / .5)
    if w > 0:
        f = fuente('Inter-Medium.otf', 40)
        ImageDraw.Draw(capa).text((W / 2, H / 2 + 150), 'moonoslinux.com', font=f, fill=(220, 214, 255, int(230 * w)), anchor='mm')
    return capa.convert('RGB')


TOMAS = [toma_inicio, toma_logo, toma_reloj, toma_abajo, toma_giro, toma_fondo, toma_clima, toma_dos_izq, toma_dos_der,
         toma_lado, toma_reproductor, toma_lista, toma_letra_nb, toma_letra_grande, toma_acerca, 'blanco', toma_texto,
         toma_luna, toma_final]
assert len(TOMAS) == len(CORTES) - 1

desde, hasta = float(OP.get('desde', 0)), float(OP.get('hasta', CORTES[-1]))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-'] + (['-i', OP['musica'], '-c:a', 'aac', '-b:a', '192k', '-shortest'] if 'musica' in OP else [])
                       + ['-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', SALIDA],
                       stdin=subprocess.PIPE)
previo = None
for k, toma in enumerate(TOMAS):
    a, b = CORTES[k], CORTES[k + 1]
    if b <= desde or a >= hasta: continue
    d = b - a
    ultimo = None
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        t = i / FPS - a
        if not (desde <= i / FPS < hasta): continue
        im = toma_blanco(t, d, previo) if toma == 'blanco' else toma(t, d)
        enc.stdin.write(im.convert('RGB').tobytes()); ultimo = im
    previo = ultimo
    print(f'{a:5.2f}–{b:5.2f} {toma if isinstance(toma, str) else toma.__name__}', flush=True)
enc.stdin.close(); enc.wait()
print('listo:', SALIDA)
