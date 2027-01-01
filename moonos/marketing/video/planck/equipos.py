# Los equipos modestos del video de PlanckOS, en 3D (Blender / Cycles). Todos son modelos propios, sin marcas: se dibujan aquí con código.
# Cada uno sale en un PNG sin fondo, con su sombra larga hacia arriba: en el video van parados en círculo y la luz está en el centro.
#   python equipos.py <carpeta> <todos|crt,torre,…,frente> [muestras] [porcentaje]      (hace falta el módulo bpy)
import bpy, math, os, sys
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(AQUI + '/../../../..')
FONDO = RAIZ + '/planck/prototipo/comun/usr/share/planck/fondo.jpg'; LOGO = RAIZ + '/planck/prototipo/comun/usr/share/planck/planck.png'
W, H = 900, 1200                                            # el dibujo: el equipo abajo y su sombra arriba
sc = None; MATS = {}


def lin(h):
    if not isinstance(h, str): return h
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def mat(color, rug=.5, metal=0., emi=0., **k):
    q = (color, rug, metal, emi, tuple(sorted(k.items())))
    if q in MATS: return MATS[q]
    m = bpy.data.materials.new('m'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c = lin(color)
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal
    if emi: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emi
    for a, v in k.items(): p.inputs[a.replace('_', ' ')].default_value = v
    MATS[q] = m; return m


def foto(archivo, emi=1., rug=.22):
    """una imagen que brilla sola, como una pantalla encendida, detrás de un vidrio"""
    m = bpy.data.materials.new('foto'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(archivo, check_existing=True); t.interpolation = 'Cubic'
    p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Roughness'].default_value = rug; nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emi; return m


def objeto(me, m, padre, liso=True):
    me.materials.append(m); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), liso)); me.update()
    o = bpy.data.objects.new('o', me); sc.collection.objects.link(o); o.parent = padre; return o


def malla(V, C, m, padre=None, liso=False, uv=None):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in V], [], [tuple(c) for c in C])
    if uv is not None: capa = me.uv_layers.new(); capa.uv.foreach_set('vector', np.array([uv[l.vertex_index] for l in me.loops], np.float32).ravel())
    return objeto(me, m, padre, liso)


def caja(x, y, z, w, d, h, m, padre=None, b=.02, rot=None, atras=None):
    """caja de cantos suaves: x, y es el centro y z la base. «atras» achica la cara de atrás (los monitores de tubo)."""
    V = [(sx * w / 2, sy * d / 2, sz * h) for sx in (-1, 1) for sy in (-1, 1) for sz in (0, 1)]
    if atras: V = [(vx * atras[0], vy, (vz - h / 2) * atras[1] + h / 2 + atras[2]) if vy > 0 else (vx, vy, vz) for vx, vy, vz in V]
    o = malla(V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, padre, True); o.location = (x, y, z)
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    if b: f = o.modifiers.new('b', 'BEVEL'); f.width = min(b, w * .49, d * .49, h * .49); f.segments = 5; f.harden_normals = True
    return o


def cil(x, y, z, r, h, m, padre=None, eje='z', b=.0, n=72, r2=None):
    P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; r2 = r if r2 is None else r2
    V = [(r * c, r * s, 0) for c, s in P] + [(r2 * c, r2 * s, h) for c, s in P]
    if eje == 'y': V = [(a, -c, b_) for a, b_, c in V]           # sale hacia quien mira
    if eje == 'x': V = [(c, a, b_) for a, b_, c in V]
    C = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    o = malla(V, C, m, padre, True); o.location = (x, y, z)
    if b: f = o.modifiers.new('b', 'BEVEL'); f.width = b; f.segments = 4; f.harden_normals = True; f.limit_method = 'ANGLE'; f.angle_limit = math.radians(50)
    else: o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def teclas(x, y, z, ancho, filas, m, padre, paso=.1, alto=.035, junta=.16):
    """un teclado: cada fila es una lista de anchos (en teclas); los negativos son huecos"""
    V, C = [], []
    for f, fila in enumerate(filas):
        k = ancho / sum(abs(t) for t in fila); cx = x - ancho / 2; cy = y - f * paso
        for t in fila:
            w = abs(t) * k
            if t > 0:
                a, b, c = cx + k * junta / 2, cx + w - k * junta / 2, len(V); y0, y1 = cy - paso * (1 - junta) / 2, cy + paso * (1 - junta) / 2; q = min(.016, k * .12)
                V += [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), (a + q, y0 + q, z + alto), (b - q, y0 + q, z + alto), (b - q, y1 - q * .6, z + alto), (a + q, y1 - q * .6, z + alto)]
                C += [(c, c + 1, c + 5, c + 4), (c + 1, c + 2, c + 6, c + 5), (c + 2, c + 3, c + 7, c + 6), (c + 3, c, c + 4, c + 7), (c + 4, c + 5, c + 6, c + 7)]
            cx += w
    return malla(V, C, m, padre)


