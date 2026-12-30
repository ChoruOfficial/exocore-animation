"""Original illustrated environment plates for the Choru anime, as editable SVG drawings."""
import sys,random,math,subprocess
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from draw_veranda import *
P=Path(__file__).resolve().parent
from xml.sax.saxutils import escape
defs=DEFS+"""
<linearGradient id="road" x1="0" y1="0" x2=".18" y2="1"><stop stop-color="#aaa69b"/><stop offset="1" stop-color="#c9b9a2"/></linearGradient>
<linearGradient id="terracotta" x1="0" y1="0" x2=".25" y2="1"><stop stop-color="#c38c71"/><stop offset="1" stop-color="#8f6551"/></linearGradient>
<linearGradient id="river" x1="0" y1="0" x2="0.1" y2="1"><stop stop-color="#94c4c4"/><stop offset=".55" stop-color="#659aa0"/><stop offset="1" stop-color="#497e89"/></linearGradient>
<linearGradient id="grass" x1="0" y1="0" x2=".2" y2="1"><stop stop-color="#8ba76b"/><stop offset=".6" stop-color="#9cb679"/><stop offset="1" stop-color="#6d9660"/></linearGradient>
<linearGradient id="store" x1="0" y1="0" x2="1" y2=".7"><stop stop-color="#c4d2a5"/><stop offset=".6" stop-color="#ebdba3"/><stop offset="1" stop-color="#c6ab78"/></linearGradient>
<linearGradient id="awning" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#efe3bf"/><stop offset="1" stop-color="#b9b087"/></linearGradient>
<linearGradient id="gate" x1="0" y1="0" x2="1" y2=".2"><stop stop-color="#47796e"/><stop offset="1" stop-color="#2e5b55"/></linearGradient>
"""
def txt(x,y,s,size=28,fill='#394f47',weight='normal',anchor='middle'):
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{escape(s)}</text>'
def sky():
 return rect(0,0,W,H,'url(#sky)')+raster_embed('Choru-cloud-detail.png',0,0,1600,450,.96)
def texture(seed,coords,count=900,palette=('#9e927e','#f3e2c3','#877f72')):
 r=random.Random(seed);x0,y0,x1,y1=coords
 return ''.join(ell(r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(.5,2.6),r.uniform(.25,1.05),r.choice(palette),r.uniform(.05,.2)) for _ in range(count))
def roof(a,b,c,d,shade='url(#terracotta)'):
 o=poly([a,b,c,d],shade,'#78604f',2)
 for i in range(23):
  t=i/22;p=lr(a,b,t);q=lr(d,c,t);o+=line(p,q,'#765644',1.6,.6)+line((p[0]+4,p[1]),(q[0]+4,q[1]),'#e7b799',1.1,.6)
 return o
def window(x,y,w,h):
 o=rect(x-7,y-7,w+14,h+14,'#ad9471',3)+rect(x,y,w,h,'url(#glass)',2)
 o+=poly([(x+4,y+3),(x+w*.54,y+3),(x+8,y+h*.72)],'#c9e1d3',None,1,.38)
 for k in range(1,3):
  o+=line((x+w*k/3,y),(x+w*k/3,y+h),'#405e52',4)+line((x,y+h*k/3),(x+w,y+h*k/3),'#405e52',4)
 return o
def house(x,y,w,h,wall,seed):
 o=rect(x,y,w,h,wall)+rect(x,y+h*.83,w,h*.17,'#849681')
 o+=roof((x-15,y+8),(x+w*.20,y-h*.37),(x+w*.80,y-h*.37),(x+w+15,y+8))
 # second plane for pitched ridge
 o+=poly([(x+w*.20,y-h*.37),(x+w*.80,y-h*.37),(x+w+15,y+8),(x+w*.63,y+8)],'#a9785d',None,1,.46)
 o+=rect(x-15,y+2,w+30,12,'#e0c9a2')+rect(x,y+14,w,13,'#847c68',0,.30)
 o+=window(x+w*.1,y+h*.25,w*.25,h*.33)+window(x+w*.61,y+h*.25,w*.20,h*.32)
 o+=rect(x+w*.39,y+h*.18,w*.18,h*.82,'url(#wood)')+rect(x+w*.40,y+h*.19,w*.15,h*.36,'#81644e',1,.28)
 return o
