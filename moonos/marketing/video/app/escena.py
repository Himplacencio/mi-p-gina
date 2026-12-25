# Video de la app de MoonOS para Android: las tomas 3D (Blender / Cycles).
#   python escena.py --toma lente|esquina|atras|dia|ronda|abanico|fila|gesto|regalo --pan <pantallas> --sal <cuadros> --t 3.9,4.0,… [--ancho 1080] [--muestras 40]
# Los tiempos son los del video final (124 golpes por minuto). Los cuadros salen con fondo transparente: el fondo y los efectos los pone montar.py.
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as C
from ritmo import T, rejilla, lim, suave, sale, entra, mez, resorte, claves
from celular import mat, luz_plana, grupo, celular, silueta, luna, lin, AN, AL, GR, PW, PH

A = sys.argv[1:]; op = {A[i][2:]: A[i + 1] for i in range(0, len(A) - 1, 2)}
TOMA, PAN, SAL = op['toma'], op.get('pan', ''), op['sal']; os.makedirs(SAL, exist_ok=True); FPS = rejilla(op.get('fps', 60)); random.seed(11); az = np.random.default_rng(11)
LETRA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../android/assets/letra')

bpy.ops.wm.read_factory_settings(use_empty=True); sc = C.sc = bpy.context.scene; r = sc.render; cy = sc.cycles; r.engine = 'CYCLES'; cy.device = 'CPU'
cy.samples = int(op.get('muestras', 40)); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.adaptive_min_samples = 8; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 4; cy.diffuse_bounces = 1; cy.glossy_bounces = 3; cy.transmission_bounces = 0; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False
W = int(op.get('ancho', 1080)); H = int(op.get('alto', W * 16 // 9)); r.resolution_x, r.resolution_y = W, H; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 30
r.use_persistent_data = True; r.threads_mode = 'FIXED' if 'hilos' in op else 'AUTO'; r.threads = int(op.get('hilos', 4)); sc.view_settings.view_transform = 'Standard'; r.use_motion_blur = op.get('estela', '1') == '1'; r.motion_blur_shutter = .5
ESTELA = float(op.get('exposicion', .84 / FPS)) * 2                               # segundos que dura abierto el obturador (x2: cubre medio cuadro de Blender)


# ---------- movimiento ----------
def giro(*pasos):
    """giro(('z', 180), ('y', 20)): se aplican en orden, siempre con los ejes de la escena."""
    q = Quaternion()
    for e, g in pasos: q = Quaternion({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[e], math.radians(g)) @ q
    return q


# ---------- luz de estudio: un cielo dibujado con pantallas de luz, que es lo que se refleja en el metal y el vidrio ----------
def estudio(luces, arriba=.55, abajo=.30, w=768, h=384):
    v, u = np.mgrid[0:h, 0:w]; la = ((v + .5) / h - .5) * np.pi; lo = -((u + .5) / w - .5) * 2 * np.pi; D = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    im = (abajo + (arriba - abajo) * (D[..., 2:3] * .5 + .5)) * np.ones(3)
    for d, (a, b), i, col, bl in luces:
        d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross(d, (0, 0, 1.)); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1., 0, 0]); z = np.cross(x, d); q = D @ d
        s = lambda e, k: np.clip((k - np.abs(e)) / bl + .5, 0, 1); m = s(np.arctan2(D @ x, q), a) * s(np.arctan2(D @ z, q), b) * (q > 0); im = im + (m * m * (3 - 2 * m))[..., None] * i * np.array(lin(col))
    I = bpy.data.images.new('Estudio', w, h, float_buffer=True); p = np.ones((h, w, 4), np.float32); p[..., :3] = im; I.pixels.foreach_set(p.ravel()); I.pack(); mu = bpy.data.worlds.new('Estudio'); sc.world = mu; mu.use_nodes = True; nt = mu.node_tree
    e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = I; nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); return nt.nodes['Background'].inputs[1]
B = '#ffffff'
CLARO = [((-.5, -1, .9), (.55, .35), 2.2, B, .25), ((1, -.35, .1), (.10, .9), 5, B, .08), ((-1, .2, .1), (.12, .9), 4, B, .08), ((.3, 1, .8), (.6, .4), 2.4, B, .3), ((0, .0, 1), (.5, .5), 1.4, B, .3), ((-.42, -1, .62), (.085, .06), 60, B, .02), ((.36, -1, -.40), (.03, .11), 22, '#cfd4ff', .02)]
OSCURO = [((-1, -.25, .15), (.10, 1.), 7, B, .10), ((1, -.10, .2), (.08, 1.), 9, B, .08), ((.1, .3, 1), (.7, .25), 3, '#d9d4ff', .3), ((-.6, -1, .5), (.35, .2), .8, B, .3)]


