# Video de felices fiestas: las tomas 3D (Blender / Cycles). Todo se modela aquí con código, sin modelos descargados.
#   python escena.py --toma cuarto|noche --tex <carpeta de texturas> --sal <cuadros> --t 0,1.5,… [--ancho 1080] [--muestras 48]
# «cuarto»: el escritorio navideño, de día, con las ventanas de MoonOS que salen del notebook (0 a 6 s).
# «noche»: el notebook a oscuras, con la cuenta regresiva (13,5 a 18 s).
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Matrix

A = sys.argv[1:]; op = {A[i][2:]: A[i + 1] for i in range(0, len(A) - 1, 2)}
TOMA, TEX, SAL = op.get('toma', 'cuarto'), op['tex'], op['sal']; os.makedirs(SAL, exist_ok=True)
FPS = 60; random.seed(7); az = np.random.default_rng(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(op.get('muestras', 48)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.cycles.sample_clamp_indirect = 4; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
AN = int(op.get('ancho', 1080)); sc.render.resolution_x, sc.render.resolution_y = AN, AN * 16 // 9
sc.render.image_settings.file_format = 'PNG'; sc.render.fps = FPS; sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'
sc.render.use_motion_blur = op.get('estela', '1') == '1'; sc.render.motion_blur_shutter = .55


# ---------- utilidades ----------
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def suave(a, b, t): s = min(1, max(0, (t - a) / (b - a))); return s * s * (3 - 2 * s)
def salida(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 4
def resorte(s, w=13., z=.62):
    """0 → 1 con un pequeño rebote."""
    if s <= 0: return 0.
    d = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * s) * (math.cos(d * s) + z * w / d * math.sin(d * s))
def mez(a, b, u): return a + (b - a) * u
def en3(a, b, t): return min(1, max(0, (t - a) / (b - a))) ** 3


def mat(nombre, color, rug=.5, metal=0., emi=0., **k):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    c = lin(color) if isinstance(color, str) else color
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal
    if emi: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emi
    for q, v in k.items(): p.inputs[q.replace('_', ' ')].default_value = v
    return m


def malla(nombre, V, C, mats, liso=True, padre=None, idx=None):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in V], [], C)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if idx is not None: me.polygons.foreach_set('material_index', np.asarray(idx, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), liso)); me.update()
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    if padre: o.parent = padre
    return o


def poner(o, pos=(0, 0, 0), giro=(0, 0, 0), k=1.):
    o.location = pos; o.rotation_euler = [math.radians(g) for g in giro]; o.scale = (k, k, k) if isinstance(k, (int, float)) else k; return o


def grupo(nombre, pos=(0, 0, 0), giro=(0, 0, 0), k=1., padre=None):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.parent = padre; return poner(e, pos, giro, k)


def caja(nombre, centro, tam, m, bisel=.03, padre=None, seg=5, radio=0, eje=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro); o = bpy.context.object; o.name = nombre; o.scale = tam
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if radio:
        peso = o.data.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE'); otros = [k for k in range(3) if k != eje]
        for e in o.data.edges:
            a, b = (o.data.vertices[i].co for i in e.vertices); peso.data[e.index].value = 1. if all(abs(a[k] - b[k]) < 1e-6 for k in otros) else 0.
        r = o.modifiers.new('esquinas', 'BEVEL'); r.width = radio; r.segments = 14; r.limit_method = 'WEIGHT'
    if bisel:
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = bisel; b.segments = seg; b.limit_method = 'ANGLE'; o.modifiers.new('normales', 'WEIGHTED_NORMAL')
    o.data.polygons.foreach_set('use_smooth', np.full(len(o.data.polygons), True))
    if padre: o.parent = padre
    return o


def torno(nombre, perfil, m, seg=72, padre=None, liso=True):
    V, C = [], []
    for r, z in perfil: V += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(perfil) - 1):
        for i in range(seg): a, b = j * seg + i, j * seg + (i + 1) % seg; C.append((a, b, b + seg, a + seg))
    return malla(nombre, V, C, m, liso, padre)


def bola(nombre, r, m, padre=None, seg=48):
    return torno(nombre, [(max(1e-4, r * math.sin(math.pi * j / 28)), -r * math.cos(math.pi * j / 28)) for j in range(29)], m, seg, padre)