def powerpole(x,y,h):
 o=poly([(x-8,y),(x+9,y),(x+5,y-h),(x-4,y-h)],'#7b7c75','#575d59',1)
 o+=line((x-31,y-h+24),(x+29,y-h+24),'#555d57',6)
 for xx in [x-26,x,x+25]:o+=ell(xx,y-h+19,4,6,'#c7c2aa')
 return o
def street():
 a=[sky(),path('M0 430 Q300 298 580 364 T 1090 340 T1600 390 V680 H0 Z','#9caa82')]
 # Far neighborhood beyond road
 for i in range(8):
  x=20+i*230;a.append(bush(x,413,130,102,101+i,220,False,False))
 for i,(x,y,w,h,c) in enumerate([(515,413,155,132,'#ded0ae'),(690,438,130,112,'#b4c3a5'),(812,443,145,118,'#d5b8a1'),(1085,410,220,160,'#dde0bc')]):
  a.append(house(x,y,w,h,c,i))
 # Street perspective with sidewalk left, gates and curb right
 a.append(poly([(0,552),(659,473),(905,481),(1600,535),(1600,900),(0,900)],'url(#road)'))
 a.append(poly([(0,640),(615,486),(673,481),(110,900),(0,900)],'#cebfa3','#a29a87',1.5))
 a.append(poly([(0,623),(620,480),(635,486),(0,649)],'#e6d8b8'))
 a.append(poly([(930,475),(1600,545),(1600,900),(1480,900)],'#d7ccb4','#b2a892',2))
 a.append(poly([(922,475),(1600,553),(1600,569),(930,484)],'#8b8f80'))
 for i,x in enumerate(range(60,1600,220)):
  a.append(line((750,477),(x,900),'#b4ac98',1.3,.35))
 # Center road marking, faded chips
 for k in range(7):
  y=500+int(k*k*8);x=814+(y-480)*.25;ww=5+(y-480)*.035;ll=10+(y-480)*.08
  a.append(poly([(x-ww,y),(x+ww,y),(x+ww+ll*.23,y+ll),(x-ww+ll*.23,y+ll)],'#eee5cf',None,1,.72))
 a.append(texture(501,(0,530,1600,900),3000));a.append(poly([(0,607),(250,572),(650,790),(580,825),(0,723)],'#777d6a',None,1,.16));a.append(poly([(1600,570),(1280,531),(1080,715),(1600,860)],'#77776b',None,1,.12))
 # Left roadside homes, angled roofs/low wall
 a.append(house(-70,260,570,314,'#e3d2aa',4))
 a.append(poly([(0,490),(460,421),(622,462),(0,605)],'#d0c7aa','#a39d83',2))
 a.append(poly([(0,489),(460,421),(622,450),(0,516)],'#ece0bf'))
 for x in [25,150,285,410,540]:
  y=490-x*.11;a.append(poly([(x,y),(x+22,y-3),(x+22,y+101),(x,y+105)],'#f3e3c4','#b7a785',1))
 a.append(palm(270,500,440,5))
 for j,x in enumerate([50,185,350,510]):a.append(bush(x,486-x*.10,75,52,30+j,160,j%2==0))
 # Right street-facing residence and iron gate
 a.append(house(1160,253,505,316,'#c7d2b6',7))
 a.append(poly([(1090,478),(1600,575),(1600,720),(1110,535)],'#e1d7bb','#a8a286',2))
 a.append(poly([(1090,478),(1600,575),(1600,591),(1090,490)],'#f0e2c6'))
 a.append(poly([(1240,515),(1510,565),(1510,697),(1240,595)],'url(#gate)','#3e6256',2))
 for j in range(11):
  t=j/10;a.append(line(lr((1240,515),(1510,565),t),lr((1240,595),(1510,697),t),'#b0bbaa',2))
 a.append(pot(1190,663,.84,41));a.append(pot(1550,788,1.2,12))
 a.append(powerpole(430,589,420));a.append(powerpole(1050,525,290));a.append(powerpole(1460,640,540))
 a.append(path('M 0 65 Q 205 117 430 192 Q 690 219 1050 256 Q 1240 184 1460 123 L 1600 103','none','#535c58',2.5,.85))
 a.append(path('M0 88 Q230 142 430 213 Q760 232 1050 270 Q1280 205 1460 143 L1600 126','none','#545b56',1.5,.72))
 # parked tricycle silhouette with metal canopy and rims, far roadside
 a.append(ell(1011,590,72,13,'#696d63',.22))
 for x in [973,1051]:a.append(ell(x,580,21,29,'#404c4a')+ell(x,580,12,18,'#bfc1ad')+ell(x,580,5,8,'#687a71'))
 a.append(poly([(963,519),(1011,501),(1073,516),(1080,568),(970,570)],'#7d938e','#4d6963',1.8))
 a.append(poly([(951,505),(1007,477),(1079,490),(1091,512),(950,518)],'#b08659','#665c4c',2))
 a.append(rect(985,517,67,38,'#c1d9d1',4));a.append(line((1019,516),(1019,557),'#5d7c76',3));a.append(rect(964,554,106,13,'#d2a858'))
 a.append(raster_embed('Choru-leaf-detail.png',-160,-190,420,315,.78))
 return ''.join(a)