# ---------- pantallas ----------
IMG = {}
def foto(n):
    """Una imagen de la app: «casa-aurora», «dia-lunes» o «apps@1.25» (el cuadro de ese segundo del clip)."""
    if '@' in n: k, s = n.split('@'); f = os.path.join(PAN, k, '%05d.jpg' % max(1, min(len(os.listdir(os.path.join(PAN, k))), 1 + round(float(s) * FPS))))
    else: f = os.path.join(PAN, n + '.png')
    if f not in IMG: IMG[f] = bpy.data.images.load(f)
    return IMG[f]
def prende(cel, a, b=None, u=0., brillo=1.):
    p = cel['pantalla']; p['a'].image = foto(a); p['b'].image = foto(b or a); p['mezcla'].default_value = u; p['brillo'].default_value = brillo


# ---------- letras ----------
def texto(nombre, palabra, tam, m, padre=None, pos=(0, 0, 0), fuente='medium', grosor=0., bisel=0., lado='LEFT', apretar=.965):
    """Letras 3D que miran hacia la cámara (-y)."""
    c = bpy.data.curves.new(nombre, 'FONT'); c.body = palabra; c.font = bpy.data.fonts.load(os.path.join(LETRA, 'inter-%s.otf' % fuente), check_existing=True); c.size = tam; c.align_x = lado; c.space_character = apretar; c.extrude = grosor; c.bevel_depth = bisel; c.bevel_resolution = 3
    c.materials.append(m); o = bpy.data.objects.new(nombre, c); sc.collection.objects.link(o); o.parent = padre; o.location = pos; o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(90), 0, 0); return o
def ancho(o): bpy.context.view_layer.update(); return max(v[0] for v in o.bound_box) - min(0, min(v[0] for v in o.bound_box))


# ---------- cámara ----------
CAM = bpy.data.objects.new('Cámara', bpy.data.cameras.new('Cámara')); sc.collection.objects.link(CAM); sc.camera = CAM; CAM.rotation_mode = 'QUATERNION'; CAM.data.sensor_fit = 'HORIZONTAL'; CAM.data.sensor_width = 36; CAM.data.clip_start = .01
def mira(desde, hacia, lente=100., rueda=0., foco=None, f=0.):
    d = Vector(hacia) - Vector(desde); CAM.location = desde; CAM.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(rueda)); CAM.data.lens = lente
    CAM.data.dof.use_dof = bool(f)
    if f: CAM.data.dof.aperture_fstop = f; CAM.data.dof.focus_distance = foco or d.length
VIS = 3.6                                                                    # con la cámara a 10 y lente 100, en la pantalla caben 3,6 de ancho y 6,4 de alto
def frente(): mira((0, -10, 0), (0, 0, 0), 100)
MUEVE = [CAM]                                                                # lo que se mueve: se le ponen llaves para la estela


# =====================================================================================================================
def lente():
    """3,87 a 4,60: la O de «Olvida» ya es la lente; las piezas vuelan y se arma la cámara. Después el celular se va lejos."""
    estudio(CLARO); fz = sc.world.node_tree.nodes['Background'].inputs[1]; c = celular('Negro', 'negro', abierto=True, frente=False); g, P = c['g'], c['piezas']; cuerpo = grupo('Cuerpo', g)
    for o in list(g.children):
        if o not in (c['modulo'], cuerpo): o.parent = cuerpo
    c['placa'].parent = cuerpo; c['placa'].location = Vector(c['modulo'].location) + Vector((0, .012, 0)); casa = {n: p.location.copy() for n, p in P.items()}; MUEVE.extend([g, cuerpo, *P.values()]); mx, mz = C.MOD[0], C.MOD[1]; p1 = Vector((mx, 0, mz + C.LENTES[0][0]))
    sale0 = dict(lente1=(.16, -.30, 120), chica=(-.42, .30, 200), luz=(.44, .34, -260))
    def pone(t):
        frente(); k = claves(t, [(3.86, 17), (3.91, 9.5), (4.0, 5.4), (4.16, 3.5), (4.33, 2.75), (4.37, 2.70), (4.45, 1.52), (4.53, 1.42), (4.62, 1.36)]); ro = claves(t, [(3.86, 72), (4.0, 46), (4.08, 32), (4.16, 19), (4.24, 8), (4.34, 0), (4.6, 0)])
        ya = claves(t, [(4.33, 0), (4.40, 0), (4.62, 34)]); q = giro(('z', 180 + ya), ('y', -ro)); d = claves(t, [(3.86, (0, .10)), (4.0, (.12, .55)), (4.16, (-.30, .95)), (4.33, (-.72, 1.18)), (4.37, (-.72, 1.18)), (4.45, (-.33, 1.05)), (4.53, (-.36, 1.02)), (4.62, (-.62, 1.0))])
        g.scale = (k,) * 3; g.rotation_quaternion = q; g.location = Vector((d[0], 0, d[1])) - k * (q @ p1)
        u = 1 - sale(3.94, 4.345, t, 2.2); cuerpo.location = (1.05 * u, 0, -1.15 * u)
        for n, (x, z, s) in sale0.items():
            w = 1 - sale(3.90, 4.30 + (.05 if n == 'luz' else 0), t, 2.4); P[n].location = casa[n] + Vector((x * w, .10 * w, z * w)); P[n].rotation_quaternion = Quaternion((0, 1, 0), math.radians(s * w))
        fz.default_value = claves(t, [(4.33, 1.), (4.40, .45), (4.46, 1.), (4.6, 1.)])
    return pone


