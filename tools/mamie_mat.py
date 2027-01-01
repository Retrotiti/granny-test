"""Pictures for the eyes, teeth, hair, glasses (two states each)."""
from paths import WORK
import numpy as np,cv2
from scipy import ndimage as ndi
from PIL import Image
S=WORK+''; SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
save=lambda a,n:Image.fromarray((np.asarray(a).clip(0,1)*255+.5).astype(np.uint8)).save(S+n,compress_level=1)
def nz(h,w,fy,fx,o=4,seed=0,wrapx=False):
    r=np.random.default_rng(seed); out=0;t=0;a=1
    for k in range(o):
        gy,gx=max(2,int(fy*2**k)),max(2,int(fx*2**k)); g=r.random((gy+2,gx+(0 if wrapx else 2))).astype(np.float32); y,x=np.meshgrid(np.linspace(0,gy,h),np.linspace(0,gx,w,endpoint=not wrapx),indexing='ij'); out=out+a*ndi.map_coordinates(g,[y,x],order=1,mode='grid-wrap' if wrapx else 'nearest'); t+=a; a*=.55
    return out/t
def over(A,c,m): m=np.clip(m,0,1)[...,None]; return A*(1-m)+np.array(c)*m
# ---- eyes
n=1024; yy,xx=np.mgrid[0:n,0:n]/n-.5; rr=np.hypot(xx,yy); th=(rr*2)**(1/.75)*np.pi; an=np.arctan2(-yy,xx); pol=lambda f,k,s:ndi.map_coordinates(nz(512,1024,f,k,4,s,True),[(rr*2).clip(0,1)*511,(an/(2*np.pi)+.5)*1023],order=1)
def blood(img,nv,seed,col,st,w):
    r=np.random.default_rng(seed); m=np.zeros((n,n),np.uint8)
    for _ in range(nv):
        a=r.uniform(0,2*np.pi); d=.43*n*(.80+.3*r.random()); x,y=n/2+np.cos(a)*d,n/2+np.sin(a)*d; L=.14*n*(.4+r.random()); q=[(x,y)]; b=a+np.pi
        for i in range(26): b+=r.normal(0,.30); b+=.12*np.sin(a+np.pi-b); x+=np.cos(b)*L/26; y+=np.sin(b)*L/26; q.append((x,y))
        cv2.polylines(m,[np.int32(np.array(q)*8)],False,int(110+145*r.random()),int(w if r.random()<.7 else w+1),cv2.LINE_AA,3)
    return over(img,col,cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),.9)*st)
ir=.44; f1=pol(5,46,1); f2=pol(8,90,2)
def eye(dead):
    e=np.ones((n,n,3))*([.80,.74,.62] if dead else [.90,.87,.82]); e*=(.90+.2*pol(6,9,5)[...,None]); e=over(e,[.72,.34,.26] if dead else [.84,.60,.52],SS(.75,1.45,th)*(.8 if dead else .55)); e=blood(e,150 if dead else 46,3,[.50,.05,.035] if dead else [.70,.20,.16],.9 if dead else .5,2)
    if dead: c=np.array([.66,.69,.66])*(.72+.5*f1[...,None]); pu,ps=.085,.012; ring=[.26,.29,.30]
    else: c=np.array([.34,.47,.56])*(.45+1.05*f1[...,None]); c=over(c,[.60,.50,.32],SS(.24,.14,th)*.6*f2); pu,ps=.150,.014; ring=[.16,.22,.28]
    c=over(c,ring,SS(ir*.72,ir*.97,th)*(.75 if dead else .8)); m=SS(ir+.022,ir-.012,th); e=e*(1-m[...,None])+c*m[...,None]; 
    if dead: e=over(e,[.80,.81,.76],SS(.62,.0,th)*.50*(.5+pol(4,7,9))); e=over(e,[.45,.12,.08],np.exp(-((th-ir-.05)/.09)**2)*.35)
    else: e=over(e,[.84,.85,.84],np.exp(-((th-ir+.03)/.035)**2)*.35)
    e=over(e,[.008,.006,.006],SS(pu+ps,pu-ps,th)); return e