def store():
 a=[sky()]
 # back street and shade vegetation
 a.append(palm(1337,536,420,17));a.append(palm(1505,557,310,18))
 for j,x in enumerate([60,254,1320,1450,1580]):a.append(bush(x,465,120,100,200+j,225,j%2==0))
 a.append(poly([(0,575),(1600,526),(1600,900),(0,900)],'url(#path)'))
 a.append(texture(31,(0,560,1600,900),2400));a.append(poly([(82,600),(1268,579),(1500,763),(250,819),(0,744)],'#6c725b',None,1,.17))
 # actual store front, side wall, storefront sign awning
 a.append(poly([(110,194),(1223,165),(1285,610),(100,645)],'url(#store)','#8f956c',2))
 a.append(poly([(1223,165),(1437,264),(1470,599),(1285,610)],'#b2b68d','#839271',2))
 a.append(roof((70,190),(1240,126),(1302,185),(50,225),'url(#terracotta)'))
 a.append(poly([(65,225),(1305,185),(1305,212),(65,254)],'#89775e'))
 a.append(rect(159,250,970,92,'#f4e4b8',8));a.append(rect(170,259,948,74,'#3c7e6c',4))
 a.append(txt(644,309,'ALING NENA  •  SARI-SARI STORE',38,'#ffeed1','bold'))
 # recessed shadow of window and merchandise shelves
 a.append(rect(178,355,906,255,'#4c5a4d',5));a.append(rect(194,369,874,224,'#85765a',4))
 for y in [413,473,539,591]:a.append(rect(200,y,860,8,'#d3ba8b'))
 r=random.Random(55)
 pal=['#b46559','#e0ba6b','#7d9f6c','#87aeb1','#d9d1a4','#c5a2a1']
 # products small distinct rectangles, bottles & jars
 for row,yy in enumerate([375,435,497,551]):
  for k in range(30):
   x=207+k*28;hh=r.randint(24,35);c=r.choice(pal)
   if (k+row)%5==0:
    a.append(rect(x+7,yy+13,13,hh-7,c,3));a.append(rect(x+9,yy+7,9,8,'#dbd2b4',1));a.append(rect(x+8,yy+20,11,8,'#eee0c6',1))
   else:
    a.append(rect(x,yy+6,22,hh,c,1));a.append(rect(x+2,yy+11,18,7,'#f5e1bc',1,.85));a.append(line((x+4,yy+23),(x+19,yy+23),'#556d5e',1,.65))
 # vertical window grilles
 for x in range(198,1080,73):a.append(rect(x,361,7,242,'#6d6750',1,.85))
 a.append(rect(166,604,948,33,'url(#wood)',2));a.append(rect(158,601,967,8,'#dfc79a',1));a.append(rect(185,637,905,106,'#afbb93'))
 a.append(rect(185,705,905,38,'#789477'))
 # two hanging strings of sachets over window
 for j,x in enumerate([225,280,349,914,989,1040]):
  for k in range(5):
   y=354+k*31;a.append(rect(x,y,22,28,pal[(j+k)%6],1));a.append(rect(x+3,y+6,16,7,'#f9e4be',1,.8))
 # striped canvas awning edge and posts
 a.append(poly([(113,332),(1160,305),(1249,355),(28,382)],'url(#awning)','#b0a486',2))
 for k in range(12):
  t=k/12;u=t+.041
  a.append(poly([lr((113,332),(1160,305),t),lr((113,332),(1160,305),u),lr((28,382),(1249,355),u),lr((28,382),(1249,355),t)],'#9baa88',None,1,.8))
 for x in [48,1230]:a.append(rect(x,380,17,365,'url(#column)',2))
 a.append(poly([(32,382),(1249,357),(1249,371),(32,396)],'#8f9b7c'))
 # crates, wooden stool, coconut and plant
 for j,x in enumerate([1078,1172]):
  y=658+j*16;a.append(rect(x,y,90,74,'#b17c53',4));a.append(rect(x+8,y+9,74,11,'#dca473',2));a.append(rect(x+8,y+27,74,8,'#dca473',2));a.append(rect(x+8,y+45,74,8,'#dca473',2))
 a.append(pot(1380,761,1.12,50));a.append(pot(101,778,.85,51,plant='green'))
 a.append(ell(1334,804,115,17,'#697354',.19))
 a.append(rect(1310,700,105,19,'#886446',3));a.append(poly([(1320,717),(1330,717),(1324,797),(1314,797)],'#75634f'));a.append(poly([(1390,717),(1400,717),(1410,795),(1400,795)],'#75634f'))
 for k in range(4):a.append(line((0,779+k*39),(1600,814+k*39),'#9b937e',1,.45))
 return ''.join(a)
