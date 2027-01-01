"""Our own grandmother, in two states that share one mesh: A = kind (seen from afar), B = dead (seen up close).
Body data: MakeHuman (CC0). Face shape, skin, eyes, teeth, hair, glasses, collar and apron are made here."""
from paths import ROOT,WORK
import json,gzip,os,sys,numpy as np,pickle
from scipy import sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
S=WORK+''; W=S+'vrm/web/assets/'; T=S+'mh/makehuman/data/targets/'; rng=np.random.default_rng(11)
SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); G=lambda x,s:np.exp(-(x/s)**2)
def chunk(raw,l): return np.frombuffer(raw,{'f':'<f4','I':'<u4','H':'<u2'}[l[2]],l[1],l[0]).copy()
bj=json.load(open(W+'base.json')); raw=gzip.open(W+'base.bin.gz').read(); L=bj['layout']; BASE=chunk(raw,L['positions']).reshape(-1,3).astype(np.float64)
def load_obj():
    VT=[];F=[];Ft=[];g=''
    for l in open(S+'mh/makehuman/data/3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='vt': VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f' and g=='body': c=[x.split('/') for x in p[1:]]; F.append([int(x[0])-1 for x in c]); Ft.append([int(x[1])-1 for x in c])
    return np.array(VT),np.array(F),np.array(Ft)
VT,QF,QT=load_obj()
def tgt(B,p,w):
    f=T+p+'.target'
    if not os.path.exists(f): print('missing',p); return
    a=np.array([l.split() for l in open(f) if l.strip() and not l.startswith('#')],dtype=np.float64); B[a[:,0].astype(int)]+=w*a[:,1:]
def apply(B,l):
    for p,w in l:
        if '@' in p: tgt(B,p.replace('@','l-'),w); tgt(B,p.replace('@','r-'),w)
        else: tgt(B,p,w)
    return B
# what both states share: a small, thin, old woman
N=apply(BASE.copy(),[('macrodetails/caucasian-female-old',1),('macrodetails/universal-female-old-averagemuscle-minweight',.75),('macrodetails/universal-female-old-minmuscle-minweight',.25),('macrodetails/height/female-old-averagemuscle-minweight-minheight',.25),('macrodetails/proportions/female-old-averagemuscle-minweight-uncommonproportions',.5),
 ('head/head-age-incr',.75),('nose/nose-scale-vert-incr',.25),('nose/nose-point-down',.35),('ears/@ear-scale-incr',.35),('ears/@ear-lobe-incr',.35)])
A=apply(N.copy(),[('head/head-round',.35),('head/head-fat-incr',.18),('head/head-scale-vert-decr',.15),('cheek/@cheek-volume-incr',.55),('cheek/@cheek-trans-up',.55),('cheek/@cheek-inner-incr',.35),('mouth/mouth-angles-up',1.25),('mouth/mouth-scale-horiz-incr',1.05),('mouth/mouth-laugh-lines-out',.5),('mouth/mouth-dimples-in',.9),('mouth/mouth-lowerlip-volume-decr',.35),('mouth/mouth-upperlip-volume-decr',.5),
 ('nose/nose-point-width-incr',.35),('nose/nose-curve-convex',.15),('chin/chin-prominent-decr',.1),('chin/chin-height-decr',.25),('neck/neck-double-incr',.35),('eyes/@eye-bag-incr',.45),('eyes/@eye-corner2-down',.5),('eyes/@eye-scale-incr',.35),('eyes/@eye-height1-decr',.15),('eyes/@eye-height3-decr',.15)])
B=apply(N.copy(),[('head/head-age-incr',.75),('head/head-fat-decr',1),('head/head-scale-vert-incr',.35),('head/head-triangular',.0),('cheek/@cheek-bones-incr',1),('cheek/@cheek-volume-decr',1),('cheek/@cheek-inner-decr',1),('eyes/@eye-bag-incr',.7),('eyes/@eye-push1-in',.8),('eyes/@eye-push2-in',.7),('eyes/@eye-scale-incr',.45),('eyes/@eye-height1-incr',.3),('eyes/@eye-height2-incr',.55),('eyes/@eye-height3-incr',.3),('eyes/@eye-corner2-down',.4),
 ('nose/nose-curve-convex',.65),('nose/nose-hump-incr',.8),('nose/nose-point-down',.5),('nose/nose-scale-depth-incr',.35),('nose/nose-volume-decr',.6),('nose/nose-width2-decr',.5),('chin/chin-prominent-incr',.45),('chin/chin-bones-incr',.7),('chin/chin-width-decr',.2),('mouth/mouth-scale-horiz-incr',1.1),('mouth/mouth-angles-up',.9),('mouth/mouth-lowerlip-volume-decr',1),('mouth/mouth-upperlip-volume-decr',1),('mouth/mouth-laugh-lines-in',.8),
 ('neck/neck-scale-horiz-decr',.7),('neck/neck-scale-depth-decr',.5),('forehead/forehead-temple-decr',1),('forehead/forehead-nubian-incr',.25)])
# --- skeleton (same for both)
rig=json.load(open(W+'rig.json')); rr=gzip.open(W+'skin.bin.gz').read(); J=chunk(rr,rig['layout']['joints']).reshape(-1,4); WT=chunk(rr,rig['layout']['weights']).reshape(-1,4)
ends=lambda e:N[rig['cubes'][e['cube']]].mean(0) if 'cube' in e else N[e['mean']].mean(0)
ground=N[rig['cubes']['joint-ground']].mean(0)[1]
bones=[{'n':b['name'],'p':b['parent'],'h':ends(b['head']),'t':ends(b['tail'])} for b in rig['bones']]; bi={b['n']:i for i,b in enumerate(bones)}
acc=np.zeros((len(N),len(bones)))
for j in range(4): np.add.at(acc,(np.arange(len(N)),J[:,j]),WT[:,j])
# --- jaw
sk=json.load(open(S+'mh/makehuman/data/rigs/default.mhskel')); mw=json.load(open(S+'mh/makehuman/data/rigs/default_weights.mhw'))['weights']
def desc(r): return [r]+[x for n,b in sk['bones'].items() if b['parent']==r for x in desc(n)]
jw=np.zeros(len(N))
for n in desc('jaw'):
    for i,w in mw.get(n,[]): jw[int(i)]+=w
jw=np.clip(jw,0,1); jh=N[sk['joints'][sk['bones']['jaw']['head']]].mean(0)
def rot(P,deg,dy,o=jh):
    a=np.radians(deg); q=P-o; c,s=np.cos(a),np.sin(a); r=np.stack([q[:,0],q[:,1]*c-q[:,2]*s,q[:,1]*s+q[:,2]*c],1)+o; r[:,1]-=dy; return r
def jaw(P,w,deg=27,dy=.10): return (rot(P,deg,dy)-P)*w[:,None]
# --- Catmull-Clark as a matrix, so that every shape and weight goes through the same one
def cc(F,Ft,nv,nt):
    nf=len(F); e=np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2); es=np.sort(e,1); u,inv,cnt=np.unique(es,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); ne=len(u); fi=np.repeat(np.arange(nf),4)
    Fp=sp.csr_matrix((np.full(nf*4,.25),(fi,F.ravel())),(nf,nv)); M=sp.csr_matrix((np.full(ne*2,.5),(np.repeat(np.arange(ne),2),u.ravel())),(ne,nv))
    EF=sp.csr_matrix((1/cnt[inv],(inv,fi)),(ne,nf)); inn=cnt==2; Ep=sp.diags(np.where(inn,.5,1.))@M+sp.diags(np.where(inn,.5,0.))@(EF@Fp)
    bv=np.zeros(nv,bool); bv[u[~inn].ravel()]=True; val=np.bincount(F.ravel(),minlength=nv).astype(float); VF=sp.csr_matrix((1/val[F.ravel()],(F.ravel(),fi)),(nv,nf))@Fp
    ve=np.bincount(u.ravel(),minlength=nv).astype(float); VE=sp.csr_matrix((1/ve[u.ravel()],(u.ravel(),np.repeat(np.arange(ne),2))),(nv,ne))@M; n=np.maximum(val,1)
    Vi=sp.diags(1/n)@VF+sp.diags(2/n)@VE+sp.diags((n-3)/n)@sp.eye(nv); ub=u[~inn]; nb=np.maximum(np.bincount(ub.ravel(),minlength=nv),1); Vb=.5*sp.eye(nv)+.5*sp.csr_matrix((1/nb[ub.ravel()],(ub.ravel(),np.repeat(np.arange(len(ub)),2))),(nv,len(ub)))@sp.csr_matrix((np.full(len(ub)*2,.5),(np.repeat(np.arange(len(ub)),2),ub.ravel())),(len(ub),nv))
    Vp=sp.diags(np.where(bv|(val==0),0.,1.))@Vi+sp.diags(np.where(bv,1.,0.))@Vb
    P=sp.vstack([Vp,Ep,Fp]).tocsr(); E=inv.reshape(nf,4)
    et=np.sort(np.stack([Ft,np.roll(Ft,-1,1)],2).reshape(-1,2),1); ut,it=np.unique(et,axis=0,return_inverse=True); it=it.ravel(); mt=len(ut)
    U=sp.vstack([sp.eye(nt),sp.csr_matrix((np.full(mt*2,.5),(np.repeat(np.arange(mt),2),ut.ravel())),(mt,nt)),sp.csr_matrix((np.full(nf*4,.25),(fi,Ft.ravel())),(nf,nt))]).tocsr(); Et=it.reshape(nf,4)
    fc=np.arange(nf); nF=np.concatenate([np.stack([F[:,k],nv+E[:,k],nv+ne+fc,nv+E[:,k-1]],1) for k in range(4)]); nT=np.concatenate([np.stack([Ft[:,k],nt+Et[:,k],nt+mt+fc,nt+Et[:,k-1]],1) for k in range(4)]); return P,U,nF,nT,np.tile(fc,4)
