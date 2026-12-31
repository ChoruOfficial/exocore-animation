"""Two-second walking demonstration: world-space planted ankles and analytic rigid-leg IK.
Produces a reusable .blend and per-frame motion samples, not a claim of native glTF animation replay.
Run: blender -b -t 4 --python source/walk_cycle.py
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector, Quaternion
H=Path(__file__).resolve().parents[1]/'characters';OUT=H.parent/'preview'
bpy.ops.wm.open_mainfile(filepath=str(H/'assembled_examples/medium_daywear_short_hair.blend'))
s=bpy.context.scene;s.render.fps=24;s.frame_start=0;s.frame_end=48
root=bpy.data.objects['root_body'];base=root.location.copy()
by=bpy.data.objects
for o in by:
 if o.type=='MESH':o.rotation_mode='QUATERNION'
bpy.context.view_layer.update()
orig={name:by[name].matrix_world.translation.copy() for k in ('L','R') for name in (f'leg_{k}_thigh',f'leg_{k}_shin',f'foot_{k}')}
for k in ('L','R'):
 for part in ['upper','forearm']: by[f'arm_{k}_{part}'].rotation_mode='QUATERNION'
rest={name:by[name].rotation_quaternion.copy() for name in ['head','eye_L','eye_R']+[f'arm_{k}_{p}'for k in ('L','R')for p in ('upper','forearm')]}
samples=[];maxerr=0
for f in range(49):
 step=math.floor(f/12);u=(f%12)/12;ease=u*u*(3-2*u)
 root.location=base+Vector((0,-.24*f/12,-.055+.010*math.cos(2*math.pi*f/12)))
 root.keyframe_insert('location',frame=f)
 delta=root.location-base
 for k in ('L','R'):
  H0,K0,A0=[orig[f'leg_{k}_{part}']for part in ('thigh','shin')]+[orig[f'foot_{k}']]
  hip=H0+delta
  stance=(k=='L')==(step%2==0)
  first=-.24*step+.12;last=first-.48
  # Stance foot is fixed in world space for one step. Swing foot transfers between consecutive support positions.
  y=-.24*step-.12 if stance else first+(last-first)*ease
  z=A0.z if stance else A0.z+.095*math.sin(math.pi*u)**1.5
  target=Vector((A0.x,y,z));v=target-hip;d=v.length;L1=(K0-H0).length;L2=(A0-K0).length
  assert abs(L1-L2)+1e-4 < d < L1+L2-1e-4,(f,k,d,L1+L2)
  direction=v.normalized()
  forward=Vector((0,-1,0));bend=(forward-forward.dot(direction)*direction).normalized()
  a=(L1*L1-L2*L2+d*d)/(2*d);b=math.sqrt(max(0,L1*L1-a*a));knee=hip+direction*a+bend*b
  q1=(K0-H0).rotation_difference(knee-hip);q2=(A0-K0).rotation_difference(target-knee)
  thigh=by[f'leg_{k}_thigh'];shin=by[f'leg_{k}_shin'];foot=by[f'foot_{k}']
  thigh.rotation_quaternion=q1;shin.rotation_quaternion=q1.inverted()@q2;foot.rotation_quaternion=q2.inverted()
  for o in (thigh,shin,foot):o.keyframe_insert('rotation_quaternion',frame=f)
  bpy.context.view_layer.update()
  actual=foot.matrix_world.translation.copy();error=(actual-target).length
  if stance:maxerr=max(maxerr,error)
  samples.append({'frame':f,'foot':k,'stance':stance,'desired_xyz':list(target),'actual_xyz':list(actual),'error_m':error})
 # Counter-swing arms + elbow flex, follow the root naturally. Small head reaction and blinks.
 phase=2*math.pi*f/24
 for k,m in [('L',1),('R',-1)]:
  by[f'arm_{k}_upper'].rotation_quaternion=rest[f'arm_{k}_upper']@Quaternion((1,0,0),m*.47*math.sin(phase))
  by[f'arm_{k}_forearm'].rotation_quaternion=rest[f'arm_{k}_forearm']@Quaternion((1,0,0),-.12-.15*max(0,m*math.sin(phase)))
  for p in ['upper','forearm']:by[f'arm_{k}_{p}'].keyframe_insert('rotation_quaternion',frame=f)
 by['head'].rotation_quaternion=rest['head']@Quaternion((0,1,0),.035*math.sin(phase))
 by['head'].keyframe_insert('rotation_quaternion',frame=f)
 for k in ('L','R'):
  eye=by[f'eye_{k}'];eye.scale.z=.18 if f in (15,39) else 1;eye.keyframe_insert('scale',frame=f)
print('Planted ankle maximum world-space error',maxerr)
assert maxerr<.001,maxerr
# All keyed frames are exact, with linear in-betweens.
for ac in bpy.data.actions:
 for fc in ac.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
s.frame_set(0)
(OUT/'dressed-walk-verification.json').write_text(json.dumps({'fps':24,'frames':49,'duration_between_endpoints':2.0,'stance_max_error_m':maxerr,'samples':samples},indent=2))
# Original 3D rendered motion proof with floor contact, physically lit studio.
from mathutils import Vector
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.003));floor=bpy.context.object
mat=bpy.data.materials.new('Warm studio floor');mat.diffuse_color=(.45,.39,.30,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.45,.39,.30,1);mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.55;floor.data.materials.append(mat)
for name,loc,power,size in [('Soft window',(2,-3,4),600,4),('Fill',(-2,-2,2.5),190,3),('Rim',(1,2,4),300,3)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,-.4,1))-o.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Walk proof camera');cam=bpy.data.objects.new('Walk proof camera',data);s.collection.objects.link(cam);cam.location=(3.1,-4.1,1.42);cam.rotation_euler=(Vector((0,-.5,1.0))-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=37;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=False;s.render.resolution_x=320;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'dressed-walk-source.blend'),compress=True)

from pathlib import Path
q=OUT/'walk-frames';q.mkdir(exist_ok=True)
for i,f in enumerate(range(0,48,2)):
 s.frame_set(f);s.render.filepath=str(q/f'frame-{i:03}.jpg');bpy.ops.render.render(write_still=True)
 print('WALK FRAME',i,flush=True)
