"""Everything that is not skin of the face: eyes, teeth, flesh, thread, hair, glasses. Each part has its two states."""
from mamie_paint import *
H=np.load(S+'m_head.npz'); D=pickle.load(open(S+'m_p1.pkl','rb')); pa,pb,na,nb_,q=(H[k] for k in('pa','pb','na','nb','q')); parts=[]; bn={b['n']:i for i,b in enumerate(bones)}
BA=A.copy(); BB=B.copy(); HEADW=np.zeros(len(bones)); HEADW[bn['head']]=1
def part(name,PA,PB,uv,idx,w,jaw_=None,NA_=None,NB_=None,**k):
    """w: weight on every bone per point (or one row for all); jaw_: how much each point follows the jaw"""
    PA=np.asarray(PA,float); PB=np.asarray(PB,float); idx=np.asarray(idx,int); w=np.broadcast_to(w,(len(PA),len(bones))) if np.ndim(w)==1 else w
    o=np.argsort(-w,1)[:,:4]; v=np.take_along_axis(w,o,1); v=v/np.maximum(v.sum(1,keepdims=True),1e-9); d1=jaw(PA,jaw_) if jaw_ is not None else np.zeros_like(PA)
    parts.append(dict(name=name,pos=PA,posB=PB,nor=normals(PA,idx) if NA_ is None else NA_,norB=normals(PB,idx) if NB_ is None else NB_,uv=np.asarray(uv,float),idx=idx,j=o,w=v,d1=d1,**k))
def grid(nu,nv,wrap=False): # quads of a nu x nv sheet -> triangles
    i=np.arange(nu*nv).reshape(nv,nu); a=i[:-1,:-1].ravel();b=i[:-1,1:].ravel();c=i[1:,1:].ravel();d=i[1:,:-1].ravel(); return np.r_[np.c_[a,b,c],np.c_[a,c,d]]