def park():
 a=[sky()]
 # distant mountain riverbank and forest
 a.append(path('M0 345 Q118 238 224 315 T470 301 Q615 210 770 323 T1200 290 Q1450 237 1600 320 L1600 544 H0 Z','#a3bd9b'))
 a.append(path('M0 413 Q210 322 393 397 T790 370 T1150 381 T1600 375 L1600 540 H0 Z','#7d9d7f'))
 for j,x in enumerate(range(-30,1650,145)):a.append(bush(x,427,105,73,300+j,140,False,False))
 a.append(poly([(0,460),(1600,444),(1600,678),(0,671)],'url(#river)'))
 r=random.Random(85)
 for k in range(420):
  x=r.uniform(0,1600);y=r.uniform(458,665);l=r.uniform(5,60)*(0.5+(y-450)/210)
  a.append(line((x,y),(x+l,y+r.uniform(-1.4,1.4)),r.choice(['#c8e1d5','#a1c8be','#608f94','#b1d1cd']),r.uniform(.5,2.5),r.uniform(.12,.65)))
 a.append(path('M0 631 Q440 613 848 648 T1600 603 L1600 900 H0 Z','url(#grass)','#739068',2))
 # winding walkway across the scene, light cobble
 a.append(path('M-30 789 Q430 630 777 735 T1600 662 L1600 900 H0 Z','url(#path)','#a49a7f',3))
 a.append(path('M-30 778 Q430 620 777 724 T1600 652','none','#e2d8b6',7))
 a.append(texture(80,(0,779,1600,900),2500));a.append(path('M0 780 Q175 730 280 760 T470 820 Q330 843 270 900 H0 Z','#667c59',None,1,.17))
 # wooden riverside rail, intermittent posts
 for x in range(-10,1600,180):
  y=635+18*math.sin(x/700)
  a.append(rect(x,y-86,15,100,'#84694d',2));a.append(rect(x-5,y-92,25,12,'#ad8b60',3))
 a.append(path('M-10 563 Q750 578 1600 551','none','#a48157',12))
 a.append(path('M-10 598 Q750 613 1600 586','none','#866f52',8))
 # park bench with plank texture, shadow on grass
 a.append(ell(1215,786,185,23,'#5b7561',.34))
 for x in [1080,1360]:
  a.append(path(f'M{x} 740 L{x-15} 786 M{x} 740 L{x+22} 786 M{x} 738 L{x+4} 663','none','#4d6257',9))
 for k in range(4):
  a.append(rect(1055,654+k*18,332,13,'url(#wood)',2));a.append(rect(1062,655+k*18,319,2,'#d8b186',0,.6))
 a.append(poly([(1055,742),(1384,742),(1410,759),(1028,759)],'url(#wood)','#685d49',2))
 # banyan-like shaded tree, natural leaf masses and textured branch
 a.append(path('M-30 900 Q84 658 113 477 Q164 237 64 106 L183 29 Q217 239 209 387 Q260 290 405 190 L445 250 Q326 350 218 530 Q177 700 188 900 Z','url(#trunk)','#766d4e',2))
 a.append(path('M95 835 Q119 637 158 520 Q185 405 157 278','none','#756c4d',5,.55))
 for j,(x,y,rx,ry) in enumerate([(0,90,240,190),(211,92,230,158),(414,115,200,140),(573,27,150,109)]):a.append(bush(x,y,rx,ry,410+j,550,j==2,True))
 a.append(raster_embed('Choru-leaf-detail.png',1120,-70,500,320,.87))
 # flowers and grass tufts in foreground edge
 for j,x in enumerate([5,63,145,1500,1580]):
  a.append(bush(x,880,70,42,490+j,170,True))
 return ''.join(a)
