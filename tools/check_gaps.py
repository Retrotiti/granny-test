"""Looks for slits between the walls in the finished house (game/data), exactly as the game draws it: walls, mouldings and stairs have only one side,
so the eye that meets their back sees through them. Looks from everywhere the player can stand, standing and crouched.
usage: python3 tools/check_gaps.py [looks per place, default 3000]       needs numpy and embreex"""
import sys,numpy as np
from wd import House
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
ND=int(sys.argv[1]) if len(sys.argv)>1 else 3000; H=House(); W=H.W; P=W['plan']; V=[];I=[];TWO=[];NAME=[];SHELL=[];c=0
for d in W['stat']+W['pan']:
    k=W['mats'][d['m']].get('k')
    if k: continue
    p=H.pos(d); i=H.idx(d); V.append(p); I.append(i+c); c+=len(p); TWO+=[('|' in d['m'] or d['m'] in('@velvet','@linen','@enamel'))]*len(i); SHELL+=[d in W['pan'] or d['m'] in('@plA','@wpH','@wains','@ceilA')]*len(i); NAME+=[f"{P['names'][d['z']]} {d['m']} #{d['z']}"]*len(i)
V=np.concatenate(V); I=np.concatenate(I); TWO=np.array(TWO); SHELL=np.array(SHELL); N=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); SC=rs.EmbreeScene(); TriangleMesh(SC,V[I].astype(np.float32))
DW,DH=P['DW'],P['DH']; F=P['front']; G=P['gdoor']
# looks that leave by a window, or by a door (its leaf and frame move: they are not in the lists above)
OPEN=[(w[1],w[2],w[3]-w[7]/2,w[3]+w[7]/2,w[4]+w[6],w[4]+w[6]+w[8]) for w in P['windows']]+[('z',F['z'],F['x']-F['w']/2,F['x']+F['w']/2,0,F['h']+.42),('z',G['z'],G['x']-G['w']/2,G['x']+G['w']/2,-2.9,-2.9+G['h']),('z',0,P['chute']['x']-.31,P['chute']['x']+.31,P['chute']['y'],P['chute']['y']+.62)]
def outside(o,d):
    r=np.zeros(len(o),bool)
    for ax,c_,a0,a1,y0,y1 in OPEN:
        k=0 if ax=='x' else 2
        with np.errstate(all='ignore'): t=(c_-o[:,k])/d[:,k]; h=o+d*t[:,None]
        r|=(t>0)&(h[:,2-k]>a0-.05)&(h[:,2-k]<a1+.05)&(h[:,1]>y0-.05)&(h[:,1]<y1+.05)
    return r
def inside(x,z,y):
    return not any(a[1]-.08<x<a[4]+.08 and a[3]-.08<z<a[6]+.08 and a[2]<y<a[5]+.1 for a in P['cols']) and not any(a[1]-.08<x<a[2]+.08 and a[5]-.08<z<a[6]+.08 and a[3]<y<a[4]+.1 for a in P['extra'])
rg=np.random.default_rng(2); eyes=[]; ez=[]
for z,r in P['rect'].items():
    for x in np.arange(r[0]+.32,r[1]-.3,.62):
        for q in np.arange(r[2]+.32,r[3]-.3,.62):
            for h in(1.52,.82):
                if x<1.2 and 2.2<q<6.8:
                    if r[4]==0: y=(6.6-q)/4.2*3
                    elif r[4]<0: y=-(q-2.4)/4.2*2.9
                    else: continue
                    y=max(min(y,3),-2.9); eyes.append((min(x,.75),y+h,q)); ez.append(int(z)); continue
                if inside(x,q,r[4]+h): eyes.append((x,r[4]+h,q)); ez.append(int(z))
