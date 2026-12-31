"""Create low-memory geometry+base-color, grouped static scenery from Blender scene.
Run: blender -b path/to/world.blend -t 2 -P source/export_native.py -- output.glb
"""
import bpy,sys,json
from pathlib import Path
out=Path(sys.argv[-1])
scene=bpy.context.scene
mesh=[o for o in scene.objects if o.type=='MESH']
for o in mesh:
 if o.name.startswith('JalousieTiltedGlass'):bpy.data.objects.remove(o,do_unlink=True)
# Strip shader graphs for official geometry+baseRGB importer. Use source material diffuse RGB as constant.
for m in bpy.data.materials:
 c=tuple(m.diffuse_color)
 if m.name.startswith('Varnished_Narra'): c=({'Varnished_Narra_0':(.76,.43,.21,1),'Varnished_Narra_1':(.66,.35,.16,1),'Varnished_Narra_2':(.83,.51,.27,1)}.get(m.name,c))
 elif m.name=='Dark_Desk_Narra':c=(.36,.19,.09,1)
 m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 p=nt.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=.45
 o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(p.outputs['BSDF'],o.inputs['Surface']);m.diffuse_color=c
# Preserve separate editable architecture categories and major furniture while collapsing repeated tiny detail.
def group(n):
 for p,q in [('Floorboard','Floorboards'),('Underfloor','Underfloor'),('BackWall','Back wall'),('RightWall','Right wall'),('LeftWall','Left wall'),('Ceiling','Ceiling'),('Exposed','Joists'),('Skirting','Skirting'),('Jalousie','Jalousie frames'),('WindowSill','Window sills'),('Desk','Desk frames'),('Student','Desk tops'),('Chair','Chair geometry'),('Notebook','Notebook detail'),('Book','School books'),('Pencil','Pencils'),('Poster','Poster detail'),('EducationalFrame','Poster frames'),('Blackboard','Blackboard'),('BackBlackboard','Blackboard'),('PHFlag','Philippine flag'),('DiningChair','Dining chairs'),('DiningTable','Dining table'),('Sofa','Sofa'),('Buffet','Cabinet'),('Capiz','Capiz door'),('Runner','Table runner'),('Ceramic','Tableware'),('Plate','Tableware'),('Cup','Tableware'),('Outdoor','Outdoor foliage'),('Bunting','Bunting'),('ColorPennant','Pennants'),('Radio','Radio'),('VintageRadio','Radio')]:
  if n.startswith(p):return q
 if '_Leaf' in n or '_Stem' in n or '_ClayPot' in n or '_Soil' in n:return 'Indoor plants'
 return n.split('.')[0]
bpy.ops.object.select_all(action='DESELECT')
mesh=[o for o in scene.objects if o.type=='MESH']
for o in mesh:o.select_set(True)
bpy.context.view_layer.objects.active=mesh[0]
bpy.ops.object.convert(target='MESH')
# Reset transforms before grouping to keep the grouped axis-aligned bounds exact.
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
groups={}
for o in [o for o in scene.objects if o.type=='MESH']:
 key=(group(o.name),o.data.materials[0].name if o.data.materials else 'Default')
 groups.setdefault(key,[]).append(o)
for (g,m),obs in groups.items():
 if len(obs)<2:continue
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();obs[0].name=g+' — '+m
bpy.ops.object.select_all(action='DESELECT')
tri=0
for o in scene.objects:
 if o.type=='MESH':o.select_set(True);o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=True,export_texcoords=False,export_normals=True,export_materials='EXPORT')
p=out.with_name('native-import.json');p.write_text(json.dumps({'file':out.name,'mesh_objects':len([o for o in scene.objects if o.type=='MESH']),'triangles':tri,'format':'glTF 2.0 binary, grouped named geometry; base color factors only; no transparent glass panes, no texture dependencies','note':'Native support requires actual target importer test; source .blend and full colored textural GLB retained separately.'},indent=2))
print('NATIVE_READY',p.read_text(),flush=True)