def tubo(nombre, P, r, mats, seg=16, padre=None, cual=None, tapa=True, cerrado=False):
    """Un tubo que sigue los puntos P; r puede cambiar a lo largo. cual(j, i) elige el material de cada cara."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, n)
    T = np.gradient(P, axis=0) if not cerrado else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], (0, 0, 1.)) if abs(T[0][2]) < .9 else np.cross(T[0], (0, 1., 0)); u /= np.linalg.norm(u); V, C, I = [], [], []
    for j in range(n):
        u = u - T[j] * u.dot(T[j]); u /= np.linalg.norm(u); v = np.cross(T[j], u)
        V += [P[j] + r[j] * (math.cos(2 * math.pi * i / seg) * u + math.sin(2 * math.pi * i / seg) * v) for i in range(seg)]
    for j in range(n if cerrado else n - 1):
        for i in range(seg):
            a, b, k = j * seg + i, j * seg + (i + 1) % seg, ((j + 1) % n) * seg - j * seg; C.append((a, b, b + k, a + k)); I.append(cual(j, i) if cual else 0)
    if tapa and not cerrado: C += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]; I += [0, 0]
    return malla(nombre, V, C, mats, True, padre, I)


def agujas(nombre, P, mats, largo=.17, grueso=.0065, por=26, abre=.8, padre=None, pesos=None):
    """Ramas de pino: muchas agujitas alrededor de la línea P."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = len(P) * por; k = np.repeat(np.arange(len(P)), por)
    t = T[k]; d = az.normal(size=(n, 3)); d -= t * (d * t).sum(1)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]
    d = d * abre + t * az.uniform(.15, .8, n)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]
    p0 = P[k] + az.normal(0, .012, (n, 3)); L = largo * az.uniform(.6, 1.15, n)[:, None]
    a = np.cross(d, az.normal(size=(n, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); V = np.empty((n * 4, 3))
    for i in range(3): g = 2 * math.pi * i / 3; V[i::4] = p0 + grueso * (math.cos(g) * a + math.sin(g) * b)
    V[3::4] = p0 + d * L; b0 = np.arange(n) * 4; C = np.concatenate([np.stack([b0 + i, b0 + (i + 1) % 3, b0 + 3], 1) for i in range(3)])
    w = az.choice(len(mats), n, p=pesos); return malla(nombre, V, [tuple(c) for c in C.tolist()], mats, True, padre, np.tile(w, 3))


def curva_xy(nombre, puntos, m, grosor, bisel, padre=None):
    """Una silueta plana con grosor y cantos redondeados."""
    c = bpy.data.curves.new(nombre, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = grosor; c.bevel_depth = bisel; c.bevel_resolution = 5
    s = c.splines.new('POLY'); s.points.add(len(puntos) - 1); s.use_cyclic_u = True
    for q, (x, y) in zip(s.points, puntos): q.co = (x, y, 0, 1)
    c.materials.append(m); o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.parent = padre; return o


def silueta_luna(R=1., cx=.44, cy=.30, r=.80, n=60):
    """La luna del logo de MoonOS: un círculo menos otro, abierta hacia arriba a la derecha."""
    d = math.hypot(cx, cy); a = (R * R - r * r + d * d) / (2 * d); h = math.sqrt(R * R - a * a); g = math.atan2(cy, cx); al = math.atan2(h, a); be = math.atan2(h, a - d)
    fuera = [(R * math.cos(g + al + (2 * math.pi - 2 * al) * i / n), R * math.sin(g + al + (2 * math.pi - 2 * al) * i / n)) for i in range(n + 1)]
    dentro = [(cx + r * math.cos(g - be - (2 * math.pi - 2 * be) * i / n), cy + r * math.sin(g - be - (2 * math.pi - 2 * be) * i / n)) for i in range(1, n)]
    return fuera + dentro


def imagen(f):
    i = bpy.data.images.load(os.path.join(TEX, f), check_existing=True); return i


def m_imagen(nombre, f, base=.45, emi=.8, rug=.32, alfa=True):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = imagen(f); t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = base; mx.inputs[6].default_value = (0, 0, 0, 1); nt.links.new(t.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs['Base Color']); nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emi; p.inputs['Roughness'].default_value = rug
    if alfa: nt.links.new(t.outputs[1], p.inputs['Alpha'])
    return m


def lamina(nombre, w, h, m, padre=None, dobla=0.):
    """Un rectángulo vertical (mira hacia -y) con su textura."""
    n = 10 if dobla else 1; V, C, UV = [], [], []
    for j in range(n + 1): v = j / n; V += [(-w / 2, -dobla * (1 - v) ** 2, (v - .5) * h), (w / 2, -dobla * (1 - v) ** 2, (v - .5) * h)]
    for j in range(n): C.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2)); UV += [(0, j / n), (1, j / n), (1, (j + 1) / n), (0, (j + 1) / n)]
    o = malla(nombre, V, C, m, True, padre); o.data.uv_layers.new().uv.foreach_set('vector', np.array(UV, np.float32).ravel()); return o


ANIM = []                                                                   # funciones que ponen todo en su lugar según el tiempo


# ---------- el notebook ----------
def notebook(alu, luz_teclas, abre):
    negro = mat('Teclas', (.012, .012, .016), .5); marco = mat('Marco', (.004, .004, .006), .12); touch = mat('Trackpad', (.55, .56, .60) if TOMA == 'cuarto' else (.10, .10, .12), .22, 1.); bis = mat('Bisagra', (.05, .05, .06), .3, .8); G = .09
    base = grupo('Notebook')
    caja('Base', (0, 0, G / 2 + .012), (3.1, 2.15, G), alu, .022, base, 5, .16)
    caja('Hueco', (0, .4, G + .0125), (2.7, 1.0, .006), negro, .01, base); caja('Luz teclas', (0, .4, G + .016), (2.66, .96, .002), luz_teclas, 0, base)
    filas = [[1] * 14, [1] * 14, [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7], [1] * 3 + [1.3, 5.2, 1.3] + [1] * 4]; u, alto, sep = .17, .14, .026
    for f, an in enumerate(filas):
        total = sum(an) * u + (len(an) - 1) * sep; x = -total / 2; y = .8 - f * (alto + sep) - (.03 if f == 0 else 0)
        for a in an: w = a * u + (a - 1) * sep; h = alto * (.55 if f == 0 else 1); caja('Tecla', (x + w / 2, y, G + .018), (w, h, .014), negro, .006, base, 2, .018); x += w + sep
    caja('Trackpad', (0, -.6, G + .0124), (1.75, .8, .002), touch, .004, base, radio=.05); caja('Muesca', (0, -1.075, G + .008), (.5, .03, .012), bis, .006, base); caja('Bisagra', (0, 1.03, G + .037), (2.5, .07, .05), bis, .02, base)
    tapa = grupo('Tapa', (0, 1.05, G + .042), (abre, 0, 0), padre=base); LH = 2.0
    caja('Carcasa', (0, 0, LH / 2), (3.1, .032, LH), alu, .012, tapa, 5, .16, 1); caja('Marco', (0, -.0165, LH / 2), (3.07, .002, LH - .03), marco, 0, tapa, radio=.145, eje=1)
    W, H, ab = 2.94, 2.94 * 10 / 16, .10; p = grupo('Plano', (0, -.0182, ab + H / 2), padre=tapa); return base, tapa, p, W, H


# ---------- adornos ----------
def regalo(nombre, pos, tam, color, cinta, giro=0, padre=None, mono=1.):
    w, d, h = tam; g = grupo(nombre, pos, (0, 0, giro), padre=padre); c = mat(nombre + ' papel', color, .55); r = mat(nombre + ' cinta', cinta, .30, .0, Coat_Weight=.4)
    caja('Caja', (0, 0, h * .41), (w, d, h * .82), c, .03, g); caja('Tapa regalo', (0, 0, h * .89), (w * 1.07, d * 1.07, h * .24), c, .03, g)
    a = .15 * min(w, d) + .03
    caja('Cinta x', (0, 0, h * .41), (w * 1.012, a, h * .82), r, .006, g); caja('Cinta y', (0, 0, h * .41), (a, d * 1.012, h * .82), r, .006, g)
    caja('Cinta x2', (0, 0, h * .891), (w * 1.082, a, h * .246), r, .012, g); caja('Cinta y2', (0, 0, h * .891), (a, d * 1.082, h * .246), r, .012, g)
    # el moño: dos lazos anchos, dos puntas y un nudo
    k = min(w, d) * .52 * mono; z0 = h * 1.02
    for s in (-1, 1):
        V, C = [], []; n = 40
        for i in range(n + 1):
            u = i / n * 2 * math.pi; x = s * k * .52 * (1 - math.cos(u)); z = z0 + k * .30 * math.sin(u) * (1 - .25 * math.cos(u)) + k * .24 * math.sin(u / 2) ** 2; an = a * (.45 + .42 * math.sin(u / 2))
            V += [(x, -an, z), (x, an, z)]
        C = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; o = malla('Lazo', V, C, r, True, g); so = o.modifiers.new('g', 'SOLIDIFY'); so.thickness = .014; so.offset = 0; o.rotation_euler.z = math.radians(38)
        V = []
        for i in range(13): u = i / 12; V += [(s * (k * .95 * u), -a * .5 - .02 * u, z0 + .02 + .06 * k * math.sin(u * 3)), (s * (k * .95 * u), a * .5 - .02 * u, z0 + .02 + .06 * k * math.sin(u * 3))]
        o = malla('Punta', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)], r, True, g); so = o.modifiers.new('g', 'SOLIDIFY'); so.thickness = .012; o.rotation_euler.z = math.radians(-34)
    o = bola('Nudo', a * .62, r, g, 24); poner(o, (0, 0, z0 + .05), k=(1, 1, .8)); return g


