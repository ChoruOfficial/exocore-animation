'use strict';
const assert=require('node:assert/strict');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t;
const ease=x=>{x=clamp(x);return x*x*x*(10+x*(-15+6*x));};
const exact=(o,keys)=>{assert(o&&typeof o==='object'&&!Array.isArray(o));assert.deepEqual(Object.keys(o).sort(),keys.slice().sort());};
function validatePlan(p){
 exact(p,['travel','lift','rollDegrees','duration','steps','pelvisX','pelvisDrop']);
 assert(Number.isFinite(p.travel)&&Math.abs(p.travel)<=180&&Math.abs(p.travel)>0);
 assert(Number.isFinite(p.lift)&&p.lift>=3&&p.lift<=45);
 assert(Number.isFinite(p.rollDegrees)&&p.rollDegrees>=0&&p.rollDegrees<=10);
 assert(Number.isFinite(p.duration)&&p.duration>=1&&p.duration<=12);
 assert(Array.isArray(p.steps)&&p.steps.length===2);
 const seen=new Set();let end=0;
 for(const s of p.steps){exact(s,['foot','start','end']);assert(['LL','RL'].includes(s.foot)&&!seen.has(s.foot));seen.add(s.foot);assert(Number.isFinite(s.start)&&Number.isFinite(s.end)&&s.start>=end&&s.end>s.start+.25&&s.end<=p.duration);end=s.end;}
 for(const [key,limit] of [['pelvisX',220],['pelvisDrop',50]]){
  const track=p[key];assert(Array.isArray(track)&&track.length>=2);let t=-1;
  for(const v of track){assert(Array.isArray(v)&&v.length===2&&v.every(Number.isFinite));assert(v[0]>t&&v[0]>=0&&v[0]<=p.duration&&Math.abs(v[1])<=limit);t=v[0];}
  assert.equal(track[0][0],0);assert.equal(track.at(-1)[0],p.duration);assert.equal(track[0][1],0);
 }
 assert.equal(p.pelvisX.at(-1)[1],p.travel);assert.equal(p.pelvisDrop.at(-1)[1],0);return p;
}
function sample(track,t){if(t<=track[0][0])return track[0][1];for(let i=1;i<track.length;i++)if(t<=track[i][0])return mix(track[i-1][1],track[i][1],smooth((t-track[i-1][0])/(track[i][0]-track[i-1][0])));return track.at(-1)[1];}
function sampleFoot(plan,s,t){
 const step=plan.steps.find(a=>a.foot===s);assert(step);
 const u=clamp((t-step.start)/(step.end-step.start)),swing=t>step.start&&t<step.end;
 return {dx:plan.travel*ease(u),lift:swing?plan.lift*Math.sin(Math.PI*u)**2:0,roll:swing?Math.sign(plan.travel)*plan.rollDegrees*Math.PI/180*Math.sin(2*Math.PI*u)*Math.sin(Math.PI*u):0,planted:!swing};
}
// Find actual opaque shoe silhouette instead of inventing sole landmark.
function soleFromTexture(c,rgba,w,h,foot){
 const ankle=c[foot][2],[ox,oy]=c.crop;let maxY=-Infinity;const pts=[];
 for(let y=Math.max(0,Math.floor(ankle[1]-3-oy));y<h;y++)for(let x=0;x<w;x++){
  const wx=x+ox,wy=y+oy;if((foot==='LL')!==(wx<c.center)||rgba[(y*w+x)*4+3]<190)continue;
  pts.push([wx-ankle[0],wy-ankle[1]]);maxY=Math.max(maxY,wy);
 }
 assert(pts.length>150&&Number.isFinite(maxY),'Shoe silhouette not found');
 const edge=pts.filter(v=>v[1]+ankle[1]>=maxY-3),x=ankle[0]+edge.reduce((a,p)=>a+p[0],0)/edge.length;
 // Only lower contour can provide support for small lateral rolls.
 return {x,y:maxY,offset:[x-ankle[0],maxY-ankle[1]],points:pts.filter(v=>v[1]>=maxY-ankle[1]-15)};
}
function supportHeight(sole,roll){const si=Math.sin(roll),co=Math.cos(roll);let max=-Infinity;for(const [x,y] of sole.points)max=Math.max(max,x*si+y*co);return max;}
function ankleTarget(sole,state){
 const [x,y]=sole.offset,roll=state.roll;return {x:sole.x+state.dx-(x*Math.cos(roll)-y*Math.sin(roll)),y:sole.y-state.lift-supportHeight(sole,roll),roll};
}
function legLengths(p){return [Math.hypot(p[1][0]-p[0][0],p[1][1]-p[0][1]),Math.hypot(p[2][0]-p[1][0],p[2][1]-p[1][1])];}
function solveLeg(p,hx,hy,target){
 const [l1,l2]=legLengths(p),d=Math.hypot(target.x-hx,target.y-hy);assert(d<=l1+l2+.001&&d>=Math.abs(l1-l2),'Unreachable ankle target');
 const safe=clamp(d,Math.abs(l1-l2)+1e-7,l1+l2-1e-7),angle=Math.atan2(target.y-hy,target.x-hx),r1=Math.atan2(p[1][1]-p[0][1],p[1][0]-p[0][0]),r2=Math.atan2(p[2][1]-p[1][1],p[2][0]-p[1][0]),branch=r2-r1<0?-1:1;
 const a1=angle-branch*Math.acos(clamp((l1*l1+safe*safe-l2*l2)/(2*l1*safe),-1,1));
 const a2=a1+branch*Math.acos(clamp((safe*safe-l1*l1-l2*l2)/(2*l1*l2),-1,1));
 return {hip:a1-r1,knee:(a2-r2)-(a1-r1),ankle:target.roll-(a2-r2)};
}
function planPose(c,soles,plan,t){
 const states={},targets={};let dx=sample(plan.pelvisX,t),dy=sample(plan.pelvisDrop,t);
 for(const foot of ['LL','RL']){
  states[foot]=sampleFoot(plan,foot,t);const a=targets[foot]=ankleTarget(soles[foot],states[foot]),p=c[foot],[l1,l2]=legLengths(p),max=l1+l2-.0002,hx=p[0][0]+dx,deltaX=a.x-hx;
  assert(Math.abs(deltaX)<max,'Foot placement too far for rig');
  dy=Math.max(dy,a.y-Math.sqrt(max*max-deltaX*deltaX)-p[0][1]);
 }
 const legs={};for(const foot of ['LL','RL']){const p=c[foot];legs[foot]=solveLeg(p,p[0][0]+dx,p[0][1]+dy,targets[foot]);}
 return {dx,dy,states,targets,legs};
}
module.exports={validatePlan,sampleFoot,soleFromTexture,supportHeight,ankleTarget,solveLeg,planPose};
