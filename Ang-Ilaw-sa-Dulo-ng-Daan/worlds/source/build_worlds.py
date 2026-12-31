"""Original reusable Filipino interiors, generated entirely from geometry and authored texture maps.
Run: blender -b -t 4 -P source/build_worlds.py -- classroom|house
"""
import bpy, math, numpy as np, os, sys, json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
KIND=sys.argv[-1]
if KIND not in ('classroom','house'): raise ValueError(KIND)
OUT=Path(os.environ.get('EXO_WORLD_OUT',str(ROOT/KIND)));OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in bpy.data.materials: bpy.data.materials.remove(m)
scene=bpy.context.scene
rng=np.random.default_rng(1605)
def rgba(c): return (*c,1) if len(c)==3 else c
def mat(name,color,rough=.6,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba(color);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba(color);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def image(name,a):
 h,w,c=a.shape;im=bpy.data.images.new(name,width=w,height=h,alpha=True)
 im.pixels.foreach_set(np.dstack((np.clip(a,0,1),np.ones((h,w),dtype=np.float32))).astype(np.float32).ravel())
 im.filepath_raw=str(OUT/(name+'.png'));im.file_format='PNG';im.save();im.pack()
 return im
def texture_mat(name,col,rough=.32,grain=True):
 n=512;y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
 phase=x*82+1.5*np.sin(y*11)+.28*np.sin(y*43)+.14*np.sin(y*81+x*9)
 lines=(np.sin(phase*math.tau)+.65*np.sin(phase*1.57*math.tau)+.28*np.sin(phase*3.2*math.tau))
 knots=0
 for cx,cy in [(0.28,.25),(.71,.8)]:
  r=np.sqrt(((x-cx)*2.4)**2+((y-cy)*.55)**2)
  knots+=np.sin(r*145)*np.exp(-r*13)*.11
 if grain:
  val=0.83+.12*lines+knots+.025*rng.normal(size=(n,n))+.04*np.sin(x*9+y*3)
 else: val=.92+.025*lines+.023*rng.normal(size=(n,n))
 a=np.clip(np.array(col)[None,None,:]*val[:,:,None],.01,.98)
 im=image(name+'_base',a);m=mat(name,col,rough);nt=m.node_tree;p=nt.nodes.get('Principled BSDF');tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.links.new(tex.outputs['Color'],p.inputs['Base Color'])
 # Real non-destructive microtexture in Blender, baked base-color map is glTF compatible.
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13 if grain else .05;bump.inputs['Distance'].default_value=.009 if grain else .005;nt.links.new(tex.outputs['Color'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
wood=[texture_mat('Varnished_Narra_'+str(i),c,.32) for i,c in enumerate(((.78,.43,.20),(.68,.32,.105),(.86,.49,.24)))]
darkwood=texture_mat('Dark_Desk_Narra',(.45,.235,.11),.26)
plaster=texture_mat('Warm_Ivory_Plaster',(.76,.68,.48),.83,False)
housewall=texture_mat('Cafe_Cream_Plaster',(.81,.71,.55),.8,False)
ceiling=mat('Ceiling_Ivory',(.77,.74,.65),.82)
green=mat('Sage_Wainscot',(.21,.40,.30),.45)
teal=mat('Traditional_Teal_Louvre',(.11,.30,.29),.5)
metal=mat('Charcoal_Steel',(.045,.065,.06),.25,.6)
brass=mat('Brushed_Brass',(.58,.34,.07),.27,.75)
cream=mat('Cream_Paper',(.94,.92,.81),.82)
paper=mat('Plain_Paper',(.96,.95,.90),.8)
line=mat('Ink_Blue',(.07,.15,.23),.76)
chalk=mat('Chalk',(.82,.87,.69),.9)
chalkboard=mat('Blackboard_Deep_Green',(.045,.15,.085),.85)
red=mat('Crimson_Red',(.64,.045,.045),.5)
blue=mat('Schoolbook_Blue',(.055,.20,.60),.4)
yellow=mat('Warm_Yellow',(.93,.60,.04),.48)
navy=mat('Seat_Cobalt',(.045,.16,.34),.42)
pink=mat('Terracotta',(.65,.20,.09),.65)
white=mat('Matte_White',(.88,.86,.78),.53)
greenleaf=mat('Fresh_Leaves',(.12,.32,.09),.65)
greenlight=mat('Tender_Leaves',(.24,.48,.13),.65)
glass=mat('Window_Glass_Sheen',(.61,.83,.88),.14,.05)
p=glass.node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=.65;p.inputs['Alpha'].default_value=.28;glass.diffuse_color=(.61,.83,.88,.28)
m_em=mat('Practical_Emissive',(.95,.81,.40),.4);p=m_em.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.80,.45,1);p.inputs['Emission Strength'].default_value=2.4
objects=[]
def link(o,m):
 o.data.materials.append(m);objects.append(o);return o
def cube(name,loc,size,m,bevel=0,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:o.rotation_euler=rot
 if bevel:
  b=o.modifiers.new('Edge_luster','BEVEL');b.width=bevel;b.segments=2
  b=o.modifiers.new('Face_normals','WEIGHTED_NORMAL')
 return link(o,m)
def cyl(name,loc,r,dep,m,rot=None,verts=16):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=dep,location=loc);o=bpy.context.object;o.name=name
 if rot:o.rotation_euler=rot
 return link(o,m)
def uvball(name,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc);o=bpy.context.object;o.name=name;o.scale=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for f in o.data.polygons:f.use_smooth=True
 return link(o,m)
def stick(name,a,b,r,m):
 a,b=Vector(a),Vector(b);o=cyl(name,(a+b)/2,r,(b-a).length,m,verts=10);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def text(name,label,loc,size,m,rot=(math.pi/2,0,0),align='LEFT'):
 c=bpy.data.curves.new(name,'FONT');c.body=label;c.align_x=align;c.size=size;c.extrude=0
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
 o.data.materials.append(m);objects.append(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object
def board(name,x,y,z,w,d,m):
 return cube(name,(x,y,z),(w,d,.04),m,.008)
def floor():
 # staggered boards, useful individual object IDs; wide grain runs along Y.
 cube('Underfloor',(0,0,-.13),(7.4,9.1,.16),darkwood)
 i=0
 for ix in range(24):
  x=-3.59+.312*ix
  for iy in range(6):
   y=-4.5+1.55*iy+(0.765 if ix%2 else 0)
   if y>4.46:continue
   length=min(1.54,4.5-(y-.77)) if y+.77>4.5 else 1.54
   if y-.77<-4.5:length=y+.77+4.5;y=-4.5+length/2
   if length<.02:continue
   cube('Floorboard_%03d'%i,(x,y,-.035),(.307,length,.065),wood[(ix+iy)%3]);i+=1
def shell(wall):
 floor()
 cube('BackWall',(0,4.52,1.64),(7.4,.17,3.28),wall)
 cube('LeftWall',(-3.70,.2,1.64),(.16,8.65,3.28),wall)
 cube('RightWallLower',(3.7,.2,.47),(.16,8.65,.94),wall)
 cube('RightWallUpper',(3.7,.2,2.93),(.16,8.65,.70),wall)
 # right openings y -2.75..-1.0, -.7..1.05, 1.35..3.1, structural walls
 for a,b in [(-4.12,-2.80),(-1.07,-.72),(1.01,1.36),(3.09,4.49)]:
  cube('RightWallPier', (3.70,(a+b)/2,1.76),(.16,b-a,1.64),wall)
 for y in (-1.94,.15,2.23): window(y)
 # Some of the ceiling left open over camera front, avoiding clipping while keeping roof visible.
 cube('Ceiling',(0,.9,3.31),(7.4,7.2,.14),ceiling)
 for y in [-2.4,-.2,2.0,4.15]:cube('ExposedCeilingJoist',(0,y,3.18),(7.25,.13,.14),darkwood,.012)
 for y in [-3.7,4.3]:
  cube('SkirtingBack' if y>0 else 'SkirtingFront', (0,y+.05,.10),(7.25,.06,.18),darkwood)
 cube('SkirtingWest',(-3.58,.15,.10),(.065,8.6,.17),darkwood)
 cube('SkirtingEast',(3.58,.15,.10),(.065,8.6,.17),darkwood)
 # brighter outside glimpses
 cube('ExteriorGround',(5.0,0,-.1),(2.6,10,.16),greenleaf)
 for y in (-3.8,-.6,2.2,4.5):
  stick('OutdoorTrunk',(5.5,y,0),(5.5,y,2.9),.06,darkwood)
  for j in range(4):uvball('OutdoorTree',(5.4+.12*(j%2),y+.32*(j-1.5),2.7+.2*j),(.5,.7,.5),greenlight if j%2 else greenleaf)
def window(y):
 # Open jalousie frames & thin tilted panes. Frame members real solids cast stripe shadows.
 for z in (.98,2.57):cube('JalousieFrame',(3.61,y,z),(.18,1.83,.12),teal,.009)
 for dy in (-.87,0,.87):cube('JalousieMullion',(3.61,y+dy,1.77),(.16,.075,1.6),teal,.006)
 for i in range(9):
  z=1.08+i*.165
  for side in (-.45,.45):
   # warm slats thin bars plus glass. Glass transparent shadows from sun are disabled on pane with Cycles property.
   cube('JalousieSlatEdge',(3.56,y+side,z),(.09,.78,.025),white,.002)
   pane=cube('JalousieTiltedGlass',(3.65,y+side,z+.045),(.011,.78,.125),glass,rot=(0,.42,0))
   try:pane.visible_shadow=False
   except:pass
 cube('WindowSill',(3.50,y,.93),(.42,1.89,.12),darkwood,.016)
def hanging_bulb(x,y,z):
 stick('Wire',(x,y,3.13),(x,y,z+.12),.009,metal)
 cyl('LampSocket',(x,y,z+.1),.045,.1,metal)
 uvball('WarmPracticalBulb',(x,y,z),(.07,.07,.10),m_em)
def book(x,y,z,angle=0,m=blue,size=(.25,.36,.045)):
 o=cube('BookCover',(x,y,z),size,m,.009,rot=(0,0,angle))
 cube('Book_Page_Block',(x,y,z+.008),(size[0]*.91,size[1]*.93,size[2]*.70),cream,.003,rot=(0,0,angle))
 cube('BookCoverTop',(x,y,z+size[2]*.42),(size[0],size[1],.008),m,.002,rot=(0,0,angle))
def notebook(x,y,z):
 board('Notebook_Open_Left',x-.12,y,z,.235,.31,cream)
 board('Notebook_Open_Right',x+.12,y,z,.235,.31,paper)
 stick('NotebookSpine',(x,y-.155,z+.03),(x,y+.155,z+.03),.006,metal)
 for i in range(9):
  for dx in (-.12,.12):cube('NotebookInkRule',(x+dx,y-.122+i*.026,z+.022),(.195,.002,.0018),line)
def pencil(x,y,z):
 o=cyl('Pencil_Body',(x,y,z),.009,.205,yellow,rot=(math.pi/2,0,0),verts=8)
 cyl('Pencil_Eraser',(x,y-.109,z),.009,.022,red,rot=(math.pi/2,0,0),verts=8)
 bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.009,radius2=0,depth=.033,location=(x,y+.118,z),rotation=(math.pi/2,0,0));link(bpy.context.object,darkwood).name='Pencil_Graphite_Tip'
def desk(x,y,variant):
 cube('StudentDesk_Oiled_Tabletop',(x,y,.84),(1.15,.67,.095),darkwood,.026)
 for dx in (-.48,.48):
  for dy in (-.26,.26):
   cube('DeskTubularSteelLeg',(x+dx,y+dy,.4),(.045,.045,.82),metal,.009)
  cube('DeskSideRail',(x+dx,y,.36),(.035,.54,.035),metal,.004)
 cube('DeskModestyPanel',(x,y+.25,.69),(.95,.035,.19),wood[variant%3],.008)
 # Chairs behind desk (towards +Y).
 cy=y+.64
 for dx in (-.2,.2):
  for dy in (-.18,.18):
   cube('ChairLeg',(x+dx,cy+dy,.245),(.028,.028,.49),metal,.006,rot=(0,.035 if dx>0 else -.035,0))
  cube('ChairBackTube',(x+dx,cy+.16,.72),(.028,.028,.52),metal,.005)
 cube('ChairSeat',(x,cy,.5),(.46,.42,.07),wood[2],.028)
 cube('ChairBackrest',(x,cy+.18,.86),(.46,.055,.27),wood[0],.018)
 if variant%3==0:notebook(x-.10,y,.905);pencil(x+.28,y-.10,.91)
 elif variant%3==1:book(x+.10,y,.91,.17,blue);pencil(x-.25,y,.91)
 else:book(x,y,.91,-.19,yellow);book(x-.14,y+.02,.956,.25,red)
def frame(x,z,label,w=.85,h=.52,back=cream):
 cube('EducationalFrame',(x,4.405,z),(w,.055,h),darkwood,.023)
 cube('PosterMat',(x,4.366,z),(w-.08,.017,h-.09),back)
 text('PosterLabel',label,(x,4.35,z+.04),.085,line,align='CENTER')
def pennant_line():
 # original decorative classroom bunting geometry, no image textures.
 stick('BuntingCord',(-3.3,2.9,3.01),(3.3,2.9,3.01),.009,metal)
 for i in range(15):
  x=-3.13+i*.438;y=2.90;z=2.99
  me=bpy.data.meshes.new('BuntingTriangle');me.from_pydata([(x-.17,y,z),(x+.17,y,z),(x+.025,y-.015,z-.26)],[],[(0,1,2)]);me.update()
  o=bpy.data.objects.new('ColorPennant',me);bpy.context.collection.objects.link(o);link(o,[red,yellow,blue,greenlight,pink][i%5])
def classroom():
 shell(plaster)
 # green wainscot attached on rear and left, with rail.
 cube('BackGreenWainscot',(0,4.40,.58),(7.22,.04,1.12),green)
 cube('LeftGreenWainscot',(-3.60,.20,.58),(.04,8.65,1.12),green)
 cube('BackWallRail',(0,4.365,1.15),(7.22,.055,.06),darkwood,.009)
 cube('BackBlackboardFrame',(0,4.34,2.08),(3.7,.11,1.45),darkwood,.035)
 cube('BackBlackboard',(0,4.265,2.08),(3.52,.055,1.28),chalkboard,.01)
 cube('BlackboardChalkTray',(0,4.18,1.42),(3.57,.25,.064),darkwood,.018)
 text('BlackboardTitle','MUNTING LIWANAG',(0,4.225,2.56),.18,chalk,align='CENTER')
 for j,l in enumerate(['Agham  •  Disenyo  •  Komunidad','1. Magtanong   2. Subukan','3. Magbahagi   4. Magbago']):text('BlackboardHandwriting',l,(-1.43,4.224,2.24-j*.24),.123,chalk)
 # teacher desk at back left, independent teaching objects.
 desk(-2.45,3.46,1)
 for x,z,label in [(-2.72,2.85,'WIKA'),(-1.70,2.85,'AGHAM'),(1.70,2.85,'SINING'),(2.72,2.85,'BAYAN')]:frame(x,z,label,.73,.39)
 # Classroom rows arranged behind the open acting area.
 for ix,x in enumerate((-1.91,.25,2.34)):
  for iy,y in enumerate((.72,2.15)):desk(x,y,ix*2+iy)
 # teacher/storage cupboards and flag.
 cube('ClassStorage',(2.86,3.88,.94),(.93,1.04,1.88),green,.022)
 for i,dx in enumerate((-.21,.21)):
  cube('StorageDoor',(2.86+dx,3.34,.96),(.408,.04,1.74),teal,.014)
  cyl('StorageHandle',(2.86+dx*.35,3.30,.95),.024,.07,brass,rot=(math.pi/2,0,0))
 stick('PhilippineFlagPole',(-2.68,4.0,.28),(-2.68,4.0,2.73),.018,brass)
 # simple original flag depiction (no official seal): horizontal red and blue and white triangle.
 cube('PHFlagBlue',(-2.20,4.00,2.40),(.88,.014,.30),blue)
 cube('PHFlagRed',(-2.20,4.00,2.10),(.88,.014,.30),red)
 me=bpy.data.meshes.new('PHFlagTriangle');me.from_pydata([(-2.64,3.985,1.95),(-2.64,3.985,2.55),(-2.09,3.985,2.25)],[],[(0,1,2)]);me.update();o=bpy.data.objects.new('PHFlagWhiteTriangle',me);bpy.context.collection.objects.link(o);link(o,white)
 cyl('PHFlagSun',(-2.46,3.971,2.25),.08,.009,yellow,rot=(math.pi/2,0,0))
 pennant_line()
 for y in (0.0,2.15):
  cube('CeilingFluorescentFixture',(0,y,3.06),(1.36,.17,.085),white,.022)
  cube('CeilingPracticalTube',(0,y,2.99),(1.25,.078,.055),m_em,.018)
 # school bags, plants, old books.
 for x,y,m in [(-2.34,.38,red),(2.62,1.95,blue)]:
  cube('SchoolSatchelBody',(x,y,.26),(.27,.19,.42),m,.045)
  cube('SchoolSatchelPocket',(x,y-.11,.23),(.21,.055,.23),m,.025)
  stick('SatchelHandle',(x-.07,y,.47),(x+.07,y,.47),.012,metal)
def pot(name,x,y,z,r=.17):
 cyl(name+'_ClayPot',(x,y,z+.16),r,.32,pink)
 cyl(name+'_Soil',(x,y,z+.324),r*.89,.015,darkwood)
 for i in range(8):
  a=i*math.tau/8;tip=(x+.30*math.cos(a),y+.30*math.sin(a),z+.72+.06*math.sin(i))
  stick(name+'_Stem',(x,y,z+.31),tip,.011,greenleaf)
  o=uvball(name+'_Leaf',tip,(.085,.24,.046),greenlight if i%2 else greenleaf);o.rotation_euler[2]=a
def woven_mat(name,x,y,z,w,d):
 m=mat('Abaca_WovenFiber',(.63,.40,.17),.9)
 cube(name,(x,y,z),(w,d,.025),m)
 # seams, stripes, native mesh geometry.
 for i in range(20):cube(name+'_Stripe',(x-w/2+(i+.5)*w/20,y,z+.015),(.013,d-.04,.003),darkwood if i%3==0 else wood[2])
def house():
 shell(housewall)
 cube('BackWoodPanel',(0,4.405,.59),(7.2,.048,1.14),wood[0])
 cube('LeftWoodPanel',(-3.595,.23,.59),(.045,8.6,1.14),wood[0])
 cube('BackPanelChairRail',(0,4.35,1.15),(7.2,.08,.065),darkwood,.012)
 # Capiz inspired doors: luminous pane squares with wood grid.
 cube('CapizDoorOuter',(0,4.34,1.64),(1.74,.17,2.81),darkwood,.027)
 cube('CapizDoorSlab',(0,4.22,1.63),(1.58,.07,2.68),wood[2],.016)
 for ix in (-.5,0,.5):
  for iz in range(5):cube('CapizShellPane',(ix,4.17,1.46+iz*.26),(.43,.022,.21),cream,.01)
 for x in (-.77,-.265,.265,.77):cube('CapizVerticalGrid',(x,4.12,2.0),(.035,.025,1.35),darkwood)
 for j in range(6):cube('CapizHorizontalGrid',(0,4.12,1.34+j*.26),(1.58,.027,.035),darkwood)
 cyl('DoorRoundKnob',(.59,4.14,1.04),.048,.08,brass,rot=(math.pi/2,0,0))
 # Side cabinet and radio/traditional pottery.
 cube('BuffetSideboard',(-2.38,3.72,.70),(1.60,1.12,1.20),wood[0],.038)
 cube('BuffetVarnishedTop',(-2.38,3.72,1.34),(1.72,1.2,.13),darkwood,.028)
 for x in (-2.77,-1.98):
  cube('BuffetPanel',(x,3.12,.73),(.70,.04,.85),wood[2],.025)
  cyl('BuffetHandle',(x+.15,3.07,.76),.024,.08,brass,rot=(math.pi/2,0,0))
 cube('VintageRadio',(-2.46,3.65,1.52),(.62,.35,.28),darkwood,.042)
 cube('RadioSpeaker',(-2.47,3.46,1.52),(.49,.022,.16),cream,.01)
 for i in range(8):cube('RadioGrille',(-2.68+i*.06,3.445,1.52),(.008,.01,.145),metal)
 cyl('RadioDial',(-2.24,3.44,1.51),.036,.03,brass,rot=(math.pi/2,0,0))
 pot('WindowPlant',2.78,3.58,0,.26)
 pot('CabinetPlant',-1.83,3.45,1.41,.11)
 # Dining with carved/rounded tabletop, checked runner and dishes.
 x,y=1.65,1.45
 cube('DiningTableTop',(x,y,.82),(2.55,1.24,.115),darkwood,.04)
 for dx in (-1.10,1.10):
  for dy in (-.48,.48):cube('DiningTableLeg',(x+dx,y+dy,.40),(.12,.12,.8),wood[0],.018)
 cube('RunnerBase',(x,y,.885),(.61,1.15,.017),cream)
 for ix in range(4):
  for iy in range(8):
   if (ix+iy)%2:cube('RunnerCheck',(x-.23+ix*.152,y-.50+iy*.142,.897),(.145,.136,.005),red)
 for dx in (-.84,.84):
  cyl('CeramicPlate',(x+dx,y-.21,.888),.2,.024,white,verts=32)
  cyl('PlateInset',(x+dx,y-.21,.902),.151,.01,cream,verts=32)
  cyl('Cup',(x+dx+.21,y+.11,.95),.069,.13,cobalt if False else blue)
  # approximate bowl arroz
  uvball('BreadRoll',(x+dx,y-.21,.955),(.10,.07,.055),yellow)
 for dx,cy in ((-1.1,y+.84),(0,y+.84),(1.1,y+.84)):
  ox=x+dx
  for a in (-.25,.25):
   for b in (-.23,.23):cube('DiningChairLeg',(ox+a,cy+b,.255),(.065,.065,.51),darkwood,.012)
   cube('DiningChairBackPost',(ox+a,cy+.22,.73),(.065,.065,.55),darkwood,.009)
  cube('DiningChairSeat',(ox,cy,.53),(.58,.56,.07),wood[2],.025)
  cube('DiningChairBack',(ox,cy+.24,.88),(.58,.065,.30),wood[0],.023)
 # sofa lounge on left, acting stage remains front free.
 x,y=-2.0,.50
 cube('SofaWoodBase',(x,y,.27),(2.42,.92,.16),darkwood,.03)
 cushion=mat('SofaMossFabric',(.34,.42,.20),.85)
 pale=mat('SofaPillowCream',(.87,.75,.49),.83)
 for i in (-1,0,1):
  cube('SofaSeatCushion',(x+i*.75,y,.50),(.72,.86,.29),cushion,.075)
  cube('SofaBackCushion',(x+i*.75,y+.40,.87),(.72,.23,.70),cushion,.07,rot=(.08,0,0))
 for dx in (-1.16,1.16):cube('SofaWoodArm',(x+dx,y,.73),(.115,.94,.105),darkwood,.025)
 for dx in (-.65,.65):cube('SofaThrowPillow',(x+dx,y+.02,.75),(.36,.18,.36),pale,.07,rot=(.05,0,.08))
 woven_mat('AbacaLivingAreaRug',-1.8,-.75,.008,2.6,1.65)
 # Family wall frames (original abstract portraits and floral ornament, no copied imagery).
 for x,z,w,h in [(-2.56,2.2,1.0,.8),(-1.48,2.4,.7,.58),(2.28,2.25,.8,.65)]:
  cube('FamilyPortraitFrame',(x,4.32,z),(w,.11,h),darkwood,.024)
  cube('PortraitBack',(x,4.25,z),(w-.10,.016,h-.10),cream)
  uvball('PortraitAbstractHead',(x,4.228,z+.09),(.12,.025,.13),pink)
  uvball('PortraitAbstractBody',(x,4.227,z-.10),(.20,.025,.15),teal)
 # pendant fixtures over dining and lounging area.
 for x,y in [(-1.8,.5),(1.6,1.45)]:
  hanging_bulb(x,y,2.64)
  bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.33,radius2=.10,depth=.28,location=(x,y,2.79));link(bpy.context.object,cream).name='PendantWovenShade'
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,point,power,col,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,point);return o
if KIND=='classroom':classroom()
else:house()
# Cel-cinematic light rig. Warm direct sun outside windows; practical light fixtures and cool fill.
world=bpy.data.worlds.new('Sky_Warm_Daylight');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.73,1.0,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.32;scene.world=world
sun=bpy.data.lights.new('Golden_Jalousie_Sun','SUN');sun.energy=3.4;sun.angle=math.radians(6);sun.color=(1,.84,.61);o=bpy.data.objects.new('Golden_Jalousie_Sun',sun);bpy.context.collection.objects.link(o);o.location=(6,-1,4);aim(o,(-1,1,.15))
area('WarmWindowBounce',(3.35,1.1,2.15),(0,-.4,.9),850,(1,.83,.58),3.0)
area('OpenDoorSoftFill',(-.7,-4.35,2.35),(0,1.4,1.0),450,(.66,.82,1),4.0)
area('WarmPracticalIndoor',(0,2.2,3.02),(0,1.25,.2),120,(1,.73,.39),1.5)
# Exact camera readback; use these as starting stage in parent.
cam=bpy.data.cameras.new('StageCamera');o=bpy.data.objects.new('StageCamera',cam);bpy.context.collection.objects.link(o);o.location=(-2.1,-4.15,1.88);aim(o,(.10,1.35,1.42));cam.lens=25;scene.camera=o
scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False;scene.cycles.max_bounces=6;scene.cycles.transparent_max_bounces=12
scene.render.resolution_x=480;scene.render.resolution_y=854;scene.render.resolution_percentage=75
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.35
scene.render.film_transparent=False
# Keep named parts in separate thematic collections for editable Blender scenes.
collections={}
def category(n):
 for p,c in [('Floor','01 Architecture'),('Underfloor','01 Architecture'),('Back','01 Architecture'),('Right','01 Architecture'),('Left','01 Architecture'),('Ceiling','01 Architecture'),('Exposed','01 Architecture'),('Skirting','01 Architecture'),('Window','02 Windows'),('Jalousie','02 Windows'),('Desk','03 Furniture'),('Student','03 Furniture'),('Chair','03 Furniture'),('Dining','03 Furniture'),('Sofa','03 Furniture'),('Buffet','03 Furniture'),('ClassStorage','03 Furniture')]:
  if n.startswith(p):return c
 return '04 Props and Detail'
