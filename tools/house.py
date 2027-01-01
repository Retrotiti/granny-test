"""Builds the shell, trims, movable parts and props; writes /scratch/house.pkl (arrays) and game/data/textures."""
from paths import ROOT,WORK
import sys,os,glob,pickle,json,numpy as np
from geo import *; from layout import *
S=WORK+''; A=S+'cc0/files/'; rng=np.random.default_rng(3)
# name: texture, metres per repeat, tint, roughness factor, px
MAT={'wpB':('decrepit_wallpaper',1.6,(.60,.72,.74),1),'wpL':('decrepit_wallpaper',1.6,(.74,.72,.52),1),'wpG':('quatrefoil_jacquard_fabric',.55,(.62,.42,.42),1),'wpH':('decrepit_wallpaper',1.6,(.55,.72,.56),1),'wpS':('decrepit_wallpaper',1.6,(.98,.72,.50),1),
'wains':('wooden_panels',1.9,(.80,.72,.66),1),'tile':('long_white_tiles',.9,(.80,.82,.74),1.2),'plK':('blue_plaster_weathered',2.2,(.95,.95,.82),1),'plA':('cracked_concrete_wall',2.6,(.72,.70,.68),1),'ceil':('white_plaster_rough_01',2.4,(1.,.98,.95),1),'ceilA':('weathered_planks',1.6,(.75,.7,.65),1),
'flB':('old_wooden_floor_02',1.9,(.82,.78,.74),1.05),'flL':('old_wood_floor',1.8,(.95,.85,.75),1),'flG':('wood_floor_worn',2.0,(.55,.42,.36),1),'flH':('herringbone_parquet',1.5,(.50,.38,.28),.9),'flS':('old_wooden_floor_02',1.9,(.92,.80,.72),1),'flK':('worn_tile_floor',1.6,(1.05,1.05,1.),.9),'flA':('garage_floor',2.6,(.72,.72,.74),1),
'trim':('dark_wood',1.0,(.55,.48,.44),1),'door':('wood_cabinet_worn_long',1.3,(.70,.62,.56),1),'stair':('wood_table_worn',1.3,(.72,.62,.55),1),'metal':('rusty_metal_04',.8,(.8,.8,.8),1),'brick':('damaged_plaster',1.4,(.80,.66,.56),1),'velvet':('velour_velvet',.5,(.34,.15,.16),1),'plank':('weathered_planks',1.0,(1.,.9,.78),1),
'char':('weathered_planks',.7,(.10,.075,.06),1.1),'linen':('rough_linen',.5,(.62,.52,.42),1),'rug':('dirty_carpet',.9,(1.25,.62,.50),1),'gdoor':('wooden_garage_door',1.1,(.8,.75,.7),1),'stone':('concrete_floor_worn_001',1.,(.75,.74,.72),.7),'brass':('rusty_metal_02',.25,(.85,.62,.28),.55),'steel':('concrete_floor_worn_001',.6,(.34,.34,.36),.55)}
METAL={'brass':.9,'steel':.85}
bufs={}   # (zone,material) -> Buf of vertex-lit trim
def V(z,m): return bufs.setdefault((z,m),Buf())
panels=[] # zone, mat, origin, u axis, v axis, normal, u0,u1,v0,v1, holes
def panel(z,m,o,ua,va,n,u0,u1,v0,v1,holes=()): panels.append(dict(z=z,m=m,o=np.array(o,float),ua=np.array(ua,float),va=np.array(va,float),n=np.array(n,float),u=(u0,u1),v=(v0,v1),holes=list(holes)))
def wall(z,ax,c,a0,a1,y0,y1,sg,holes,mats):
    """inner face of a wall at constant x or z; sg = direction the face looks; mats=[(material, y from, y to)]"""
    for m,b,t in mats:
        t=min(t,y1); o=(c,0,0) if ax=='x' else (0,0,c); ua=(0,0,1) if ax=='x' else (1,0,0); n=(sg,0,0) if ax=='x' else (0,0,sg)
        panel(z,m,o,ua,(0,1,0),n,a0,a1,b,t,[h for h in holes if h[3]>b and h[2]<t and h[1]>a0 and h[0]<a1])
STYLE={'B':('wpB',None,'flB'),'L':('wpL','wains','flL'),'G':('wpG',None,'flG'),'H':('wpH','wains','flH'),'S':('wpS','wains','flS'),'K':('plK','tile','flK'),'A':('plA',None,'flA')}; WH0={'L':.95,'H':1.0,'S':1.0,'K':1.45}
UNDER=[(6.6-4.2*(k+1)/16,6.6-4.2*k/16,-.01,3*(k+1)/16-.012) for k in range(16)]   # wall of the hall hidden behind the main stairs: it belongs to the cellar stairs
def cut(a,b,gaps):
    r=[(a,b)]
    for p,q in gaps: r=[w for u,v in r for w in((u,min(v,p)),(max(u,q),v)) if w[1]-w[0]>.02]
    return r