def normals(P,Q):
    n=np.zeros_like(P); f=np.cross(P[Q[:,2]]-P[Q[:,0]],P[Q[:,3 if Q.shape[1]==4 else 1]]-P[Q[:,1 if Q.shape[1]==4 else 0]])
    if Q.shape[1]==3: f=np.cross(P[Q[:,1]]-P[Q[:,0]],P[Q[:,2]]-P[Q[:,0]])
    for k in range(Q.shape[1]): np.add.at(n,Q[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
# --- parts of the body
am=acc.argmax(1); is_=lambda *k:np.isin(am,[i for b,i in bi.items() if any(x in b for x in k)])
hd=np.isin(am,[bi[k] for k in('head','neck_01','eye_l','eye_r')]); hv=is_('hand','index','middle','ring','pinky','thumb','lowerarm'); lg=is_('calf','foot','ball')
fh=hd[QF].all(1)
# uv islands
def islands(Ft,nt):
    g=sp.coo_matrix((np.ones(len(Ft)*3),(np.repeat(Ft[:,0],3),Ft[:,1:].ravel())),(nt,nt)); return connected_components(g,False)[1]
isl=islands(QT,len(VT)); lab=isl[QT[:,0]]; big=np.bincount(lab[fh]).argmax(); fface=fh&(lab==big); fin=fh&~fface
trunk=lab==np.bincount(lab[(am[QF]==bi['spine_03']).all(1)]).argmax(); mouthc=N[QF].mean(1); fin&=~trunk&(np.abs(mouthc[:,0])<.45)&(mouthc[:,1]<5.45)&(mouthc[:,1]>4.7)  # the mouth cavity only
if __name__=='__main__':
    print('face quads',fface.sum(),'cavity',fin.sum(),'eye',bones[bi['eye_l']]['h'].round(3),'jaw',jh.round(3))
    for P,n in((N,'N'),(A,'A'),(B,'B')): q=P[np.unique(QF[fface])]; print(n,q.min(0).round(2),q.max(0).round(2))
    # the line of the lips and of the lids: edges of the face island
    e=np.sort(np.stack([QF[fface],np.roll(QF[fface],-1,1)],2).reshape(-1,2),1); u,c=np.unique(e,axis=0,return_counts=True); be=u[c==1]; g=sp.coo_matrix((np.ones(len(be)),(be[:,0],be[:,1])),(len(N),len(N))); l=connected_components(g,False)[1]
    for k in np.unique(l[be[:,0]]): v=np.unique(be[l[be[:,0]]==k]); print('edge loop',len(v),N[v].min(0).round(2),N[v].max(0).round(2))
