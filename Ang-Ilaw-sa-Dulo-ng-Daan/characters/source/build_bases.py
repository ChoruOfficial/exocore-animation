"""
Original neutral modular character assets. Blender 4.3+.
Coordinates: front -Y, up +Z, meters. GLB exporter uses standard glTF +Y up.
Rigid parts are separately editable, with parenting; no weighted skinning needed.
"""
import bpy, math, os, json, hashlib
from pathlib import Path
from mathutils import Vector

HERE=Path(__file__).resolve().parents[1]
for p in ['bases','accessories','previews']: (HERE/p).mkdir(parents=True,exist_ok=True)
COLORS={
 'light':('#F1CBA9','#D4A680','#A85C52'),
 'medium':('#C99261','#A76C43','#A45B4E'),
 'deep':('#875436','#6D412B','#9B594A'),
}
M={}
def color(c):
 c=c.strip('#');rgb=[int(c[i:i+2],16)/255 for i in (0,2,4)]
 return tuple((x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4) for x in rgb)+(1,)
def mat(name,c,rough=.68):
 if name in M and M[name].name in bpy.data.materials: return M[name]
 m=bpy.data.materials.new(name);m.diffuse_color=color(c);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color(c);bs.inputs['Roughness'].default_value=rough
 bs.inputs['Specular IOR Level'].default_value=.24
 M[name]=m;return m
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 for m in list(bpy.data.materials):
  if m.users==0: bpy.data.materials.remove(m)
 M.clear()
def assign(o,material):o.data.materials.append(material);return o
def parent(o,p):
 if p:
  # Update matrices _before_ retaining the world-space transform.
  bpy.context.view_layer.update()
  mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw
 return o
def origin(o,world_origin):
 # Set pivot to desired world coordinate, retaining geometry (no context-dependent operators).
 bpy.context.view_layer.update()
 old=o.matrix_world.copy()
 new=old.copy();new.translation=Vector(world_origin)
 xform=new.inverted() @ old
 o.data.transform(xform);o.matrix_world=new
 return o
def smooth(o):
 for p in o.data.polygons:p.use_smooth=True
 return o
def ell(name,pos,scale,m,p=None,pivot=None,segments=24,rings=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=pos)
 o=bpy.context.object;o.name=name;o.scale=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(smooth(o),m)
 if pivot is not None:origin(o,pivot)
 return parent(o,p)
def capsule(name,a,b,r,m,p=None,segments=12):
 # Single true capsule mesh (rings + end caps), axis along a->b; origin at a.
 # Hemisphere end shapes are incorporated in the mesh to avoid seam lines.
 a=Vector(a);b=Vector(b);v=b-a;L=v.length;axis=v.normalized()
 q=Vector((0,0,1)).rotation_difference(axis);verts=[];faces=[]
 # latitude ring sequence, from rounded base to rounded tip; use small nonzero pole radius.
 n=segments;rs=[]
 for k in range(5):
  th=-math.pi/2 + k*math.pi/8;rs.append((r*max(math.cos(th),.001),r*math.sin(th)))
 for k in range(5):
  th=k*math.pi/8;rs.append((r*max(math.cos(th),.001),L+r*math.sin(th)))
 for rr,z in rs:
  for k in range(n):
   th=2*math.pi*k/n;verts.append(tuple(q @ Vector((rr*math.cos(th),rr*math.sin(th),z))))
 for j in range(len(rs)-1):
  for k in range(n): faces.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
 faces.append(tuple(reversed(range(n))));faces.append(tuple((len(rs)-1)*n+k for k in range(n)))
 mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.location=a;assign(smooth(o),m);parent(o,p);return o
