"""Editable expressive captions: original text, no rectangle, real word intervals."""
from mcp_client import *
from PIL import ImageFont
BASE=(250,250,247,255);ACTIVE=(255,211,58,255);DARK=(21,17,14,255)
def captions(m,pid,cues,position=.76,uppercase=True):
    # cues: list of {"start_frame","end_frame","words":[{"text","start_frame","end_frame"}]}
    # One independent word per phase. Layer offsets are based on font metrics.
    # Apply same bounding-box height, width computed proportionally; verify visual previews.
    ids=[]
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',72)
    for cue in cues:
       ws=cue['words'];words=[w['text'].upper() if uppercase else w['text'] for w in ws]
       if not words: continue
       widths=[font.getlength(w) for w in words];gap=font.getlength(' ')*.87
       total=sum(widths)+gap*(len(ws)-1); span=min(.84, total/1420)
       cursor=.5-span/2
       for j,(word,w0,width) in enumerate(zip(words,ws,widths)):
           box=span*width/total;cx=cursor+box/2;cursor+=box+span*gap/total
           phases=[(cue['start_frame'],w0['start_frame'],BASE),(w0['start_frame'],w0['end_frame'],ACTIVE),(w0['end_frame'],cue['end_frame'],BASE)]
           # Actual text stroke, built from eight editable dark text copies.
           # No opaque caption panel or effect-dependent border. Keep ink width independent from active color.
           for dx,dy in [(-2,0),(2,0),(0,-2),(0,2),(-1.5,-1.5),(-1.5,1.5),(1.5,-1.5),(1.5,1.5)]:
              # Use the actual native 576×1024 workshop canvas; coordinates are normalized.
              row=m.c('layer_add',project_id=pid,kind='text',name='CAPTION outline • '+word,text=word,start_frame=cue['start_frame'],end_frame=cue['end_frame'],color=list(DARK))['layer']
              m.c('layer_update',project_id=pid,layer_id=row['id'],properties={'position':[cx+dx/576,position+dy/1024],'scale':[box*1.52,.085],'text_style':{'face':'extra_bold','italic':False,'alignment':'center'},'border_enabled':False,'shadow_enabled':False})
              ids.append(row['id'])
           for start,end,col in phases:
              if end<=start:continue
              row=m.c('layer_add',project_id=pid,kind='text',name='CAPTION • '+word,text=word,start_frame=start,end_frame=end,color=list(col))['layer'];lid=row['id']
              props={'position':[cx,position],'scale':[box*1.52,.085],'text_style':{'face':'extra_bold','italic':False,'alignment':'center'},'border_enabled':False,'shadow_enabled':False}
              m.c('layer_update',project_id=pid,layer_id=lid,properties=props);ids.append(lid)
    return ids
if __name__=='__main__':
    import sys
    src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
    m=MCP(out/'runtime')
    try:
       pid=m.import_zip(src)
       rows=m.c('layer_list',project_id=pid)['layers']
       old=[a['id']for a in rows if 'caption' in a['name'].lower()]
       if old:m.c('layer_delete_many',project_id=pid,layer_ids=old)
       m.c('project_set_title',title='Exocore 3D • Caption practice')
       cues=[{'start_frame':0,'end_frame':48,'words':[{'text':'Munting','start_frame':0,'end_frame':17},{'text':'pangarap','start_frame':17,'end_frame':36}]},{'start_frame':48,'end_frame':96,'words':[{'text':'May','start_frame':48,'end_frame':61},{'text':'liwanag','start_frame':61,'end_frame':85}]}]
       captions(m,pid,cues)
       for f in [7,25,60,80]:m.preview(pid,f,out/f'caption-{f:02}.jpg')
       m.export(pid,'zip',out/'caption-practice-native.zip')
       print('verified native captions',len(cues),len(old))
    finally:m.close()
