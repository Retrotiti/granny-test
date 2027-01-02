"""The old car of the garage, made of movable things: voiture (body, inside, wheels), portiere (driver's door), trappe (fuel flap), capot (bonnet, taken off).
Own axes: middle of the car on the floor, front towards -z, driver on the left (-x). car(dyn) fills the same D as the other movable parts of house.py."""
import numpy as np
from geo import *
AT=(6.75,8.775)                       # where it stands in the garage (x,z)
WF,WR,RT,RA=-1.28,1.30,.315,.385      # wheels: front, rear, radius of the tyre and of the arch
DOOR=(-.62,.36); HOOD=(-1.94,-.80); HX=.56; CAB=(-.78,1.27); BATT=(-.34,.60,-1.52); FUEL=(.62,1.84)
# paint and others: same pictures as materials of the house, other colours. name: (model, tint, roughness, metal)
MATS={'carro':('enamel',(.075,.165,.185),.50,None),'pneu':('bottle',(.05,.05,.052),3.2,None),'chrome':('steel',(1.5,1.5,1.45),.42,0.),'cuir':('cloth',(.26,.12,.065),.75,None),'phare':('enamel',(.85,.82,.70),.3,None),'feu':('enamel',(.75,.05,.03),.4,None),'noir':('bottle',(.16,.16,.165),2.6,None)}
def W(z): s=np.clip((np.abs(z)-1.80)/.32,0,1); return .815-.20*s**2.6-.012*(z/2.1)**2
def BELT(z): return .905-.085*np.clip((-.78-z)/1.34,0,1)**1.5-.10*np.clip((z-1.25)/.87,0,1)**1.6
def low(z):
    y=.215+.05*np.clip((np.abs(z)-1.75)/.35,0,1)
    for c in(WF,WR): y=max(y,RT+np.sqrt(max(RA**2-(z-c)**2,0))) if abs(z-c)<RA else y
    return y
def side(z,y): u=(y-.56)/.36; return W(z)*(1-.045*np.clip(u,-1.1,1.1)**2)+.006*np.exp(-((y-.70)/.018)**2)
def skin(z):   # one slice of the left or right side: from the sill up to the shoulder
    y0,b=low(z),BELT(z); P=[(side(z,y),y) for y in np.linspace(y0,b-.055,11)]; x,_=P[-1]
    return P+[(x-.055*(1-np.cos(a)),b-.055+.055*np.sin(a)) for a in np.linspace(.35,np.pi/2,5)]
