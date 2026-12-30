'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),sharp=require('sharp'),assert=require('node:assert/strict'),{spawnSync}=require('node:child_process');
const {cfgs,makeRig,paint,pose,paintShadows}=require('./body-rig.cjs');
const ROOT=path.join(__dirname,'..'),AS=path.join(ROOT,'assets/reference-study'),W=1280,H=720;
const alpha={r:0,g:0,b:0,alpha:0};
const exact=(x,k)=>assert.deepEqual(Object.keys(x).sort(),k.slice().sort());
function validate(p){
 exact(p,['width','height','fps','duration','shots']);assert.equal(p.width,W);assert.equal(p.height,H);assert.equal(p.fps,24);assert(p.duration>0&&p.duration<=30);
 let t=0;for(const s of p.shots){exact(s,['start','end','kind','speaker','caption','words']);assert.equal(s.start,t);assert(s.end>s.start);t=s.end;assert(['wide-rig','ren-close','mika-close','two-shot'].includes(s.kind));assert(['Mika','Ren'].includes(s.speaker));assert(typeof s.caption==='string'&&s.caption.length<64);let w=s.start;for(const n of s.words){assert(Number.isFinite(n)&&n>=w&&n<s.end);w=n;}}assert.equal(p.duration,t);return p;
}
function mouthOpen(s,t){return s.words.some(n=>t>=n&&t<n+.105);}
async function prepareSprites(){
 const src=path.join(AS,'expressions.png'),meta=await sharp(src).metadata(),w=Math.floor(meta.width/2),h=640;
 const sprites=[];
 for(let i=0;i<4;i++){
  const top=i<2?0:h, height=i<2?h:meta.height-h;
  const raw=await sharp(src).extract({left:(i%2)*w,top,width:w,height}).ensureAlpha().raw().toBuffer();
  for(let j=0;j<raw.length;j+=4){if(raw[j+3]<80)raw.fill(0,j,j+4);}
  sprites.push(await sharp(raw,{raw:{width:w,height,channels:4}}).png().toBuffer());
 }
 // Source mouth patch registered to the same closed-pose facial landmark.
 const recipe=[
  {base:0,open:1,from:[351,320,88,67],to:[371,316]},
  {base:2,open:3,from:[200,324,83,78],to:[211,318]}
 ];
 const set=[];
 for(const r of recipe){
  const [x,y,w,h]=r.from,mask=Buffer.from(`<svg width="${w}" height="${h}" xmlns="http://www.w3.org/2000/svg"><defs><radialGradient id="fall"><stop offset="68%" stop-color="white"/><stop offset="100%" stop-color="white" stop-opacity="0"/></radialGradient></defs><ellipse cx="${w/2}" cy="${h/2}" rx="${w/2}" ry="${h/2}" fill="url(#fall)"/></svg>`);
  const patch=await sharp(sprites[r.open]).extract({left:x,top:y,width:w,height:h}).ensureAlpha().composite([{input:mask,blend:'dest-in'}]).png().toBuffer();
  const base=await sharp(sprites[r.base]).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  const raw=await sharp(sprites[r.base]).composite([{input:patch,left:r.to[0],top:r.to[1]}]).ensureAlpha().raw().toBuffer();
  for(let i=0;i<raw.length;i+=4){const px=(i/4)%base.info.width,py=Math.floor(i/4/base.info.width);
   if(px<r.to[0]||px>=r.to[0]+w||py<r.to[1]||py>=r.to[1]+h)base.data.copy(raw,i,i,i+4);
   else raw[i+3]=base.data[i+3];
  }
  const joined=await sharp(raw,{raw:{width:base.info.width,height:base.info.height,channels:4}}).png().toBuffer();
  set.push({closed:sprites[r.base],open:joined,react:sprites[r.open]});
 }
 return set;
}
async function layer(sprite,cx,top,height){
 const png=await sharp(sprite).resize({height}).png().toBuffer(),m=await sharp(png).metadata();
 const left=Math.round(cx-m.width/2),y=Math.round(top),ox=Math.max(0,-left),oy=Math.max(0,-y);
 const w=Math.min(m.width-ox,W-Math.max(left,0)),h=Math.min(m.height-oy,H-Math.max(y,0));
 assert(w>0&&h>0);
 return {input:await sharp(png).extract({left:ox,top:oy,width:w,height:h}).png().toBuffer(),left:Math.max(left,0),top:Math.max(0,y)};
}
async function makeBgs(){
 const file=path.join(AS,'campus.png');
 const wide=await sharp(file).resize(W,H,{fit:'cover'}).png().toBuffer();
 const zoom=await sharp(file).resize(1900,1069,{fit:'cover'}).blur(1.25).png().toBuffer();
 const ren=await sharp(zoom).extract({left:530,top:120,width:W,height:H}).png().toBuffer();
 const mika=await sharp(zoom).extract({left:40,top:85,width:W,height:H}).png().toBuffer();
 const two=await sharp(zoom).extract({left:270,top:100,width:W,height:H}).png().toBuffer();
 const shadow=Buffer.from('<svg width="1280" height="720"><ellipse cx="440" cy="663" rx="70" ry="10" fill="#4c3931" opacity=".20"/><ellipse cx="835" cy="663" rx="78" ry="10" fill="#4c3931" opacity=".23"/></svg>');
 return {wide:await sharp(wide).ensureAlpha().raw().toBuffer(),ren,mika,two};
}
async function setup(){const plan=validate(JSON.parse(fs.readFileSync(path.join(AS,'shots.json'),'utf8')));const [sprites,bgs,rigs]=await Promise.all([prepareSprites(),makeBgs(),Promise.all(cfgs.map(c=>makeRig(path.join(ROOT,'assets/body/design-master.png'),c)))]);return {plan,sprites,bgs,rigs};}
async function frame(data,t,out){
 const {plan,sprites,bgs,rigs}=data,s=plan.shots.find(z=>t>=z.start&&t<z.end)||plan.shots.at(-1);
 if(s.kind==='wide-rig'){const raw=Buffer.from(bgs.wide);for(const r of rigs){pose(r,t);paintShadows(r,raw);}for(const r of rigs)paint(r,raw,t,true);await sharp(raw,{raw:{width:W,height:H,channels:4}}).png({compressionLevel:2}).toFile(out);return;}
 const speak=mouthOpen(s,t),f=(i)=>sprites[i][s.speaker===(i===0?'Mika':'Ren')&&speak?'open':'closed'];
 let bg,lay;
 if(s.kind==='ren-close'){bg=bgs.ren;lay=[await layer(f(1),820,14,880)];}
 else if(s.kind==='mika-close'){bg=bgs.mika;lay=[await layer(f(0),475,14,875)];}
 else {bg=bgs.two;lay=await Promise.all([layer(f(0),320,70,740),layer(f(1),975,57,755)]);}
 await sharp(bg).composite(lay).png({compressionLevel:2}).toFile(out);
}
async function run(out,preview){const data=await setup();if(preview){fs.mkdirSync(out,{recursive:true});for(const t of [.6,1.7,2.4,2.65,4.6,4.9,7.14,8.4])await frame(data,t,path.join(out,`shot-${t}.png`));return;}
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'choru-study-'));try{for(let i=0;i<data.plan.duration*24;i++){await frame(data,i/24,path.join(tmp,String(i).padStart(4,'0')+'.png'));if(i%48===0)console.log('frame',i);}
 const vf=data.plan.shots.map(s=>`drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='${s.caption.replace(/:/g,'\\:')}':fontsize=31:fontcolor=white:borderw=2:x=(w-tw)/2:y=h-54:enable='between(t,${s.words[0]},${s.end-.08})'`).join(',');
 const r=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','24','-i',path.join(tmp,'%04d.png'),'-vf',vf,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',path.resolve(out)],{stdio:'inherit'});assert.equal(r.status,0);
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}}
module.exports={validate,mouthOpen,prepareSprites,setup,frame};
if(require.main===module)run(process.argv[2],process.argv[3]==='preview').catch(e=>{console.error(e);process.exitCode=1;});