def openings(z,ax,c):
    r=[]
    for d in DOORS:
        if d[1]==ax and abs(d[2]-c)<.01 and z in(d[5],d[6]) and not(d[0]=='D7'): r.append((d[3]-DW/2,d[3]+DW/2,d[4],d[4]+DH))
    for w in WINDOWS:
        if w[1]==ax and abs(w[2]-c)<.01 and z==w[0]: r.append((w[3]-WW/2,w[3]+WW/2,w[4]+WS,w[4]+WS+WH))
    if z=='H' and ax=='z' and c==Z1: r.append((FRONT['x']-FRONT['w']/2,FRONT['x']+FRONT['w']/2,0,FRONT['h']+.42))
    if z=='A' and ax=='z' and c==Z1: r.append((GDOOR['x']-GDOOR['w']/2,GDOOR['x']+GDOOR['w']/2,YB,YB+GDOOR['h']))
    if z=='G' and ax=='z' and c==Z0: r.append((CHUTE['x']-.31,CHUTE['x']+.31,CHUTE['y'],CHUTE['y']+.62))
    return r
for z,(x0,x1,z0,z1,y0,y1) in RECT.items():
    w,ws,fl=STYLE[z]; ms=[(w,y0,y1)] if not ws else [(ws,y0,y0+WH0[z]),(w,y0+WH0[z],y1)]
    if z=='A': ms=[(w,y0,y1)]
    for ax,c,a0,a1,sg in(('x',x0,z0,z1,1),('x',x1,z0,z1,-1),('z',z0,x0,x1,1),('z',z1,x0,x1,-1)):
        st=z=='H' and ax=='x' and c==x0; wall(z,ax,c+sg*T,a0+T,a1-T,y0,y1,sg,openings(z,ax,c)+(UNDER if st else []),ms)
        # trims
        ops=sorted(openings(z,ax,c)); segs=[];p=a0+T
        for o in ops:
            if o[2]<=y0+.05: segs.append((p,o[0]-.09));p=o[1]+.09
        segs.append((p,a1-T))
        def B(m,a,b,lo,hi,dep,bev=.006,off=0):
            if b-a<.02: return
            l=(c+sg*(T+off),lo,a) if ax=='x' else (a,lo,c+sg*(T+off)); h=(c+sg*(T+off+dep),hi,b) if ax=='x' else (b,hi,c+sg*(T+off+dep)); box(V(z,m),l,h,MAT[m][1],bev)
        if z!='A':
            for a,b in [w for q in segs for w in cut(*q,[(2.34,6.6)] if st else [])]: B('trim',a,b,y0,y0+.13,.022); B('trim',a,b,y0+.13,y0+.15,.012)
            for a,b in cut(a0+T,a1-T,[(2.34,2.88)] if st else []): B('trim',a,b,y1-.07,y1,.05,.02); B('trim',a,b,y1-.10,y1-.07,.025,.01)
            if ws:
                pp=a0+T
                for o in ops+[(a1-T+.09,0,-9)]:
                    if o[2]>=y0+WH0[z]: continue
                    for a,b in cut(pp,o[0]-.09,[(2.34,5.29)] if st else [(2.87,4.13)] if z=='H' and ax=='x' else []): B('trim',a,b,y0+WH0[z]-.02,y0+WH0[z]+.035,.03,.01)
                    pp=o[1]+.09
        for o in ops:   # casings
            isdoor=o[2]<=y0+.05; cw=.085
            if z=='G' and c==Z0 and ax=='z': cw=.05
            B('trim',o[0]-cw,o[0],o[2],o[3]+cw,.028,.008); B('trim',o[1],o[1]+cw,o[2],o[3]+cw,.028,.008); B('trim',o[0]-cw-.01,o[1]+cw+.01,o[3],o[3]+cw+.015,.034,.008)
            if not isdoor: B('trim',o[0]-cw-.03,o[1]+cw+.03,o[2]-.045,o[2],.07,.01)
    holes=[]
    if z=='L': holes=[(HOLE1[0]+T,HOLE1[1],HOLE1[2],HOLE1[3])]
    if z=='H': holes=[(T,SX,2.4,6.6)]
    panel(z,fl,(0,y0,0),(1,0,0),(0,0,1),(0,1,0),x0+T,x1-T,z0+T,z1-T,holes)
    ch=[]
    if z=='H': ch=[(T,SX,2.4,5.5)]
    if z=='A': ch=[(T,SX,2.4,6.6)]
    panel(z,'ceil' if z!='A' else 'ceilA',(0,y1,0),(1,0,0),(0,0,1),(0,-1,0),x0+T,x1-T,z0+T,z1-T,ch)
# jamb linings (close the wall thickness)
def lining(z,ax,c,a0,a1,y0,y1,sill,dep=T,half=0):
    e=.018; c0,c1=(c-dep-.002 if half<=0 else c),(c+dep+.002 if half>=0 else c)   # 2 mm proud of the wall: never in the same plane
    def b(l0,l1,y,Y): 
        l=(c0,y,l0) if ax=='x' else (l0,y,c0); h=(c1,Y,l1) if ax=='x' else (l1,Y,c1); box(V(z,'trim'),l,h,1.,.003)
    b(a0-e,a0+.004,y0,y1);b(a1-.004,a1+e,y0,y1);b(a0-e,a1+e,y1-.004,y1+e)
    if sill: b(a0-e,a1+e,y0-e,y0+.004)
