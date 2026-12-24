"""La bola de vidrio de MoonOS: escena 3D (Blender como módulo: pip install bpy).

python escena.py --tex <texturas> --sal <carpeta> [--desde 0 --hasta 1152 --paso 1] [--t 2.4,9.0] [--ancho 1080] [--muestras 48]

Unidades: la pantalla mide 16 x 9 (x hacia la derecha, y hacia abajo); h es la altura sobre la pantalla.
El video dura 19,2 s (1152 cuadros a 60) y el último cuadro empalma con el primero.
"""
import bpy, bmesh, json, math, os, sys, argparse, time
import numpy as np
from mathutils import Matrix, Vector
A = argparse.ArgumentParser(); AQUI = os.path.dirname(os.path.abspath(__file__))
for a, d in (('--tex', None), ('--sal', '.'), ('--t', ''), ('--desde', 0), ('--hasta', 1152), ('--paso', 1), ('--ancho', 1080), ('--muestras', 48)):
    A.add_argument(a, default=d, type=type(d) if d is not None else str)
A.add_argument('--sin-movimiento', action='store_true'); o = A.parse_args()
FPS, N = 60, 1152

# ---------------------------------------------------------------- tiempo
def lerp(a, b, s): return a + (b - a) * s
def suave(a, b, t): s = min(1, max(0, (t - a) / (b - a))); return s * s * (3 - 2 * s)
def pchip(ks, t):
    from bisect import bisect_right
    T = [k[0] for k in ks]; V = np.array([k[1:] for k in ks], float); i = min(max(bisect_right(T, t) - 1, 0), len(T) - 2)
    d = np.diff(V, axis=0) / np.diff(T)[:, None]; m = np.zeros_like(V); m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(T) - 1): p = d[k - 1] * d[k]; m[k] = np.where(p > 0, 2 * p / np.where(p > 0, d[k - 1] + d[k], 1), 0)
    h = T[i + 1] - T[i]; s = min(1, max(0, (t - T[i]) / h))
    return (2*s**3 - 3*s**2 + 1) * V[i] + (s**3 - 2*s**2 + s) * h * m[i] + (-2*s**3 + 3*s**2) * V[i + 1] + (s**3 - s**2) * h * m[i + 1]

# ---------------------------------------------------------------- cámara (rastreada) y sus corrimientos para MoonOS
CAM = json.load(open(os.path.join(AQUI, 'camara.json'))); F, AL = CAM['foco_px'], CAM['alto_px']; CC = np.array(CAM['cuadros'])
CORRE = [(0, 0), (1.2, 0), (2.4, .40), (3.6, .49), (4.8, .62), (5.3, .60), (6.0, .28), (6.6, .38), (7.8, 0), (19.2, 0)]
def camara(t):
    f = (t % 19.2) * FPS - CAM['primero']; i = int(min(max(math.floor(f), 0), len(CC) - 2)); k = lerp(CC[i], CC[i + 1], f - i)
    c, R = k[:3].copy(), k[3:].reshape(3, 3).copy()
    c[0] += pchip(CORRE, t)[0]                                                        # el dock de MoonOS empieza más a la derecha
    c[1] += .09 * suave(7.6, 8.8, t) * (1 - suave(15.0, 16.4, t))                    # y su panel, más abajo
    return c, R
def a_pantalla(p, t): c, R = camara(t); q = R @ (np.array(p) - c); return np.array([288 + F * q[0] / q[2], 512 + F * q[1] / q[2], q[2]])
def desde_pantalla(u, v, z, t): c, R = camara(t); return c + R.T @ (np.array([(u - 288) / F, (v - 512) / F, 1]) * z)
def al_plano(u, v, h, t): c, R = camara(t); d = R.T @ np.array([(u - 288) / F, (v - 512) / F, 1]); return (c + d * ((-h - c[2]) / d[2]))[:2]

# ---------------------------------------------------------------- medidas
APPS = 'apps archivos cenit steam tienda eclipse luna terminal papelera'.split()
XI = [5.53 + .595 * i for i in range(8)] + [10.47]; YI, LADO, TOPE = 8.60, .485, .275
GOLPES = [2.4, 3.0, 3.6, 3.9, 4.2, 4.8, 5.4, 6.0, 6.6]
R1, R2 = .112, .15
OSC = (13.79, 1.93); CUPULA = .295
def radio(t): return lerp(R1, R2, suave(6.7, 8.2, t)) * (1 - suave(18.06, 18.22, t))
def deslizar(t): return pchip([(9.6, 13.9), (10.2, 13.9), (10.6, 13.95), (11.0, 14.12), (11.4, 14.42), (11.8, 14.82), (12.0, 15.02)], min(max(t, 9.6), 12))[0]
def presion(t):                                                                       # cuánto baja el botón de la luna
    if t < 13.2: return 0
    p = .045 * rebote(t - 13.2) + .02 * rebote(t - 13.62) + .016 * suave(13.2, 13.5, t)
    return p + .075 * suave(14.26, 14.4, t) * (1 - suave(18.2, 18.35, t))
