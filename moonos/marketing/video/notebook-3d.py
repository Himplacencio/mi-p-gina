# Notebook 3D realista (Blender / Cycles) con la grabación real de MoonOS en la pantalla.
# Gris espacial, teclado con luz morada, escritorio oscuro, luz de borde morada y desenfoque.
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

aluminio = principled('Aluminio gris espacial', (.16, .165, .18), 1.0, .3)
negro = principled('Teclas', (.012, .012, .016), 0.0, .55)
marco = principled('Marco negro', (.004, .004, .006), 0.0, .2)
touch = principled('Trackpad', (.12, .125, .14), .9, .18)
escritorio = principled('Escritorio', (.018, .016, .022), 0.0, .38)
luz_teclas = bpy.data.materials.new('Luz del teclado'); luz_teclas.use_nodes = True
nt = luz_teclas.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.42, .26, 1, 1); em.inputs['Strength'].default_value = 3
nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])

# pantalla: la grabación como luz propia (mate, como una pantalla antirreflejo)
pant = bpy.data.materials.new('Pantalla MoonOS'); pant.use_nodes = True
nt = pant.node_tree; nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexImage')
primera = sorted(f for f in os.listdir(carpeta) if f.endswith('.jpg'))[0]
img = bpy.data.images.load(os.path.join(carpeta, primera)); img.source = 'SEQUENCE'
tex.image = img; tex.image_user.frame_duration = n; tex.image_user.frame_start = 1; tex.image_user.use_auto_refresh = True
tex.interpolation = 'Cubic'
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.15
nt.links.new(tex.outputs['Color'], em.inputs['Color'])
nt.links.new(em.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])   # pantalla mate, sin reflejos

# --- geometría ---
def caja(nombre, centro, tam, mat, bisel=.02, padre=None, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro)
    o = bpy.context.object; o.name = nombre; o.scale = tam
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bisel:
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = bisel; b.segments = seg; b.limit_method = 'ANGLE'
        o.modifiers.new('normales', 'WEIGHTED_NORMAL')
    bpy.ops.object.shade_smooth()
    if padre: o.parent = padre
    return o

caja('Escritorio', (0, 0, -.05), (40, 40, .1), escritorio, 0)
base = caja('Base', (0, 0, .07), (3.1, 2.15, .14), aluminio, .06, seg=6)
caja('Hueco del teclado', (0, .38, .141), (2.78, 1.02, .01), negro, .02)
caja('Luz bajo las teclas', (0, .38, .147), (2.74, .98, .004), luz_teclas, 0)
anchos = [[1] * 14, [1] * 14, [1.5] + [1] * 12 + [1.5], [1.8] + [1] * 11 + [2.2], [2.3] + [1] * 10 + [2.7], [1] * 3 + [1.3, 5.2, 1.3] + [1] * 4]
u, alto, sep = .178, .145, .022
for fila, fila_anchos in enumerate(anchos):
    total = sum(fila_anchos) * u + (len(fila_anchos) - 1) * sep
    x = -total / 2; y = .78 - fila * (alto + sep) - (.03 if fila == 0 else 0)
    for a in fila_anchos:
        w = a * u + (a - 1) * sep
        h = alto * (.6 if fila == 0 else 1)
        caja('Tecla', (x + w / 2, y, .158), (w, h, .028), negro, .012, seg=2)
        x += w + sep
caja('Trackpad', (0, -.56, .1405), (1.35, .78, .004), touch, .03)
caja('Bisagra', (0, 1.04, .15), (2.4, .1, .09), marco, .04)

bpy.ops.object.empty_add(location=(0, 1.06, .15)); tapa = bpy.context.object
tapa.rotation_euler.x = math.radians(-20)            # abierta ~110°
caja('Tapa', (0, 0, 1.0), (3.1, .055, 2.0), aluminio, .05, tapa, 6)
caja('Marco', (0, -.0285, 1.0), (3.04, .004, 1.94), marco, .03, tapa)
caja('Cámara', (0, -.031, 1.94), (.025, .002, .025), negro, .008, tapa)
# pantalla 16:9
W, H, abajo = 2.9, 2.9 * 9 / 16, .19
m = bpy.data.meshes.new('Pantalla')
m.from_pydata([(-W / 2, -.0315, abajo), (W / 2, -.0315, abajo), (W / 2, -.0315, abajo + H), (-W / 2, -.0315, abajo + H)], [], [(0, 1, 2, 3)])
uv = m.uv_layers.new()
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
pantalla = bpy.data.objects.new('Pantalla', m); sc.collection.objects.link(pantalla); pantalla.parent = tapa
m.materials.append(pant)

def en_pantalla(fx, fy):
    """Punto del mundo para (fx, fy) en la grabación (0..1, y hacia abajo)."""
    bpy.context.view_layer.update()
    return tapa.matrix_world @ Vector(((fx - .5) * W, -.033, abajo + (1 - fy) * H))

# --- luces y fondo ---
mundo = bpy.data.worlds.new('Fondo'); sc.world = mundo; mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs['Color'].default_value = (.004, .003, .009, 1)
def luz(nombre, pos, energia, tam, color=(1, 1, 1), mirar=(0, .4, .6)):
    bpy.ops.object.light_add(type='AREA', location=pos); o = bpy.context.object; o.name = nombre
    o.data.energy = energia; o.data.size = tam; o.data.color = color; o.data.shape = 'DISK'
    o.rotation_euler = (Vector(mirar) - o.location).to_track_quat('-Z', 'Y').to_euler()
luz('Principal', (-4, -4.5, 5), 900, 4, (1, .95, .9))
luz('Relleno', (5, -3, 2.5), 180, 5, (.75, .7, 1))
luz('Borde morado', (-1.5, 6, 3.5), 2600, 3, (.55, .35, 1))
luz('Borde azul', (4, 5, 1.5), 900, 2, (.35, .45, 1))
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
        # desde el teclado hacia el dock, subiendo un poco
        e = suave(u)
        mira = Vector((mezcla(.15, 0, e), mezcla(.95, dock.y, e), mezcla(.75, dock.z, e)))
        pos = Vector((mezcla(1.1, .05, e), mezcla(-1.45, dock.y - .72, e), mezcla(.42, dock.z + .45, e)))
        lente, fstop = mezcla(32, 55, e), 1.6
    else:
        # desde la pantalla hacia atrás hasta ver la notebook entera, girando un poco
        e = 1 - (1 - u) ** 3
        mira = centro.lerp(Vector((0, .45, .95)), e)
        pos = (centro + normal * 1.7).lerp(Vector((2.6, -5.6, 2.9)), e)
        lente, fstop = mezcla(50, 58, e), mezcla(2.8, 3.5, e)
    cam.location = pos
    cam.rotation_euler = (mira - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lente; cam.data.dof.aperture_fstop = fstop
    foco.location = mira
    for o, campos in ((cam, ('location', 'rotation_euler')), (foco, ('location',))):
        for c in campos: o.keyframe_insert(c, frame=f)
    cam.data.keyframe_insert('lens', frame=f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)

desde, hasta = int(op.get('desde', 1)), int(op.get('hasta', n))
for f in range(desde, hasta + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(salida, f'{f:04d}.jpg')
    bpy.ops.render.render(write_still=True)
    print('cuadro', f, flush=True)
