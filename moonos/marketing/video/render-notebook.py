import bpy, math, os, sys
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]).resolve()
out=Path(args[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
# EEVEE uses rasterization; Blender 4.2+ renamed the engine.
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 2, 0) else 'BLENDER_EEVEE'
if hasattr(scene, 'eevee'):
    for setting in ('taa_render_samples', 'taa_samples'):
        if hasattr(scene.eevee, setting):
            setattr(scene.eevee, setting, 16)
print("Render engine:", scene.render.engine, flush=True)
# Neutral studio environment, including reflections on aluminium.
scene.world.use_nodes = True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (.55,.55,.55,1)
scene.render.resolution_x=1080
scene.render.resolution_y=1920
scene.render.resolution_percentage=int(os.getenv('RENDER_PERCENT','67'))
scene.render.fps=30
scene.frame_start=1
scene.frame_end=600
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(out/'frame_')

scene.view_settings.view_transform='Standard'
def mat(name,c,metal=0,rough=.4):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m
silver=mat('Aluminium',(.65,.67,.7),.75,.28)
dark=mat('Graphite',(.018,.02,.025),.3,.32)
white=mat('Studio',(.95,.95,.95),0,.7)
key=mat('Keycaps',(.055,.06,.07),0,.35)
def cube(name,loc,size,material,bevel=.025,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Machined edges','BEVEL');mod.width=bevel;mod.segments=3
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    if parent:o.parent=parent
    return o
cube('Studio floor',(0,0,-.12),(200,200,.2),white,0)
bpy.ops.object.empty_add(location=(0,0,0))
rig=bpy.context.object
cube('Base',(0,0,.09),(3.4,2.18,.15),silver,.07,rig)
cube('Keyboard inset',(0,.31,.169),(2.93,1.02,.025),dark,.035,rig)
for row in range(5):
    for col in range(14):
        cube('Key',(-1.35+col*.205,.70-row*.19,.192),(.175,.155,.035),key,.012,rig)
cube('Trackpad',(0,-.60,.173),(1.42,.65,.014),silver,.035,rig)
cube('Hinge',(0,1.0,.21),(3.08,.12,.12),dark,.035,rig)
# Screen local coordinates: vertical plane facing the camera (negative Y).
bpy.ops.object.empty_add(location=(0,1.01,.23))
lid=bpy.context.object;lid.parent=rig;lid.rotation_euler.x=math.radians(-9)
cube('Display shell',(0,0,1.02),(3.4,.10,2.04),silver,.06,lid)
cube('Black bezel',(0,-.057,1.02),(3.31,.025,1.95),dark,.04,lid)
m=bpy.data.materials.new('Actual MoonOS footage');m.use_nodes=True
n=m.node_tree.nodes;n.clear()
tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(source));tex.image.source='MOVIE'
tex.image_user.frame_duration=600;tex.image_user.use_auto_refresh=True
em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=.95
m.node_tree.links.new(tex.outputs['Color'],em.inputs['Color'])
m.node_tree.links.new(em.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Surface'])
mesh=bpy.data.meshes.new('Screen mesh')
mesh.from_pydata([(-1.59,-.074,.125),(1.59,-.074,.125),(1.59,-.074,1.914),(-1.59,-.074,1.914)],[],[(0,1,2,3)])
mesh.update();uv=mesh.uv_layers.new()
for i,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=coord
screen=bpy.data.objects.new('Real recording',mesh);scene.collection.objects.link(screen);screen.parent=lid;screen.data.materials.append(m)
def light(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light('Softbox',(-3,-4,7),1100,5)
light('Fill',(4,-2,5),650,5)
light('Rim',(0,5,6),900,4)
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
cam.data.type='ORTHO'
for frame,pos,target,scale,angle in [(1,(4,-9,5),(0,0,1),5.0,-8),(150,(1,-10,4),(0,0,1.1),4.2,0),(300,(-2,-10,3.5),(0,.6,1.2),3.35,7),(450,(0,-10,3),(0,.6,1.2),3.1,0),(600,(2,-10,4.5),(0,0,1),5.1,-5)]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('ortho_scale',frame=frame)
    rig.rotation_euler.z=math.radians(angle);rig.keyframe_insert('rotation_euler',frame=frame)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'MoonOS.blend'))
if os.getenv('STILL_ONLY')=='1':
    scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