def rebote(s): return 0 if s < 0 else (s / .035 if s < .035 else math.exp(-(s - .035) / .075) * math.cos(20 * (s - .035)))
SALTOS = [(GOLPES[i], GOLPES[i + 1], (XI[i], YI, TOPE), (XI[i + 1], YI, TOPE), 9.6 * (GOLPES[i + 1] - GOLPES[i]) ** 2 / 8) for i in range(8)] + [
    (8.4, 9.0, (14.70, .13, .0), (15.42, .92, .2), .72),
    (9.0, 9.3, (15.42, .92, .2), (15.36, 2.56, .2), .22), (9.3, 9.6, (15.36, 2.56, .2), (13.90, 3.91, .2), .26),
    (12.0, 13.2, (15.02, 3.91, .2), (*OSC, CUPULA), 2.55), (13.2, 13.62, (*OSC, CUPULA), (*OSC, CUPULA), .15), (13.62, 13.86, (*OSC, CUPULA), (*OSC, CUPULA), .035)]
ENTRA = [(1.36, 505, -170, 330), (1.44, 497, 0, 250), (1.52, 402, 200, 178), (1.60, 346, 340, 118), (1.68, 326, 392, 97), (1.76, 314, 416, 90), (1.84, 303, 431, 88), (1.92, 295, 437, 88),
         (2.0, 291, 431, 91), (2.08, 290, 420, 93), (2.16, 286, 416, 93), (2.24, 262, 452, 88), (2.32, 232, 527, 77)]
SALTO = [(6.745, 288, 490, 91), (6.836, 290, 391, 106), (6.93, 290, 348, 124), (7.018, 290, 343, 136), (7.11, 290, 360, 152), (7.2, 290, 386, 172), (7.29, 290, 406, 187), (7.38, 289, 414, 198), (7.47, 288, 418, 209),
         (7.56, 288, 416, 216), (7.65, 288, 409, 216), (7.745, 290, 398, 207), (7.836, 293, 391, 185), (7.927, 292, 386, 155), (8.018, 290, 386, 134), (8.11, 289, 393, 105), (8.2, 288, 411, 79), (8.29, 288, 434, 62)]
def bola(t):
    r = radio(t)
    if 6.6 <= t < 8.4:
        A, B = a_pantalla((XI[8], YI, -(TOPE + radio(6.6))), 6.6), a_pantalla((14.70, .13, -radio(8.4)), 8.4)
        ks = [(6.6, A[0], A[1], math.log(A[2]))] + [(a, b, c, math.log(F * 2 * radio(a) / d)) for a, b, c, d in SALTO] + [(8.4, B[0], B[1], math.log(B[2]))]
        u, v, z = pchip(ks, t); return desde_pantalla(u, v, math.exp(z), t)
    if t < 2.4:
        u, v, z = a_pantalla((XI[0], YI, -(TOPE + R1)), 2.4)
        ks = [(a, b, c, math.log(F * 2 * R1 / d)) for a, b, c, d in ENTRA] + [(2.4, u, v, math.log(z))]
        u, v, z = pchip(ks, max(t, 1.3)); return desde_pantalla(u, v, math.exp(z), t)
    for a, b, p, q, alto in SALTOS:
        if a <= t < b:
            s = (t - a) / (b - a); return np.array([lerp(p[0], q[0], s), lerp(p[1], q[1], s), -(lerp(p[2], q[2], s) + r + 4 * alto * s * (1 - s))])
    if 9.6 <= t < 12.0: return np.array([deslizar(t), 3.91, -(.2 + r)])
    return np.array([*OSC, -(CUPULA - presion(t) + r)])
def r_noche(t): return max(0, t - 14.43) * 24 - .6                                      # hasta dónde llegó la noche…
def r_dia(t): return 78 * max(0, t - 18.42) ** 1.5 - .6                                # …y hasta dónde volvió el día
def noche(t, x, y):                                                                   # 0 = de día, 1 = de noche, en ese punto de la pantalla
    d = math.hypot(x - OSC[0], y - OSC[1]); return suave(-.6, .6, r_noche(t) - d) * (1 - suave(-.6, .6, r_dia(t) - d))
