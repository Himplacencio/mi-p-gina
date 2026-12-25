# Video de la app de MoonOS para Android: junta las tomas 3D con las letras, los acercamientos, las transiciones y la nieve.
#   python montar.py --d3 <tomas 3D> --pan <pantallas> --sal <tramo.mkv o hoja.jpg> --cuadros 0:600 | --t 1.2,3.4,… [--ancho 1080] [--fps 60]
import sys, os, math, functools
import numpy as np, cv2, skia, uharfbuzz as hb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ritmo import T, DUR, rejilla, lim, suave, sale, entra, mez, resorte, claves
A = sys.argv[1:]; op = {A[i][2:]: A[i + 1] for i in range(0, len(A) - 1, 2)}
D3, PAN = op.get('d3', ''), op.get('pan', ''); W = int(op.get('ancho', 1080)); H = W * 16 // 9; E = W / 1080; cv2.setNumThreads(1)
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '../../../..'); BLANCO = (253, 253, 253)
CPS = rejilla(op.get('fps', 60))                                            # con cuántos cuadros por segundo están los cuadros 3D y las pantallas
b = lambda n: n * T                                                         # el golpe n, en segundos


# ---------- letras: se arman con HarfBuzz para que cada par de letras quede a su distancia ----------
class Letra:
    def __init__(s, f): s.tf = skia.Typeface.MakeFromFile(f); s.hb = hb.Font(hb.Face(open(f, 'rb').read())); s.u = s.hb.face.upem; s.f = skia.Font(s.tf, s.u); s.f.setHinting(skia.FontHinting.kNone); s.m = {}
    def arma(s, x, tam, junta=-.022):
        """Devuelve (figuras de cada letra ya en su lugar, ancho)."""
        k = (x, tam, junta)
        if k not in s.m:
            q = hb.Buffer(); q.add_str(x); q.guess_segment_properties(); hb.shape(s.hb, q, {'kern': True, 'liga': False}); X = 0; L = []; e = tam / s.u
            for i, p in zip(q.glyph_infos, q.glyph_positions): r = skia.Path(); m = skia.Matrix(); m.setScale(e, e); m.postTranslate((X + p.x_offset) * e, 0); s.f.getPath(i.codepoint).transform(m, r); L.append(r); X += p.x_advance + junta * s.u
            s.m[k] = (L, (X - junta * s.u) * e)
        return s.m[k]
INTER = {k: Letra(os.path.join(RAIZ, 'android/assets/letra/inter-%s.otf' % k)) for k in ('regular', 'medium', 'semibold', 'bold')}


def tinta(c, a=1.): return skia.Paint(Color4f=skia.Color4f(c[0] / 255, c[1] / 255, c[2] / 255, a), AntiAlias=True)
def pon(cv, x, px, py, tam, color=(10, 10, 11), a=1., peso='medium', lado=.5, pintura=None, junta=-.022):
    """Escribe x con la base en py; lado: 0 desde px, .5 centrado, 1 hasta px."""
    if a <= 0: return 0
    L, w = INTER[peso].arma(x, tam, junta); cv.save(); cv.translate(px - w * lado, py); p = pintura or tinta(color, a)
    for r in L: cv.drawPath(r, p)
    cv.restore(); return w
def lienzo(fondo=None):
    """Una hoja de 1080 x 1920 (se achica sola si el video es más chico). fondo: un color o una imagen."""
    im = np.zeros((H, W, 4), np.uint8)
    if fondo is not None:
        if isinstance(fondo, tuple): im[..., :3] = fondo
        else: im[..., :3] = fondo
        im[..., 3] = 255
    su = skia.Surface(im); cv = su.getCanvas(); cv.scale(E, E); return im, cv, su
def promedio(f, t, n=10, abre=.014, cortes=()):
    """La estela del movimiento: promedia varios instantes, sin pasarse de un corte (si no, el cuadro sale mezclado)."""
    s = 0; abre *= 60 / CPS; a = max([x for x in cortes if x <= t + 1e-4], default=-9); z = min([x for x in cortes if x > t + 1e-4], default=99)
    for i in range(n): s = s + f(min(z - 1e-3, max(a, t + abre * ((i + .5) / n - .5)))).astype(np.float32)
    return s / n


# ---------- imágenes ----------
@functools.lru_cache(12)
def lee(f):
    i = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if i is None: raise SystemExit('Falta ' + f)
    return cv2.cvtColor(i, cv2.COLOR_BGRA2RGBA if i.shape[2] == 4 else cv2.COLOR_BGR2RGB)
