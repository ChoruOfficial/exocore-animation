'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),sharp=require('sharp'),THREE=require('three'),assert=require('node:assert/strict'),{spawnSync}=require('node:child_process');
const {validateGait,validateRig,extractFoot,gaitPose,rx,ry,support}=require('./walking-gait.cjs');
const ROOT=path.join(__dirname,'..'),AS=path.join(ROOT,'assets/walk'),W=1280,H=720;
const G=validateGait(JSON.parse(fs.readFileSync(path.join(AS,'gait.json')))),R=validateRig(JSON.parse(fs.readFileSync(path.join(AS,'profile-rig.json'))));
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
function partWeights(type,joints,y){
 if(type==='torso'){const f=smooth((joints[1][1]+28-y)/56);return [[0,1-f],[1,f]];}
 if(type==='leg'){
  if(y<joints[1][1]-45)return [[0,1]];
  if(y<joints[1][1]+45){let f=smooth((y-joints[1][1]+45)/90);return [[0,1-f],[1,f]];}
  if(y<joints[2][1]-48)return [[1,1]];
  if(y>=joints[2][1]-5)return [[2,1]];
  let f=smooth((y-joints[2][1]+48)/43);return [[1,1-f],[2,f]];
 }
 if(y<joints[1][1]-41)return [[0,1]];
 if(y<joints[1][1]+41){let f=smooth((y-joints[1][1]+41)/82);return [[0,1-f],[1,f]];}
 if(y<joints[2][1]-32)return [[1,1]];
 if(y>=joints[2][1]+18)return [[2,1]];
 let f=smooth((y-joints[2][1]+32)/50);return [[1,1-f],[2,f]];
}
async function part(type,c,far=false){
 const [ox,oy,w,h]=c.crop,tex=await sharp(path.join(AS,'profile-master.png')).extract({left:ox,top:oy,width:w,height:h}).ensureAlpha().raw().toBuffer();
 for(let i=0;i<tex.length;i+=4){if(tex[i+3]<80)tex.fill(0,i,i+4);else {tex[i+3]=Math.min(255,Math.round(tex[i+3]*1.025));if(far)for(let j=0;j<3;j++)tex[i+j]=Math.round(tex[i+j]*.82);}}
 const joints=type==='torso'?[c.pivot,c.neck]:c.joints.slice(0,3),bones=joints.map(()=>new THREE.Bone());
 bones[0].position.set(...joints[0],0);for(let i=1;i<bones.length;i++){bones[i-1].add(bones[i]);bones[i].position.set(joints[i][0]-joints[i-1][0],joints[i][1]-joints[i-1][1],0);}
 const p=[],uv=[],si=[],sw=[],indices=[],step=10,nx=Math.ceil((w-1)/step),ny=Math.ceil((h-1)/step);
 // Integral mask skips wholly transparent cells.
 const integ=new Uint32Array((w+1)*(h+1));
 for(let y=0;y<h;y++){let row=0;for(let x=0;x<w;x++){row+=tex[(y*w+x)*4+3]>0?1:0;integ[(y+1)*(w+1)+x+1]=integ[y*(w+1)+x+1]+row;}}
 const has=(x,y,x2,y2)=>integ[(y2+1)*(w+1)+x2+1]-integ[y*(w+1)+x2+1]-integ[(y2+1)*(w+1)+x]+integ[y*(w+1)+x];
 for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){const u=Math.min(w-1,x*step),v=Math.min(h-1,y*step);p.push(u+ox,v+oy,0);uv.push(u,v);const q=partWeights(type,joints,v+oy);while(q.length<4)q.push([0,0]);si.push(...q.map(z=>z[0]));sw.push(...q.map(z=>z[1]));}
 for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){if(!has(x*step,y*step,Math.min(w-1,(x+1)*step),Math.min(h-1,(y+1)*step)))continue;const a=y*(nx+1)+x,b=a+nx+1;indices.push(a,a+1,b,b,a+1,b+1);}
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(p,3));geo.setAttribute('skinIndex',new THREE.Uint16BufferAttribute(si,4));geo.setAttribute('skinWeight',new THREE.Float32BufferAttribute(sw,4));geo.setIndex(indices);const mesh=new THREE.SkinnedMesh(geo,new THREE.MeshBasicMaterial());mesh.add(bones[0]);mesh.updateMatrixWorld(true);mesh.bind(new THREE.Skeleton(bones));
 return {type,c,mesh,bones,p,uv,indices,tex,w,h,projected:new Float32Array(p.length/3*2)};
}
function assign(r,root,angles){r.bones[0].position.set(...root,0);for(let i=0;i<r.bones.length;i++)r.bones[i].rotation.z=angles[i]||0;r.mesh.updateMatrixWorld(true);r.mesh.skeleton.update();}
function poseRig(rig,t){
 const q=gaitPose(G,R.leg.joints,rig.foot,t),h=q.hip;
 assign(rig.torso,h,[q.torso,q.head]);
 for(let i=0;i<2;i++){
  const l=q.legs[i];assign(rig.legs[i],h,[l.hip,l.knee,l.ankle]);
  const sh=i===0?R.torso.shoulder:R.torso.farShoulder,off=[sh[0]-R.torso.pivot[0],sh[1]-R.torso.pivot[1]],shoulder=[h[0]+rx(off,q.torso),h[1]+ry(off,q.torso)];
  const a=q.arms[i];assign(rig.arms[i],shoulder,[a.shoulder+q.torso,a.elbow,a.wrist]);
 }
 return q;
}
function draw(r,canvas,camera){
 const {p,projected:v,uv,tex,w,h,indices}=r,s=R.render.scale,vec=new THREE.Vector3();
 for(let i=0;i<v.length/2;i++){vec.set(p[3*i],p[3*i+1],0);r.mesh.applyBoneTransform(i,vec);v[2*i]=R.render.startX+vec.x*s-camera;v[2*i+1]=R.render.groundY+vec.y*s;}
 for(let k=0;k<indices.length;k+=3){const a=2*indices[k],b=2*indices[k+1],c=2*indices[k+2],ax=v[a],ay=v[a+1],bx=v[b],by=v[b+1],cx=v[c],cy=v[c+1],den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(Math.abs(den)<.00001)continue;
  const x0=Math.max(0,Math.floor(Math.min(ax,bx,cx))),x1=Math.min(W-1,Math.ceil(Math.max(ax,bx,cx))),y0=Math.max(0,Math.floor(Math.min(ay,by,cy))),y1=Math.min(H-1,Math.ceil(Math.max(ay,by,cy)));
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const wa=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/den,wb=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/den,wc=1-wa-wb;if(wa<-.00001||wb<-.00001||wc<-.00001)continue;
   const sx=clamp(wa*uv[a]+wb*uv[b]+wc*uv[c],0,w-1),sy=clamp(wa*uv[a+1]+wb*uv[b+1]+wc*uv[c+1],0,h-1),ix=Math.floor(sx),iy=Math.floor(sy),dx=sx-ix,dy=sy-iy,q=(iy*w+ix)*4,qx=(iy*w+Math.min(w-1,ix+1))*4,qy=(Math.min(h-1,iy+1)*w+ix)*4,qxy=(Math.min(h-1,iy+1)*w+Math.min(w-1,ix+1))*4;
   const vj=j=>mix(mix(tex[q+j],tex[qx+j],dx),mix(tex[qy+j],tex[qxy+j],dx),dy),alpha=vj(3)/255;if(alpha<.01)continue;const o=(y*W+x)*4;
   for(let j=0;j<3;j++)canvas[o+j]=Math.round(canvas[o+j]*(1-alpha)+vj(j)*alpha);canvas[o+3]=255;
  }
 }
}
function shadows(raw,q,camera,foot){
 const s=R.render.scale;for(const f of q.feet){const x=R.render.startX+(f.x+(foot.heel[0]+foot.toe[0])/2)*s-camera,y=R.render.groundY+1,rx=35,ry=7,a=.31*Math.exp(-f.lift/38)+.04;for(let py=Math.max(0,Math.floor(y-ry*2));py<Math.min(H,y+ry*2);py++)for(let px=Math.max(0,Math.floor(x-rx*2));px<Math.min(W,x+rx*2);px++){let d=((px-x)/rx)**2+((py-y)/ry)**2;if(d>4)continue;const al=a*Math.exp(-d*1.5),i=(py*W+px)*4;for(let j=0;j<3;j++)raw[i+j]=Math.round(raw[i+j]*(1-al)+[37,44,39][j]*al);}}
}
async function setup(){
 const [torso,nearArm,farArm,nearLeg,farLeg]=await Promise.all([part('torso',R.torso),part('arm',R.arm),part('arm',R.arm,true),part('leg',R.leg),part('leg',R.leg,true)]);
 const foot=extractFoot(nearLeg.tex,nearLeg.w,nearLeg.h,R.leg.crop,R.leg.joints);
 const bgFile=path.join(AS,'walkway.png'),fallback=path.join(ROOT,'assets/reference-study/campus.png');
 const file=fs.existsSync(bgFile)?bgFile:fallback;
 const meta=await sharp(file).metadata(),width=Math.max(W+420,Math.ceil(meta.width*H/meta.height)),bg=await sharp(file).resize(width,H,{fit:'fill'}).ensureAlpha().raw().toBuffer();
 return {torso,arms:[nearArm,farArm],legs:[nearLeg,farLeg],foot,bg,width};
}
function cameraOffset(x,max){
 const d=x-R.render.maxCameraCenterX,e=110;const eased=d<=-e?0:d>=e?d:(d+e)**2/(4*e);
 return Math.round(clamp(eased,0,max));
}
async function frame(rig,t,out){
 const q=poseRig(rig,t),camera=cameraOffset(R.render.startX+q.hip[0]*R.render.scale,rig.width-W);
 const raw=Buffer.alloc(W*H*4),left=Math.round(camera);
 for(let y=0;y<H;y++)rig.bg.copy(raw,y*W*4,(y*rig.width+left)*4,(y*rig.width+left+W)*4);
 shadows(raw,q,camera,rig.foot);
 for(const part of [rig.arms[1],rig.legs[1],rig.legs[0],rig.torso,rig.arms[0]])draw(part,raw,camera);
 await sharp(raw,{raw:{width:W,height:H,channels:4}}).png({compressionLevel:2}).toFile(out);
 return q;
}
async function run(out,preview=false){const rig=await setup();if(preview){fs.mkdirSync(out,{recursive:true});for(const [i,t] of [0,.13,.28,.45,.60,.72,.85,1.05,1.4,2.5,3.8].entries())await frame(rig,t,path.join(out,`pose-${i}.png`));return;}
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'choru-walk-'));try{for(let i=0;i<Math.round(G.seconds*G.fps);i++){await frame(rig,i/G.fps,path.join(tmp,String(i).padStart(4,'0')+'.png'));if(i%48===0)console.log('frame',i);}
 const r=spawnSync('ffmpeg',['-v','error','-y','-framerate',String(G.fps),'-i',path.join(tmp,'%04d.png'),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',path.resolve(out)],{stdio:'inherit'});assert.equal(r.status,0);
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
module.exports={G,R,partWeights,setup,poseRig,frame,draw,assign,cameraOffset};
if(require.main===module)run(process.argv[2],process.argv[3]==='preview').catch(e=>{console.error(e);process.exitCode=1;});