for d in DOORS:
    if d[0]=='D7': continue
    for z in d[5:7]: lining(z,d[1],d[2],d[3]-DW/2,d[3]+DW/2,d[4],d[4]+DH,False,half=-1 if abs(RECT[z][1 if d[1]=='x' else 3]-d[2])<.01 else 1)
lining('H','z',Z1-.0,FRONT['x']-FRONT['w']/2,FRONT['x']+FRONT['w']/2,0,FRONT['h']+.42,False); lining('A','z',Z1,GDOOR['x']-GDOOR['w']/2,GDOOR['x']+GDOOR['w']/2,YB,YB+GDOOR['h'],False)
# windows
for z,ax,c,a,y,nb in WINDOWS:
    sg=-1; lining(z,ax,c,a-WW/2,a+WW/2,y+WS,y+WS+WH,True)
    def W(a0,a1,y0,y1,d0,d1,m='trim',bev=.006,rot=None):
        l=(c+d0,y0,a0) if ax=='x' else (a0,y0,c+d0); h=(c+d1,y1,a1) if ax=='x' else (a1,y1,c+d1); box(V(z,m),l,h,MAT[m][1],bev,rot=rot)
    yy=y+WS; f=.045
    W(a-WW/2,a-WW/2+f,yy,yy+WH,-.01,.035);W(a+WW/2-f,a+WW/2,yy,yy+WH,-.01,.035);W(a-WW/2,a+WW/2,yy,yy+f,-.0115,.0335);W(a-WW/2,a+WW/2,yy+WH-f,yy+WH,-.0115,.0335);W(a-.03,a+.03,yy,yy+WH,-.015,.035)
    for k in(.36,.69): W(a-WW/2,a+WW/2,yy+WH*k-.013,yy+WH*k+.013,-.008,.028)
    # curtains
    if z in 'BSGL':
        for s in(-1,1):
            n=34;u=np.linspace(0,1,n);top=yy+WH+.16;bot=y+.06 if z!='L' else yy-.25;K=14;v=np.linspace(0,1,K); P=[];N=[];U=[]
            wd=.34
            for j in v:
                pinch=1-.45*np.exp(-((j-.55)/.16)**2); 
                for i in u:
                    a_=a+s*(WW/2+.13-(i*wd)*pinch); dd=.085+.032*np.sin(i*26+1.3*s)*(.5+.5*j)+.012*np.sin(j*9+i*5); q=-dd-T; h=top+(bot-top)*j
                    sl=.032*26*np.cos(i*26+1.3*s)*(.5+.5*j)/wd; nn=np.array([sl*s*.9,0,-1.]);nn/=np.linalg.norm(nn)
                    P.append((c+q,h,a_) if ax=='x' else (a_,h,c+q)); N.append((nn[2],0,nn[0]) if ax=='x' else tuple(nn)); U.append((i*1.3,j*(top-bot)/.5))
            I=[]
            for j in range(K-1):
                for i in range(n-1): q=j*n+i; I+=[(q,q+1,q+n+1),(q,q+n+1,q+n)]
            P=np.array(P);I=np.array(I); g=np.cross(P[I[0][1]]-P[I[0][0]],P[I[0][2]]-P[I[0][0]]); I=I if g@np.array(N[0])>0 else I[:,::-1]; V(z,'velvet').add(P,N,U,I)
        rod=[(c-T-.10,yy+WH+.18,a-WW/2-.3),(c-T-.10,yy+WH+.18,a+WW/2+.3)] if ax=='x' else [(a-WW/2-.3,yy+WH+.18,c-T-.10),(a+WW/2+.3,yy+WH+.18,c-T-.10)]; tube(V(z,'brass'),rod,.012,8)
    for k in range(nb):
        h=yy+.28+k*.46; r=R('x' if ax=='x' else 'z',[7,-5,11][k]); W(a-WW/2-.13,a+WW/2+.13,h,h+.15,-T-.055,-T-.03,'plank',.004,rot=r)
# main stairs: 16 steps
n=16
for k in range(n):
    za=6.6-4.2*k/n; zb=6.6-4.2*(k+1)/n; y=3.0*(k+1)/n; box(V('H','stair'),(T,y-.03,zb-.0),(SX+.02,y,za+.03),1.3,.008); box(V('H','trim'),(T,y-3./n,zb+.0),(SX-.006,y-.03,zb+4.2/n-.0),1.,.002)
    yd=-2.9*(k+1)/n; zc=2.4+4.2*k/n+(0 if k else .021); zd=2.4+4.2*(k+1)/n; box(V('A','plank'),(T,yd+2.9/n-.035 if k else -.035,zc-.02),(SX-T,yd+2.9/n if k else 0,zd),1.,.006); box(V('A','ceilA'),(T,yd,zd-.02),(SX-T,yd+2.9/n-.03,zd),1.,.002)
