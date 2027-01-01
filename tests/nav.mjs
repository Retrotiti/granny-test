import fs from 'fs'; import {World} from '../game/js/world.js';
const plan=JSON.parse(fs.readFileSync(process.argv[2])); const w=new World(plan); const ok=[];
const A=[2.0,0,5.0]; let bad=0; const t=(n,x,y,z)=>{const p=w.path(...A,x,y,z); const e=p&&p[p.length-1]; const d=e?Math.hypot(e.x-x,e.z-z):99; if(!p||d>.9||Math.abs(e.y-y)>.6){bad++;console.log('BAD',n,x,y,z,p?d.toFixed(2)+' y'+e.y:'no path')}};
for(const p of plan.patrol)t('patrol',p[1],p[2],p[3]); for(const s of plan.spots)t('spot '+s[0]+' '+s[5],s[2],Math.round((s[3]+2.9)/2.95)*2.95-2.9>2?3:s[3]<-1?-2.9:s[3]>=3?3:0,s[4]); for(const h of plan.hides)t('hide '+h[0],...h[3]); for(const p of plan.spawns)t('spawn',p[1],p[2],p[3]);
t('front',2.35,0,8.5);t('gdoor',6.7,-2.9,8.5);t('chute G',5,3,.6);t('chute out',5,-2.9,1.2);
console.log('bad',bad); for(const l of [0,1,2]){console.log('level',l);for(let k=0;k<w.NZ;k+=1){let s='';for(let i=0;i<w.NX;i++)s+=w.free[l*w.NX*w.NZ+k*w.NX+i]?'.':'#';console.log(s)}}
const t0=performance.now();for(let i=0;i<100;i++)w.path(4,3,7,8.3,-2.9,2.6);console.log('ms per path',(performance.now()-t0)/100);
