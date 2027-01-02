// Lighting shared by every surface: baked light per lamp + moving shadows + lantern + storm.
// Settings shared by every surface. They travel once per picture in a single block instead of being sent again for each object.
// [name, kind, count]: f = number, v3/v2/v4/i4 = vectors (count = list), v3f = vector followed by a number, m4 = matrix
export const NZ = 14, ND = 18;   // rooms; doors, the last one being the stairwell
export const ALLZ = Array.from({ length: NZ }, (_, i) => i);
export const BLOCK = [['uTime', 'f'], ['uRng', 'f'], ['uDecay', 'f'], ['uMist', 'f'], ['uLampC', 'v3', NZ], ['uLampP', 'v3', NZ], ['uSecC', 'v3', NZ], ['uSecP', 'v3', NZ], ['uSecG', 'v3', NZ], ['uAvg', 'v3', NZ], ['uSlotP', 'v3', 4], ['uLanF', 'v3', 6], ['uAvg2', 'v2', NZ], ['uSunC', 'v3f', 'uFlash'], ['uSunD', 'v3f'], ['uSkyC', 'v3f'], ['uLanC', 'v3f'], ['uLanP', 'v3f'], ['uAmb', 'v3f'], ['uTorC', 'v3f'], ['uTorP', 'v3f'], ['uTorD', 'v3f'], ['uSunMat', 'm4'], ['uTorMat', 'm4'], ['uDoor', 'v4', ND], ['uDoorB', 'v4', ND], ['uPortD', 'i4', NZ * 2], ['uPortZ', 'i4', NZ * 2], ['uSlot', 'i4', 0], ['uFace', 'i4', 0], ['uCamZ', 'i']];
const GLT = { f: 'float', v3: 'vec3', v2: 'vec2', v4: 'vec4', i4: 'ivec4', i: 'int', m4: 'mat4' };
const block = 'layout(std140) uniform GB {\n' + BLOCK.map(([n, k, c]) => k === 'v3f' ? ` vec3 ${n}; float ${c || n + '_'};` : ` ${GLT[k]} ${n}${typeof c === 'number' && c > 0 ? `[${c}]` : ''};`).join('\n') + '\n};\n';
export const HEAD = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DArray;
` + block + /* glsl */`uniform sampler2DArray uLanS, uCS; uniform sampler2D uSunM, uTorM;
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vnoise(p)*.5+vnoise(p*2.1+7.)*.27+vnoise(p*4.3+3.)*.15+vnoise(p*8.7)*.08; }
// shadow maps: six pictures per light, one for each direction
vec3 cubeF(vec3 d){ vec3 a=abs(d); if(a.x>=a.y&&a.x>=a.z) return vec3(vec2(d.x>0.?d.z:-d.z,d.y)/a.x,d.x>0.?0.:1.); if(a.y>=a.z) return vec3(vec2(d.y>0.?d.x:-d.x,d.z)/a.y,d.y>0.?2.:3.); return vec3(vec2(d.z>0.?-d.x:d.x,d.y)/a.z,d.z>0.?4.:5.); }
float arrSh(sampler2DArray m, float lay, vec3 d, vec3 c, float soft, float bias){ float l=length(d); if(l>12.) return 1.; float r=l/12.-bias, a=hash12(gl_FragCoord.xy)*6.283, s=0.; vec2 uv=c.xy*.5+.5; float q=soft/max(l,.05)*.5*(1.+.5*dot(c.xy,c.xy));
  for(int i=5;i>0;i-=2){ float t=a+float(i)*2.399; s+=step(r,texture(m,vec3(uv+vec2(cos(t),sin(t))*sqrt((float(i)+.5)/6.)*q,lay+c.z)).r); } if(s<.5||s>2.5) return s/3.;
  for(int i=4;i>=0;i-=2){ float t=a+float(i)*2.399; s+=step(r,texture(m,vec3(uv+vec2(cos(t),sin(t))*sqrt((float(i)+.5)/6.)*q,lay+c.z)).r); } return s/6.; }