def curve(name,pts,r,m,p=None,pivot=None):
 # Native polygonal curve converted to mesh; sufficient for lightweight GLB export.
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=3;c.use_fill_caps=True
 spl=c.splines.new('POLY');spl.points.add(len(pts)-1)
 for s,v in zip(spl.points,pts):s.co=(*v,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
 assign(smooth(o),m)
 if pivot is not None:origin(o,pivot)
 return parent(o,p)
def rounded_box(name,pos,sc,m,p=None,bevel=.045):
 bpy.ops.mesh.primitive_cube_add(size=2,location=pos);o=bpy.context.object;o.name=name;o.scale=sc
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('Rounded sewn seams','BEVEL');mod.width=bevel;mod.segments=3
 bpy.ops.object.modifier_apply(modifier=mod.name);assign(smooth(o),m);return parent(o,p)
def face_y(x,z,extra=.008):
 # face lies on a flattened oval. Prevent features from sinking into it in oblique views.
 u=x/.407;v=(z-1.545)/.372
 return -.168*math.sqrt(max(.04,1-u*u-v*v))-extra
def make(tone):
 skinhex,bodyhex,cheekhex=COLORS[tone]
 line=mat('Ink', '#242129', .82);skin=mat('Skin '+tone,skinhex);body=mat('Torso '+tone,bodyhex)
 blush=mat('Cheek '+tone,cheekhex,.78);white=mat('Eye white','#FFF9EE',.44);pupil=mat('Pupil','#29212B',.48);highlight=mat('Catchlight','#FFFFF8',.35);mouthmat=mat('Mouth','#362630',.72)
 # Root torso is a smooth, non-anatomical blank; clothing replaces/decorates the surface.
 root=ell('root_body',(0,0,.925),(.258,.118,.340),body,pivot=(0,0,.625),segments=32,rings=20)
 outline=ell('body_outline',(0,.018,.925),(.276,.120,.349),line,p=root,segments=32,rings=20)
 # Neck and head geometry with head pivot at neck.
 neck=capsule('neck',(0,0,1.205),(0,0,1.302),.068,skin,root)
 head=ell('head',(0,0,1.545),(.407,.168,.372),skin,p=root,pivot=(0,0,1.276),segments=32,rings=24)
 # Broad dark perimeter on the silhouette, not a flat billboard: fully volumetric shell behind face.
 ell('head_outline',(0,.034,1.545),(.434,.166,.395),line,head,segments=32,rings=24)
 # small ears, remain hair-free; optional hair caps can cover them.
 for sign,k in [(-1,'L'),(1,'R')]:
  ell('ear_'+k,(sign*.403,-.003,1.524),(.046,.060,.078),skin,head,segments=16,rings=12)
  ell('ear_rim_'+k,(sign*.410,.015,1.524),(.054,.060,.085),line,head,segments=16,rings=12)
 # Bright eyes with catchlight; each shaped part and eyebrow independent, easy replace with expressions.
 for sign,k in [(-1,'L'),(1,'R')]:
  x=sign*.150;z=1.593;y=face_y(x,z,.010)
  eye=ell('eye_'+k,(x,y,z),(.061,.017,.079),line,head,pivot=(x,y,z),segments=20,rings=12)
  ell('eye_white_'+k,(x,y-.013,z),(.047,.014,.061),white,eye,segments=20,rings=12)
  ell('pupil_'+k,(x+.008,y-.027,z-.004),(.025,.011,.039),pupil,eye,segments=16,rings=10)
  ell('catchlight_'+k,(x+.001,y-.036,z+.016),(.009,.004,.011),highlight,eye,segments=12,rings=8)
  pts=[]
  for i in range(13):
   u=i/12;xx=x+(.137*u-.0685);zz=1.702+.029*math.sin(math.pi*u)+sign*.009*(u-.5)
   pts.append((xx,face_y(xx,zz,.015),zz))
  curve('brow_'+k,pts,.014,line,head,pivot=(x,face_y(x,1.702),1.702))
  xx=sign*.233;zz=1.480;ell('cheek_'+k,(xx,face_y(xx,zz,.003),zz),(.043,.006,.025),blush,head,segments=16,rings=10)
 pts=[]
 for i in range(21):
  a=-1+2*i/20;x=.090*a;z=1.424+.047*a*a;pts.append((x,face_y(x,z,.017),z))
 curve('mouth',pts,.014,mouthmat,head,pivot=(0,face_y(0,1.45),1.45))
 # Limb geometry uses curved-looking slim tapered capsules, natural 3D pose rather than one stick line.
 for sign,k in [(-1,'L'),(1,'R')]:
  sh=(sign*.235,0,1.152);el=(sign*.337,-.023,.950);wr=(sign*.305,-.052,.749);hand=(sign*.305,-.052,.718)
  ar=capsule('arm_'+k+'_upper',sh,el,.020,line,root)
  fore=capsule('arm_'+k+'_forearm',el,wr,.019,line,ar)
  h=ell('hand_'+k,hand,(.033,.031,.042),line,fore,pivot=wr,segments=16,rings=12)
  # hip and knee joints with distinguishable fore/aft plane.
  hi=(sign*.110,.008,.620);kn=(sign*.125,-.008,.338);an=(sign*.125,.004,.057)
  thigh=capsule('leg_'+k+'_thigh',hi,kn,.023,line,root)
  shin=capsule('leg_'+k+'_shin',kn,an,.020,line,thigh)
  foot=ell('foot_'+k,(sign*.125,-.058,.033),(.078,.117,.032),line,shin,pivot=an,segments=20,rings=12)
 # preserve explicit socket coordinate helpers in blend and glTF extras; empties do not render.
 for n,pos,p in [
  ('socket_hair',(0,0,1.65),head),('socket_face',(0,-.17,1.54),head),
  ('socket_shirt',(0,0,.93),root),('socket_waist',(0,0,.64),root),('socket_left_hand',(-.305,-.052,.718),bpy.data.objects['hand_L']),('socket_right_hand',(.305,-.052,.718),bpy.data.objects['hand_R'])
 ]:
  e=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(e);e.location=pos;e.empty_display_size=.035;e.empty_display_type='SPHERE';parent(e,p)
 root['asset_format']='Exocore neutral modular rigid 3D character';root['skin_tone']=tone;root['front_axis_blender']='-Y';root['height_m']=1.94
 return root
def export(name):
 bpy.ops.export_scene.gltf(filepath=str(name),export_format='GLB',export_apply=True,export_extras=True,export_animations=False)
def save(name):
 bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True)