def grid(buf,Q,flip=False,uvs=1.1):
    """Smooth surface through a table of points Q[i][j]"""
    Q=np.array(Q,float); n,m=Q.shape[:2]; du=np.gradient(Q,axis=0);dv=np.gradient(Q,axis=1); N=np.cross(du,dv); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); a=np.cumsum(np.r_[0,np.linalg.norm(np.diff(Q[:,m//2],axis=0),axis=1)]); b=np.cumsum(np.r_[0,np.linalg.norm(np.diff(Q[n//2],axis=0),axis=1)]); U=np.stack(np.meshgrid(a,b,indexing='ij'),-1)/uvs
    I=np.array([t for i in range(n-1) for j in range(m-1) for q in(i*m+j,) for t in((q,q+m,q+m+1),(q,q+m+1,q+1))]); 
    if flip: N=-N; I=I[:,::-1]
    buf.add(Q.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),I)
def quad(buf,a,b,c,d): grid(buf,[[a,b],[d,c]])
def rim(buf,z,sg):   # a wheel: tyre, hub cap
    x=sg*.70; f=lambda prof,m,n=26: turn(buf(m),(x,RT,z),prof,sg,n)
    f([(.20,-.085),(.27,-.095),(.300,-.085),(RT,-.055),(RT+.001,0),(RT,.055),(.300,.085),(.27,.095),(.205,.088)],'pneu'); f([(.205,.086),(.195,.050),(.14,.045),(.125,.062)],'carro'); f([(.128,.060),(.12,.085),(.08,.102),(0,.108)],'chrome'); f([(.285,.0955),(.235,.0965)],'phare')
def turn(buf,c,prof,sg,sides=24):
    """Like lathe, around the x axis"""
    b=Buf(); lathe(b,(0,0,0),[(r,y) for r,y in prof],sides,.5); p,n,u,l,i=b.get(); p=np.c_[p[:,1]*sg,p[:,0],p[:,2]]; n=np.c_[n[:,1]*sg,n[:,0],n[:,2]]; g=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]); k=(g*n[i[:,0]]).sum(1)<0; i=i.copy(); i[k]=i[k][:,::-1]; buf.add(p+np.array(c),n,u,i)
def front(buf,c,prof,sg,sides=22):   # the same around z
    b=Buf(); lathe(b,(0,0,0),prof,sides,.5); p,n,u,l,i=b.get(); buf.add(np.c_[p[:,0],p[:,2],p[:,1]*sg]+np.array(c),np.c_[n[:,0],n[:,2],n[:,1]*sg],u,i)
def car(dyn):
    g=dyn('voiture'); Z=np.unique(np.round(np.r_[np.linspace(-2.12,2.12,54),[c+RA*np.cos(a) for c in(WF,WR) for a in np.linspace(0,np.pi,15)],DOOR,CAB,HOOD],4)); C=g('carro')
    dz=[z for z in Z if DOOR[0]<=z<=DOOR[1]]; side3=lambda z,s:[(s*x,y,z) for x,y in skin(z)]
    for s in(-1,1):
        parts=[Z] if s>0 else [[z for z in Z if z<=DOOR[0]],[z for z in Z if z>=DOOR[1]]]
        for q in parts: grid(C,[side3(z,s) for z in q],flip=s>0)
        # shoulders beside the bonnet and the boot, window sills
        for a,b in((-2.12,CAB[0]),(CAB[1],2.12)):
            q=[z for z in Z if a<=z<=b]; top=lambda z:[(s*x,BELT(z)+.030*(1-(x/HX)**2)*(x<HX)+.004*(1-(x/.8)**2),z) for x in np.linspace(skin(z)[-1][0],HX if a<0 else 0,6 if a<0 else 12)]; grid(C,[top(z) for z in q],flip=s>0)
        q=[z for z in Z if CAB[0]<=z<=CAB[1]]; grid(C,[[(s*skin(z)[-1][0],BELT(z),z),(s*(skin(z)[-1][0]-.05),BELT(z)+.002,z),(s*.665,BELT(z)-.03,z)] for z in q],flip=s>0)
        for q in([q] if s>0 else [[z for z in q if z<=DOOR[0]],[z for z in q if z>=DOOR[1]]]): grid(g('cuir'),[[(s*.662,BELT(z)-.034,z),(s*.660,.62,z),(s*.664,min(.6,max(.30,low(z)+.03)),z)] for z in q],flip=s>0)
        # arches, wheels
        for c in(WF,WR):
            A=np.linspace(-.05,np.pi+.05,15); grid(g('noir'),[[(s*(side(c+RA*np.cos(a),min(.8,RT+RA*max(np.sin(a),0)))-.002),RT+RA*np.sin(a),c+RA*np.cos(a)),(s*.52,RT+RA*np.sin(a),c+RA*np.cos(a))] for a in A],flip=s<0); quad(g('noir'),(s*.52,.1,c-RA),(s*.52,.1,c+RA),(s*.52,.72,c+RA),(s*.52,.72,c-RA)); rim(g,c,s)
        # seams of the doors, handles, chrome line, sill
        for z in(DOOR[0],DOOR[1],1.10): tube(g('noir'),[(s*(side(z,y)+.0005),y,z) for y in np.linspace(max(.25,low(z)+.01),.86,8)],.0045,5,cap=False)
        tube(g('noir'),[(s*(side(z,.25)+.0005),.25,z) for z in np.linspace(DOOR[0],.90,10)],.0045,5,cap=False)
        for a,b in((-2.0,WF-RA-.02),(WF-.45,WR+.45),(WR+RA+.02,2.0)): tube(g('chrome'),[(s*(side(z,.70)+.002),.70,z) for z in np.linspace(a,b,14)],.0085,6) if s>0 or a!=WF-.45 else [tube(g('chrome'),[(s*(side(z,.70)+.002),.70,z) for z in np.linspace(*w,8)],.0085,6) for w in((a,DOOR[0]-.006),(DOOR[1]+.006,b))]
        for z in(DOOR[1]-.13,.98):
            if s<0 and z<DOOR[1]: continue
            handle(g,s,z)
        for z,w in((-2.0,.12),(2.0,.12)): pass
    # nose and tail
    for z,s in((-2.12,1),(2.12,-1)):
        L=skin(z); grid(C,[[(k*x,y,z) for k in np.linspace(-1,1,9)] for x,y in L],flip=s<0); xs=L[-1][0]; grid(C,[[(x,BELT(z),z) for x in np.linspace(-xs,xs,13)],[(x,BELT(z)+.030*(1-(x/HX)**2)*(abs(x)<HX)+.004*(1-(x/.8)**2),z) for x in np.linspace(-xs,xs,13)]],flip=s<0); box(C,(-.60,.26,z-.004),(.60,.30,z+.004),1.,.002)
    q=[z for z in Z if z<=HOOD[0]]; grid(C,[[(x,BELT(z)+.030*(1-(x/HX)**2)+.004*(1-(x/.8)**2),z) for x in np.linspace(-HX,HX,9)] for z in q]+[[(x,BELT(HOOD[0]),HOOD[0]) for x in np.linspace(-HX,HX,9)]],flip=False)
    fz=-2.125
    box(g('noir'),(-.36,.42,fz-.012),(.36,.66,fz+.01),1.,.004); [box(g('chrome'),(x-.008,.42,fz-.026),(x+.008,.66,fz-.01),.5,.003) for x in np.linspace(-.33,.33,15)]
    for a,b,c,d in((-.385,.385,.655,.685),(-.385,.385,.395,.425),(-.385,-.355,.42,.66),(.355,.385,.42,.66)): box(g('chrome'),(a,c,fz-.034),(b,d,fz),.5,.006)
    for s in(-1,1):
        front(g('chrome'),(s*.50,.605,fz),[(.092,-.02),(.098,.02),(.090,.035),(.082,.03)],-1); front(g('phare'),(s*.50,.605,fz),[(.084,.026),(.06,.042),(.03,.05),(0,.053)],-1)
        front(g('phare'),(s*.50,.43,fz),[(.032,0),(.030,.018),(0,.026)],-1); front(g('feu'),(s*.50,.60,2.12),[(.052,-.01),(.050,.022),(.03,.034),(0,.038)],1); front(g('chrome'),(s*.50,.60,2.12),[(.064,-.01),(.064,.012),(.052,.018)],1); front(g('phare'),(s*.50,.48,2.12),[(.036,-.01),(.034,.016),(0,.024)],1)
    for z,s in((-2.20,-1),(2.20,1)): X=np.linspace(-.80,.80,19); tube(g('chrome'),[(x,.36,z-s*.16*abs(x/.80)**5) for x in X],.052,10); [box(g('chrome'),(x-.022,.29,z-.055),(x+.022,.47,z+.055),.5,.012) for x in(-.34,.34)]; box(g('noir'),(-.26,.315,z+s*.05),(.26,.405,z+s*.058),1.,.002); box(g('phare'),(-.245,.325,z+s*.057),(.245,.395,z+s*.0605),1.,.001)
    box(g('noir'),(-.50,.16,-2.0),(.50,.20,2.0),1.,.01)
    # engine bay, open
    a,b=HOOD; 
    for s in(-1,1): quad(g('noir'),(s*HX,.28,a),(s*HX,.28,b),(s*HX,BELT(b)+.004,b),(s*HX,BELT(a)+.004,a))
    for z in(a,b): quad(g('noir'),(-HX,.28,z),(HX,.28,z),(HX,BELT(z)+.005,z),(-HX,BELT(z)+.005,z))
    box(g('noir'),(-HX,.26,a),(HX,.30,b),1.,.004); m=g('metal'); box(m,(-.12,.34,-1.72),(.22,.62,-1.02),.6,.02); box(g('chrome'),(-.06,.62,-1.66),(.16,.70,-1.08),.5,.02); front(m,(.05,.50,-1.74),[(.10,0),(.10,.03),(.0,.03)],-1)
    lathe(g('noir'),(.06,.70,-1.36),[(.135,0),(.14,.02),(.14,.065),(.12,.08),(.02,.085),(0,.09)],22); box(m,(-.48,.34,-1.90),(.48,.74,-1.84),.5,.01); [tube(g('pneu'),p,.016,7) for p in([(.17,.66,-1.60),(.24,.76,-1.66),(.30,.78,-1.76),(.30,.70,-1.84)],[(.22,.45,-1.2),(.34,.50,-1.15),(.42,.62,-1.05),(.44,.72,-.82)],[(-.02,.70,-1.62),(-.05,.76,-1.70),(-.08,.72,-1.84)])]
    for k in range(4): tube(g('pneu'),[(-.13,.52,-1.58+k*.15),(-.19,.60,-1.56+k*.13),(-.17,.72,-1.45+k*.07),(-.05,.72,-1.40+k*.03)],.007,5)
    lathe(g('phare'),(.42,.56,-1.55),[(.0,0),(.07,0),(.075,.10),(.06,.13),(.03,.135),(.03,.155),(0,.155)],12); x,y,z=BATT   # the empty tray, its two cables waiting
    box(m,(x-.16,y-.03,z-.115),(x+.16,y-.008,z+.115),.4,.004); [box(m,(x-.16,y-.02,z+c),(x+.16,y+.025,z+c+.008),.4,.002) for c in(-.115,.107)]; box(m,(x-.05,.28,z-.05),(x+.05,y-.02,z+.05),.4,.004)
    tube(g('feu'),[(x+.15,y+.16,z+.26),(x+.10,y+.25,z+.18),(x+.085,y+.235,z+.02)],.011,7); tube(g('pneu'),[(x-.14,y+.12,z+.28),(x-.10,y+.25,z+.18),(x-.085,y+.235,z+.02)],.011,7)
    for s,m_ in((1,'feu'),(-1,'pneu')): box(g(m_),(x+s*.085-.016,y+.222,z-.045),(x+s*.085+.016,y+.246,z+.02),.3,.004)
    # roof and its posts
    U=np.linspace(-1,1,15); V_=np.linspace(-1,1,15); R_=lambda u,v:(u*(.615-.03*v*v),1.352+.085*(1-abs(u)**3.2)*(1-.55*abs(v)**3),.30+v*.62); grid(C,[[R_(u,v) for u in U] for v in V_]); grid(g('phare'),[[(u*.60,1.345+.05*(1-u**4)*(1-v**4),.30+v*.60) for u in U[::2]] for v in V_[::2]],flip=True)
    e=[R_(u,-1) for u in U]+[R_(1,v) for v in V_[1:]]+[R_(u,1) for u in U[::-1][1:]]+[R_(-1,v) for v in V_[::-1][1:]]; tube(g('chrome'),e,.013,6,cap=False)
    def post(a,b,w,m='carro',t=.032):   # flat bar from a to b, w wide along z
        a,b=np.array(a),np.array(b); P=[np.array((sx*t/2,0,sz*w/2)) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]; B=g(m)
        for k in range(4): quad(B,*map(tuple,(a+P[k],a+P[(k+1)%4],b+P[(k+1)%4],b+P[k])))
    gl=g('verre'); bz,tz,ty=(-.76,1.25),(-.32,.92),1.352
    for s in(-1,1):
        post((s*.682,.895,-.765),(s*.590,ty,-.315),.062); post((s*.690,.895,DOOR[1]),(s*.605,ty,DOOR[1]),.055); post((s*.680,.89,1.225),(s*.590,ty,.90),.15); post((s*.690,.895,-.43),(s*.600,ty,-.20),.018,'chrome',.014)
        I=(lambda a,b,c,d:quad(gl,a,b,c,d) if s>0 else quad(gl,d,c,b,a)); I((s*.688,.90,-.72),(s*.688,.90,DOOR[1]-.03),(s*.603,ty,DOOR[1]-.03),(s*.595,ty,-.29)); I((s*.688,.90,DOOR[1]+.03),(s*.682,.90,1.15),(s*.592,ty,.83),(s*.603,ty,DOOR[1]+.03))
        tube(g('chrome'),[(s*.693,.902,z) for z in np.linspace(-.74,1.16,6)],.008,5)
    for z,t,f in((-.765,-.315,1),(1.235,.91,-1)): quad(gl,(-f*.67,.905,z),(f*.67,.905,z),(f*.585,ty,t),(-f*.585,ty,t)); tube(g('chrome'),[(-.675,.905,z),(.675,.905,z)],.010,6)
    for s in(-1,1): tube(g('noir'),[(s*.25-.18,.915,-.80),(s*.25+.16,.955,-.745)],.006,5)
    # inside: floor, dashboard, wheel, seats
    box(g('noir'),(-.67,.24,-.80),(.67,.28,1.28),1.,.004); box(g('noir'),(-.665,.28,-.80),(.665,.88,-.74),1.,.004); box(g('cuir'),(-.66,.72,-.76),(.66,.895,-.52),.6,.03); box(g('chrome'),(-.655,.795,-.521),(.655,.803,-.515),.5,.002)
    for x,r in((-.36,.068),(-.20,.045)): front(g('chrome'),(x,.80,-.522),[(r,0),(r,.014),(r*.86,.018)],1); front(g('phare'),(x,.80,-.522),[(r*.88,.010),(0,.011)],1); box(g('feu'),(x-.002,.80,-.509),(x+.002,.80+r*.7,-.507),.3,.0005,rot=R('z',-40),center=(x,.80,-.508))
    front(g('chrome'),(-.08,.765,-.522),[(.018,0),(.018,.012),(0,.014)],1); box(g('noir'),(.18,.74,-.522),(.52,.84,-.515),.5,.004)   # ignition, glove box
    ca=np.radians(28); T=np.linspace(0,2*np.pi,27); w=lambda r,a,h=0:(-.36+r*np.cos(a),.83+r*np.sin(a)*np.cos(ca)-h*np.sin(ca)*-1,-.33-r*np.sin(a)*np.sin(ca)*1-h*np.cos(ca)*-1); tube(g('noir'),[w(.185,a) for a in T],.0125,8,cap=False); [tube(g('chrome'),[w(.02,a),w(.18,a)],.007,6) for a in(.25,np.pi-.25,-np.pi/2)]; tube(g('noir'),[(-.36,.83,-.33),(-.36,.72,-.54)],.022,8); front(g('chrome'),w(0,0),[(.035,-.012),(.035,.008),(0,.018)],1)
    for z,y in((-.02,0),(.86,0)):
        box(g('cuir'),(-.64,.30,z-.24),(.64,.52,z+.24),.6,.05); box(g('cuir'),(-.63,.44,z+.20),(.63,.93,z+.34),.6,.05,rot=R('x',10),center=(0,.5,z+.27)); [tube(g('noir'),[(x,.523,z-.2),(x,.523,z+.19)],.004,4,cap=False) for x in(-.3,0,.3)]
    for s in(-1,1): box(g('cuir'),(s*.50,.28,.895),(s*.672,.75,1.275),.6,.02)
    box(g('cuir'),(-.655,.80,1.10),(.655,.86,1.26),.6,.01); tube(g('chrome'),[(-.06,.28,-.45),(-.05,.50,-.40)],.008,6); front(g('noir'),(-.05,.51,-.40),[(.0,-.022),(.022,0),(0,.022)],1)
    box(g('noir'),(-.09,1.235,-.345),(.09,1.285,-.33),.4,.006); tube(g('chrome'),[(0,1.28,-.34),(0,1.345,-.30)],.005,5)
    # driver's door, its hinge on the front edge
    h=dyn('portiere'); off=np.array((-.78,0,DOOR[0])); D_=lambda Q:[[tuple(np.array(p)-off) for p in r] for r in Q]
    grid(h('carro'),D_([side3(z,-1) for z in dz])); grid(h('cuir'),D_([[(-.662,BELT(z)-.034,z),(-.660,.62,z),(-.664,.30,z)] for z in dz])); tube(h('chrome'),[(-(side(z,.70)+.002)+.78,.70,z-DOOR[0]) for z in np.linspace(DOOR[0]+.006,DOOR[1]-.006,10)],.0085,6); handle(h,-1,DOOR[1]-.13,off)
    lathe_=(-(side(DOOR[1]-.13,.72)),.72,DOOR[1]-.13); turn(h('chrome'),tuple(np.array(lathe_)-off),[(.017,-.004),(.017,.006),(.006,.008),(0,.004)],-1,14)
    # fuel flap, open, and the neck behind it (hinge on its front edge)
    y,z=FUEL; x=-side(z,y); turn(g('noir'),(x,y,z),[(.072,-.002),(.070,.003),(0,.0035)],-1,20); turn(g('chrome'),(x,y,z),[(.038,.002),(.038,.022),(.030,.022),(.029,.006)],-1,18); turn(g('chrome'),(x,y,z),[(.079,-.004),(.079,.005),(.070,.006)],-1,20)
    f=dyn('trappe'); turn(f('carro'),(0,0,.075),[(.074,0),(.074,.006),(0,.008)],-1,20); turn(f('chrome'),(0,0,.075),[(0,-.002),(.07,-.002),(.074,0)],-1,20)
    k=dyn('bouchon'); turn(k('feu'),(0,0,0),[(.040,-.012),(.043,0),(.043,.016),(.036,.022),(0,.022)],-1,18); box(k('feu'),(-.038,-.007,-.034),(-.018,.007,.034),.3,.003)
    # bonnet taken off, lying flat: x across, z along, rounded side up
    c=dyn('capot'); L=np.linspace(HOOD[0]+.004,HOOD[1]-.004,12); X=np.linspace(-HX+.004,HX-.004,11); mid=(HOOD[0]+HOOD[1])/2; f=lambda z,x,d=0:(x,BELT(z)-.88+.030*(1-(x/HX)**2)+.004*(1-(x/.8)**2)-d,z-mid); grid(c('carro'),[[f(z,x) for x in X] for z in L]); grid(c('noir'),[[f(z,x,.022) for x in X] for z in L],flip=True)
    for Q in([(z,X[0]) for z in L],[(z,X[-1]) for z in L],[(L[0],x) for x in X],[(L[-1],x) for x in X]): tube(c('carro'),[f(z,x,.011) for z,x in Q],.0125,6)
    tube(c('chrome'),[f(z,0,-.006) for z in L],.009,6)
def handle(g,s,z,off=(0,0,0)):
    o=np.array(off); x=s*side(z,.775); tube(g('chrome'),[np.array((x,.775,z-.06))-o,np.array((x+s*.026,.775,z-.05))-o,np.array((x+s*.028,.775,z))-o,np.array((x+s*.026,.775,z+.05))-o,np.array((x,.775,z+.06))-o],.0085,7)
if __name__=='__main__':
    D={}
    def dyn(n): D[n]={}; return lambda m:D[n].setdefault(m,Buf())
    car(dyn); print({n:(sum(len(b.get()[4]) for b in d.values()),len(d)) for n,d in D.items()})