PUNT = [(0 - .35, 380, 480), (0, 313, 535), (.25, 265, 568), (.5, 230, 596), (.75, 215, 605), (1.0, 212, 614)]
_pl = [(a, *al_plano(b, c, .4, max(a, 0))) for a, b, c in PUNT]; _pl[-1] = (1.0, XI[0] - .02, YI - .02); _pl[-2] = (.75, *lerp(np.array(_pl[-1][1:]), np.array(_pl[-3][1:]), .3))
def puntero(t): return pchip(_pl, t if t < 10 else t - 19.2)

# ---------------------------------------------------------------- mallas
def V(x, y, h=0.): return Vector((x - 8, 4.5 - y, h))
bpy.ops.wm.read_factory_settings(use_empty=True); esc = bpy.context.scene; col = esc.collection
def objeto(n, me, mat=None, padre=None):
    ob = bpy.data.objects.new(n, me); col.objects.link(ob)
    if mat: me.materials.append(mat)
    if padre: ob.parent = padre
    return ob
def contorno(w, h, r, n=14):
    p = []
    for cx, cy, a0 in ((w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180), (w/2 - r, -h/2 + r, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p
def anillos(n, L, uv=None, tapa=True):
    """L: lista de (contorno, altura), de abajo hacia arriba; cierra abajo y arriba."""
    bm = bmesh.new(); cap = bm.loops.layers.uv.new('uv'); R = [[bm.verts.new((x, y, h)) for x, y in c] for c, h in L]; m = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(m): bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    if tapa: bm.faces.new(R[-1]); bm.faces.new(R[0][::-1])
    for f in bm.faces:
        f.smooth = True
        if uv:
            for l in f.loops: l[cap].uv = uv(l.vert.co)
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); return me
def losa(n, w, h, alto, r, b, seg=6, uv=None, b0=None):
    b0 = b if b0 is None else b0; L = []; C = lambda i: contorno(w - 2*i, h - 2*i, max(r - i, .002))
    L.append((C(b0 + .004), 0))
    for k in range(seg + 1): a = math.pi / 2 * k / seg; L.append((C(b0 * (1 - math.sin(a))), b0 * (1 - math.cos(a))))
    for k in range(seg + 1): a = math.pi / 2 * k / seg; L.append((C(b * (1 - math.cos(a))), alto - b * (1 - math.sin(a))))
    L.append((C(b + .004), alto)); return anillos(n, L, uv)
def torno(n, perfil, m=112):
    return anillos(n, [([(max(r, 1e-4) * math.cos(2*math.pi*k/m), max(r, 1e-4) * math.sin(2*math.pi*k/m)) for k in range(m)], h) for r, h in perfil])
def plano(n, w, h, uv=((0, 0), (1, 1))):
    me = bpy.data.meshes.new(n); me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
    (a, b), (c, d) = uv; l = me.uv_layers.new(name='uv')
    for i, q in enumerate(((a, b), (c, b), (c, d), (a, d))): l.data[i].uv = q
    return me

# ---------------------------------------------------------------- materiales
class Mat:
    def __init__(s, n): s.m = bpy.data.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.sal = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, tipo, **k):
        x = s.t.nodes.new('ShaderNode' + tipo)
        for a, b in k.items():
            if a.startswith('_'): setattr(x, a[1:], b)
        for a, b in k.items():
            if not a.startswith('_'):
                e = x.inputs[int(a[1:])] if a[0] == 'i' and a[1:].isdigit() else x.inputs[a.replace('__', ' ')]
                if hasattr(b, 'outputs'): b = b.outputs[0]
                if isinstance(b, bpy.types.NodeSocket): s.t.links.new(b, e)
                else: e.default_value = b
        return x
    def img(s, f, color=True, ext='EXTEND', **k):
        im = bpy.data.images.load(os.path.join(o.tex, f), check_existing=True); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
        return s.n('TexImage', _image=im, _interpolation='Cubic' if color else 'Linear', _extension=ext, **k)
    def mezcla(s, f, a, b): 
        x = s.n('Mix', _data_type='RGBA', i0=f); 
        for v, e in ((a, x.inputs[6]), (b, x.inputs[7])):
            if hasattr(v, 'outputs'): v = v.outputs[0]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
            else: e.default_value = v
        return x.outputs[2]
    def fin(s, sh): s.t.links.new(sh.outputs[0], s.sal.inputs[0]); return s.m