# side skirt, rail and balusters of the main stairs
sl=3.0/4.2; ang=np.degrees(np.arctan(sl))
for k in range(n*2):
    za=6.6-4.2*(k+.5)/(n*2); y=3.0*(np.ceil((k+1)/2))/n; 
    if za>5.55 or True:
        top=(6.6-za)*sl+.92; 
        if top<2.72 or za<5.4: tube(V('H','trim'),[(SX-.03,y,za),(SX-.03,y+.12,za),(SX-.03,(y+top)/2,za),(SX-.03,top-.1,za),(SX-.03,top,za)],[.019,.012,.021,.012,.015],7,cap=False)
for a,b in((6.62,2.42),): 
    pts=[(SX-.03,(6.6-q)*sl+.95,q) for q in np.linspace(a,b,10)]; tube(V('H','stair'),pts,.033,10)
box(V('H','trim'),(SX-.09,0,6.60),(SX+.03,1.12,6.72),1.,.012); lathe(V('H','trim'),(SX-.03,1.12,6.66),[(.0,.12),(.045,.10),(.058,.06),(.045,.02),(.03,0)][::-1],14)
# landing railing
for q in np.arange(2.5,5.5,.13): tube(V('L','trim'),[(SX+.04,Y1,q),(SX+.04,Y1+.3,q),(SX+.04,Y1+.55,q),(SX+.04,Y1+.92,q)],[.018,.012,.022,.013],7,cap=False)
for q in np.arange(.14,1.1,.13): tube(V('L','trim'),[(q,Y1,5.54),(q,Y1+.3,5.54),(q,Y1+.55,5.54),(q,Y1+.92,5.54)],[.018,.012,.022,.013],7,cap=False)
tube(V('L','stair'),[(SX+.04,Y1+.95,2.42),(SX+.04,Y1+.95,5.54)],.033,10); tube(V('L','stair'),[(SX+.04,Y1+.95,5.54),(T,Y1+.95,5.54)],.033,10)
for q in((SX+.04,2.42),(SX+.04,5.54)): box(V('L','trim'),(q[0]-.055,Y1,q[1]-.055),(q[0]+.055,Y1+1.12,q[1]+.055),1.,.012); lathe(V('L','trim'),(q[0],Y1+1.12,q[1]),[(.03,0),(.045,.02),(.058,.06),(.045,.10),(0,.12)],14)
# edges of the stair holes, wall between hall and cellar stairs
box(V('L','trim'),(T,YC-.02,5.5),(SX,Y1+.012,5.57),1,.004);box(V('L','trim'),(SX-.0,YC-.02,2.4),(SX+.07,Y1+.012,5.57),1,.004)
def strip(z,m,pts,n):   # planar polygon fan, vertex lit, subdivided coarsely
    P=np.array(pts,float); I=[(0,k,k+1) for k in range(1,len(P)-1)]; n=np.array(n,float); g=np.cross(P[1]-P[0],P[2]-P[0]); I=np.array(I); I=I if g@n>0 else I[:,::-1]; o=[a for a in range(3) if abs(n[a])<.9]; V(z,m).add(P,np.tile(n,(len(P),1)),P[:,o]/MAT[m][1],I)
for k in range(12):    # panelled side under the stairs (hall side) and plaster (cellar side)
    za=6.6-4.2*k/12;zb=6.6-4.2*(k+1)/12;ya=(6.6-za)*sl;yb=(6.6-zb)*sl
    strip('H','wains',[(SX,0,za),(SX,0,zb),(SX,yb-.02,zb),(SX,max(ya-.02,0),za)],(1,0,0)); strip('A','ceilA',[(T,ya-.20,za),(SX-T,ya-.20,za),(SX-T,yb-.20,zb),(T,yb-.20,zb)],(0,-1,0))
    strip('A','plA',[(SX-T,0,za),(SX-T,0,zb),(SX-T,max(.001,yb-.2),zb),(SX-T,max(0,ya-.2),za)],(-1,0,0)); strip('A','plA',[(T,YBC,za),(T,YBC,zb),(T,yb-.2,zb),(T,ya-.2,za)],(1,0,0))
    strip('A','plA',[(SX-T,YB,za),(SX-T,YB,zb),(SX-T,0,zb),(SX-T,0,za)],(-1,0,0))
    strip('A','plA',[(SX,YB,za),(SX,YB,zb),(SX,YBC,zb),(SX,YBC,za)],(1,0,0))
strip('A','plA',[(T,YBC,6.6),(SX,YBC,6.6),(SX,0,6.6),(T,0,6.6)],(0,0,-1)); strip('A','plA',[(0,YB,2.33),(SX,YB,2.33),(SX,YBC,2.33),(0,YBC,2.33)],(0,0,-1)); strip('A','plA',[(0,YB,2.4),(SX,YB,2.4),(SX,-.02,2.4),(0,-.02,2.4)],(0,0,1))
# wall with the cellar door (plane z=2.4, under the landing)
cx=.56; 
for s,nz in((2.34,-1),(2.46,1)):
    zz='H' if nz<0 else 'A'; mw='wpH' if nz<0 else 'plA'
    strip(zz,mw,[(cx-DW/2-.02,DH,s),(SX,DH,s),(SX,2.74,s),(cx-DW/2-.02,2.74,s)],(0,0,nz)); 
