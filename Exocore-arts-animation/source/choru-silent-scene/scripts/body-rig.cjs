'use strict';
const THREE=require('three'), sharp=require('sharp'), fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{spawnSync}=require('node:child_process');
const {render}=require('./render.cjs'),{scenery}=require('./reaction-animation.cjs');
const {validatePlan,soleFromTexture,planPose,supportHeight}=require('./footwork.cjs');
const GROUND_PLAN=validatePlan(JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/body/footwork.json'),'utf8')));
const W=1280,H=720,FPS=24,DEG=Math.PI/180;
const cfgs=[
 {name:'Mika',crop:[205,30,500,992],center:458,baseY:1012,scale:.57,x:440,root:[458,450],spine:[458,410],head:[458,214],
  L:[[394,251],[330,379],[287,453],[232,548]],R:[[521,251],[590,380],[632,453],[686,548]],
  LL:[[414,472],[402,715],[389,928],[389,1002]],RL:[[500,472],[514,715],[527,928],[527,1002]],legStart:686,leftEdge:394,rightEdge:522},
 {name:'Ren',crop:[750,0,540,1022],center:1015,baseY:1014,scale:.60,x:865,root:[1015,499],spine:[1015,457],head:[1015,178],
  L:[[917,233],[870,369],[818,480],[772,546]],R:[[1113,233],[1169,369],[1222,480],[1265,546]],
  LL:[[963,504],[954,723],[938,941],[927,1002]],RL:[[1064,504],[1080,723],[1093,941],[1108,1002]],legStart:497,leftEdge:921,rightEdge:1110}
];
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)},ramp=(t,a,b)=>smooth((t-a)/(b-a)),mix=(a,b,t)=>a+(b-a)*t;
const lerpTrack=(k,t)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<=k[i][0])return mix(k[i-1][1],k[i][1],ramp(t,k[i-1][0],k[i][0]));return k.at(-1)[1];};
function setupBones(c){
 const bones=[],locations=[],names={};
 const add=(name,p,parent=null)=>{const b=new THREE.Bone();b.name=name;const i=bones.length;names[name]=i;bones.push(b);locations.push(p);if(parent===null)b.position.set(...p,0);else{bones[parent].add(b);b.position.set(p[0]-locations[parent][0],p[1]-locations[parent][1],0);}return i;};
 const root=add('pelvis',c.root),spine=add('torso',c.spine,root),head=add('head',c.head,spine);
 for(const s of ['L','R']){const p=c[s],a=add(s+'Shoulder',p[0],spine),e=add(s+'Elbow',p[1],a);add(s+'Wrist',p[2],e);}
 for(const s of ['LL','RL']){const p=c[s],a=add(s+'Hip',p[0],root),e=add(s+'Knee',p[1],a);add(s+'Ankle',p[2],e);}
 return {bones,names,locations};
}
function weights(c,n,x,y){
 const one=id=>[[id,1]],blend=(a,b,t)=>[[a,1-t],[b,t]];
 if(y<c.head[1]-20)return one(n.head);
 if(y<c.head[1]+25)return blend(n.head,n.torso,smooth((y-c.head[1]+20)/45));
 if(y<c.legStart){
  // Anatomy-specific arm boundaries. The upper arm is linked to the same torso at the shoulder.
  for(const s of ['L','R']){
   const p=c[s],sign=s==='L'?-1:1;
   let edge=s==='L'?c.leftEdge:c.rightEdge;
   if(c.name==='Mika'){
    const shoulderBlend=smooth((y-250)/60);
    edge=s==='L'?mix(c.leftEdge,375,shoulderBlend):mix(c.rightEdge,541,shoulderBlend);
    if(y>420)edge=s==='L'?Math.min(edge,387-.29*(y-440)-9):Math.max(edge,530+.29*(y-440)+9);
   }
   if(c.name==='Ren'&&y>315)edge=s==='L'?909:1123;
   if(y>=p[0][1]-18&&y<p[3][1]+25&&sign*(x-edge)> (y>420?0:-8)){
    const shoulderMix=smooth((sign*(x-edge)+(y>420?0:8))/(y>315?12:35))*smooth((y-p[0][1]+18)/45);
    const ef=smooth((y-p[1][1]+36)/72),wf=smooth((y-p[2][1]+28)/56);
    let part=y<p[2][1]-28?blend(n[s+'Shoulder'],n[s+'Elbow'],ef):blend(n[s+'Elbow'],n[s+'Wrist'],wf);
    return [[n.torso,1-shoulderMix],...part.map(([a,b])=>[a,b*shoulderMix])];
   }
  }
  if(y<c.spine[1]+20)return one(n.torso);
  return blend(n.torso,n.pelvis,smooth((y-c.spine[1]+20)/55));
 }
 // Hands extend below the waist: don't mistake separated hands for legs.
 if(y<c.L[3][1]+25&&(x<c.leftEdge-35||x>c.rightEdge+35))return one(n[(x<c.center?'L':'R')+'Wrist']);
 const s=x<c.center?'LL':'RL',p=c[s];
 if(c.name==='Mika'&&y<c.legStart+35)return blend(n.pelvis,n[s+'Hip'],smooth((y-c.legStart)/35));
 if(y<p[1][1]-35)return one(n[s+'Hip']);
 if(y<p[1][1]+35)return blend(n[s+'Hip'],n[s+'Knee'],smooth((y-p[1][1]+35)/70));
 if(y<p[2][1]-38)return one(n[s+'Knee']);
 if(y>=p[2][1]-3)return one(n[s+'Ankle']); // Shoe is rigid; only the ankle/cuff flexes.
 return blend(n[s+'Knee'],n[s+'Ankle'],smooth((y-p[2][1]+38)/35));
}
async function makeRig(master,c){
 const [ox,oy,w,h]=c.crop,rgba=await sharp(master).extract({left:ox,top:oy,width:w,height:h}).ensureAlpha().raw().toBuffer();
 for(let i=0;i<rgba.length;i+=4){if(rgba[i+3]<80)rgba.fill(0,i,i+4);else rgba[i+3]=Math.min(255,Math.round(rgba[i+3]*1.025));}
 const {bones,names}=setupBones(c);
 const pos=[],uv=[],indices=[],skinI=[],skinW=[],tri=[],step=8,nx=Math.ceil((w-1)/step),ny=Math.ceil((h-1)/step);
 let integral=new Uint32Array((w+1)*(h+1));
 for(let y=0;y<h;y++){let row=0;for(let x=0;x<w;x++){row+=rgba[(y*w+x)*4+3]>0?1:0;integral[(y+1)*(w+1)+x+1]=integral[y*(w+1)+x+1]+row;}}
 const has=(x,y,x2,y2)=>integral[(y2+1)*(w+1)+x2+1]-integral[y*(w+1)+x2+1]-integral[(y2+1)*(w+1)+x]+integral[y*(w+1)+x];
 for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){
  const u=Math.min(w-1,x*step),v=Math.min(h-1,y*step);pos.push(u+ox,v+oy,0);uv.push(u,v);
  const ww=weights(c,names,u+ox,v+oy);while(ww.length<4)ww.push([0,0]);skinI.push(...ww.map(z=>z[0]));skinW.push(...ww.map(z=>z[1]));
 }
 for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
  if(!has(x*step,y*step,Math.min(w-1,(x+1)*step),Math.min(h-1,(y+1)*step)))continue;
  const i=y*(nx+1)+x,j=i+nx+1;indices.push(i,i+1,j,j,i+1,j+1);
 }
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(skinI,4));geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute(skinW,4));geo.setIndex(indices);
 const mesh=new THREE.SkinnedMesh(geo,new THREE.MeshBasicMaterial());mesh.add(bones[0]);mesh.updateMatrixWorld(true);mesh.bind(new THREE.Skeleton(bones));
 const soles=Object.fromEntries(['LL','RL'].map(s=>[s,soleFromTexture(c,rgba,w,h,s)]));
 return {c,mesh,bones,names,rgba,w,h,uv,indices,pos,soles,transformed:new Float32Array(pos.length/3*2)};
}
function pose(r,t){
 const {c,bones,names}=r;const b=n=>bones[names[n]],set=(n,val)=>b(n).rotation.z=val*DEG;
 for(const bone of bones)bone.rotation.set(0,0,0);
 const isBoy=c.name==='Ren';const start=isBoy?1.22:2.65,end=isBoy?3.65:5.6;
 const arm= isBoy?'L':'R',other=isBoy?'R':'L';
 const raise=lerpTrack([[0,0],[start,0],[start+.70,1],[end-.5,1],[end,0],[6,0]],t);
 const sign= isBoy?1:-1;
 set(other+'Shoulder',isBoy?19:-19);
 set(arm+'Shoulder',sign*mix(-19,48,raise));
 set(arm+'Elbow',sign*mix(3,58,raise));
 const wave=raise*lerpTrack([[0,0],[start+.7,0],[start+1.02,-12],[start+1.28,12],[start+1.53,-9],[start+1.77,8],[end-.35,0],[6,0]].sort((a,b)=>a[0]-b[0]),t);
 set(arm+'Wrist',sign*wave);
 const gaze=isBoy?1:-1;set('torso',gaze*raise*1.8);
 set('head',gaze*lerpTrack([[0,0],[start,0],[start+.5,3],[start+1,0],[end,0],[6,0]],t));
 if(isBoy){
  const gait=planPose(c,r.soles,GROUND_PLAN,t);r.gait=gait;
  b('pelvis').position.set(c.root[0]+gait.dx,c.root[1]+gait.dy,0);
  // The torso counter-leans toward the support foot, not a random whole-sprite bob.
  b('torso').rotation.z+=Math.min(3,Math.max(-3,gait.dx/24))*DEG*(1-ramp(t,1.78,GROUND_PLAN.duration));
  for(const foot of ['LL','RL']){const a=gait.legs[foot];b(foot+'Hip').rotation.z=a.hip;b(foot+'Knee').rotation.z=a.knee;b(foot+'Ankle').rotation.z=a.ankle;}
 }else{
  b('pelvis').position.set(c.root[0],c.root[1],0);r.gait=null;
 }
 r.mesh.updateMatrixWorld(true);r.mesh.skeleton.update();
}
function paint(r,canvas,t,alreadyPosed=false){
 if(!alreadyPosed)pose(r,t);
 const p=r.transformed,v=new THREE.Vector3();for(let i=0;i<p.length/2;i++){v.set(r.pos[3*i],r.pos[3*i+1],0);r.mesh.applyBoneTransform(i,v);p[2*i]=r.c.x+(v.x-r.c.center)*r.c.scale;p[2*i+1]=665+(v.y-r.c.baseY)*r.c.scale;}
 const {uv,rgba,w,h,indices}=r;
 for(let k=0;k<indices.length;k+=3){
  const a=indices[k]*2,b=indices[k+1]*2,c=indices[k+2]*2;
  const ax=p[a],ay=p[a+1],bx=p[b],by=p[b+1],cx=p[c],cy=p[c+1],den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
  if(Math.abs(den)<.00001)continue;
  const x0=Math.max(0,Math.floor(Math.min(ax,bx,cx))),x1=Math.min(W-1,Math.ceil(Math.max(ax,bx,cx))),y0=Math.max(0,Math.floor(Math.min(ay,by,cy))),y1=Math.min(H-1,Math.ceil(Math.max(ay,by,cy)));
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const px=x+.5,py=y+.5,wa=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/den,wb=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/den,wc=1-wa-wb;
   if(wa<-.00001||wb<-.00001||wc<-.00001)continue;
   const sx=clamp(wa*uv[a]+wb*uv[b]+wc*uv[c],0,w-1),sy=clamp(wa*uv[a+1]+wb*uv[b+1]+wc*uv[c+1],0,h-1);
   const ix=Math.floor(sx),iy=Math.floor(sy),dx=sx-ix,dy=sy-iy,q=(iy*w+ix)*4,qx=(iy*w+Math.min(w-1,ix+1))*4,qy=(Math.min(h-1,iy+1)*w+ix)*4,qxy=(Math.min(h-1,iy+1)*w+Math.min(w-1,ix+1))*4;
   const tex=j=>mix(mix(rgba[q+j],rgba[qx+j],dx),mix(rgba[qy+j],rgba[qxy+j],dx),dy),alpha=tex(3)/255;
   if(alpha<.01)continue;const o=(y*W+x)*4;for(let j=0;j<3;j++)canvas[o+j]=Math.round(canvas[o+j]*(1-alpha)+tex(j)*alpha);canvas[o+3]=255;
  }
 }
}

