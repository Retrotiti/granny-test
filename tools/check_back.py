"""Looks for surfaces turned the wrong way round: the player sees their back, which is not drawn, and looks through them (the cloth of the large table).
usage: python3 tools/check_back.py"""
import sys,numpy as np
from wd import House
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
H=House(); W=H.W; V,M=[],[]
for L in(W['stat'],W['pan']):
    for d in L: V.append(H.pos(d)[H.idx(d)]); M+=[(d['z'],d['m'].split('|')[0])]*(d['ni']//3)
V=np.concatenate(V); sc=EmbreeScene(); TriangleMesh(sc,V.astype('f4')); G=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-12); rng=np.random.default_rng(2); hit={}; A=np.linspace(0,2*np.pi,12,endpoint=False); R=np.c_[np.cos(A),0*A,np.sin(A)]; tot=0
def cast(o,r): f=sc.run(o.astype('f4'),r.astype('f4'),output=1); return f['primID'],f['tfar']
for z,(x0,x1,z0,z1,y0,y1) in W['plan']['rect'].items():
    e=np.array([(x,y0+h,q) for x in np.arange(x0+.3,x1-.2,.6) for q in np.arange(z0+.3,z1-.2,.6) for h in(.85,1.52)]); d=np.array([cast(e,np.tile(r,(len(e),1)))[1] for r in R]).min(0); up=cast(e,np.tile([0,1.,0],(len(e),1)))[1]; e=e[(d>.25)&(up>y1-e[:,1]-.35)]
    for o in e:
        r=rng.standard_normal((900,3)); r/=np.linalg.norm(r,axis=1,keepdims=True); k,t=cast(np.tile(o,(900,1)),r); ok=(k>=0)&(k<len(G))&(t<9); k,t,r=k[ok],t[ok],r[ok]; tot+=len(k); b=(G[k]*r).sum(1)>.12
        for i,q in zip(k[b],(o+r*t[:,None])[b]): hit.setdefault((int(z),)+M[i],[]).append(q)
print(tot,'looks')
for m,q in sorted(hit.items(),key=lambda a:-len(a[1])): q=np.array(q); print('%5d  from room %-2d  in %-2d %-34s %s .. %s'%(len(q),*m,q.min(0).round(2).tolist(),q.max(0).round(2).tolist()))