def baston(nombre, pos, giro, k, padre=None, rojo='#e2384d'):
    """Bastón de caramelo con las rayas enroscadas."""
    P = [(0, 0, 1.25 * i / 46) for i in range(46)] + [(.24 - .24 * math.cos(math.pi * i / 30 * 1.06), 0, 1.25 + .24 * math.sin(math.pi * i / 30 * 1.06)) for i in range(31)]
    seg = 24; m = [mat(nombre + ' b', '#fff6f4', .22, Coat_Weight=.6), mat(nombre + ' r', rojo, .22, Coat_Weight=.6)]
    o = tubo(nombre, P, .062, m, seg, padre, lambda j, i: int(((i / seg + j * .040) * 3) % 1 < .46)); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; return poner(o, pos, giro, k)


def esfera_navidad(nombre, pos, r, color, metal=.0, rug=.18, padre=None, gancho=True, giro=(0, 0, 0)):
    g = grupo(nombre, pos, giro, padre=padre); bola('Esfera', r, mat(nombre, color, rug, metal, Coat_Weight=.7, Coat_Roughness=.05), g)
    if gancho:
        oro = mat(nombre + ' tapa', '#e8c57a', .25, 1.); torno('Tapita', [(r * .02, r * 1.12), (r * .20, r * 1.12), (r * .22, r * 1.10), (r * .22, r * .95), (r * .20, r * .93)], oro, 24, g)
        tubo('Argolla', [(r * .10 * math.cos(a), 0, r * (1.20 + .10 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 21)[:-1]], r * .02, oro, 8, g, cerrado=True)
    return g


def arbolito(pos, k=1.):
    g = grupo('Arbolito', pos, (0, 0, 14), k); mac = mat('Macetero', '#5f7bf2', .42); V, C = [], []
    for z, r, d in ((0, .30, 0), (.26, .46, .5), (.50, .36, 0)): V += [(r * math.cos(2 * math.pi * (i + d) / 9), r * math.sin(2 * math.pi * (i + d) / 9), z) for i in range(9)]
    for j in range(2):
        for i in range(9):
            a, b, c, d = j * 9 + i, j * 9 + (i + 1) % 9, (j + 1) * 9 + i, (j + 1) * 9 + (i + 1) % 9; C += [(a, b, c), (b, d, c)] if j == 0 else [(a, b, d), (a, d, c)]
    o = malla('Macetero', V, C + [tuple(range(18, 27))], mac, False, g); b = o.modifiers.new('b', 'BEVEL'); b.width = .022; b.segments = 3; b.limit_method = 'NONE'; o.data.polygons.foreach_set('use_smooth', np.full(len(o.data.polygons), True)); o.modifiers.new('w', 'WEIGHTED_NORMAL')
    torno('Tierra', [(.001, .47), (.33, .47)], mat('Nieve maceta', '#f6f8ff', .7), 9, g); torno('Tronco', [(.055, .4), (.045, .75)], mat('Tronco', '#8a6a5c', .7), 12, g)
    verdes = [mat('Verde %d' % i, c, .55) for i, c in enumerate(('#4fbf93', '#62cfa2', '#79dcb1'))]; nieve = mat('Nieve', '#fbfcff', .6)
    for q in range(5):                                                      # pisos de ramas en estrella
        z, R, H = .62 + .27 * q, .60 * (1 - .185 * q), .42 - .03 * q; n = 11
        def piso(R, H, dz, giro, cae=.10):
            V = [(0, 0, z + H + dz)]; W = []
            for i in range(2 * n): a = math.pi * i / n + giro; r = R * (1 if i % 2 == 0 else .74); V.append((r * math.cos(a), r * math.sin(a), z + dz - (cae if i % 2 == 0 else 0)))
            V.append((0, 0, z + dz + .07)); return V, [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)] + [(2 * n + 1, 1 + (i + 1) % (2 * n), 1 + i) for i in range(2 * n)]
        V, C = piso(R, H, 0, q * .5); o = malla('Piso', V, C, verdes[q % 3], False, g); V, C = piso(R * .60, H * .64, .167, q * .5 + .16, .03); malla('Nieve piso', V, C, nieve, False, g)
        for i in range(4 if q < 4 else 0):
            a = 1.45 * i + q * 1.1 - 1.9; c = ('#ff7f8e', '#f3c969', '#a996ff', '#ffffff')[(i + q) % 4]; o = bola('Bolita', .048, mat('Bolita %d%d' % (q, i), c, .15, .1, Coat_Weight=.6), g, 20); poner(o, (R * .93 * math.cos(a), R * .93 * math.sin(a), z - .05))
    lu = curva_xy('Luna punta', silueta_luna(), mat('Luna punta', '#ffdf8a', .25, .35, .55), .10, .06, g); poner(lu, (0, 0, 2.30), (90, 0, -14), .17); return g