function contactState(r){
 const v=new THREE.Vector3(),q=new THREE.Quaternion();return ['LL','RL'].map(foot=>{
  const ankle=r.bones[r.names[foot+'Ankle']],s=r.soles[foot];
  ankle.getWorldPosition(v);ankle.getWorldQuaternion(q);
  const angle=2*Math.atan2(q.z,q.w),state=r.gait?.states[foot]||{planted:true,lift:0,dx:0,roll:0};
  const y=v.y+supportHeight(s,angle);
  return {foot,planted:state.planted,lift:state.lift,x:r.c.x+(v.x+s.offset[0]*Math.cos(angle)-s.offset[1]*Math.sin(angle)-r.c.center)*r.c.scale,groundY:665+(s.y-r.c.baseY)*r.c.scale,soleY:665+(y-r.c.baseY)*r.c.scale,angle};
 });
}
function paintShadows(r,canvas){
 for(const p of contactState(r)){
  const rx=24,ry=5,opacity=.34*Math.exp(-p.lift/23)+.08,cy=p.groundY+1;
  for(let y=Math.max(0,Math.floor(cy-ry*2));y<Math.min(H,cy+ry*2);y++)for(let x=Math.max(0,Math.floor(p.x-rx*2));x<Math.min(W,p.x+rx*2);x++){
   const d=((x-p.x)/rx)**2+((y-cy)/ry)**2;if(d>4)continue;const a=opacity*Math.exp(-d*1.7),i=(y*W+x)*4;
   for(let j=0;j<3;j++)canvas[i+j]=Math.round(canvas[i+j]*(1-a)+[44,37,31][j]*a);
  }
 }
}