a=cx+DW/2; box(V('H','trim'),(a,0,2.33),(SX+.05,2.75,2.40),1,.005); box(V('A','trim'),(a,0,2.40),(SX-.004,2.75,2.44),1,.001); box(V('A','trim'),(SX-T-.004,0,2.436),(SX-.004,2.75,2.47),1,.004)   # the stop closes the slit beside the door
for zz,z0_,z1_ in(('H',2.32,2.40),('A',2.40,2.48)): box(V(zz,'trim'),(T,DH,z0_),(SX-.001 if zz=='A' else SX+.004,DH+.085,z1_),1,.004); box(V(zz,'trim'),(T,0,z0_),(T+.03,DH,z1_),1,.004)
# laundry chute: shaft across the kitchen, mouth in G, exit in the garage ceiling
bx=CHUTE['box']; box(V('K','trim'),(bx[0],0,T),(bx[1],YC,bx[3]),1.,.01); box(V('G','metal'),(CHUTE['x']-.31,CHUTE['y'],-.45),(CHUTE['x']+.31,CHUTE['y']+.02,T+.004),.8,.004); box(V('G','metal'),(CHUTE['x']-.31,CHUTE['y'],-.46),(CHUTE['x']+.31,CHUTE['y']+.62,-.44),.8,.004)
for s in(-1,1): box(V('G','metal'),(CHUTE['x']+s*.31-.01,CHUTE['y'],-.45),(CHUTE['x']+s*.31+.01,CHUTE['y']+.62,T+.004),.8,.004)
box(V('G','metal'),(CHUTE['x']-.31,CHUTE['y']+.60,-.45),(CHUTE['x']+.31,CHUTE['y']+.62,T+.004),.8,.004)
box(V('A','metal'),(CHUTE['x']-.36,YBC-.35,T),(CHUTE['x']+.36,YBC,.66),.8,.01); box(V('A','linen'),(4.55,YB,.15),(5.45,YB+.22,1.0),.5,.09); box(V('A','linen'),(4.75,YB+.15,.25),(5.3,YB+.36,.8),.5,.1,rot=R('y',20))
# fireplace
fx=SEC['S'][0]; f=V('S','brick'); box(f,(fx-.78,0,ZM+T),(fx-.47,1.06,ZM+T+.30),1.4,.01);box(f,(fx+.47,0,ZM+T),(fx+.78,1.06,ZM+T+.30),1.4,.01);box(f,(fx-.48,.78,ZM+T),(fx+.48,1.06,ZM+T+.30),1.4,.01);box(f,(fx-.47,0,ZM+T),(fx+.47,.80,ZM+T+.02),1.4,.0);box(V('S','stone'),(fx-.95,0,ZM+T),(fx+.95,.045,ZM+T+.72),1.,.01)
box(V('S','trim'),(fx-.95,1.10,ZM+T),(fx+.95,1.17,ZM+T+.38),1.,.012);box(V('S','trim'),(fx-.88,1.05,ZM+T),(fx+.88,1.10,ZM+T+.33),1.,.012)
for a,b,h in((-.27,.16,.10),(.0,.22,.10),(-.1,.2,.20)): tube(V('S','plank'),[(fx+a-.18,h,ZM+T+b-.04),(fx+a+.35,h+.02,ZM+T+b+.05)],.048,9)
# kitchen counter with sink
kd=V('K','door'); box(kd,(7.55,.09,T),(9.3,.12,.58),1.3,.003)
for a,b in((7.55,7.57),(8.13,8.15),(8.71,8.73),(9.28,9.30)): box(kd,(a,.12,T),(b,.86,.58),1.3,.002)
for a,b in((7.55,7.575),(8.125,8.155),(8.705,8.735),(9.275,9.30)): box(kd,(a,.09,.58),(b,.86,.60),1.3,.002)
box(kd,(7.575,.815,.58),(9.275,.86,.5985),1.3,.002); box(kd,(7.575,.09,.58),(9.275,.135,.5985),1.3,.002); box(V('K','trim'),(7.55,0,T),(9.3,.09,.55),1.,.002)
for l,h in(((7.52,.86,T),(8.06,.905,.64)),((8.74,.86,T),(9.33,.905,.64)),((8.06,.86,T),(8.74,.905,.17)),((8.06,.86,.53),(8.74,.905,.64))): box(V('K','stone'),l,h,1.,.0015)
st=V('K','steel')
for l,h in(((8.03,.904,.14),(8.77,.913,.18)),((8.03,.904,.52),(8.77,.913,.56)),((8.03,.904,.18),(8.07,.913,.52)),((8.73,.904,.18),(8.77,.913,.52)),((8.062,.74,.172),(8.072,.9045,.528)),((8.728,.74,.172),(8.738,.9045,.528)),((8.072,.74,.172),(8.728,.9045,.182)),((8.072,.74,.518),(8.728,.9045,.528)),((8.062,.73,.172),(8.738,.742,.528))): box(st,l,h,.6,.002)
lathe(V('K','metal'),(8.4,.742,.35),[(.034,0),(.030,.004),(.0,.002)],16); tube(V('K','brass'),[(8.4,.90,.13),(8.4,1.12,.13),(8.4,1.19,.18),(8.4,1.18,.27),(8.4,1.13,.29)],.014,9)
# gas ring and iron support under the pot
gx,gz=5.84,.565; lathe(V('K','metal'),(gx,.944,gz),[(.062,0),(.062,.012),(.052,.018),(.030,.018),(.026,.010),(0,.010)],20)
for q in range(4):
    a=np.pi/4+q*np.pi/2; c_,s_=np.cos(a),np.sin(a); tube(V('K','steel'),[(gx+.125*c_,.944,gz+.125*s_),(gx+.118*c_,.990,gz+.118*s_),(gx+.03*c_,.994,gz+.03*s_)],.005,6)
