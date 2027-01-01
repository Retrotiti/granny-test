"""Sculpts and paints both faces. Everything is drawn in one shared set of coordinates (the neutral face), then baked to the head's texture."""
from mamie import *
import cv2,numba as nb
from scipy import ndimage as ndi
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
from PIL import Image
RES=2048
f=fface; us,inv=np.unique(QF[f],return_inverse=True); F0=inv.reshape(-1,4); Ft=QT[f]; lips=None
P1,U1,F1,Ft1,_=cc(F0,Ft,len(us),len(VT)); P2_,U2_,F2,Ft2,_=cc(F1,Ft1,P1.shape[0],U1.shape[0]); P2=P2_@P1; U2=U2_@U1
# new uv: the face gets most of the picture, the scalp little
uv0=VT; hu=VT[np.unique(Ft)]; lo,hi=hu.min(0),hu.max(0)
def warp(x,c,w,k): # denser around c
    t=np.linspace(0,1,2001); d=1+k*np.exp(-((t-c)/w)**4); g=np.concatenate([[0],np.cumsum((d[1:]+d[:-1])/2)]); return np.interp(x,t,g/g[-1])
def newuv(u): q=(u-lo)/(hi-lo); return np.stack([warp(q[:,0],.56,.27,2.6),warp(q[:,1],.5,.15,3.2)],1)*.985+.0075
uvL1=newuv(U1@VT); uvL2=newuv(U2@VT)
@nb.njit(cache=True)
def raster(uv,ut,attr,at,n):
    im=np.zeros((n,n,attr.shape[1]),np.float32); m=np.zeros((n,n),np.bool_)
    for q in range(len(ut)):
        a=ut[q,0];b=ut[q,1];c=ut[q,2]; ax=uv[a,0]*n-.5;ay=(1-uv[a,1])*n-.5;bx=uv[b,0]*n-.5;by=(1-uv[b,1])*n-.5;cx=uv[c,0]*n-.5;cy=(1-uv[c,1])*n-.5
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(np.floor(min(ay,by,cy)))),min(n-1,int(np.ceil(max(ay,by,cy))))+1):
            for x in range(max(0,int(np.floor(min(ax,bx,cx)))),min(n-1,int(np.ceil(max(ax,bx,cx))))+1):
                w0=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; w1=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; w2=1-w0-w1
                if w0>=-.03 and w1>=-.03 and w2>=-.03:
                    m[y,x]=True
                    for k in range(attr.shape[1]): im[y,x,k]=w0*attr[at[q,0],k]+w1*attr[at[q,1],k]+w2*attr[at[q,2],k]
    return im,m
def fill(im,m): ix=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); return im[ix[0],ix[1]]
def bake(attr,n=RES): return raster(uvL2,tri(Ft2),attr.astype(np.float64),tri(F2),n)
n2=P2@N[us]; nn2=normals(n2,F2); pm,mask=bake(np.c_[n2,nn2]); pm=fill(pm,mask)
ou,_=raster(uvL2,tri(Ft2),U2@VT,tri(Ft2),RES); ou=fill(ou,mask)   # where each texel was in the old picture
X,Y,Z=pm[...,0],pm[...,1],pm[...,2]; aX=np.abs(X); NX,NY,NZ=pm[...,3],pm[...,4],pm[...,5]
# --- the drawing sheet: the neutral head unrolled on a cylinder
CZ,CR,K=.45,1.0,1000; SW,SH=3600,2500; Y0=7.05
def sheet(x,y,z): return (np.arctan2(x,z-CZ)*CR*K+SW/2,(Y0-y)*K)
mx,my_=sheet(X,Y,Z); mx=mx.astype(np.float32); my_=my_.astype(np.float32)
def take(c): return cv2.remap(c.astype(np.float32),mx,my_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
fr=(n2[:,2]>.6)&(nn2[:,2]>-.05); zof=LinearNDInterpolator(n2[fr][:,:2],n2[fr][:,2]); zon=NearestNDInterpolator(n2[fr][:,:2],n2[fr][:,2])
def on(x,y):
    x=np.clip(x,-.70,.70); z=zof(x,y); z=np.where(np.isnan(z),zon(x,y),z); return np.stack(sheet(np.asarray(x),np.asarray(y),z),-1)
@nb.njit(cache=True)
def splat(im,p,w,a):
    H,W=im.shape
    for i in range(len(p)):
        r=w[i]*2.6+1
        for y in range(max(0,int(p[i,1]-r)),min(H,int(p[i,1]+r)+2)):
            for x in range(max(0,int(p[i,0]-r)),min(W,int(p[i,0]+r)+2)):
                v=a[i]*np.exp(-((x-p[i,0])**2+(y-p[i,1])**2)/(w[i]*w[i]))
                if v>im[y,x]: im[y,x]=v
def curve(pts,n=60):
    p=np.asarray(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]; m=len(p)-3
    for i in range(m):
        t=np.linspace(0,1,max(2,n//m),endpoint=i==m-1)[:,None]; a,b,c,d=p[i:i+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
R_=np.random.default_rng(5)
def wob(n,a,f): # smooth random wobble
    k=max(2,int(f)); return np.interp(np.linspace(0,1,n),np.linspace(0,1,k+2),R_.normal(0,a,k+2))
def stroke(im,pts,w,a,taper=(.25,.35),jit=.004,both=True,sheetpts=False,side=None):
    """w in units (half width), a strength 0-1"""
    for s in ((1,-1) if both else (1,)):
        if side and s!=side: continue
        q=np.asarray(pts,float).copy(); q[:,0]*=s; c=curve(q,80); c[:,0]+=wob(len(c),jit,6); c[:,1]+=wob(len(c),jit,6); p=c if sheetpts else on(c[:,0],c[:,1])
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(4,int(L[-1]/1.0)); t=np.linspace(0,1,n); p=np.stack([np.interp(t*L[-1],L,p[:,k]) for k in(0,1)],1)
        tp=SS(0,taper[0],t)*SS(0,taper[1],1-t) if taper[0] and taper[1] else (SS(0,taper[1],1-t) if taper[1] else np.ones(n)); am=a*tp*(.8+.2*np.sin(t*9+R_.random()*6)+wob(n,.08,8)); splat(im,p,np.maximum(w*K*(.45+.55*tp),.8),am.clip(0))
def new(): return np.zeros((SH,SW),np.float32)
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s*K)
def fbm(p,f,o=4,seed=0):  # value noise in space
    from numpy.random import default_rng
    r=default_rng(seed); out=0;t=0;a=1
    for k in range(o):
        g=r.random((32,32,32)).astype(np.float32); q=p*f*2**k+r.random(3)*32; out=out+a*ndi.map_coordinates(g,[q[...,0]%32,q[...,1]%32,q[...,2]%32],order=1,mode='grid-wrap'); t+=a; a*=.5
    return out/t
def worley(p,n,seed,k=2):
    r=np.random.default_rng(seed); lo_,hi_=n2.min(0)-.05,n2.max(0)+.05; v=n2[r.integers(0,len(n2),n)]+r.normal(0,.03,(n,3)); d,i=cKDTree(v).query(p.reshape(-1,3).astype(np.float32),k=k,workers=4); return d.reshape(p.shape[:2]+(k,)),i.reshape(p.shape[:2]+(k,))
PP=pm[...,:3]; EX,EY,EZ=bones[bi['eye_l']]['h']; MY=5.165