def pantalla(w, h, m, padre, x=0, y=0, z=0, curva=0., lado=0.):
    """la cara que se ve, mirando hacia -y; recorta la foto (16:9) a su forma. «lado» corre el recorte."""
    n = 28 if curva else 1; V, U = [], []; a = (w / h) / (16 / 9)
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n; V.append((x + (u - .5) * w, y - curva * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) ** .8, z + v * h))
            U.append((.5 + (u - .5) * a + lado, v) if a < 1 else (u, .5 + (v - .5) / a))
    return malla(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], m, padre, bool(curva), U)


def etiqueta(w, h, archivo, padre, x, y, z, rot=(0, 0, 0)):
    m = bpy.data.materials.new('e'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(archivo, check_existing=True)
    nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .35
    o = malla([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, padre, False, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = (x, y, z); o.rotation_euler = [math.radians(a) for a in rot]; return o


def grupo(giro=0., padre=None, pos=(0, 0, 0), incl=0.):
    e = bpy.data.objects.new('g', None); sc.collection.objects.link(e); e.parent = padre; e.location = pos; e.rotation_euler = (math.radians(incl), 0, math.radians(giro)); return e


FILAS = [[1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7], [1.3, 1.1, 1.1, 6.4, 1.1, 1.1, 1.3, 1.6]]
BEIGE, BEIGE2 = '#d6c9a4', '#bfb18a'


def crt():
    g = grupo(-20); p = mat(BEIGE, .46); q = mat(BEIGE2, .5)
    cil(0, .1, 0, .52, .06, p, g, b=.02); cil(0, .1, .05, .3, .1, q, g, r2=.24)
    caja(0, .62, .17, 1.62, 1.02, 1.26, p, g, .06, atras=(.58, .6, -.02)); caja(0, 0, .14, 1.86, .34, 1.56, p, g, .07)
    caja(0, -.165, .34, 1.56, .03, 1.2, mat('#2a2822', .5), g, .05); pantalla(1.46, 1.1, foto(FONDO, 1.15, .12), g, 0, -.182, .39, .035, -.1)
    for i in range(4): caja(.24 + i * .13, -.175, .205, .085, .03, .045, q, g, .012)
    cil(.8, -.165, .228, .035, .03, q, g, 'y', .006); caja(-.76, -.172, .222, .05, .01, .014, mat('#58e08a', .4, 0, 3.), g, .004)
    for i in range(9): caja(0, .5 + i * .055, 1.316 - i * .0147, .8, .018, .02, mat('#8f8770', .7), g, 0)
    return g


def torre():
    g = grupo(24); p = mat(BEIGE, .45); q = mat(BEIGE2, .5); n = mat('#3a372f', .6)
    caja(0, .1, .03, .86, 1.5, 1.92, p, g, .03); caja(0, -.7, .02, .9, .16, 1.96, p, g, .06)
    for i in range(3): caja(0, -.782, 1.63 - i * .21, .76, .016, .185, q, g, .014)
    caja(0, -.793, 1.70, .66, .006, .012, n, g, 0); caja(.27, -.797, 1.655, .08, .014, .024, p, g, .006); caja(-.29, -.795, 1.66, .02, .006, .012, mat('#ffb648', .4, 0, 2.5), g, 0)
    caja(-.06, -.79, 1.03, .56, .014, .15, q, g, .012); caja(-.06, -.799, 1.10, .46, .006, .02, n, g, 0); caja(.12, -.8, 1.052, .09, .014, .032, p, g, .006)
    cil(.22, -.78, .80, .075, .03, q, g, 'y', .012); cil(.22, -.80, .80, .05, .02, p, g, 'y', .01); cil(.02, -.78, .80, .03, .022, q, g, 'y', .006)
    for i, c in enumerate(('#58e08a', '#ff8d3a')): caja(-.24, -.784, .82 - i * .06, .05, .012, .018, mat(c, .4, 0, 4.), g, .004)
    for i in range(9): caja(0, -.782, .18 + i * .05, .56, .008, .018, n, g, 0)
    for i in range(12): caja(-.432, .14 + i * .05, .5, .006, .02, .9, mat('#a79d84', .7), g, 0)
    return g


def torre_negra():
    g = grupo(-23); p = mat('#1d1f24', .32); q = mat('#0c0d10', .12, 0, 0, Coat_Weight=.6)
    caja(0, .1, .06, .84, 1.42, 1.62, p, g, .025); caja(0, -.66, .05, .86, .12, 1.64, q, g, .05)
    for x in (-.3, .3):
        for y in (-.5, .6): cil(x, y, 0, .06, .07, mat('#08090b', .6), g)
    for i in range(2): caja(0, -.722, 1.42 - i * .19, .74, .012, .165, mat('#15171b', .28), g, .01)
    caja(.27, -.73, 1.46, .09, .012, .022, mat('#3a3d45', .3), g, .005)
    cil(0, -.715, .98, .115, .012, mat('#4aa3ff', .3, 0, 6.), g, 'y'); cil(0, -.722, .98, .1, .018, mat('#22252b', .25, .4), g, 'y', .008)
    for i in range(2): caja(-.13 + i * .15, -.722, .76, .09, .008, .04, mat('#c9ced8', .25, 1.), g, .004); caja(-.13 + i * .15, -.727, .772, .07, .006, .014, mat('#0a0a0c', .5), g, 0)
    for i in range(2): cil(.2 + i * .09, -.718, .78, .024, .01, mat('#6fe0a0' if i else '#ff8fa8', .4), g, 'y')
    V, C = [], []
    for j in range(9):
        for i in range(13):
            c = len(V); a, b = -.3 + i * .05, .16 + j * .052; V += [(a - .017, -.7225, b), (a, -.7225, b - .017), (a + .017, -.7225, b), (a, -.7225, b + .017)]; C.append((c, c + 1, c + 2, c + 3))
    malla(V, C, mat('#34373f', .5), g); return g


def notebook(claro=False):
    """un notebook grueso y viejito, o un netbook blanco"""
    g = grupo(20 if claro else -17); w, d = (1.62, 1.1) if claro else (2.02, 1.36); p = mat('#eceef1', .28, 0, 0, Coat_Weight=.4) if claro else mat('#2b2e35', .42); q = mat('#d4d8de', .4) if claro else mat('#1d1f24', .5); t = mat('#f7f8fa', .45) if claro else mat('#101115', .55); al = .13 if claro else .19
    caja(0, 0, .02, w, d, al, p, g, .055); caja(0, .13, al + .008, w * .93, d * .6, .016, q, g, .012); teclas(0, d * .30, al + .022, w * .9, FILAS, t, g, d * .108, .02, .13)
    caja(0, -d * .315, al + .012, w * .28, d * .2, .012, q, g, .014)
    for s in (-1, 1): caja(s * w * .072, -d * .447, al + .012, w * .13, d * .045, .016, mat('#b9bec7', .3, .7), g, .008)
    for i in range(3): caja(-w * .38 + i * .07, -d * .492, .1, .03, .012, .014, mat(('#58e08a', '#ffb648', '#4aa3ff')[i], .4, 0, 4.), g, .003)
    for i in range(7): caja(-w * .5, -.1 + i * .06, .07, .012, .03, .07, mat('#0c0d10', .6), g, 0)
    e = grupo(0, g, (0, d * .47, al + .03), -17); hh = w * .60; caja(0, .035, 0, w, .075, hh, p, e, .035); caja(0, -.006, .01, w * .965, .02, hh - .02, mat('#0a0b0e', .3) if not claro else mat('#dfe3e8', .3), e, .02)
    a = w * (.80 if claro else .87); pantalla(a, a * 9 / 16, foto(FONDO, 1.2), e, 0, -.0185, (hh - a * 9 / 16) * .56)
    for s in (-1, 1): cil(s * w * .33 - .1, d * .47, al + .035, .045, .2, mat('#6b7079', .3, .8), g, 'x', .01)
    return g


def frente(carpeta, muestras, pct):
    """el notebook de la tarjeta. La pantalla queda negra: en el video va encima la captura de verdad, en el lugar que anota frente.json."""
    import json
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    c = escena(muestras, pct); r = sc.render; r.resolution_x, r.resolution_y = 1500, 1080; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type == 'MESH']
    s = sc.objects['sol']; s.rotation_euler = [math.radians(v) for v in (46, 0, -24)]; s.data.energy = 2.3; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .75
    g = grupo(0); w, d, al, incl = 2.3, 1.5, .15, 15; p = mat('#9ea3ad', .36, .3); q = mat('#7f858f', .45, .2); t = mat('#101114', .6, Specular_IOR_Level=.2); n = mat('#08080a', .5, Specular_IOR_Level=.12)
    caja(0, 0, 0, w, d, al, p, g, .05); caja(0, .14, al - .008, w * .92, d * .6, .016, q, g, .012); teclas(0, d * .32, al + .006, w * .89, FILAS, t, g, d * .108, .02, .13); caja(0, -d * .315, al - .004, w * .27, d * .2, .012, q, g, .014)
    for i in range(3): caja(-w * .4 + i * .07, -d * .497, .07, .03, .012, .014, mat(('#58e08a', '#ffb648', '#4aa3ff')[i], .4, 0, 4.), g, .003)
    e = grupo(0, g, (0, d * .47, al + .02), -incl); hh = w * .625; caja(0, .035, 0, w * .985, .07, hh, p, e, .045); caja(0, -.004, .012, w * .955, .02, hh - .034, n, e, .03)
    a = w * .885; b = a * 768 / 1366; z = (hh - b) * .56; pantalla(a, b, mat('#000000', .3), e, 0, -.016, z); cil(0, -.012, hh - .045, .012, .006, mat('#1d2a3a', .15), e, 'y')
    for s in (-1, 1): cil(s * w * .33 - .13, d * .47, al + .01, .045, .26, mat('#24262c', .4, .4), g, 'x', .012)
    el = math.radians(incl); D = 11.; m = e.matrix_basis @ Vector((0, 0, hh * .287)); c.location = m + Vector((0, -math.cos(el), math.sin(el))) * D; c.rotation_euler = (math.radians(90) - el, 0, 0); c.data.lens = 36 / 3.0 * D; bpy.context.view_layer.update()
    P = [world_to_camera_view(sc, c, e.matrix_world @ Vector((x, -.016, h))) for x, h in ((-a / 2, z + b), (a / 2, z))]; json.dump([round(v, 5) for v in (P[0].x, 1 - P[0].y, P[1].x, 1 - P[1].y)], open(carpeta + '/frente.json', 'w'))
    r.filepath = carpeta + '/frente.png'; bpy.ops.render.render(write_still=True)


def lcd():
    g = grupo(17); p = mat('#cfd3d9', .3, .55); n = mat('#121317', .3)
    caja(0, .12, 0, .98, .62, .045, p, g, .02); caja(0, .2, .03, .22, .1, .62, p, g, .03)
    e = grupo(0, g, (0, .06, .34), -6); caja(0, .03, 0, 1.72, .12, 1.42, p, e, .05); caja(0, -.036, .012, 1.68, .03, 1.396, n, e, .03); pantalla(1.52, 1.2, foto(FONDO, 1.15), e, 0, -.0525, .13, 0, -.1)
    for i in range(5): caja(.36 + i * .075, -.055, .05, .045, .012, .022, mat('#2c2f36', .4), e, .005)
    caja(-.74, -.055, .055, .035, .012, .014, mat('#58e08a', .4, 0, 4.), e, .003); return g


def teclado():
    g = grupo(-14); p = mat(BEIGE, .5); q = mat('#eee7d4', .5); e = grupo(0, g, (0, 0, .05), 5)
    caja(0, 0, 0, 2.5, .92, .09, p, e, .035); r = [[1, -1, 1, 1, 1, 1, -.5, 1, 1, 1, 1, -.5, 1, 1, 1, 1]]
    teclas(-.42, .33, .085, 1.55, r, q, e, .11, .06); teclas(-.42, .18, .085, 1.55, FILAS, q, e, .118, .07)
    teclas(.6, .18, .085, .33, [[1, 1, 1], [1, 1, 1], [-3], [-1, 1, -1], [1, 1, 1]], q, e, .118, .07); teclas(1.0, .18, .085, .4, [[1] * 4, [1] * 4, [1] * 4, [1] * 4, [2, 1, 1]], q, e, .118, .07)
    for i in range(3): caja(.86 + i * .12, .33, .088, .04, .02, .006, mat('#58e08a', .4, 0, 4.), e, 0)
    return g


def mouse():
    g = grupo(152); p = mat(BEIGE, .36); n, U, E = 64, 26, 2.7; osc = mat('#6e6754', .7); AX, AY = .52, .82                  # los botones miran a la cámara: de espaldas parecía un globo
    pot = lambda v: math.copysign(abs(v) ** (2 / E), v); ancho = lambda y: AX * (1 + .04 * y / AY); alto = lambda r, y: .03 + .5 * math.sqrt(max(0, 1 - r * r)) ** .8 * (1 - .34 * y)
    P = lambda r, a: (pot(math.cos(a)) * r * ancho(pot(math.sin(a)) * r * AY), pot(math.sin(a)) * r * AY); lejos = lambda x, y: min(1, (abs(x / ancho(y)) ** E + abs(y / AY) ** E) ** (1 / E))
    V, C = [], []
    for j in range(U + 1):
        r = math.cos(math.pi / 2 * j / U)
        for i in range(n): x, y = P(r, 2 * math.pi * i / n); V.append((x, y, alto(r, y)))
    for j in range(U):
        for i in range(n): C.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    V += [(x, y, 0) for x, y, _ in V[:n]]; k = (U + 1) * n; C += [(k + i, k + (i + 1) % n, (i + 1) % n, i) for i in range(n)]; malla(V, C, p, g, True)
    def raya(puntos, grueso=.012):                             # una junta que sigue la forma
        v, c = [], []
        for i, (x, y) in enumerate(puntos):
            q = puntos[min(i + 1, len(puntos) - 1)]; o = puntos[max(i - 1, 0)]; dx, dy = q[0] - o[0], q[1] - o[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * grueso, dx / l * grueso
            for s in (-1, 1): X, Y = x + s * nx, y + s * ny; v.append((X, Y, alto(lejos(X, Y), Y) + .004))
        for i in range(len(puntos) - 1): c.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        malla(v, c, osc, g)
    raya([(0, .12 + .69 * i / 24) for i in range(25)]); raya([(-.51 + 1.02 * i / 40, .12 - .05 * math.cos((i / 40 - .5) * math.pi)) for i in range(41)])
    cil(-.05, .46, alto(lejos(0, .46), .46) - .075, .12, .10, mat('#5d6068', .5), g, 'x', .02)
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .036; c.bevel_resolution = 6; s = c.splines.new('BEZIER'); P = [(0, .74, .1), (.04, 1.02, .05), (-.42, 1.2, .05), (-.92, .82, .05), (-1.02, .0, .05), (-.7, -.95, .05), (-1.0, -1.7, .05)]; s.bezier_points.add(len(P) - 1)
    for q, v in zip(s.bezier_points, P): q.co = v; q.handle_left_type = q.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('c', c); c.materials.append(mat(BEIGE2, .5)); sc.collection.objects.link(o); o.parent = g; return g


def memoria():
    g = grupo(-12); e = grupo(0, g, (0, .1, .06), -24); v = mat('#12784a', .35); n = mat('#141519', .4); o_ = mat('#e9b650', .25, 1.)
    caja(-.55, 0, 0, 1.24, .045, .12, v, e, .006); caja(.68, 0, 0, .98, .045, .12, v, e, .006); caja(0, 0, .1, 2.34, .045, .62, v, e, .012)
    for i in range(8): x = -1.0 + i * .285 + (.0 if i < 4 else .0); caja(x, -.045, .2, .225, .05, .4, n, e, .01); caja(x - .05, -.072, .5, .08, .004, .016, mat('#8d9099', .6), e, 0); caja(x - .02, -.072, .46, .14, .004, .012, mat('#6b6e77', .6), e, 0)
    for i in range(46):
        x = -1.13 + i * .0505
        if not .06 < x + .02 < .2: caja(x, -.025, .008, .034, .008, .09, o_, e, .003)
    for i in range(26): caja(-1.1 + i * .087, -.026, .65, .03, .012, .02, mat('#c9b78a', .4, .6), e, 0)
    return g


def disco():
    g = grupo(16); e = grupo(0, g, (0, -.2, .1), 32); m = mat('#b9bec6', .32, 1.); q = mat('#8c929c', .36, 1.)
    caja(0, .3, 0, 1.36, 1.92, .3, q, e, .04); caja(0, .3, .29, 1.28, 1.84, .04, m, e, .03); cil(0, .56, .318, .56, .02, m, e, b=.012); cil(0, .56, .33, .2, .016, mat('#dfe3ea', .3, 1.), e, b=.006)
    cil(0, .56, .344, .05, .006, mat('#3a3d44', .5), e)
    for i in range(6): cil(.125 * math.cos(i * math.pi / 3), .56 + .125 * math.sin(i * math.pi / 3), .344, .03, .008, mat('#565b65', .4, .8), e)      # el eje, con sus seis tornillos
    caja(0, -.29, .322, 1.0, .5, .012, mat('#f4f5f7', .5), e, .01); caja(-.33, -.17, .3335, .26, .12, .003, mat('#2f6bff', .5), e, 0)
    for i in range(3): caja(.14 - .02 * i, -.14 - i * .07, .3335, .52 - .1 * i, .022, .003, mat('#9aa0ab', .6), e, 0)
    for i in range(22): caja(-.43 + i * .04, -.44, .3335, .014 if i % 3 else .024, .1, .003, mat('#17181c', .6), e, 0)
    for x in (-.56, .56):
        for y in (-.52, .3, 1.12): cil(x, y, .32, .05, .015, q, e, b=.006)
    return g


def pendrive():
    g = grupo(-26); e = grupo(0, g, (0, -.2, .07), 30); n = mat('#1b1d22', .34); m = mat('#c7ccd4', .22, 1.)
    caja(0, -.3, 0, .74, 1.4, .26, n, e, .1); caja(0, .68, .035, .52, .62, .19, m, e, .015); caja(0, .37, .02, .6, .06, .22, mat('#33363e', .3), e, .02)
    for s in (-1, 1): caja(s * .12, .8, .2255, .1, .12, .003, mat('#0b0c0e', .6), e, 0)
    etiqueta(.56, .56, LOGO, e, 0, -.34, .2615); caja(0, -.86, .1, .12, .012, .05, mat('#ff8d3a', .4, 0, 5.), e, .004); return g


def minipc():
    g = grupo(21); p = mat('#24272d', .3, .35); caja(0, 0, .03, 1.34, 1.34, .42, p, g, .13); caja(0, 0, 0, 1.2, 1.2, .05, mat('#0a0b0d', .6), g, .02)
    etiqueta(.62, .62, LOGO, g, 0, .05, .4515)
    for i in range(2): caja(-.34 + i * .19, -.668, .2, .12, .012, .05, mat('#c9ced8', .25, 1.), g, .004); caja(-.34 + i * .19, -.675, .216, .095, .008, .018, mat('#0a0a0c', .5), g, 0)
    cil(.34, -.662, .225, .055, .02, mat('#0e1013', .3), g, 'y', .008); cil(.34, -.678, .225, .018, .006, mat('#4aa3ff', .3, 0, 8.), g, 'y'); cil(.08, -.664, .225, .022, .012, mat('#0a0a0c', .4), g, 'y'); return g


def cd():
    """un disco grabable: el arcoíris es de los surcos, así que se pinta según el ángulo"""
    g = grupo(0); e = grupo(0, g, (0, .1, .66), 40); n, R = 180, [(.13, .0), (.2, .0), (.36, .0), (1.0, .0)]; V = [(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, .02) for r, _ in R for i in range(n)]
    C = lambda k: [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    m = bpy.data.materials.new('arco'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'; nt.links.new(tc.outputs['Object'], gr.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 2; nt.links.new(gr.outputs[1], mu.inputs[0]); fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(mu.outputs[0], fr.inputs[0]); ra = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(fr.outputs[0], ra.inputs[0])
    E = [(0, '#dfe3ea'), (.16, '#e9edf3'), (.26, '#8fa8ff'), (.36, '#5cc7ff'), (.44, '#74e6b4'), (.52, '#ffe27a'), (.60, '#ff9a5c'), (.68, '#ff6d8f'), (.80, '#e4dff2'), (1, '#dfe3ea')]
    for _ in range(len(E) - 2): ra.color_ramp.elements.new(.5)
    for q, (x, c) in zip(ra.color_ramp.elements, E): q.position = x; q.color = (*lin(c), 1)
    nt.links.new(ra.outputs[0], p.inputs['Base Color']); p.inputs['Metallic'].default_value = .82; p.inputs['Roughness'].default_value = .2; p.inputs['Coat Weight'].default_value = 1.
    malla(V, C(2), m, e, True); malla(V, C(1), mat('#eef0f4', .15, .9), e, True); malla(V, C(0), mat('#d5dae2', .2, .2), e, True)
    borde = [(math.cos(2 * math.pi * i / n) * 1.0, math.sin(2 * math.pi * i / n) * 1.0, z) for z in (0, .02) for i in range(n)]; malla(borde, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat('#c9ced6', .2, .5), e, True); return g


# nombre: (cómo se dibuja, cuánto mide de ancho en el dibujo)
EQUIPOS = {'crt': (crt, 1.), 'torre': (torre, .95), 'notebook': (notebook, 1.08), 'disco': (disco, .92), 'lcd': (lcd, 1.), 'teclado': (teclado, 1.12), 'netbook': (lambda: notebook(True), .98), 'pendrive': (pendrive, .92),
           'torre-negra': (torre_negra, .9), 'mouse': (mouse, .86), 'memoria': (memoria, 1.08), 'minipc': (minipc, .92), 'cd': (cd, .86)}


def escena(muestras, pct):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, pct; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 60; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, .97, .93, 1); b.inputs[1].default_value = .36
    s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); s.data.energy = 2.7; s.data.angle = math.radians(8); s.data.color = (1, .95, .88); sc.collection.objects.link(s); s.rotation_euler = (math.radians(90 - 14), 0, 0)      # baja y de frente: viene del centro del círculo
    for x, y, z, e, t in ((-3.4, -1.2, 4.2, 260, 2.4), (3.2, 1.6, 4.6, 170, 2.)):          # dos paneles, solo para el brillo de los cantos
        a = bpy.data.objects.new('panel', bpy.data.lights.new('p', 'AREA')); a.data.energy = e; a.data.size = t; a.location = (x, y, z); a.visible_diffuse = False; sc.collection.objects.link(a); from mathutils import Vector; a.rotation_euler = (Vector((0, 0, .5)) - a.location).to_track_quat('-Z', 'Y').to_euler()
    piso = malla([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], mat('#ffffff', .9)); piso.is_shadow_catcher = True
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 90; c.data.sensor_width = 36; c.data.sensor_fit = 'HORIZONTAL'; return c


def dibuja(nombre, carpeta, muestras=96, pct=100):
    c = escena(muestras, pct); f, tam = EQUIPOS[nombre]; f(); el = math.radians(40); d = 90 / 36 * 3.05 / tam
    c.location = (0, -d * math.cos(el), d * math.sin(el)); c.rotation_euler = (math.radians(90) - el, 0, 0); c.data.shift_y = .24      # el equipo queda abajo y arriba sobra lugar para la sombra
    sc.render.filepath = os.path.join(carpeta, nombre + '.png'); bpy.ops.render.render(write_still=True); sombra(sc.render.filepath)


def sombra(archivo):
    """la sombra más marcada cerca del equipo y desvanecida hacia arriba (si no, la de la torre se corta en el borde del dibujo)"""
    from PIL import Image
    d = np.asarray(Image.open(archivo).convert('RGBA')).astype(float); a = d[..., 3] / 255; h, w = a.shape; equipo = a > .93; arriba = int(np.argmax(equipo.sum(1) > w * .02)); y = np.arange(h)[:, None]
    f = np.clip(y / max(1, arriba + .10 * h), 0, 1) ** 1.35; lado = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (.16 * w), 0, 1)[None, :]; abajo = np.clip((h - 1 - y) / (.12 * h), 0, 1)
    s = np.clip((a - .045) * 1.75, 0, .72) * f * f * (3 - 2 * f) * lado * abajo; mezcla = np.clip((a - .80) / .13, 0, 1); d[..., 3] = 255 * np.where(d[..., :3].max(2) > 14, a, s * (1 - mezcla) + a * mezcla); Image.fromarray(np.clip(d + .5, 0, 255).astype('uint8')).save(archivo, optimize=True)


if __name__ == '__main__':
    carpeta, cuales = sys.argv[1], sys.argv[2]; os.makedirs(carpeta, exist_ok=True); m = int(sys.argv[3]) if len(sys.argv) > 3 else 96; pct = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    for n in ([*EQUIPOS, 'frente'] if cuales == 'todos' else cuales.split(',')): frente(carpeta, m, pct) if n == 'frente' else dibuja(n, carpeta, m, pct); print('listo', n, flush=True)
