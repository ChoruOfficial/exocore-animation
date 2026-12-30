'use strict';
const assert=require('node:assert/strict');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)},lerp=(a,b,x)=>a+(b-a)*x,rad=x=>x*Math.PI/180;
const exact=(o,k)=>{assert(o&&typeof o==='object'&&!Array.isArray(o));assert.deepEqual(Object.keys(o).sort(),k.slice().sort());};
function validateGait(g){
 exact(g,['cycleSeconds','stanceFraction','strideRatio','swingLiftRatio','heelStrikeDegrees','toeOffDegrees','armSwingDegrees','elbowFlexDegrees','pelvisHeightRatio','pelvisBobRatio','torsoLeanDegrees','torsoRockDegrees','headNodDegrees','wristSwingDegrees','seconds','fps']);
 for(const [k,min,max] of [['cycleSeconds',.85,1.65],['stanceFraction',.55,.68],['strideRatio',.6,1.55],['swingLiftRatio',.04,.16],['heelStrikeDegrees',-20,-5],['toeOffDegrees',12,35],['armSwingDegrees',8,26],['elbowFlexDegrees',2,18],['pelvisHeightRatio',.86,.98],['pelvisBobRatio',.005,.04],['torsoLeanDegrees',-6,3],['torsoRockDegrees',0,2],['headNodDegrees',0,2],['wristSwingDegrees',0,6],['seconds',2,15]])assert(Number.isFinite(g[k])&&g[k]>=min&&g[k]<=max,k);
 assert.equal(g.fps,24);return g;
}
function validateRig(r){
 exact(r,['torso','arm','leg','render']);exact(r.torso,['crop','pivot','shoulder','farShoulder','neck']);exact(r.arm,['crop','joints']);exact(r.leg,['crop','joints']);exact(r.render,['scale','groundY','startX','maxCameraCenterX']);
 const coord=p=>assert(Array.isArray(p)&&p.length===2&&p.every(Number.isFinite));
 for(const k of ['torso','arm','leg']){const a=r[k].crop;assert(a.length===4&&a.every(Number.isInteger)&&a[2]>0&&a[3]>0);}
 [r.torso.pivot,r.torso.shoulder,r.torso.farShoulder,r.torso.neck].forEach(coord);
 for(const k of ['arm','leg']){assert(r[k].joints.length===4);r[k].joints.forEach(coord);}
 assert(r.render.scale>0&&r.render.scale<=1&&r.render.groundY>0&&r.render.groundY<=720);return r;
}
function track(keys,p){if(p<=keys[0][0])return keys[0][1];for(let i=1;i<keys.length;i++)if(p<=keys[i][0])return lerp(keys[i-1][1],keys[i][1],smooth((p-keys[i-1][0])/(keys[i][0]-keys[i-1][0])));return keys.at(-1)[1];}
const lengths=p=>[Math.hypot(p[1][0]-p[0][0],p[1][1]-p[0][1]),Math.hypot(p[2][0]-p[1][0],p[2][1]-p[1][1])];
const rx=(p,a)=>p[0]*Math.cos(a)-p[1]*Math.sin(a),ry=(p,a)=>p[0]*Math.sin(a)+p[1]*Math.cos(a);
function support(foot,angle){let m=-Infinity;for(const p of foot.points)m=Math.max(m,ry(p,angle));return m;}
function extractFoot(rgba,w,h,crop,joints){
 const ankle=joints[2],pts=[];for(let y=Math.max(0,ankle[1]-crop[1]-5);y<h;y++)for(let x=0;x<w;x++)if(rgba[(y*w+x)*4+3]>190)pts.push([x+crop[0]-ankle[0],y+crop[1]-ankle[1]]);
 assert(pts.length>1000);
 const ground=Math.max(...pts.map(p=>p[1])),edge=pts.filter(p=>p[1]>=ground-4);
 const heel=edge.reduce((a,b)=>b[0]<a[0]?b:a),toe=edge.reduce((a,b)=>b[0]>a[0]?b:a);
 assert(toe[0]-heel[0]>30);
 return {heel,toe,points:pts.filter(p=>p[1]>=ground-50),ground};
}
function feetAt(g,foot,len,t,offset){
 const stride=len*g.strideRatio,abs=t/g.cycleSeconds+offset,cycle=Math.floor(abs),phase=abs-cycle;
 const anchorHeel=(cycle-offset+.31)*stride;
 const anchorToe=anchorHeel+foot.toe[0]-foot.heel[0];
 const H=rad(g.heelStrikeDegrees),T=rad(g.toeOffDegrees),s=g.stanceFraction;
 const groundAt=(pivot,world,angle)=>({x:world-rx(pivot,angle),y:-support(foot,angle),angle,pivot,anchor:world});
 if(phase<s){
  const a=track([[0,H],[.12,0],[.37,0],[s,T]],phase),isToe=phase>=.37;
  const pivot=isToe?foot.toe:foot.heel,anchor=isToe?anchorToe:anchorHeel;
  return {...groundAt(pivot,anchor,a),phase,stance:true,stage:phase<.12?'heel-rocker':phase<.37?'flat-stance':'toe-rocker',lift:0};
 }
 const p=(phase-s)/(1-s),start=groundAt(foot.toe,anchorToe,T),end=groundAt(foot.heel,anchorHeel+stride,H);
 const angle=track([[0,T],[.23,rad(14)],[.52,rad(1)],[.82,H],[1,H]],p);
 const lift=len*g.swingLiftRatio*Math.sin(Math.PI*p)**2;
 return {x:lerp(start.x,end.x,smooth(p)),y:-support(foot,angle)-lift,angle,phase,stance:false,stage:'swing',lift,pivot:null,anchor:null};
}
function solveProfileLeg(joints,hip,target){
 const [l1,l2]=lengths(joints),dx=target.x-hip[0],dy=target.y-hip[1],d=Math.hypot(dx,dy);
 assert(d<=l1+l2+.002&&d>=Math.abs(l1-l2)-.002,'Unreachable walking target');
 const k=clamp(d,Math.abs(l1-l2)+.0001,l1+l2-.0001),theta=Math.atan2(dy,dx);
 // In a right-facing profile knee flexes forward; ankle trails behind bent knee.
 const a1=theta-Math.acos(clamp((l1*l1+k*k-l2*l2)/(2*l1*k),-1,1)),a2=a1+Math.acos(clamp((k*k-l1*l1-l2*l2)/(2*l1*l2),-1,1));
 const rest1=Math.atan2(joints[1][1]-joints[0][1],joints[1][0]-joints[0][0]),rest2=Math.atan2(joints[2][1]-joints[1][1],joints[2][0]-joints[1][0]);
 return {hip:a1-rest1,knee:(a2-rest2)-(a1-rest1),ankle:target.angle-(a2-rest2)};
}
function gaitPose(g,joints,foot,t){
 const [l1,l2]=lengths(joints),len=l1+l2,stride=len*g.strideRatio,rootX=t/g.cycleSeconds*stride;
 const near=feetAt(g,foot,len,t,0),far=feetAt(g,foot,len,t,.5);
 const hip=[rootX,-foot.ground-len*g.pelvisHeightRatio-len*g.pelvisBobRatio*(.5-.5*Math.cos(4*Math.PI*t/g.cycleSeconds))];
 // Smooth upper envelope avoids a sharp pelvis pop when the reach constraint switches legs.
 const softMax=(a,b,k)=>Math.max(a,b)+Math.max(0,k-Math.abs(a-b))**2/(4*k);
 for(const f of [near,far]){const d=f.x-rootX,max=len-.8;assert(Math.abs(d)<max);hip[1]=softMax(hip[1],f.y-Math.sqrt(max*max-d*d),18);}
 const legs=[near,far].map(f=>solveProfileLeg(joints,hip,f));
 const arms=[near,far].map(f=>({shoulder:rad(g.armSwingDegrees)*Math.cos(2*Math.PI*f.phase),elbow:rad(-g.elbowFlexDegrees)*(1+.40*Math.cos(2*Math.PI*(f.phase-.12))),wrist:rad(g.wristSwingDegrees)*Math.sin(2*Math.PI*(f.phase-.10))}));
 const cyc=4*Math.PI*t/g.cycleSeconds,torso=rad(g.torsoLeanDegrees+g.torsoRockDegrees*Math.sin(cyc-.45));
 const head=-rad(g.torsoRockDegrees)*Math.sin(cyc-.45)+rad(g.headNodDegrees)*Math.sin(cyc-1.1);
 return {hip,feet:[near,far],legs,arms,stride,torso,head};
}
module.exports={validateGait,validateRig,extractFoot,feetAt,gaitPose,support,rx,ry,lengths,solveProfileLeg};
