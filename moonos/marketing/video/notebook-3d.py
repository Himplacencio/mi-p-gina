# Notebook 3D realista (Blender / Cycles) con la grabación real de MoonOS en la pantalla.
# Estilo de ultraliviana elegante: aluminio plateado, cuerpo fino con esquinas redondeadas,
# bordes de pantalla delgados con notch, trackpad grande y luz de teclado sutil (sin logos de marcas).
# Uso (con el módulo bpy o con blender -b -P):
#   python notebook-3d.py -- <toma: acercar|alejar> <carpeta de cuadros de pantalla> <cuadros> <salida/>
#   [--desde N] [--hasta N] [--muestras 48] [--porcentaje 100]
import bpy, math, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
toma, carpeta, n, salida = args[0], args[1], int(args[2]), args[3]
op = {args[i][2:]: args[i + 1] for i in range(4, len(args) - 1, 2) if args[i].startswith('--')}
os.makedirs(salida, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = int(op.get('muestras', 48))
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(op.get('porcentaje', 100))
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 95
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, n

# --- materiales ---
def principled(nombre, color, metal=0.0, rugoso=0.4, **extra):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rugoso
    for k, v in extra.items():
        p.inputs[k].default_value = v
    return m

aluminio = principled('Aluminio plateado', (.6, .61, .64), 1.0, .24)
negro = principled('Teclas', (.012, .012, .016), 0.0, .55)
marco = principled('Marco negro', (.004, .004, .006), 0.0, .08)
touch = principled('Trackpad', (.52, .53, .56), 1.0, .14)
bisagra = principled('Bisagra', (.05, .05, .06), .8, .3)
escritorio = principled('Escritorio', (.018, .016, .022), 0.0, .38)
luz_teclas = bpy.data.materials.new('Luz del teclado'); luz_teclas.use_nodes = True
nt = luz_teclas.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.62, .52, 1, 1); em.inputs['Strength'].default_value = .9
nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])

# pantalla: la grabación como luz propia (mate, como una pantalla antirreflejo)
pant = bpy.data.materials.new('Pantalla MoonOS'); pant.use_nodes = True
nt = pant.node_tree; nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexImage')
primera = sorted(f for f in os.listdir(carpeta) if f.endswith('.jpg'))[0]
img = bpy.data.images.load(os.path.join(carpeta, primera)); img.source = 'SEQUENCE'
tex.image = img; tex.image_user.frame_duration = n; tex.image_user.frame_start = 1; tex.image_user.use_auto_refresh = True
tex.interpolation = 'Cubic'
em_pant = nt.nodes.new('ShaderNodeEmission'); em_pant.inputs['Strength'].default_value = 1.15
nt.links.new(tex.outputs['Color'], em_pant.inputs['Color'])
nt.links.new(em_pant.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])   # pantalla mate, sin reflejos

# --- geometría ---
def caja(nombre, centro, tam, mat, bisel=.02, padre=None, seg=4, radio=0, eje=2):
    """Caja con bisel; con radio, las aristas paralelas al eje (0=x, 1=y, 2=z) quedan redondeadas."""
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

caja('Escritorio', (0, 0, -.05), (40, 40, .1), escritorio, 0)
G = .09                                                  # grosor de la base
base = caja('Base', (0, 0, G / 2), (3.1, 2.15, G), aluminio, .025, seg=5, radio=.16)
caja('Hueco del teclado', (0, .4, G + .0005), (2.7, 1.0, .006), negro, .01)
caja('Luz bajo las teclas', (0, .4, G + .004), (2.66, .96, .002), luz_teclas, 0)
anchos = [[1] * 14, [1] * 14, [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7], [1] * 3 + [1.3, 5.2, 1.3] + [1] * 4]
u, alto, sep = .17, .14, .026
for fila, fila_anchos in enumerate(anchos):
    total = sum(fila_anchos) * u + (len(fila_anchos) - 1) * sep
    x = -total / 2; y = .8 - fila * (alto + sep) - (.03 if fila == 0 else 0)
    for a in fila_anchos:
        w = a * u + (a - 1) * sep
        h = alto * (.55 if fila == 0 else 1)
        caja('Tecla', (x + w / 2, y, G + .006), (w, h, .014), negro, .006, seg=3, radio=.018)
        x += w + sep
caja('Trackpad', (0, -.6, G + .0004), (1.75, .8, .002), touch, .004, radio=.05)
caja('Muesca frontal', (0, -1.075, G - .004), (.5, .03, .012), bisagra, .006)
caja('Bisagra', (0, 1.03, G + .025), (2.5, .07, .05), bisagra, .02)