def d3(toma, t):
    f = os.path.join(D3, toma, '%05d.png' % round(t * CPS))
    if not os.path.exists(f) and op.get('cerca'):
        v = sorted(os.listdir(os.path.join(D3, toma))); v = [x for x in v if x.endswith('.png')]; f = os.path.join(D3, toma, min(v, key=lambda x: abs(int(x[:5]) - t * CPS)))
    i = lee(f); return cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA) if i.shape[1] != W else i
def sobre(capa, fondo, a=1.):
    k = capa[..., 3:].astype(np.float32) * (a / 255); return capa[..., :3] * k + np.asarray(fondo, np.float32) * (1 - k)
@functools.lru_cache(4)
def cielo(n): return cv2.resize(lee(os.path.join(PAN, 'cielo', '%05d.jpg' % n)), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def el_cielo(t): n = len(os.listdir(os.path.join(PAN, 'cielo'))); x = max(0, min(n - 1.01, round((t - 5.2) * n / 2.7, 3))); i = int(x); return cielo(i + 1) * (1 - x + i) + cielo(i + 2) * (x - i)
def clip(n, s): d = os.path.join(PAN, n); return lee(os.path.join(d, '%05d.jpg' % max(1, min(len(os.listdir(d)), 1 + round(s * CPS)))))


# ---------- efectos ----------
def zoom_borroso(im, f, cx=.5, cy=.5, n=14):
    """Estela que sale de un punto, como cuando la cámara se tira hacia adelante. f: cuánto crece la imagen durante la estela."""
    if f < .004: return im
    s = 0; x, y = cx * W, cy * H
    for i in range(n): k = 1 + f * i / (n - 1); s = s + cv2.warpAffine(im, np.float32([[k, 0, x * (1 - k)], [0, k, y * (1 - k)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return s / n
def bomba(im, k):
    """Curva la imagen como un lente (k > 0 la infla, k < 0 la hunde) sin mostrar los bordes."""
    if abs(k) < .002: return im
    y, x = _malla(); r = x * x + y * y; q = (1 - k * r) / (1 - k * (1 + (H / W) ** 2)) if k > 0 else (1 - k * r) / (1 - k * (1 + (H / W) ** 2)); return cv2.remap(im.astype(np.float32), (x * q + 1) * W / 2 - .5, y * q * W / 2 + H / 2 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def mira(im, cx, cy, ancho, y0=0., esc=1.6, gira=(0, 0, 0)):
    """Un celular de frente visto de cerca, con una captura en la pantalla. (cx, cy): el punto de la app (1080 x 2400) que queda al centro; ancho: cuántos puntos caben a lo ancho;
    y0 y esc: desde dónde y a qué tamaño se grabó la captura; gira: grados en x, y, z."""
    y, x = _malla(); a, b_, g = [math.radians(v) for v in gira]; ca, sa, cb, sb, cg, sg = math.cos(a), math.sin(a), math.cos(b_), math.sin(b_), math.cos(g), math.sin(g)
    M = np.array([[cg, -sg, 0], [sg, cg, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); U, V, N = M[:, 0], M[:, 1], M[:, 2]; f = 3.8; t = N[2] * f / (N[0] * x + N[1] * y + N[2] * f); X, Y, Z = x * t, y * t, (t - 1) * f
    k = ancho / 2; u, v = cx + (X * U[0] + Y * U[1] + Z * U[2]) * k, cy + (X * V[0] + Y * V[1] + Z * V[2]) * k; pp = ancho / W * t
    R = 146; qx, qy = np.abs(u - 540) - 540 + R, np.abs(v - 1200) - 1200 + R; fuera = (np.maximum(qx, 0) ** 2.5 + np.maximum(qy, 0) ** 2.5) ** .4 + np.minimum(np.maximum(qx, qy), 0) - R      # distancia al borde de la pantalla
    fa = ancho * esc / W; q = im if fa <= 1.6 else cv2.resize(im, None, fx=1.25 / fa, fy=1.25 / fa, interpolation=cv2.INTER_AREA); eu, ev = q.shape[1] / 1080, esc * q.shape[0] / im.shape[0]
    pan = cv2.remap(q, (u * eu - .5).astype(np.float32), ((v - y0) * ev - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); al = lambda d: np.clip(.5 - (fuera - d) / pp, 0, 1)[..., None]
    if fuera.max() > -2:                                                    # se ve el borde: vidrio negro, metal y, detrás, la luz que deja la pantalla
        am = cv2.resize(cv2.resize(im, (5, 9), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); fo = am * (.20 + .42 * np.exp(-np.maximum(fuera - 37, 0) / 260))[..., None]; m = np.clip((fuera - 23) / 14, 0, 1); luz = (.30 + .70 * np.sin(math.pi * np.clip(m * .9 + .08, 0, 1)) ** 1.5) * (.72 + .28 * np.sin(u / 170 + v / 310)); metal = np.array([206, 198, 226], np.float32) * luz[..., None]
        fo = metal * al(37) + fo * (1 - al(37)); vi = 9 + 26 * np.exp(-((fuera - 21) / 2.2) ** 2)[..., None]; fo = vi * al(23) + fo * (1 - al(23)); pan = pan * al(0) + fo * (1 - al(0))
    return np.clip(pan, 0, 255)
@functools.lru_cache(1)
def _malla(): y, x = np.mgrid[0:H, 0:W].astype(np.float32); return (y + .5 - H / 2) / (W / 2), (x + .5 - W / 2) / (W / 2)


# =====================================================================================================================
LOGO = None
def luna(cv, x, y, r, color, a=1.):
    """La luna de MoonOS, sola."""
    global LOGO
    if LOGO is None:
        R, cx, cy, q = 1., .44, -.30, .80; p = skia.Path(); p.addCircle(0, 0, R); o = skia.Path(); o.addCircle(cx, cy, q); LOGO = skia.Op(p, o, skia.PathOp.kDifference_PathOp)
    cv.save(); cv.translate(x, y); cv.scale(r, r); cv.drawPath(LOGO, tinta(color, a)); cv.restore()


FRASE, F0, RENGLON = ('Olvida cómo se veía', 'tu celular.'), 102, 128
def intro(t):
    """0 a 3,87: el logo, palabra por palabra, y la frase que crece desde la O hasta que la O es una lente."""
    def dib(t):
        im, cv, su = lienzo(BLANCO)
        if t < b(1): luna(cv, 540, 960, 66 * (1 + .05 * t / b(1)), (0, 0, 0))
        for x, a, z in (('Te presentamos', b(1), b(1.75)), ('MoonOS', b(1.75), b(2.75)), ('para', b(2.75), b(3.25)), ('Android', b(3.25), b(4.25))):
            if a <= t < z: k = 114 * (1 + .035 * (t - a) / (z - a)); pon(cv, x, 540, 960 + k * .36, k)
        if t >= b(4.25):
            L, w = INTER['medium'].arma(FRASE[0], F0); L2, w2 = INTER['medium'].arma(FRASE[1], F0); o = L[0].getBounds(); ox, oy = o.centerX(), o.centerY(); x0 = (1080 - w) / 2 + o.left(); e = claves(t, [(b(4.25), .97), (2.45, 1.0), (2.62, 1.03), (2.88, 1.20), (3.12, 1.62), (3.24, 2.10), (3.36, 3.3), (3.48, 5.84), (3.60, 7.66), (3.74, 8.39), (3.88, 9.0)])
            u = suave(3.12, 3.60, t); px = mez(x0 + o.width() / 2 * e, 540, u) if t > 2.45 else (1080 - w * e) / 2 + ox * e; py = mez(960 - RENGLON / 2, 930, u); g = claves(t, [(3.22, 0), (3.36, 4), (3.48, 22), (3.60, 64), (3.72, 134), (3.88, 290)])
            cv.save(); cv.translate(px, py); cv.rotate(g); cv.scale(e, e); cv.translate(-ox, -oy)
            if t > 3.62: v = claves(t, [(3.62, 253), (3.70, 170), (3.80, 60), (3.87, 20)]); h = o.height(); cv.drawOval(skia.Rect.MakeLTRB(o.left() + h * .13, o.top() + h * .12, o.right() - h * .13, o.bottom() - h * .12), tinta((v, v, v + 2)))
            for i, r in enumerate(L):
                if i == 0 or t < 3.80: cv.drawPath(r, tinta((8, 8, 9)))
            cv.translate((w - w2) / 2, RENGLON)
            for r in L2 if t < 3.80 else (): cv.drawPath(r, tinta((8, 8, 9)))
            cv.restore()
        return im[..., :3]
    return promedio(dib, t, 16, .020) if t > 2.6 else dib(t).astype(np.float32)


def persiana(im, t, t0, t1):
    """Dos franjas de luz que cruzan de izquierda a derecha."""
    x = np.arange(W, dtype=np.float32) / W; u = (t - t0) / (t1 - t0); m = 0
    for d, an in ((0, .16), (-.34, .09)): c = -.25 + 1.75 * u + d; m = np.maximum(m, np.clip(1.25 - np.abs(x - c) / an, 0, 1) if True else 0)
    m = (m * m * (3 - 2 * m))[None, :, None]; return im * (1 - m) + 253 * m


def lente(t): return sobre(d3('lente', t), BLANCO)
def esquina(t):
    im = sobre(d3('esquina', t), BLANCO); return persiana(im, t, 5.03, 5.24) if t > 5.03 else im
def atras(t):
    im = sobre(d3('atras', t), BLANCO)
    if t < 5.24: im = persiana(im, t, 5.03, 5.24)
    return zoom_borroso(im, claves(t, [(5.58, 0), (5.70, .18), (5.80, .75), (5.84, .9)]), .5, .5, 18)
def dia(t):
    ci = el_cielo(t); f = claves(t, [(5.82, .8), (5.92, .30), (6.02, .06), (6.10, 0)]); ci = zoom_borroso(ci, f * 1.2, .5, .5, 16); im = zoom_borroso(sobre(d3('dia', t), ci), f, .5, .5, 16); u = suave(7.52, 7.70, t)
    return im * (1 - u) + 253 * u if u else im


def ronda(t):
    im = dia(t) if t < b(16) else np.full((H, W, 3), 253, np.float32); return sobre(d3('ronda', t), im, suave(7.52, 7.66, t))
def abanico(t):
    v = claves(t, [(13.10, 253), (13.30, 244), (13.45, 214), (13.62, 170), (13.85, 126), (14.05, 74), (14.26, 40), (14.44, 14), (14.52, 10)]); return sobre(d3('abanico', t), (v, v, v + 1.5 * (v < 200)))


def destellos(t):
    """14,52 a 15,48: tres golpes de luz con la luna."""
    s = [x for x in (30, 30.25, 30.5, 31, 31.5) if b(x) <= t + 1e-6][-1]; i = (30, 30.25, 30.5, 31, 31.5).index(s); claro = i % 2 == 0; im, cv, su = lienzo(BLANCO if claro else (9, 9, 12))
    if i < 4: luna(cv, 540, 960, (60, 76, 96, 124)[i] * (1 + .10 * (t - b(s))), (0, 0, 0) if claro else (253, 253, 253))
    return im[..., :3].astype(np.float32)


def escalera(t):
    """15,48 a 16,69: «Un diseño totalmente nuevo», cada palabra sube a su escalón."""
    def dib(t):
        im, cv, su = lienzo(BLANCO); k = 1 + .05 * suave(15.5, 16.3, t) + .16 * entra(16.28, 16.72, t, 2); cv.translate(540, 960); cv.scale(k, k); cv.translate(-540, -960)
        for x, px, py, a in (('Un', 104, 780, 32), ('diseño', 214, 908, 32.5), ('totalmente', 324, 1036, 33), ('nuevo', 604, 1164, 33.75)):
            s = t - b(a)
            if s > 0: d = 250 * (1 - sale(0, .62, s, 3.4)); pon(cv, x, px, py + d, 112, (10, 10, 11), suave(0, .05, s), lado=0)
        return im[..., :3]
    return promedio(dib, t, 8, .014)


def color(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def resplandor(t):
    """El borde de luz que recorre la pantalla: rosado, violeta y azul."""
    h, w = 240, 135; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x, y = (x + .5) / w * 1080, (y + .5) / h * 1920; s = t - b(35); dx, dy = np.minimum(x, 1080 - x), np.minimum(y, 1920 - y); d = dx * dy / np.hypot(dx, dy) * 1.25; an = np.arctan2(y - 960, (x - 540) * 1.6); lejos = np.clip(np.hypot((x - 540) / 540, (y - 960) / 960) * 1.5 - .25, 0, 1); lejos = lejos * lejos * (3 - 2 * lejos)
    q = np.sin(an * 2 + s * 9) * .5 * lejos + .5; r = np.sin(an * 3 - s * 7 + 1.3) * .5 * lejos + .5; c = color('#ff6fc8') * q[..., None] + color('#7d5cff') * (1 - q)[..., None]; c = c * (1 - .55 * r[..., None]) + color('#4d8dff') * .55 * r[..., None]
    prende = suave(-.01, .12, s); ola = 70 + (60 * np.sin(an * 3 + s * 11) + 34 * np.sin(an * 5 - s * 13)) * lejos; g = np.exp(-np.maximum(0, d - ola * .4) / (60 + 330 * suave(.02, .22, s))); lleno = suave(.08, .26, s); f = mez(color('#8a2fb8'), color('#3a2f9e'), suave(.16, .40, s)); im = c * (g * prende)[..., None] * 1.05
    for k, (cx, cy, co) in enumerate(((1000, 160, '#e04cff'), (180, 60, '#4a63ff'), (60, 1800, '#b14dff'), (1020, 1700, '#ff5fb4'))): m = np.exp(-(((x - cx - 260 * math.sin(s * 8 + k)) / 420) ** 2 + ((y - cy - 200 * math.cos(s * 7 + 2 * k)) / 460) ** 2)); im = im + color(co) * (m * prende * (1 - .5 * lleno))[..., None]
    im = im * (1 - .45 * lleno) + f * lleno * .75; bo = np.exp(-d / 26)[..., None]; im = im + color('#ffd9f4') * bo * .85 * prende
    return cv2.resize(np.clip(im, 0, 255).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)


def icono(cv, x, y, l, a=1.):
    """El ícono de la app: la luna sobre la noche."""
    p = skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear([(x, y), (x, y + l)], [skia.Color(58, 44, 128), skia.Color(17, 13, 44)])); r = skia.Rect.MakeXYWH(x, y, l, l); cv.drawRRect(skia.RRect.MakeRectXY(r, l * .25, l * .25), p); luna(cv, x + l * .5, y + l * .51, l * .27, (238, 232, 255), a)
def marca(t):
    """16,69 a 17,42: «MoonOS» sube desde su línea y al golpe la pantalla se enciende."""
    if t >= b(35.9): v = 150; return np.full((H, W, 3), v, np.float32)
    def dib(t):
        n = t >= b(35); im, cv, su = lienzo(np.clip(resplandor(t), 0, 255).astype(np.uint8) if n else BLANCO); s = t - b(34.5); k = 1 + .10 * (t - b(35)) if n else 1; cv.translate(540, 960); cv.scale(k, k); Z = 146; L, w = INTER['medium'].arma('MoonOS', Z); u = sale(0, .12, t - b(35), 3) if n else 0; e = resorte(t - b(35), 26, .6) if n else 0
        ti = w + 36 + Z; x0 = mez(-w / 2, -ti / 2, u); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(-540, -160, 1080, 216), True); pon(cv, 'MoonOS', x0, 52 + 186 * (1 - sale(0, .20, s, 3.4)), Z, (255, 255, 255) if n else (10, 10, 11), lado=0); cv.restore()
        if n: l = Z * e; icono(cv, x0 + w + 36 + Z / 2 - l / 2, -l / 2 + 1, l)
        return im[..., :3]
    return promedio(dib, t, 6, .012, (b(35), b(35.9)))


def fila(t):
    u = entra(19.10, 19.36, t, 2); v = mez(253, 206, u); return sobre(d3('fila', t), (v, v, v))


def gesto(t):
    """19,36 a 21,29: el celular pasa sus pantallas y se rompe; a la izquierda, «Todo a un gesto»."""
    def dib(t):
        im, cv, su = lienzo(); s = suave(20.56, 20.98, t); cv.translate(mez(0, 120, s), 0); cv.translate(70, 930); k = mez(1, .62, s) * (1 + .03 * suave(19.36, 20.6, t)); cv.scale(k, k)
        for i, x in enumerate(('Todo', 'a un', 'gesto.')): pon(cv, x, 0, (i - 1) * 112 + 34, 104, (255, 255, 255), suave(19.30 + .05 * i, 19.40 + .05 * i, t) * (1 - suave(20.68, 20.95, t)), lado=0)
        return im
    x = dib(t); im = np.zeros((H, W, 3), np.float32); im = sobre(d3('gesto', t), im); q = suave(20.58, 20.98, t)
    if q: x = cv2.GaussianBlur(x, (0, 0), .1 + 9 * q * E)
    return x[..., :3].astype(np.float32) + im * (1 - x[..., 3:].astype(np.float32) / 255)


# ---------- los acercamientos (21,29 a 27,10) ----------
def pasa(t, t0, a, c, dura=.17):
    """De un acercamiento al siguiente: el primero se agranda y se curva mientras aparece el otro."""
    u = (t - t0) / dura + .5; return a(t) if u <= 0 else c(t) if u >= 1 else a(t) * (1 - suave(.25, .85, u)) + c(t) * suave(.25, .85, u)
def curva(t, t0, sg):
    """Cuánto zoom y cuánta curva hay cerca de un cambio (sg: 1 antes, -1 después)."""
    u = lim(1 - abs(t - t0) / .24); return u * u * u
def ac_centro(t):
    s = t - b(44); a, z = curva(t, b(44), -1), curva(t, b(47.75), 1) if t > b(46) else 0; e = 1 - sale(0, .95, s, 3); an = claves(s, [(0, 1230), (.5, 1090), (1.0, 1050), (1.6, 1030), (2.0, 1020)])
    im = mira(clip('cerca-centro', max(0, s)), 540, claves(s, [(0, 740), (.6, 640), (1.7, 600)]), an * (1 + .75 * a) / (1 + 1.5 * z), gira=(14 * e, -24 * e + 4 * suave(.8, 1.9, s), -7 * e + 2 * suave(.6, 1.9, s))); return bomba(im, .05 * a - .06 * z) * suave(b(44) - .03, b(44) + .14, t)
def ac_dock(t):
    s = t - b(47.75); a, z = curva(t, b(47.75), -1), curva(t, b(50), 1) if t > b(49) else 0; x = claves(s, [(0, 330), (.10, 330), (.62, 735), (.72, 745), (1.10, 470)])
    im = mira(clip('cerca-dock', max(0, s - .02)), x, claves(s, [(0, 2090), (1.1, 2120)]), 720 * (1 + .8 * a) / (1 + 1.2 * z), gira=(-10 + 5 * suave(0, 1, s), claves(s, [(0, 13), (.62, -11), (1.1, 3)]), claves(s, [(0, 4), (.62, -3), (1.1, 1)]))); return bomba(im, .05 * a - .06 * z)
LISTA = {}
def lista():
    """El fondo de la lista de apps (sin el aviso «Buscando…»), los íconos y sus nombres por separado."""
    if not LISTA:
        A_, B_ = lee(os.path.join(PAN, 'lista-llena.png'))[..., :3], lee(os.path.join(PAN, 'lista-vacia.png'))[..., :3].copy(); y0, y1 = 1062, 1230; u = np.linspace(0, 1, y1 - y0)[:, None, None]; B_[y0:y1] = (B_[y0 - 1:y0] * (1 - u) + B_[y1:y1 + 1] * u).astype(np.uint8); LISTA['fondo'] = B_; Q = []
        for i in range(16):
            cx, cy = 332.5 + 498 * (i % 4), 886.5 + 675.5 * (i // 4); ic = lee(os.path.join(PAN, 'icono-%02d-color.png' % i)); x0, x1, r0, r1 = int(cx - 246), int(cx + 246), int(cy + 180), int(cy + 320); a, f = A_[r0:r1, x0:x1].astype(np.float32), B_[r0:r1, x0:x1].astype(np.float32); al = np.clip(((a - f) / (255 - f)).max(2) * 1.04 - .02, 0, 1)
            no = np.zeros((*al.shape, 4), np.uint8); no[..., :3] = (al * 255)[..., None]; no[..., 3] = al * 255; Q.append((cx, cy, skia.Image.fromarray(ic, colorType=skia.kRGBA_8888_ColorType), skia.Image.fromarray(no, colorType=skia.kRGBA_8888_ColorType), (x0, r0)))
        LISTA['q'] = Q
    return LISTA
ORDEN = [9, 5, 6, 10, 2, 13, 1, 14, 8, 11, 4, 7, 0, 15, 12, 3]
def ac_iconos(t):
    """24,19 a 25,16: los íconos llegan volando a la lista de apps."""
    l = lista(); z = curva(t, b(52), 1) if t > b(51) else 0; a0 = curva(t, b(50), -1); an = claves(t, [(b(50), 1330), (b(51), 1170), (b(52), 1120)]) * (1 + .4 * a0) / (1 + 1.3 * z); cx, cy = 540, 880; im = mira(l['fondo'], cx, cy, an, esc=2).astype(np.uint8)
    def dib(t):
        c, cv, su = lienzo(im); k = 1080 / an / 2; cv.translate(540, 960); cv.scale(k, k); cv.translate(-cx * 2, -cy * 2); q = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        for n, i in enumerate(ORDEN):
            x, y, ic, no, (nx, ny) = l['q'][i]; s = t - b(50) + .02 - n * .017
            if s <= 0: continue
            e = resorte(s, 15.5, .70); f = 1 - e; k2 = 1 + 2.3 * max(-.05, f); dx, dy = (x - cx * 2) * 1.5 * f, (y - cy * 2) * 1.2 * f + 260 * f; r = 329 * k2; cv.save(); cv.translate(x + dx, y + dy); cv.rotate((22 if n % 2 else -22) * f); cv.drawImageRect(ic, skia.Rect.MakeXYWH(-r / 2, -r / 2, r, r), q, skia.Paint(AntiAlias=True, Alphaf=suave(0, .09, s))); cv.restore()
            g = suave(.20, .34, s)
            if g: cv.drawImage(no, nx, ny, q, skia.Paint(Alphaf=g))
        return c[..., :3]
    return bomba(promedio(dib, t, 8, .013), .05 * a0 - .06 * z)
def ac_buscar(t):
    s = t - b(52); a, z = curva(t, b(52), -1), curva(t, b(54), 1) if t > b(53) else 0; e = 1 - sale(0, .8, s, 3); im = mira(clip('cerca-buscar', max(0, s + .02)), mez(claves(s, [(0, 520), (.5, 500), (1, 480)]), 170, z), mez(claves(s, [(0, 580), (1, 520)]), 450, z), claves(s, [(0, 1040), (.4, 960), (1, 920)]) * (1 + .7 * a) / (1 + 1.3 * z), gira=(8 * e, 15 * e - 4 * suave(.3, 1, s), 5 * e - 1.5 * suave(.3, 1, s))); return bomba(im, .05 * a - .06 * z)
def ac_isla(t):
    s = t - b(54); a, z = curva(t, b(54), -1), entra(26.76, 27.10, t, 2.6); e = 1 - sale(0, .8, s, 3); im = mira(clip('cerca-isla', max(0, s + .10)), 540, claves(s, [(0, 560), (.97, 470)]) + 120 * z, claves(s, [(0, 1160), (.4, 1040), (1, 1000)]) * (1 + .7 * a) / (1 + 1.4 * z), gira=(10 * e, -14 * e, -4 * e)); u = suave(26.82, 27.08, t); return bomba(im, .05 * a - .05 * z) * (1 - u) + 253 * u
def acercamientos(t):
    F = [(47.75, ac_centro, ac_dock), (50, ac_dock, ac_iconos), (52, ac_iconos, ac_buscar), (54, ac_buscar, ac_isla)]; n, x, y = min(F, key=lambda f: abs(t - b(f[0]))); return pasa(t, b(n), x, y)


def cierre(t):
    """27,10 a 30,97: «Fluido. Elegante. Tuyo. Eso es MoonOS.», la luna y tres palabras."""
    def linea(cv, x, px, py, s, tam=152, **k):
        if s > 0: cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0, py - tam * .95, 1080, tam * 1.24), True); w = pon(cv, x, px, py + tam * 1.15 * (1 - sale(0, .42, s, 3.6)), tam, lado=0, **k); cv.restore(); return w
    def dib(t):
        negro = b(62.25) <= t < b(62.5); im, cv, su = lienzo((8, 8, 11) if negro else BLANCO)
        if t < b(60):
            for i, x in enumerate(('Fluido.', 'Elegante.', 'Tuyo.')):
                g = claves(t, [(b(56 + i), 120), (b(56 + i) + .5, 70 if i == 1 else 10), (b(59), 10)]) if i == 1 else 10; linea(cv, x, 226, 828 + 186 * i, t - b(56 + i), color=(g, g, g + 1))
        elif t < b(62):
            _, w2 = INTER['medium'].arma('MoonOS.', 152); linea(cv, 'Eso es', 226, 921, t - b(60), color=(10, 10, 11)); s = t - b(61)
            if s > 0: d = 420 * (1 - sale(0, .9, s, 3)); linea(cv, 'MoonOS.', 226, 1107, s, pintura=skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0 - d, 0), (w2 + 60 - d, 0)], [skia.Color(214, 62, 168), skia.Color(122, 84, 240), skia.Color(40, 120, 236), skia.Color(18, 160, 150)], None, skia.TileMode.kClamp)))
        elif t < b(62.5): luna(cv, 540, 960, 82 * (1 + .10 * (t - b(62))), (253, 253, 253) if negro else (0, 0, 0))
        else:
            for x, a, z in (('Gratis.', 62.5, 63), ('Sin anuncios.', 63, 63.5), ('Sin cuentas.', 63.5, 64)):
                if b(a) <= t < b(z): k = 118 * (1 + .03 * (t - b(a)) / (b(z) - b(a))); pon(cv, x, 540, 960 + k * .36, k)
        return im[..., :3]
    return promedio(dib, t, 6, .012, [b(x) for x in (60, 62, 62.25, 62.5, 63, 63.5)])


AZ = np.random.default_rng(9); NIEVE = [(AZ.uniform(-60, 1140), AZ.uniform(0, 2100), AZ.uniform(.25, 1) ** 1.6, AZ.uniform(0, 6.3), AZ.uniform(.6, 1.5)) for _ in range(190)]
def nieve(cv, s, delante):
    for i, (x, y, z, f, v) in enumerate(NIEVE):
        if (z > .62) != delante: continue
        r = 2.2 + 8.5 * z; yy = (y + s * (70 + 210 * z)) % 2100 - 90; ve = 1 - .88 * math.exp(-((yy - 252) / 105) ** 4) - .88 * math.exp(-((yy - 1432) / 150) ** 4);          # se apaga al pasar detrás de las letras
        xx = x + 26 * math.sin(s * v + f) + s * 14 * z; p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(.93, .93, 1, (.75 if not delante else .55) * min(1, .4 + z) * ve)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, (.8 if not delante else 1 + 5 * (z - .62) / .38) * 1.0)); cv.drawCircle(xx, yy, r, p)
@functools.lru_cache(1)
def noche():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); x, y = x / W, y / H; u = y[..., None]; c = color('#07061a') * (1 - u) + color('#1b1246') * u; g = np.exp(-(((x - .5) / .55) ** 2 + ((y - .43) / .26) ** 2))[..., None]; return c + color('#5a3fd6') * g * .42
def regalo(t):
    """30,97 a 35,8: el regalo: el celular con su moño, la nieve y dónde bajar la app."""
    s = t - b(64); im = noche() * suave(-.02, .10, s); c, cv, su = lienzo(np.clip(im, 0, 255).astype(np.uint8)); nieve(cv, s + 3, False); im = sobre(d3('regalo', t), c[..., :3]); c, cv, su = lienzo(np.clip(im, 0, 255).astype(np.uint8)); nieve(cv, s + 3, True)
    def sube(x, y, tam, cuando, fuerza=1., **k): e = sale(0, .55, s - cuando, 3.4); pon(cv, x, 540, y + 46 * (1 - e), tam, a=e * fuerza, **k)
    sube('Tu regalo de Navidad', 236, 94, .10, color=(255, 255, 255), peso='semibold'); sube('MoonOS para Android', 312, 50, .24, color=(196, 184, 255))
    sube('moonoslinux.com', 1368, 94, .62, color=(255, 255, 255), peso='bold'); sube('Gratis · Versión de prueba', 1438, 43, .78, color=(214, 208, 240)); sube('Android 8 o más nuevo', 1493, 43, .86, color=(214, 208, 240)); sube('Android es una marca de Google LLC.', 1546, 25, .98, color=(190, 186, 220), fuerza=.70)          # a la derecha y abajo van los botones y el texto de TikTok
    return c[..., :3].astype(np.float32) * (1 - suave(DUR - .22, DUR - .02, t))


ESCENAS = [(0, intro), (b(8), lente), (4.60, esquina), (5.10, atras), (5.82, dia), (7.52, ronda), (b(24), abanico), (b(30), destellos), (b(32), escalera), (b(34.5), marca), (b(36), fila), (b(40), gesto), (b(44), acercamientos), (b(56), cierre), (b(64), regalo)]
def cuadro(t): f = [g for a, g in ESCENAS if t + 1e-4 >= a][-1]; return np.clip(f(t) + .5, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    if 't' in op:                                                           # una hoja con varios momentos, para revisar
        F = [(float(x), cuadro(float(x))) for x in op['t'].split(',')]; n = int(op.get('columnas', 12)); r = (len(F) + n - 1) // n; o = np.full((r * (H + 6), n * (W + 6), 3), (220, 50, 50), np.uint8)
        for i, (t, f) in enumerate(F): f = f.copy(); cv2.putText(f, '%.2f' % t, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 0, 120), 1, cv2.LINE_AA); o[i // n * (H + 6):i // n * (H + 6) + H, i % n * (W + 6):i % n * (W + 6) + W] = f
        cv2.imwrite(op['sal'], cv2.cvtColor(o, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(o.shape)
    else:                                                                   # un tramo del video: --cuadros desde:hasta (a 60 por segundo, o a los que lleve el video si son más)
        import subprocess
        p = CPS // int(op.get('fps', 60)); a, z = [int(x) for x in op['cuadros'].split(':')]; f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(CPS // p), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '5', '-pix_fmt', 'yuv444p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', op['sal']], stdin=subprocess.PIPE); k = 0
        for n in range((a + p - 1) // p * p, z, p): f.stdin.write(cuadro(n / CPS).tobytes()); k += 1
        f.stdin.close(); assert f.wait() == 0; print('tramo %d:%d, %d cuadros' % (a, z, k), flush=True)
