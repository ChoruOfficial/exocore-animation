'use strict';
const assert=require('node:assert/strict');
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const easing={linear:x=>x,smooth:x=>x*x*(3-2*x),in:x=>x*x,out:x=>1-(1-x)*(1-x)};
function sampleTrack(keys,t){assert(Array.isArray(keys)&&keys.length>0&&Number.isFinite(t));for(let i=0;i<keys.length;i++){const k=keys[i];assert(k&&Number.isFinite(k.t)&&Number.isFinite(k.value)&&(!i||k.t>keys[i-1].t));assert(!k.ease||Object.hasOwn(easing,k.ease));}if(t<=keys[0].t)return keys[0].value;if(t>=keys.at(-1).t)return keys.at(-1).value;let i=1;while(keys[i].t<t)i++;const a=keys[i-1],b=keys[i],u=clamp((t-a.t)/(b.t-a.t));return a.value+(b.value-a.value)*easing[b.ease||'linear'](u);}
function gait(t,fps=1.35,phase=0){assert(Number.isFinite(t)&&Number.isFinite(fps)&&fps>0&&Number.isFinite(phase));const a=(t*fps+phase)*Math.PI*2;return {left:Math.sin(a),right:Math.sin(a+Math.PI),leftLift:Math.max(0,Math.sin(a+Math.PI/2)),rightLift:Math.max(0,Math.sin(a+Math.PI*1.5)),bob:Math.cos(a*2)*2.8};}
module.exports={sampleTrack,gait,easing};
