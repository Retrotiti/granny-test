import { ROOT, WORK } from './paths.mjs';
import fs from 'fs'; import { World } from '../game/js/world.js'; const W=new World(JSON.parse(fs.readFileSync(ROOT+'game/data/world.json')).plan);
const near=(x,z,y,r)=>W.boxes.filter(b=>x+r>b.x0&&x-r<b.x1&&z+r>b.z0&&z-r<b.z1&&b.y1>y&&b.y0<y+1.6).map(b=>[b.x0,b.x1,b.y0,b.y1,b.z0,b.z1,b.prop||''].map(v=>typeof v==='number'?+v.toFixed(2):v).join(','));
console.log('s17',near(8.95,3.5,-2.9,.9).join('\n   ')); console.log('h6',near(6.35,2.15,0,1).join('\n   '));
for(let k=0;k<12;k++){const a=k/12*6.283,q={x:8.95+Math.cos(a)*.9,y:-2.9,z:3.5+Math.sin(a)*.9};W.collide(q,.23,1.6);console.log(q.x.toFixed(2),q.z.toFixed(2),Math.hypot(q.x-8.95,q.z-3.5).toFixed(2),W.los(q.x,-1.4,q.z,8.95,-1.87,3.5),W.los(q.x,-1.4,q.z,q.x+(8.95-q.x)*.9,-1.4-.47*.9,q.z+(3.5-q.z)*.9));}