brillo = lambda t: pchip([(0, 1.0), (1.4, 1.02), (2.4, 1.36), (6.6, 1.42), (8.4, 1.32), (12.0, 1.30), (13.2, .98), (14.4, .92), (19.2, 1.0)], t)[0]   # la luz sube cuando la cámara mira de lado
glob = lambda t: suave(14.4, 14.75, t) * (1 - suave(18.45, 18.7, t))
ANIM = []                                                                            # (bloque, ruta, índice, función del tiempo)
def anima(sock, f): ANIM.append((sock.id_data, sock.path_from_id('default_value'), -1, f))
def anima_ob(ob, prop, f, n=3):
    for i in range(n): ANIM.append((ob, prop, i, (lambda t, i=i: f(t)[i])))
def valor(m, f): v = m.n('Value'); anima(v.outputs[0], f); return v

def m_pantalla():
    m = Mat('pantalla'); a, b = m.img('pantalla-clara.png'), m.img('pantalla-oscura.png'); g = m.n('NewGeometry')
    def dist(x, y, anim=None):
        v = m.n('VectorMath', _operation='DISTANCE', i0=g.outputs['Position'])
        if anim: 
            c = m.n('CombineXYZ')
            for i in range(2): anima(c.inputs[i], (lambda t, i=i: anim(t)[i]))
            m.t.links.new(c.outputs[0], v.inputs[1])
        else: v.inputs[1].default_value = V(x, y)
        return v.outputs['Value']
    d = dist(*OSC)
    def borde(f): return m.n('MapRange', _interpolation_type='SMOOTHSTEP', i0=m.n('Math', _operation='SUBTRACT', i0=valor(m, f), i1=d), i1=-.6, i2=.6)
    n1, n2 = borde(r_noche), borde(r_dia)
    nn = m.n('Math', _operation='MULTIPLY', i0=n1, i1=m.n('Math', _operation='SUBTRACT', i0=1., i1=n2))
    lejos = m.n('MapRange', _interpolation_type='SMOOTHSTEP', i0=dist(0, 0, lambda t: V(*bola(max(t, 2.4))[:2])), i1=1.6, i2=8.5)
    vi = m.n('Math', _operation='MULTIPLY', i0=lejos, i1=valor(m, lambda t: .62 * suave(2.2, 3.2, t) * (1 - suave(6.3, 7.0, t)) + .22 * suave(13.0, 14.0, t) * (1 - suave(14.5, 15.0, t))))
    luz = m.mezcla(vi, a.outputs[0], (.055, .06, .13, 1)); osc = m.n('VectorMath', _operation='SCALE', i0=b.outputs[0], Scale=valor(m, lambda t: lerp(.25, .37, suave(15.1, 16.5, t))))
    c = m.mezcla(nn, luz, osc)
    em = m.n('Emission', Color=c, Strength=m.n('MapRange', i0=nn, i1=0., i2=1., i3=.34, i4=.9)); di = m.n('BsdfDiffuse', Color=c)
    return m.fin(m.n('AddShader', i0=em, i1=di))
def sombra_clara(m, sh, tinte):
    lp = m.n('LightPath'); return m.n('MixShader', i0=lp.outputs['Is Shadow Ray'], i1=sh, i2=m.n('BsdfTransparent', Color=(*tinte, 1)))
def m_vidrio(n, color, sombra, ior=1.45, rug=0., enciende=None, borde=0):
    m = Mat(n); p = m.n('BsdfPrincipled', Roughness=rug, IOR=ior); p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Transmission Weight'].default_value = 1
    if borde: p = m.n('AddShader', i0=p, i1=m.n('Emission', Color=(.72, .76, 1, 1), Strength=m.n('Math', _operation='MULTIPLY', i0=m.n('Math', _operation='POWER', i0=m.n('LayerWeight', Blend=.5).outputs['Facing'], i1=9.), i1=borde)))
    x = sombra_clara(m, p, sombra)
    if enciende: x = m.n('MixShader', i0=valor(m, enciende), i1=x, i2=m.n('Emission', Color=(1, .99, .965, 1), Strength=m.n('MapRange', i0=m.n('LayerWeight', Blend=.45).outputs['Facing'], i1=0., i2=1., i3=1.12, i4=.62)))
    return m.fin(x)
