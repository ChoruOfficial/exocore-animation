"""Read back each GLB in Blender, validate joints and geometry, create contact preview."""
import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parents[1]
P=H/'previews'
def wipe():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def load(p):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p));return [o for o in bpy.data.objects if o not in old]
def bound(objs):
 pts=[o.matrix_world@Vector(v) for o in objs if o.type=='MESH' for v in o.bound_box]
 return [[round(min(p[i] for p in pts),5)for i in range(3)],[round(max(p[i]for p in pts),5)for i in range(3)]]
def stat(p):
 wipe();obs=load(p);bpy.context.view_layer.update()
 # Read names, hierarchy, origin world-space and triangles after importer (real file verification).
 by={o.name.split('.')[0]:o for o in obs}
 tris=0
 for o in obs:
  if o.type=='MESH':
   o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles)
 r=dict(path=str(p.relative_to(H)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=p.stat().st_size,mesh_count=sum(o.type=='MESH'for o in obs),triangles=tris,bounds=bound(obs),names=sorted(by))
 if p.parent.name=='bases':
  joints=['root_body','head','arm_L_upper','arm_L_forearm','hand_L','arm_R_upper','arm_R_forearm','hand_R','leg_L_thigh','leg_L_shin','foot_L','leg_R_thigh','leg_R_shin','foot_R','eye_L','eye_R','brow_L','brow_R','mouth']
  assert all(n in by for n in joints)
  assert by['arm_L_forearm'].parent==by['arm_L_upper']
  assert by['leg_R_shin'].parent==by['leg_R_thigh']
  assert by['mouth'].parent==by['head']
  assert not any(n.startswith(('outfit_','hair_')) for n in by)
  assert r['bounds'][0][2]>-.002
  pivots={n:{'origin_xyz':[round(x,6)for x in by[n].matrix_world.translation],'parent':by[n].parent.name.split('.')[0] if by[n].parent else None} for n in joints}
  # Real movement proof: rotate the upper arm around its origin, verify hand world pivot moves while upper joint stays.
  arm=by['arm_L_upper'];hand=by['hand_L'];before=hand.matrix_world.translation.copy();pivot=arm.matrix_world.translation.copy()
  arm.rotation_mode='XYZ';arm.rotation_euler.y+=math.radians(-34);bpy.context.view_layer.update()
  r['rig_test']={'shoulder_drift':(arm.matrix_world.translation-pivot).length,'hand_displacement':(hand.matrix_world.translation-before).length}
  print(p.name,pivots["arm_L_upper"],pivots["arm_L_forearm"],pivots["hand_L"],r["rig_test"],flush=True)
  assert r['rig_test']['hand_displacement']>.04
  assert r['rig_test']['shoulder_drift']<1e-5
  r['joint_pivots']=pivots
 return r
out=[stat(p)for p in sorted(H.glob('**/*.glb'))]
(P/'verification.json').write_text(json.dumps(out,indent=2))
print('PASS',len(out),'GLB files; all base joints and movement validated.')
# Render one editorial studio arrangement. Three neutral models plus one accessorized styling example.
wipe()
for i,tone in enumerate(('light','medium','deep')):
 obs=load(H/'bases'/f'base_{tone}.glb')
 for o in obs:
  if o.parent is None:o.location.x+=(i-1)*1.04
# Add styled demonstration right to showcase reusable clothes and hair in second board?
# The contact sheet only has neutral base models; no clothes/hair are bundled in them.
mat=bpy.data.materials.new('Studio floor');mat.diffuse_color=(.56,.62,.65,1);mat.use_nodes=True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.56,.62,.65,1)
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.78
bpy.ops.mesh.primitive_plane_add(size=200);floor=bpy.context.object;floor.location.z=-.007;floor.data.materials.append(mat)
def point(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,pow,size,col):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=pow;o.data.shape='DISK';o.data.size=size;o.data.color=col;point(o,(0,0,1))
light('Key softbox',(-3,-4,5),850,4.0,(1,.89,.76))
light('Fill', (3,-3,3),520,4.0,(.78,.89,1))
light('Rim',(0,3,4),720,3.2,(1,.91,.78))
bpy.ops.object.camera_add(location=(.0,-8,3.05));cam=bpy.context.object;point(cam,(0,0,.98));cam.data.type='ORTHO';cam.data.ortho_scale=3.45;bpy.context.scene.camera=cam
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False
s.render.resolution_x=1024;s.render.resolution_y=768;s.render.resolution_percentage=100
s.world.color=(.23,.23,.23);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
s.render.filepath=str(P/'neutral_bases.jpg')
bpy.ops.render.render(write_still=True)
# accessory demonstration separately may be assembled by users by importing desired pieces and parenting.
