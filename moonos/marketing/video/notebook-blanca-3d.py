# Notebook plateada sobre fondo blanco (Blender / Cycles), para el video «MoonOS de cerca».
# Renderiza la notebook con la pantalla apagada y guarda dónde caen las 4 esquinas de la pantalla
# en cada cuadro (esquinas.json). Después montar-cerca.py pone la grabación de MoonOS encima, en
# perspectiva: así se puede cambiar lo que se ve en la pantalla sin volver a renderizar.
# Tomas: frente (quieta), giro (de 3/4 a frente, 24 cuadros), lado (desde la izquierda, quieta) y de cerca:
# abajo, cerca_izq y cerca_der.
# Uso: python notebook-blanca-3d.py -- <salida/> [--muestras 64] [--porcentaje 100] [--tomas frente,giro,lado]
import bpy, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index('--') + 1:]
salida = args[0]
op = {args[i][2:]: args[i + 1] for i in range(1, len(args) - 1, 2) if args[i].startswith('--')}
tomas = op.get('tomas', 'frente,giro,lado,abajo,cerca_izq,cerca_der').split(',')
os.makedirs(salida, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = int(op.get('muestras', 64))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(op.get('porcentaje', 100))
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = True          # fondo transparente: el blanco se pone al montar
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'


def principled(nombre, color, metal=0.0, rugoso=0.4):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rugoso
    return m


aluminio = principled('Aluminio', (.74, .75, .77), 1.0, .26)
negro = principled('Teclas', (.02, .02, .025), 0.0, .55)
marco = principled('Marco', (.003, .003, .004), 0.0, .35)
touch = principled('Trackpad', (.74, .75, .77), 1.0, .2)
bisagra = principled('Bisagra', (.08, .08, .09), .8, .3)
apagada = principled('Pantalla apagada', (.01, .01, .012), 0.0, .05)


def caja(nombre, centro, tam, mat, bisel=.02, padre=None, seg=4, radio=0, eje=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro)
    o = bpy.context.object; o.name = nombre; o.scale = tam
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if radio:
        peso = o.data.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
        for e in o.data.edges:
            a, b = (o.data.vertices[i].co for i in e.vertices)
            otros = [k for k in range(3) if k != eje]
            peso.data[e.index].value = 1.0 if all(abs(a[k] - b[k]) < 1e-6 for k in otros) else 0.0
        r = o.modifiers.new('esquinas', 'BEVEL'); r.width = radio; r.segments = 12; r.limit_method = 'WEIGHT'
    if bisel:
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = bisel; b.segments = seg; b.limit_method = 'ANGLE'
        o.modifiers.new('normales', 'WEIGHTED_NORMAL')
    bpy.ops.object.shade_smooth()
    if padre: o.parent = padre
    return o


# estudio blanco: suelo que se funde con el fondo, sombra suave
blanco = principled('Estudio', (1, 1, 1), 0, .9)
suelo = caja('Suelo', (0, 0, -.05), (80, 80, .1), blanco, 0)
suelo.is_shadow_catcher = True             # solo la sombra
G = .09
caja('Base', (0, 0, G / 2), (3.1, 2.15, G), aluminio, .025, seg=5, radio=.16)
caja('Hueco del teclado', (0, .4, G + .0005), (2.7, 1.0, .006), negro, .01)
anchos = [[1] * 14, [1] * 14, [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7], [1] * 3 + [1.3, 5.2, 1.3] + [1] * 4]
u, alto, sep = .17, .14, .026
for fila, fa in enumerate(anchos):
    total = sum(fa) * u + (len(fa) - 1) * sep
    x = -total / 2; y = .8 - fila * (alto + sep) - (.03 if fila == 0 else 0)
    for a in fa:
        w = a * u + (a - 1) * sep
        caja('Tecla', (x + w / 2, y, G + .006), (w, alto * (.55 if fila == 0 else 1), .014), negro, .006, seg=3, radio=.018)
        x += w + sep
caja('Trackpad', (0, -.6, G + .0004), (1.75, .8, .002), touch, .004, radio=.05)
caja('Bisagra', (0, 1.03, G + .025), (2.5, .07, .05), bisagra, .02)
bpy.ops.object.empty_add(location=(0, 1.05, G + .03)); tapa = bpy.context.object
tapa.rotation_euler.x = math.radians(-14)
LH = 1.87
caja('Tapa', (0, 0, LH / 2), (3.1, .032, LH), aluminio, .012, tapa, 5, radio=.16, eje=1)
caja('Marco', (0, -.0165, LH / 2), (3.07, .002, LH - .03), marco, 0, tapa, radio=.145, eje=1)
W, H, abajo = 2.96, 2.96 * 9 / 16, .11
m = bpy.data.meshes.new('Pantalla')
m.from_pydata([(-W / 2, -.0178, abajo), (W / 2, -.0178, abajo), (W / 2, -.0178, abajo + H), (-W / 2, -.0178, abajo + H)], [], [(0, 1, 2, 3)])
pantalla = bpy.data.objects.new('Pantalla', m); sc.collection.objects.link(pantalla); pantalla.parent = tapa
m.materials.append(apagada)

mundo = bpy.data.worlds.new('Fondo'); sc.world = mundo; mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
mundo.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0


def luz(pos, energia, tam, mirar=(0, .4, .6)):
    bpy.ops.object.light_add(type='AREA', location=pos); o = bpy.context.object
    o.data.energy = energia; o.data.size = tam; o.data.shape = 'DISK'
    o.rotation_euler = (Vector(mirar) - o.location).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False


luz((-3, -4, 6), 600, 6)
luz((4, -3, 4), 250, 6)

bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 50
bpy.context.view_layer.update()
esq_local = [Vector((-W / 2, -.019, abajo + H)), Vector((W / 2, -.019, abajo + H)),
             Vector((W / 2, -.019, abajo)), Vector((-W / 2, -.019, abajo))]     # arriba-izq, arriba-der, abajo-der, abajo-izq
centro = tapa.matrix_world @ Vector((0, -.019, abajo + H / 2))


def en_pantalla(fx, fy):
    """Punto del mundo en la pantalla (fx, fy de 0 a 1, y hacia abajo)."""
    return tapa.matrix_world @ Vector(((fx - .5) * W, -.019, abajo + (1 - fy) * H))


def poner_camara(angulo, distancia, alto_cam, lente=50, mira=None):
    a = math.radians(angulo)
    mira = mira if mira is not None else centro + Vector((0, 0, -.35))
    pos = mira + Vector((math.sin(a) * distancia, -math.cos(a) * distancia, alto_cam))
    cam.location = pos
    cam.rotation_euler = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lente


esquinas = {}


def render(nombre):
    bpy.context.view_layer.update()
    rx, ry = 1080, 1920
    pts = []
    for p in esq_local:
        v = world_to_camera_view(sc, cam, tapa.matrix_world @ p)
        pts.append([round(v.x * rx, 2), round((1 - v.y) * ry, 2)])
    esquinas[nombre] = pts
    sc.render.filepath = os.path.join(salida, nombre + '.png')
    bpy.ops.render.render(write_still=True)
    print('listo', nombre, flush=True)


if 'frente' in tomas:
    poner_camara(0, 7.0, .3); render('frente')
if 'lado' in tomas:
    poner_camara(-38, 7.0, .25); render('lado')
# tomas de cerca (como si la cámara estuviera a centímetros de la notebook)
if 'abajo' in tomas:          # de frente: la parte de abajo de la pantalla (barra y dock) y el teclado
    poner_camara(0, 2.1, .4, 40, mira=en_pantalla(.5, .85) + Vector((0, 0, -.12))); render('abajo')
if 'cerca_izq' in tomas:      # en ángulo desde la izquierda, la pantalla llena el cuadro
    poner_camara(-30, 2.7, .3, 40, mira=en_pantalla(.42, .45)); render('cerca_izq')
if 'cerca_der' in tomas:      # en ángulo desde la derecha, un poco desde abajo
    poner_camara(24, 2.6, .12, 40, mira=en_pantalla(.58, .5)); render('cerca_der')
if 'giro' in tomas:
    for f in range(24):
        e = f / 23; e = 1 - (1 - e) ** 3
        poner_camara(42 * (1 - e), 7.0, .9 - .6 * e); render(f'giro_{f:02d}')
ruta = os.path.join(salida, 'esquinas.json')            # se suma a lo que ya estaba renderizado
viejas = json.load(open(ruta)) if os.path.exists(ruta) else {}
viejas.update(esquinas)
with open(ruta, 'w') as fh:
    json.dump(viejas, fh, indent=0)