float lanSh(vec3 P){ int f=int(cubeF(P-uLanP).z); vec3 d=P-uLanF[f]; return arrSh(uLanS,0.,d,cubeF(d),.045,.0035); }
float mapSh(sampler2D m, mat4 M, vec3 P, float bias){ vec4 q=M*vec4(P,1.); vec3 c=q.xyz/q.w*.5+.5; if(q.w<=0.||c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.) return 1.;
  float a=hash12(gl_FragCoord.xy)*6.283, s=0.; for(int i=0;i<6;i++){ float t=a+float(i)*2.399,k=sqrt((float(i)+.5)/6.)*.0022; s+=step(c.z-bias, texture(m,c.xy+vec2(cos(t),sin(t))*k).r); } return s/6.; }
float lampSh(int z, vec3 P){ int k=z==uSlot.x?0:z==uSlot.y?1:z==uSlot.z?2:z==uSlot.w?3:-1; if(k<0) return 1.; vec3 d=P-uSlotP[k], c=cubeF(d); if(((uFace[k]>>int(c.z))&1)==0) return 1.; return arrSh(uCS,float(k)*6.,d,c,.055,.004); }
struct Sf{ vec3 P,N,Ng,V,alb; float rough,metal,ao; };
vec3 F0(Sf s){ return mix(vec3(.04),s.alb,s.metal); }
vec3 spec(Sf s, vec3 L, float nl){ vec3 H=normalize(L+s.V); float nh=max(dot(s.N,H),0.),vh=max(dot(s.V,H),0.),nv=max(dot(s.N,s.V),.02); float a=s.rough*s.rough,a2=a*a; float d=nh*nh*(a2-1.)+1.; float D=a2/(3.1416*d*d); float k=a*.5; float G=.25/((nv*(1.-k)+k)*(nl*(1.-k)+k)); vec3 f=F0(s); f+=(1.-f)*pow(1.-vh,5.); return min(f*D*G*3.1416,vec3(2.6)); }
// light of a neighbour room through an open door (or the stairwell)
float portal(int d, vec3 P, vec3 L){ vec4 a=uDoor[d], b=uDoorB[d]; if(b.w<.01) return 0.; int ax=int(b.x+.5); float p0=ax==0?P.x:ax==1?P.y:P.z, l0=ax==0?L.x:ax==1?L.y:L.z; float t=(a.x-p0)/(l0-p0+1e-5); if(t<=0.||t>=1.) return 0.;
  vec3 h=mix(P,L,t); float u=ax==0?h.z:h.x, v=ax==1?h.z:h.y; float w=.015+.06*t/(1.-t+.05); return smoothstep(a.y-w,a.y+w,u)*smoothstep(a.z+w,a.z-w,u)*smoothstep(a.w+w,a.w-w,v)*smoothstep(b.y-w,b.y+w,v)*b.w; }
vec3 realtime(Sf s, int z){
  vec3 c=vec3(0.); vec3 dif=s.alb*(1.-s.metal);
  // lantern
  { vec3 L=uLanP-s.P; float d2=dot(L,L), d=sqrt(d2); L/=d; float w=clamp(1.-d2*d2/4000.,0.,1.); float nl=max(dot(s.N,L),0.); float at=w*w/(d2+.05+.55*exp(-d2*3.));
    if(uLanC.r>0.001&&d<8.){ float sh=nl>0.?lanSh(s.P+s.Ng*.02):0.; c+=uLanC*at*sh*(nl*dif+nl*spec(s,L,nl)); c+=uLanC*dif*.05*s.ao/(1.+d2); } }
  // doors
  for(int i=0;i<8;i++){ int di=uPortD[z*2+(i>>2)][i&3]; if(di<0) break; int n=uPortZ[z*2+(i>>2)][i&3]; vec3 lc=uLampC[n]; vec3 L=uLampP[n]-s.P; float d2=dot(L,L); vec3 l=L/sqrt(d2); float nl=dot(s.N,l); if(nl<=0.||dot(s.Ng,l)<=0.) continue; float v=portal(di,s.P,uLampP[n]); if(v>0.) c+=lc*v*lampSh(n,s.P+s.Ng*.02)/d2*nl*(dif+spec(s,l,nl)); }
  // torch
  if(uTorC.r>0.){ vec3 L=uTorP-s.P; float d2=dot(L,L); vec3 l=L/sqrt(d2); float nl=max(dot(s.N,l),0.); float a=dot(-l,uTorD); float cone=smoothstep(.86,.965,a)*(.55+.45*smoothstep(.975,.999,a))+.05*smoothstep(.6,.9,a); if(nl>0.&&cone>0.) c+=uTorC*cone/(d2+.25)*nl*(dif+spec(s,l,nl))*mapSh(uTorM,uTorMat,s.P+s.Ng*.015,.0006); }
  return c; }