def accessories():
 # Independently imported optional outfit meshes. No built-in clothes or hair in base models.
 clear();ink=mat('Ink','#242129');shirt=mat('School white','#EAE2D2');navy=mat('Navy','#243C55');trim=mat('Red piping','#A64646');gold=mat('Brass','#D4AA67')
 torso=ell('outfit_school_shirt',(0,-.014,.951),(.299,.141,.309),shirt,segments=32,rings=20)
 ell('outfit_school_shirt_outline',(0,.014,.949),(.310,.136,.320),ink,segments=32,rings=20)
 short=ell('outfit_school_shorts',(0,-.008,.670),(.286,.155,.140),navy,segments=32,rings=16)
 for s,k in [(-1,'L'),(1,'R')]:
  # shirt sleeve meshes can be parented to corresponding upper-arm joint, not torso.
  ell('outfit_school_sleeve_'+k,(s*.263,-.003,1.100),(.100,.087,.104),shirt,pivot=(s*.235,0,1.152),segments=20,rings=12)
  curve('outfit_school_collar_'+k,[(s*.10,-.137,1.219),(s*.045,-.156,1.145),(s*.006,-.157,1.194)],.012,navy)
  curve('outfit_school_lanyard_'+k,[(s*.072,-.159,1.205),(s*.045,-.173,1.043),(0,-.174,1.011)],.010,trim)
 rounded_box('outfit_school_id',(0,-.169,.981),(.046,.011,.060),shirt,bevel=.008)
 rounded_box('outfit_school_id_clip',(0,-.185,1.012),(.015,.007,.008),gold,bevel=.003)
 for z in (1.08,.94,.83):
  ell('outfit_school_button_'+str(z),(0,-.159,z),(.010,.007,.010),gold,segments=12,rings=8)
 save(HERE/'accessories'/'school_uniform.blend');export(HERE/'accessories'/'school_uniform.glb')
 clear();ink=mat('Ink','#242129');green=mat('Moss woven','#6F855F');dark=mat('Deep moss','#465844');button=mat('Button','#F1D7B2')
 ell('outfit_day_shirt_outline',(0,.014,.949),(.310,.136,.320),ink,segments=32,rings=20)
 ell('outfit_day_shirt',(0,-.010,.951),(.299,.143,.309),green,segments=32,rings=20)
 ell('outfit_day_shorts',(0,-.008,.670),(.286,.155,.140),mat('Daywear charcoal','#3F4145'),segments=32,rings=16)
 for s,k in [(-1,'L'),(1,'R')]:
  ell('outfit_day_sleeve_'+k,(s*.258,-.002,1.104),(.085,.085,.105),green,pivot=(s*.235,0,1.152),segments=20,rings=12)
  curve('outfit_day_collar_'+k,[(s*.08,-.126,1.224),(s*.04,-.154,1.16),(0,-.151,1.198)],.012,dark)
 for z in (1.075,.985,.895):
  ell('outfit_day_button_'+str(z),(0,-.156,z),(.012,.007,.012),button,segments=12,rings=8)
 rounded_box('outfit_day_pocket',(.105,-.143,1.02),(.058,.008,.057),dark,bevel=.006)
 save(HERE/'accessories'/'daywear.blend');export(HERE/'accessories'/'daywear.glb')
 clear();ink=mat('Hair charcoal','#2B2427',.78);strand=mat('Hair highlight','#473536',.70)
 # Original asymmetrical sculpted short hairstyle, entirely standalone. Hair cap follows base head.
 ell('hair_cap',(0,.037,1.69),(.426,.162,.281),ink,segments=32,rings=24)
 for i,(x,z,sx,sz) in enumerate([(-.23,1.785,.181,.095),(-.04,1.827,.216,.085),(.16,1.768,.219,.095)]):
  o=ell('hair_fringe_'+str(i),(x,-.119,z),(sx,.071,sz),ink,segments=24,rings=16)
  o.rotation_euler.y=math.radians(-14 if i<2 else 20)
 for s,k in [(-1,'L'),(1,'R')]:
  ell('hair_side_'+k,(s*.379,.017,1.654),(.060,.120,.161),ink,segments=24,rings=16)
 for i in range(4):
  z=1.833+i*.013;x=-.252+i*.012
  curve('hair_strand_'+str(i),[(x,-.187,z),(-.136,-.193,z+.021),(.004,-.186,z+.026),(.112,-.178,z+.013)],.005,strand)
 save(HERE/'accessories'/'short_hair.blend');export(HERE/'accessories'/'short_hair.glb')
 clear();ink=mat('Hair chestnut','#392727',.78);strand=mat('Hair chestnut highlight','#5F4037',.72)
 ell('hair_bob_back',(0,.094,1.571),(.425,.189,.386),ink,segments=32,rings=24)
 for s,k in [(-1,'L'),(1,'R')]:
  ell('hair_bob_side_'+k,(s*.366,-.021,1.533),(.108,.128,.304),ink,segments=24,rings=16)
 for i,(x,z,ang) in enumerate([(-.21,1.80,-17),(-.04,1.826,-12),(.17,1.778,19)]):
  o=ell('hair_bob_fringe_'+str(i),(x,-.133,z),(.208,.067,.099),ink,segments=24,rings=16);o.rotation_euler.y=math.radians(ang)
 for i in range(4):
  z=1.835+i*.012;curve('hair_bob_strand_'+str(i),[(-.27,-.181,z-.026),(-.15,-.192,z),(.007,-.192,z+.015),(.13,-.172,z-.01)],.006,strand)
 save(HERE/'accessories'/'bob_hair.blend');export(HERE/'accessories'/'bob_hair.glb')
def fitsize():
 for t in COLORS:
  clear()
  make(t)
  bpy.context.scene.unit_settings.system='METRIC'
  bpy.context.scene.unit_settings.scale_length=1.0
  save(HERE/'bases'/('base_'+t+'.blend'));export(HERE/'bases'/('base_'+t+'.glb'))
def main():
 clear()
 fitsize();accessories()
if __name__=='__main__':main()
