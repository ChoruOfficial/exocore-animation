# Compact actual studio render of three assembled example GLBs.
import bpy, pathlib
from mathutils import Vector
H=pathlib.Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for i,f in enumerate(['light_school_uniform_bob_hair.glb','medium_daywear_short_hair.glb','deep_school_uniform_short_hair.glb']):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(H/'assembled_examples'/f))
 for o in bpy.data.objects:
  if o not in old and o.parent is None:o.location.x+=(i-1)*1.04
m=bpy.data.materials.new('Studio floor');m.diffuse_color=(.56,.62,.65,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.56,.62,.65,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.location.z=-.007;bpy.context.object.data.materials.append(m)
def point(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,pow,size,col in [((-3,-4,5),900,4.0,(1,.89,.76)),((3,-3,3),520,4.0,(.78,.89,1)),((0,3,4),720,3.2,(1,.91,.78))]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=pow;o.data.shape='DISK';o.data.size=size;o.data.color=col;point(o,(0,0,1))
bpy.ops.object.camera_add(location=(0,-8,3.05));cam=bpy.context.object;point(cam,(0,0,1.0));cam.data.type='ORTHO';cam.data.ortho_scale=3.45;bpy.context.scene.camera=cam
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=480;s.render.resolution_percentage=100;s.world.color=(.23,.23,.23);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.filepath=str(H/'previews/dressed_examples.jpg')
bpy.ops.render.render(write_still=True)
