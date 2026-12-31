"""Reopen saved authored animation and read actual evaluated stance foot positions."""
import bpy, json
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(H/'motion/medium_walk_cycle.blend'))
r=json.loads((H/'motion/walk_verification.json').read_text())
errs=[]
for p in r['samples']:
 if p['stance']:
  bpy.context.scene.frame_set(p['frame']);bpy.context.view_layer.update()
  o=bpy.data.objects['foot_'+p['foot']];errs.append((o.matrix_world.translation-Vector(p['desired_xyz'])).length)
maxe=max(errs);assert maxe<.001,maxe
r['reopened_blend_stance_max_error_m']=maxe;r['reopened_stance_samples']=len(errs)
(H/'motion/walk_verification.json').write_text(json.dumps(r,indent=2));print('REOPEN READBACK PASS',maxe,len(errs))