box(V('K','trim'),(7.6,1.72,T),(9.3,1.75,.28),1.,.006)   # shelf
# bed: mattress, pillow, blanket on the iron frame
bx,by,bz=8.35,Y1,5.55; box(V('B','linen'),(bx-.42,by+.50,bz-.93),(bx+.42,by+.66,bz+.93),.5,.05,seg=.3); box(V('B','linen'),(bx-.32,by+.65,bz-.88),(bx+.32,by+.78,bz-.50),.4,.06,seg=.2,rot=R('y',6)); box(V('B','velvet'),(bx-.47,by+.40,bz-.15),(bx+.47,by+.685,bz+.95),.5,.06,seg=.25)
# rugs (thin, vertex lit)
for z,x0,x1,z0,z1,y in(('S',4.6,6.8,5.2,7.1,0),('H',1.75,2.85,2.6,7.6,0),('B',5.2,7.1,5.7,7.4,Y1),('G',5.3,6.7,1.9,3.5,Y1)): box(V(z,'rug'),(x0,y,z0),(x1,y+.012,z1),.9,.004,seg=.25)
# stove pipe, garage beams, pipes
bx,bz=2.15,.75; hd=V('A','metal'); lathe(hd,(bx,YB+1.70,bz),[(.36,0),(.37,.05),(.10,.34),(.10,.36)],22); lathe(hd,(bx,YB+1.70,bz),[(.095,.35),(.355,.05),(.35,0),(.36,0)],22); tube(hd,[(bx,YB+2.04,bz),(bx,YBC,bz)],.095,14)
for q in(-1,1): tube(hd,[(bx+q*.34,YB+1.74,bz),(bx+q*.34,YBC,bz)],.006,5)
for a,t_,h in((20,.5,.30),(95,.42,.33),(160,.55,.28),(235,.38,.35),(300,.5,.31)):
    c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a)); tube(V('A','char'),[(bx-.17*c_,YB+.60,bz-.17*s_),(bx+.20*c_,YB+.60+h*t_*1.25,bz+.20*s_)],[.036,.030],8)
for q in(1.6,3.2,4.8,6.4,8.0): box(V('A','plank'),(q-.07,YBC-.16,T),(q+.07,YBC,Z1-T),1.2,.008,seg=.6)
for q,r in((8.75,.035),(8.9,.022)): tube(V('A','metal'),[(9.25,YB,q),(9.25,YB+2.2,q),(9.2,YB+2.35,q),(5.,YB+2.35,q)],r,8)
# --- movable parts, built around their own pivot
D={}
def dyn(n): D[n]={}; return lambda m: D[n].setdefault(m,Buf())
g=dyn('door'); w=DW-.012; h=DH-.01; t=.02
box(g('door'),(0,.005,-t*.5),(w,h,t*.5),1.3,.003)
for a,b,c_,d_ in((0,.11,0,h),(w-.11,w,0,h),(0,w,0,.2),(0,w,h-.12,h),(0,w,.92,1.06),(w/2-.05,w/2+.05,0,h)):
    for s in(-1,1): box(g('door'),(a,c_+.005,s*t*.5),(b,d_,s*(t*.5+.012)),1.3,.005)
for s in(-1,1): box(g('brass'),(w-.085,.93,s*.022),(w-.045,1.10,s*.027),.3,.002); tube(g('brass'),[(w-.065,1.02,s*.02),(w-.065,1.02,s*.07)],.008,8); lathe(g('brass'),(w-.065,1.02,s*.07),[(0,-.026),(.02,-.018),(.027,0),(.02,.018),(0,.026)],14)
g=dyn('front'); w=FRONT['w']-.01; h=FRONT['h']
box(g('door'),(0,.005,-.022),(w,h,.022),1.3,.004)
for a,b,c_,d_ in((0,.13,0,h),(w-.13,w,0,h),(0,w,0,.24),(0,w,h-.14,h),(0,w,.95,1.10),(0,w,1.5,1.6)): box(g('door'),(a,c_+.005,-.036),(b,d_,-.02),1.3,.007)
box(g('brass'),(w-.10,.90,-.042),(w-.04,1.14,-.035),.3,.003); lathe(g('brass'),(w-.07,1.05,-.085),[(0,-.03),(.024,-.02),(.031,0),(.024,.02),(0,.03)],14)
for k,(y,r) in enumerate(((1.35,9),(.62,-7),(1.86,-4))): box(dyn(f'plank{k}')('plank'),(-.72,-.075,-.016),(.72,.075,.016),1.,.005,rot=R('z',r),center=(0,0,0))
g=dyn('chain')
for k in range(17):
    a=k/16*2-1; c0=np.array([a*.42,-.10*(1-a*a),0]); th=np.linspace(0,2*np.pi,11); e=[c0+(np.array([np.cos(q)*.034,np.sin(q)*.020,0]) if k%2 else np.array([np.cos(q)*.034,0,np.sin(q)*.020])) for q in th]; tube(g('steel'),e,.0062,5,cap=False)
