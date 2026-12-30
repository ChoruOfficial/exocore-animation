#!/usr/bin/env python3
import os,sys,json,subprocess,base64,pathlib,time,hashlib,zipfile,math
from PIL import Image
P=pathlib.Path(__file__).resolve().parent
A=P.parent.parent
OLD=A/'source/native-recipe/assets'
OUT=P/'output';OUT.mkdir(exist_ok=True)
RUN=P/'session';RUN.mkdir(exist_ok=True)
env=os.environ.copy();env.update(EXOMOTION_PROJECT_PATH=str(RUN/'active.json'),EXOMOTION_PROJECTS_DIR=str(RUN/'library'),XDG_DATA_HOME=str(RUN/'xdg'),HOME=str(RUN/'home'))
p=subprocess.Popen([os.environ.get('EXOMOTION_BINARY','exomotion'),'mcp-stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env,bufsize=1)
i=0
def rpc(method,params):
 global i
 i+=1
 p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=i,method=method,params=params),separators=(',',':'))+'\n');p.stdin.flush()
 raw=p.stdout.readline()
 if not raw:raise RuntimeError('native exited')
 r=json.loads(raw)
 if 'error' in r or r['result'].get('isError'):raise RuntimeError(str(r)[:1600])
 return r['result']
def c(n,**a):
 r=rpc('tools/call',dict(name=n,arguments=a));return r['structuredContent'],r['content']
def call(n,**a):return c(n,**a)[0]
def preview(pid,f,name=None):
 r,cc=c('project_preview',project_id=pid,frame=f,max_size=960)
 b=base64.b64decode(next(x['data'] for x in cc if x['type']=='image'))
 (OUT/(name or f'frame-{f:03}.png')).write_bytes(b)
 return b
def export(pid,fmt,path,**kw):
 job=call('project_export',project_id=pid,format=fmt,**kw);t=time.monotonic()
 while True:
  s=call('export_status',id=job['id'])
  if s['progress']==100:break
  if time.monotonic()-t>480:raise TimeoutError(s)
  time.sleep(.25)
 off=0
 with open(path,'wb') as f:
  while True:
   b=call('export_download',id=job['id'],offset=off);f.write(base64.b64decode(b['data_base64']));off=b['next_offset']
   if b['eof']:break
 print('export',fmt,off,round(time.monotonic()-t,2),flush=True)
ease={'Preset':'ease-in-out'}
def tr(part,position,scale,rotation=None,frame=None):
 x={'op':'transform','part':part,'position':position,'scale':scale}
 if rotation is not None:x['rotation']=rotation
 if frame is not None:x.update(frame=frame,curve=ease)
 return x