# and close to every door, where slits show best
for D in P['doors']:
    for s in(-1,1):
        for off in(.35,.8):
            for al in(-.6,0,.6):
                for h in(1.52,.82):
                    c0,a0=D[2]+s*off,D[3]+al; x,q=(c0,a0) if D[1]=='x' else (a0,c0); zz=next((int(z) for z,r in P['rect'].items() if r[4]==D[4] and r[0]+.1<x<r[1]-.1 and r[2]+.1<q<r[3]-.1),None)
                    if zz is not None and D[0]!='D7' and inside(x,q,D[4]+h): eyes.append((x,D[4]+h,q)); ez.append(zz)
eyes=np.array(eyes); print(len(eyes),'places'); found=[]; same=lambda a,b:a==b or {a,b}=={1,3}
DO=[(D[1],D[2],D[3]-DW/2,D[3]+DW/2,D[4],D[4]+DH) for D in P['doors']]+[('z',2.4,0,1.15,-2.95,2.1),('x',1.1,2.3,6.7,-.3,3.9)]
ZT=np.array([int(n.split('#')[1]) for n in NAME])
def through(o,d,t):
    r=np.zeros(len(o),bool)
    for ax,c_,a0,a1,y0,y1 in DO:
        k=0 if ax=='x' else 2
        with np.errstate(all='ignore'): u=(c_-o[:,k])/d[:,k]; h=o+d*u[:,None]
        r|=(u>0)&(u<t+.2)&(h[:,2-k]>a0-.02)&(h[:,2-k]<a1+.02)&(h[:,1]>y0-.02)&(h[:,1]<y1+.02)
    return r
for e,z in zip(eyes,ez):
    d=rg.normal(size=(ND,3)); d[:,1]*=.75; d/=np.linalg.norm(d,axis=1)[:,None]; o=np.repeat(e[None],ND,0); T=np.zeros(ND); first=np.full(ND,np.nan); end=np.full(ND,-2); live=np.arange(ND)
    for _ in range(14):
        if not len(live): break
        h=SC.run((o[live]+d[live]*T[live,None]).astype(np.float32),d[live].astype(np.float32),output=1); k=h['primID']; miss=k<0; back=~miss&~TWO[k]&((N[k]*d[live]).sum(1)>0); end[live[miss]]=-1; ok=~miss&~back; end[live[ok]]=k[ok]; T[live[~miss]]+=h['tfar'][~miss]; m=back&SHELL[k]&np.isnan(first[live]); first[live[m]]=T[live[m]]; T[live[back]]+=2e-4; live=live[back]
    wb=~np.isnan(first); q_=e+d*T[:,None]; step_=(q_[:,0]<P['SX'])&(q_[:,2]>2.35)&(q_[:,2]<6.65)&(z==6)   # underside of the main stairs, flush with the slope
    out=(end==-1)|((end>=0)&~np.array([same(z,a) for a in ZT[end]]))|wb; bad=out&~(step_&~wb)&~outside(o,d)&(wb|~through(o,d,np.where(end==-1,99,T)))
    # where the look leaves the room
    r=np.array(P['rect'][str(z)]); lo,hi=r[[0,4,2]],r[[1,5,3]]
    for j in np.where(bad)[0]:
        if wb[j]: found.append((*(e+d[j]*first[j]),*e,end[j],z)); continue
        tt=min(max((hi[a] if d[j,a]>0 else lo[a])-e[a],-9) / d[j,a] if d[j,a]>0 else (lo[a]-e[a])/d[j,a] for a in range(3)); found.append((*(e+d[j]*max(tt,0)),*e,end[j],z))
found=np.array(found).reshape(-1,8); print(len(found),'looks leave the room, out of',len(eyes)*ND)
key=np.c_[found[:,7].astype(int),np.round(found[:,:3]/.35).astype(int)]; u,inv,n=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
for j in np.argsort(-n)[:30]:
    if n[j]<3: break
    f=found[inv==j]; b=int(f[0,6]); print(n[j],P['names'][int(f[0,7])],'at',f[:,:3].mean(0).round(2),'+-',f[:,:3].std(0).round(3),'from',f[0,3:6].round(2),'sees',NAME[b] if b>=0 else 'nothing')
big=int((n>2).sum()); print(big,'slits;',int(n[n<3].sum()),'single looks pass between two triangles'); sys.exit(big>0)
