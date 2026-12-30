#!/usr/bin/env python3
"""Rebuild the native Exocore Animation template using documented local MCP.
Requires the official ExoMotion desktop executable. Python is only the
authoring/test client; the saved project runs in ExoMotion without Python."""
import os,sys,json,subprocess,base64,pathlib,time,hashlib,zipfile,math
P=pathlib.Path(__file__).resolve().parent
A=P/'assets'
BIN=pathlib.Path(os.environ.get('EXOMOTION_BINARY',str(P/'exomotion'))).resolve()
OUT=P/'native-template-output';OUT.mkdir(exist_ok=True)
RUN=P/'native-session'; RUN.mkdir(exist_ok=True)
env=os.environ.copy();env.update(EXOMOTION_PROJECT_PATH=str(RUN/'active.json'),EXOMOTION_PROJECTS_DIR=str(RUN/'library'),XDG_DATA_HOME=str(RUN/'xdg'),HOME=str(RUN/'home'))
p=subprocess.Popen([str(BIN),'mcp-stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env,bufsize=1)
counter=0
def rpc(method,params):
    global counter
    counter+=1
    p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=counter,method=method,params=params),separators=(',',':'))+'\n');p.stdin.flush()
    raw=p.stdout.readline()
    if not raw: raise RuntimeError('EOF from native binary')
    r=json.loads(raw)
    if 'error' in r or r['result'].get('isError'): raise RuntimeError(str(r)[:1600])
    return r['result']
def c(n,**a):
    r=rpc('tools/call',dict(name=n,arguments=a))
    return r.get('structuredContent'),r.get('content')
def call(n,**a):
    return c(n,**a)[0]
def preview(pid,f):
    r,c0=c('project_preview',project_id=pid,frame=f,max_size=720)
    b=base64.b64decode(next(x['data'] for x in c0 if x['type']=='image'))
    (OUT/f'frame-{f:03}.png').write_bytes(b); return b
def export(pid,fmt,out):
    job=call('project_export',project_id=pid,format=fmt)
    started=time.monotonic()
    while True:
        s=call('export_status',id=job['id'])
        if s['progress']==100:break
        if time.monotonic()-started>240: raise RuntimeError('Export did not complete')
        time.sleep(.15)
    off=0
    with open(out,'wb') as f:
        while True:
            b=call('export_download',id=job['id'],offset=off)
            part=base64.b64decode(b['data_base64']); f.write(part); off=b['next_offset']
            if b['eof']:break
    print(f'export {fmt}: {off} bytes',flush=True)
def art(name):return 'data:image/webp;base64,'+base64.b64encode((A/name).read_bytes()).decode()
def tr(part,frame=None,position=None,scale=None,rotation=None,curve=None):
    a={'op':'transform','part':part}
    for k,v in [('frame',frame),('position',position),('scale',scale),('rotation',rotation),('curve',curve)]:
        if v is not None:a[k]=v
    return a
def cam(frame,position,rotation,lens):
    return {'op':'camera','frame':frame,'position':position,'rotation':rotation,'lens':lens,'curve':{'Preset':'ease-in-out'}}
def renamed(i,name):
    return dict(op='rename',part=i,name=name)
def create_scene(pid,title,start,end,planes,actions):
    r=call('scene3d_create',project_id=pid,seed='cube',name=title,start_frame=start,end_frame=end)
    sid=r['layer_id']
    for f,label in planes:
        r=call('media3d_import',project_id=pid,layer_id=sid,revision=r['revision'],asset_id=asset_ids[f],name=label)
    base=[dict(op='delete',part=0),dict(op='aspect',size=[960,540])]+[renamed(i,label) for i,(_,label) in enumerate(planes)]
    r=call('scene3d_edit',project_id=pid,layer_id=sid,revision=r['revision'],actions=base+actions)
    assert r['committed']
    print(title,'scene',r['stats'],'camera keys',len(r['camera']['keys']),flush=True)
    return sid
def shape(name,start,end,position,scale,color):
    r=call('layer_add',kind='shape',name=name,shape='Rectangle',start_frame=start,end_frame=end,color=color)
    lid=r['layer']['id']
    call('layer_update',layer_id=lid,properties=dict(position=position,scale=scale))
    return lid
def text(name,label,start,end,position,scale,color,weight='semi_bold',alignment='center'):
    r=call('layer_add',kind='text',text=label,name=name,color=color,start_frame=start,end_frame=end)
    lid=r['layer']['id']
    call('layer_update',layer_id=lid,properties=dict(text_style=dict(face=weight,italic=False,alignment=alignment),position=position,scale=scale))
    return lid
ease={'Preset':'ease-in-out'}
def poses(i,start,mid,end,p0,p1,p2,s,turn):
    return [
      tr(i,start,p0,s,[0,0,0],ease),
      tr(i,mid,p1,s,[0,turn[0],turn[1]],ease),
      tr(i,end,p2,s,[0,0,0],ease)]
