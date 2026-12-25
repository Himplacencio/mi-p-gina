# El celular 3D del video de la app (Blender / Cycles). Es un modelo propio, sin marca: todo se dibuja aquí con código.
# Medidas: 1 de ancho, 2,144 de alto y 0,105 de grueso. La pantalla mira hacia -y y z es hacia arriba.
import bpy, math, os
import numpy as np
from mathutils import Vector, Quaternion

AN, AL, GR, RAD, BORDE = 1., 2.144, .105, .155, .032                        # ancho, alto, grueso, radio de la esquina y borde de la pantalla
PW, PH = AN - 2 * BORDE, AL - 2 * BORDE                                      # la pantalla: 1080 x 2400
sc = None


def lin(h):
    if not isinstance(h, str): return h
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def mat(nombre, color, rug=.5, metal=0., emi=0., **k):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c = lin(color)
    p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal
    if emi: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = emi
    for q, v in k.items(): p.inputs[q.replace('_', ' ')].default_value = v
    return m


def luz_plana(nombre, color, fuerza=1.):
    """Un color parejo, sin sombras: para las letras. m['alfa'] no hace falta: se mueve la entrada 0 del nodo «Mezcla»."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(color), 1); e.inputs[1].default_value = fuerza
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.name = 'Mezcla'; mx.inputs[0].default_value = 1; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    s = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], s.inputs[0]); return m


def malla(nombre, V, C, mats, liso=True, padre=None, idx=None, uv=None):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in V], [], [tuple(c) for c in C])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if idx is not None: me.polygons.foreach_set('material_index', np.asarray(idx, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), liso))
    if uv is not None:
        capa = me.uv_layers.new(); capa.uv.foreach_set('vector', np.array([uv(me.vertices[l.vertex_index].co) for l in me.loops], np.float32).ravel())
    me.update(); o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o); o.parent = padre; return o


def grupo(nombre, padre=None, pos=(0, 0, 0)):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.parent = padre; e.location = pos; e.rotation_mode = 'QUATERNION'; return e


def contorno(w, h, r, e=2.5, n=22):
    """Rectángulo de esquinas suaves (no un cuarto de círculo: la curva empieza de a poco)."""
    P = []; r = max(1e-4, min(r, w / 2, h / 2))
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); c, s = math.cos(a), math.sin(a)
            P.append((sx * (w / 2 - r) + r * math.copysign(abs(c) ** (2 / e), c), sz * (h / 2 - r) + r * math.copysign(abs(s) ** (2 / e), s)))
    return P


def pieza(nombre, w, h, r, anillos, m, padre=None, tapa0=False, tapa1=False, e=2.5, centro=(0, 0), uv=None, liso=True):
    """Une varios contornos del mismo rectángulo: anillos = [(cuánto se mete, y), …]."""
    V, C = [], []; n = None
    for q, y in anillos:
        P = contorno(w - 2 * q, h - 2 * q, r - q, e); n = len(P); V += [(centro[0] + x, y, centro[1] + z) for x, z in P]
    for j in range(len(anillos) - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; C.append((a, b, b + n, a + n))
    if tapa0: C.append(tuple(range(n))[::-1])
    if tapa1: C.append(tuple(range((len(anillos) - 1) * n, len(anillos) * n)))
    o = malla(nombre, V, C, m, liso, padre, uv=uv)
    if liso: o.data.set_sharp_from_angle(angle=math.radians(38))
    return o


def arco(q0, y0, q1, y1, n=5):
    """Los anillos de un canto redondeado."""
    return [(q0 + (q1 - q0) * (1 - math.cos(math.pi / 2 * i / n)), y0 + (y1 - y0) * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]


def torno(nombre, perfil, mats, seg=96, padre=None, idx=None, uv=None):
    """Gira un perfil [(radio, altura)] alrededor de y: las lentes."""
    V, C, I = [], [], []
    for r, y in perfil: V += [(r * math.cos(2 * math.pi * i / seg), y, r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    for j in range(len(perfil) - 1):
        for i in range(seg): a, b = j * seg + i, j * seg + (i + 1) % seg; C.append((a, b, b + seg, a + seg)); I.append(idx[j] if idx else 0)
    o = malla(nombre, V, C, mats, True, padre, I, uv); o.data.set_sharp_from_angle(angle=math.radians(35)); return o


def luna(R=1., cx=.44, cy=.30, r=.80, n=60):
    """La luna del logo de MoonOS: un círculo menos otro, abierta hacia arriba a la derecha."""
    d = math.hypot(cx, cy); a = (R * R - r * r + d * d) / (2 * d); h = math.sqrt(R * R - a * a); g = math.atan2(cy, cx); al = math.atan2(h, a); be = math.atan2(h, a - d)
    fuera = [(R * math.cos(g + al + (2 * math.pi - 2 * al) * i / n), R * math.sin(g + al + (2 * math.pi - 2 * al) * i / n)) for i in range(n + 1)]
    dentro = [(cx + r * math.cos(g - be - (2 * math.pi - 2 * be) * i / n), cy + r * math.sin(g - be - (2 * math.pi - 2 * be) * i / n)) for i in range(1, n)]
    return fuera + dentro


def silueta(nombre, trazos, m, grosor=.001, bisel=0., padre=None):
    """Figura plana con agujeros: trazos = lista de contornos (x, z). Queda mirando hacia +y."""
    c = bpy.data.curves.new(nombre, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = grosor; c.bevel_depth = bisel; c.bevel_resolution = 3
    for P in trazos:
        s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for q, (x, z) in zip(s.points, P): q.co = (-x, z, 0, 1)              # se ve desde atrás: x va al revés
    c.materials.append(m); o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.parent = padre
    o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(90), 0, math.radians(180)); return o


def circulo(x, z, r, n=72): return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------- materiales ----------
def m_pantalla(nombre, brillo=1., reflejo=1.):
    """La pantalla prendida: muestra una imagen (o la mezcla de dos) y refleja un poco, como vidrio."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Roughness'].default_value = .06
    p.inputs['IOR'].default_value = 1.45 if reflejo else 1.; a, b = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeTexImage'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0
    for x in (a, b): x.interpolation = 'Cubic'; x.extension = 'EXTEND'
    nt.links.new(a.outputs[0], mx.inputs[6]); nt.links.new(b.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = brillo
    return dict(m=m, a=a, b=b, mezcla=mx.inputs[0], brillo=p.inputs['Emission Strength'])


def m_lente(nombre):
    """El vidrio de la lente: anillos oscuros y un brillo azul al centro, según la distancia al centro."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    uv = nt.nodes.new('ShaderNodeTexCoord'); l = nt.nodes.new('ShaderNodeVectorMath'); l.operation = 'LENGTH'; r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(uv.outputs['UV'], l.inputs[0]); nt.links.new(l.outputs['Value'], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = (*lin('#05060f'), 1); e[1].position = 1; e[1].color = (*lin('#050507'), 1)
    for x, c in ((.045, '#070a24'), (.09, '#1c2a88'), (.13, '#101859'), (.165, '#06081f'), (.20, '#030306'), (.33, '#040408'), (.345, '#17181f'), (.365, '#050508'), (.47, '#07070b'), (.485, '#1c1d25'), (.50, '#0b0b10'), (.60, '#060609'), (.70, '#0a0a0f'), (.71, '#22232b'), (.725, '#0c0c11'), (.80, '#050507'), (.86, '#0b0b0f')):
        q = e.new(x); q.color = (*lin(c), 1)
    nt.links.new(r.outputs[0], p.inputs['Base Color']); nt.links.new(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .55; p.inputs['Roughness'].default_value = .35; p.inputs['Specular IOR Level'].default_value = 0
    p.inputs['Coat Weight'].default_value = 1.; p.inputs['Coat Roughness'].default_value = .015; p.inputs['Coat IOR'].default_value = 1.34; p.inputs['Coat Tint'].default_value = (.82, .80, 1, 1); return m


COLORES = {                                                                 # espalda, marco, placa de la cámara, luna, brillo del marco
    'negro': ('#1a1b1f', '#3a3b40', '#6e6f76', '#3c3d44', .26),
    'blanco': ('#e6e7ea', '#b9bbc1', '#d9dade', '#c3c5cb', .20),
    'lila': ('#c3b3f0', '#a797db', '#b7a6ea', '#a08edb', .24),
}


# ---------- el celular ----------
LENTES = [(.215, .125), (-.065, .125)]                                      # altura dentro del módulo y radio de las dos cámaras grandes
MOD = (.255, .602, .36, .80)                                                # centro (x, z) y tamaño del módulo de la cámara


def lente(padre, r, x, z, y0, nombre='Lente', metal='#1c1d21'):
    g = grupo(nombre, padre, (x, y0, z)); a = mat(nombre + ' aro', metal, .28, 1.); v = m_lente(nombre + ' vidrio')
    torno(nombre + ' aro', [(r * .985, -.03), (r, 0), (r, .030), (r * .985, .036), (r * .93, .039), (r * .885, .036), (r * .865, .028), (r * .86, .022)], a, padre=g)
    torno(nombre + ' vidrio', [(max(1e-4, r * .87 * math.cos(math.pi / 2 * i / 14)), .020 + r * .13 * math.sin(math.pi / 2 * i / 14)) for i in range(15)], v, padre=g, uv=lambda c: (c.x / r, c.z / r)); return g


def celular(nombre, color='negro', abierto=False, frente=True):
    """abierto=True deja los agujeros de la cámara a la vista y las piezas sueltas, para la escena en que se arma."""
    esp, mar, pla, lun, br = COLORES[color]; g = grupo(nombre); d = GR / 2; c = .013; r = dict(g=g, piezas={})
    mm = mat(nombre + ' marco', mar, br, 1.); me = mat(nombre + ' espalda', esp, .34, 0., Coat_Weight=.25, Coat_Roughness=.18); mp = mat(nombre + ' placa', pla, .22, .15, Coat_Weight=.5, Coat_Roughness=.10); ne = mat(nombre + ' vidrio negro', (.0016, .0016, .002), .05)
    raya = mat(nombre + ' antena', '#8d8e94' if color == 'negro' else '#8f9096' if color == 'blanco' else '#8a7cc0', .5); ran = mat(nombre + ' ranura', (.004, .004, .005), .5)
    pieza('Marco', AN, AL, RAD, arco(0, -d + c, c, -d)[::-1] + arco(0, d - c, c, d), mm, g)
    # la espalda
    if not abierto: pieza('Espalda', AN, AL, RAD, [(c + .001, d - .002), (c + .003, d + .0015), (c + .009, d + .0035), (c + .02, d + .0042)], me, g, tapa1=True)
    if frente:
        pieza('Vidrio', AN, AL, RAD, [(c + .001, -d + .002), (c + .003, -d - .0015), (c + .008, -d - .0032), (c + .014, -d - .0038)], ne, g, tapa1=True)
        r['pantalla'] = m_pantalla(nombre + ' pantalla'); r['cristal'] = pieza('Pantalla', PW, PH, RAD - BORDE * .9, [(0, -d - .0042), (.004, -d - .0042)], r['pantalla']['m'], g, tapa1=True, liso=False, uv=lambda v: (v.x / PW + .5, v.z / PH + .5))
        zc = PH / 2 - PH * 50 / 2400; o = torno('Cámara de adelante', [(.0165, .0), (.0155, .0008), (1e-4, .0009)], m_lente(nombre + ' frontal'), 40, g, uv=lambda v: (v.x / .0165, v.z / .0165)); o.location = (0, -d - .0052, zc); o.rotation_euler.z = math.pi
    # botones: a la derecha, mirando la pantalla de frente
    for z, l in ((.60, .34), (.235, .20)):
        h = pieza('Ranura', .040, l + .012, .020, [(0, 0), (0, .0008)], ran, g, tapa1=True, e=2); h.rotation_euler.z = math.radians(-90); h.location = (AN / 2, 0, z)
        b = pieza('Botón', .031, l, .0155, [(0, 0), (0, .006), (.0015, .0085), (.005, .0095)], mm, g, tapa1=True, e=2); b.rotation_euler.z = math.radians(-90); b.location = (AN / 2, 0, z)
    # rayas de las antenas
    for sx in (-1, 1):
        for sz in (-1, 1):
            h = pieza('Antena', GR - 2 * c, .013, .001, [(0, 0), (0, .0005)], raya, g, tapa1=True, e=2); h.rotation_euler.z = math.radians(-90 * sx); h.location = (sx * AN / 2, 0, sz * (AL / 2 - .245))
    # conector y parlantes, abajo
    for x, w in ((0, .125),): h = pieza('Conector', w, .036, .018, [(0, 0), (0, .0006)], ran, g, tapa1=True, e=2); h.rotation_euler.x = math.radians(-90); h.location = (x, 0, -AL / 2)
    for i in range(12):
        x = (.13 + .032 * (i % 6)) * (1 if i > 5 else -1); h = pieza('Parlante', .017, .017, .0085, [(0, 0), (0, .0006)], ran, g, tapa1=True, e=2); h.rotation_euler.x = math.radians(-90); h.location = (x, 0, -AL / 2)
    # el módulo de la cámara (visto desde atrás queda arriba a la izquierda)
    mx, mz, mw, mh = MOD; y = d + .004; M = grupo('Módulo', g, (mx, y, mz)); r['modulo'] = M; huecos = [(0, z, q) for z, q in LENTES] + [(.072, -.292, .052), (-.078, -.292, .040)]
    if abierto:
        r['placa'] = silueta('Placa', [contorno(mw, mh, .18, 2.2), *[circulo(x, z, q * 1.02)[::-1] for x, z, q in huecos]], mp, .013, .004, M); r['placa'].location.y = .012
        fondo = silueta('Espalda abierta', [contorno(AN - 2 * c - .002, AL - 2 * c - .002, RAD - c, 2.5), *[circulo(mx + x, mz + z, q * 1.02)[::-1] for x, z, q in huecos]], me, .004, .0, g); fondo.location.y = d - .002; r['fondo'] = fondo
    else: pieza('Placa', mw, mh, .18, [(-.004, -.002), (0, .008), (.0, .016), (.003, .0215), (.009, .024)], mp, M, tapa1=True, e=2.2)
    for i, (z, q) in enumerate(LENTES): r['piezas']['lente%d' % i] = lente(M, q, 0, z, .022, 'Lente %d' % i)
    r['piezas']['chica'] = lente(M, .050, .072, -.292, .012, 'Lente chica'); f = grupo('Luz', M, (-.078, .024, -.292)); r['piezas']['luz'] = f
    torno('Luz aro', [(.041, -.02), (.041, .003), (.038, .0055), (.034, .004)], mm, 48, f); torno('Luz vidrio', [(.036, .003), (.02, .0048), (1e-4, .0052)], mat('Destello', '#fff3d8', .25, 0., .35, Coat_Weight=1.), 48, f)
    # la luna de MoonOS, al medio de la espalda
    L = silueta('Luna', [[(-(x * .125), z * .125) for x, z in luna()]], mat(nombre + ' luna', lun, .16, .35, Coat_Weight=.6), .0006, .0, g); L.location = (0, d + .0046, -.10); r['luna'] = L
    return r
