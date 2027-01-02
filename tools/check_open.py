"""Two pieces of furniture opened together must not cross (doors, drawers), and none may cross a curtain.   python3 tools/check_open.py"""
import numpy as np
from wd import House
from scipy.spatial import cKDTree
H=House(); W=H.W; mv=W['plan']['mv']
def samp(p,i,step=.012):
    a,b,c=p[i[:,0]],p[i[:,1]],p[i[:,2]]; n=np.ceil(np.maximum.reduce([np.linalg.norm(a-b,axis=1),np.linalg.norm(b-c,axis=1),np.linalg.norm(c-a,axis=1)])/step).astype(int).clip(1,70); o=[]
    for k in np.unique(n):
        s=n==k; g=np.array([(u/k,v/k) for u in range(k+1) for v in range(k+1-u)]); o.append((a[s][:,None]*(1-g.sum(1))[None,:,None]+b[s][:,None]*g[:,0][None,:,None]+c[s][:,None]*g[:,1][None,:,None]).reshape(-1,3))
    return np.concatenate(o)
def moved(k,q,a):
    m=mv[k]; r=np.radians(m['rot'])
    if m['kind']=='slide': return q+np.array([np.sin(r),0,np.cos(r)])*m['amt']*a
    if m['kind']!='turn': return None
    t=np.radians(m['amt']*a); c,s=np.cos(t),np.sin(t); v=q-m['piv']; return np.c_[c*v[:,0]+s*v[:,2],v[:,1],-s*v[:,0]+c*v[:,2]]+m['piv']
def pieces():
    for k in range(len(mv)):
        P=[samp(H.pos(d),H.idx(d)) for d in W['stat'] if d.get('mv')==k]
        if P: yield k,np.concatenate(P)
def crossings(): 
    P=dict(pieces()); O={k:moved(k,q,1.) for k,q in P.items()}; O={k:q for k,q in O.items() if q is not None}; out=[]
    near=lambda a,b: int((cKDTree(a).query(b,distance_upper_bound=.008)[0]<.008).sum()) if ((a.max(0)>b.min(0))&(a.min(0)<b.max(0))).all() else 0
    for k in O:
        for j in O:
            if j>k and mv[j]['z']==mv[k]['z']:
                n=near(O[k],O[j]); 
                if n: out.append((k,j,n))
        for d in W['stat']:
            if d['z']==mv[k]['z'] and d['m']=='@velvet':
                c=samp(H.pos(d),H.idx(d),.03); n=max(near(moved(k,P[k],a),c) for a in(.5,.75,1.))
                if n: out.append((k,'curtain',n))
    return out
if __name__=='__main__':
    C=crossings()
    for k,j,n in C: print('cross',k,mv[k]['name'],mv[k]['piv'],'/',j,mv[j]['name'] if j!='curtain' else '',n)
    print(len(C),'crossings'); raise SystemExit(bool(C))