box(g('brass'),(-.035,-.20,-.014),(.035,-.13,.014),.2,.006); tube(g('steel'),[(-.022,-.13,0),(-.022,-.09,0),(-.012,-.075,0),(.012,-.075,0),(.022,-.09,0),(.022,-.13,0)],.006,7)
g=dyn('gdoor'); q=GDOOR['w']/2-.01; box(g('gdoor'),(-q,0,-.03),(q,GDOOR['h']-.01,.03),1.1,.006,grain=1); box(g('metal'),(-.25,.9,-.05),(.25,.94,-.03),.5,.005)
def key(n,m,s=1):
    g=dyn(n); th=np.linspace(0,2*np.pi,15); tube(g(m),[(0,.030*np.cos(a)*s+.062*s,.024*np.sin(a)*s) for a in th],.0050*s,7,cap=False); tube(g(m),[(0,.034*s,0),(0,-.060*s,0)],.0052*s,8); box(g(m),(-.002*s,-.060*s,0),(.002*s,-.036*s,.024*s),.2,.0008); box(g(m),(-.002*s,-.030*s,0),(.002*s,-.022*s,.016*s),.2,.0008)
key('key','brass',1.35); key('carkey','steel',1.1); g=D['carkey']; box(g.setdefault('velvet',Buf()),(-.006,.02,-.02),(.006,.09,.02),.2,.005)
g=dyn('battery'); box(g('steel'),(-.13,0,-.085),(.13,.17,.085),.3,.008); box(g('trim'),(-.132,.17,-.087),(.132,.192,.087),.3,.006); 
for s,m in((-1,'brass'),(1,'steel')): lathe(g(m),(s*.085,.192,-.04),[(.014,0),(.013,.022),(0,.022)],12)
g=dyn('trap'); th=np.linspace(0,np.pi,13)
for s in(-1,1):
    tube(g('metal'),[(.17*np.cos(a),.018,s*.17*np.sin(a)) for a in th],.009,6)
    for a in np.linspace(.22,np.pi-.22,9): tube(g('metal'),[(.17*np.cos(a),.02,s*.17*np.sin(a)),(.165*np.cos(a),.068,s*.165*np.sin(a))],[.009,.001],5,cap=False)
lathe(g('metal'),(0,.02,0),[(.055,0),(.05,.008),(0,.010)],14); box(g('metal'),(-.27,.004,-.016),(.27,.014,.016),.4,.003)
g=dyn('trapshut')
for s in(-1,1):
    tube(g('metal'),[(.17*np.cos(a),.02+.16*np.sin(a),s*.012) for a in th],.009,6)
    for a in np.linspace(.22,np.pi-.22,9): tube(g('metal'),[(.17*np.cos(a),.02+.16*np.sin(a),s*.012),(.15*np.cos(a),.02+.15*np.sin(a),-s*.03)],[.009,.001],5,cap=False)
box(g('metal'),(-.27,.004,-.016),(.27,.014,.016),.4,.003)
g=dyn('cane'); tube(g('trim'),[(0,-.02,0),(0,.3,0),(.004,.6,0),(0,.84,0),(0,.90,.012),(0,.935,.045),(0,.93,.085),(0,.895,.11)],[.0105,.0125,.0135,.0135,.0135,.0135,.0135,.012],9); lathe(g('metal'),(0,-.03,0),[(0,0),(.013,.002),(.013,.04)],10)
g=dyn('bulb'); tube(g('trim'),[(0,0,0),(0,-.52,0)],.005,6); tube(g('metal'),[(0,-.52,0),(0,-.60,0)],[.019,.023],10)
g=dyn('switch'); box(g('brass'),(-.04,-.06,0),(.04,.06,.008),.3,.003); box(g('trim'),(-.008,-.018,.006),(.008,.018,.022),.3,.002)
g=dyn('dart'); tube(g('steel'),[(0,0,.07),(0,0,0),(0,0,-.04)],[.001,.006,.006],7); tube(g('velvet'),[(0,0,-.04),(0,0,-.075)],[.006,.014],7)
g=dyn('hatch'); box(g('metal'),(-.305,0,-.008),(.305,.60,.008),.8,.005); box(g('brass'),(-.08,.05,.008),(.08,.075,.03),.3,.004)
g=dyn('shard')
for k in range(9): a=rng.random()*6.3;r=.05+.13*rng.random();s=.02+.03*rng.random(); box(g('tile'),(r*np.cos(a)-s,0,r*np.sin(a)-s*.6),(r*np.cos(a)+s,.006,r*np.sin(a)+s*.6),.9,.002,rot=R('y',rng.random()*360))
MV=[]
for q in(7.58,8.16,8.74):
    m={}; g=lambda n:m.setdefault(n,Buf()); box(g('door'),(q,.14,.60),(q+.54,.81,.612),1.3,.003)
    for l,h in(((q,.14,.61),(q+.07,.81,.624)),((q+.47,.14,.61),(q+.54,.81,.624)),((q+.07,.14,.61),(q+.47,.22,.624)),((q+.07,.73,.61),(q+.47,.81,.624))): box(g('door'),l,h,1.3,.004)
    tube(g('brass'),[(q+.50,.56,.622),(q+.50,.56,.645),(q+.50,.66,.645),(q+.50,.66,.622)],.005,6); MV.append(dict(z='K',kind='turn',amt=-105,name='placard',piv=(q,.0,.60),rot=0,spot=(q+.27,.121,.36),room=(.46,.58 if q!=8.16 else .55),box=(q,.14,.60,q+.54,.81,.645),mats={n:b.get() for n,b in m.items()}))