for ob in list(scene.objects):
 c=category(ob.name) if ob.type=='MESH' else '05 Lights and Cameras'
 if c not in collections:
  co=bpy.data.collections.new(c);scene.collection.children.link(co);collections[c]=co
 for old in list(ob.users_collection):old.objects.unlink(ob)
 collections[c].objects.link(ob)
scene['world_kind']=KIND;scene['actor_stage']='x -1.1..1.1, y -1.7..-0.4; z=0; camera front at y negative, height 1.88'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(KIND+'.blend')),compress=True)
# Native GLB with base color and metallic/roughness materials. Blender procedural bump remains in .blend.
bpy.ops.object.select_all(action='DESELECT')
for ob in scene.objects:
 if ob.type=='MESH':ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/(KIND+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO')
deps=bpy.context.evaluated_depsgraph_get()
tri=0
for ob in scene.objects:
 if ob.type=='MESH':
  me=ob.evaluated_get(deps).to_mesh();me.calc_loop_triangles();tri+=len(me.loop_triangles);ob.evaluated_get(deps).to_mesh_clear()
manifest={'id':'location/'+KIND+'-sunny-v2','name':KIND.capitalize()+' – Luminous Interior','geometry':KIND+'.glb','editable':KIND+'.blend','preview':KIND+'.jpg','axis':'Blender Z-up; glTF Y-up on export; origin floor center at (0,0,0)','stage_blender':{'x':[-1.1,1.1],'y':[-1.7,-.4],'z':0},'camera_blender':{'position':[-2.1,-4.15,1.88],'target':[.1,1.35,1.42],'lens_mm':25},'mesh_objects':len([o for o in scene.objects if o.type=='MESH']),'evaluated_triangles':tri,'shader':'GLB PBR base-color maps and scalar roughness/metalness; Blender scene includes micro-bump, real sun shadows, transparent louvers, emissive lamps and light rig; only verified native ExoMotion features may be claimed.','source': 'Entirely original generated geometry and procedural wood/plaster texture; no reference video imagery.'}
(OUT/'asset.json').write_text(json.dumps(manifest,indent=2))
scene.render.filepath=str(OUT/(KIND+'.jpg'))
bpy.ops.render.render(write_still=True)
print('WORLD_READY',json.dumps(manifest),flush=True)
