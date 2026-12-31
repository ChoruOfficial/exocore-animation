import bpy, pathlib, json, hashlib
H=pathlib.Path(__file__).resolve().parents[1];results=[]
for p in sorted((H/'assembled_examples').glob('*.glb')):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.gltf(filepath=str(p));bpy.context.view_layer.update()
 o={x.name.split('.')[0]:x for x in bpy.data.objects}; sleeve=next(x for x in o if 'sleeve_L' in x)
 assert o[sleeve].parent is not None and o[sleeve].parent.name.split('.')[0]=='arm_L_upper'
 hair=next(x for x in o if x.startswith('hair_'));assert o[hair].parent is not None and o[hair].parent.name.split('.')[0]=='head'
 n=0
 for x in o.values():
  if x.type=='MESH':x.data.calc_loop_triangles();n+=len(x.data.loop_triangles)
 results.append(dict(path=str(p.relative_to(H)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=p.stat().st_size,triangles=n,mesh_count=sum(x.type=='MESH' for x in o.values()),verified_sleeve_parent=o[sleeve].parent.name,verified_hair_parent=o[hair].parent.name))
(H/'previews/verified_assemblies.json').write_text(json.dumps(results,indent=2));print('PASS',len(results),'dressed imports')
