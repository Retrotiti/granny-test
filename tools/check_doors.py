"""The 17 doors, turning: does one of them enter a wall, a moulding or a piece of furniture, and from which angle?   python3 tools/check_doors.py [-v]
Same movement as turn() in main.js: each door turns around an axis that lies on the face of its frame (HINGE metres from the middle of the wall), up to SWING degrees. The door of the cellar stairs
stands right against a wall: it is a little narrower (NARROW: how far its edge is moved, scale) and stops at a right angle."""
import numpy as np, sys
from wd import House
H=House(); W=H.W; P=W['plan']; DW=P['DW']; HINGE=.104; OPEN=[88 if d[0]=='D7' else 98.5 for d in P['doors']]; NARROW={'D7':(.032,.967)}
leaf=[(np.array(d['pl']),np.array(d['pl'])+np.array(d['pr']),d['m']) for d in W['dyn']['door']]
def turns():
    """place when shut, angle when shut, sense, side it opens to: as in buildDyn()"""
    for i,(n,ax,c,a,y,za,zb,h,dr) in enumerate(P['doors']):
        w=DW/2-.006; p=np.array([c,y,a+h*w] if ax=='x' else [a+h*w,y,c]); base=(-np.pi/2 if h<0 else np.pi/2) if ax=='x' else (0 if h<0 else np.pi); th=base+.5
        if n in NARROW: p=p+[NARROW[n][0],0,0]
        yield i,n,p,base,1 if ((np.cos(th) if ax=='x' else -np.sin(th))*dr>0) else -1,np.array([dr,0,0] if ax=='x' else [0,0,dr],float)
def place(p,base,sg,n,a):
    t=sg*a; c,s=np.cos(t),np.sin(t); v=-HINGE*n; return p+HINGE*n+np.array([v[0]*c+v[2]*s,0,-v[0]*s+v[2]*c]),base+t
def around(p):
    o=[]
    for k,s in enumerate(W['stat']):
        lo=np.array(s['pl']); hi=lo+np.array(s['pr'])
        if (hi<p-[1.3,.05,1.3]).any() or (lo>p+[1.3,2.1,1.3]).any(): continue
        t=H.pos(s)[H.idx(s)]; b=(t.max(1)>p-[1.3,-.02,1.3]).all(1)&(t.min(1)<p+[1.3,2.1,1.3]).all(1)
        if b.any(): o.append((t[b],np.full(b.sum(),k)))
    return np.concatenate([a for a,_ in o]),np.concatenate([b for _,b in o])
def cross(t,lo,hi):
    "which triangles really cut the box lo..hi (separating axes)"
    m,e=(lo+hi)/2,(hi-lo)/2; t=t-m; ok=((t.min(1)<=e)&(t.max(1)>=-e)).all(1); E=[t[:,1]-t[:,0],t[:,2]-t[:,1],t[:,0]-t[:,2]]
    for a in [np.cross(E[0],E[1])]+[np.cross(np.eye(3)[j],q) for q in E for j in range(3)]:
        d=np.einsum('nkj,nj->nk',t,a); r=(np.abs(a)*e).sum(1); ok&=(d.min(1)<=r)&(d.max(1)>=-r)
    return ok
def touch(T,p,th,wide=1.):
    c,s=np.cos(th),np.sin(th); v=T-p; l=np.stack([v[...,0]*c-v[...,2]*s,v[...,1],v[...,0]*s+v[...,2]*c],-1); k=np.zeros(len(T),bool)
    for lo,hi,m in leaf: k|=cross(l,lo*[wide,1,1]+[.004,.012,.003],hi*[wide,1,1]-[.009,.004,.003])  # 9 mm: the play between a door and its frame
    return k
def limit(full=98.5,step=1.5):
    for i,n,p,base,sg,nn in turns():
        T,K=around(p); hit=None
        for a in np.arange(3,full+.01,step):
            k=touch(T,*place(p,base,sg,nn,np.radians(a)),wide=NARROW.get(n,(0,1.))[1])
            if k.any(): s=W['stat'][K[k][0]]; hit=(a,sorted({W['stat'][j]['m'].split('|')[0]+(' (meuble %s)'%W['stat'][j]['mv'] if 'mv' in W['stat'][j] else '') for j in K[k]}),s['z'],int(k.sum())); break
        yield i,n,hit
if __name__=='__main__':
    bad=0
    for i,n,h in limit():
        ok=not h or h[0]>OPEN[i]; bad+=not ok
        if h or '-v' in sys.argv: print('ok    ' if ok else 'ECHEC ',n,f'ouverte de {OPEN[i]:.0f} degres :',f"touche {', '.join(h[1])} de la piece {h[2]} a partir de {h[0]:.0f} degres" if h else 'libre')
    print(bad,'porte(s) qui entrent dans quelque chose'); raise SystemExit(bool(bad))