def tube(c,r,n=6,v=(0,1)):
    c=np.asarray(c,float); r=np.broadcast_to(r,(len(c),)); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; u=np.cross(t[0],[.3,.8,.5]); u/=np.linalg.norm(u); P=[];
    for i in range(len(c)):
        u=u-t[i]*(u@t[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(t[i],u); a=np.linspace(0,2*np.pi,n+1); P.append(c[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    uv=np.stack(np.meshgrid(np.linspace(0,1,n+1),np.linspace(v[0],v[1],len(c))),-1).reshape(-1,2); return np.vstack(P),uv,grid(n+1,len(c))
def join(l): # several (A,B,uv,idx,jaw) -> one
    n=0; o=[[],[],[],[],[]]
    for a,b,u,i,j in l: o[0].append(a);o[1].append(b);o[2].append(u);o[3].append(i+n);o[4].append(np.broadcast_to(j,(len(a),))); n+=len(a)
    return [np.concatenate(x) for x in o]
tq=cKDTree(np.c_[q[:,0],q[:,1],q[:,2]]); HW=D['P1']@acc[D['us']]
def onskin(P): # neutral points -> same place on A and B, with normals and jaw
    d,i=tq.query(P,k=3); w=1/(d+1e-5); w/=w.sum(1,keepdims=True); m=lambda a:(a[i]*w[...,None]).sum(1); u=lambda a:a/np.linalg.norm(a,axis=1,keepdims=True); return m(pa),m(pb),u(m(na)),u(m(nb_)),(H['jw'][i]*w).sum(1)
def front3(p): # sheet pixels -> neutral 3d point on the face
    th=(np.asarray(p)[...,0]-SW/2)/K; y=Y0-np.asarray(p)[...,1]/K; qs=np.c_[np.arctan2(q[:,0],q[:,2]-CZ),q[:,1]]; d,i=cKDTree(qs).query(np.c_[th,y],k=3); w=1/(d+1e-5); w/=w.sum(1,keepdims=True); return (q[i]*w[...,None]).sum(1)
# ---- skin
Ft,F,uv=H['Ft'],H['F'],H['uv']; key=Ft.ravel().astype(np.int64)*100000+F.ravel(); uq,ix,iv=np.unique(key,return_index=True,return_inverse=True); vp=F.ravel()[ix]; vt=Ft.ravel()[ix]
part('head',pa[vp],pb[vp],uv[vt],tri(iv.reshape(-1,4)),HW[vp],H['jw'][vp],na[vp],nb_[vp])
# ---- flesh under the cheeks (own smaller opening)
d0=np.min([cKDTree(curve([(x*s_,y) for x,y in TEAR[s_]],200)).query(q[:,:2])[0] for s_ in(1,-1)],0); ok=(d0<.13)&(q[:,2]>.9)&(np.abs(q[:,0])>.185); fq=F[ok[F].all(1)]; tq_=Ft[ok[F].all(1)]
k2=tq_.ravel().astype(np.int64)*100000+fq.ravel(); u2,x2,v2=np.unique(k2,return_index=True,return_inverse=True); p2=fq.ravel()[x2]; part('flesh',(pa-na*.040-np.array([0,0,.09])*SS(.36,.25,np.abs(q[:,0]))[:,None])[p2],(pb-nb_*.030)[p2],uv[tq_.ravel()[x2]],tri(v2.reshape(-1,4)),HW[p2],H['jw'][p2])
# ---- the mouth inside
Fm=QF[fin]; um,im_=np.unique(Fm,return_inverse=True); Pm,Um,F1m,_,_=cc(im_.reshape(-1,4),im_.reshape(-1,4),len(um),len(um)); gs=D['gs']; usH=D['us']; lipv=np.concatenate(gs); lp=D['lip'][0]
def inner(P,dead):
    o=P[um].copy()
    if dead: o+=jaw(o,jw[um],4.2,.008); d,i=cKDTree(N[usH][lipv]).query(N[um]); o+=lp[lipv][i]*np.exp(-(d/.07)**2)[:,None]
    return Pm@o
ia,ib=inner(A,0),inner(B,1); part('mouth',ia,ib,np.zeros((len(ia),2))+.5,tri(F1m),Pm@acc[um],Pm@jw[um],one=True)
# ---- teeth: long, worn, badly set
r=np.random.default_rng(17); upl=gs[1]; dz=lambda P,g:(P[usH][g]-N[usH][g]).mean(0)*[0,1,1]; off={('A',1):dz(A,gs[1]),('B',1):dz(B,gs[1]),('A',0):dz(A,gs[0]),('B',0):dz(B,gs[0])}
def arch(t,a=.288,b=.50,z0=1.065): return np.array([a*np.sin(t),0,z0+b*np.cos(t)])
T_=[]; GU=[]
for up in(1,0):
    n=14; ts=np.linspace(-1.62,1.62,n)+r.normal(0,.012,n); wd=np.where(np.abs(ts)<.45,.044,.038) if up else np.full(n,.035)
    for k,t in enumerate(ts):
        if (up,k) in((1,4),(0,8),(0,3)): continue
        c=arch(t); tg=arch(t+.01)-arch(t-.01); tg/=np.linalg.norm(tg); ou=np.array([-tg[2],0,tg[0]]); ou*=np.sign(ou@(c-[0,0,1.0])+1e-9); w=wd[k]*(1+r.normal(0,.08)); ln=(.118 if up else .105)*(1+r.normal(0,.10))*(1.08 if up and abs(t)<.3 else 1); th=np.linspace(0,1,9); ph=np.linspace(0,2*np.pi,13); rotz=r.normal(0,.07); lean=r.normal(0,.10)
        V=[]; UV=[]
        for h in th:
            e=(1-max(0,(h-.80)/.20)**2.2*.62); ww=w*(.70+.42*SS(0,.55,h))*e; dd=.030*(1.05-.55*h)*e
            for p_ in ph: cx=np.sign(np.cos(p_))*abs(np.cos(p_))**.72*ww; cz=np.sign(np.sin(p_))*abs(np.sin(p_))**.80*dd; x=cx*np.cos(rotz)+0; V.append(c+tg*(x+lean*.05*h)+ou*(cz+.014*np.sin(h*2.2)+cx*rotz)+[0,(1 if up else -1)*(ln*(1-h)) ,0]); UV.append([(k+.5+.42*np.cos(p_)*(1 if np.sin(p_)>-.2 else .6))/n*.5+(0 if up else .5),1-h])
        V=np.array(V); tip=V[-13:].mean(0); V=np.vstack([V,tip]); UV.append([((k+.5)/n)*.5+(0 if up else .5),0]); I=grid(13,9); m=len(V)-1; I=np.r_[I,[[8*13+a,8*13+a+1,m] for a in range(12)]]; y0=(5.150 if up else 5.168)+r.normal(0,.006); V[:,1]+=y0-0
        PA=V+off['A',up]; PB=V+off['B',up]; j=0. if up else 1.
        if not up: PB=rot(PB,4.2,.008)
        if up: PB=PB+[0,-.004-.02*r.random(),.012]
        else: PB=PB+[0,.006,.012]
        T_.append((PA,PB,np.array(UV),I,j))
    # gum
    tt=np.linspace(-1.75,1.75,64); c=np.array([arch(t) for t in tt]); c[:,1]=(5.150+.108 if up else 5.168-.098)+.008*np.sin((tt+1.62)/3.24*13*2*np.pi)*(1 if up else -1); P_,u_,i_=tube(c,.040,8); P_[:,1]=c.repeat(9,0)[:,1]+(P_[:,1]-c.repeat(9,0)[:,1])*1.15; PA=P_+off['A',up]; PB=P_+off['B',up]+[0,.012 if up else -.010,.008]; PB=PB if up else rot(PB,4.2,.008); GU.append((PA,PB,np.c_[u_[:,1]*6%1*0+u_[:,1],u_[:,0]],i_,0. if up else 1.))
a_,b_,u_,i_,j_=join(T_); part('teeth',a_,b_,u_,i_,HEADW,j_); a_,b_,u_,i_,j_=join(GU); part('gums',a_,b_,u_,i_,HEADW,j_)
# ---- eyes
eyv={}; g=''
for l in open(S+'mh/makehuman/data/3dobjs/base.obj'):
    if l.startswith('g '): g=l.split()[1]
    elif l.startswith('f ') and g in('helper-l-eye','helper-r-eye'): eyv.setdefault(g[7],set()).update(int(x.split('/')[0])-1 for x in l.split()[1:])
for s_ in 'lr':
    v=np.array(sorted(eyv[s_])); nt_,nr=28,18; th=np.r_[0,np.linspace(.05,1,nr-1)**1.15]*2.2; ph=np.linspace(0,2*np.pi,nt_+1); d_=np.stack([np.sin(th)[:,None]*np.cos(ph),np.sin(th)[:,None]*np.sin(ph),np.cos(th)[:,None]*np.ones_like(ph)],-1).reshape(-1,3); tt=np.repeat(th,nt_+1); uv_=.5+.5*((tt/np.pi)**.75)[:,None]*np.c_[np.tile(np.cos(ph),nr),np.tile(np.sin(ph),nr)]; R0=[]
    for P in(A,B): lo_,hi_=P[v].min(0),P[v].max(0); R0.append(((lo_+hi_)/2,(hi_-lo_)[:2].mean()/2))
    bul=1+.055*SS(.55,.25,tt); mk=lambda k,rr:R0[k][0]+d_*(R0[k][1]*rr*bul)[:,None]; w=np.zeros(len(bones)); w[bn['eye_'+s_]]=1; part('eye_'+s_,mk(0,.985),mk(1,.985)+[0,0,-.004],uv_,grid(nt_+1,nr)[:,::-1],w,NA_=d_,NB_=d_); print('eye',s_,R0[0][0].round(3),round(R0[0][1],3),R0[1][0].round(3),round(R0[1][1],3))
# ---- thread
TH=[]; r=np.random.default_rng(4)
for (s_,t,sl,br),(u_,l_) in zip(STITCH,D['ST']):
    Pu,Pl=front3([u_]),front3([l_]); au,bu,nu_,mu,ju=onskin(Pu); al,bl,nl,ml,jl=onskin(Pl); au,bu,nu_,mu,al,bl,nl,ml=(x[0] for x in(au,bu,nu_,mu,al,bl,nl,ml)); ju,jl=ju[0],jl[0]; n=14; h=np.linspace(0,1,n); up=(mu+ml)/np.linalg.norm(mu+ml)
    if not br:
        c=bu*(1-h)[:,None]+bl*h[:,None]+up*(.022*np.sin(np.pi*h)**.5-.014)[:,None]+np.array([.004,0,0])*np.sin(h*9)[:,None]; PB,uv_,ix=tube(c,.0068,6,(0,1.5)); cA=au*(1-h)[:,None]+al*h[:,None]-(nu_+nl)/2*.07; PA,_,_=tube(cA,.0006,6); TH.append((PA,PB,uv_,ix,np.repeat(ju*(1-h)+jl*h,7)))
    else: # snapped: one end dangles, the other is a short curl
        for p0,nn,a0,j0,L_ in((bu,mu,au,ju,.10+.20*r.random()),(bl,ml,al,jl,.06+.10*r.random())):
            g=np.zeros((n,3)); d=nn*.9+np.array([r.normal(0,.3),.15,0]); x=p0-nn*.012
            for i in range(n): g[i]=x; x=x+d/np.linalg.norm(d)*L_/n; d=d*.80+np.array([r.normal(0,.10),-.42,r.normal(0,.05)+.02])
            PB,uv_,ix=tube(g,np.linspace(.0068,.0045,n),6,(0,L_*8)); PA,_,_=tube(a0-nn*.07+np.linspace(0,.02,n)[:,None]*np.array([1,0,0]),.0006,6); TH.append((PA,PB,uv_,ix,j0))
a_,b_,u_,i_,j_=join(TH); part('thread',a_,b_,u_,i_,HEADW,j_)
# ---- hair: combed up into a bun; then half of it gone, the rest hanging
C=np.array([0,5.98,.72]); POLE=np.array([0,1.0,-.20]); POLE/=np.linalg.norm(POLE); e1=np.cross([1,0,0],POLE); e1*=np.sign(e1[2]); e2=np.cross(POLE,e1)   # e1 = front, e2 = side
def sph(th,ph): return np.cos(th)[...,None]*POLE+np.sin(th)[...,None]*(np.cos(ph)[...,None]*e1+np.sin(ph)[...,None]*e2)
def radius(P):
    d=P-C; rr=np.linalg.norm(d,axis=1); k=cKDTree(d/rr[:,None]); skull=rr
    def f(dr): dd,i=k.query(dr.reshape(-1,3),k=4); w=1/(dd+.002)**2; w/=w.sum(1,keepdims=True); return (skull[i]*w).sum(1).reshape(dr.shape[:-1])
    return f
earless=~((np.abs(q[:,0])>.69)&(q[:,1]<6.0)&(q[:,2]<1.0)&(q[:,2]>.35)); rA,rB=radius(pa[earless]),radius(pb[earless])
def hairline(ph): return .020*np.sin(ph*7+1)+.013*np.sin(ph*17+2)+.010*np.sin(ph*31)+np.interp(np.abs((ph+np.pi)%(2*np.pi)-np.pi),[0,.35,.75,1.05,1.45,1.8,2.2,2.7,np.pi],[1.335,1.35,1.40,1.47,1.52,1.72,1.93,2.05,2.08])
def scalp(th,ph,h,dead): d=sph(th,ph); return C+d*((rB if dead else rA)(d)+h)[...,None]
def volume(v): v=np.clip(v,0,1); return .004+.118*SS(0,.42,v)*(1-.55*SS(.55,1,v))     # v: 0 = hairline, 1 = bun
nu,nv=120,22; ph=np.linspace(-np.pi,np.pi,nu); v=np.linspace(0,1,nv)**.9; PHI,V=np.meshgrid(ph,v); TH_=hairline(PHI)*(1-V)+.20*V; lump=.014*np.sin(PHI*9+2*np.sin(PHI*3))*np.sin(np.pi*V)
cA=scalp(TH_,PHI,volume(V)+lump,0); cB=scalp(TH_,PHI,volume(V)*.42+.006+lump*.6,1); part('cap',cA.reshape(-1,3),cB.reshape(-1,3),np.c_[(PHI/(2*np.pi)+.5).ravel(),V.ravel()],grid(nu,nv),HEADW,double=True)
r=np.random.default_rng(23); CD=[]; atl=8
def card(c,nrm,w,slot,taper=.5): # ribbon along c, facing nrm
    t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; s=np.cross(t,nrm); s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-9; n=len(c); h=np.linspace(0,1,n); ww=w*(1-taper*h**2); P=np.stack([c-s*ww[:,None],c+nrm*(w*.18)*np.ones((n,1)),c+s*ww[:,None]],1).reshape(-1,3); uv_=np.stack([np.tile([(slot+.03)/atl,(slot+.5)/atl,(slot+.97)/atl],n),np.repeat(1-h,3)],1); return P,uv_,grid(3,n)
for k in range(330): # tidy locks
    p0=r.uniform(-np.pi,np.pi); v0=r.choice([0,r.random()*.35]) if k>120 else -.03*r.random(); n=9; v=np.linspace(v0,min(1,v0+.72+.3*r.random()),n); pw=p0+.10*r.normal()*np.sin(v*np.pi)+.02*np.sin(v*14+r.random()*6); th=hairline(np.full(n,p0))*(1-v)+.20*v; h=volume(np.clip(v,0,1))+.010+.016*r.random()*np.sin(np.pi*np.clip((v-v0)/.9,0,1))
    ca=scalp(th,pw,h,0); na_=sph(th,pw); lose=r.random()<.80; cb=scalp(th,pw+.05*r.normal(),h*.45+.012,1) if not lose else scalp(th,pw,-.10*np.ones(n),1); w=.040+.03*r.random(); s=r.integers(0,atl-2); A1,u_,i_=card(ca,na_,w,s); B1,_,_=card(cb,na_,w*(1 if not lose else .1),s); CD.append((A1,B1,u_,i_,0.))
for k in range(230): # down at the roots, so that the hair does not start like a wig
    p0=r.uniform(-1.9,1.9); n=7; v=np.linspace(-.055*r.random()-.005,.16+.20*r.random(),n); pw=p0+.05*r.normal()*np.linspace(0,1,n); th=hairline(np.full(n,p0))*(1-v)+.20*v; h=volume(np.clip(v,0,1))+.003+.010*np.linspace(0,1,n); ca=scalp(th,pw,h,0); na_=sph(th,pw); cb=scalp(th,pw,h*.5+.003,1); w=.030+.02*r.random(); s=r.integers(atl-3,atl); A1,u_,i_=card(ca,na_,w,s,0); B1,_,_=card(cb,na_,w*(1 if k%3==0 else .05),s,0); CD.append((A1,B1,u_,i_,0.))
for k in range(96): # the ones that fall over her face
    sg=r.choice([-1,1]); p0=r.normal(0,.95) if k<66 else sg*(1.2+r.random()*1.5); n=16; v=np.linspace(-.01,.95,n); th0=hairline(np.full(n,p0)); ca=scalp(th0*(1-v)+.2*v,np.full(n,p0),volume(np.clip(v,0,1))+.004,0); na_=sph(th0*(1-v)+.2*v,np.full(n,p0)); L_=(.55+1.05*r.random())*(1 if abs(p0)>.45 else .8); v0=.02+.5*r.random()**2; th_=hairline(np.array([p0]))[0]*(1-v0)+.2*v0; x=scalp(np.array([th_]),np.array([p0]),np.array([.01]),1)[0]; d=sph(np.array([th_]),np.array([p0]))[0]; go=d*.9+np.array([0,.15,0]); cb=[]; wv=r.random()*6; sw=r.normal(0,.10)
    for i in range(n):
        cb.append(x.copy()); x=x+go/np.linalg.norm(go)*L_/n; go=go*.70+np.array([sw*.35+.10*np.sin(i*.9+wv)*.5,-.62,.02]); dr=x-C; rr=np.linalg.norm(dr); m=rB((dr/rr)[None])[0]+.035+.05*(k%5)/5
        if rr<m and x[1]>4.75: x=C+dr/rr*m
    cb=np.array(cb); tt=np.gradient(cb,axis=0); nn=cb-np.array([0,0,.55])*1; nn[:,1]=0; nn=nn-tt*((nn*tt).sum(1)/((tt*tt).sum(1)+1e-9))[:,None]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; w=.018+.034*r.random(); s=r.integers(atl-3,atl); A1,u_,i_=card(ca,na_,w*.8,s,.2); B1,_,_=card(cb,nn,w,s,.35); CD.append((A1,B1,u_,i_,0.))
a_,b_,u_,i_,_=join(CD); part('locks',a_,b_,u_,i_,HEADW,double=True)
# bun: a coil
BC=C+POLE*(rA(POLE[None])[0]+.155); BCb=C+POLE*(rB(POLE[None])[0]+.075)+np.array([.13,-.02,.02]); nu,nv=64,26; U=np.linspace(0,2*np.pi,nu); V=np.linspace(0.04,np.pi*.93,nv); UU,VV=np.meshgrid(U,V); sw=UU*3+VV*5.5; R1=.262*(1+.085*np.abs(np.sin(sw*.5))**.6-.05); dd=np.cos(VV)[...,None]*POLE*.80+np.sin(VV)[...,None]*(np.cos(UU)[...,None]*e1+np.sin(UU)[...,None]*e2); a_=BC+dd*R1[...,None]; n3=fbm(dd*1.0,2.2,3,8); b_=BCb+(dd*[1.05,.72,1.0])*(R1*(.72+.55*(n3-.5)))[...,None]; part('bun',a_.reshape(-1,3),b_.reshape(-1,3),np.c_[(VV/np.pi*1.2+UU/(2*np.pi)*.55).ravel(),(UU/(2*np.pi)*2-VV/np.pi*.6).ravel()],grid(nu,nv),HEADW,double=True)
# ---- glasses
def specs(P,dead):
    z=P[(np.abs(q[:,0])<.47)&(np.abs(q[:,1]-5.74)<.20)][:,2].max()
    yb=5.715; out=[]; RL=.186; cx=.262; M=[]
    nose=P[(np.abs(q[:,0])<.03)&(np.abs(q[:,1]-5.74)<.03)][:,2].max()+.018
    def place(p):
        p=np.asarray(p,float).copy(); p[:,2]+=-.30*np.abs(p[:,0])**2*.55+nose+.055; p[:,2]+=-.12*(p[:,1]-yb)*-1
        if dead: a=-.105; x=p[:,0].copy();y=p[:,1]-yb; p[:,0]=x*np.cos(a)-y*np.sin(a)+.012; p[:,1]=yb+x*np.sin(a)+y*np.cos(a)-.055; p[:,2]+=.02
        return p
    for s_ in(1,-1):
        t=np.linspace(0,2*np.pi,41); out.append(tube(place(np.c_[s_*cx+RL*np.cos(t),yb-.005+RL*.95*np.sin(t),0*t]),.0095,8,(0,4)))
        e=[place(np.array([[s_*(cx+RL+.005),yb+.06,0]]))[0]]; ear=onskin(np.array([[s_*.735,5.86,.80]]))[1 if dead else 0][0]; ear=ear+[s_*.012,.03,0]; en=ear+[0,-.16,-.13]; c=curve([e[0],e[0]+[s_*.030,.004,-.05],(e[0]+ear)/2+[s_*.050,.015,.0],ear,en],30); out.append(tube(c,.0085,6,(0,5)))
    c=curve([(-cx+RL-.004,yb+.03,0),(-.045,yb+.062,.018),(.045,yb+.062,.018),(cx-RL+.004,yb+.03,0)],14); out.append(tube(place(c),.0085,6)); L_=[]
    for s_ in(1,-1):
        rr,tt=np.meshgrid(np.linspace(0,1,7),np.linspace(0,2*np.pi,33)); p=np.c_[(s_*cx+RL*.985*rr*np.cos(tt)).ravel(),(yb-.005+RL*.935*rr*np.sin(tt)).ravel(),(.030*(1-rr**2)).ravel()]; L_.append((place(p),np.c_[(.25 if s_<0 else .75)+.24*(rr*np.cos(tt)).ravel(),.5+.48*(rr*np.sin(tt)).ravel()],grid(7,33)))
    return out,L_
(ga,la),(gb,lb_)=specs(pa,0),specs(pb,1); a_,b_,u_,i_,_=join([(x[0],y[0],x[1],x[2],0.) for x,y in zip(ga,gb)]); part('rims',a_,b_,u_,i_,HEADW); a_,b_,u_,i_,_=join([(x[0],y[0],x[1],x[2],0.) for x,y in zip(la,lb_)]); part('lens',a_,b_,u_,i_,HEADW,double=True)
def outward(s): # triangles turned the right way round
    P,I=s['pos'],s['idx']; f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); return ((f*s['nor'][I[:,0]]).sum(1)>0).mean()
if __name__=='__main__':
    for s in parts: print(s['name'],len(s['pos']),len(s['idx']),round(outward(s),2))
    pickle.dump(parts,open(S+'m_parts.pkl','wb')); print('tris',sum(len(s['idx']) for s in parts))
