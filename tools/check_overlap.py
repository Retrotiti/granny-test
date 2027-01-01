"""Finds surfaces lying exactly on top of each other (they flicker when the camera moves). Exits with 1 if any is found.
Only places that a player can really see are kept: a clear line from one of many points of view spread over the rooms.
usage: python check_overlap.py [smallest area in cm2, default 30]"""
import sys,gzip,json,numpy as np
import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
from paths import ROOT
G=.01; EPS=.0004; MIN=float(sys.argv[1]) if len(sys.argv)>1 else 30.
EYE=[0]
def load():
    W=json.load(open(ROOT+'game/data/world.json')); b=gzip.decompress(open(ROOT+'game/data/world.bin','rb').read()); T=[]
    for k,d in enumerate(W['stat']+W['pan']):
        if W['mats'][d['m']].get('k') in('glass','bulb','flame'): continue
        p=np.frombuffer(b,'<u2',d['nv']*4,d['p']).reshape(-1,4)[:,:3]/65535*np.array(d['pr'])+np.array(d['pl']); i=np.frombuffer(b,'<u4' if d['nv']>65535 else '<u2',d['ni'],d['i']).reshape(-1,3); n=np.frombuffer(b,'i1',d['nv']*4,d['n']).reshape(-1,4)[:,:3]/127.
        T.append((W['plan']['names'][d['z']],d['m'],p[i].astype(float),n[i].mean(1)))
    return T
def run(quiet=False):
    T=load(); tri=np.concatenate([t[2] for t in T]); src=np.concatenate([np.full(len(t[2]),k) for k,t in enumerate(T)]); n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); a=np.linalg.norm(n,axis=1)/2; n/=np.maximum(a[:,None]*2,1e-12); hits=[]; BV=BVHTree.FromPolygons(tri.reshape(-1,3).tolist(),np.arange(len(tri)*3).reshape(-1,3).tolist())
    plan=json.load(open(ROOT+'game/data/world.json'))['plan']; rg=np.random.default_rng(3); ey=[]
    for z,(x0,x1,z0,z1,y0,y1) in {k:v[:6] for k,v in plan['rect'].items()}.items():
        for h in(.75,1.52): m=int((x1-x0)*(z1-z0)*9); ey.append(np.c_[rg.uniform(x0+.35,x1-.35,m),np.full(m,y0+h),rg.uniform(z0+.35,z1-.35,m)])
    st=np.linspace(0,1,60); [ey.append(np.c_[np.full(60,x),y0+st*dy+h,6.6-4.2*st if dy>0 else 2.4+4.2*st]) for x in(.4,.6,.8) for h in(.75,1.52) for y0,dy in((0,3.),(0,-2.9))]; ey=np.concatenate(ey)
    def seen_(ax,sg,c,o,cells,lo):
        r=np.zeros(len(cells),bool); pick=np.arange(len(cells)) if len(cells)<=60 else rg.choice(len(cells),60,replace=False)
        for k in pick:
            i,j=cells[k]; q=np.zeros(3); q[ax]=c+sg*.002; q[o[0]]=(i+.5)*G+lo[0]; q[o[1]]=(j+.5)*G+lo[1]; v=ey-q; d=np.linalg.norm(v,axis=1); E_=np.where((v[:,ax]*sg>.05*d)&(d<7))[0]
            hit=0
            for e in rg.choice(E_,min(len(E_),90),replace=False) if len(E_) else []:
                if BV.ray_cast(Vector(q),Vector(v[e]/d[e]),float(d[e]))[0] is None:
                    hit+=1; EYE[:]=[ey[e].round(2).tolist()]
                    if hit>2: r[k]=True; break   # three clear lines: one alone can slip between two triangles
        return r,len(cells)/max(len(pick),1)
    for ax in range(3):
        o=[q for q in range(3) if q!=ax]
        for sg in(-1,1):
            s=np.where((n[:,ax]*sg>.9995)&(a>2e-5))[0]; c=tri[s][:,:,ax].mean(1); od=np.argsort(c); s=s[od]; c=c[od]; cut=np.where(np.diff(c)>EPS)[0]+1
            for grp in np.split(np.arange(len(s)),cut):
                if len(grp)<2: continue
                q=tri[s[grp]][:,:,o]; lo=q.min((0,1)); w=np.ceil((q.max((0,1))-lo)/G).astype(int)+1; seen={}
                for t,tt in zip(q,s[grp]):
                    l=np.floor((t.min(0)-lo)/G).astype(int); h=np.ceil((t.max(0)-lo)/G).astype(int)+1; X,Y=np.meshgrid((np.arange(l[0],h[0])+.5)*G+lo[0],(np.arange(l[1],h[1])+.5)*G+lo[1],indexing='ij'); d1=t[1]-t[0];d2=t[2]-t[0]; det=d1[0]*d2[1]-d1[1]*d2[0]
                    if abs(det)<1e-9: continue
                    u=((X-t[0,0])*d2[1]-(Y-t[0,1])*d2[0])/det; v=((Y-t[0,1])*d1[0]-(X-t[0,0])*d1[1])/det; ok=(u>1e-6)&(v>1e-6)&(u+v<1-1e-6)
                    for i,j in np.argwhere(ok): seen.setdefault((l[0]+i,l[1]+j),[]).append(tt)
                pairs={}
                for cell,L in seen.items():
                    if len(L)>1:
                        k=tuple(sorted({int(src[x]) for x in L})); k=k if len(k)>1 else (k[0],k[0]); pairs.setdefault(k,[]).append(cell)
                for k,C in pairs.items():
                    C=np.array(C)
                    if len(C)*G*G*1e4<MIN: continue
                    vis,f=seen_(ax,sg,float(c[grp].mean()),o,C,lo); C=C[vis]; ar=len(C)*f*G*G*1e4
                    if ar>=MIN: hits.append((ar,'xyz'[ax]+'+-'[sg<0],float(c[grp].mean()),[T[x][0]+' '+T[x][1].split('|')[-1] for x in k]+([str(EYE[0])] if 'eye' in sys.argv else []),'xyz'[o[0]]+'xyz'[o[1]],(C.min(0)*G+lo).round(2).tolist(),((C.max(0)+1)*G+lo).round(2).tolist()))
    hits.sort(key=lambda h:-h[0])
    if not quiet:
        for h in hits[:120]: print(f'{h[0]:8.0f} cm2  {h[1]} at {h[2]:6.3f}  {" / ".join(h[3])}  {h[4]} {h[5]}..{h[6]}')
        print(len(hits),'overlaps,',round(sum(h[0] for h in hits)),'cm2')
    return hits
if __name__=='__main__': sys.exit(1 if run() else 0)
