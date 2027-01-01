"""Builds the grandmother (mesh, skeleton, morphs, textures) from MakeHuman CC0 data."""
from paths import ROOT,WORK
import json,gzip,os,sys,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as ndi
S=WORK+''; W=S+'vrm/web/assets/'; T=S+'mh/makehuman/data/targets/'
OUT=ROOT+'game/data/'; rng=np.random.default_rng(7)
def chunk(raw,l): return np.frombuffer(raw,{'f':'<f4','I':'<u4','H':'<u2'}[l[2]],l[1],l[0]).copy()
bj=json.load(open(W+'base.json')); raw=gzip.open(W+'base.bin.gz').read(); L=bj['layout']
base=chunk(raw,L['positions']).reshape(-1,3).astype(np.float64); src=chunk(raw,L['source']); buv=chunk(raw,L['uv']).reshape(-1,2); bidx=chunk(raw,L['indices']).reshape(-1,3)
def tgt(p,w):
    f=T+p+'.target'
    if not os.path.exists(f): print('missing',p); return
    a=np.array([l.split() for l in open(f) if l.strip() and not l.startswith('#')],dtype=np.float64)
    base[a[:,0].astype(int)]+=w*a[:,1:]
def both(p,w): tgt(p.replace('@','l-'),w); tgt(p.replace('@','r-'),w)
tgt('macrodetails/caucasian-female-old',1)
tgt('macrodetails/universal-female-old-averagemuscle-minweight',.75); tgt('macrodetails/universal-female-old-minmuscle-minweight',.25)
tgt('macrodetails/height/female-old-averagemuscle-minweight-minheight',.25)
tgt('macrodetails/proportions/female-old-averagemuscle-minweight-uncommonproportions',.5)
for p,w in [('head/head-age-incr',1.25),('head/head-fat-decr',.9),('head/head-scale-vert-incr',.25),('nose/nose-curve-convex',.7),('nose/nose-hump-incr',.9),('nose/nose-point-down',.9),('nose/nose-scale-vert-incr',.5),('nose/nose-scale-depth-incr',.55),('nose/nose-nostrils-width-incr',.4),
 ('chin/chin-prominent-incr',.7),('chin/chin-prognathism-incr',.35),('chin/chin-triangle',.5),('chin/chin-width-decr',.3),('mouth/mouth-scale-horiz-incr',.55),('mouth/mouth-angles-down',.5),('mouth/mouth-lowerlip-volume-decr',.9),('mouth/mouth-upperlip-volume-decr',.9),('mouth/mouth-laugh-lines-in',.9),('mouth/mouth-trans-backward',.35),
 ('neck/neck-scale-horiz-decr',.5),('neck/neck-scale-depth-decr',.3),('forehead/forehead-temple-decr',.8),('forehead/forehead-nubian-incr',.2)]: tgt(p,w)
for p,w in [('cheek/@cheek-bones-incr',.9),('cheek/@cheek-volume-decr',1),('cheek/@cheek-inner-decr',.9),('eyes/@eye-bag-incr',.9),('eyes/@eye-bag-height-incr',.5),('eyes/@eye-push1-in',.7),('eyes/@eye-push2-in',.5),('eyes/@eye-corner2-down',.5),('eyes/@eye-eyefold-down',.5),('eyes/@eye-scale-incr',.25),('ears/@ear-scale-incr',.7),('ears/@ear-lobe-incr',.8)]: both(p,w)
base0=base.copy()
# --- skeleton
rig=json.load(open(W+'rig.json')); rr=gzip.open(W+'skin.bin.gz').read(); J=chunk(rr,rig['layout']['joints']).reshape(-1,4); WT=chunk(rr,rig['layout']['weights']).reshape(-1,4)
ends=lambda e:base0[rig['cubes'][e['cube']]].mean(0) if 'cube' in e else base0[e['mean']].mean(0)
ground=base0[rig['cubes']['joint-ground']].mean(0)[1]
bones=[{'n':b['name'],'p':b['parent'],'h':ends(b['head']),'t':ends(b['tail'])} for b in rig['bones']]; bi={b['n']:i for i,b in enumerate(bones)}
# --- morphs: open jaw, wide grin
sk=json.load(open(S+'mh/makehuman/data/rigs/default.mhskel')); mw=json.load(open(S+'mh/makehuman/data/rigs/default_weights.mhw'))['weights']
def desc(r): return [r]+[x for n,b in sk['bones'].items() if b['parent']==r for x in desc(n)]
jw=np.zeros(len(base))
for n in desc('jaw'):
    for i,w in mw.get(n,[]): jw[int(i)]+=w
jw=np.clip(jw,0,1); jh=base0[sk['joints'][sk['bones']['jaw']['head']]].mean(0)
def jaw(deg,dy):
    a=np.radians(deg); q=base0-jh; c,s=np.cos(a),np.sin(a); r=np.stack([q[:,0],q[:,1]*c-q[:,2]*s,q[:,1]*s+q[:,2]*c],1)+jh; r[:,1]-=dy
    return (r-base0)*jw[:,None]