def m_tecla(n, x, y):
    m = Mat('tecla-' + n); c = m.img(f'tecla-{n}.png'); gris = m.n('RGBToBW', i0=c); v = valor(m, lambda t: noche(t, x, y))
    k = m.mezcla(v, c, m.n('CombineColor', i0=gris, i1=gris, i2=gris)); k = m.mezcla(m.n('Math', _operation='MULTIPLY', i0=v, i1=.45), k, (0, 0, 0, 1))
    b = m.n('Bump', Strength=.75, Distance=.02, Height=m.img(f'alto-{n}.png', False))
    p = m.n('BsdfPrincipled', Roughness=.42, Normal=b); m.t.links.new(k, p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value = .35
    e = m.n('Emission', Color=k, Strength=.16); return m.fin(m.n('AddShader', i0=p, i1=e))
def m_papel(n, f0, f1=None, cambia=None, fuerza=1., sube=None):
    m = Mat(n); a = m.img(f0, ext='CLIP'); c, al = a.outputs[0], a.outputs[1]; fuerza = valor(m, lambda t, f=fuerza: f * (1 - .3 * glob(t)))
    if f1:
        b = m.img(f1, ext='CLIP'); v = valor(m, cambia); c = m.mezcla(v, c, b.outputs[0])
        x = m.n('Mix', _data_type='FLOAT', i0=v); m.t.links.new(al, x.inputs[2]); m.t.links.new(b.outputs[1], x.inputs[3]); al = x.outputs[0]
    if sube: al = m.n('Math', _operation='MULTIPLY', i0=al, i1=valor(m, sube)).outputs[0]
    return m.fin(m.n('MixShader', i0=al, i1=m.n('BsdfTransparent'), i2=m.n('Emission', Color=c, Strength=fuerza)))
def m_liso(n, color, em, rug=.35):
    m = Mat(n); p = m.n('BsdfPrincipled', Roughness=rug); p.inputs['Base Color'].default_value = (*color, 1); return m.fin(m.n('AddShader', i0=p, i1=m.n('Emission', Color=(*color, 1), Strength=em)))

# ---------------------------------------------------------------- armado
c0 = contorno(16, 9, .16); uvp = lambda c: (c.x / 16 + .5, c.y / 9 + .5)
objeto('pantalla', anillos('pantalla', [(contorno(15.98, 8.98, .15), -.05), (contorno(15.98, 8.98, .15), -.004), (c0, 0), (contorno(15.99, 8.99, .155), 0.0001)], uvp), m_pantalla())
vd = m_vidrio('vidrio-dock', (.95, .96, .99), (.86, .87, .92))
d = objeto('dock', losa('dock', 5.72, .70, .115, .20, .045), vd); d.location = V(8, 8.61, .02)
sep = objeto('separador', losa('separador', .014, .42, .012, .006, .003), m_liso('sep', (.35, .34, .5), .1)); sep.location = V(10.075, YI, .134)
def tiene(t, i): return LADO
for i, n in enumerate(APPS):
    uv = lambda c: (min(max(c.x / (LADO * 1.01) + .5, .012), .988), min(max(c.y / (LADO * 1.01) + .5, .012), .988))
    ob = objeto('tecla-' + n, losa('tecla-' + n, LADO, LADO, .20, .135, .045, uv=uv, b0=.02), m_tecla(n, XI[i], YI))
    anima_ob(ob, 'location', lambda t, i=i: V(XI[i], YI, TOPE - .20 - .055 * rebote(t - GOLPES[i])))
    if n in ('archivos', 'steam', 'luna'): pt = objeto('punto', losa('punto', .036, .036, .006, .017, .002), m_liso('punto', (.05, .04, .12), .0)); pt.location = V(XI[i], 8.905, .1345)

# panel de control: cada pieza cuelga de un vacío para que brote
ABRE, CIERRA = 8.49, 18.02
vp = m_vidrio('vidrio-panel', (.80, .82, .92), (.74, .75, .83)); vc = m_vidrio('vidrio-cupula', (.93, .94, .985), (.70, .71, .80))
vl = m_vidrio('vidrio-luna', (.93, .94, .985), (.70, .71, .80), enciende=lambda t: suave(14.40, 14.48, t) * (1 - suave(18.0, 18.2, t)))
X0, Y0, PW, PH = 13.4, .2, 2.6, 4.4
def brote(t, orden): 
    a = min(1, max(0, (t - ABRE - .035 * orden) / .30)); s = 1 - (1 - a) ** 3; s = s + .10 * math.sin(math.pi * a) * (1 - a) * 2.2
    return max(.0005, s * (1 - suave(CIERRA + .02 * (7 - orden), CIERRA + .22, t)))
def pieza(n, x, y, orden, inclina=None):
    e = bpy.data.objects.new('p-' + n, None); col.objects.link(e)
    def pos(t): s = brote(t, orden); return V(lerp(14.8, x, s), lerp(.35, y, s), .0)
    anima_ob(e, 'location', pos); anima_ob(e, 'scale', lambda t: (brote(t, orden),) * 3)
    return e
def calco(n, e, x, y, w, h, z, cambia=None):
    u0, u1, v0, v1 = (x - w/2 - X0) / PW, (x + w/2 - X0) / PW, 1 - (y + h/2 - Y0) / PH, 1 - (y - h/2 - Y0) / PH
    ob = objeto('calco-' + n, plano('calco-' + n, w, h, ((u0, v0), (u1, v1))), m_papel('calco-' + n, 'panel-0.png', 'panel-1.png' if cambia else None, cambia, 1.05), e); ob.location = (0, 0, z); return ob
B0, G = .075, .125                                                                    # base y grosor de las losas
HUNDE = {'musica': 9.0, 'molestar': 9.3, 'sonido': 9.6}
mc = Mat('luz-junta'); _c = mc.img('junta.png', False, 'CLIP'); mc.fin(mc.n('MixShader', i0=mc.n('Math', _operation='MULTIPLY', i0=_c, i1=valor(mc, lambda t: .72 * (1 - .85 * suave(14.4, 14.6, t)))), i1=mc.n('BsdfTransparent'), i2=mc.n('Emission', Color=(1, .99, 1, 1), Strength=1.04)))
def junta(n, e, w, h, dx, dy):
    ob = objeto('junta-' + n, plano('junta-' + n, w, h), mc.m, e); ob.location = (dx, dy, .004); ob.visible_transmission = ob.visible_glossy = ob.visible_shadow = ob.visible_diffuse = False
def losita(n, x0, x1, y0, y1, r, orden, cambia=None):
    x, y = (x0 + x1) / 2, (y0 + y1) / 2; e = pieza(n, x, y, orden); r = min(r, (y1 - y0) / 2 - .002); ob = objeto(n, losa(n, x1 - x0, y1 - y0, G, r, min(.05, r * .3)), vp, e); ob.location = (0, 0, B0)
    junta(n, e, (x1 - x0) * .93, min(.26, (y1 - y0) * .8), .03, -(y1 - y0) * .5 + .045); ca = calco(n, e, x, y, x1 - x0, y1 - y0, B0 + G + .002, cambia); return e, ob, ca
W0, W1, M0, M1 = 13.5, 14.70, 14.80, 15.92
losita('wifi', W0, W1, .30, .82, .26, 0); losita('bt', W0, W1, .94, 1.46, .26, 1)
em, _, _ = losita('musica', M0, M1, .30, 1.46, .16, 0, lambda t: 1. if t >= 9.0 else 0.)
losita('avion', M0 - .1, M1, 1.67, 2.19, .26, 2); en, _, _ = losita('molestar', M0 - .1, M1, 2.32, 2.84, .26, 3, lambda t: suave(9.3, 9.38, t))
losita('brillo', W0, M1, 2.95, 3.47, .16, 4); es, _, _ = losita('sonido', W0, M1, 3.58, 4.10, .16, 5); losita('editar', 13.98, 15.42, 4.22, 4.46, .12, 6)
for e, t0, f in ((em, 9.0, 1), (en, 9.3, 1), (es, 9.6, .7)):
    # se hunden un poco cuando les cae la bola (los tres últimos canales de escala siguen siendo del brote)
    ANIM[:] = [a for a in ANIM if not (a[0] is e and a[1] == 'location' and a[2] == 2)]; ANIM.append((e, 'location', 2, (lambda t, t0=t0, f=f: -.035 * f * rebote(t - t0))))
# la losa del sonido hace de palanca y lanza la bola
def palanca(t): return 0 if t < 11.96 else -math.radians(8.5) * math.exp(-max(0, t - 12.06) / .16) * math.cos(11 * max(0, t - 12.06)) * suave(11.96, 12.06, t)
ANIM.append((es, 'rotation_euler', 1, palanca)); bl = m_liso('blanco', (.96, .955, 1), .55)
def barra(n, e, xc, y, x0, fin, perilla=None):
    b = objeto('barra-' + n, losa('barra-' + n, 1, .042, .022, .02, .006), bl, e); f = lambda t: fin(t) - x0
    ANIM.append((b, 'scale', 0, f)); ANIM.append((b, 'location', 0, lambda t: x0 + f(t) / 2 - xc)); b.location.y, b.location.z = -.07, B0 + G + .002
    if perilla: p = objeto('perilla', losa('perilla', .17, .11, .06, .054, .024), bl, e); p.location.y, p.location.z = b.location.y, B0 + G + .001; ANIM.append((p, 'location', 0, lambda t: fin(t) - xc))
eb = bpy.data.objects['p-brillo']; XC = (W0 + M1) / 2
barra('brillo', eb, XC, 3.13, 13.88, lambda t: 14.98); barra('sonido', es, XC, 3.76, 13.88, lambda t: deslizar(t) + .27 + .02 * suave(12, 12.2, t), True)
perfil = [(.0001, 0), (.10, 0), (.158, .003)] + [(.158 + .097 * math.sin(a), .088 - .085 * math.cos(a)) for a in np.linspace(.25, math.pi / 2, 10)] + [(.255 * math.cos(a) ** .82, .088 + .152 * math.sin(a)) for a in np.linspace(.1, math.pi / 2 - .03, 22)] + [(.0001, .24)]
for n, x, y, k in (('luna', *OSC, 2), ('candado', 14.41, 1.93, 2), ('pantallas', 13.79, 2.58, 3), ('apagar', 14.41, 2.58, 3)):
    e = pieza(n, x, y, k); ob = objeto(n, torno(n, perfil), vl if n == 'luna' else vc, e); ob.location = (0, 0, .055); ca = calco(n, e, x, y, .36, .36, .22)
    junta(n, e, .35, .25, .02, -.125)
    if n == 'luna': ANIM.append((ob, 'location', 2, lambda t: .055 - presion(t))); ANIM.append((ca, 'location', 2, lambda t: .22 - presion(t)))

# bola, puntero, luces, cámara
bo = objeto('bola', None or bpy.data.meshes.new('bola'), None); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=1)
for f in bm.faces: f.smooth = True
bm.to_mesh(bo.data); bm.free(); bo.data.materials.append(m_vidrio('vidrio-bola', (.985, .99, 1), (.62, .63, .72), 1.45, borde=.30))
def pb(t): x, y, z = bola(t); return V(x, y, -z)
anima_ob(bo, 'location', pb); anima_ob(bo, 'scale', lambda t: (max(radio(t), .0004) if 1.36 < t < 18.21 else .0004,) * 3)
pu = objeto('puntero', plano('puntero', .66, .66), m_papel('puntero', 'puntero.png', fuerza=1., sube=lambda t: (1 - suave(1.26, 1.36, t)) if t < 10 else suave(18.72, 18.86, t)))
def ppu(t): x, y = puntero(t); return V(x + .19, y + .26, .42)
anima_ob(pu, 'location', ppu); anima_ob(pu, 'scale', lambda t: (1 - .2 * suave(1.08, 1.17, t) * (1 - suave(1.2, 1.28, t)),) * 3); pu.visible_shadow = False
def luz(n, tipo, pos, mira, e, tam, color=(1, 1, 1)):
    l = bpy.data.lights.new(n, tipo); l.color = color
    if tipo == 'AREA': l.size = tam
    ob = bpy.data.objects.new(n, l); col.objects.link(ob); ob.location = pos; ob.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); ANIM.append((l, 'energy', -1, e)); ob.visible_glossy = ob.visible_transmission = False; return ob