def cam(frame,pos,rot,lens):return {'op':'camera','frame':frame,'position':pos,'rotation':rot,'lens':lens,'curve':ease}
ids={}
TIMING=json.loads((P/'audio/word-cues.json').read_text())
LIPMAP={0:(1,'Lia'),8:(4,'Profile'),13:(1,'Lia'),18:(1,'Lia'),22:(4,'Profile'),31:(1,'Lia'),36:(1,'Mika'),41:(2,'Ren'),52:(1,'Mika')}
def add_visemes(start,end,planes,acts):
 label=LIPMAP.get(start//24)
 if label is None:return planes,[]
 parent,name=label;poses=['A'] if name=='Profile' else ['A','O','E']
 if len(planes)+len(poses)>8:poses=['A']
 base=len(planes)
 planes=list(planes)+[(P/f'mouths/{name}-{pose}.webp',f'{name} viseme {pose} • timed') for pose in poses]
 events={start:'closed',end-1:'closed'}
 for line in TIMING:
  if not start/24<=line['start']<end/24:continue
  for word in line['words']:
   a=max(start,min(end-2,round(word['start']*24)));b=max(a+1,min(end-1,round(word['end']*24)))
   for cue in word['visemes']:
    f=max(a,min(b-1,round(cue['time']*24))); pose=cue['pose']
    events[f]=('A' if len(poses)==1 and pose!='closed' else pose)
   events[b]='closed'
 # ensure separate keyed media layers follow their original native character hierarchy
 actions=[]
 for k,pose in enumerate(poses):
  j=base+k;actions.append({'op':'parent','part':j,'parent':parent})
  last=None
  for frame,state in sorted(events.items()):
   on=(state==pose)
   if last is not None and on==last:continue
   last=on
   actions.append({'op':'transform','part':j,'position':[0.,0.,.005 if on else -.55],'rotation':[0.,0.,0.],'scale':[1.,1.,1.] if on else [.01,.01,.01],'frame':frame,'curve':'Hold'})
 return planes,actions

def scene(pid,title,start,end,planes,acts):
 planes,lipacts=add_visemes(start,end,planes,acts)
 r=call('scene3d_create',project_id=pid,seed='cube',name=title,start_frame=start,end_frame=end);sid=r['layer_id']
 for path,label in planes:
  if path not in ids:
   ids[path]=call('media_import',name=path.name,data_url='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode())['asset_id']
  r=call('media3d_import',project_id=pid,layer_id=sid,revision=r['revision'],asset_id=ids[path],name=label)
 base=[{'op':'delete','part':0},{'op':'aspect','size':[960,540]}]+[{'op':'rename','part':k,'name':label} for k,(_,label) in enumerate(planes)]
 r=call('scene3d_edit',project_id=pid,layer_id=sid,revision=r['revision'],actions=base+acts)
 assert r['committed']
 for j in range(0,len(lipacts),80):
  r=call('scene3d_edit',project_id=pid,layer_id=sid,revision=r['revision'],actions=lipacts[j:j+80]);assert r['committed']
 print('lips',len(lipacts),flush=True)
 print(title,r['stats'],'cam',len(r['camera']['keys']),flush=True)
 return sid
def gesture(part,pos,s,st,en,tilt=1.3):
 x,y,z=pos;mid=(st+en)//2
 return [tr(part,pos,[s,s,1],[0,0,0],st),tr(part,[x+.005,y-.012,z],[s,s,1],[0,1,tilt],mid),tr(part,pos,[s,s,1],[0,0,0],en-1)]
def caption(text,st,en):
 r=call('layer_add',kind='text',text=text,name='Dialogue | '+text,color=[36,26,24,255],start_frame=st,end_frame=en)
 call('layer_update',layer_id=r['layer']['id'],properties={'position':[.5,.91],'scale':[.72,.105],'text_style':{'face':'medium','italic':False,'alignment':'center'}})
def walk(st,en,speed=1.0):
 joints=[(1,148,746,73,93,[.012,-.111],.055,-1,16),(2,279,974,96,103,[.012,.002],.065,1,17),(3,279,974,96,103,[-.004,.002],.115,-1,17),(4,355,1014,189,917,[0,0],.13,0,0),(5,148,746,73,93,[-.016,-.111],.15,1,16)]
 acts=[tr(0,[0,0,-.30],[2.05,2.05,1])]
 n=en-st
 # Keep action batch bounded; 12 key poses per joint, continuous interpolation.
 fs=sorted(set([round(i*(n-1)/12) for i in range(13)]))
 for j,w,h,px,py,offset,depth,phase,amp in joints:
  pivot=[(px-w*.5)*.72/max(w,h),(py-h*.5)*.72/max(w,h),0]
  acts.append(dict(op='pivot',part=j,point=pivot))
  scale=.00025*max(w,h)/.72
  for f in fs:
   k=f/(n-1); swing=math.cos(f*2*math.pi/(24/speed)); root_x=-.31+.52*k;root_y=.023+.004*math.cos(f*4*math.pi/(24/speed))
   lean=math.sin(f*2*math.pi/(24/speed));angle=phase*amp*swing if phase else lean
   acts.append(tr(j,[root_x+offset[0]-pivot[0],root_y+offset[1]-pivot[1],depth],[scale]*3,[0,0,angle],st+f))
 return acts+[cam(st,[0,0],[0,-.4,0],0),cam(en-1,[.035,0],[0,1,0],8)]
def build():
 init=rpc('initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'Choru story','version':'1'}})
 for topic in ['editing','scene3d','preview','text','media']:call('skill_read',topic=topic)
 pid=call('project_create',title='Choru Anime | Liham sa Hangin — Barangay Journey',width=960,height=540,fps=24)['id'];call('project_settings',duration_frames=1440)
 V=A/'new/locations/home-veranda/art.webp'; F=P/'props/foreground.webp'; L=P/'mouths/Lia-base.webp'; C=OLD/'campus.webp'; W=OLD/'walkway.webp'; R=OLD/'ren-quiet.webp';RS=R; M=OLD/'mika-quiet.webp';MS=M; E=P/'props/letter.webp'; N=P/'props/note.webp'; D=P/'props/desk.webp'; STREET=A/'new/locations/barangay-street/art.webp'; STORE=A/'new/locations/sari-sari-store/art.webp'; PARK=A/'new/locations/riverside-park/art.webp'; GATE=A/'new/locations/school-gate/art.webp'
 BG=lambda p:(p,'Environment • far plane')
 def pth(p,l):return (p,l)
 r0=[]; cuts=[]
 def shot(title,st,en,planes,actions):
  st*=24;en*=24;sid=scene(pid,title,st,en,planes,actions(st,en));r0.append(sid);cuts.append((st,en,title));return sid
 bg=lambda:tr(0,[0,0,-.30],[2.05,2.05,1])
 def key(p,f,xyz,s,rot=0):return tr(p,xyz,[s,s,1],[0,0,rot],f)
 # 1: Establish character and purpose.
 shot('01 | A promise at home',0,4,[BG(V),pth(L,'Lia'),pth(F,'Foreground leaves')],lambda s,e:[bg(),*gesture(1,[-.23,.13,.12],.80,s,e,-1.1),tr(2,[0,0,.21],[1.4,1.4,1]),cam(s,[-.006,0],[0,-.7,0],0),cam(e-1,[.008,0],[0,1,0],10)])
 # 2: insert of the actual handwritten message being packed.
 shot('02 | Writing a farewell letter',4,8,[BG(D),pth(N,'Handwritten note'),pth(E,'Sealed envelope')],lambda s,e:[bg(),key(1,s,[0,-.01,.14],.86,-4),key(1,e-1,[0,-.01,.14],.86,1),key(2,s,[.62,.50,.18],.85,-9),key(2,s+52,[.55,.45,.18],.85,-7),key(2,e-1,[.01,.035,.18],1.15,0),cam(s,[0,0],[0,0,0],6),cam(e-1,[0,0],[0,0,0],0)])
 # 3: departure: Ren crosses a school corridor.
 wp=[(OLD/f'{name}.webp',label) for name,label in [('walkway','Street - replaced below'),('profile-arm-far','Ren far arm'),('profile-leg-far','Ren far leg'),('profile-leg','Ren near leg'),('profile-torso','Ren head and torso'),('profile-arm','Ren near arm')]]
 wp[0]=(STREET,'Barangay street')
 shot('03 | Ren on the barangay street',8,13,wp,lambda s,e:walk(s,e,1.0))
 # 4: Lia asks Ren to help, letter held in front.
 shot('04 | Lia meets Ren at the sari-sari store',13,18,[BG(STORE),pth(L,'Lia'),pth(RS,'Ren replies'),pth(E,'Letter prop')],lambda s,e:[bg(),*gesture(1,[-.23,.12,.12],.77,s,e,-1.5),*gesture(2,[.24,.10,.13],.62,s,e,.9),key(3,s,[-.23,.25,.24],.24,-7),key(3,e-1,[-.215,.235,.24],.24,2),cam(s,[0,0],[0,-.5,0],5),cam(e-1,[-.006,0],[0,.5,0],13)])
 # 5: sudden wind picks up letter; free independent native object movement.
 shot('05 | Wind at the sari-sari store',18,22,[BG(STORE),pth(L,'Lia reacting'),pth(E,'Letter in the wind'),pth(F,'Wind-blown foreground')],lambda s,e:[bg(),key(1,s,[-.25,.13,.12],.77,0),key(1,s+16,[-.24,.113,.12],.77,-3),key(1,e-1,[-.245,.13,.12],.77,2),key(2,s,[-.23,.245,.24],.24,0),key(2,s+18,[-.08,.075,.24],.24,-24),key(2,s+40,[.06,-.08,.27],.23,30),key(2,s+70,[.40,-.01,.26],.22,-34),key(2,e-1,[.80,-.24,.25],.19,80),key(3,s,[0,0,.21],1.42,-.4),key(3,s+25,[.025,-.015,.21],1.42,2),key(3,s+50,[-.025,.01,.21],1.42,-2),key(3,e-1,[0,0,.21],1.42,0),cam(s,[0,0],[0,-1,0],0),cam(e-1,[.025,0],[0,2,0],9)])
 # 6: Ren follows letter across corridor. Faster walk, changing camera.
 shot('06 | Ren chases the letter down the lane',22,27,wp+[(E,'Letter drifting ahead')],lambda s,e:walk(s,e,1.45)+[key(6,s,[-.08,-.03,.20],.17,25),key(6,s+35,[.15,-.12,.22],.16,-20),key(6,s+75,[.39,.01,.22],.18,40),key(6,e-1,[.55,.25,.21],.15,-10)])
 # 7: closeup letter lands on the ground in front of Ren.
 shot('07 | Letter lands at the riverside park',27,31,[BG(PARK),pth(E,'Recovered envelope')],lambda s,e:[bg(),key(1,s,[.12,-.20,.20],.35,35),key(1,s+24,[.04,.12,.18],.43,-28),key(1,s+46,[.03,.21,.16],.48,6),key(1,e-1,[.03,.21,.16],.48,-4),cam(s,[0,.02],[0,0,0],17),cam(e-1,[0,.04],[0,0,0],28)])
 # 8: reunite Lia and Ren in corridor, envelope rises toward her.
 shot('08 | Ren returns the letter at the park',31,36,[BG(PARK),pth(L,'Lia relieved'),pth(RS,'Ren'),pth(E,'Letter returned')],lambda s,e:[bg(),*gesture(1,[-.24,.13,.12],.77,s,e,-1),*gesture(2,[.24,.10,.13],.64,s,e,1),key(3,s,[.22,.28,.24],.21,8),key(3,s+55,[.03,.18,.25],.23,-4),key(3,e-1,[-.17,.24,.24],.23,-2),cam(s,[0,0],[0,-1,0],0),cam(e-1,[0,0],[0,.4,0],9)])
 # 9: Mika waits in the courtyard.
 shot('09 | Mika waits at the school gate',36,41,[BG(GATE),pth(M,'Mika listening')],lambda s,e:[bg(),*gesture(1,[-.06,.10,.12],.80,s,e,-1.4),cam(s,[-.015,0],[0,-.7,0],0),cam(e-1,[.01,0],[0,.6,0],15)])
 # 10: Ren delivers envelope to Mika.
 shot('10 | Farewell at the school gate',41,46,[BG(GATE),pth(MS,'Mika'),pth(R,'Ren'),pth(E,'Letter handed to Mika')],lambda s,e:[bg(),*gesture(1,[-.24,.10,.12],.71,s,e,-1),*gesture(2,[.24,.11,.13],.67,s,e,1),key(3,s,[.15,.26,.23],.25,5),key(3,s+52,[0,.20,.25],.29,0),key(3,e-1,[-.18,.25,.24],.26,-6),cam(s,[0,0],[0,0,0],6),cam(e-1,[.007,0],[0,-.7,0],14)])
 # 11: deliberate readable note insert, story payoff.
 shot('11 | The message inside',46,52,[BG(D),pth(E,'Open envelope'),pth(N,'Handwritten message')],lambda s,e:[bg(),key(1,s,[.16,.11,.08],.92,-12),key(1,e-1,[.19,.12,.08],.92,-12),key(2,s,[-.15,.20,.20],.93,-8),key(2,s+40,[-.07,-.015,.20],.88,-2),key(2,e-1,[-.04,-.012,.20],.88,0),cam(s,[0,0],[0,0,0],0),cam(e-1,[0,0],[0,0,0],10)])
 # 12: Three-character closing shot. Friendships remain, the story ends.
 shot('12 | Hanggang sa muli — riverside park',52,60,[BG(PARK),pth(M,'Mika'),pth(L,'Lia'),pth(R,'Ren')],lambda s,e:[bg(),*gesture(1,[-.36,.13,.12],.58,s,e,-1),*gesture(2,[-.045,.145,.13],.69,s,e,1),*gesture(3,[.32,.13,.13],.59,s,e,-1),cam(s,[0,0],[0,-.7,0],8),cam(e-1,[.0,0],[0,.8,0],0)])
 lines=[(0,4,'Lia: Huling araw na ni Mika sa school.'),(4,8,'May gusto akong ibigay sa kaniya.'),(8,13,'Ren: Magkikita kami ni Lia sa tindahan.'),(13,18,'Lia: Ren, tulungan mo akong ibigay ito kay Mika.'),(18,22,'Lia: Hala! Yung liham!'),(22,27,'Ren: Sandali! Ako na!'),(27,31,'Ren: Nasa park lang pala ang liham!'),(31,36,'Lia: Salamat, Ren! Andoon si Mika sa gate.'),(36,41,'Mika: Akala ko hindi na kayo darating.'),(41,46,'Ren: Para sa iyo. Galing sa amin ni Lia.'),(52,56,'Mika: Kahit malayo, magkaibigan pa rin tayo.'),(56,60,'Kita tayo ulit.')]
 for line in TIMING:
  w=line['words']
  for j in range(0,len(w),3):
   g=w[j:j+3];st=round(g[0]['start']*24);en=max(st+1,round(g[-1]['end']*24))
   caption(' '.join(x['word'] for x in g),st,en)
 a=call('audio_add',name='Offline Filipino dialogue | measured word cues',frame=0,data_url='data:audio/mp4;base64,'+base64.b64encode((P/'audio/voice.m4a').read_bytes()).decode());print('voice',str(a)[:240],flush=True)
 # Original non-musical foley, on the main timeline, editable.
 a=call('audio_add',name='Original ambience and foley',frame=0,data_url='data:audio/mp4;base64,'+base64.b64encode((P/'audio/foley.m4a').read_bytes()).decode());print('audio',str(a)[:240],flush=True)
 frames=[(s+e)//2 for s,e,_ in cuts]; frames=sorted(set(frames+[round(TIMING[0]['words'][0]['start']*24)+1,round(TIMING[0]['words'][0]['end']*24)]))
 for f in frames:preview(pid,f)
 # Persist exact native source and immediately reopen for visual verification.
 call('timeline_set_playhead',frame=frames[0])
 export(pid,'zip',OUT/'Exocore-Liham-Sa-Hangin-LipSync.zip')
 z=zipfile.ZipFile(OUT/'Exocore-Liham-Sa-Hangin-LipSync.zip');assert z.testzip() is None
 call('project_archive_import',data_url='data:application/zip;base64,'+base64.b64encode((OUT/'Exocore-Liham-Sa-Hangin-LipSync.zip').read_bytes()).decode());rid=call('project_get')['id'];assert pid!=rid
 for f in [frames[0],frames[4],frames[-1]]:assert (OUT/f'frame-{f:03}.png').read_bytes()==preview(rid,f,f'reopen-{f:03}.png')
 qa=call('scene3d_list',project_id=rid);assert len(qa['scenes'])==12
 (OUT/'verification.json').write_text(json.dumps({'duration_frames':1440,'fps':24,'scenes':qa['scenes'],'reopen_exact':[frames[0],frames[4],frames[-1]],'shot_frames':frames},indent=2))
 print('PASS 12 native scenes; three identical reopened frames',flush=True)
 export(rid,'mp4',OUT/'Exocore-Liham-Sa-Hangin-LipSync.mp4',width=720,chroma='420')
try:build()
finally:p.stdin.close();p.wait(10)