def esquina():
    """4,60 a 5,10: el celular negro visto desde muy cerca y muy abajo, casi una silueta."""
    f = estudio([((-1, -.6, .2), (.30, .5), 1.6, B, .5), ((.2, -1, -.4), (.5, .3), .5, B, .4)], .10, .03); c = celular('Negro', 'negro'); g = c['g']; g.rotation_quaternion = giro(('z', 180)); MUEVE.append(g)
    def pone(t):
        u = claves(t, [(4.60, -1.1), (4.66, -.15), (4.72, 0), (5.12, .5)]); p = Vector((.30 - .10 * u, -.60 - .05 * u, -.98 + .10 * u)); mira(p, Vector((-.17 + .05 * u, .0, .50 - .05 * u)), 21, 4 - 9 * u)
    return pone


ARCOS = []
def aro_luz(padre, r0, nombre):
    """El brillo que corre por el borde de la lente."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); uv = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], s.inputs[0])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'ARCTAN2'; nt.links.new(s.outputs[1], a.inputs[0]); nt.links.new(s.outputs[0], a.inputs[1]); b = nt.nodes.new('ShaderNodeMath'); b.operation = 'SUBTRACT'; nt.links.new(a.outputs[0], b.inputs[0]); c = nt.nodes.new('ShaderNodeMath'); c.operation = 'COSINE'; nt.links.new(b.outputs[0], c.inputs[0])
    d = nt.nodes.new('ShaderNodeMapRange'); d.inputs[1].default_value = .15; d.inputs[2].default_value = 1.; d.interpolation_type = 'SMOOTHERSTEP'; nt.links.new(c.outputs[0], d.inputs[0]); e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); so = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[1].default_value = 1.6; nt.links.new(d.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], so.inputs[0])
    o = C.torno(nombre, [(r0 * .845, .0282), (r0 * .80, .0290), (r0 * .77, .0288)], m, 96, padre, uv=lambda v: (v.x / r0, v.z / r0)); ARCOS.append((b.inputs[1], e.inputs[1])); return o


def atras():
    """5,10 a 5,82: la espalda de frente con «Es una sola app» siguiendo la inclinación, y zoom hacia la lente."""
    estudio(CLARO, .60, .34); c = celular('Negro', 'negro'); g = c['g']; MUEVE.append(g); [aro_luz(c['piezas']['lente%d' % i], C.LENTES[i][1], 'Brillo %d' % i) for i in (0, 1)]; aro_luz(c['piezas']['chica'], .05, 'Brillo chico')
    # el cielo que se empieza a reflejar en la espalda
    for n in ('Negro espalda', 'Negro placa', *('Lente %d vidrio' % i for i in (0, 1))):
        m = bpy.data.materials[n]; nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(PAN, 'cielo', '00001.jpg'), check_existing=True); im.name = 'Cielo'; im.extension = 'EXTEND'; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs[1].default_value = (0, .24, 0); mp.inputs[3].default_value = (1, .76, 1); nt.links.new(tc.outputs['Window'], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0])
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(im.outputs[0], bw.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .10; mr.inputs[2].default_value = .75; nt.links.new(bw.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 0; CIELO.append(p.inputs['Emission Strength'])
    L = grupo('Letras', g); L.rotation_quaternion = giro(('z', 180)); negro = luz_plana('Letra', '#0a0a0b'); x = -.47; pal = []
    for w, t0 in (('Es', 5.10), ('una', 5.14), ('sola', 10.75 * T), ('app.', 11 * T)):
        m = luz_plana('Letra ' + w, '#0a0a0b'); o = texto(w, w, .185, m, L, (x, 0, AL / 2 + .085)); x += ancho(o) + .050; pal.append((o, m.node_tree.nodes['Emission'].inputs[0], t0))
    pi = Vector((-C.MOD[0], 0, C.MOD[1] + .075))                             # el punto al que se acerca: entre las dos lentes (ya dado vuelta)
    def pone(t):
        frente(); k = claves(t, [(5.10, 2.18), (5.22, 2.2), (5.36, 2.28), (5.50, 2.35), (5.58, 2.46), (5.66, 3.1), (5.73, 5.2), (5.79, 10.5), (5.84, 17)]); ro = claves(t, [(5.10, 2), (5.20, 1), (5.36, -6), (5.54, -11), (5.62, -18), (5.69, -31), (5.76, -52), (5.84, -75)])
        d = claves(t, [(5.10, (-.60, .52)), (5.36, (-.70, .56)), (5.56, (-.70, .54)), (5.67, (-.26, .30)), (5.76, (0, 0)), (5.84, (0, 0))]); q = giro(('y', -ro)); g.scale = (k,) * 3; g.rotation_quaternion = q @ giro(('z', 180)); g.location = Vector((d[0], 0, d[1])) - k * (q @ pi)
        for o, col, t0 in pal: o.hide_render = t < t0 - 1e-4; v = mez(.78, lin('#0a0a0b')[0], suave(t0, t0 + .07, t)); col.default_value = (v, v, v, 1)
        for i, (a, f) in enumerate(ARCOS): a.default_value = 2.6 - 9.5 * (t - 5.1) + i * 1.9; f.default_value = 1.7 * suave(5.14, 5.24, t) * (1 - .7 * suave(5.6, 5.75, t))
        for i, x in enumerate(CIELO): x.default_value = (.85 if i < 2 else .45) * suave(5.26, 5.62, t)
    return pone
CIELO = []


def dia():
    """5,82 a 7,75: la esquina de arriba del celular contra el cielo que anochece, con «El día, en grande.» pegado al borde."""
    fz = estudio(OSCURO, .30, .16); c = celular('Negro', 'negro'); g = c['g']; MUEVE.append(g); bl = luz_plana('Letra', '#ffffff'); o = texto('Frase', 'El día, en grande.', .136, bl, g, (0, 0, AL / 2 + .040)); o.location.x = AN / 2 - .135 - ancho(o); e = bl.node_tree.nodes['Mezcla'].inputs[0]
    dias = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']; esq = Vector((AN / 2, 0, AL / 2))
    def pone(t):
        frente(); k = claves(t, [(5.80, 1.9), (5.90, 2.72), (6.02, 2.82), (6.4, 2.92), (7.0, 3.04), (7.76, 3.20)]); ro = claves(t, [(5.80, 24), (5.90, -3), (6.02, -7), (6.4, -10.5), (7.0, -12.5), (7.76, -14.5)]); d = claves(t, [(5.80, (1.0, -.2)), (5.90, (1.34, .62)), (6.1, (1.42, .84)), (6.6, (1.50, .98)), (7.76, (1.58, 1.10))])
        q = giro(('z', claves(t, [(5.8, 20), (6.0, 9), (7.76, 5)])), ('y', -ro)); g.scale = (k,) * 3; g.rotation_quaternion = q; g.location = Vector((d[0], 0, d[1])) - k * (q @ esq)
        i = 0 if t < 12.5 * T else min(6, 1 + int((t - 12.5 * T + 1e-6) / (T / 2))); prende(c, 'dia-' + dias[i], brillo=.97); e.default_value = suave(6.0, 6.22, t); o.hide_render = t < 6.0; fz.default_value = claves(t, [(5.8, 1.1), (6.6, .7), (7.6, .4)])
    return pone


def letras(palabra, tam, colores, pos, padre=None, grosor=.012):
    """Una palabra hecha de letras sueltas, para poder hacerlas volar. Devuelve [(letra, su lugar), …]."""
    F = []; x = 0
    for i, l in enumerate(palabra):
        m = mat('Letra %d' % i, colores[i % len(colores)], .5, 0., .80); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[v * .16 for v in lin(colores[i % len(colores)])], 1)
        o = texto('L%d' % i, palabra[:i + 1], tam, m, None, apretar=.97); w1 = ancho(o); o.data.body = l; w0 = ancho(o); o.data.extrude = grosor; g = grupo('G%d' % i, padre); o.parent = g; o.location = (-w0 / 2, grosor, -tam * .27); F.append((g, w1 - w0 / 2)); x = w1
    for g, cx in F: g.location = (pos[0] - x / 2 + cx, pos[1], pos[2])
    return [(g, g.location.copy()) for g, _ in F]


def ronda():
    """7,55 a 11,61: tres celulares giran en rueda («9», «nuevos», «fondos»), la rueda se acuesta y queda un carrusel; al final la cámara pasa entre ellos."""
    fz = estudio(CLARO); cel = [celular('Negro', 'negro'), celular('Lila', 'lila'), celular('Blanco', 'blanco')]; G = [x['g'] for x in cel]; MUEVE.extend(G); D = 4.2
    tinta = '#0a0a0b'; pal = [(texto('9', '9', .82, luz_plana('T9', tinta), None, (0, 0, 0), lado='CENTER'), 17 * T, 18 * T), (texto('nuevos', 'nuevos', .70, luz_plana('Tn', tinta), None, (0, 0, 0), lado='CENTER'), 18 * T, 19 * T)]
    F = letras('fondos', .82, ['#2f62ff', '#10b08c', '#ff7a3d', '#d3222e', '#4f9aa3', '#7a5cf0'], (0, 0, 2.12)); MUEVE.extend(g for g, _ in F); vuelo = [(Vector((az.uniform(-1.6, 1.6) + (i - 2.5) * .75, az.uniform(.2, 1.6), az.uniform(.5, 2.3))), Vector(az.normal(size=3)).normalized(), az.uniform(300, 620)) for i in range(6)]
    lista = ['dunas', 'eclipse', 'cumbre', 'aurora', 'atardecer', 'panal', 'bosque', 'rojo', 'abismo']; golpes = [19, 20, 21, 22]
    def fase(t):
        a = claves(t, [(7.50, -800), (7.75, -560), (8.0, -375), (8.25, -245), (8.55, -140), (8.85, -52), (19 * T, 0), (19 * T + .05, 0)])
        for b in golpes[1:]: a += 120 * claves(t, [(b * T - .10, 0), (b * T + .05, .62), (b * T + .24, 1)])
        return a + 60 * suave(23 * T - .06, 24 * T - .06, t)
    vuel = [(360 * round((fase(8.7) + o + 90) / 360), 360 * round((fase(9.05) + o) / 360)) for o in (0, 120, 240)]          # vueltas enteras de cada uno: así pasa de la rueda al carrusel sin saltos
    def pone(t):
        a0 = fase(t); u = suave(8.42, 9.12, t); v = entra(23 * T - .02, 24 * T + .02, t, 2.2); mira((.02 + .16 * math.sin(math.pi * v), mez(-D, -1.28, v), .10 * u * (1 - v)), (0, 1.5, 0), 42)
        be = 88 * u; R = mez(1.20, 1.30, u); k = mez(.42, 1., suave(8.45, 9.15, t)) * sale(7.45, 7.7, t, 2); cz = mez(0, -.42, u) * (1 - .9 * v)
        for i, g in enumerate(G):
            a = a0 + (0, 120, 240)[i]; q = math.radians(a); p = Vector((R * math.sin(q), 0, R * math.cos(q))); p.rotate(Quaternion((1, 0, 0), math.radians(be))); g.location = p + Vector((0, 0, cz)); g.scale = (k,) * 3; w = 1 - suave(8.30, 9.05, t)
            g.rotation_quaternion = giro(('x', 46 * math.sin(q * .7 + i) * w), ('z', (38 * math.cos(q * .6 + 2 * i)) * w), ('y', (a + 90) * w + vuel[i][0] * (1 - w)), ('z', (a - vuel[i][1]) * (1 - w)))
            n = sum(1 for b in golpes[1:] if t >= b * T - .02); al_frente = (i == {0: 0, 1: 2, 2: 1, 3: 0}[n])
            if t < 9.0: prende(cel[i], 'casa-' + ('dunas', 'atardecer', 'aurora')[i])
            elif al_frente: prende(cel[i], 'cambios@%.5f' % (n * .9 + min(.88, max(0, t - golpes[n] * T - .14))))
            else: prende(cel[i], 'casa-' + lista[(2 * n + 3 + i) % 9])
        for j, (o, a, b) in enumerate(pal): o.hide_render = not (a <= t < b); o.location = (0, 0, (-.27, 1.92)[j]); o.scale = (max(.001, (.7 + .3 * sale(0, .12, t - a) + .10 * (t - a)) * (1 - entra(8.55, 8.67, t, 2) if j == 0 else 1)),) * 3
        for (g, casa), (vel, eje, spin) in zip(F, vuelo):
            s = max(0, t - 21 * T); g.hide_render = t < 19 * T; [setattr(h, 'hide_render', t < 19 * T or t > 11.35) for h in g.children]; e = 1 - math.exp(-3.4 * s); g.location = casa + Vector((vel.x * e, vel.y * e, vel.z * e - 1.5 * s * s)); g.rotation_quaternion = Quaternion(eje, math.radians(spin * e)); g.scale = (max(.001, 1 - .5 * suave(.5, 1.1, s)),) * 3
    return pone


def abanico():
    """11,61 a 14,52: tres celulares cruzados, vistos de canto. Crecen, giran y la cámara pasa rasante sobre las espaldas."""
    fz = estudio(CLARO); cel = [celular('Lila', 'lila'), celular('Negro', 'negro'), celular('Blanco', 'blanco')]; G = [x['g'] for x in cel]; MUEVE.extend(G)
    for i, x in enumerate(cel): prende(x, 'casa-' + ('atardecer', 'aurora', 'eclipse')[i])
    gi = [[(11.6, 4), (12.1, 34), (12.5, 47), (13.0, 57), (13.6, 63), (14.52, 64)], [(11.6, 3), (12.1, 26), (12.5, 35), (13.0, 42), (13.6, 47), (14.52, 48)], [(11.6, 2), (12.1, 18), (12.5, 24), (13.0, 28), (13.6, 32), (14.52, 32)]]
    def pone(t):
        for i, g in enumerate(G): g.rotation_quaternion = giro(('z', -90), ('y', -claves(t, gi[i]))); g.location = (0, (-.42, .02, .46)[i], 0)
        p = claves(t, [(11.60, (0, -60, 1.4)), (11.75, (0, -31, 1.2)), (12.0, (0, -13.5, .9)), (12.5, (0, -7.9, .70)), (13.0, (0, -6.5, .66)), (13.35, (0, -5.6, .74)), (13.62, (.10, -4.1, .92)), (13.86, (.30, -2.4, 1.02)), (14.05, (.46, -1.15, .98)), (14.25, (.62, -.42, .92)), (14.52, (.74, .06, .86))])
        m = claves(t, [(11.60, (0, 0, 0)), (13.35, (0, 0, .02)), (13.62, (0, .1, .10)), (13.86, (.02, .6, .16)), (14.05, (.02, 1.1, .12)), (14.25, (.05, 1.6, .02)), (14.52, (.08, 2.2, -.12))]); mira(p, m, claves(t, [(11.6, 100), (13.35, 88), (13.62, 66), (13.86, 42), (14.05, 32), (14.52, 28)]), claves(t, [(13.3, 0), (13.9, 6), (14.52, 14)]))
        fz.default_value = claves(t, [(13.2, 1), (13.8, .62), (14.5, .50)])
    return pone


def fila():
    """17,42 a 19,36: cinco celulares apilados se abren en fila, con la app en todas sus pantallas; al final la cámara va hacia uno."""
    estudio(CLARO); cel = [celular('C%d' % i, k) for i, k in enumerate(('lila', 'negro', 'negro', 'blanco', 'lila'))]; G = [x['g'] for x in cel]; MUEVE.extend(G)
    def pone(t):
        s = t - 36 * T; e = sale(0, 1.05, s, 3.2); f = suave(18.15, 19.36, t); z = entra(18.35, 19.42, t, 2.2); cx = mez(0, 1.62, suave(18.25, 19.40, t)); mira((cx * mez(1, .97, z), mez(-10, -4.1, z), mez(.0, -.10, z)), (cx, 0, mez(.0, -.12, z)), 100 * mez(1, .80, z)); k = mez(.62, 1.05, sale(-.05, 1.2, s, 3))
        for i, g in enumerate(G):
            j = i - 2; g.location = (j * (mez(.12, .70, e) + .40 * f) * k, (0 if j == 0 else abs(j) * mez(.34, .10, f)) - .3 * (1 - f), -.05 * abs(j) * k * (1 - f)); g.scale = (k,) * 3; g.rotation_quaternion = giro(('z', mez(0, 7, e) * j * .8 * (1 - f) + mez(-10, 6, suave(0, 1.6, s)) * (1 - .4 * f)))
        prende(cel[0], 'apps@%.5f' % max(0, s - .05)); prende(cel[1], 'fondos@%.5f' % (.55 + s)); prende(cel[2], 'casa-atardecer'); prende(cel[3], 'centro@%.5f' % (.35 + s)); prende(cel[4], 'cuenta@%.5f' % (.9 + s))
    return pone


def rompe(cel, n=330):
    """Parte el celular en pedazos (Voronoi): cada uno guarda su trozo de pantalla."""
    borde = [Vector(p) for p in C.contorno(PW, PH, C.RAD - C.BORDE * .9, 2.5, 8)]; pts = [Vector((az.uniform(-PW / 2, PW / 2), az.uniform(-PH / 2, PH / 2))) for _ in range(n)]; oscuro = mat('Canto', (.02, .02, .025), .3, .6); P = []; y = -GR / 2 - .0042
    for p in pts:
        pol = borde
        for q in sorted(pts, key=lambda q: (q - p).length)[1:24]:
            m, d = (p + q) / 2, q - p; sal = []
            for a, b in zip(pol, pol[1:] + pol[:1]):
                fa, fb = (a - m).dot(d), (b - m).dot(d)
                if fa <= 0: sal.append(a)
                if fa * fb < 0: sal.append(a + (b - a) * (fa / (fa - fb)))
            pol = sal
            if len(pol) < 3: break
        if len(pol) < 3: continue
        ce = sum(pol, Vector((0, 0))) / len(pol); k = len(pol); V = [((v.x - ce.x) * .965, y + h, (v.y - ce.y) * .965) for h in (0, .022) for v in pol]; caras = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
        o = C.malla('Pedazo', V, caras, [cel['pantalla']['m'], oscuro], False, None, [0] + [1] * (k + 1), uv=lambda v, ce=ce: ((v.x / .965 + ce.x) / PW + .5, (v.z / .965 + ce.y) / PH + .5)); P.append((o, Vector((ce.x, 0, ce.y))))
    fu, de = C.contorno(AN, AL, C.RAD, 2.5, 10), C.contorno(PW + .02, PH + .02, C.RAD - .024, 2.5, 10); m = bpy.data.materials['Negro marco']; L = len(fu); paso = 1
    # el marco: los lados largos se cortan en trozos
    def corta(a, b, largo=.055): k = max(1, round((b - a).length / largo)); return [a + (b - a) * i / k for i in range(k)]
    fu, de = [Vector(v) for v in fu], [Vector(v) for v in de]; A, B_ = [], []
    for i in range(L): q = corta(fu[i], fu[(i + 1) % L]); A += q; B_ += [de[i] + (de[(i + 1) % L] - de[i]) * j / len(q) for j in range(len(q))]
    for i in range(0, len(A), 1):
        j = (i + 1) % len(A); q = [A[i], A[j], B_[j], B_[i]]; ce = sum(q, Vector((0, 0))) / 4
        if (A[j] - A[i]).length < .004: continue
        V = [((v.x - ce.x) * .94, h, (v.y - ce.y) * .94) for h in (-GR / 2, GR / 2) for v in q]; P.append((C.malla('Trozo', V, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(a, a + 4, (a + 1) % 4 + 4, (a + 1) % 4) for a in range(4)], m, False), Vector((ce.x, 0, ce.y))))
    return P


def gesto():
    """19,36 a 21,29: un celular grande a la derecha, sobre negro; las pantallas pasan una tras otra y al final se rompe en pedazos."""
    fz = estudio(OSCURO, .16, .06); c = celular('Negro', 'negro'); g = c['g']; MUEVE.append(g); TR = 42.5 * T; nac = []; vistas = [('casa-aurora', 0), ('apps@%.5f', .50), ('centro@%.5f', .75), ('fondos@%.5f', 1.25), ('cuenta@%.5f', 1.5), ('casa-atardecer', 0)]
    ped = rompe(c) if any(float(x) >= TR - .06 for x in op['t'].split(',')) else []; pad = grupo('Pedazos'); MUEVE.append(pad)
    for o, ce in ped:
        o.parent = pad; o.rotation_mode = 'QUATERNION'; MUEVE.append(o); r_ = Vector((ce.x, 0, ce.z)); f = r_.normalized() if r_.length > .01 else Vector((0, 0, 1)); nac.append((o, ce, f * az.uniform(.5, 1.9) + Vector((az.normal() * .55, -abs(az.normal()) * .9 + .15, az.normal() * .55)), Vector(az.normal(size=3)).normalized(), az.uniform(120, 560)))
    def pone(t):
        frente(); s = t - 40 * T; i = min(5, int(s / (T / 2))); u = s / (T / 2) - i; n, t0 = vistas[i]; b = 1. if i == 0 and u < .7 else suave(-.02, .30, u) * (1 - .93 * suave(.76, 1., u))
        if t >= TR: b = 1. if t < TR + .035 else claves(t, [(TR + .035, 1.), (TR + .12, .55), (TR + .22, 1.), (TR + .45, .8), (TR + .70, 0)])
        prende(c, n % (t0 + (t - 40 * T - i * T / 2)) if '%' in n else n, brillo=max(.012, b)); k = claves(t, [(19.33, 1.62), (19.6, 1.68), (TR, 1.66), (21.3, 1.15)]); x = claves(t, [(19.33, .80), (TR, .72), (21.3, .10)]); g.location = (x, 0, -.10); g.scale = (k,) * 3; g.rotation_quaternion = giro(('z', claves(t, [(19.33, -34), (19.6, -14), (20.2, -4), (TR, 0)])))
        roto = t >= TR; pad.location = g.location; pad.scale = g.scale; pad.rotation_quaternion = g.rotation_quaternion
        for h in g.children_recursive: h.hide_render = roto
        e = (1 - math.exp(-2.6 * max(0, t - TR - .03))) / 2.6 * 1.55
        for o, ce, v, eje, w in nac: o.hide_render = not roto; o.location = ce + v * e; o.rotation_quaternion = Quaternion(eje, math.radians(w * e * 1.4))
    return pone


def regalo():
    """30,97 a 35,8: el celular con una cinta y un moño, girando despacio. La nieve y las letras se agregan después."""
    estudio([((-1, -.5, .5), (.25, .8), 3.4, '#cfc6ff', .3), ((1, -.25, .1), (.07, 1.), 8, '#ffe9e2', .07), ((.2, .4, 1), (.6, .3), 3, '#bcb0ff', .3), ((-.35, -1, .55), (.10, .07), 30, B, .03), ((.1, -1, .2), (.8, .5), .14, B, .5)], .14, .06); c = celular('Lila', 'lila'); g = c['g']; MUEVE.append(g); prende(c, 'casa-limpia')
    rojo = mat('Cinta', '#c20f2c', .40, 0., Coat_Weight=.12, Coat_Roughness=.25, Sheen_Weight=.5); d = GR / 2 + .010; an = .115; zc = -.18
    def cinta(nombre, eje):
        """Una vuelta de cinta alrededor del celular: a lo alto o a lo ancho."""
        L = (AL if eje == 'z' else AN) / 2 + .010; P = C.contorno(2 * L, 2 * d, .03, 2, 6); V, Q = [], []
        for a, b in P: V += [((-an / 2, b, a) if eje == 'z' else (a, b, zc - an / 2)), ((an / 2, b, a) if eje == 'z' else (a, b, zc + an / 2))]
        n = len(P); Q = [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)]; o = C.malla(nombre, V, Q, rojo, True, g); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .008; s.offset = 1; return o
    cinta('Cinta alta', 'z'); cinta('Cinta ancha', 'x'); M = grupo('Moño', g, (0, -d - .010, zc))
    for s in (-1, 1):
        n = 44; V = []
        for i in range(n + 1): u = i / n * 2 * math.pi; w = .030 + .105 * math.sin(u / 2) ** 1.2; x = s * .20 * (1 - math.cos(u)); V += [(x, -.075 * math.sin(u) - .055 - .02 * math.sin(u / 2), -w + .07 * math.sin(u / 2)), (x, -.075 * math.sin(u) - .055 - .02 * math.sin(u / 2), w + .07 * math.sin(u / 2))]
        o = C.malla('Lazo', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], rojo, True, M); q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = .010; q.offset = 0; o.rotation_mode = 'XYZ'; o.rotation_euler.y = math.radians(-9 * s)
        V = []; n = 16
        for i in range(n + 1): u = i / n; x, z = s * (.02 + .20 * u), -.36 * u; b = .034 + .030 * u; V += [(x - b, -.045 - .035 * math.sin(u * 5), z + (.045 if i == n else 0) * 0 - .02 * u), (x + b, -.045 - .035 * math.sin(u * 5), z + .02 * u)]
        V[-2] = (V[-2][0], V[-2][1], V[-2][2] - .035); o = C.malla('Punta', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], rojo, True, M); q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = .009; q.offset = 0
    nu = C.torno('Nudo', [(max(1e-4, .062 * math.sin(math.pi * i / 16)), -.062 * math.cos(math.pi * i / 16)) for i in range(17)], rojo, 32, M); nu.location = (0, -.062, .0); nu.scale = (.95, .8, 1.05)
    def pone(t):
        frente(); s = t - 64 * T; e = resorte(s + .02, 7.5, .62); k = mez(.50, 1.20, e); g.scale = (k,) * 3; g.location = (0, 0, .36 + .03 * math.sin(s * 1.5)); g.rotation_quaternion = giro(('z', claves(t, [(30.9, -150), (31.5, -40), (32.2, -24), (35.9, 20)])), ('x', 4), ('y', 5 * math.sin(s * .9)))
    return pone


TOMAS = dict(lente=lente, esquina=esquina, atras=atras, dia=dia, ronda=ronda, abanico=abanico, fila=fila, gesto=gesto, regalo=regalo)
if __name__ == '__main__':
    pone = TOMAS[TOMA](); [setattr(o, 'rotation_mode', 'QUATERNION') for o in MUEVE if o.type != 'CAMERA']; [setattr(o.cycles, 'motion_steps', 2) for o in MUEVE if hasattr(o, 'cycles') and o.type in ('MESH', 'CURVE', 'FONT')]
    for t in [float(x) for x in op['t'].split(',')]:
        if 'sigue' in op and os.path.exists(os.path.join(SAL, '%05d.png' % round(t * FPS))): continue           # ya estaba dibujado
        for o in MUEVE:
            if o.animation_data: o.animation_data_clear()
        # la estela: se anota dónde está cada cosa un poco antes y un poco después; Cycles dibuja el recorrido
        antes = {}
        for d in (-1, -.5, 0, .5, 1):
            pone(t + d * ESTELA / 2)
            for o in MUEVE:
                if o.rotation_mode == 'QUATERNION':                              # q y -q son el mismo giro: si cambia el signo, la estela daría una vuelta entera
                    q = o.rotation_quaternion.copy(); q = -q if o.name in antes and antes[o.name].dot(q) < 0 else q; o.rotation_quaternion = antes[o.name] = q
                for pr in ('location', 'scale', 'rotation_quaternion'): o.keyframe_insert(pr, frame=10 + d)
        pone(t)
        for o in MUEVE:
            ac = o.animation_data.action
            for fc in (ac.fcurves if hasattr(ac, 'fcurves') else [f for l in ac.layers for s in l.strips for b in s.channelbags for f in b.fcurves]):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        sc.frame_set(10); r.filepath = os.path.join(SAL, '%05d.png' % round(t * FPS)); bpy.ops.render.render(write_still=True); print('cuadro %.3f' % t, flush=True)