def build():
    init=rpc('initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'Exocore Animation Template Builder','version':'1.0.0'}})
    print('native',init['serverInfo'],flush=True)
    tools=rpc('tools/list',{})['tools']; assert any(t['name']=='scene3d_edit' for t in tools)
    for topic in ['editing','scene3d','text','media','preview']:
        call('skill_read',topic=topic)
    p0=call('project_create',title='Exocore Animation | Bago ang Bakasyon',width=960,height=540,fps=24)
    pid=p0['id'];call('project_settings',duration_frames=324)
    call('media_list')
    for name in ['campus.webp','walkway.webp','profile-arm-far.webp','profile-leg-far.webp','profile-leg.webp','profile-torso.webp','profile-arm.webp','mika-speaking.webp','ren-speaking.webp','mika-quiet.webp','ren-quiet.webp']:
        a=call('media_import',name=name,data_url=art(name))
        asset_ids[name]=a['asset_id']
    scenes=[]
    # 1. Profile walk from the original articulated Choru asset sheet.
    # Rigid native media planes, no skinning; each limb is independently
    # keyed around its source joint pivot, with separate near/far depth.
    walk=[tr(0,None,[0,0,-.30],[2.05,2.05,1])]
    joints=[
       # part, original crop width/height, pivot within crop, attachment
       # offset relative to hip, depth, swing direction/amplitude
       (1,148,746,73,93,[.012,-.111],.055,-1,16),
       (2,279,974,96,103,[.012,.002],.065,1,17),
       (3,279,974,96,103,[-.004,.002],.115,-1,17),
       (4,355,1014,189,917,[0,0],.13,0,0),
       (5,148,746,73,93,[-.016,-.111],.15,1,16),
    ]
    for i,w,h,px,py,offset,depth,phase,amplitude in joints:
        pivot=[(px-w*.5)*.72/max(w,h),(py-h*.5)*.72/max(w,h),0]
        walk.append(dict(op='pivot',part=i,point=pivot))
        scale=.00025*max(w,h)/.72
        for f in [0,6,12,18,24,30,36,42,48,54,60,66,71]:
            k=f/71
            swing=math.cos(f*2*math.pi/24)
            root_x=-.285+.44*k
            root_y=.023+.004*math.cos(f*4*math.pi/24)
            lean=1.0*math.sin(f*2*math.pi/24)
            angle=phase*amplitude*swing if phase else lean
            pos=[root_x+offset[0]-pivot[0],root_y+offset[1]-pivot[1],depth]
            walk.append(tr(i,f,pos,[scale]*3,[0,0,angle],ease))
    walk.extend([cam(0,[0,0],[0,-.4,0],0),cam(71,[.035,0],[0,1.0,0],8),{'op':'marker','frame':0,'enabled':True}])
    scenes.append(create_scene(pid,'01 | Ren walks to campus',0,72,[
      ('walkway.webp','School walkway — far plane'),
      ('profile-arm-far.webp','Ren — far arm'),
      ('profile-leg-far.webp','Ren — far leg'),
      ('profile-leg.webp','Ren — near leg'),
      ('profile-torso.webp','Ren — head and torso'),
      ('profile-arm.webp','Ren — near arm')
    ],walk))
    # 2. An intentional close-up; speaking expression is its own source art.
    scenes.append(create_scene(pid,'02 | Mika greets Ren',72,138,[
      ('campus.webp','Campus — far plane'),('mika-speaking.webp','Mika — speaking'),('ren-quiet.webp','Ren — foreground listening')
    ],[
      tr(0,None,[0,0,-.30],[2.05,2.05,1]),
      *poses(1,72,103,137,[-.20,.13,.13],[-.195,.118,.13],[-.20,.13,.13],[.87]*3,[-2,-1.7]),
      tr(2,None,[.47,.25,.24],[.76]*3,[0,-6,0]),
      cam(72,[0,0],[0,-1.0,0],0),cam(137,[-.014,0],[0,2.0,0],15),
      {'op':'marker','frame':72,'enabled':True}]))
    scenes.append(create_scene(pid,'03 | Ren replies',138,210,[
      ('campus.webp','Campus — far plane'),('ren-speaking.webp','Ren — speaking'),('mika-quiet.webp','Mika — foreground listening')
    ],[
      tr(0,None,[0,0,-.30],[2.05,2.05,1]),
      *poses(1,138,170,209,[.20,.13,.13],[.195,.118,.13],[.20,.13,.13],[.87]*3,[1.4,1.3]),
      tr(2,None,[-.47,.25,.24],[.76]*3,[0,5,0]),
      cam(138,[0,0],[0,1.5,0],0),cam(209,[.014,0],[0,-1.0,0],15),
      {'op':'marker','frame':138,'enabled':True}]))
    scenes.append(create_scene(pid,'04 | See you next year',210,324,[
       ('campus.webp','Campus — far plane'),('mika-quiet.webp','Mika — smile'),('ren-quiet.webp','Ren — smile')
    ],[
      tr(0,None,[0,0,-.30],[2.09,2.09,1]),
      *poses(1,210,264,323,[-.23,.09,.11],[-.224,.08,.11],[-.23,.09,.11],[.74]*3,[3,-1.4]),
      *poses(2,210,280,323,[.23,.09,.13],[.224,.081,.13],[.23,.09,.13],[.75]*3,[-3,1.1]),
      cam(210,[0,0],[0,-1.4,0],8),cam(323,[.008,0],[0,1.0,0],0),
      {'op':'marker','frame':210,'enabled':True}]))
    # Main timeline overlays are editable native text and rectangles.
    shape('Title panel',0,72,[.22,.085],[.40,.105],[15,31,34,220])
    text('Title | edit me','BAGO ANG BAKASYON',0,72,[.22,.085],[.35,.115],[255,247,227,255],'bold')
    rows=[(72,138,'Mika','Ren! Merry Christmas!'),(138,210,'Ren','Merry Christmas din, Mika.'),(210,267,'Mika','Salamat sa lahat ngayong taon.'),(267,324,'Ren','Ikaw rin! Kita tayo ulit.')]
    for st,en,who,line in rows:
        shape(who+' caption backing',st,en,[.5,.91],[.74,.13],[12,24,31,229])
        text(who+' dialogue',line,st,en,[.5,.91],[.67,.135],[255,248,230,255],'medium')
    # Verify scene inventory and track data before export.
    current=call('scene3d_list',project_id=pid)
    assert len(current['scenes'])==4
    qa=[]
    for sid,f in zip(scenes,[35,103,170,264]):
        r=call('scene3d_get',project_id=pid,layer_id=sid,frame=f)
        assert len(r['camera']['keys'])>=2 and r['stats']['media'] in [3,6]
        assert any(x['key_count']>=3 for x in r['parts'])
        qa.append({'name':sid,'stats':r['stats'],'camera_keys':len(r['camera']['keys']),'part_names':[x['name'] for x in r['parts']]})
    frames=[0,35,71,72,103,137,138,170,209,210,264,323]
    for f in frames:
        preview(pid,f)
    sheet,c0=c('project_contact_sheet',project_id=pid,frames=[35,103,170,264],tile_size=320)
    if sheet and 'png' in sheet:(OUT/'contact-sheet.png').write_bytes(base64.b64decode(sheet['png']))
    else:(OUT/'contact-sheet.png').write_bytes(base64.b64decode(next(x['data'] for x in c0 if x['type']=='image')))
    call('timeline_set_playhead',frame=35)
    export(pid,'zip',OUT/'project.zip')
    with zipfile.ZipFile(OUT/'project.zip') as z:
        assert z.testzip() is None
        assert 'project.xml' in z.namelist()
    reopened=call('project_archive_import',data_url='data:application/zip;base64,'+base64.b64encode((OUT/'project.zip').read_bytes()).decode())
    rid=call('project_get')['id']; assert rid !=pid
    restored=call('scene3d_list',project_id=rid);assert len(restored['scenes'])==4
    for old,new,f in zip(qa,sorted(restored['scenes'],key=lambda r:r['name']),[35,103,170,264]):
        rr=call('scene3d_get',project_id=rid,layer_id=new['layer_id'],frame=f)
        assert rr['stats']==old['stats'] and len(rr['camera']['keys'])==old['camera_keys']
        assert [x['name'] for x in rr['parts']]==old['part_names']
        old_image=(OUT/f'frame-{f:03}.png').read_bytes()
        r,cc=c('project_preview',project_id=rid,frame=f,max_size=720)
        new_image=base64.b64decode(next(x['data'] for x in cc if x['type']=='image'))
        assert old_image==new_image,'Saved/reopened preview differed'
    (OUT/'verification.json').write_text(json.dumps({'native':init['serverInfo'],'frames':frames,'scene_count':4,'project_archive_bytes':(OUT/'project.zip').stat().st_size,'archive_sha256':hashlib.sha256((OUT/'project.zip').read_bytes()).hexdigest(),'reopen_preview_identity_frames':[35,103,170,264],'scene_checks':qa,'note':'Native 2.5D media planes with real 3D camera and object keyframes; no weighted rig or lip sync. Native desktop smoke test only.'},indent=2)+'\n')
    print('PASS native export/reimport, 4 exact image comparisons',flush=True)
asset_ids={}
try:build()
finally:
    p.stdin.close();p.wait(10)
