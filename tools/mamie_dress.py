"""Paints her clothes, hands, lace: clean, then after all those years."""
from mamie_mat import *
import pickle
from mamie_cloth import parts as PT,raster,tri,W,fbm,hu0,hu1
import sys
PT={s['name']:s for s in PT}; G=lambda x,s:np.exp(-(x/s)**2)
def fillm(im,m): ix=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); return im[ix[0],ix[1]]
def pmap(s,n,uv=None): im,m=raster(np.asarray(s['uv'] if uv is None else uv),s['idx'],np.c_[s['pos'],s['nor']],s['idx'],n); return fillm(im,m),m
def tex(n,f): return np.asarray(Image.open(W+'textures/'+f).convert('RGB').resize((n,n),Image.LANCZOS)).astype(np.float32)/255
def nmap(h,k): gy,gx=np.gradient(h); q=np.dstack([-gx*k,gy*k,np.ones_like(h)]); return q/np.linalg.norm(q,axis=2,keepdims=True)*.5+.5
def mul(A,c,m): m=np.clip(m,0,1)[...,None]; return A*(1-m+np.array(c)*m)
def filth(A,p,seed,low=-7.2,amt=1.): # mud from below, damp, old blood at the front
    n1=fbm(p[...,:3],1.3,5,seed); n2=fbm(p[...,:3],6,4,seed+1); A=A*(.62+.5*n2[...,None]); A=mul(A,[.42,.36,.28],SS(.42,.62,n1)*.85*amt); A=mul(A,[.20,.16,.12],SS(low+3.0,low+.2,p[...,1]+1.8*(n1-.5))*.9*amt); return A,n1,n2
