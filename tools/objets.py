"""Small things made by us: the battery of the car, its two clamps, the spanner that tightens them, the cells of the torch.
objets(dyn) fills the same D as the other movable parts of house.py. Materials: those of car.py."""
import numpy as np
from geo import *
POST=(.095,.190,.052)   # the two posts of the battery, on the side of the cabin: + on the right (+x), - on the left
def sector(b,c,r0,r1,a0,a1,h,n=16,uvs=.2):
    "flat piece of a ring, lying (y = 0 .. h), closed all around"
    A=np.linspace(a0,a1,n+1); full=abs(abs(a1-a0)-2*np.pi)<1e-6; P=lambda r,a,y:np.c_[c[0]+r*np.cos(a),np.full(len(a),c[1]+y),c[2]+r*np.sin(a)]; I=np.array([t for k in range(n) for t in((2*k,2*k+2,2*k+3),(2*k,2*k+3,2*k+1))])
    def strip(p,q,nn):
        v=np.empty((2*len(p),3)); v[::2]=p; v[1::2]=q; i=I; m=np.repeat(np.atleast_2d(nn),2,axis=0) if len(np.atleast_2d(nn))>1 else np.tile(nn,(len(v),1)); g=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); 
        if (g*m[i[:,0]]).sum()<0: i=i[:,::-1]
        b.add(v,m,v[:,[0,2]]/uvs+v[:,1:2]/uvs,i)
    rad=np.c_[np.cos(A),np.zeros(len(A)),np.sin(A)]; strip(P(r0,A,h),P(r1,A,h),np.array([0,1.,0])); strip(P(r0,A,0),P(r1,A,0),np.array([0,-1.,0])); strip(P(r1,A,0),P(r1,A,h),rad); strip(P(r0,A,0),P(r0,A,h),-rad)
    if not full:
        for a,s in((a0,-1),(a1,1)):
            t=np.array([-np.sin(a),0,np.cos(a)])*s; v=np.array([P(r,np.array([a]),y)[0] for r in(r0,r1) for y in(0,h)]); i=np.array([(0,1,3),(0,3,2)]); g=np.cross(v[1]-v[0],v[3]-v[0]); b.add(v,np.tile(t,(4,1)),v[:,[0,1]]/uvs,i if g@t>0 else i[:,::-1])
def clamp(g,col,s):
    "a clamp around a post, seen from the post itself (its foot is the origin); the cable leaves towards the cabin"
    sector(g('chrome'),(0,.002,0),.0105,.0175,np.radians(112),np.radians(428),.014); box(g('chrome'),(-.0125,.002,.014),(-.0045,.016,.034),.2,.001); box(g('chrome'),(.0045,.002,.014),(.0125,.016,.034),.2,.001)
    b=Buf(); lathe(b,(0,0,0),[(0,-.019),(.0035,-.019),(.0035,.014),(.0068,.014),(.0068,.0195),(0,.0195)],6,.2); p,n,u,_,i=b.get(); M=R('z',-90); g('steel').add(p@M.T+[0,.009,.027],n@M.T,u,i)   # its bolt
    tube(g(col),[(0,.009,-.016),(0,.014,-.030),(s*.004,.020,-.040),(s*.012,.021,-.030),(s*.021,.020,0),(s*.026,.020,.05),(s*.030,.012,.10),(s*.040,-.03,.16),(s*.05,-.12,.20)],.0068,8,.3); box(g(col),(-.013,.0155,-.015),(.013,.021,.012),.3,.002)
def cables(dyn,at):
    "the two cables, when no battery is there: they hang behind the empty tray. at = middle of the tray"
    g=dyn('cosses0'); x,y,z=at
    for s,col in((1,'rouge'),(-1,'pneu')):
        a=np.array((x+s*.135,y+.035,z+.155)); tube(g(col),[a+(0,-.10,.11),a+(s*.01,-.02,.085),a+(s*.006,.035,.05),a+(0,.040,.022),a+(0,.022,.004)],.0068,8,.3); q=Buf(); sector(q,(0,0,0),.0105,.0175,np.radians(112),np.radians(428),.014); p,n,u,_,i=q.get(); M=R('x',62); g('chrome').add(p@M.T+a+(0,.004,-.006),n@M.T,u,i); box(g(col),a+(-.013,.006,-.006),a+(.013,.014,.020),.3,.002)
