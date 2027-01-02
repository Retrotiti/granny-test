"""Changes made to the finished house without calculating it all again (the work/ folder is not needed). Each one is done once; its name is kept in world.json.
After a complete rebuild (export.py), run it again: it is the last step.
usage: python3 tools/patch.py [again <name>]"""
import sys,numpy as np
from wd import House
from geo import Buf
import car as CAR
H=House(); W=H.W; P=W['plan']; done=W.setdefault('patch',[]); SX,T=P['SX'],P['T']; YB,YBC=-2.9,-.25
if len(sys.argv)>2 and sys.argv[1]=='again' and sys.argv[2] in done: done.remove(sys.argv[2])
def step(f):
    if f.__name__ in done: return
    f(); done.append(f.__name__); print('done:',f.__name__)
def find(z,m): return [d for d in W['stat'] if d['z']==z and d['m']==m and 'mv' not in d]
@step
def murs():   # the two ends of the wall along the cellar stairs had no thickness: one saw through the corner
    d=find(6,'@plA')[0]; p,n,u,i,l=H.pos(d),H.nor(d),H.uv(d),H.idx(d),H.light(d)
    def cap(pts,nn,lamp=1):
        nonlocal p,n,u,i,l
        q=np.array(pts,float); nn=np.array(nn,float); g=np.cross(q[1]-q[0],q[2]-q[0]); t=np.array([(0,1,2),(0,2,3)]); t=t if g@nn>0 else t[:,::-1]; o=[a for a in range(3) if abs(nn[a])<.9]
        k=[int(np.argmin(((p-a)**2).sum(1)+.4*(1-np.clip(n@np.array((1.,0,0)),0,1)))) for a in q]; i=np.r_[i,t+len(p)]; e=l[k].copy(); e[:,0]=e[:,0]*lamp; e[:,1]=e[:,1]*(.68 if not lamp else 1); l=np.r_[l,e]; p=np.r_[p,q]; n=np.r_[n,np.tile(nn,(4,1))]; u=np.r_[u,q[:,o]/2.6]
    cap([(SX,YB,2.33),(SX,YB,2.4),(SX,YBC,2.4),(SX,YBC,2.33)],(1,0,0)); cap([(SX-T,YB,6.6),(SX,YB,6.6),(SX,YBC,6.6),(SX-T,YBC,6.6)],(0,0,1),0); H.put(d,p,n,u,i,l)
@step
def serviettes():   # rail and second towel of the bathroom: clear of the door of Mamie's room
    for m,a,b,dz in(('@brass',2.05,3.35,-.46),('@linen',2.7,3.2,-1.04)):
        n=0
        for d in find(10,m):
            p=H.pos(d); s=(p[:,0]<10.2)&(p[:,1]>3.5)&(p[:,1]<4.4)&(p[:,2]>a)&(p[:,2]<b); n+=s.sum(); q=p.copy(); q[s,2]+=dz
            if s.any(): H.put(d,q)
        assert n>20,(m,n)
@step
def voiture():   # the car without its cover
    W['stat']=[d for d in W['stat'] if not d['m'].startswith('covered_car')]; [W['mats'].pop(k) for k in list(W['mats']) if k.startswith('covered_car')]
    c=next(c for c in P['cols'] if c[0]==6 and c[7] in('covered_car','voiture')); d=W['cast']['6'] if '6' in W['cast'] else W['cast'][6]; p,i=H.pos(d),H.idx(d); m=p[i].mean(1); s=(m[:,0]>c[1]-.05)&(m[:,0]<c[4]+.05)&(m[:,2]>c[3]-.05)&(m[:,2]<c[6]+.05)&(m[:,1]>YB+.03)&(m[:,1]<-1.3); print('shadow of the cover:',int(s.sum()),'triangles'); us,inv=np.unique(i[~s],return_inverse=True); H.put(d,p[us],i=inv.reshape(-1,3))
    for n,(m,t,rf,me) in CAR.MATS.items(): W['mats']['@'+n]=dict(W['mats']['@'+m],tint=list(t),rf=rf,metal=me)
    W['mats']['@verre']=dict(d=None,n=None,r=None,tint=[1,1,1],rf=1,metal=None,k='glass'); D={}
    def dyn(n): D[n]={}; return lambda m:D[n].setdefault(m,Buf())
    CAR.car(dyn)
    for n,ms in D.items():
        W['dyn'][n]=[]
        for m,b in ms.items(): p,nn,u,l,i=b.get(); W['dyn'][n].append(H.put(dict(m='@'+m),p,nn,u,i))
    c[7]='voiture'; import layout as L; h=next(h for h in L.HIDES if h[0]=='h7'); k=next(j for j,q in enumerate(P['hides']) if q[0]=='h7'); P['hides'][k]=['h7',6,*[list(x) if isinstance(x,tuple) else x for x in h[2:]]]; P['live']['car']=L.LIVE['car']
H.save()