# cardigan: dusty mauve wool, buttons down the front, cream blouse in the opening
n=1024; p,m=pmap(PT['cardigan'],n); l=tex(n,'toigo_fisherman_sweater.jpg').mean(2); l=l/l.mean(); X,Y,Z=p[...,0],p[...,1],p[...,2]; fb=fbm(p[...,:3],7,4,3)
a=np.ones((n,n,3))*[.50,.335,.40]; a*=(l**1.5)[...,None]*(.9+.2*fb[...,None]); op=SS(.03,.0,np.abs(X)-(.05+.26*SS(2.6,4.5,Y)))*(Z>.4); a=over(a,[.84,.79,.70],op); a=mul(a,[.6,.55,.6],G(np.abs(X)-(.07+.26*SS(2.6,4.5,Y)),.018)*(Z>.4)*.8); cuff=SS(3.75,3.80,np.abs(X)); a=mul(a,[.80,.74,.80],cuff); save(a,'m_cardigan_a.png')
b,n1,n2=filth(a*np.array([.50,.56,.50]),p,40,low=-2.5); b=over(b,[.115,.018,.014],SS(.56,.66,n1*.6+.4*n2+.16*G(X,.8)*(Z>.3)*SS(1,4,Y))*.9); b=mul(b,[.45,.35,.3],SS(.60,.64,fbm(p[...,:3],3,4,46))*.8); save(b,'m_cardigan_b.png'); save(nmap(ndi.gaussian_filter(l,.8),5),'m_cardigan_n.png')
# skirt: plum, tiny pale sprigs
n=1024; p,m=pmap(PT['skirt'],n); r=np.random.default_rng(3); PP=p[...,:3]; from scipy.spatial import cKDTree
V_=PT['skirt']['pos']; c=V_[r.integers(0,len(V_),2600)]+r.normal(0,.10,(2600,3)); d,i=cKDTree(c).query(PP.reshape(-1,3),workers=4); d=d.reshape(n,n); fb=fbm(PP,5,4,4); a=np.ones((n,n,3))*[.215,.125,.185]; a*=(.72+.55*fb[...,None]); a=over(a,[.70,.56,.56],SS(.030,.020,d)); a=over(a,[.36,.40,.28],SS(.050,.040,np.hypot(d-.045,0)+.03)*.0); sh=ndi.gaussian_filter(tex(n,'toigo_long_full_skirt.jpg').mean(2),2); save(a,'m_skirt_a.png')
b,n1,n2=filth(a*np.array([.75,.72,.60]),p,50); al=1-SS(.50,.53,fbm(PP,2.6,4,55)+.10*(fbm(PP,14,3,56)-.5)+.34*SS(-5.9,-7.2,PP[...,1])-.14); save(np.dstack([b,al]),'m_skirt_b.png')
t=tex(256,'toigo_mj_cloth_shoes.jpg').mean(2,keepdims=True); save(t*np.array([.30,.20,.17])*1.6,'m_shoes_a.png'); save(t*np.array([.16,.13,.10])*1.3,'m_shoes_b.png'); save(np.ones((8,8,3))*[.48,.36,.29],'m_legs_a.png'); save(np.ones((8,8,3))*[.20,.17,.15],'m_legs_b.png')
# apron: cream cotton, little roses, lace at the edges, a pocket
n=1536; yy,xx=np.mgrid[0:n,0:n]/n; v=1-yy; u=xx; wv=.5+.5*np.sin(xx*n*1.6)*np.sin(yy*n*1.6); fb=nz(n,n,8,8,5,8); base=np.ones((n,n,3))*[.86,.81,.71]*(.93+.10*fb[...,None])*(.965+.05*wv[...,None]); pr=np.zeros((n,n,4),np.float32); r=np.random.default_rng(6)
def stamp(im,cx,cy,sc,ro,cols):
    R_=int(sc*1.6)+2; x0,y0=int(cx)-R_,int(cy)-R_; 
    if x0<0 or y0<0 or x0+2*R_>=n or y0+2*R_>=n: return
    Yy,Xx=np.mgrid[-R_:R_,-R_:R_]/sc; a_=np.arctan2(Yy,Xx)+ro; q=np.hypot(Xx,Yy); pet=SS(.03,-.03,q-.50*(.80+.20*np.cos(a_*5))); sw=.5+.5*np.sin(q*15-a_*2); c=np.array(cols[0])*(1-sw[...,None]*.55)+np.array(cols[1])*sw[...,None]*.55
    leaf=np.zeros_like(q)
    for k in(0,2.3,4.1): xr=Xx*np.cos(k+ro)+Yy*np.sin(k+ro)-.78; yr=-Xx*np.sin(k+ro)+Yy*np.cos(k+ro); leaf=np.maximum(leaf,SS(.10,-.06,np.hypot(xr/2.1,yr)-.15))
    s=im[y0:y0+2*R_,x0:x0+2*R_]; c2=np.where((pet>.01)[...,None],c,np.array(cols[2])); al=np.maximum(pet,leaf); s[...,:3]=s[...,:3]*(1-al[...,None])+c2*al[...,None]; s[...,3]=np.maximum(s[...,3],al)
