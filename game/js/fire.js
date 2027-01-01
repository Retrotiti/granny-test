// Real fires: flames that move, embers, sparks. Drawn in front of the house, they add light and never hide it.
import * as T from './three.module.js';
const NOISE = /* glsl */`precision highp float; uniform float uTime;
float hs(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return vn(p)*.55+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.17; }
vec3 heat(float h){ vec3 c=mix(vec3(.55,.035,.004),vec3(1.,.26,.025),smoothstep(.04,.34,h)); c=mix(c,vec3(1.,.55,.13),smoothstep(.30,.62,h)); return mix(c,vec3(1.,.86,.50),smoothstep(.62,1.,h)); }`;
// a sheet of flames that always faces the player, standing upright
const FL_V = /* glsl */`uniform vec3 uBase; uniform vec3 uSize; out vec2 v; void main(){ v=vec2(position.x*2.,position.y); vec3 d=cameraPosition-uBase; d.y=0.; d=normalize(d+vec3(1e-4,0.,0.)); vec3 r=vec3(d.z,0.,-d.x); vec3 w=uBase+r*position.x*uSize.x+vec3(0.,position.y*uSize.y,0.)+d*uSize.z; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
const FL_F = NOISE + /* glsl */`uniform float uSeed, uPow, uTon; in vec2 v; layout(location=0) out vec4 o;
void main(){ float y=v.y, t=uTime*1.35+uSeed*13.; float x=v.x+(fb(vec2(v.x*1.1+uSeed*5.,y*1.5-t))-.5)*1.25*y+(fb(vec2(v.x*3.2+9.,y*3.4-t*2.1))-.5)*.55*smoothstep(0.,.45,y);
  float d=0.; for(int k=0;k<5;k++){ float f=float(k), c=(f-2.)*.34+.10*sin(t*.9+f*2.4), hh=(.42+.58*vn(vec2(t*.85+f*5.3,uSeed*9.+f)))*(1.-.16*abs(f-2.)); float q=y/hh; if(q<1.){ float w=.36*pow(1.-q,.75)*(.55+.9*sqrt(q)*(1.-.5*q)); float a=1.-abs(x-c*(1.-.55*q))/max(w,1e-3); d=max(d,smoothstep(0.,.9,a)*(1.-.45*q)); } }
  float holes=fb(vec2(x*2.6+uSeed*3.,y*2.3-t*1.7)); float h=d*(1.18-.5*y)-.62*max(0.,holes-.33)*(.35+y*1.5); h=clamp(h,0.,1.); float e=smoothstep(1.,.72,abs(v.x))*smoothstep(0.,.05,y)*smoothstep(1.,.8,y);
  o=vec4(heat(h*uTon)*pow(h,1.25)*e*uPow,1.); }`;
// bed of embers, seen from above
const EM_V = /* glsl */`out vec2 v; out vec2 q; void main(){ v=position.xy; vec4 w=modelMatrix*vec4(position,1.); q=w.xz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const EM_F = NOISE + /* glsl */`uniform vec2 uHalf; uniform float uPow, uRound; in vec2 v, q; layout(location=0) out vec4 o;
void main(){ vec2 p=v/uHalf; float ed=uRound>.5?length(p):max(abs(p.x),abs(p.y)); vec2 g=q*26.; vec2 i=floor(g); float a=9.,b=9.,id=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 c=i+vec2(x,y); vec2 r=c+.5+.42*(vec2(hs(c),hs(c+7.))*2.-1.)-g; float d=dot(r,r); if(d<a){ b=a; a=d; id=hs(c+3.); } else b=min(b,d); }
  float crack=1.-smoothstep(.0,.34,sqrt(b)-sqrt(a)); float pul=.45+.75*vn(vec2(id*40.,uTime*.55))*vn(q*7.+uTime*.12)*2.; float h=crack*.85*pul+.22*pul*id; h*=smoothstep(1.,.55,ed); o=vec4(mix(vec3(.010,.007,.006),heat(h*1.1)*h*uPow,smoothstep(.02,.2,h)),1.); }`;
// ring of small gas flames under the pot
const RG_V = /* glsl */`out vec2 v; out vec3 n, w; void main(){ v=uv; w=(modelMatrix*vec4(position,1.)).xyz; n=normal; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
const RG_F = NOISE + /* glsl */`uniform float uN, uPow, uSeed; in vec2 v; in vec3 n, w; layout(location=0) out vec4 o;
void main(){ float y=v.y, a=v.x*uN; float id=mod(floor(a),uN); float t=uTime*2.6+uSeed*5.; float s=(fract(a)-.5)*2.+(vn(vec2(id*3.7,t-y*2.2))-.5)*1.1*y; float hh=.42+.58*vn(vec2(id*5.1+uSeed*31.,t*.8)); float q=y/hh; float w_=.80*pow(max(0.,1.-q),.7)*(.45+1.1*sqrt(q)*(1.-.5*q)); float d=q<1.?smoothstep(0.,1.,1.-abs(s)/max(w_,1e-3)):0.; float f=.45+.55*abs(dot(normalize(n),normalize(cameraPosition-w)));
  vec3 blue=vec3(.05,.20,1.)*(1.-smoothstep(.0,.34,y))*.55*d; vec3 or=heat(clamp(d*(1.15-.55*q),0.,1.))*pow(d,1.2)*smoothstep(.10,.38,y); o=vec4((blue+or*uPow)*f,1.); }`;
const SP_V = /* glsl */`uniform float uTime; uniform vec3 uBase; uniform vec2 uWide; uniform float uPx; out float k; void main(){ float s=position.x, sp=.16+.22*fract(s*7.13); float l=fract(uTime*sp+s*3.77); float a=s*41.; vec3 p=uBase+vec3(cos(a)*uWide.x*.6*fract(s*5.3),l*uWide.y,sin(a)*uWide.x*.6*fract(s*9.1)); p.x+=.06*sin(l*9.+a)*l; p.z+=.05*cos(l*7.+a*2.)*l; k=smoothstep(0.,.08,l)*(1.-l)*step(.35,fract(s*17.7+floor(uTime*sp+s*3.77)*.37)); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); gl_PointSize=max(1.5,uPx*.0075/gl_Position.w); }`;
const SP_F = /* glsl */`precision highp float; in float k; layout(location=0) out vec4 o; void main(){ float d=length(gl_PointCoord-.5)*2.; o=vec4(vec3(1.,.42,.08)*6.*k*smoothstep(1.,.2,d),1.); }`;
const ADD = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor };
export class Fires {
  constructor(E) {
    this.E = E; this.list = []; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.quad = g;
  }
  mat(vs, fs, u, o) { return new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: { uTime: this.E.G.uTime, ...u }, ...o }); }
  put(m, zone, order) { m.frustumCulled = false; m.renderOrder = order; m.zone = zone; this.E.scene.add(m); this.list.push(m); return m; }
  // flames: [x, y, z, width, height, in front(+) or behind(-)]
  flames(zone, L, pow = 2.6) { L.forEach((f, i) => this.put(new T.Mesh(this.quad, this.mat(FL_V, FL_F, { uBase: { value: new T.Vector3(f[0], f[1], f[2]) }, uSize: { value: new T.Vector3(f[3], f[4], f[5] || 0) }, uSeed: { value: .37 * i + zone * .13 }, uPow: { value: pow * (f[6] || 1) }, uTon: { value: f[7] || 1 } }, { ...ADD, side: T.DoubleSide })), zone, 5 + i)); }
  embers(zone, x, y, z, hx, hz, round, pow = 3) { const m = this.put(new T.Mesh(round ? new T.CircleGeometry(hx, 28) : new T.PlaneGeometry(hx * 2, hz * 2), this.mat(EM_V, EM_F, { uHalf: { value: new T.Vector2(hx, hz) }, uPow: { value: pow }, uRound: { value: round ? 1 : 0 } }, { side: T.DoubleSide })), zone, 0); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); return m; }
  ring(zone, x, y, z, r0, r1, h, n, pow = 2.2) { [[1, 0], [.86, .5]].forEach(([k, s]) => { const m = this.put(new T.Mesh(new T.CylinderGeometry(r1 * k, r0 * k, h * (k < 1 ? .9 : 1), 48, 6, true), this.mat(RG_V, RG_F, { uN: { value: n }, uPow: { value: pow }, uSeed: { value: s } }, { ...ADD, side: T.DoubleSide })), zone, 5); m.position.set(x, y + h / 2, z); m.rotation.y = s * .4; }); }
  sparks(zone, x, y, z, w, h, n) { const g = new T.BufferGeometry(), p = new Float32Array(n * 3); for (let i = 0; i < n; i++) p[i * 3] = (i + .5) / n; g.setAttribute('position', new T.BufferAttribute(p, 3)); this.px = this.px || { value: 800 }; this.put(new T.Points(g, this.mat(SP_V, SP_F, { uBase: { value: new T.Vector3(x, y, z) }, uWide: { value: new T.Vector2(w, h) }, uPx: this.px }, ADD)), zone, 9); }
  show(vis) { if (this.px) this.px.value = this.E.H; for (const m of this.list) m.visible = vis.has(m.zone); }
}
// small halo and, now and then, a glint: what can be picked up is easy to notice
const GL_V = /* glsl */`uniform vec3 uP; uniform float uSz; out vec2 v; void main(){ v=position.xy*2.-vec2(0.,1.); vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); vec3 d=normalize(cameraPosition-uP); vec3 w=uP+d*.05+(r*position.x+u*(position.y-.5))*uSz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
const GL_F = /* glsl */`precision highp float; uniform float uTime, uPh, uK; in vec2 v; layout(location=0) out vec4 o; void main(){ float d=length(v); float b=.8+.2*sin(uTime*2.1+uPh); float halo=pow(max(0.,1.-d),2.2)*.13*b; float t=fract(uTime*.27+uPh); float f=smoothstep(0.,.05,t)*smoothstep(.17,.05,t); vec2 q=abs(v); float st=max(0.,1.-q.x*2.2)*exp(-q.y*42.)+max(0.,1.-q.y*2.2)*exp(-q.x*42.)+.7*exp(-d*d*260.); o=vec4(vec3(1.,.90,.66)*(halo+st*f*.75)*uK,1.); }`;
export function glint(E, size) { const quad = glint.q ??= (() => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; })(); const m = new T.Mesh(quad, new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: GL_V, fragmentShader: GL_F, uniforms: { uTime: E.G.uTime, uP: { value: new T.Vector3() }, uSz: { value: size }, uPh: { value: Math.random() * 9 }, uK: { value: 1 } }, ...ADD, side: T.DoubleSide })); m.frustumCulled = false; m.renderOrder = 8; E.scene.add(m); return m; }
