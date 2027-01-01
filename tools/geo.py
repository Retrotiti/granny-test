import numpy as np
class Buf:
    """Triangles of one (zone, material, kind)."""
    def __init__(s): s.p=[];s.n=[];s.u=[];s.l=[];s.i=[];s.c=0
    def add(s,p,n,u,i,l=None):
        p=np.asarray(p,float);s.p.append(p);s.n.append(np.asarray(n,float));s.u.append(np.asarray(u,float));s.l.append(np.zeros((len(p),2)) if l is None else np.asarray(l,float));s.i.append(np.asarray(i,int).reshape(-1,3)+s.c);s.c+=len(p)
    def get(s): return [np.concatenate(x) for x in(s.p,s.n,s.u,s.l,s.i)]
AX={'x':0,'y':1,'z':2}
def quadgrid(us,vs): 
    U,V=np.meshgrid(us,vs,indexing='ij'); n=len(vs); I=[]
    for a in range(len(us)-1):
        for b in range(n-1): I+=[(a*n+b,(a+1)*n+b,(a+1)*n+b+1),(a*n+b,(a+1)*n+b+1,a*n+b+1)]
    return U.ravel(),V.ravel(),np.array(I)
def box(buf,lo,hi,uvs=1.,bev=.006,seg=.45,grain=None,rot=None,center=None):
    """Bevelled box. uvs: metres per texture repeat. grain: axis along which texture V runs."""
    lo=np.array(lo,float);hi=np.array(hi,float);lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);b=min(bev,(hi-lo).min()*.3); s=hi-lo
    if grain is None: grain=int(np.argmax(s))
    P=[];N=[];U=[];I=[];c=0
    def put(p,n,i):
        nonlocal c
        p=np.asarray(p,float);n=np.asarray(n,float); d=int(np.argmax(np.abs(n.mean(0)))); o=[a for a in range(3) if a!=d]
        if grain in o: o=[a for a in o if a!=grain]+[grain]
        q=p+lo*.37; u=q[:,o]/uvs; P.append(p);N.append(n);U.append(u);I.append(np.asarray(i).reshape(-1,3)+c);c+=len(p)
    for d in range(3):
        o=[a for a in range(3) if a!=d]
        k=[np.linspace(lo[a]+b,hi[a]-b,max(2,int(np.ceil(s[a]/seg))+1)) for a in o]; A,B,i=quadgrid(k[0],k[1])
        for sg in(-1,1):
            p=np.zeros((len(A),3));p[:,o[0]]=A;p[:,o[1]]=B;p[:,d]=hi[d] if sg>0 else lo[d]; n=np.zeros((len(A),3));n[:,d]=sg
            f=(sg>0)==(d!=1); put(p,n,i if f else i[:,::-1])
    for d in range(3):   # edges along d
        o=[a for a in range(3) if a!=d]; k=np.linspace(lo[d]+b,hi[d]-b,max(2,int(np.ceil(s[d]/seg))+1))
        for s0 in(-1,1):
            for s1 in(-1,1):
                p=[];n=[]
                for t in k:
                    for w in(0,1):
                        q=np.zeros(3);q[d]=t;q[o[0]]=(hi[o[0]] if s0>0 else lo[o[0]])-(s0*b if w else 0);q[o[1]]=(hi[o[1]] if s1>0 else lo[o[1]])-(0 if w else s1*b);p.append(q);m=np.zeros(3);m[o[0]]=s0*(1 if not w else .35);m[o[1]]=s1*(1 if w else .35);n.append(m/np.linalg.norm(m))
                i=[]
                for t in range(len(k)-1): i+=[(2*t,2*t+1,2*t+3),(2*t,2*t+3,2*t+2)]
                i=np.array(i); a=np.cross(np.array(p[1])-p[0],np.array(p[3])-p[0]); put(p,n,i if a@(n[0]+n[1])>0 else i[:,::-1])
    P=np.concatenate(P);N=np.concatenate(N);U=np.concatenate(U);I=np.concatenate(I)
    if rot is not None:
        ce=(lo+hi)/2 if center is None else np.array(center); P=(P-ce)@rot.T+ce; N=N@rot.T
    buf.add(P,N,U,I)
def R(ax,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def tube(buf,pts,r,sides=10,uvs=.5,cap=True):
    """Round bar along points; r may be a list."""
    pts=np.array(pts,float);r=np.broadcast_to(np.asarray(r,float),(len(pts),)); d=np.gradient(pts,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9)
    up=np.array([0,1,0.]) if abs(d[0][1])<.9 else np.array([1.,0,0]); P=[];N=[];U=[];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for k in range(len(pts)):
        a=np.cross(up,d[k]);a/=np.linalg.norm(a);b=np.cross(d[k],a);up=b
        for j in range(sides+1): t=2*np.pi*j/sides;m=a*np.cos(t)+b*np.sin(t);P.append(pts[k]+m*r[k]);N.append(m);U.append((j/sides*2*np.pi*r.max()/uvs,L[k]/uvs))
    I=[];s=sides+1
    for k in range(len(pts)-1):
        for j in range(sides): a=k*s+j;I+=[(a,a+1,a+s+1),(a,a+s+1,a+s)]
    if cap:
        for k,sg in((0,-1),(len(pts)-1,1)):
            c=len(P);P.append(pts[k]);N.append(d[k]*sg);U.append((0,0))
            for j in range(sides+1): P.append(P[k*s+j]);N.append(d[k]*sg);U.append((np.cos(j),np.sin(j)))
            for j in range(sides): I.append((c,c+1+j,c+2+j) if sg>0 else (c,c+2+j,c+1+j))
    buf.add(P,N,U,I)
def lathe(buf,c,prof,sides=24,uvs=.5):
    """prof: list of (radius, y)."""
    prof=np.array(prof,float);P=[];N=[];U=[];t=np.gradient(prof,axis=0);s=sides+1
    for k,(r,y) in enumerate(prof):
        n=np.array([t[k][1],-t[k][0]]);n/=max(np.linalg.norm(n),1e-9)
        for j in range(s): a=2*np.pi*j/sides;P.append((c[0]+r*np.cos(a),c[1]+y,c[2]+r*np.sin(a)));N.append((n[0]*np.cos(a),n[1],n[0]*np.sin(a)));U.append((j/sides,y/uvs))
    I=[]
    for k in range(len(prof)-1):
        for j in range(sides): a=k*s+j;I+=[(a,a+s,a+s+1),(a,a+s+1,a+1)]
    buf.add(P,N,U,I)