def gate():
 a=[sky()]
 for j,x in enumerate(range(-10,1610,180)):a.append(bush(x,407,115,120,600+j,200,False,True))
 # school building set back behind entry
 a.append(rect(345,330,935,260,'#eee0b8'));a.append(roof((302,332),(440,235),(1170,235),(1320,332),'url(#terracotta)'))
 for row in range(2):
  for x in range(390,1240,125):a.append(window(x,355+row*100,82,67))
 a.append(rect(345,444,935,11,'#7f937f'))
 a.append(poly([(0,637),(1600,596),(1600,900),(0,900)],'url(#road)'))
 a.append(texture(77,(0,633,1600,900),2700));a.append(poly([(0,630),(385,624),(674,777),(301,749),(0,685)],'#68766a',None,1,.14));a.append(poly([(1600,600),(1200,619),(1053,773),(1600,705)],'#68766a',None,1,.14))
 a.append(poly([(0,610),(1600,577),(1600,622),(0,652)],'#d7cdb5','#aaa596',2))
 # concrete entry walls, large central sign and gates open
 a.append(rect(0,446,380,190,'#e9ddbc'));a.append(rect(1210,446,390,190,'#e0d7b8'))
 for x in [30,170,310,1225,1365,1505]:
  a.append(rect(x,427,44,223,'url(#column)',2));a.append(rect(x-7,423,58,15,'#f1e4c8',3));a.append(rect(x-4,620,52,29,'#66836e',2))
 a.append(rect(356,285,57,378,'url(#column)',3));a.append(rect(1188,285,57,378,'url(#column)',3))
 a.append(rect(341,280,86,23,'#f2e3c4',3));a.append(rect(1175,280,86,23,'#f2e3c4',3))
 a.append(path('M385 295 Q790 111 1217 295 L1218 339 Q800 203 385 339 Z','#e6d6af','#a39772',3))
 a.append(path('M406 301 Q798 149 1195 301','none','#a89b76',3))
 a.append(rect(570,216,459,64,'#426c60',5));a.append(txt(800,258,'MABUHAY HIGH SCHOOL',30,'#f5eccd','bold'))
 # open side gate leaves in perspective
 for pts2 in [[(416,348),(567,397),(567,622),(416,657)],[(1185,348),(1034,397),(1034,622),(1185,657)]]:
  a.append(poly(pts2,'#547a6e','#385c54',4,.92))
  for j in range(1,9):
   t=j/9;a.append(line(lr(pts2[0],pts2[1],t),lr(pts2[3],pts2[2],t),'#b1c2ae',2))
  a.append(line(lr(pts2[0],pts2[3],.48),lr(pts2[1],pts2[2],.48),'#355e54',5))
 a.append(palm(190,570,440,30));a.append(palm(1425,575,442,42))
 a.append(pot(290,701,.90,29));a.append(pot(1307,696,.93,30))
 a.append(raster_embed('Choru-leaf-detail.png',-50,-105,370,260,.74))
 # lane stripe, sun cast shadow at bottom
 a.append(poly([(0,830),(1600,800),(1600,835),(0,872)],'#e7e1c7',None,1,.63))
 return ''.join(a)
def main():
 for name,fn in [('barangay-street',street),('sari-sari-store',store),('riverside-park',park),('school-gate',gate)]:
  file=P/(name+'.svg');file.write_text(svg(fn(),defs))
  dst=P/(name+'.png')
  subprocess.run(['inkscape',str(file),'--export-type=png','--export-filename='+str(dst)],check=True,stdout=subprocess.DEVNULL)
  Image.open(dst).convert('RGB').save(P/(name+'.webp'),quality=94,method=4)
  print(name,flush=True)
if __name__=='__main__':main()