save(eye(0),'m_eye_a.png'); save(eye(1),'m_eye_b.png')
# ---- teeth (u: one column per tooth, v: 1 = root, 0 = tip) and gums
n=512; u=np.linspace(0,1,n)[None]; v=np.linspace(1,0,n)[:,None]; st=nz(n,n,3,80,4,11); bl=nz(n,n,12,24,4,12)
def teeth(dead):
    t=np.ones((n,n,3))*([.56,.48,.33] if dead else [.80,.74,.60]); t*=(.82+.34*st[...,None]); t=over(t,[.20,.12,.045] if dead else [.62,.50,.32],(SS(.40,1,v)*.95 if dead else SS(.55,1,v)*.8)*np.ones_like(u)*(.5+st))
    c=np.abs(((u*28)%1)-.5)*2; t=over(t,[.07,.035,.015],SS(.72,1.0,c)*np.ones_like(v)*(.85 if dead else .5))
    if dead: t=over(t,[.10,.045,.02],SS(.60,.68,bl)*.85); t=over(t,[.22,.016,.012],SS(.52,.66,nz(n,n,5,14,4,14)+.14*v)*.75); t=over(t,[.07,.03,.015],SS(.10,.0,v)*np.ones_like(u)*.5)
    return t
save(teeth(0),'m_teeth_a.png'); save(teeth(1),'m_teeth_b.png')
g=nz(256,256,10,60,4,15)[...,None]; save(np.array([.56,.25,.24])*(.7+.6*g),'m_gum_a.png'); save(np.array([.24,.050,.050])*(.35+1.2*g),'m_gum_b.png')
# ---- hair
def streaks(h,w,den,seed,bend=6,wrap=True): # lines along y
    b=(nz(h,w,3,6,3,seed+50,wrap)-.5)*bend/w*w; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); o=0; r=np.random.default_rng(seed)
    for k,(d,a) in enumerate([(den,.5),(den*2.3,.3),(den*.33,.35)]): q=ndi.gaussian_filter(r.standard_normal((6,w)),(0,w/d/6),mode='wrap'); q/=q.std(); o=o+a*ndi.map_coordinates(q,[yy/h*5,(xx+b)%w],order=1,mode='grid-wrap')
    return o