// light scattered by the mist along the view ray
float inscat(vec3 O, vec3 D, float T, vec3 L, float r){ vec3 q=O-L; float b=dot(D,q), c=dot(q,q); float h=sqrt(max(c-b*b,0.)+r); return (atan((T+b)/h)-atan(b/h))/h; }
vec3 mist(vec3 col, vec3 P, int z){ vec3 D=P-cameraPosition; float T=length(D); D/=T; vec3 g=uLanC*inscat(cameraPosition,D,T,uLanP,.0025)*.016+uLampC[uCamZ]*inscat(cameraPosition,D,T,uLampP[uCamZ],.02)*.0055+uSecC[z]*inscat(cameraPosition,D,T,uSecG[z],.06)*.0035; if(z!=uCamZ) g+=uLampC[z]*inscat(cameraPosition,D,T,uLampP[z],.02)*.0055; float f=1.-exp(-T*.035*uMist); return mix(col,uAmb,f)+g*uMist; }
`;
const SURF = /* glsl */`
uniform sampler2D tD, tN, tR; uniform vec3 uTint; uniform float uRf, uMetal, uHasN, uHasR, uEmi, uWet;
in vec3 vP; centroid in vec3 vN; in vec2 vUv;
vec3 nmap(vec3 N, vec3 P, vec2 uv, vec3 t){ vec3 a=dFdx(P),b=dFdy(P); vec2 c=dFdx(uv),d=dFdy(uv); vec3 p=cross(b,N),q=cross(N,a); vec3 T=p*c.x+q*d.x, B=p*c.y+q*d.y; float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); return normalize(T*m*t.x+B*m*t.y+N*t.z); }
Sf surf(){ Sf s; s.P=vP; s.V=normalize(cameraPosition-vP); s.Ng=normalize(vN); if(dot(s.Ng,s.V)<0.&&!gl_FrontFacing) s.Ng=-s.Ng; vec4 d=texture(tD,vUv); s.alb=pow(d.rgb,vec3(2.2))*uTint; vec3 r=uHasR>.5?texture(tR,vUv).rgb:vec3(1.,.65,0.); s.ao=r.r; s.rough=clamp(r.g*uRf,.24,1.); s.metal=uMetal>=0.?uMetal:r.b; s.N=s.Ng;
  if(uHasN>.5){ vec3 t=texture(tN,vUv).xyz*2.-1.; t.xy*=1.15; s.N=nmap(s.Ng,vP,vUv,t); } return s; }
