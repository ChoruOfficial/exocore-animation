"""Export original individually selectable classroom props, not reference-video assets."""
import bpy,sys,pathlib,json
from mathutils import Matrix,Vector
R=pathlib.Path(__file__).resolve().parents[1];out=R/'props';out.mkdir(exist_ok=True)
for name,prefix,center,radius in [
 ('desk',('StudentDesk_','DeskTubular','DeskSideRail','DeskModesty'),(-1.91,.72,0),.80),
 ('chair',('ChairLeg','ChairBackTube','ChairSeat','ChairBackrest'),(-1.91,1.36,0),.60),
 ('notebook',('Notebook_Open','NotebookSpine','NotebookInkRule'),(-2.01,.72,.905),.45),
 ('pencil',('Pencil_',),(-1.63,.62,.91),.24)]:
 bpy.ops.wm.open_mainfile(filepath=str(R/'worlds/classroom/classroom.blend'))
 scene=bpy.context.scene;orig=[]
 for o in scene.objects:
  if o.type=='MESH' and o.name.startswith(prefix):
   p=o.matrix_world.translation
   if ((p.x-center[0])**2+(p.y-center[1])**2)**.5<radius:orig.append(o)
 assert orig,(name,prefix)
 for o in list(scene.objects):
  if o not in orig:bpy.data.objects.remove(o,do_unlink=True)
 for o in orig:
  o.matrix_world=Matrix.Translation(-Vector(center))@o.matrix_world
 bpy.context.view_layer.update()
 bpy.ops.object.select_all(action='SELECT')
 dest=out/name;dest.mkdir(exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(name+'.blend')),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(dest/(name+'.glb')),export_format='GLB',use_selection=True,export_animations=False)
 report={'id':'prop/'+name,'name':name,'mesh_parts':len(orig),'author':'Exocore Organization','source':'Original authored classroom geometry; modular asset centered at origin. Native importer uses RGB geometry only.'}
 (dest/'asset.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