async function run(master,out,preview=false){
 const rigs=await Promise.all(cfgs.map(c=>makeRig(master,c)));
 const bg=await sharp(Buffer.from(render(scenery()))).ensureAlpha().raw().toBuffer();
 const frame=async(t,file)=>{const raw=Buffer.from(bg);for(const r of rigs){pose(r,t);paintShadows(r,raw);}for(const r of rigs)paint(r,raw,t,true);await sharp(raw,{raw:{width:W,height:H,channels:4}}).png({compressionLevel:2}).toFile(file);};
 if(preview){for(const t of [0,.5,1.6,3.7,5.4])await frame(t,path.join(out,'pose-'+t+'.png'));return;}
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'choru-body-'));try{for(let i=0;i<6*FPS;i++){await frame(i/FPS,path.join(tmp,String(i).padStart(4,'0')+'.png'));if(i%48===0)console.log('frame',i);}
 const vf="drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Uy, Mika!':fontsize=30:fontcolor=white:borderw=2:x=(w-tw)/2:y=h-43:enable='between(t,1.05,2.65)',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Hi, Ren!':fontsize=30:fontcolor=white:borderw=2:x=(w-tw)/2:y=h-43:enable='between(t,3.25,5.4)'";
 const r=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','24','-i',path.join(tmp,'%04d.png'),'-vf',vf,'-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-an',path.resolve(out)],{stdio:'inherit'});if(r.status!==0)throw Error('encode failed');console.log('Three.js',THREE.REVISION,'bones',rigs.map(r=>r.bones.length),'frames',144);
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
module.exports={cfgs,makeRig,pose,paint,weights,contactState,paintShadows,GROUND_PLAN};
if(require.main===module)run(process.argv[2],process.argv[3],process.argv[4]==='preview').catch(e=>{console.error(e);process.exitCode=1;});