m_jaw=jaw(27,.10)
base=np.zeros_like(base0)
for p,w in [('mouth/mouth-angles-up',1.6),('mouth/mouth-scale-horiz-incr',.9),('mouth/mouth-laugh-lines-out',.6)]: tgt(p,w)
both('cheek/@cheek-trans-up',.8); m_grin=base.copy()
# --- items bound to the body
def item(n,extra=0):
    d=json.load(open(W+f'items/{n}.json')); r=gzip.open(W+f'items/{n}.bin.gz').read(); l=d['layout']; g=lambda k:chunk(r,l[k])
    ref=g('refs').reshape(-1,3); w=g('weights').reshape(-1,3).astype(float); o=g('offsets').reshape(-1,3).astype(float)
    def fit(B):
        sc=np.array([abs(B[d['scale'][a][0]][i]-B[d['scale'][a][1]][i])/d['scale'][a][2] for i,a in enumerate('xyz')])
        return (B[ref]*w[:,:,None]).sum(1)+o*sc
    P=fit(base0); D1=fit(base0+m_jaw)-P; D2=fit(base0+m_grin)-P
    # skin weights from the three anchors
    acc=np.zeros((len(P),len(bones)))
    for k in range(3):
        for j in range(4): np.add.at(acc,(np.arange(len(P)),J[ref[:,k],j]),np.abs(w[:,k])*WT[ref[:,k],j])
    return dict(P=P,D1=D1,D2=D2,acc=acc,src=g('source'),uv=g('uv').reshape(-1,2),idx=g('indices').reshape(-1,3),delete=set(g('delete').tolist()))
def top4(acc):
    o=np.argsort(-acc,1)[:,:4]; w=np.take_along_axis(acc,o,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); return o,w
def normals(P,idx,weld):
    n=np.zeros_like(P); f=np.cross(P[idx[:,1]]-P[idx[:,0]],P[idx[:,2]]-P[idx[:,0]])
    for k in range(3): np.add.at(n,idx[:,k],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
body_acc=np.zeros((len(base0),len(bones)))
for j in range(4): np.add.at(body_acc,(np.arange(len(base0)),J[:,j]),WT[:,j])
bodyN=normals(base0,src[bidx],None)
subs=[]
def add(name,P,uv,idx,srcv,acc,N,D1=None,D2=None):
    """P,acc,N,D* are per source vertex; uv/idx per render vertex."""
    used,inv=np.unique(idx.ravel(),return_inverse=True); sv=srcv[used]; o,w=top4(acc[sv])
    z=np.zeros_like(P) ; subs.append(dict(name=name,pos=P[sv],nor=N[sv],uv=uv[used],idx=inv.reshape(-1,3),j=o,w=w,d1=(D1 if D1 is not None else z)[sv],d2=(D2 if D2 is not None else z)[sv]))
sweater=item('toigo_fisherman_sweater'); skirt=item('toigo_long_full_skirt'); shoes=item('toigo_mj_cloth_shoes'); hair=item('ponytail01'); eyes=item('low-poly'); teeth=item('teeth_front'); lash=item('eyelashes01')
hid=sweater['delete']|skirt['delete']|shoes['delete']
tri=src[bidx]; cen=base0[tri].mean(1); neckY=bones[bi['neck_01']]['h'][1]; 
keep=~np.array([any(v in hid for v in t) for t in tri])
# faces that no garment hides but that are under cloth anyway
arm=np.isin(body_acc.argmax(1),[i for b,i in bi.items() if any(k in b for k in('hand','index','middle','ring','pinky','thumb','lowerarm'))]); hd=np.isin(body_acc.argmax(1),[bi[k] for k in('head','neck_01','eye_l','eye_r')]); ft=np.isin(body_acc.argmax(1),[i for b,i in bi.items() if any(k in b for k in('calf','foot','ball'))])
show=(arm|hd|ft)[tri].any(1)|(cen[:,1]>neckY-.55)
keep&=show; isHead=hd[tri].all(1)&keep
# only the face/scalp island (mouth cavity etc. stay on the body texture)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_h=bidx[isHead]; _n=len(buv); _g=coo_matrix((np.ones(len(_h)*2),(np.r_[_h[:,0],_h[:,1]],np.r_[_h[:,1],_h[:,2]])),(_n,_n)); _,lab=connected_components(_g,False)
_big=np.bincount(lab[_h[:,0]]).argmax(); isHead&=(lab[bidx[:,0]]==_big)

np.savez(S+'granny_dbg.npz',base=base0,src=src,uv=buv,idx=bidx,isHead=isHead,keep=keep)
huv=buv[bidx[isHead]].reshape(-1,2); print('head uv',huv.min(0),huv.max(0))
if __name__=='__main__':
    # crop of the head in the skin texture
    u0,v0=np.floor(huv.min(0)*64)/64; u1,v1=np.ceil(huv.max(0)*64)/64; print(u0,v0,u1,v1)
    huvn=(buv-[u0,v0])/[u1-u0,v1-v0]
    add('head',base0,huvn,bidx[isHead],src,body_acc,bodyN,m_jaw,m_grin); add('body',base0,buv,bidx[keep&~isHead],src,body_acc,bodyN,m_jaw,m_grin)
    for n,it in [('eyes',eyes),('teeth',teeth),('lashes',lash),('hair',hair),('sweater',sweater),('skirt',skirt),('shoes',shoes)]:
        add(n,it['P'],it['uv'],it['idx'],it['src'],it['acc'],normals(it['P'],it['src'][it['idx']],None),it['D1'],it['D2'])
    for s in subs: print(s['name'],len(s['pos']),len(s['idx']),s['pos'].min(0).round(2),s['pos'].max(0).round(2))
    import pickle; pickle.dump(dict(subs=subs,bones=bones,ground=ground,crop=(u0,v0,u1,v1)),open(S+'granny.pkl','wb'))
    for k in('head','neck_01','spine_01','spine_03','pelvis','thigh_l','calf_l','foot_l','upperarm_l','lowerarm_l','hand_l','eye_l','eye_r'): print(k,bones[bi[k]]['h'].round(2))
    print('ground',ground)