bpy.ops.object.empty_add(location=(0, 1.05, G + .03)); tapa = bpy.context.object
ABIERTA, CERRADA = math.radians(-20), math.radians(89.5)   # abierta ~110° / tapa sobre el teclado
tapa.rotation_euler.x = ABIERTA
LH = 2.0                                             # alto de la tapa
caja('Tapa', (0, 0, LH / 2), (3.1, .032, LH), aluminio, .012, tapa, 5, radio=.16, eje=1)
caja('Marco', (0, -.0165, LH / 2), (3.07, .002, LH - .03), marco, 0, tapa, radio=.145, eje=1)
# pantalla 16:9, bordes finos
W, H, abajo = 2.96, 2.96 * 9 / 16, .11
caja('Notch', (0, -.0185, abajo + H - .028), (.34, .002, .056), marco, 0, tapa, radio=.025, eje=1)
caja('Cámara', (0, -.0195, abajo + H - .028), (.018, .001, .018), negro, 0, tapa, radio=.009, eje=1)
m = bpy.data.meshes.new('Pantalla')
m.from_pydata([(-W / 2, -.0178, abajo), (W / 2, -.0178, abajo), (W / 2, -.0178, abajo + H), (-W / 2, -.0178, abajo + H)], [], [(0, 1, 2, 3)])
uv = m.uv_layers.new()
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
pantalla = bpy.data.objects.new('Pantalla', m); sc.collection.objects.link(pantalla); pantalla.parent = tapa
m.materials.append(pant)

def en_pantalla(fx, fy):
    """Punto del mundo para (fx, fy) en la grabación (0..1, y hacia abajo)."""
    bpy.context.view_layer.update()
    return tapa.matrix_world @ Vector(((fx - .5) * W, -.019, abajo + (1 - fy) * H))

# --- luces y fondo ---
mundo = bpy.data.worlds.new('Fondo'); sc.world = mundo; mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs['Color'].default_value = (.004, .003, .009, 1)
def luz(nombre, pos, energia, tam, color=(1, 1, 1), mirar=(0, .4, .6)):
    bpy.ops.object.light_add(type='AREA', location=pos); o = bpy.context.object; o.name = nombre
    o.data.energy = energia; o.data.size = tam; o.data.color = color; o.data.shape = 'DISK'
    o.rotation_euler = (Vector(mirar) - o.location).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False                         # la luz ilumina pero no se ve en el fondo
luz('Principal', (-4, -4.5, 5), 900, 4, (1, .95, .9))
luz('Relleno', (5, -3, 2.5), 180, 5, (.75, .7, 1))
luz('Borde morado', (-1.5, 6, 3.5), 2600, 3, (.55, .35, 1))
luz('Borde azul', (4, 5, 1.5), 900, 2, (.35, .45, 1))
bpy.context.object.visible_glossy = False    # sin la mancha de su reflejo en la mesa
# brillo morado detrás, en el fondo (como un cielo de noche)
fondo = principled('Pared', (.01, .008, .02), 0, .9)
caja('Pared', (0, 9, 4), (40, .1, 12), fondo, 0)

# --- cámara ---
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36
cam.data.dof.use_dof = True
foco = bpy.data.objects.new('Foco', None); sc.collection.objects.link(foco); cam.data.dof.focus_object = foco

def suave(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def mezcla(a, b, u): return a + (b - a) * u

dock = en_pantalla(.5, .965)
centro = en_pantalla(.5, .5)
normal = (tapa.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
for f in range(1, n + 1):
    u = (f - 1) / max(1, n - 1)
    if toma == 'acercar':
        # la tapa se abre y la pantalla se enciende; la cámara va del teclado al dock
        a = 1 - (1 - min(1, u / .38)) ** 3
        tapa.rotation_euler.x = mezcla(CERRADA, ABIERTA, a)
        em_pant.inputs['Strength'].default_value = 1.15 * suave((u - .12) / .25)
        e = suave(u)
        mira = Vector((mezcla(.1, 0, e), mezcla(.7, dock.y, e), mezcla(.45, dock.z, e)))
        pos = Vector((mezcla(1.7, .05, e), mezcla(-2.7, dock.y - .72, e), mezcla(.75, dock.z + .45, e)))
        lente, fstop = mezcla(30, 55, e), mezcla(2.4, 1.6, e)
    else:
        # desde la pantalla hacia atrás hasta ver la notebook entera, girando un poco
        e = 1 - (1 - u) ** 3
        # termina de frente y centrada, como en el video de referencia
        mira = centro.lerp(Vector((0, .3, .85)), e)
        pos = (centro + normal * 1.7).lerp(Vector((.35, -6.4, 2.7)), e)
        lente, fstop = 50, mezcla(2.8, 4.5, e)
        # al final la tapa se cierra y la pantalla se apaga
        c = suave((u - .74) / .26)
        tapa.rotation_euler.x = mezcla(ABIERTA, CERRADA, c)
        em_pant.inputs['Strength'].default_value = 1.15 * (1 - suave((u - .8) / .17))
    cam.location = pos
    cam.rotation_euler = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lente; cam.data.dof.aperture_fstop = fstop
    foco.location = mira
    for o, campos in ((cam, ('location', 'rotation_euler')), (foco, ('location',))):
        for c in campos: o.keyframe_insert(c, frame=f)
    cam.data.keyframe_insert('lens', frame=f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    tapa.keyframe_insert('rotation_euler', frame=f)
    em_pant.inputs['Strength'].keyframe_insert('default_value', frame=f)

desde, hasta = int(op.get('desde', 1)), int(op.get('hasta', n))
for f in range(desde, hasta + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(salida, f'{f:04d}.jpg')
    bpy.ops.render.render(write_still=True)
    print('cuadro', f, flush=True)
