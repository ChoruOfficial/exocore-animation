"""Blender: create original dressed actors in a single shared room, save source or native RGB GLB."""
import bpy,sys,json,math,pathlib
from mathutils import Vector,Matrix
ROOT=pathlib.Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];out=ROOT/'preview';out.mkdir(exist_ok=True)
def load(path,prefix='',position=(0,0,0),factor=1):
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path)); new=set(bpy.data.objects)-before
    for o in new:
        o.name=prefix+o.name
    for o in new:
        if o.parent not in new:
            o.matrix_world=Matrix.Translation(Vector(position)) @ Matrix.Scale(factor,4) @ o.matrix_world
    bpy.context.view_layer.update()
    return {o.name:o for o in new if o.type=='MESH'}
# The source .blend is opened with Blender for the high-quality proof; native fallback separately.
if mode=='native':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    load(ROOT/'worlds/house/house-native.glb','ROOM__')
elif mode!='source':raise RuntimeError(mode)
# Make three distinguishable original cast members, dressed independently, scaled to fit the stage.
actors={}
for name,asset,p,s in [
    ('LIGHT','light_school_uniform_bob_hair',(-1.14,-1.43,0),.77),
    ('MEDIUM','medium_daywear_short_hair',(-.38,-1.63,0),.87),
    ('DEEP','deep_school_uniform_short_hair',(1.08,-1.39,0),.79)]:
    actors.update(load(ROOT/'characters/assembled_examples'/f'{asset}.glb',name+'__',p,s))
# Save each world-space joint origin and source hierarchy; native importer omits parents.
bpy.context.view_layer.update()
if mode=='native':
    # Flatten mesh object hierarchy to export named actual world geometry, origin retained in manifest.
    pts=[]
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            for v in o.bound_box:
                x,y,z=o.matrix_world@Vector(v);pts.append([x,-z,-y])
    lo=[min(p[i]for p in pts)for i in range(3)];hi=[max(p[i]for p in pts)for i in range(3)]
    center=[(lo[i]+hi[i])/2 for i in range(3)];factor=.9/max(hi[i]-lo[i]for i in range(3))
    def native(v):
        x,y,z=v;return [(a-b)*factor for a,b in zip([x,-z,-y],center)]
    rigs={}
    for n,o in actors.items():
        actor,part=n.split('__',1)
        par=o.parent
        while par and par.name not in actors:par=par.parent
        rigs[n]={'pivot':native(o.matrix_world.translation),'parent':par.name if par else None}
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH':
            world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
        else:
            o.hide_set(True)
    # Export mesh objects only, no texture maps.
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'house-cast-native.glb'),export_format='GLB',use_selection=True,export_animations=False,export_cameras=False,export_lights=False)
    (out/'house-cast-native.json').write_text(json.dumps({'center':center,'factor':factor,'rigs':rigs,'camera_source':{'eye':[.15,-5.0,1.72],'target':[0,-.9,1.1]}},indent=2))
    print('NATIVE ASSEMBLY',len(actors),len(pts),factor)
else:
    scene=bpy.context.scene;cam=scene.camera
    cam.location=(.15,-5.1,1.77);cam.rotation_euler=(Vector((0,-.5,1.20))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=33
    scene.render.resolution_x=512;scene.render.resolution_y=640;scene.render.resolution_percentage=100
    scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False
    # Posed arms and heads in three distinct acting beats, real parented mesh rotations.
    for name,ang in [('LIGHT__arm_R_upper',-26),('MEDIUM__arm_L_upper',30),('DEEP__arm_L_upper',-18)]:
        q=actors.get(name)
        if q:
            q.rotation_mode='XYZ';q.rotation_euler.y+=math.radians(ang)
    bpy.context.view_layer.update()
    # Keep actual room lighting; modest front fill for expressive faces.
    light=bpy.data.lights.new('Actor warm soft fill','AREA');light.energy=120;light.shape='DISK';light.size=3.5
    obj=bpy.data.objects.new('Actor warm soft fill',light);scene.collection.objects.link(obj);obj.location=(.1,-3.1,3.0);obj.rotation_euler=(Vector((0,-1.4,1.15))-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94;scene.render.filepath=str(out/'house-cast-source.jpg')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'house-cast-source.blend'),compress=True);bpy.ops.render.render(write_still=True)
    print('SOURCE ASSEMBLY',len(actors))