def objets(dyn):
    g=dyn('battery'); c=g('noir'); box(c,(-.126,0,-.081),(.126,.168,.081),.6,.006); box(c,(-.132,.166,-.087),(.132,.190,.087),.6,.005)
    for s in(-1,1):
        for x in np.linspace(-.112,.112,9): box(c,(x-.004,.012,s*.081-.0035),(x+.004,.158,s*.081+.0035),.6,.0012)
        box(g('phare'),(-.088,.058,s*.0845-.0022),(.088,.128,s*.0845+.0022),.5,.0008); box(g('rouge'),(-.088,.058,s*.0852-.0024),(.088,.080,s*.0852+.0024),.5,.0008); box(g('noir'),(-.070,.098,s*.0852-.0021),(-.006,.112,s*.0852+.0021),.5,.0005); box(g('rouge'),(.030,.094,s*.0852-.0021),(.074,.116,s*.0852+.0021),.5,.0005)
        # the two strips of plugs
        box(g('pneu'),(s*.055-.046,.190,-.046),(s*.055+.046,.1945,-.014),.4,.0015)
        for k in(-1,0,1): lathe(g('noir'),(s*.055+k*.030,.1945,-.030),[(.0105,0),(.0105,.0035),(.009,.0045),(0,.0045)],14,.3)
        # post and its sign
        col='rouge' if s>0 else 'pneu'; lathe(g(col),(s*POST[0],POST[1],POST[2]),[(.019,0),(.019,.003),(0,.003)],20,.3); lathe(g('chrome'),(s*POST[0],POST[1],POST[2]),[(.0105,.003),(.0092,.021),(.0078,.022),(0,.022)],16,.3)
        box(g('phare'),(s*.056-.008,.1902,.050),(s*.056+.008,.1915,.054),.3,.0004)
        if s>0: box(g('phare'),(s*.056-.002,.1902,.044),(s*.056+.002,.1915,.060),.3,.0004)
    tube(g('pneu'),[(-.118,.188,-.062),(-.112,.196,-.066),(-.06,.1965,-.071),(.06,.1965,-.071),(.112,.196,-.066),(.118,.188,-.062)],.0042,7,.3)
    for n,col,s in(('cosse_p','rouge',1),('cosse_m','pneu',-1)): clamp(dyn(n),col,s)
    # flat spanner, lying: open jaw at -x, ring at +x
    g=dyn('cle'); m=g('chrome'); h=.0075; box(m,(-.088,.001,-.0075),(.090,h-.001,.0075),.2,.0016); box(m,(-.070,.0006,-.0052),(.072,h-.0006,.0052),.2,.0008); sector(m,(.104,0,0),.0098,.0188,0,2*np.pi,h,24); sector(m,(-.1075,-.0002,0),.0108,.0235,np.radians(180+48),np.radians(180-48+360),h+.0004,20)
    for s in(-1,1): box(m,(-.1300,-.0002,s*.0162-.0054),(-.1120,h+.0002,s*.0162+.0054),.2,.0012)
    # two big cells for the torch, lying side by side
    g=dyn('piles')
    for k in(-1,1):
        for mm,prof in(('noir',[(0,-.029),(.0165,-.029),(.0168,-.0285),(.0168,.010)]),('brass',[(.0168,.010),(.0168,.0270),(.0155,.0285),(.006,.0285)]),('chrome',[(.006,.0285),(.0056,.0315),(0,.0315)])):
            b=Buf(); lathe(b,(0,0,0),prof,18,.2); p,n,u,_,i=b.get(); M=R('x',90); g(mm).add(p@M.T+[k*.0172,.0168,0],n@M.T,u,i)