luz('principal', 'AREA', (-7, 8.5, 12), (2, 0, 0), lambda t: 1560 * brillo(t) * (1 - .9 * glob(t)), 1.9)
luz('relleno', 'AREA', (9, -9, 9), (2, 0, 0), lambda t: 260 * (1 - .7 * glob(t)), 5, (.86, .88, 1))
lam = bpy.data.lights.new('lampara', 'POINT'); lam.shadow_soft_size = .16; lam.color = (1, .97, .9); lo = bpy.data.objects.new('lampara', lam); col.objects.link(lo); lo.location = V(*OSC, .42); lo.visible_glossy = lo.visible_transmission = False
ANIM.append((lam, 'energy', -1, lambda t: 7.5 * suave(14.40, 14.5, t) * (1 - suave(18.0, 18.2, t))))
w = bpy.data.worlds.new('m'); esc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
mx.inputs[6].default_value = (.0045, .006, .017, 1); mx.inputs[7].default_value = (0, 0, 0, 1); W = Mat.__new__(Mat); W.t = nt; ge = W.n('TexCoord').outputs['Generated']; sep3 = W.n('SeparateXYZ', i0=ge)
hor = W.n('MapRange', _interpolation_type='SMOOTHSTEP', i0=W.n('Math', _operation='ABSOLUTE', i0=sep3.outputs[2]), i1=0., i2=.75, i3=2.0, i4=1.25)
fr = W.n('MapRange', _interpolation_type='SMOOTHSTEP', i0=W.n('Math', _operation='ABSOLUTE', i0=W.n('Math', _operation='SUBTRACT', i0=sep3.outputs[1], i1=W.n('Math', _operation='MULTIPLY', i0=sep3.outputs[0], i1=.35))), i1=.05, i2=.12, i3=1.5, i4=0.)
fz = W.n('Math', _operation='ADD', i0=hor, i1=W.n('Math', _operation='MULTIPLY', i0=fr, i1=W.n('MapRange', i0=sep3.outputs[2], i1=.25, i2=.5)))
rep = W.img('clara-chica.png', ext='MIRROR', Vector=W.n('VectorMath', _operation='MULTIPLY_ADD', i0=ge, i1=(1.1, .9, 0), i2=(.55, .5, 0)))
tono = W.n('Mix', _data_type='RGBA', _blend_type='MULTIPLY', i0=1.); nt.links.new(rep.outputs[0], tono.inputs[6]); nt.links.new(mx.outputs[2], tono.inputs[7]); nt.links.new(tono.outputs[2], bg.inputs[0])
cam_ = W.n('Math', _operation='MAXIMUM', i0=lp.outputs['Is Camera Ray'], i1=lp.outputs['Is Diffuse Ray']); nt.links.new(cam_.outputs[0], mx.inputs[0]); nt.links.new(fz.outputs[0], bg.inputs[1]); nt.links.new(mx.outputs[2], bg.inputs[0])
def cielo(t): return max(.10 * suave(2.3, 2.6, t) * (1 - suave(6.7, 6.9, t)), suave(8.6, 8.95, t) * (1 - .93 * suave(12.02, 12.2, t) * (1 - suave(12.9, 13.15, t))) * (1 - .94 * suave(14.4, 14.55, t)) * (1 - suave(18.1, 18.4, t)))
for _i, _v in enumerate(((.0045, .36), (.006, .37), (.017, .50))): ANIM.append((nt, 'nodes["%s"].inputs[6].default_value' % mx.name, _i, (lambda t, v=_v: lerp(v[0], v[1], cielo(t)))))
ca = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', ca); col.objects.link(co); esc.camera = co
ca.sensor_fit = 'VERTICAL'; ca.sensor_height = 36; ca.lens = F / AL * 36; ca.clip_start = .02; ca.dof.use_dof = True; ca.dof.aperture_fstop = ca.lens / 1000 / .064
co.rotation_mode = 'QUATERNION'; M = np.diag([1., -1., -1.]); _q = {}
def giro(t):
    c, R = camara(t); q = Matrix((M @ R.T @ np.diag([1., -1., -1.])).tolist()).to_quaternion(); r = _q.get('u')
    if r and q.dot(r) < 0: q.negate()
    _q['u'] = q; return q