g_=46
for i in range(0,n//g_+1):
    for j in range(0,n//g_+1): stamp(pr,(i+.5*(j%2)+.5)*g_+r.normal(0,3),(j+.5)*g_+r.normal(0,3),(9.5 if (i+j)%2 else 6.5)+r.normal(0,.8),r.random()*6,([.70,.27,.30],[.88,.55,.53],[.37,.46,.31]) if (i+j)%3 else ([.45,.50,.68],[.70,.73,.84],[.37,.46,.31]))
a=base*(1-pr[...,3:]*.9)+pr[...,:3]*pr[...,3:]*.9; al=np.ones((n,n),np.float32)
def lace(t,s_,k): # t: 0 at the free edge .. 1, s_: along it -> (opacity, shade)
    th=np.pi*k*s_; sc=np.abs(np.sin(th)); e=.10+.26*sc**.7; hx=((s_*k*2)%1)-.5; ho=np.hypot(hx*1.0,(t-.46-.05*sc)*2.0); ho2=np.hypot((((s_*k*4)%1)-.5)*.6,(t-.80)*2.0); return ((t>.30-e*.8)&(ho>.17)&(ho2>.13)).astype(np.float32)
# edges of the big panel (u 0-.70, v 0-.70), of the bib (u 0-.46, v .70-1)
P1=(u<.70)&(v<.70); e=np.minimum.reduce([u/.70*.95*1.9,(1-u/.70)*.95*1.9,v/.70*5.0/1]); s_=np.where(v/.70*5.0<np.minimum(u/.70,1-u/.70)*1.8,u/.70*2.4,v/.70*5.4); t=e/.30; L1=P1&(t<1); al=np.where(L1,lace(t,s_,9),al); a=np.where((L1)[...,None],np.array([.90,.87,.80])*(.90+.12*fb[...,None]),a); a=mul(a,[.72,.66,.58],G(t-1.02,.05)*P1)
P2=(u<.46)&(v>=.70)&(v<.995); t=np.minimum.reduce([u/.46*6,(1-u/.46)*6,(1-(v-.70)/.30)*9]); a=np.where((P2&(t<1))[...,None],np.array([.90,.87,.80]),a); a=mul(a,[.72,.66,.58],G(t-1.05,.10)*P2); PW=(v>.94)&(u<.72)&False
P3=u>=.735; q=(u-.74)/.24; a=np.where(P3[...,None],np.array([.90,.86,.78])*(.92+.1*fb[...,None]),a); al=np.where(P3&(q>.60),lace(np.clip((1-q)/.40*1.0,0,2),v*4.2,9),al); a=mul(a,[.70,.64,.56],G(q-.40,.02)*P3)
for cx in(.185,.515): # pockets
    d=np.maximum(np.abs(u-cx)-.075,np.abs(v-.475)-.07+.03*(np.abs(u-cx)/.075)**3*(v<.47)); a=mul(a,[.66,.60,.52],G(d,.0035)*P1); a=mul(a,[.84,.80,.74],SS(.02,.0,d)*(d>0)*P1*.6); a=np.where(((np.abs(v-.535)<.012)&(d<0)&P1)[...,None],np.array([.90,.87,.80]),a)
save(np.dstack([a,al]),'m_apron_a.png')
n1=nz(n,n,5,5,6,61); n2=nz(n,n,26,26,4,62); b=a*np.array([.60,.56,.44])*(.55+.75*n2[...,None]); b=mul(b,[.50,.42,.30],SS(.42,.60,n1)*.9); b=mul(b,[.26,.20,.14],SS(.30,.0,v+.25*(n1-.5))*P1)
# wiped hands and a great old stain from the bib down
ce=[(.23,.93,.13,.10),(.30,.78,.10,.09),(.36,.60,.17,.13),(.27,.45,.10,.12),(.46,.40,.08,.10)]; f=np.zeros((n,n))
for x,y,sx,sy in ce: f=np.maximum(f,np.exp(-((u-x)/sx)**2-((v-y)/sy)**2)*(1 if y>.7 else 1)*np.where(y>.7,v>.70,v<.70))
f2=SS(.47,.60,f*.75+.55*(n1-.25)+.10*(n2-.5)); b=over(b,[.17,.024,.016],f2*.93); b=over(b,[.075,.010,.008],SS(.60,.74,f*.75+.55*(n1-.25)+.12*(n2-.5))*.8)
def hand(cx,cy,sc,ro,mir): # palm and five fingers, dragged down
    im=np.zeros((n,n),np.uint8); R_=lambda x,y:(int((cx+sc*((x*mir)*np.cos(ro)-y*np.sin(ro)))*n),int((1-(cy+sc*((x*mir)*np.sin(ro)+y*np.cos(ro))))*n)); cv2.ellipse(im,R_(0,0),(int(sc*.40*n),int(sc*.46*n)),0,0,360,255,-1)
    for x0,x1,y1,w in((-.30,-.52,1.0,.13),(-.10,-.17,1.22,.14),(.10,.14,1.18,.14),(.29,.45,.95,.12),(.34,.86,.25,.14)): cv2.line(im,R_(x0,.25 if x1<.8 else -.1),R_(x1,y1),255,int(sc*w*2*n*.5+1),cv2.LINE_AA)
    g=im.astype(np.float32)/255; k=int(sc*1.5*n); tr=np.max([np.roll(g,int(k*q),0)*(1-q)*.8 for q in np.linspace(0,1,22)],0); return np.maximum(ndi.gaussian_filter(g,1.5)*(.55+.8*n2),tr*(.25+1.0*n2)*.9)
hm=np.maximum(hand(.15,.56,.050,.35,1),hand(.545,.30,.048,-.25,-1)); b=over(b,[.20,.022,.016],SS(.35,.62,hm)*P1*.92)
rip=(SS(.02,.0,np.abs(u-.60-.05*(n1-.5)*2)-.035*SS(.42,.05,v))*(v<.42)*P1); ho=SS(.655,.675,nz(n,n,11,11,4,71)+.05*(n2-.5)); ab=al*(1-(rip>.5))*(1-ho); b=mul(b,[.3,.22,.16],(np.clip(ndi.gaussian_filter(1-ab,4)*2.2,0,1))*.7*(al>.5)); save(np.dstack([b,ab]),'m_apron_b.png')
h=nz(n,n,7,26,4,81)*1.0+.25*nz(n,n,3,8,3,82); save(nmap(ndi.gaussian_filter(h,2)*9+ndi.gaussian_filter(a.mean(2),1)*1.2,1.1),'m_apron_n.png')
# collar and brooch
h_,w_=256,1024; yy,xx=np.mgrid[0:h_,0:w_]; v=1-yy/h_; u=xx/w_; al=lace(v/.55,u,15); al=np.where(v>.55,1,al); ho=np.hypot((((u*30)%1)-.5)*.9,(v-.66)*4.5); al*=(ho>.22); fb=nz(h_,w_,20,80,4,9); a=np.ones((h_,w_,3))*[.91,.885,.83]*(.90+.14*fb[...,None]); a=mul(a,[.75,.70,.62],G(v-.56,.018)+G(v-.79,.015)); save(np.dstack([a,al]),'m_collar_a.png'); n1=nz(h_,w_,3,11,5,91); b=a*np.array([.52,.47,.37])*(.6+.6*fb[...,None]); b=over(b,[.17,.022,.016],SS(.50,.60,n1+.30*G(u,.16))*.92); save(np.dstack([b,al*(1-SS(.63,.65,nz(h_,w_,6,24,4,92)))]),'m_collar_b.png')
n=256; yy,xx=np.mgrid[0:n,0:n]/n*2-1; q=np.hypot(xx,yy); a=np.ones((n,n,3))*[.42,.20,.17]; q5=np.hypot(xx,yy+.0); an=np.arctan2(yy,xx); pet=np.zeros((n,n))
for R_,k,o in((.62,5,0),(.44,5,.6),(.27,4,.2),(.12,3,0)): e=R_*(.82+.18*np.abs(np.cos((an+o)*k/2))); pet=np.where(q5<e,.35+.65*np.clip(q5/e,0,1)**2.2,pet)
f=ndi.gaussian_filter(pet,1.2); a=over(a,[.90,.85,.76],SS(.05,.3,f)); a*=(.45+.60*np.where(f>.05,f,1))[...,None]; a=over(a,[.74,.55,.24],SS(.80,.84,q)); a*=(.9+.25*np.abs(np.sin(np.arctan2(yy,xx)*18))*(q>.84))[...,None]; save(a,'m_brooch_a.png'); save(mul(a*np.array([.5,.46,.38]),[.3,.05,.04],SS(.45,.6,nz(n,n,4,4,4,95))),'m_brooch_b.png')
# hands, nails, neck
n=1024; s=PT['hands']; p,m=pmap(s,n); sk=np.asarray(Image.open(W+'textures/skin_old_caucasian_female.jpg').convert('RGB')).astype(np.float32)/255; h_=sk.shape[0]; yy,xx=np.mgrid[0:n,0:n]/n; ou=hu0+np.stack([xx,1-yy],-1)*(hu1-hu0); c=np.dstack([ndi.map_coordinates(sk[...,k],[(1-ou[...,1])*h_,ou[...,0]*h_],order=1,mode='nearest') for k in range(3)]); PP=p[...,:3]; f1=fbm(PP,10,4,7); f2=fbm(PP,45,3,8); ve=np.abs(fbm(PP,3.4,3,9)-.5); ve2=np.abs(fbm(PP,8,3,10)-.5); a=c*np.array([.98,.90,.85])*(.88+.24*f1[...,None]); a=mul(a,[.66,.62,.74],SS(.018,.004,ve)*.55); a=mul(a,[.66,.48,.36],SS(.66,.72,fbm(PP,14,3,12))*.75); cr=np.abs(fbm(PP,26,2,13)-.5); a=mul(a,[.74,.58,.54],SS(.04,.0,cr)*.45); save(a,'m_hands_a.png')
g=c.mean(2,keepdims=True); tipd=np.zeros((n,n)); b=g*np.array([.68,.67,.62])*(.62+.66*f1[...,None]); b=mul(b,[.34,.33,.46],np.maximum(SS(.030,.004,ve),.8*SS(.022,.004,ve2))*.9); b=mul(b,[.55,.45,.42],SS(.05,.0,cr)*.8); tip=SS(5.15,6.1,np.abs(PP[...,0])-PP[...,1]*.0) if 0 else None
w=s['w']; fj=np.isin(s['j'],[i for i,bb in enumerate(pickle.load(open(S+'m_bones.pkl','rb'))['bones']) if any(k in bb['n'] for k in('_02_','_03_')) and any(k in bb['n'] for k in('index','middle','ring','pinky','thumb'))]); fw=(s['w']*fj).sum(1)[:,None]; q,_=raster(s['uv'],s['idx'],np.repeat(fw,2,1),s['idx'],n); q=fillm(q,m)[...,0]; b=mul(b,[.22,.18,.18],SS(.1,1,q+.5*(f1-.5))*.85); b=over(b,[.15,.02,.015],SS(.55,.62,fbm(PP,5,5,15)+.10*q)*.85); save(b,'m_hands_b.png'); save(nmap(ndi.gaussian_filter(-SS(.05,.0,cr)*.5+SS(.03,.0,ve)*.8+f2*.5,.8),2.2),'m_hands_n.png')
n=512; yy,xx=np.mgrid[0:n,0:n]/n; vy=1-yy; f1=nz(n,n,7,16,5,21,True); f2=nz(n,n,40,90,3,24,True); rg=sum(G(vy-(.30+.085*k)-.05*(nz(n,n,2,7,3,30+k,True)-.5)-.03*np.cos(xx*2*np.pi),.010) for k in range(8)); ao=SS(1.0,.45,vy)*.55+.45
a=np.array([.80,.60,.49])*(.84+.22*f1+.10*(f2-.5))[...,None]; a=mul(a,[.80,.64,.58],rg*.55); save(a*ao[...,None],'m_neck_a.png')
b=np.array([.50,.485,.45])*(.50+.60*f1+.35*(f2-.5))[...,None]; b=mul(b,[.74,.62,.78],SS(.45,.6,nz(n,n,3,6,4,25,True))*.8); b=mul(b,[.5,.42,.40],rg*.75)
for k_,w_ in((12,.030),(26,.026)): b=mul(b,[.36,.33,.46],SS(w_,.004,np.abs(nz(n,n,k_*.5,k_,4,22+k_,True)-.5))*.75)
b=over(b,[.14,.018,.014],SS(.56,.64,nz(n,n,3,22,5,23,True)*.8+.2*nz(n,n,9,60,3,26,True)+.16*SS(.4,1,vy))*.85); save(b*(ao*.85)[...,None],'m_neck_b.png')
save(np.ones((8,8,3))*[.86,.70,.62],'m_nail_a.png'); yy=np.linspace(0,1,64)[:,None,None]; save(np.ones((64,8,3))*(np.array([.10,.075,.05])*(yy)+np.array([.030,.022,.018])*(1-yy)),'m_nail_b.png')
