"""Looks for black patches in the finished house: surfaces that received no light at all when it was calculated, although the player can see them. The light is known only at the corners of the surfaces:
when all the corners of a board are hidden inside its neighbours, the whole board is black. usage: python3 tools/check_dark.py [smallest area in cm2]"""
import sys,numpy as np
DARK=14
def seen(H):
    "for each mesh: the triangles without light that a player can see, and where they are"
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    W=H.W; V=[H.pos(d)[H.idx(d)] for L in(W['stat'],W['pan']) for d in L]; sc=EmbreeScene(); TriangleMesh(sc,np.concatenate(V).astype('f4')); cast=lambda o,r,far: sc.run(o.astype('f4'),r.astype('f4'),query='DISTANCE',dists=np.full(len(o),far,'f4')); E={}; A=np.linspace(0,2*np.pi,12,endpoint=False); R=np.c_[np.cos(A),0*A,np.sin(A)]
    for z,(x0,x1,z0,z1,y0,y1) in W['plan']['rect'].items():   # where the eyes of somebody in the room can be: nothing closer than 25 cm, not inside a wardrobe
        e=np.array([(x,y0+h,q) for x in np.arange(x0+.3,x1-.2,.45) for q in np.arange(z0+.3,z1-.2,.45) for h in(.85,1.52)]); d=np.array([cast(e,np.tile(r,(len(e),1)),9.) for r in R]).min(0); up=cast(e,np.tile([0,1.,0],(len(e),1)),9.); dn=cast(e,np.tile([0,-1.,0],(len(e),1)),9.); E[int(z)]=e[(d>.25)&(up>y1-e[:,1]-.35)&(dn>e[:,1]-y0-.2)]
    for k,d in enumerate(W['stat']):
        p,t,l=H.pos(d),H.idx(d),H.light(d).astype(float); Q=p[t]; g=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); ar=np.linalg.norm(g,axis=1)/2; n0=(l[t][:,:,:7].sum(2)<DARK).sum(1); T=np.where((n0>1)&(ar>1e-5))[0]
        if not len(T): continue
        N=g[T]/(2*ar[T][:,None]); C=Q[T].mean(1)+N*.002; ok=np.zeros(len(T),bool)
        for e in E[d['z']]:
            v=C-e; D=np.linalg.norm(v,axis=1); m=np.where((D<4)&((v*N).sum(1)<-.2*D)&~ok)[0]
            if len(m): ok[m[cast(np.tile(e,(len(m),1)),v[m]/D[m][:,None],9.)>D[m]-.0004]]=True
        if ok.any(): yield k,d,T[ok],N[ok],C[ok],ar[T][ok],n0[T][ok]
if __name__=='__main__':
    from wd import House
    least=float(sys.argv[1])*1e-4 if len(sys.argv)>1 else 40e-4; out=[]
    for k,d,T,N,C,a,n0 in seen(House()):
        m=n0==3; T,N,C,a=T[m],N[m],C[m],a[m]; cell=np.floor(C/.5).astype(int)
        for u in np.unique(cell,axis=0):
            m=(cell==u).all(1); s=a[m].sum()
            if s>least: out.append((s,d['z'],k,d['m'].split('|')[0],C[m].mean(0).round(2).tolist(),N[m].mean(0).round(1).tolist()))
    print('\n'.join('%5.0f cm2  room %-2d mesh %-3d %-30s %s facing %s'%(o[0]*1e4,*o[1:]) for o in sorted(out,reverse=True))); print(len(out),'black patches')
