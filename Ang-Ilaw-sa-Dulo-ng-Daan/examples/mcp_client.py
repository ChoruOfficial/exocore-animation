import base64,json,os,subprocess,time,pathlib,io,hashlib
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[1]
EXOMOTION=os.environ.get('EXOMOTION_BIN','exomotion')
class MCP:
 def __init__(self,run):
  self.root=pathlib.Path(run);self.root.mkdir(parents=True,exist_ok=True);(self.root/'xdg').mkdir(exist_ok=True);(self.root/'xdg').chmod(0o700)
  env=os.environ.copy();env.update(EXOMOTION_PROJECT_PATH=str(self.root/'active.json'),EXOMOTION_PROJECTS_DIR=str(self.root/'projects'),HOME=str(self.root/'home'),XDG_DATA_HOME=str(self.root/'data'),XDG_CACHE_HOME=str(self.root/'cache'),XDG_CONFIG_HOME=str(self.root/'config'),XDG_RUNTIME_DIR=str(self.root/'xdg'),WGPU_BACKEND='vulkan',RAYON_NUM_THREADS='2')
  self.p=subprocess.Popen([EXOMOTION,'mcp-stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(self.root/'stderr.log','w'),text=True,bufsize=1,env=env);self.i=0
  self.rpc('initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'Native long-form film pipeline','version':'1'}})
 def rpc(self,method,params):
  self.i+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=method,params=params),separators=(',',':'))+'\n');self.p.stdin.flush();l=self.p.stdout.readline()
  if not l:raise RuntimeError('MCP exited')
  r=json.loads(l)
  if 'error'in r or r.get('result',{}).get('isError'):raise RuntimeError(str(r)[:1800])
  return r['result']
 def full(self,tool,**kw):return self.rpc('tools/call',dict(name=tool,arguments=kw))
 def c(self,tool,**kw):return self.full(tool,**kw)['structuredContent']
 def preview(self,pid,f,name):
  im=Image.open(io.BytesIO(base64.b64decode(next(x['data']for x in self.full('project_preview',project_id=pid,frame=f,max_size=960)['content']if x['type']=='image')))).convert('RGB');im.save(name,quality=93)
 def import_zip(self,path):
  return self.c('project_archive_import',data_url='data:application/zip;base64,'+base64.b64encode(pathlib.Path(path).read_bytes()).decode())['id']
 def upload(self,path):
  path=pathlib.Path(path);d=path.read_bytes();b=393216;r=self.c('media_upload',name=path.name,mime='model/gltf-binary',bytes=len(d),offset=0,data_base64=base64.b64encode(d[:b]).decode());u=r['upload_id']
  for off in range(b,len(d),b):r=self.c('media_upload',upload_id=u,offset=off,data_base64=base64.b64encode(d[off:off+b]).decode())
  assert r['complete'];return u
 def batch(self,pid,l,actions,limit=100):
  if not actions:return
  for i in range(0,len(actions),limit):
   rev=self.c('scene3d_list',project_id=pid)['revision'];r=self.c('scene3d_edit',project_id=pid,layer_id=l,revision=rev,actions=actions[i:i+limit]);assert r['committed']
  return r
 def export(self,pid,fmt,path,width=480):
  e=self.c('project_export',project_id=pid,format=fmt,**({'width':width,'chroma':'420'} if fmt=='mp4'else{}));st=time.monotonic();last=-1
  while True:
   x=self.c('export_status',id=e['id']);v=x['progress']
   if v==100:break
   if x.get('error') or time.monotonic()-st>1800:raise RuntimeError(x)
   if int(v)//20!=last:last=int(v)//20;print('render',fmt,v,round(time.monotonic()-st,1),flush=True)
   time.sleep(.25)
  off=0;path=pathlib.Path(path);tmp=path.with_suffix(path.suffix+'.partial')
  with tmp.open('wb')as f:
   while True:
    d=self.c('export_download',id=e['id'],offset=off);f.write(base64.b64decode(d['data_base64']));off=d['next_offset']
    if d['eof']:break
  tmp.replace(path);return time.monotonic()-st
 def close(self):
  self.p.stdin.close();self.p.wait(timeout=30)
