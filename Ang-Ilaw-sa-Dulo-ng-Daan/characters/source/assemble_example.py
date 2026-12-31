"""Attach modular accessories to an unmodified neutral base. Generates optional dressed variants."""
import bpy
from pathlib import Path
H=Path(__file__).resolve().parents[1]
def add(path):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path));return [o for o in bpy.data.objects if o not in old]
def assemble(tone,outfit,hair):
 bpy.ops.wm.open_mainfile(filepath=str(H/'bases'/f'base_{tone}.blend'))
 base={o.name:o for o in bpy.data.objects}
 for p,kind in [(H/'accessories'/f'{outfit}.glb','outfit'),(H/'accessories'/f'{hair}.glb','hair')]:
  obs=add(p);bpy.context.view_layer.update()
  for o in obs:
   if o.parent is not None:continue
   target='head' if kind=='hair' else 'root_body'
   if 'sleeve_L' in o.name: target='arm_L_upper'
   if 'sleeve_R' in o.name: target='arm_R_upper'
   m=o.matrix_world.copy();o.parent=base[target];o.matrix_world=m
  bpy.context.view_layer.update()
 dest=H/'assembled_examples'/f'{tone}_{outfit}_{hair}'
 bpy.ops.wm.save_as_mainfile(filepath=str(dest)+'.blend',compress=True)
 bpy.ops.export_scene.gltf(filepath=str(dest)+'.glb',export_format='GLB',export_apply=True,export_extras=True,export_animations=False)
for a,b,c in [('light','school_uniform','bob_hair'),('medium','daywear','short_hair'),('deep','school_uniform','short_hair')]:assemble(a,b,c)
