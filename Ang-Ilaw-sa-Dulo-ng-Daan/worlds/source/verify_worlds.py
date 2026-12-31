"""Independent Blender reader validates every exported asset and records counts/bounds."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
results=[]
for kind in ('classroom','house'):
 for name in (kind+'.glb',kind+'-native.glb'):
  p=ROOT/kind/name
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
  bpy.ops.import_scene.gltf(filepath=str(p))
  objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert objs
  pts=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
  tri=0
  for ob in objs:ob.data.calc_loop_triangles();tri+=len(ob.data.loop_triangles)
  results.append({'world':kind,'file':name,'opened':True,'mesh_objects':len(objs),'triangles':tri,'bounds_blender':[list(map(float,[min(v[i] for v in pts) for i in range(3)])),list(map(float,[max(v[i] for v in pts) for i in range(3)]))],'size_bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(ROOT/'verification.json').write_text(json.dumps(results,indent=2))
print('VERIFIED',json.dumps(results),flush=True)
