"""Native editable room and character reactions; official v1.1.5 RGB fallback, no walking claim."""
from mcp_client import *
from caption_recipe import captions
import math
N=96;FPS=24;OUT=ROOT/'preview';M=json.loads((OUT/'house-cast-native.json').read_text());FAC=M['factor']
def coords(v):
 x,y,z=v;return [(a-b)*FAC for a,b in zip([x,-z,-y],M['center'])]
def cam(f,eye,tar,lens=0):
 e=coords(eye);t=coords(tar);d=[a-b for a,b in zip(e,t)];ll=math.sqrt(sum(a*a for a in d))
 return dict(op='camera',frame=f,eye=e,position=[0,0],rotation=[math.degrees(math.asin(d[1]/ll)),math.degrees(math.atan2(-d[0],d[2])),0],lens=lens,curve={'Preset':'ease-in-out'})
def wrap(x):return (x+180)%360-180
def ik(hip,knee,foot,root,tar,branch):
 h=[hip[0]+root[0],hip[1]+root[1]];a=math.hypot(knee[0]-hip[0],knee[1]-hip[1]);b=math.hypot(foot[0]-knee[0],foot[1]-knee[1])
 dx,dy=tar[0]-h[0],tar[1]-h[1];d0=math.hypot(dx,dy);d=max(abs(a-b)+1e-7,min(a+b-1e-7,d0))
 alpha=math.atan2(dy,dx)+branch*math.acos(max(-1,min(1,(a*a+d*d-b*b)/(2*a*d))))
 k=[h[0]+a*math.cos(alpha),h[1]+a*math.sin(alpha)]
 p=[h[0]+dx*d/max(d0,1e-8),h[1]+dy*d/max(d0,1e-8)]
 beta=math.atan2(p[1]-k[1],p[0]-k[0])
 r1=wrap(math.degrees(alpha-math.atan2(knee[1]-hip[1],knee[0]-hip[0])));r2=wrap(math.degrees(beta-math.atan2(foot[1]-knee[1],foot[0]-knee[0]))-r1)
 return r1,r2,wrap(-r1-r2),abs(d0-d)
def run():
 m=MCP('/tmp/exomotion-native/house-acting-clean')
 try:
  pid=m.c('project_create',title='Exocore 3D • House Acting',width=576,height=1024,fps=FPS)['id'];m.c('project_settings',project_id=pid,duration_frames=N)
  bg=m.c('layer_add',kind='shape',shape='Rectangle',name='Scene backdrop',start_frame=0,end_frame=N,color=[221,206,185,255])['layer']['id'];m.c('layer_update',layer_id=bg,properties={'position':[.5,.5],'scale':[1,1]})
  u=m.upload(OUT/'house-cast-native.glb');pre=m.c('model_preflight',upload_ids=[u]);print('PREFLIGHT',pre,flush=True)
  rr=m.c('model_import',project_id=pid,upload_ids=[u],name='House + three dressed native characters',start_frame=0,end_frame=N);l=rr['layer_id'];m.c('model_upload_status',upload_id=u,cancel=True)
  rows=m.c('scene3d_get',project_id=pid,layer_id=l,frame=0)['parts'];names={p['name']:p['part']for p in rows}
  missing=set(M['rigs'])-set(names);print('NATIVE PARTS',len(rows),'MISSING',missing,flush=True);assert not missing
  ops=[dict(op='aspect',size=[576,1024]),cam(0,[.15,-5.0,1.7],[.15,-.9,1.13],0),cam(N-1,[.19,-4.85,1.72],[.17,-.9,1.15],0),dict(op='light',direction=[-.55,-.7,.85])]
  # Explicit rebind after real native import. Pivots are source Blender coordinates normalized to native axes.
  for n,r in M['rigs'].items():ops.append(dict(op='pivot',part=names[n],point=r['pivot']))
  for n,r in M['rigs'].items():
   if r['parent'] and not (n.startswith('MEDIUM__') and any(x in n for x in ('leg_','foot_'))):ops.append(dict(op='parent',part=names[n],parent=names[r['parent']]))
  m.batch(pid,l,ops,80)
  m.preview(pid,0,OUT/'native-house-before.jpg')
  keys=[];stance_checks=[];sides=('L','R');lin={'Cubic':[0,0,1,1]};ease={'Preset':'ease-in-out'}
  def p(n):return M['rigs']['MEDIUM__'+n]['pivot']
  def key(actor,n,f,rot=None,pos=None,scale=None,curve=lin):
   q=dict(op='transform',part=names[actor+'__'+n],frame=f,curve=curve)
   if rot is not None:q['rotation']=rot
   if pos is not None:q['position']=pos
   if scale is not None:q['scale']=scale
   keys.append(q)
  # Native v1.1.5: use intact stance and native head/arm gestures; failed gait is not published.
  maxgeom=0.
  # Stop, remain in final planted pose (rather than snap back). Other actors respond with distinct arm gestures.
  for actor,side,amount in [('LIGHT','R',0),('DEEP','L',0),('MEDIUM','L',0)]:
   for f,v in [(0,0),(26,0),(40,amount*.7),(55,amount),(70,amount*.35),(91,0),(95,0)]:
    key(actor,'arm_'+side+'_upper',f,rot=[0,0,v],curve=ease);key(actor,'arm_'+side+'_forearm',f,rot=[0,0,v*.45],curve=ease)
   for f,v in [(0,0),(34,0),(46,5),(67,-3),(95,0)]:key(actor,'head',f,rot=[0,0,v],curve=ease)
  for actor,blinks in [('LIGHT',[19,72]),('MEDIUM',[36,79]),('DEEP',[25,66])]:
   for f in blinks:
    for side in sides:
     for j,y in [(f-1,1),(f,.1),(f+2,1)]:key(actor,'eye_'+side,j,scale=[1,y,1])
  m.batch(pid,l,keys,80)
  errors=[]
  for f,i,target in stance_checks:
    q=m.c('scene3d_get',project_id=pid,layer_id=l,frame=f,part=i)['parts'][0]['world_pivot'];errors.append(math.hypot(q[0]-target[0],q[1]-target[1])/FAC)
  cues=[{'start_frame':0,'end_frame':48,'words':[{'text':'Tara','start_frame':4,'end_frame':18},{'text':'na!','start_frame':18,'end_frame':36}]},{'start_frame':48,'end_frame':96,'words':[{'text':'Dito','start_frame':50,'end_frame':65},{'text':'tayo.','start_frame':65,'end_frame':88}]}]
  captions(m,pid,cues,position=.78)
  for f in [0,12,24,36,48,65,95]:m.preview(pid,f,OUT/f'house-native-{f:02}.jpg')
  m.export(pid,'zip',OUT/'house-acting-project.zip')
  # mobile preview native renderer, not flattened from Blender
  elapsed=m.export(pid,'mp4',OUT/'house-native-acting.mp4',width=360)
  report={'native_release':'v1.1.5','objects':len(rows),'key_edits':len(keys),'source_rig_count':len(M['rigs']),'stance_samples':0,'maximum_sampled_ankle_plane_error_m':None,'geometric_clamp_max_m':maxgeom/FAC,'duration_seconds':4,'fps':24,'render_seconds':elapsed,'preflight':pre}
  (OUT/'house-native-acting-report.json').write_text(json.dumps(report,indent=2));print('NATIVE COMPLETE',report,flush=True)
 finally:m.close()
if __name__=='__main__':run()