cw,chh=2048,640; s1=streaks(chh,cw,300,1,46); V=np.linspace(1,0,chh)[:,None]   # v: 0 = hairline (bottom row)
def hair(s,base,dark,light): x=SS(-1.5,1.6,s)[...,None]; c=np.array(dark)*(1-x)+np.array(base)*x; return c+np.array(light)*SS(.9,2.1,s)[...,None]
SA=([.80,.785,.76],[.43,.42,.41],[.14,.14,.14]); SB=([.43,.405,.36],[.11,.095,.08],[.10,.095,.085])
fine=streaks(chh,cw,520,2,50); lump=nz(chh,cw,2,26,3,6,True)
ca=hair(s1,*SA)*(.82+.36*lump[...,None])*(1-.45*SS(.80,1,V))[...,None]; aa=np.clip(.5+(V-.06+.055*fine*SS(.30,.0,V))*9,0,1); save(np.dstack([ca,aa]),'m_cap_a.png')
bald=nz(chh,cw,2.2,7,5,31,True)+.10*(fine>0)*(nz(chh,cw,3,20,2,32,True)-.3); cb=hair(s1,*SB)*(.7+.6*lump[...,None]); ab=np.clip(.5+(V-.06+.06*fine*(V<.3)-.02)*12,0,1)*SS(.555,.60,bald+.07*fine); save(np.dstack([cb,ab]),'m_cap_b.png')
s2=streaks(512,512,110,4,20); save(hair(s2,*SA),'m_bun_a.png'); save(np.dstack([hair(s2,*SB),SS(-1.1,-.8,s2)]),'m_bun_b.png')
def atlas(pal,seed):
    w=1024; col=np.zeros((w,w,3),np.float32)+np.array(pal[0])*.8; al=np.zeros((w,w),np.float32); r=np.random.default_rng(seed)
    for slot in range(8):
        cx=(slot+.5)*128; dense=slot<5; N_=130 if dense else 22; spread=46 if dense else 40
        for k in range(N_):
            x0=cx+np.clip(r.normal(0,spread*.45),-52,52); x1=cx+np.clip((x0-cx)*(.45 if dense else .9)+r.normal(0,12),-54,54); y1=w*(1-.30*r.random()**2 if dense else .55+.43*r.random()); t=np.linspace(0,1,40); xs=x0+(x1-x0)*t+r.normal(0,4)*np.sin(t*r.uniform(3,9)+r.random()*6); xs=np.clip(xs,cx-60,cx+60); y0=w*(.10*r.random()**1.5 if dense else 0); q=np.int32(np.stack([xs,y0+t*(y1-y0)],1)*8); m=np.zeros((w,128),np.uint8); q[:,0]-=int((cx-64)*8); cv2.polylines(m,[q],False,255,1 if r.random()<.55 else 2,cv2.LINE_AA,3); m=m.astype(np.float32)/255; c=np.array(pal[1])+(np.array(pal[0])+np.array(pal[2])*.6-np.array(pal[1]))*(.35+.65*r.random()); i=slice(slot*128,slot*128+128); col[:,i]=col[:,i]*(1-m[...,None])+c*m[...,None]; al[:,i]=np.maximum(al[:,i],m)
    return np.dstack([col,al])
save(atlas(SA,5),'m_lock_a.png'); save(atlas(SB,5),'m_lock_b.png')
# ---- lenses: clean, then one of them struck
n=512; im=np.zeros((n,n*2),np.uint8); r=np.random.default_rng(12); c0=np.array([255+110.,200.])*1; c0=np.array([165.,215.])
for k in range(15):
    a=k/15*2*np.pi+r.normal(0,.12); q=[c0]; L=0
    while L<260: a+=r.normal(0,.16); s=18+20*r.random(); q.append(q[-1]+s*np.array([np.cos(a),np.sin(a)])); L+=s
    cv2.polylines(im,[np.int32(np.array(q)*8)],False,255,1 if k%3 else 2,cv2.LINE_AA,3)
for R in(26,58,105):
    q=[c0+R*(1+r.normal(0,.10))*np.array([np.cos(a),np.sin(a)]) for a in np.linspace(0,2*np.pi,16)]; 
    for i in range(15):
        if r.random()<.62: cv2.line(im,tuple(np.int32(q[i]*8).tolist()),tuple(np.int32(q[i+1]*8).tolist()),220,1,cv2.LINE_AA,3)
im[:, n:]=0; cr=im.astype(np.float32)/255; sm=nz(n,n*2,5,10,5,77); save(np.dstack([np.full((n,n*2,3),.9),np.clip(cr*.85+.03,0,1)]),'m_lens_b.png'); save(np.dstack([np.full((n,n*2,3),.9),np.full((n,n*2),.03)]),'m_lens_a.png'); Image.fromarray((np.dstack([cr,sm,cr])*255).astype(np.uint8)).save(S+'m_lens_dbg.png')
save(np.ones((8,8,3))*[.80,.60,.28],'m_rim_a.png'); save(np.ones((8,8,3))*[.30,.22,.13],'m_rim_b.png'); save(np.ones((8,8,3))*[.05,.032,.026],'m_thread_b.png'); save(np.ones((8,8,3))*[.05,.032,.026],'m_thread_a.png'); save(np.ones((8,8,3))*[.20,.035,.035],'m_mouth_a.png'); save(np.ones((8,8,3))*[.055,.008,.008],'m_mouth_b.png')