`;
export const STATIC_V = (lm) => /* glsl */`
in vec4 aL1, aL2; in vec2 aLm; out vec3 vP; centroid out vec3 vN; out vec2 vUv, vLm; centroid out vec3 vL1, vL2;
void main(){ vUv=uv; vP=(modelMatrix*vec4(position,1.)).xyz; vN=mat3(modelMatrix)*normal; ${lm ? 'vLm=aLm; vL1=vec3(0.); vL2=vec3(0.);' : 'vLm=vec2(0.); vL1=aL1.rgb; vL2=aL2.rgb;'} gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
export const STATIC_F = (lm) => HEAD + SURF + /* glsl */`
uniform sampler2D tL1, tL2; uniform int uZone; uniform float uHi; in vec2 vLm; centroid in vec3 vL1, vL2; layout(location=0) out vec4 o;
void main(){ Sf s=surf();
  ${lm ? 'vec3 a=texture(tL1,vLm).rgb, b=texture(tL2,vLm).rgb;' : 'vec3 a=clamp(vL1,0.,1.)*step(max(vL1.r,max(vL1.g,vL1.b)),1.01),b=clamp(vL2,0.,1.)*step(max(vL2.r,max(vL2.g,vL2.b)),1.01); /* on very thin triangles the value can run far outside: shade there, not a white spot */'} a*=a*uRng; b.xy*=b.xy*uRng;
  // the house rots a little more each day
  if(uDecay>0.){ vec2 q=abs(s.Ng.y)>.5?s.P.xz:vec2(s.P.x+s.P.z,s.P.y*.55); float n=fbm(q*1.3+float(uZone)*3.1), m=fbm(q*5.+9.); float k=smoothstep(.62-.42*uDecay,.80-.28*uDecay,n+.22*m); s.alb*=mix(vec3(1.),vec3(.20,.15,.13),k*.85); s.rough=mix(s.rough,.35,k*.5); }
  // soot inside the hearth and above it
  if(uZone==4&&s.P.z<6.7){ float n=vnoise(s.P.xy*9.); vec2 h=vec2(abs(s.P.x-6.2),s.P.y); float in_=step(s.P.z,6.255)*step(h.x,.474)*step(h.y,.79), up=smoothstep(.42,.0,h.x+.25*n)*smoothstep(1.25,.80,h.y+.15*n)*step(.78,h.y); s.alb*=mix(1.,.16+.14*n,max(in_,up*.8)); }
  float ao=s.ao*mix(.35,1.,b.z); a.b=a.b/(1.+.55*a.b); vec3 dif=s.alb*(1.-s.metal)+s.alb*s.metal*.25; vec3 c=vec3(0.);
  { vec3 L=uLampP[uZone]-s.P; L=normalize(L); float ng=max(dot(s.Ng,L),0.), nl=max(dot(s.N,L),0.); float sh=lampSh(uZone,s.P+s.Ng*.02); float r=a.r*sh; c+=uLampC[uZone]*r*clamp(nl/max(ng,.2),0.,1.8)*dif; c+=uLampC[uZone]*r/max(ng,.2)*nl*spec(s,L,nl); c+=uLampC[uZone]*1.15*pow(a.g,.82)*(dif*s.ao+F0(s)*.35*(1.-s.rough)); }
  { vec3 L=normalize(uSecP[uZone]-s.P); float ng=max(dot(s.Ng,L),0.), nl=max(dot(s.N,L),0.); c+=uSecC[uZone]*a.b*(dif*mix(1.,clamp(nl/max(ng,.25),0.,1.6),.6)+nl*spec(s,L,nl)*.5); }
  if(uSunC.b>.001){ float nl=max(dot(s.N,uSunD),0.),ng=max(dot(s.Ng,uSunD),0.); c+=uSunC*b.x*mapSh(uSunM,uSunMat,s.P,.002)*(dif*mix(1.,nl/max(ng,.25),.6)); }
  c+=uSkyC*b.y*(dif+F0(s)*.3); c+=uAmb*dif*ao;
  c+=realtime(s,uZone)*mix(.6,1.,b.z);
  c+=s.alb*uEmi; if(uHi>0.) c+=uHi*(.020+.05*pow(1.-max(dot(s.N,s.V),0.),2.)+.25*dif)*(.85+.15*sin(uTime*4.))*vec3(1.,.93,.78); o=vec4(mist(c,s.P,uZone),1.); }`;
export const DYN_V = /* glsl */`
out vec3 vP; centroid out vec3 vN; out vec2 vUv;
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`;
// what throws a shadow: things, and Mamie (the only one with bones, whose shape depends on how dead she is)
export const SHADOW_V = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
#ifdef USE_SKINNING
in vec3 aPB; uniform float uDead;
#endif
out vec3 vP;
void main(){ vec3 transformed=position;
#ifdef USE_SKINNING
 transformed+=aPB*uDead;
#endif
#include <skinbase_vertex>
#include <skinning_vertex>
 vec4 w=modelMatrix*vec4(transformed,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const DYN_F = (k, S = SURF) => HEAD + S + /* glsl */`
uniform int uZoneD; uniform vec4 uWall; uniform ivec2 uSide; uniform float uSkin, uHi, uGl; layout(location=0) out vec4 o;
void main(){ Sf s=surf(); int z=uZoneD;
  if(uWall.x>=0.){ float p=(uWall.x<.5?s.P.x-uWall.y:s.P.z-uWall.y)+(uWall.x<.5?s.Ng.x:s.Ng.z)*.12; z=p>0.?uSide.y:uSide.x; }
  vec3 dif=s.alb*(1.-s.metal)+s.alb*s.metal*.25, c=vec3(0.); vec3 av=uAvg[z]; float up=.72+.28*s.Ng.y;
  { vec3 L=uLampP[z]-s.P; float d2=dot(L,L); L/=sqrt(d2); float nl=dot(s.N,L), ww=uSkin*.28; float q=max((nl+ww)/(1.+ww),0.); float sh=uSkin>.5?1.:lampSh(z,s.P+s.Ng*.045); c+=uLampC[z]/d2*sh*(mix(vec3(q),vec3(q,pow(q,1.25),pow(q,1.4)),uSkin)*dif+max(nl,0.)*spec(s,L,max(nl,0.))); c+=uLampC[z]*1.15*pow(av.r,.82)*dif*up*s.ao; }
  { vec3 L=uSecP[z]-s.P; float d2=dot(L,L)+.1; L/=sqrt(d2); float nl=max(dot(s.N,L),0.); c+=uSecC[z]*(min(1./d2,1.5)*nl*.55*(dif+spec(s,L,nl))+av.g*dif); }
  c+=uSunC*(uAvg2[z].x*3.*max(dot(s.N,uSunD),0.)+uAvg2[z].x)*dif+uSkyC*uAvg2[z].y*dif*up; c+=uAmb*dif*up*s.ao;
  c+=realtime(s,z);
  float rim=pow(1.-max(dot(s.N,s.V),0.),3.); c+=uSkin*rim*(uLampC[z]*av.r*.5+uSkyC*uAvg2[z].y)*.35;
  c+=s.alb*uEmi; c+=uHi*(.35+.25*sin(uTime*4.))*(.08+rim)*vec3(1.,.95,.82)+uGl*(.055+.30*rim+.40*dif)*(.85+.15*sin(uTime*2.1))*vec3(1.,.92,.72); 
  ${k === 'eye' ? 'c+=vec3(.9,.95,.85)*(.05+.5*pow(max(dot(s.N,s.V),0.),6.))*(.12+uLanC.r*.1)*s.alb;' : ''}
  ${k === 'lens' ? 'vec3 l1=normalize(uLanP-s.P), l2=normalize(uLampP[z]-s.P), r=reflect(-s.V,s.N); float e=pow(1.-max(dot(s.N,s.V),0.),3.); vec3 g=uLanC*(pow(max(dot(r,l1),0.),90.)*1.6+pow(max(dot(r,l1),0.),8.)*.05)+uLampC[z]*.25*pow(max(dot(r,l2),0.),60.); g+=uLampC[z]*av.r*e*1.2; float al=clamp(gA*.8+.05+e*.35+max(g.r,max(g.g,g.b))*.8,0.,1.); o=vec4(mist(c*gA+g,s.P,z)/max(al,.05),al); return;' : ''}
  o=vec4(mist(c,s.P,z),1.); }`;
// Mamie has two bodies in one: a kind grandmother (tD, tN) and what she really is (tB, tNB). uDead goes from one to the other,
// and the skin does not fade: it rots by patches (gK) that grow until they cover everything
const SURF_M = (k) => SURF.replace('Sf surf(){', `uniform sampler2D tB, tNB; uniform float uDead, uCut, uGrow; float gA, gK, gW;
Sf surf(){ float n_=vnoise(vUv*uGrow)*.55+vnoise(vUv*uGrow*2.7+4.)*.3+vnoise(vUv*uGrow*7.)*.15; gK=smoothstep(-.10,.10,uDead*1.3-.15-n_);`).replace('vec4 d=texture(tD,vUv);', `vec4 d=texture(tD,vUv), d2=texture(tB,vUv); ${k === 'skin' ? 'd.a=1.;' : ''} d=mix(d,d2,gK); gA=d.a; ${k === 'hair' ? 'if(gA<uCut*(.65+.6*hash12(gl_FragCoord.xy))) discard;' : k === 'skin' || k === 'cut' ? 'if(gA<uCut) discard;' : ''}`).replace('vec3 t=texture(tN,vUv).xyz*2.-1.;', `vec4 t4=texture(tNB,vUv); gW=${k === 'skin' ? 't4.a*gK' : '0.'}; vec3 t=mix(texture(tN,vUv).xyz,t4.xyz,gK)*2.-1.; s.rough=mix(s.rough,.26,gW);`);
export const MAMIE_V = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
in vec3 aPB; in vec4 aNB; uniform float uDead, uJaw;
#ifdef USE_JAW
in vec3 aD1;
#endif
out vec3 vP; centroid out vec3 vN; out vec2 vUv;
void main(){ vUv=uv; float k=uDead; vec3 objectNormal=mix(normal,aNB.xyz,k); vec3 transformed=position+aPB*k;
#ifdef USE_JAW
 transformed+=aD1*uJaw;
#endif
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <skinning_vertex>
 vec4 w=modelMatrix*vec4(transformed,1.); vP=w.xyz; vN=normalize(mat3(modelMatrix)*objectNormal); gl_Position=projectionMatrix*viewMatrix*w; }`;
export const MAMIE_F = (k) => DYN_F(k, SURF_M(k));
export const GLOW_F = HEAD + /* glsl */`
uniform int uZoneD, uKind; uniform vec3 uCol; uniform float uGlow; in vec3 vP; centroid in vec3 vN; in vec2 vUv; layout(location=0) out vec4 o;
void main(){ vec3 N=normalize(vN), V=normalize(cameraPosition-vP); float f=abs(dot(N,V)); vec3 c=uCol; if(uKind==1) c=uLampC[uZoneD]*(.35+.55*f)*uGlow+vec3(.012,.011,.009); if(uKind==2){ c=uCol*(.5+.9*f)*(1.+.25*sin(uTime*13.+vP.x*9.)*sin(uTime*7.3)); } o=vec4(c,1.); }`;
export const GLASS_F = HEAD + /* glsl */`
uniform int uZoneD; in vec3 vP; centroid in vec3 vN; in vec2 vUv; layout(location=0) out vec4 o;
void main(){ vec3 N=normalize(vN), V=normalize(cameraPosition-vP); if(dot(N,V)<0.) N=-N; float fr=.04+.9*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); vec3 L=normalize(uLampP[uZoneD]-vP); float h=pow(max(dot(R,L),0.),260.); vec3 L2=normalize(uLanP-vP); float h2=pow(max(dot(R,L2),0.),200.); o=vec4(uLampC[uZoneD]*(h*3.+fr*.05)+uLanC*h2*3.,fr*.35+.05); }`;
// window panes: rain running down, storm behind
export const PANE_V = /* glsl */`out vec3 vP; out vec2 vUv; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const PANE_F = HEAD + /* glsl */`
in vec3 vP; in vec2 vUv; uniform int uZoneD; layout(location=0) out vec4 o;
float drops(vec2 p, float t, out vec2 n){ float s=0.; n=vec2(0.); for(int k=0;k<2;k++){ vec2 g=p*vec2(9.+float(k)*7.,2.2+float(k)*1.3); float id=floor(g.x); float sp=.25+.5*hash12(vec2(id,float(k))); g.y+=t*sp+hash12(vec2(id,5.))*9.; vec2 c=vec2(id,floor(g.y)); vec2 f=fract(g)-.5; f.x+=(hash12(c)-.5)*.6+.08*sin(g.y*6.+id); float d=length(f*vec2(1.,.30)); float a=smoothstep(.16,.05,d)*step(.35,hash12(c+3.)); float tr=smoothstep(.07,.0,abs(f.x))*smoothstep(-.1,.5,f.y)*.35; s+=a+tr; n+=f*a*2.; } return s; }
vec3 outside(vec3 D){ float h=D.y; float a=atan(D.x,D.z); float cl=fbm(vec2(a*3.+uTime*.02,h*6.)); vec3 c=mix(vec3(.010,.014,.024),vec3(.020,.028,.046),cl)*1.6; float fl=uFlash; c+=fl*vec3(.55,.65,.95)*(.25+1.6*cl*cl)*(.35+.65*max(0.,1.-abs(a-.67)*.7)); 
  float tr=.02+.16*fbm(vec2(a*5.,1.))+.13*pow(vnoise(vec2(a*16.,3.)),2.)+.05*vnoise(vec2(a*60.,h*40.)); float bra=smoothstep(.06,.0,abs(fract(a*6.+.35*sin(h*9.+a*20.))-.5)-.02*(1.-h*2.))*step(h,.42); float m=max(smoothstep(tr+.012,tr-.012,h),bra*.9); return mix(c,vec3(.003,.004,.006)*(1.+fl*3.),m); }
void main(){ vec2 n; vec2 q=vec2(abs(uSunD.x)>2.?vP.x:vP.x+vP.z,vP.y); float d=drops(q,uTime,n); vec3 D=normalize(vP-cameraPosition); D.xy+=n*.12; vec3 c=outside(normalize(D)); c+=d*(vec3(.012,.016,.024)+uFlash*vec3(.25,.3,.4)); float fr=.04+.5*pow(1.-abs(dot(normalize(D),vec3(0,0,1))),5.); c+=uLampC[uZoneD]*.006+uLanC*.01*inscat(cameraPosition,normalize(vP-cameraPosition),length(vP-cameraPosition),uLanP,.0025)*.2; o=vec4(c,1.); }`;
// depth writers
export const DIST_F = /* glsl */`precision highp float; uniform vec3 uO; in vec3 vP; layout(location=0) out vec4 o; void main(){ o=vec4(length(vP-uO)/12.,0.,0.,1.); }`;
export const DEPTH_F = /* glsl */`precision highp float; in vec3 vP; layout(location=0) out vec4 o; void main(){ o=vec4(gl_FragCoord.z,0.,0.,1.); }`;
export const FS_V = /* glsl */`out vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
export const DOWN_F = /* glsl */`precision highp float; uniform sampler2D t; uniform vec2 px; uniform float th; in vec2 vUv; layout(location=0) out vec4 o;
void main(){ vec3 c=vec3(0.); for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){ vec3 a=texture(t,vUv+vec2(x,y)*px).rgb; a=min(a,vec3(12.)); c+=a*(x==0&&y==0?.25:(x==0||y==0)?.125:.0625); } if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=max(l-th,0.)/max(l,1e-4); } o=vec4(c,1.); }`;
export const UP_F = /* glsl */`precision highp float; uniform sampler2D t, t2; uniform vec2 px; in vec2 vUv; layout(location=0) out vec4 o; void main(){ vec3 c=vec3(0.); for(int i=0;i<8;i++){ float a=float(i)*.785; c+=texture(t,vUv+vec2(cos(a),sin(a))*px*1.6).rgb; } o=vec4(c/8.*.85+texture(t2,vUv).rgb,1.); }`;
export const FINAL_F = /* glsl */`precision highp float; uniform sampler2D t, tb; uniform float uTime, uExp, uFear, uGrain, uBlack, uBlur, uRed, uHide; uniform vec3 uHideK; uniform vec2 uRes; in vec2 vUv; layout(location=0) out vec4 o;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 aces(vec3 x){ const mat3 a=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); vec3 v=a*x; v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081); return clamp(b*v,0.,1.); }
void main(){ vec2 c=vUv-.5; float r2=dot(c,c); float ca=.0035*uFear*r2*4.; vec3 k=vec3(texture(t,vUv-c*ca).r,texture(t,vUv).g,texture(t,vUv+c*ca).b); if(uBlur>.01){ vec3 s=vec3(0.); for(int i=0;i<12;i++){ float a=float(i)*2.4,q=sqrt(float(i)/12.)*uBlur*.03; s+=texture(t,vUv+vec2(cos(a),sin(a)*1.8)*q).rgb; } k=mix(k,s/12.,min(1.,uBlur*2.)); }
  k+=texture(tb,vUv).rgb*.10; k*=uExp; k=aces(k); k=pow(k,vec3(1./2.2)); float lum=dot(k,vec3(.3,.59,.11)); k=mix(vec3(lum),k,1.-.22*uFear); k*=mix(vec3(1.),vec3(1.06,.94,.92),uFear*.7); 
  float vg=smoothstep(.92,.18,length(c*vec2(1.12,1.))*(1.02+.35*uFear)); k*=mix(.74-.24*uFear,1.,vg); 
  // what is in front of the eyes in a hiding place. uHideK: kind, how far the head is turned, width of the picture
  if(uHide>0.){ float a; vec3 m=vec3(.030,.021,.015), lb=min(texture(tb,vUv).rgb,vec3(.22)); vec2 p=vec2(c.x*uHideK.z,c.y); float n=h(floor(vec2(p.x*90.,p.y*7.+h(vec2(floor(p.x*90.),3.))*5.)));
    if(uHideK.x<.5) a=smoothstep(.0,.07,vUv.y)*smoothstep(1.,.93,vUv.y);
    else if(uHideK.x<1.5){ float x=p.x+uHideK.y*.10+p.y*.025, w=mix(1.6,.56,uHide), e=abs(x)-w; a=smoothstep(.016,-.010,e); m*=.55+.7*n; m+=lb*vec3(.34,.21,.13)*(.7+.5*n)*smoothstep(.085,.0,e)+lb*vec3(.08,.05,.035)*smoothstep(.45,.0,e); }
    else if(uHideK.x<2.5){ float y=p.y-.02+p.x*.02, w=mix(.8,.27,uHide)+.006*sin(p.x*7.)+.004*sin(p.x*19.+2.); a=smoothstep(.04,-.012,abs(y)-w)*smoothstep(1.16,.85,abs(p.x)); m*=.55+.7*h(floor(vec2(p.y*90.,p.x*5.))); m+=lb*vec3(.10,.07,.05)*smoothstep(.12,.0,abs(y)-w); }
    else if(uHideK.x>3.5){ float e=p.y-mix(.8,.335,uHide)-p.x*.03*cos(uHideK.y); a=smoothstep(.020,-.010,e)*smoothstep(.0,.07,vUv.y); m*=.6+.6*h(floor(vec2(p.y*70.,p.x*4.))); m+=lb*vec3(.20,.13,.09)*smoothstep(.05,.0,e)*step(0.,p.y); }
    else { float t_=atan(p.y,p.x), r=length(p*vec2(.56,1.)), w=mix(1.2,.40,uHide)+.020*sin(t_*3.+.7)+.013*sin(t_*7.+2.)+.006*sin(t_*17.); a=smoothstep(.030,-.010,r-w); m=vec3(.050,.048,.042)*(.6+.35*sin(t_*23.+r*9.)*smoothstep(.0,.2,r-w)+.3*n); m+=lb*.08*smoothstep(.10,.0,r-w); }
    k=mix(m*smoothstep(0.,1.,uHide),k,a); }
  float g=h(floor(vUv*uRes*.75)+fract(uTime*7.13)*431.)-.5; k+=g*uGrain*(1.15-lum)*.9; k=mix(k,vec3(.32,.0,.0)*(.3+lum),uRed*smoothstep(.1,.6,length(c))); k*=1.-uBlack; o=vec4(k,1.); }`;
export const TV_F = HEAD + /* glsl */`
in vec3 vP; centroid in vec3 vN; in vec2 vUv; uniform float uOn; layout(location=0) out vec4 o;
void main(){ vec3 N=normalize(vN), V=normalize(cameraPosition-vP), R=reflect(-V,N); float fr=.045+.9*pow(1.-max(dot(N,V),0.),5.); vec3 L=normalize(uLampP[4]-vP), L2=normalize(uLanP-vP), L3=normalize(vec3(6.85,1.6,11.95)-vP); vec3 c=uLampC[4]*(pow(max(dot(R,L),0.),90.)*.9+pow(max(dot(R,L),0.),9.)*.05+.012)*fr+uLanC*pow(max(dot(R,L2),0.),120.)*fr*2.; c+=uSkyC*smoothstep(.955,.985,dot(R,L3))*fr*1.4;
  vec2 v=vUv; if(uOn>0.){ float n=hash12(floor(v*vec2(190.,140.))+floor(uTime*24.)*vec2(3.1,7.7)); float b=.6+.4*sin(v.y*9.-uTime*7.); vec2 k=v-.5; k.x*=1.25; float f=smoothstep(.20,.17,length(k*vec2(1.25,1.)))*smoothstep(.5,.9,sin(uTime*.9)); f*=1.-smoothstep(.035,.02,length(k-vec2(-.065,.03)))-smoothstep(.035,.02,length(k-vec2(.065,.03)))-smoothstep(.03,.015,abs(k.y+.08+k.x*k.x*3.))*step(abs(k.x),.08); float e=smoothstep(0.,.10,v.x)*smoothstep(1.,.90,v.x)*smoothstep(0.,.10,v.y)*smoothstep(1.,.90,v.y); c+=vec3(.5,.7,1.)*(n*b*.9+f*.8)*uOn*1.7*e*(.9+.1*sin(v.y*700.)); } o=vec4(c,1.); }`;
