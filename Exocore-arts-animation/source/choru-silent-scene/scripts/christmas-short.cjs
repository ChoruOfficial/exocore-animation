'use strict';
// Original subtitle-only short. The user's existing Choru v0.13 assets and
// profile/body rigs are reused; private reference footage is never rendered.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),sharp=require('sharp'),{spawnSync}=require('node:child_process');
const profile=require('./profile-walk.cjs'),ref=require('./reference-scene.cjs'),body=require('./body-rig.cjs');
const W=1280,H=720,FPS=24,FRAMES=324,ROOT=path.join(__dirname,'..');
const ease=v=>{v=Math.min(1,Math.max(0,v));return v*v*(3-2*v)};
const pulse=(t,a,b)=>t<a||t>b?0:Math.sin(Math.PI*ease((t-a)/(b-a)));
const transparent={r:0,g:0,b:0,alpha:0};
const shots=[
 {start:0,end:3.5,kind:'walk',caption:'',speaker:'',words:[]},
 {start:3.5,end:5.75,kind:'mika',caption:'Ren! Merry Christmas!',speaker:'Mika',words:[3.69,3.86,4.11,4.28,4.45,4.69,4.88]},
 {start:5.75,end:8.0,kind:'ren',caption:'Merry Christmas din, Mika.',speaker:'Ren',words:[5.98,6.18,6.41,6.63,6.85,7.07,7.31,7.53]},
 {start:8,end:10.75,kind:'duo',caption:'Salamat sa lahat ngayong taon.',speaker:'Mika',words:[8.22,8.42,8.64,8.85,9.05,9.29,9.5,9.72,9.94,10.15]},
 {start:10.75,end:13.5,kind:'wave',caption:'Ikaw rin! Kita tayo ulit.',speaker:'Ren',words:[10.98,11.2,11.46,11.7,11.9,12.16,12.4,12.62]}
];
function active(t){return shots.find(s=>t>=s.start&&t<s.end)||shots.at(-1)}
function talking(s,t){return s.words.some((x,i)=>t>=x&&t<x+(i%3===2?.139:.115))}
async function cropBg(which,u){
 const width=1760,height=990;
 const left=which==='mika'?40:which==='ren'?258:182;
 const top=which==='duo'?65:93;
 return sharp(bgLarge).extract({left:Math.round(left+16*ease(u)),top:Math.round(top+6*ease(u)),width:1480,height:833}).resize(W,H).png().toBuffer();
}
let bgLarge;
async function layer(sprite,cx,top,height,angle=0,blur=0){
 let im=sharp(sprite).resize({height:Math.round(height)});if(Math.abs(angle)>.02)im=im.rotate(angle,{background:transparent});if(blur>0)im=im.blur(blur);
 const full=await im.png().toBuffer(),m=await sharp(full).metadata(),left=Math.round(cx-m.width/2),y=Math.round(top);
 const ox=Math.max(0,-left),oy=Math.max(0,-y),w=Math.min(m.width-ox,W-Math.max(left,0)),h=Math.min(m.height-oy,H-Math.max(y,0));
 if(w<=0||h<=0)throw Error('empty sprite');
 return {input:await sharp(full).extract({left:ox,top:oy,width:w,height:h}).png().toBuffer(),left:Math.max(0,left),top:Math.max(0,y)};
}
async function setup(){
 const [walk,sprites,rigs]=await Promise.all([profile.setup(),ref.prepareSprites(),Promise.all(body.cfgs.map(c=>body.makeRig(path.join(ROOT,'assets/body/design-master.png'),{...c,x:c.name==="Mika"?390:924})))]);
 const campus=path.join(ROOT,'assets/reference-study/campus.png');
 const wide=await sharp(campus).resize(W,H,{fit:'cover'}).ensureAlpha().raw().toBuffer();
 bgLarge=await sharp(campus).resize(1760,990,{fit:'cover'}).blur(.95).png().toBuffer();
 return {walk,sprites,rigs,wide};
}
async function render(data,t,out){
 const s=active(t),u=(t-s.start)/(s.end-s.start);
 if(s.kind==='walk') {await profile.frame(data.walk,t,out);return;}
 const f=(i)=>data.sprites[i][s.speaker===(i===0?'Mika':'Ren')&&talking(s,t)?'open':'closed'];
 if(s.kind==='wave'){
  const raw=Buffer.from(data.wide);
  // Shift the authored wave timing to the final shot. Both feet are already
  // supported after the rig's validated side-step; pose and joints are genuine.
  const poseTime=2.58+u*2.92;
  for(const r of data.rigs){body.pose(r,poseTime);body.paintShadows(r,raw);}
  for(const r of data.rigs)body.paint(r,raw,poseTime,true);
  await sharp(raw,{raw:{width:W,height:H,channels:4}}).png({compressionLevel:2}).toFile(out);return;
 }
 let lay=[],bg=await cropBg(s.kind,u);
 const nod=pulse(u,.14,.62);
 if(s.kind==='mika'){
  // Talking face holds the eyeline; a small intentional nod at the greeting.
  lay=[await layer(f(0),454+3*ease(u),-8-nod*4,832+14*ease(u),-.55*nod)];
  // Foreground Ren's shoulder, defocused and cropped outside the scene.
  lay.push(await layer(data.sprites[1].closed,1410,205,990,0,5.1));
 }else if(s.kind==='ren'){
  lay=[await layer(f(1),805-3*ease(u),-7-nod*5,841+15*ease(u),.6*nod)];
  lay.push(await layer(data.sprites[0].closed,-125,215,985,0,5.1));
 }else{
  // New composition with held listening pose and a deliberate nod.
  lay=await Promise.all([layer(f(0),337+2*ease(u),36-nod*3,724+14*ease(u),-.5*nod),
                         layer(f(1),936-2*ease(u),32-4*pulse(u,.48,.94),741+14*ease(u),.5*pulse(u,.48,.94))]);
 }
 await sharp(bg).composite(lay).png({compressionLevel:2}).toFile(out);
}
async function main(out,preview=false){
 const data=await setup();
 if(preview){fs.mkdirSync(out,{recursive:true});for(const [i,t] of [.3,1.3,2.65,3.8,4.55,6.3,6.95,8.8,10.1,11.25,12.9].entries())await render(data,t,path.join(out,'shot-'+String(i).padStart(2,'0')+'.png'));return;}
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'choru-christmas-'));
 try{
  for(let i=0;i<FRAMES;i++){await render(data,i/FPS,path.join(tmp,String(i).padStart(4,'0')+'.png'));if(i%48===0)console.log('frame',i,'of',FRAMES);}
  // Readable subtitle-safe titles, all captions are original; silent video.
  const font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';
  const subs=shots.filter(s=>s.caption).map(s=>`drawtext=fontfile=${font}:text='${s.caption}':fontsize=36:fontcolor=white:borderw=2.2:box=1:boxcolor=black@0.42:boxborderw=12:x=(w-tw)/2:y=h-78:enable='between(t,${s.words[0]},${s.end-.12})'`);
  const title=`drawtext=fontfile=${font}:text='BAGO ANG BAKASYON':fontsize=25:fontcolor=white:box=1:boxcolor=black@.36:boxborderw=10:x=54:y=44:enable='between(t,.28,2.8)'`;
  const vf=[title,...subs,'fade=t=in:st=0:d=0.32','fade=t=out:st=13.05:d=0.45'].join(',');
  const p=spawnSync('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate',String(FPS),'-i',path.join(tmp,'%04d.png'),'-vf',vf,'-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-an',path.resolve(out)],{stdio:'inherit'});
  if(p.status!==0)throw Error('FFmpeg failed');
 } finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
module.exports={shots,setup,render};
if(require.main===module)main(process.argv[2],process.argv[3]==='preview').catch(e=>{console.error(e);process.exitCode=1});