anima_ob(co, 'location', lambda t: V(camara(t)[0][0], camara(t)[0][1], -camara(t)[0][2])); anima_ob(co, 'rotation_quaternion', giro, 4)
def foco(t):
    z = lambda p: (camara(t)[1] @ (np.array(p) - camara(t)[0]))[2]
    s = suave(1.38, 1.62, t) * (1 - suave(15.2, 16.2, t)); lejos = z((8, 5.5, 0)); return max(.3, 1 / lerp(1 / lejos, 1 / z(bola(t)), s) if s else lejos)
ANIM.append((ca.dof, 'focus_distance', -1, foco))

# ---------------------------------------------------------------- render
r = esc.render; r.engine = 'CYCLES'; r.fps = FPS; r.resolution_x, r.resolution_y = o.ancho, round(o.ancho * 16 / 9); r.resolution_percentage = 100
c = esc.cycles; c.device = 'CPU'; c.samples = o.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 14; c.transmission_bounces = 14; c.glossy_bounces = 4; c.diffuse_bounces = 1; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
esc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 30
r.use_motion_blur = not o.sin_movimiento; r.motion_blur_shutter = .5; r.use_persistent_data = True
def pon(cuadros):
    for bl, ruta, i, f in ANIM:
        dueno, prop = (bl, ruta) if '.' not in ruta and '[' not in ruta else (bl.path_resolve(ruta.rsplit('.', 1)[0]), ruta.rsplit('.', 1)[1])
        for k in cuadros:
            v = float(f((k % N) / FPS))
            if i < 0: setattr(dueno, prop, v)
            else: getattr(dueno, prop)[i] = v
            dueno.keyframe_insert(prop, index=i, frame=k)
FR = [round(float(x) * FPS) for x in o.t.split(',')] if o.t else list(range(o.desde, o.hasta, o.paso))
os.makedirs(o.sal, exist_ok=True); t0 = time.time()
if o.t: K = sorted({k + d for k in FR for d in (-1, 0, 1)})
else: K = range(FR[0] - 1, FR[-1] + 2)
pon(K); print(f'animación: {len(ANIM)} canales, {time.time() - t0:.1f} s', flush=True)
for k in FR:
    t1 = time.time(); esc.frame_set(k); r.filepath = os.path.join(o.sal, f'{k:04d}.png'); bpy.ops.render.render(write_still=True); print(f'cuadro {k} ({k / FPS:.2f} s): {time.time() - t1:.1f} s', flush=True)