def gorro(padre, pos, k, giro):
    g = grupo('Gorro', pos, giro, k, padre); rojo = mat('Gorro rojo', '#e8475a', .75, Sheen_Weight=.6, Sheen_Roughness=.4); blanco = mat('Peluche', '#ffffff', .9)
    P, R = [], []
    for i in range(34): u = i / 33; P.append((.62 * max(0, u - .30) ** 1.35, 0, .78 * u - .92 * max(0, u - .42) ** 2)); R.append(.46 * (1 - u) ** .82 + .035)
    o = tubo('Gorro', P, R, rojo, 40, g); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
    def peluche(nombre, V0, n, r):                                          # bolitas pegadas: se ve como lana
        V, C = [], []; b = bpy.data.meshes.new('b'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bv = np.array([v.co for v in bm.verts]); bc = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        for i, p in enumerate(V0): rr = r * az.uniform(.75, 1.2); k0 = len(V) * 1; V += [tuple(q) for q in bv * rr + p]; C += [tuple(k0 + x for x in c) for c in bc]
        return malla(nombre, V, C, blanco, True, g)
    an = az.uniform(0, 2 * math.pi, 420); al = az.uniform(0, 2 * math.pi, 420); peluche('Borde', np.stack([(.47 + .085 * np.cos(al)) * np.cos(an), (.47 + .085 * np.cos(al)) * np.sin(an), .02 + .085 * np.sin(al)], 1), 420, .040)
    d = az.normal(size=(170, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; peluche('Pompón', d * .105 + np.array(P[-1]) + (.03, 0, -.02), 170, .038); return g


def mascota(pos, giro, k):
    """La caja de regalo con carita."""
    g = grupo('Mascota', pos, (0, 0, giro), k); lila = mat('Mascota', '#c2b2f8', .5); cin = mat('Mascota cinta', '#ffffff', .4); ojo = mat('Ojo', (.004, .004, .008), .08, Coat_Weight=1.); cac = mat('Cachete', '#ff9fc0', .6)
    caja('Cuerpo', (0, 0, .5), (1, 1, 1), lila, .15, g, 10); caja('Banda', (.27, 0, .5), (.15, 1.008, 1.008), cin, .15, g, 10)
    for s in (-1, 1):
        o = bola('Ojo', .062, ojo, g); poner(o, (-.08 + s * .18, -.49, .57), k=(1, .55, 1.15)); o = bola('Brillo', .018, mat('Brillo', '#ffffff', .3, 0, 1.2), g, 16); poner(o, (-.08 + s * .18 + .018, -.53, .60)); o = bola('Cachete', .055, cac, g, 24); poner(o, (-.08 + s * .30, -.485, .44), k=(1.1, .25, .7))
    tubo('Sonrisa', [(-.08 + .105 * math.cos(a), -.505, .475 + .085 * math.sin(a)) for a in np.linspace(math.pi * 1.08, math.pi * 1.92, 20)], .0145, ojo, 10, g); gorro(g, (-.04, .0, 1.0), .98, (0, -9, 158)); return g


def globo_nieve(pos, k):
    g = grupo('Globo', pos, k=k); torno('Base globo', [(.001, 0), (.40, 0), (.42, .03), (.40, .10), (.35, .20), (.34, .24), (.001, .24)], mat('Base globo', '#f4f1ff', .35, Coat_Weight=.4), 64, g)
    torno('Aro', [(.352, .215), (.366, .225), (.366, .245), (.345, .255)], mat('Aro', '#e8c57a', .25, 1.), 64, g); R = .40; c = .24 + .34
    v = mat('Vidrio', '#ffffff', .0, Transmission_Weight=1., IOR=1.12); o = bola('Vidrio', R, v, g, 64); poner(o, (0, 0, c)); o.visible_shadow = False
    torno('Nieve globo', [(.34, .26), (.30, .33), (.18, .375), (.001, .39)], mat('Nieve globo', '#ffffff', .8), 40, g)
    lu = curva_xy('Luna globo', silueta_luna(), mat('Luna globo', '#ffe6a3', .3, .2, .9), .12, .07, g); poner(lu, (0, 0, .60), (90, 0, 0), .155)
    m = mat('Copo', '#ffffff', .6, 0, .5)
    for i in range(46):
        d = az.normal(size=3); d /= np.linalg.norm(d); p = d * R * .88 * az.uniform(.3, 1) ** .5; o = bola('Copo', .0095, m, g, 8); o.location = (p[0], p[1], c + p[2])
    return g


def taza(pos, k, giro):
    g = grupo('Taza', pos, (0, 0, giro), k); b = mat('Taza', '#ffffff', .25, Coat_Weight=.6); torno('Taza', [(.001, 0), (.22, 0), (.25, .03), (.27, .12), (.27, .50), (.262, .515), (.245, .50), (.245, .10), (.001, .08)], b, 64, g)
    tubo('Asa', [(.255 + .15 * math.sin(a), 0, .27 - .15 * math.cos(a)) for a in np.linspace(.0, math.pi, 24)], .032, b, 14, g); torno('Chocolate', [(.001, .44), (.246, .44)], mat('Chocolate', '#6d3f2e', .25), 48, g)
    for i in range(7): a = i * 2.4; o = caja('Malvavisco', (.12 * math.sqrt(i / 6) * 1.2 * math.cos(a), .12 * math.sqrt(i / 6) * 1.2 * math.sin(a), .465 + .008 * (i % 3)), (.085, .085, .06), mat('Malva%d' % i, ('#ffffff', '#ffd3e2', '#ffffff')[i % 3], .8), .022, g, 4); o.rotation_euler.z = a
    lu = curva_xy('Luna taza', silueta_luna(), mat('Luna taza', '#7f68ee', .35), .02, .02, g); poner(lu, (0, -.272, .29), (90, 0, 0), .105); return g


# ---------- el cuarto ----------
def cuarto():
    pared = mat('Pared', '#eeebf3', .85); mesa = mat('Mesa', '#d5cbf4', .42)
    caja('Pared', (0, 2.75, 4), (30, .2, 16), pared, 0); caja('Mesa', (0, .1, -.16), (16, 5.1, .32), mesa, .07, seg=8); caja('Columna', (.06, 2.62, 6), (.95, .16, 9), pared, .02)
    lt = mat('Luz teclas', (.62, .52, 1), .5); base, tapa, plano, W, H = notebook(mat('Aluminio', (.70, .70, .75), .28, .85), lt, -11)
    lamina('Pantalla', W, H, m_imagen('Pantalla', 'escritorio.png', .10, .95, .16, False), plano).location.y = -.0006
    # --- pared: panel con la corona, rejilla con notas, luces y la luna
    pan = grupo('Panel', (-1.86, 2.60, 4.62)); az_ = mat('Panel', '#6d83f3', .5); caja('Panel', (0, 0, 0), (2.35, .12, 2.30), az_, .06, pan, 6, .22, 1); tar = mat('Tarugo', '#2f3566', .35)
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3): poner(bola('Tarugo', .055, tar, pan, 24), (-.90 + .60 * i, -.075, -.88 + .587 * j))
    vs = [mat('Pino a', '#2f8f78', .6), mat('Pino b', '#45a98c', .6), mat('Pino c', '#1f6f63', .6), mat('Pino nieve', '#eef6ff', .7)]; aro = np.linspace(0, 2 * math.pi, 150)
    agujas('Corona', [(.66 * math.cos(a), -.20, .66 * math.sin(a)) for a in aro], vs, .24, .0085, 64, .95, pan, (.36, .32, .20, .12))
    for i, c in enumerate(('#ff6f80', '#f4cc72', '#ffffff', '#b7a4ff', '#ff6f80', '#f4cc72', '#b7a4ff', '#ffffff', '#f4cc72')): a = 2 * math.pi * i / 9 + .55; esfera_navidad('Corona %d' % i, (.66 * math.cos(a), -.38, .66 * math.sin(a)), .092 if i % 2 else .115, c, .15 if c != '#f4cc72' else .8, .16, pan, False)
    mo = regalo('Moño corona', (0, -.36, -.62), (.01, .01, .01), '#e8475a', '#e8475a', padre=pan)
    for o in list(mo.children): bpy.data.objects.remove(o)
    r = mat('Moño rojo', '#e8475a', .4, Sheen_Weight=.4)
    for s in (-1, 1):
        V = []
        for i in range(37): u = i / 36 * 2 * math.pi; an = .07 + .085 * math.sin(u / 2); x = s * .20 * (1 - math.cos(u)); z = .115 * math.sin(u) + .03; V += [(x, -.03 - an * .5, z), (x, -.03 + an * .5, z)]
        o = malla('Lazo', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(36)], r, True, mo); q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = .02
        V = []
        for i in range(12): u = i / 11; V += [(s * (.05 + .20 * u) - .055, -.03, -.40 * u), (s * (.05 + .20 * u) + .055, -.03 - .02 * math.sin(u * 5), -.40 * u)]
        o = malla('Punta', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(11)], r, True, mo); q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = .02
    poner(bola('Nudo', .062, r, mo, 24), (0, -.06, .01))
    rej = grupo('Rejilla', (1.92, 2.58, 4.62)); al = mat('Alambre', '#3a3550', .35, .3)
    for i in range(9): u = -1.12 + .28 * i; tubo('Alambre', [(u, 0, -1.16), (u, 0, 1.16)], .0135 if 0 < i < 8 else .022, al, 10, rej); tubo('Alambre', [(-1.12, -.02, u * 1.035), (1.12, -.02, u * 1.035)], .0135 if 0 < i < 8 else .022, al, 10, rej)
    for n, x, z, g_, k in (('rosa', -.58, .52, -8, .74), ('amarilla', .42, .36, 6, .74), ('celeste', -.40, -.52, 5, .72), ('lila', .56, -.56, -6, .68)):
        q = grupo('Nota', (x, -.05, z), (0, g_, 0), padre=rej); lamina('Nota', k, k, m_imagen('Nota ' + n, f'nota-{n}.png', 1., .0, .8, False), q, .07); caja('Broche', (0, -.03, k * .5), (.17, .07, .09), al, .015, q)
        tubo('Aro broche', [(.045 * math.cos(a), -.03, k * .5 + .09 + .06 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], .008, al, 8, q, cerrado=True)
    cab = mat('Cable', '#4b4668', .5); cols = [mat('Foco %d' % i, c, .3, 0, e) for i, (c, e) in enumerate((('#ffe3a6', 3.2), ('#ffb3c6', 2.4), ('#bcd2ff', 2.4), ('#cdbcff', 2.6), ('#ffe3a6', 3.2)))]; enc = []
    def guirnalda(P0, P1, cae, n, fase):
        P0, P1 = np.array(P0), np.array(P1); f = lambda u: P0 + (P1 - P0) * u - np.array((0, 0, cae * 4 * u * (1 - u))); tubo('Cable', [f(u) for u in np.linspace(0, 1, 60)], .014, cab, 8)
        for i in range(n):
            p = f((i + .5) / n); g = grupo('Foco', p, (0, 9 * math.sin(i * 2.3 + fase), 0)); caja('Casquillo', (0, 0, -.06), (.052, .052, .085), cab, .012, g, 3); m = cols[(i + fase) % 5]
            torno('Ampolleta', [(.026, -.095), (.052, -.135), (.066, -.19), (.058, -.245), (.034, -.285), (.001, -.30)], m, 24, g)
    guirnalda((-3.9, 2.46, 7.75), (-.25, 2.42, 6.95), .75, 8, 0); guirnalda((-.25, 2.42, 6.95), (3.9, 2.46, 7.85), .72, 9, 2); poner(bola('Clavo', .05, al, None, 16), (-.25, 2.44, 6.95))
    lu = grupo('Luna pared', (.02, 2.38, 5.55)); poner(curva_xy('Luna', silueta_luna(), mat('Luna', '#ffcf5c', .35, 0, .85), .09, .06, lu), (0, 0, 0), (90, 0, 0), .50)
    # --- sobre la mesa
    regalo('Regalo azul', (-2.02, .95, 0), (1.10, 1.0, .82), '#6f86f5', '#ffffff', 9); regalo('Regalo blanco', (-2.08, .95, .84), (.74, .70, .52), '#fbf8ff', '#e8475a', -14); regalo('Regalo rosa', (-2.28, -.12, 0), (.62, .62, .46), '#ffb9cf', '#fff3d6', 24)
    vaso = grupo('Portalápices', (-1.86, -.62, 0), (0, 0, -8)); lila = mat('Lila', '#bcaef5', .5); caja('Vaso', (0, 0, .29), (.50, .50, .58), lila, .05, vaso, 6); caja('Hueco vaso', (0, 0, .575), (.40, .40, .02), mat('Hondo', '#5a4c96', .8), .01, vaso)
    for x, y, inc, gi, c in ((-.10, .08, 7, 200, '#f0954f'), (.02, .12, 5, 60, '#4c68e8'), (-.12, -.08, 10, 150, '#4c68e8')):
        l = grupo('Lápiz', (x, y, .35), (inc, 0, gi), padre=vaso); torno('Cuerpo', [(.032, 0), (.032, .62)], mat('Madera', '#e9c39b', .6), 6, l, False); torno('Punta', [(.034, .58), (.034, .84), (.001, .84)], mat('Color ' + c + str(x), c, .5), 6, l, False)
    baston('Bastón 1', (.13, -.02, .30), (6, 9, -20), .78, vaso); baston('Bastón 2', (.06, .10, .30), (-4, -7, 190), .84, vaso, '#6f86f5')
    arbolito((2.02, .62, 0), 1.0); globo_nieve((1.98, -.55, 0), .78); taza((-1.16, -1.62, 0), .72, 28)
    esfera_navidad('Esfera oro', (-1.62, -1.32, .15), .15, '#f0c566', .85, .2, giro=(62, 20, 0)); esfera_navidad('Esfera roja', (1.36, -1.18, .13), .13, '#f0596c', .1, .15, giro=(70, -30, 40)); esfera_navidad('Esfera lila', (1.13, -1.46, .10), .10, '#9f8af5', .1, .15, giro=(75, 10, 200))
    b = baston('Bastón mesa', (-.62, -1.92, .05), (90, 0, 62), .62); esfera_navidad('Esfera blanca', (.42, -1.98, .085), .085, '#ffffff', .1, .12, giro=(80, 0, 120))
    mas = mascota((2.06, -1.62, 0), -24, .92)
    def m_anim(t): s = max(0, t - 4.15); br = math.exp(-s * 3.2) * abs(math.sin(s * 8.5)) if s > 0 else 0; mas.location.z = .26 * br; mas.rotation_euler = (0, math.radians(-5 * math.sin(t * 1.7) - 6 * br), math.radians(-24 - 8 * suave(4.1, 4.7, t))); mas.location.x = 2.30 - .52 * suave(3.9, 4.7, t)
    ANIM.append((mas, m_anim))
    # --- ventanas: primero dentro de la pantalla, después salen hacia la cámara
    #      nombre, entra, (u, v, ancho en la pantalla), (x, z, adelante, ancho afuera)
    VE = [('tienda', 1.50, (.27, .40, .46), (.62, 3.42, .55, 2.05)), ('musica', 1.74, (.82, .36, .24), (-1.06, 1.62, 1.30, 1.12)), ('archivos', 1.98, (.40, .66, .40), (.66, 2.06, 1.05, 1.62)),
          ('luna', 2.22, (.56, .20, .46), (.02, .70, 1.95, 2.10)), ('juegos', 2.46, (.84, .62, .20), (1.10, 1.02, 1.55, .92)), ('bienvenida', 4.02, (.5, .5, .5), (-.62, 2.86, .80, 1.95)), ('tuyo', 4.14, (.45, .45, .4), (-.42, 4.12, .35, 1.75))]
    rot = Matrix.Rotation(math.radians(-11), 4, 'X'); bpy.context.view_layer.update(); PM = plano.matrix_world.copy()
    for i, (n, e, (u, v, w0), (x, z, ad, w1)) in enumerate(VE):
        im = imagen(n + '.png'); r_ = im.size[1] / im.size[0]; o = lamina('Ventana ' + n, 1, r_, m_imagen('V ' + n, n + '.png', .42, .74, .30)); o.rotation_mode = 'QUATERNION'
        A0 = PM @ Vector(((u - .5) * W, -.010 - .0035 * i, (.5 - v) * H)); q0 = PM.to_quaternion(); sale = 4.0 + .055 * i; dir_ = random.uniform(-1, 1)
        def f(t, o=o, A0=A0, q0=q0, e=e, sale=sale, x=x, z=z, ad=ad, w0=w0, w1=w1, i=i, d=dir_):
            s = resorte(t - e, 15, .70); k = salida((t - sale) / .85) if t > sale else 0; k += .035 * math.sin(min(1, max(0, (t - sale) / .9)) * math.pi) ; fin = suave(5.42, 6.02, t) ** 2
            B = Vector((x + .02 * math.sin(t * 1.3 + i), .85 - ad, z + .025 * math.sin(t * 1.6 + i * 1.7))); p = A0.lerp(B, k); p += Vector((x * .75, -4.6, (z - 2.2) * .8)) * fin
            o.location = p; an = mez(w0 * W, w1, k) * max(1e-4, s) if t < e + 1.5 else mez(w0 * W, w1, k); o.scale = (an, an, an); g = Matrix.Rotation(math.radians(d * 5 * k), 4, 'Z') @ Matrix.Rotation(math.radians(2.5 * d * k), 4, 'Y'); o.rotation_quaternion = q0.slerp(g.to_quaternion(), min(1, k))
        ANIM.append((o, f))
    # --- sol por la persiana: franjas en diagonal
    s = bpy.data.objects.new('Sol', bpy.data.lights.new('Sol', 'SUN')); s.data.energy = 5.2; s.data.angle = math.radians(.9); s.data.color = (1, .955, .90); sc.collection.objects.link(s); D = Vector((.62, .62, -.80)).normalized(); s.rotation_euler = D.to_track_quat('-Z', 'Y').to_euler()
    per = grupo('Persiana', Vector((0, .5, 2.6)) - D * 9.5); per.rotation_euler = s.rotation_euler; ng = mat('Persiana', (.02, .02, .03), 1.)
    for x0, an in ((-5.2, 1.5), (-3.15, .62), (-1.75, .85), (-.10, .46), (1.05, .95), (2.75, .55), (4.4, 1.3), (6.4, 1.2)): c = caja('Tabla', (x0, 0, 0), (an, 26, .02), ng, 0, per); c.rotation_euler.z = math.radians(24); c.visible_camera = c.visible_glossy = c.visible_diffuse = False
    w = bpy.data.worlds.new('Cielo'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.80, .82, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    l = bpy.data.objects.new('Relleno', bpy.data.lights.new('Relleno', 'AREA')); l.data.energy = 210; l.data.size = 7; l.data.color = (1, .95, .97); sc.collection.objects.link(l); l.location = (1.5, -7.5, 6.5); l.rotation_euler = (Vector((0, 1, 2)) - l.location).to_track_quat('-Z', 'Y').to_euler(); l.visible_camera = l.visible_glossy = False
    # --- cámara
    def camara(t):
        a = 1 - (1 - min(1, t / 3.9)) ** 2.2; b = 1 - math.exp(-max(0, t - 3.95) * 4.2) if t > 3.95 else 0; c = suave(5.35, 6.05, t) ** 2
        d = mez(8.25, 7.15, a) - 1.0 * b - 1.3 * c; z = mez(3.02, 2.62, a) - .22 * b; x = mez(-.32, .10, a) - .10 * b
        return Vector((x, -d, z)), Vector((mez(.04, .0, a), .4, mez(2.86, 2.46, a) - .08 * b)), 50, .4 + d - 1.0 * b
    return camara


# ---------- el notebook a oscuras ----------
def noche():
    gris = mat('Aluminio', (.16, .165, .20), .30, 1.); lt = bpy.data.materials.new('LT'); lt.use_nodes = True; p = lt.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (.55, .5, 1, 1); p.inputs['Emission Strength'].default_value = .5; p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    base, tapa, plano, W, H = notebook(gris, lt, -14); caja('Mesa', (0, 0, -.05), (60, 60, .1), mat('Mesa negra', (.012, .011, .022), .30), 0)
    m = bpy.data.materials.new('Pantalla'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.05; nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); t.interpolation = 'Cubic'
    lamina('Pantalla', W, H, m, plano).location.y = -.0006; global CAMBIA
    def CAMBIA(t_):
        f = os.path.join(TEX, 'pantalla', '%04d.jpg' % round((t_ - 13.5) * FPS)); i = bpy.data.images.load(f); v = t.image; t.image = i
        if v: bpy.data.images.remove(v)
    w = bpy.data.worlds.new('N'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements
    e[0].position = .0; e[0].color = (.012, .014, .05, 1); e[1].position = .34; e[1].color = (.0015, .0015, .004, 1); x = e.new(.055); x.color = (.10, .10, .52, 1); x = e.new(.13); x.color = (.030, .026, .16, 1); bg.inputs[1].default_value = 1.
    # las luces solo tocan el notebook: así no se reflejan como manchas en la mesa
    solo = bpy.data.collections.new('Solo notebook')
    for o in sc.collection.all_objects:
        if o.name.split('.')[0] in ('Base', 'Hueco', 'Tecla', 'Trackpad', 'Muesca', 'Bisagra', 'Carcasa', 'Marco'): solo.objects.link(o)
    # atrás, lucecitas de colores fuera de foco; adelante, nieve que cae
    r = np.random.default_rng(31); cs = [mat('Luz %d' % i, k, .5, 0, e) for i, (k, e) in enumerate((('#ffcf7a', 13), ('#ff7d94', 11), ('#7fb0ff', 11), ('#b79cff', 12), ('#ffcf7a', 13)))]
    for i in range(96):
        x, y, z = r.uniform(-6.5, 6.5), r.uniform(6.5, 11), r.uniform(.15, 9.0) ; o = bola('Lucecita', .055 * r.uniform(.7, 1.3), cs[i % 5], seg=10); o.location = (x, y, z)
    import bmesh; bm = bmesh.new()
    for i in range(520): e_ = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(.006, .019)); bmesh.ops.translate(bm, verts=e_['verts'], vec=(r.uniform(-4.5, 4.5), r.uniform(-3.6, 5.5), r.uniform(0, 10)))
    me = bpy.data.meshes.new('Nevada'); bm.to_mesh(me); bm.free(); me.materials.append(mat('Nevada', '#ffffff', .8, 0, .55)); nv = bpy.data.objects.new('Nevada', me); sc.collection.objects.link(nv)
    def n_anim(t): nv.location = (-.10 * (t - 13.5), 0, -.42 * (t - 13.5))
    ANIM.append((nv, n_anim))
    def luz(pos, en, tam, col, mira=(0, .4, .8)):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = en; l.data.size = tam; l.data.color = col; sc.collection.objects.link(l); l.location = pos; l.rotation_euler = (Vector(mira) - l.location).to_track_quat('-Z', 'Y').to_euler(); l.visible_camera = False; l.light_linking.receiver_collection = solo
    luz((-4.5, -1.5, 3.2), 190, 2.4, (.42, .45, 1)); luz((4.5, 2.5, 3.0), 260, 2., (.62, .45, 1)); luz((0, 5, 4), 260, 4, (.40, .40, 1)); luz((1, -5, 5), 55, 4, (1, .95, .95))
    def camara(t):
        if t < 15.0: u = suave(13.2, 15.2, t); return Vector((mez(.42, -.30, u), mez(-7.4, -6.7, u), mez(1.25, 1.50, u))), Vector((0, .6, mez(1.22, 1.30, u))), 70, mez(8.1, 7.4, u)
        u = 1 - (1 - min(1, (t - 16.0) / 1.7)) ** 2.4; f = en3(17.72, 18.03, t); p = Vector((mez(-3.4, -1.55, u), mez(-5.2, -6.3, u), mez(.80, 1.25, u))); q = Vector((mez(-.05, .02, u), .75, mez(1.12, 1.24, u))); return p.lerp(q, .45 * f), q, 66, (q - p.lerp(q, .45 * f)).length - .15
    return camara


# ---------- nubes (una sola imagen, sin fondo) ----------
def nubes():
    import bmesh; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; blanco = mat('Nube', '#ffffff', .95, Subsurface_Weight=.35, Subsurface_Radius=(.5, .5, .7), Subsurface_Scale=.35)
    def nube(pos, k, semilla):
        r = np.random.default_rng(semilla); bm = bmesh.new()
        for i in range(70):
            u = r.normal(0, .55); h = max(0, 1 - (u / 1.35) ** 2); p = (u * 1.7, r.normal(0, .45), h * r.uniform(-.1, 1.05) ** 1.0); e = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.20 + .42 * h * r.uniform(.45, 1)); bmesh.ops.translate(bm, verts=e['verts'], vec=p)
        me = bpy.data.meshes.new('Nube'); bm.to_mesh(me); bm.free(); me.materials.append(blanco); o = bpy.data.objects.new('Nube', me); sc.collection.objects.link(o); poner(o, pos, (0, 0, 0), k)
        q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .035; q.use_smooth_shade = True
        for tam, fu in ((.60, .26), (.24, .09), (.10, .028)): x = bpy.data.textures.new('t', 'CLOUDS'); x.noise_scale = tam; x.noise_depth = 2; q = o.modifiers.new('d', 'DISPLACE'); q.texture = x; q.strength = fu; q.mid_level = .5
    nube((2.5, 0, -5.0), 1.8, 3); nube((3.6, 1.5, -3.5), 1.3, 5); nube((-3.1, 1.0, -5.9), 1.6, 8); nube((-.4, -.6, -6.7), 1.7, 11); nube((-3.0, 3, 4.9), .75, 21)
    w = bpy.data.worlds.new('C'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .22, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    for d, e, c in (((-.55, .35, -.75), 4.2, (.92, .94, 1)), ((.8, .5, .1), 1.1, (.75, .6, 1))): s = bpy.data.objects.new('S', bpy.data.lights.new('S', 'SUN')); s.data.energy = e; s.data.angle = .12; s.data.color = c; sc.collection.objects.link(s); s.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
    return lambda t: (Vector((0, -14, 0)), Vector((0, 0, 0)), 62, 14)


CAMBIA = None; cam_f = {'cuarto': cuarto, 'noche': noche, 'nubes': nubes}[TOMA](); cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.dof.use_dof = TOMA != 'nubes'; cam.data.dof.aperture_fstop = 5.6 if TOMA == 'cuarto' else .24; cam.rotation_mode = 'QUATERNION'
def c_anim(t):
    p, mi, le, fo = cam_f(t); cam.location = p; cam.rotation_quaternion = (mi - p).to_track_quat('-Z', 'Y'); cam.data.lens = le; cam.data.dof.focus_distance = max(.5, fo)
ANIM.append((cam, c_anim))
if 'guardar' in op: bpy.ops.wm.save_as_mainfile(filepath=op['guardar'])

for t in [float(x) for x in op['t'].split(',')]:
    # tres llaves por cuadro (antes, ahora y después): con eso Cycles calcula la estela del movimiento
    f0 = 10
    for ob, f in ANIM:
        if ob.animation_data: ob.animation_data_clear()
        for d in (-1, 0, 1):
            f(t + d / FPS)
            for pr in ('location', 'scale', 'rotation_quaternion' if ob.rotation_mode == 'QUATERNION' else 'rotation_euler'): ob.keyframe_insert(pr, frame=f0 + d)
        f(t)
    if CAMBIA: CAMBIA(t)
    sc.frame_set(f0); sc.render.filepath = os.path.join(SAL, '%05d.png' % round(t * FPS)); bpy.ops.render.render(write_still=True); print('cuadro %.3f' % t, flush=True)