if __name__=='__main__':
    # chart packing of the panels, per zone
    atlas={}; N=1024; PAD=3
    for z in RECT:
        L=[p for p in panels if p['z']==z]; lo,hi=20,300
        def pack(d):
            x=y=PAD;rowh=0;res=[]
            for p in sorted(L,key=lambda p:-min(p['u'][1]-p['u'][0],p['v'][1]-p['v'][0])):
                a,b=p['u'][1]-p['u'][0],p['v'][1]-p['v'][0]; rot=b>a; w,h=(b,a) if rot else (a,b); w=int(np.ceil(w*d));h=int(np.ceil(h*d))
                if x+w+PAD>N: x=PAD;y+=rowh+PAD*2;rowh=0
                if y+h+PAD>N or w+2*PAD>N: return None
                res.append((p,x,y,w,h,rot)); x+=w+2*PAD; rowh=max(rowh,h)
            return res
        for _ in range(24):
            m=(lo+hi)/2
            if pack(m): lo=m
            else: hi=m
        atlas[z]=pack(lo); print(z,'px/m',round(lo,1),len(L))
    pan={}; caster=Buf()
    for z,R_ in atlas.items():
        for p,x,y,w,h,rot in R_:
            us={*p['u']};vs={*p['v']}
            for a0,a1,b0,b1 in p['holes']: us|={max(a0,p['u'][0]),min(a1,p['u'][1])};vs|={max(b0,p['v'][0]),min(b1,p['v'][1])}
            def fine(s,st):
                s=sorted(s);o=[s[0]]
                for q in s[1:]: k=max(1,int(np.ceil((q-o[-1])/st)));o+=list(np.linspace(o[-1],q,k+1)[1:])
                return np.array(o)
            us=fine(us,9);vs=fine(vs,9); P=[];I=[];UV=[];LM=[]
            for i in range(len(us)-1):
                for j in range(len(vs)-1):
                    cu,cv=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
                    if any(a0<cu<a1 and b0<cv<b1 for a0,a1,b0,b1 in p['holes']): continue
                    k=len(P)
                    for a,b in((us[i],vs[j]),(us[i+1],vs[j]),(us[i+1],vs[j+1]),(us[i],vs[j+1])):
                        P.append(p['o']+p['ua']*a+p['va']*b); s=MAT[p['m']][1]; UV.append((a/s,b/s)); fu=(a-p['u'][0])/(p['u'][1]-p['u'][0]);fv=(b-p['v'][0])/(p['v'][1]-p['v'][0]); fa,fb=(fv,fu) if rot else (fu,fv); LM.append(((x+.5+fa*(w-1))/N,(y+.5+fb*(h-1))/N))
                    I+=[(k,k+1,k+2),(k,k+2,k+3)]
            if not P: continue
            P=np.array(P);I=np.array(I);g_=np.cross(P[1]-P[0],P[2]-P[0]); I=I if g_@p['n']>0 else I[:,::-1]; n=np.tile(p['n'],(len(P),1))
            pan.setdefault((z,p['m']),Buf()).add(P,n,UV,I,LM); caster.add(P,n,UV,I)
    strips=[b for (z,m),b in bufs.items() if m in('wains','plA','wpH')]
    for b in strips:
        q=b.get(); caster.add(q[0],q[1],q[2],q[4])
    pickle.dump(dict(pan={k:b.get() for k,b in pan.items()},vert={k:b.get() for k,b in bufs.items()},dyn={n:{m:b.get() for m,b in d.items()} for n,d in D.items()},caster=caster.get(),mv=MV),open(S+'house.pkl','wb'))
    tv=sum(len(b.get()[4]) for b in bufs.values()); print('trim tris',tv,'panel tris',sum(len(b.get()[4]) for b in pan.values()),'dyn',{n:sum(len(b.get()[4]) for b in d.values()) for n,d in D.items()})
