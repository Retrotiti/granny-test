"""Looks for holes in the house: from many places in each room, looks in every direction and lists where the eye sees nothing at all (black lines in the game).
usage: python check_holes.py [places per room, default 24] [directions, default 5000]"""
import sys,numpy as np
from scene import *
import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
NP_=int(sys.argv[1]) if len(sys.argv)>1 else 24; ND_=int(sys.argv[2]) if len(sys.argv)>2 else 5000
V_=[];I_=[];O=[];c=0
for a in parts: V_.append(a['p']);I_.append(a['i']+c);O+=[(a['prop']>=0 or a['m']=='velvet')]*len(a['i']);c+=len(a['p'])
for (z,m),(p,n,u,l,i) in H['pan'].items(): V_.append(p);I_.append(i+c);O+=[False]*len(i);c+=len(p)
V_=np.concatenate(V_);I_=np.concatenate(I_);N_=np.cross(V_[I_[:,1]]-V_[I_[:,0]],V_[I_[:,2]]-V_[I_[:,0]]); T_=BVHTree.FromPolygons(V_.tolist(),I_.tolist()); rg=np.random.default_rng(4)
def near(o,d,ax,c,a0,a1,y0,y1):   # does this look go through a window or a door?
    k=0 if ax=='x' else 2; t=(c-o[k])/(d[k] or 1e-9); h=o+d*t; return t>-.1 and a0-.03<h[2-k]<a1+.03 and y0-.03<h[1]<y1+.03
WIN=[(w[1],w[2],w[3]-w[7]/2,w[3]+w[7]/2,w[4]+w[6],w[4]+w[6]+w[8]) for w in WINDOWS]+[(d[1],d[2],d[3]-DW/2,d[3]+DW/2,d[4],d[4]+DH) for d in DOORS]+[('z',FRONT['z'],FRONT['x']-FRONT['w']/2,FRONT['x']+FRONT['w']/2,0,FRONT['h']+.42),('z',GDOOR['z'],GDOOR['x']-GDOOR['w']/2,GDOOR['x']+GDOOR['w']/2,YB,YB+GDOOR['h'])]
found={}
for z,r in RECT.items():
    for k in range(NP_):
        o=np.array([rg.uniform(r[0]+.3,r[1]-.3),r[4]+rg.choice([1.52,1.52,.82]),rg.uniform(r[2]+.3,r[3]-.3)])
        if z=='H' and k%4==0: o=np.array([rg.uniform(.3,1.),0,rg.uniform(2.7,6.4)]); o[1]=(6.6-o[2])*3/4.2+1.52
        if z=='A' and k%4==0: o=np.array([rg.uniform(.3,.8),0,rg.uniform(2.7,6.4)]); o[1]=-(o[2]-2.4)*2.9/4.2+1.5
        D=rg.normal(size=(ND_,3)); D/=np.linalg.norm(D,axis=1)[:,None]
        for d in D:
            q=Vector(o); dv=Vector(d); last=None; out=False
            for _ in range(30):
                h,n,i,t=T_.ray_cast(q,dv)
                if h is None: out=True; break
                if O[i] or N_[i]@d<0: break
                last=h; q=h+dv*1e-4
            if not out: continue
            # where the eye leaves the room
            lo=np.array([r[0],r[4],r[2]]); hi=np.array([r[1],r[5],r[3]]); tt=min(((hi[a] if d[a]>0 else lo[a])-o[a])/d[a] for a in range(3) if abs(d[a])>1e-9); e=o+d*max(tt,0)
            if last is not None and np.linalg.norm(np.array(last)-e)<.6: e=np.array(last)
            if any(near(o,d,*w) for w in WIN): continue
            g=(z,*np.round(e/.25).astype(int)); found.setdefault(g,[]).append((o,e,d))
L=sorted(found.items(),key=lambda a:-len(a[1])); big=sum(len(v)>2 for g,v in L); print(big,'holes;',sum(len(v) for g,v in L if len(v)<3),'single looks out of',NP_*ND_*len(RECT),'pass between two triangles')
for g,v in L[:30]: e=np.mean([b for a,b,d in v],0); len(v)>2 and print(g[0],len(v),'at',e.round(3),'seen from',v[0][0].round(2),'looking',v[0][2].round(2))
sys.exit(big>0)
