#!/usr/bin/env python3
"""Original layered anime veranda artwork, inspired by Choru's palette, not a school background.
The drawing uses hand-authored perspective geometry, seeded leaf/stone/stucco details,
and optional cropped authorized Choru cloud art. No flattened characters are in this plate."""
import math,random,io,base64,pathlib
from xml.sax.saxutils import escape
from PIL import Image,ImageDraw,ImageOps,ImageFilter
import subprocess
P=pathlib.Path(__file__).resolve().parent
W,H=1600,900
rng=random.Random(238)
def f(x):return f"{x:.2f}".rstrip('0').rstrip('.')
def pts(a):return ' '.join(f'{f(x)},{f(y)}' for x,y in a)
def poly(a,fill,stroke=None,sw=1,op=1):
 return f'<polygon points="{pts(a)}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else '')+f' opacity="{op}"/>'
def rect(x,y,w,h,fill,rx=0,op=1):
 return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}" rx="{rx}" opacity="{op}"/>'
def path(d,fill='none',stroke=None,sw=1,op=1):
 return f'<path d="{d}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else '')+f' opacity="{op}"/>'
def ell(x,y,rx,ry,fill,op=1):
 return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" opacity="{op}"/>'
def lr(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def line(a,b,col,w=1,op=1):return path(f'M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}','none',col,w,op)
def leaf(x,y,l,w,a,color,vein=None,op=.99):
 u=(math.cos(a),math.sin(a));v=(-u[1],u[0])
 t=(x+l*u[0],y+l*u[1]);c1=(x+l*.28*u[0]+w*v[0],y+l*.28*u[1]+w*v[1]);c2=(x+l*.82*u[0]+w*.5*v[0],y+l*.82*u[1]+w*.5*v[1]);c3=(x+l*.75*u[0]-w*.65*v[0],y+l*.75*u[1]-w*.65*v[1]);c4=(x+l*.22*u[0]-w*.8*v[0],y+l*.22*u[1]-w*.8*v[1])
 d=f'M {f(x)} {f(y)} C {f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(t[0])} {f(t[1])} C {f(c3[0])} {f(c3[1])} {f(c4[0])} {f(c4[1])} {f(x)} {f(y)} Z'
 s=path(d,color,None,1,op)
 if vein:s+=line((x,y),(x+l*.85*u[0],y+l*.85*u[1]),vein,.6,.42)
 return s
def flower(x,y,s,col):
 out=''
 for k in range(5):
  a=k*math.tau/5;out+=ell(x+math.cos(a)*s*.49,y+math.sin(a)*s*.44,s*.46,s*.32,col,.91)
 return out+ell(x,y,s*.20,s*.20,'#e6cb88')
def bush(cx,cy,rx,ry,seed=1,count=260,flowers=False,light=True):
 r=random.Random(seed);out=[]
 # Irregular silhouette mass, then actual individually drawn leaves.
 pal=['#234d3c','#315e42','#477747','#64894d','#82a459','#a9bf6d','#cad088'] if light else ['#223e33','#2c5140','#3e6042','#557448','#6e8d55']
 out.append(ell(cx,cy,rx*.94,ry*.87,pal[1]))
 for i in range(count):
  theta=r.random()*math.tau;t=math.sqrt(r.random());x=cx+math.cos(theta)*t*rx;y=cy+math.sin(theta)*t*ry
  shade=max(0,min(len(pal)-1,int((1.4-((y-cy)/ry)*.5)*r.uniform(1.1,3.2))))
  # angled alternating leaves, no repeated circles
  l=r.uniform(7,22)*(rx/110)**.32;w=l*r.uniform(.21,.40)
  out.append(leaf(x,y,l,w,r.uniform(-math.pi,math.pi),pal[shade],None if i%4 else '#d4d39d',r.uniform(.84,1)))
 if flowers:
  for i in range(max(10,count//11)):
   theta=r.random()*math.tau;t=math.sqrt(r.random())*.93
   x=cx+math.cos(theta)*t*rx;y=cy+math.sin(theta)*t*ry
   out.append(flower(x,y,r.uniform(5,10),r.choice(['#c15a68','#db7d86','#f0a0a0','#e4858d','#f6b8a6'])))
 return ''.join(out)
def palm(x,y,height,seed=1):
 r=random.Random(seed);top=(x-28*height/400,y-height);out=[]
 # curved, tapering trunk with ring marks
 d=f'M {x-12} {y} Q {x+5} {y-height*.52} {top[0]-4} {top[1]} L {top[0]+9} {top[1]} Q {x+23} {y-height*.5} {x+13} {y} Z'
 out.append(path(d,'url(#trunk)','#7e7954',1))
 for i in range(2,17):
  t=i/17;xx=x+(-28*height/400)*t*t;yy=y-height*t
  out.append(path(f'M {xx-10*(1-t*.4):.1f} {yy:.1f} Q {xx:.1f} {yy+4:.1f} {xx+12*(1-t*.4):.1f} {yy-1:.1f}','none','#6f7050',1.6,.44))
 for k in range(11):
  a=-math.pi*.99+k*math.pi*1.87/10+r.uniform(-.11,.11);length=height*r.uniform(.31,.50)
  dx=math.cos(a)*length;dy=math.sin(a)*length*.62
  points=[]
  for j in range(11):
   t=j/10;points.append((top[0]+dx*t,top[1]+dy*t+length*.18*t*t-20*math.sin(math.pi*t)))
  out.append(path('M '+' '.join(f'{f(xx)} {f(yy)}'+(' L ' if j<len(points)-1 else '') for j,(xx,yy) in enumerate(points)),'none','#536c41',2.7))
  for j in range(1,11):
   t=j/11;px=top[0]+dx*t;py=top[1]+dy*t+length*.18*t*t-20*math.sin(math.pi*t)
   for side in [-1,1]:
    angle=a+side*r.uniform(.68,.99)+.18;ll=length*.22*(1-t*.63)*r.uniform(.80,1.12)
    out.append(leaf(px,py,ll,ll*.13,angle,r.choice(['#4d833f','#608e45','#81a64e','#a1bb59','#3e7040','#688f48']),'#c4c77f'))
 for dx,dy in [(-11,11),(0,6),(12,10)]:out.append(ell(top[0]+dx,top[1]+dy,12,15,'#89954f'))
 return ''.join(out)
def pot(x,y,s,seed=4,color='#b87954',plant='flowers'):
 # pot sits at y, with elliptical rim, taper and subtle horizontal hand-painted lines
 r=random.Random(seed);w=52*s;h=67*s
 p=path(f'M {f(x-w)} {f(y-h)} Q {f(x-w*.83)} {f(y-h*.37)} {f(x-w*.61)} {y} Q {x} {f(y+12*s)} {f(x+w*.61)} {y} Q {f(x+w*.86)} {f(y-h*.25)} {f(x+w)} {f(y-h)} Z','url(#pot)','#915e44',1.1)
 p+=ell(x,y-h,w,12*s,color);p+=ell(x,y-h+1,w*.83,8*s,'#544f39')
 for k in range(6):
  yy=y-h+12*s+k*8*s;p+=path(f'M {f(x-w*.8+4*k*s)} {f(yy)} Q {x} {f(yy+8*s)} {f(x+w*.8-4*k*s)} {f(yy-1*s)}','none','#d69b72',.7,.48)
 if plant=='flowers':
  for i in range(6):
   xx=x+r.uniform(-28,30)*s;yy=y-h-r.uniform(20,60)*s;p+=line((x,y-h),(xx,yy),'#617448',1.8*s)
  p+=bush(x,y-h-36*s,57*s,46*s,seed,120,True)
 else:p+=bush(x,y-h-25*s,53*s,45*s,seed,110,False)
 return p
def svg(body,defs='',width=W,height=H):
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><defs>{defs}</defs>{body}</svg>'
DEFS="""<linearGradient id="sky" x1="0" y1="0" x2="0.18" y2="1"><stop stop-color="#72b6d1"/><stop offset=".52" stop-color="#beddd9"/><stop offset="1" stop-color="#f3e5c8"/></linearGradient>
<linearGradient id="stucco" x1="0" y1="0" x2=".92" y2=".87"><stop stop-color="#f8e9c9"/><stop offset=".25" stop-color="#ebddbb"/><stop offset=".75" stop-color="#d7bf96"/><stop offset="1" stop-color="#c4aa7f"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2=".45" y2="1"><stop stop-color="#ede3c6"/><stop offset=".6" stop-color="#d5cfac"/><stop offset="1" stop-color="#b5b68f"/></linearGradient>
<linearGradient id="roof" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#ce9b81"/><stop offset=".37" stop-color="#b48063"/><stop offset="1" stop-color="#986d55"/></linearGradient>
<linearGradient id="porch" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#877c66"/><stop offset=".33" stop-color="#bab09a"/><stop offset=".62" stop-color="#d2c2a4"/><stop offset="1" stop-color="#e3cfab"/></linearGradient>
<linearGradient id="path" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#ccb99c"/><stop offset=".5" stop-color="#d9c4a1"/><stop offset="1" stop-color="#b8ac93"/></linearGradient>
<linearGradient id="column" x1="0" y1="0" x2="1" y2=".1"><stop stop-color="#f7e9c9"/><stop offset=".48" stop-color="#dfcc9e"/><stop offset="1" stop-color="#bda887"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2=".2"><stop stop-color="#795c42"/><stop offset=".17" stop-color="#b58d5b"/><stop offset=".56" stop-color="#967148"/><stop offset="1" stop-color="#624f3e"/></linearGradient>
<linearGradient id="shutter" x1="0" y1="0" x2="1" y2=".2"><stop stop-color="#436c5b"/><stop offset=".45" stop-color="#698a70"/><stop offset="1" stop-color="#3d5c4c"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2=".65" y2="1"><stop stop-color="#7eb3b1"/><stop offset=".45" stop-color="#9ec2b4"/><stop offset=".48" stop-color="#749b90"/><stop offset="1" stop-color="#426e66"/></linearGradient>
<linearGradient id="trunk" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#a99a70"/><stop offset=".42" stop-color="#b9a778"/><stop offset="1" stop-color="#6f7050"/></linearGradient>
<linearGradient id="pot" x1="0" y1="0" x2="1" y2=".2"><stop stop-color="#d59971"/><stop offset=".45" stop-color="#bd8058"/><stop offset="1" stop-color="#805a44"/></linearGradient>
<linearGradient id="cloud" x1="0" y1="0" x2=".2" y2="1"><stop stop-color="#fff6df"/><stop offset=".68" stop-color="#e3e6d5"/><stop offset="1" stop-color="#b7d4ce"/></linearGradient>
<clipPath id="mainwall"><polygon points="735,249 1580,193 1580,746 735,650"/></clipPath>
<clipPath id="roofclip"><polygon points="804,47 1600,0 1600,226 682,280"/></clipPath>
<clipPath id="pathclip"><polygon points="0,605 750,520 1600,746 1600,900 0,900"/></clipPath>"""
def raster_embed(name,x,y,w,h,opacity=1):
 data=base64.b64encode((P/name).read_bytes()).decode()
 typ='png' if name.endswith('.png') else 'webp'
 return f'<image xlink:href="data:image/{typ};base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" opacity="{opacity}"/>'
def draw():
 a=[]
 a.append(rect(0,0,W,H,'url(#sky)'))
 a.append(raster_embed('Choru-cloud-detail.png',0,0,1600,450,.92))
 # The clouds are original soft cel shapes, arranged with depth and irregular contours.
 for cx,cy,s in []:
  a.append(path(f'M {cx-141*s} {cy+22*s} C {cx-140*s} {cy-7*s} {cx-100*s} {cy-15*s} {cx-81*s} {cy-10*s} C {cx-111*s} {cy-44*s} {cx-49*s} {cy-81*s} {cx-17*s} {cy-53*s} C {cx-9*s} {cy-89*s} {cx+65*s} {cy-73*s} {cx+70*s} {cy-30*s} C {cx+116*s} {cy-38*s} {cx+161*s} {cy-7*s} {cx+136*s} {cy+15*s} Q {cx+67*s} {cy+38*s} {cx-141*s} {cy+22*s} Z','url(#cloud)',None,1,.91))
  a.append(path(f'M {cx-89*s} {cy-7*s} Q {cx-60*s} {cy-38*s} {cx-18*s} {cy-22*s} Q {cx+12*s} {cy-55*s} {cx+69*s} {cy-21*s} Q {cx+13*s} {cy-12*s} {cx-89*s} {cy-7*s} Z','#fff9e8',None,1,.55))
 # distant ridgeline and dense tropical foliage
 a.append(path('M 0 326 Q 116 299 211 321 T 366 326 Q 516 291 673 332 T 990 348 L 1600 431 L 1600 590 L 0 590 Z','#8eac86'))
 for i,(cx,cy,rx,ry) in enumerate([(20,346,115,91),(145,338,118,91),(292,347,124,93),(430,345,120,106),(574,344,138,90),(695,346,108,90)]):
  a.append(bush(cx,cy,rx,ry,100+i,110,False,False))
 # distant residential house, no school imagery
 a.append(poly([(28,368),(458,344),(505,486),(40,532)],'#d3c7a3','#9a9678',1.5))
 a.append(poly([(-16,383),(102,278),(403,268),(500,357),(458,377),(35,406)],'#b08369','#7f7160',1.2))
 for i in range(15):
  u=i/14;a.append(line(lr((103,278),(403,268),u),lr((36,403),(459,374),u),'#e3b99b',1.5,.54))
 for x in [99,218,340]:
  yy=404-(x-99)*.055;a.append(rect(x,yy,64,51,'#647d69'));a.append(rect(x+6,yy+6,52,39,'#9eb1a2'))
  a.append(line((x+32,yy+5),(x+32,yy+45),'#d5ddbf',2));a.append(line((x+7,yy+25),(x+57,yy+25),'#d5ddbf',1.4))
 # palm silhouettes cross the sky, with thin individually painted leaflets
 a.append(palm(162,558,399,56));a.append(palm(528,550,336,72))
 
 # white garden boundary, receding in perspective; lush climbers crest wall.
 a.append(poly([(0,458),(738,372),(737,548),(0,648)],'#c8c2a1','#9b9c7c',1.6))
 a.append(poly([(0,458),(738,372),(742,390),(0,477)],'#e7dfc0','#bdb594',1))
 a.append(poly([(0,590),(738,508),(737,548),(0,648)],'#a6ad89'))
 for i in range(8):
  t=i/8;x=740*t;yy=458-86*t
  a.append(poly([(x-7,yy),(x+13,yy-2),(x+13,yy+164-34*t),(x-7,yy+167-34*t)],'#d8ceb0','#b6b193',.9))
 for i in range(7):a.append(bush(20+i*109,421-i*12,87,55,45+i,100,i%3==1))
 
 # sunlit concrete and garden edge with perspectival joints
 a.append(poly([(0,604),(740,518),(1600,746),(1600,900),(0,900)],'url(#path)','#ad9f83',1))
 a.append(poly([(0,593),(738,501),(753,526),(0,627)],'#827e54','#9b946a',1))
 a.append(poly([(0,605),(754,520),(779,539),(0,645)],'#d4c6a2'))
 # pathway joints, converging naturally; warm light and small worn texture.
 for k in range(6):
  t=k/5;x=70+k*300
  a.append(line((675,514),(x,900),'#967f69',2.0,.48))
 for y in [646,714,800,890]:
  a.append(line((0,y),(1600,y+74),'#ac9981',1.4,.62))
 a.append('<g clip-path="url(#pathclip)">')
 for k in range(1850):
  x=rng.uniform(0,W);y=rng.uniform(540,H);s=rng.uniform(.5,3.0)
  a.append(ell(x,y,s,s*.32,rng.choice(['#8e806a','#a79982','#f0ddbb','#d4bd9d','#cfb995']),rng.uniform(.05,.26)))
 a.append('</g>')
 # main veranda wall and base
 a.append(poly([(735,249),(1580,193),(1580,746),(735,650)],'url(#stucco)','#9e886c',1.5))
 a.append(poly([(735,249),(802,278),(808,646),(735,650)],'#beab87',None,1,.62))
 a.append(poly([(735,613),(1580,709),(1580,752),(735,651)],'#617a5d','#6d8164',1))
 a.append(poly([(735,650),(1580,746),(1600,799),(693,727)],'#ac9a7a','#95896e',1.4))
 # patchy stucco grain, localized to wall geometry
 a.append('<g clip-path="url(#mainwall)">')
 for j in range(1400):
  x=rng.uniform(735,1580);y=rng.uniform(245,755)
  a.append(ell(x,y,rng.uniform(.45,1.8),rng.uniform(.30,1.3),rng.choice(['#c5b295','#f3e6c5','#b7a68e']),rng.uniform(.04,.18)))
 a.append('</g>')
 # roof: thick timber rafters, authentic corrugated warm terracotta.
 a.append(poly([(804,47),(1600,0),(1600,226),(682,280)],'url(#roof)','#745e4d',2.0))
 a.append('<g clip-path="url(#roofclip)">')
 for i in range(46):
  t=i/45;u=lr((804,47),(1600,0),t);v=lr((682,280),(1600,226),t)
  a.append(line(u,v,'#77513f',2.2,.72))
  a.append(line((u[0]+5,u[1]),(v[0]+5,v[1]),'#e6b38f',1.9,.46))
  for k in range(7):
   p=lr(u,v,k/7);q=lr(u,v,min(1,k/7+.06));a.append(line((p[0]+2,p[1]),(q[0]+2,q[1]),'#a57456',.7,.4))
 a.append('</g>')
 a.append(poly([(677,279),(1600,224),(1600,247),(675,301)],'#e0caa7','#8d775a',1.4))
 a.append(poly([(675,301),(1600,247),(1600,267),(711,325)],'#806c51'))
 for i in range(16):
  t=i/15;p=lr((711,325),(1600,267),t);q=(p[0]+16,p[1]-13)
  a.append(poly([p,(p[0]+9,p[1]),(q[0]+9,q[1]),q],'#a78c66','#806950',.8))
 # sloped porch roof shadow on main wall.
 a.append(poly([(735,311),(1580,256),(1580,353),(735,408)],'#98876e',None,1,.24))
 # right-side capiz windows with actual detailed frame, reflections and wood grains
 def window(x,y,ww,hh):
  b=[]
  b.append(rect(x-13,y-13,ww+26,hh+23,'#9f8864',3))
  b.append(rect(x,y,ww,hh,'url(#glass)',2))
  # sky and garden reflection facets, muted
  b.append(poly([(x+8,y+12),(x+ww*.48,y+8),(x+ww*.1,y+hh*.72),(x+7,y+hh*.69)],'#b8d1bd',None,1,.35))
  b.append(poly([(x+ww*.56,y+10),(x+ww-8,y+5),(x+ww-8,y+hh*.4),(x+ww*.57,y+hh*.79)],'#d9e1ca',None,1,.22))
  for j in range(4):
   u=x+ww*j/3;b.append(rect(u-5,y-6,10,hh+12,'#57775f',1));b.append(rect(u-3,y-5,2,hh+9,'#a2b48a',0,.7))
  for j in range(5):
   v=y+hh*j/4;b.append(rect(x-6,v-4,ww+12,8,'#55745b',1));b.append(rect(x-5,v-2,ww+10,1.5,'#9cb08a',0,.7))
  b.append(rect(x-20,y+hh+10,ww+40,17,'#b99266',2));b.append(rect(x-20,y+hh+10,ww+40,5,'#dbc39b',1))
  # open wooden shutters framing the glass
  for xx in [x-74,x+ww+19]:
   b.append(rect(xx,y+4,55,hh-1,'url(#shutter)',2));b.append(rect(xx+5,y+8,45,hh-9,'#56715b',1))
   for j in range(13):
    yy=y+12+(hh-20)*j/12;b.append(rect(xx+8,yy,39,5,'#76917a',1));b.append(line((xx+8,yy+5),(xx+46,yy+5),'#3b5b49',1.2))
  return ''.join(b)
 a.append(window(925,362,226,161))
 # wooden front door, carved panels and brass hardware.
 a.append(rect(1267,319,243,397,'#9c8866',4))
 a.append(rect(1281,331,214,386,'url(#wood)',2))
 a.append(rect(1293,342,190,167,'#6f624d',2));a.append(rect(1301,350,174,151,'url(#wood)',1))
 a.append(rect(1293,519,190,177,'#705d43',1));a.append(rect(1301,527,174,160,'url(#wood)',1))
 for k in range(20):
  x=1304+rng.uniform(0,169);y1=356+rng.uniform(0,32);y2=488-rng.uniform(0,24)
  a.append(path(f'M {x:.1f} {y1:.1f} Q {x+2:.1f} {(y1+y2)/2:.1f} {x-1:.1f} {y2:.1f}','none','#c0a07b',.7,.42))
  a.append(path(f'M {x:.1f} 535 Q {x+2:.1f} 607 {x-1:.1f} 679','none','#6a5138',.7,.32))
 a.append(rect(1290,523,16,49,'#967c50',2));a.append(ell(1298,546,6.7,7.4,'#c2a15b'));a.append(ell(1297,544,2.2,2.1,'#f9e2a3'))
 # porch floor with native original drawn tiles
 a.append(poly([(692,646),(1580,738),(1600,845),(699,758)],'url(#porch)','#96836a',1.2))
 a.append(poly([(699,758),(1600,845),(1600,875),(680,786)],'#9c8f77','#8e8068',1))
 a.append(poly([(680,786),(1600,875),(1600,900),(661,820)],'#c3ad8c'))
 for i in range(8):
  t=i/7;a.append(line(lr((693,646),(1573,738),t),lr((699,758),(1600,845),t),'#9f8e73',1.4,.7))
 for t in [.26,.55,.8]:a.append(line(lr((693,646),(699,758),t),lr((1573,738),(1600,845),t),'#a08f75',1.2,.65))
 # wood grain and stucco steps plus dirt.
 a.append(poly([(1100,777),(1370,807),(1405,847),(1112,817)],'#dac5a4','#b3a183',1.5))
 a.append(poly([(1112,817),(1405,847),(1407,866),(1107,838)],'#a99679'))
 a.append(poly([(1107,838),(1407,866),(1425,891),(1093,862)],'#d8c2a1','#b29e80',1.0))
 # detailed veranda columns visible behind character, projecting cast shadows
 def column(x0,yt,yb,w):
  a=[]
  a.append(poly([(x0,yt),(x0+w,yt-3),(x0+w+8,yb),(x0+1,yb+5)],'url(#column)','#b4a27e',1))
  a.append(poly([(x0+w,yt-3),(x0+w+14,yt-7),(x0+w+19,yb-7),(x0+w+8,yb)],'#9d8c71'))
  a.append(poly([(x0-7,yt),(x0+w+12,yt-5),(x0+w+16,yt+17),(x0-9,yt+21)],'#e9d9b7','#b8a78b',1))
  a.append(poly([(x0-5,yb-43),(x0+w+12,yb-47),(x0+w+16,yb+5),(x0-8,yb+10)],'#61785d','#71816a',1))
  a.append(poly([(x0-4,yb-47),(x0+w+13,yb-52),(x0+w+14,yb-43),(x0-6,yb-39)],'#8d9b78'))
  return ''.join(a)
 a.append(column(757,309,755,37));a.append(column(1550,264,830,37))
 a.append(poly([(777,754),(810,749),(1077,900),(1007,900)],'#796a57',None,1,.24))
 a.append(poly([(1568,828),(1598,824),(1600,900),(1554,900)],'#746b56',None,1,.24))
 # dappled foliage shadow on wall to convey warm afternoon
 for j in range(92):
  x=rng.uniform(810,995);y=rng.uniform(248,349)
  a.append(leaf(x,y,rng.uniform(11,31),rng.uniform(5,12),rng.uniform(-1.25,.55),'#7c8363',None,rng.uniform(.06,.15)))
 # separate stages of planter detail, rendered in the original scenery.
 a.append(ell(872,729,59,13,'#807969',.25));a.append(pot(875,720,.94,15,plant='flowers'))
 a.append(ell(1494,790,70,19,'#756d5a',.27));a.append(pot(1500,780,1.17,33,plant='flowers'))
 # brass hanging porch lamp
 a.append(line((1210,264),(1210,320),'#665d4b',2.1));a.append(poly([(1188,320),(1231,317),(1220,332),(1197,333)],'#65594a','#55493a',1))
 a.append(path('M 1199 333 L 1220 332 L 1218 362 Q 1209 369 1200 362 Z','#e9d197','#8b7957',1.2));a.append(line((1209,336),(1209,362),'#f7e7bb',2,.85))
 # gate/low foreground edge around left garden
 a.append(poly([(0,610),(610,527),(628,542),(0,665)],'#acb28e','#818f71',1))
 a.append(poly([(0,623),(622,541),(628,552),(0,675)],'#d3d0ae',None,1,.8))
 for i in range(6):
  x=-18+i*105;y=611-i*14;a.append(bush(x,y-17,59,62,310+i,170,i in [0,3,4]))
 # warm haze overlay merely a native art plate color, not full-frame filter
 a.append(rect(0,0,W,H,'#f4d593',0,.035))
 return ''.join(a)
def foreground():
 # Separate near-camera leaves: original authorized Choru foliage plus new drawn flowers, transparent.
 a=[raster_embed('Choru-leaf-detail.png',1180,-70,450,340,1.0)];r=random.Random(260)
 for i in range(14):
  ox=1560+r.uniform(-75,100);oy=915+r.uniform(-145,50)
  l=r.uniform(68,190);ang=r.uniform(-2.7,-1.4)
  a.append(leaf(ox,oy,l,l*.24,ang,r.choice(['#234e3b','#386244','#537d4b','#789552']),'#afbc82'))
 for i in range(30):
  x=1500+r.uniform(-45,100);y=820+r.uniform(-30,93)
  a.append(leaf(x,y,r.uniform(25,67),r.uniform(8,22),r.uniform(-2.8,-.5),r.choice(['#355f43','#59884b','#789e56','#98ae68']),'#c1c78b'))
 for i in range(13):
  x=1500+r.uniform(-30,90);y=835+r.uniform(-76,45);a.append(flower(x,y,r.uniform(10,15),r.choice(['#c0606a','#dc8082','#ef9b94','#f3b095'])))
 return ''.join(a)
def main():
 bg=svg(draw(),DEFS);fg=svg(foreground(),DEFS)
 (P/'veranda-drawing.svg').write_text(bg)
 (P/'foreground-drawing.svg').write_text(fg)
 subprocess.run(['inkscape',str(P/'veranda-drawing.svg'),'--export-type=png','--export-filename='+str(P/'veranda.png')],check=True)
 subprocess.run(['inkscape',str(P/'foreground-drawing.svg'),'--export-type=png','--export-filename='+str(P/'foreground.png')],check=True)
 # Asset optimization only: retain generated transparency and original design.
 for fn,out in [('veranda.png','veranda.webp'),('foreground.png','foreground.webp'),('Lia.png','Lia.webp')]:
  im=Image.open(P/fn).convert('RGBA')
  if fn=='Lia.png':
   im.thumbnail((1086,1448),Image.Resampling.LANCZOS)
  if fn=='veranda.png':im=im.convert('RGB')
  im.save(P/out,'WEBP',quality=94,method=4)
if __name__=='__main__':main()
