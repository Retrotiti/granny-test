"""Builds the shell, trims, movable parts and props; writes /scratch/house.pkl (arrays) and game/data/textures."""
from paths import ROOT,WORK
import sys,os,glob,pickle,json,numpy as np
from geo import *; from layout import *
S=WORK+''; A=S+'cc0/files/'; rng=np.random.default_rng(3)
# name: texture, metres per repeat, tint, roughness factor, px
MAT={'wpB':('decrepit_wallpaper',1.6,(.60,.72,.74),1),'wpL':('decrepit_wallpaper',1.6,(.74,.72,.52),1),'wpG':('quatrefoil_jacquard_fabric',.55,(.62,.42,.42),1),'wpH':('decrepit_wallpaper',1.6,(.55,.72,.56),1),'wpS':('decrepit_wallpaper',1.6,(.98,.72,.50),1),
'wains':('wooden_panels',1.9,(.80,.72,.66),1),'tile':('long_white_tiles',.9,(.80,.82,.74),1.2),'plK':('blue_plaster_weathered',2.2,(.95,.95,.82),1),'plA':('cracked_concrete_wall',2.6,(.72,.70,.68),1),'ceil':('white_plaster_rough_01',2.4,(1.,.98,.95),1),'ceilA':('weathered_planks',1.6,(.75,.7,.65),1),
'flB':('old_wooden_floor_02',1.9,(.82,.78,.74),1.05),'flL':('old_wood_floor',1.8,(.95,.85,.75),1),'flG':('wood_floor_worn',2.0,(.55,.42,.36),1),'flH':('herringbone_parquet',1.5,(.50,.38,.28),.9),'flS':('old_wooden_floor_02',1.9,(.92,.80,.72),1),'flK':('worn_tile_floor',1.6,(1.05,1.05,1.),.9),'flA':('garage_floor',2.6,(.72,.72,.74),1),
'wpT':('decrepit_wallpaper',1.6,(.86,.42,.34),1),'wpQ':('quatrefoil_jacquard_fabric',.55,(.34,.46,.36),1),'wpC':('decrepit_wallpaper',1.6,(.66,.62,.56),1),'wpE':('decrepit_wallpaper',1.6,(1.,.70,.66),1),'plW':('blue_plaster_weathered',2.2,(.86,1.,.96),1),'tileW':('long_white_tiles',.9,(.70,.86,.84),1.1),'plV':('plaster_stone_wall_02',2.0,(.66,.58,.50),1),'plM':('cracked_concrete_wall',2.6,(.60,.68,.58),1),
'flT':('herringbone_parquet',1.5,(.46,.32,.24),.9),'flQ':('old_wood_floor',1.8,(.70,.56,.46),1),'flC':('old_wood_floor',1.8,(.88,.78,.70),1),'flW':('interior_tiles',1.3,(.62,.68,.66),.8),'flE':('old_wooden_floor_02',1.9,(.92,.84,.78),1.05),'flV':('garage_floor',2.6,(.56,.48,.40),1),'flM':('garage_floor',2.6,(.66,.70,.66),1),
'enamel':('old_enamel',1.2,(.93,.93,.90),1),'book':('book_spines',1.,(1,1,1),1),'dessin':('child_drawings',1.,(1,1,1),1),'cloth':('rough_linen',.6,(.92,.86,.74),1),'bottle':('concrete_floor_worn_001',.5,(.07,.13,.06),.25),'paintr':('wood_cabinet_worn_long',.6,(.95,.32,.26),1),'paintb':('wood_cabinet_worn_long',.6,(.40,.66,.88),1),'painty':('wood_cabinet_worn_long',.6,(1.25,.95,.40),1),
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
STYLE={'B':('wpB',None,'flB'),'L':('wpL','wains','flL'),'G':('wpG',None,'flG'),'H':('wpH','wains','flH'),'S':('wpS','wains','flS'),'K':('plK','tile','flK'),'A':('plA',None,'flA'),'T':('wpT','wains','flT'),'Q':('wpQ','wains','flQ'),'C':('wpC','wains','flC'),'W':('plW','tileW','flW'),'E':('wpE',None,'flE'),'V':('plV',None,'flV'),'M':('plM',None,'flM')}; WH0={'L':.95,'H':1.0,'S':1.0,'K':1.45,'T':1.0,'Q':1.0,'C':.95,'W':1.45}; LOW='AVM'   # LMN: size of the light pictures of the largest rooms; LOW: cellar rooms, without mouldings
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
        if w[1]==ax and abs(w[2]-c)<.01 and z==w[0]: r.append((w[3]-w[7]/2,w[3]+w[7]/2,w[4]+w[6],w[4]+w[6]+w[8]))
    if z=='H' and ax=='z' and c==Z1: r.append((FRONT['x']-FRONT['w']/2,FRONT['x']+FRONT['w']/2,0,FRONT['h']+.42))
    if z=='A' and ax=='z' and c==Z1: r.append((GDOOR['x']-GDOOR['w']/2,GDOOR['x']+GDOOR['w']/2,YB,YB+GDOOR['h']))
    if z=='G' and ax=='z' and c==Z0: r.append((CHUTE['x']-.31,CHUTE['x']+.31,CHUTE['y'],CHUTE['y']+.62))
    return r
for z,(x0,x1,z0,z1,y0,y1) in RECT.items():
    w,ws,fl=STYLE[z]; ms=[(w,y0,y1)] if not ws else [(ws,y0,y0+WH0[z]),(w,y0+WH0[z],y1)]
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
        if z not in LOW:
            for a,b in [w for q in segs for w in cut(*q,[(2.34,6.6)] if st else [])]: B('trim',a,b,y0,y0+.13,.022); B('trim',a,b,y0+.13,y0+.15,.012)
            for a,b in cut(a0+T,a1-T,[(2.34,2.88)] if st else []): B('trim',a,b,y1-.07,y1,.05,.02); B('trim',a,b,y1-.10,y1-.07,.025,.01)
            if ws:
                pp=a0+T
                for o in ops+[(a1-T+.09,0,-9)]:
                    if o[2]>=y0+WH0[z]: continue
                    for a,b in cut(pp,o[0]-.09,[(2.34,5.29)] if st else []): B('trim',a,b,y0+WH0[z]-.02,y0+WH0[z]+.035,.03,.01)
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
    panel(z,'ceil' if z not in LOW else 'ceilA',(0,y1,0),(1,0,0),(0,0,1),(0,-1,0),x0+T,x1-T,z0+T,z1-T,ch)
# jamb linings (close the wall thickness)
def lining(z,ax,c,a0,a1,y0,y1,sill,dep=T,half=0):
    e=.018; c0,c1=(c-dep-.002 if half<=0 else c),(c+dep+.002 if half>=0 else c)   # 2 mm proud of the wall: never in the same plane
    def b(l0,l1,y,Y): 
        l=(c0,y,l0) if ax=='x' else (l0,y,c0); h=(c1,Y,l1) if ax=='x' else (l1,Y,c1); box(V(z,'trim'),l,h,1.,.003)
    b(a0-e,a0+.004,y0,y1);b(a1-.004,a1+e,y0,y1);b(a0-e,a1+e,y1-.004,y1+e)
    if sill: b(a0-e,a1+e,y0-e,y0+.004)
for d in DOORS:
    if d[0]=='D7': continue
    for z in d[5:7]: lining(z,d[1],d[2],d[3]-DW/2,d[3]+DW/2,d[4],d[4]+DH,True,half=-1 if abs(RECT[z][1 if d[1]=='x' else 3]-d[2])<.01 else 1)
lining('H','z',Z1-.0,FRONT['x']-FRONT['w']/2,FRONT['x']+FRONT['w']/2,0,FRONT['h']+.42,True); lining('A','z',Z1,GDOOR['x']-GDOOR['w']/2,GDOOR['x']+GDOOR['w']/2,YB,YB+GDOOR['h'],True)
# windows
for z,ax,c,a,y,nb,WS,WW,WH in WINDOWS:
    sg=side(z,ax,c); lining(z,ax,c,a-WW/2,a+WW/2,y+WS,y+WS+WH,True)   # sg: towards the inside of the room
    def W(a0,a1,y0,y1,d0,d1,m='trim',bev=.006,rot=None):
        l=(c-sg*d0,y0,a0) if ax=='x' else (a0,y0,c-sg*d0); h=(c-sg*d1,y1,a1) if ax=='x' else (a1,y1,c-sg*d1); box(V(z,m),l,h,MAT[m][1],bev,rot=rot)
    yy=y+WS; f=.045
    W(a-WW/2,a-WW/2+f,yy,yy+WH,-.01,.035);W(a+WW/2-f,a+WW/2,yy,yy+WH,-.01,.035);W(a-WW/2,a+WW/2,yy,yy+f,-.0115,.0335);W(a-WW/2,a+WW/2,yy+WH-f,yy+WH,-.0115,.0335);W(a-.03,a+.03,yy,yy+WH,-.015,.035)
    for k in(.36,.69): W(a-WW/2,a+WW/2,yy+WH*k-.013,yy+WH*k+.013,-.008,.028)
    # curtains
    if z in 'BSGLTQE':
        for s in(-1,1):
            n=34;u=np.linspace(0,1,n);top=yy+WH+.16;bot=y+.06 if z!='L' else yy-.25;K=14;v=np.linspace(0,1,K); P=[];N=[];U=[]
            wd=.34
            for j in v:
                pinch=1-.45*np.exp(-((j-.55)/.16)**2); 
                for i in u:
                    a_=a+s*(WW/2+.13-(i*wd)*pinch); dd=.085+.032*np.sin(i*26+1.3*s)*(.5+.5*j)+.012*np.sin(j*9+i*5); q=sg*(dd+T); h=top+(bot-top)*j
                    sl=.032*26*np.cos(i*26+1.3*s)*(.5+.5*j)/wd; nn=np.array([sl*s*.9,0,sg]);nn/=np.linalg.norm(nn)
                    P.append((c+q,h,a_) if ax=='x' else (a_,h,c+q)); N.append((nn[2],0,nn[0]) if ax=='x' else tuple(nn)); U.append((i*1.3,j*(top-bot)/.5))
            I=[]
            for j in range(K-1):
                for i in range(n-1): q=j*n+i; I+=[(q,q+1,q+n+1),(q,q+n+1,q+n)]
            P=np.array(P);I=np.array(I); g=np.cross(P[I[0][1]]-P[I[0][0]],P[I[0][2]]-P[I[0][0]]); I=I if g@np.array(N[0])>0 else I[:,::-1]; V(z,'velvet').add(P,N,U,I)
        rod=[(c+sg*(T+.10),yy+WH+.18,a-WW/2-.3),(c+sg*(T+.10),yy+WH+.18,a+WW/2+.3)] if ax=='x' else [(a-WW/2-.3,yy+WH+.18,c+sg*(T+.10)),(a+WW/2+.3,yy+WH+.18,c+sg*(T+.10))]; tube(V(z,'brass'),rod,.012,8)
    for k in range(nb):
        h=yy+.28+k*.46; r=R('x' if ax=='x' else 'z',[7,-5,11][k]); W(a-WW/2-.13,a+WW/2+.13,h,h+.15,-T-.055,-T-.03,'plank',.004,rot=r)
# main stairs: 16 steps
n=16
for k in range(n):
    za=6.6-4.2*k/n; zb=6.6-4.2*(k+1)/n; y=3.0*(k+1)/n; box(V('H','stair'),(T,y-.03,zb-.0),(SX+.02,y,za+.03),1.3,.008); box(V('H','trim'),(T,y-3./n-(.02 if k else 0),zb+.0),(SX-.006,y-.03,zb+4.2/n-.0),1.,.002)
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
box(V('L','trim'),(T,YC-.02,5.5),(SX,Y1+.012,5.57),1,.004);box(V('L','trim'),(0,YC-.03,2.38),(T+.006,Y1+.02,5.56),1,.002);box(V('L','trim'),(SX-.0,YC-.02,2.4),(SX+.07,Y1+.012,5.57),1,.004)
def strip(z,m,pts,n):   # planar polygon fan, vertex lit, subdivided coarsely
    P=np.array(pts,float); I=[(0,k,k+1) for k in range(1,len(P)-1)]; n=np.array(n,float); g=np.cross(P[1]-P[0],P[2]-P[0]); I=np.array(I); I=I if g@n>0 else I[:,::-1]; o=[a for a in range(3) if abs(n[a])<.9]; V(z,m).add(P,np.tile(n,(len(P),1)),P[:,o]/MAT[m][1],I)
for k in range(12):    # panelled side under the stairs (hall side) and plaster (cellar side)
    za=6.6-4.2*k/12;zb=6.6-4.2*(k+1)/12;ya=(6.6-za)*sl;yb=(6.6-zb)*sl
    strip('H','wains',[(SX,0,za),(SX,0,zb),(SX,yb-.02,zb),(SX,max(ya-.02,0),za)],(1,0,0)); strip('A','ceilA',[(T,ya-.20,za),(SX-T,ya-.20,za),(SX-T,yb-.20,zb),(T,yb-.20,zb)],(0,-1,0))
    strip('A','plA',[(SX-T,0,za),(SX-T,0,zb),(SX-T,max(.001,yb-.2),zb),(SX-T,max(0,ya-.2),za)],(-1,0,0)); strip('A','plA',[(T,YBC,za),(T,YBC,zb),(T,yb-.2,zb),(T,ya-.2,za)],(1,0,0))
    strip('A','plA',[(SX-T,YB,za),(SX-T,YB,zb),(SX-T,0,zb),(SX-T,0,za)],(-1,0,0))
    strip('A','plA',[(SW,YB,za),(SW,YB,zb),(SW,YBC,zb),(SW,YBC,za)],(1,0,0))
strip('A','plA',[(T,YBC,6.6),(SX,YBC,6.6),(SX,0,6.6),(T,0,6.6)],(0,0,-1)); strip('A','plA',[(0,YB,2.33),(SW,YB,2.33),(SW,YBC,2.33),(0,YBC,2.33)],(0,0,-1)); strip('A','plA',[(SW,YB,2.33),(SW,YB,2.4),(SW,YBC,2.4),(SW,YBC,2.33)],(1,0,0)); strip('A','plA',[(SX-T,YB,6.6),(SW,YB,6.6),(SW,YBC,6.6),(SX-T,YBC,6.6)],(0,0,1)); strip('A','plA',[(0,YB,2.4),(SX,YB,2.4),(SX,-.02,2.4),(0,-.02,2.4)],(0,0,1))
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
box(kd,(7.575,.815,.58),(9.275,.86,.5985),1.3,.002); box(kd,(7.575,.09,.58),(9.275,.135,.5985),1.3,.002); box(V('K','trim'),(7.55,0,T),(9.3,.09,.55),1.,.002); box(kd,(9.301,.0,T),(XK-T-.001,.859,.60),1.3,.003)
for l,h in(((7.52,.86,T),(8.06,.905,.64)),((8.74,.86,T),(XK-T-.0005,.905,.64)),((8.06,.86,T),(8.74,.905,.17)),((8.06,.86,.53),(8.74,.905,.64))): box(V('K','stone'),l,h,1.,.0015)
st=V('K','steel')
for l,h in(((8.03,.904,.14),(8.77,.913,.18)),((8.03,.904,.52),(8.77,.913,.56)),((8.03,.904,.18),(8.07,.913,.52)),((8.73,.904,.18),(8.77,.913,.52)),((8.062,.74,.172),(8.072,.9045,.528)),((8.728,.74,.172),(8.738,.9045,.528)),((8.072,.74,.172),(8.728,.9045,.182)),((8.072,.74,.518),(8.728,.9045,.528)),((8.062,.73,.172),(8.738,.742,.528))): box(st,l,h,.6,.002)
lathe(V('K','metal'),(8.4,.742,.35),[(.034,0),(.030,.004),(.0,.002)],16); tube(V('K','brass'),[(8.4,.90,.13),(8.4,1.12,.13),(8.4,1.19,.18),(8.4,1.18,.27),(8.4,1.13,.29)],.014,9)
# gas ring and iron support under the pot
gx,gz=5.84,.565; lathe(V('K','metal'),(gx,.944,gz),[(.062,0),(.062,.012),(.052,.018),(.030,.018),(.026,.010),(0,.010)],20)
for q in range(4):
    a=np.pi/4+q*np.pi/2; c_,s_=np.cos(a),np.sin(a); tube(V('K','steel'),[(gx+.125*c_,.944,gz+.125*s_),(gx+.118*c_,.990,gz+.118*s_),(gx+.03*c_,.994,gz+.03*s_)],.005,6)
box(V('K','trim'),(6.5,1.86,T),(7.42,1.89,.28),1.,.006)   # shelf
for q in(6.62,7.30): box(V('K','trim'),(q-.012,1.66,T),(q+.012,1.86,T+.03),1.,.003); box(V('K','trim'),(q-.012,1.835,T+.03),(q+.012,1.859,.24),1.,.003)
# bed: mattress, pillow, blanket on the iron frame
bx,by,bz=9.25,Y1,7.85; box(V('B','linen'),(bx-.42,by+.50,bz-.93),(bx+.42,by+.66,bz+.93),.5,.05,seg=.3); box(V('B','linen'),(bx-.32,by+.65,bz-.88),(bx+.32,by+.78,bz-.50),.4,.06,seg=.2,rot=R('y',6)); box(V('B','velvet'),(bx-.47,by+.40,bz-.15),(bx+.47,by+.685,bz+.95),.5,.06,seg=.25)
# rugs (thin, vertex lit)
for z,x0,x1,z0,z1,y in(('S',5.0,7.4,6.95,8.5,0),('H',1.75,2.95,2.6,10.4,0),('B',5.6,7.9,8.5,10.6,Y1),('G',5.3,6.7,1.9,3.7,Y1),('L',1.9,3.0,1.8,9.6,Y1),('C',4.35,13.5,5.6,6.3,Y1),('T',10.55,14.5,1.3,4.5,0),('Q',12.1,14.9,9.4,12.3,0),('E',11.2,13.5,8.5,11.0,Y1)): box(V(z,'rug'),(x0,y,z0),(x1,y+.012,z1),.9,.004,seg=.3)
# stove pipe, garage beams, pipes
bx,bz=2.15,.75; hd=V('A','metal'); lathe(hd,(bx,YB+1.70,bz),[(.36,0),(.37,.05),(.10,.34),(.10,.36)],22); lathe(hd,(bx,YB+1.70,bz),[(.095,.35),(.355,.05),(.35,0),(.36,0)],22); tube(hd,[(bx,YB+2.04,bz),(bx,YBC,bz)],.095,14)
for q in(-1,1): tube(hd,[(bx+q*.34,YB+1.74,bz),(bx+q*.34,YBC,bz)],.006,5)
for a,t_,h in((20,.5,.30),(95,.42,.33),(160,.55,.28),(235,.38,.35),(300,.5,.31)):
    c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a)); tube(V('A','char'),[(bx-.17*c_,YB+.60,bz-.17*s_),(bx+.20*c_,YB+.60+h*t_*1.25,bz+.20*s_)],[.036,.030],8)
for z,Q_,a_,b_ in(('A',(1.6,3.2,4.8,6.4,8.0),T,Z1-T),('V',(10.4,11.5,12.9,14.1),T,ZM-T),('M',(10.5,11.6,13.0,14.2),ZM+T,Z1-T)):
    for q in Q_: box(V(z,'plank'),(q-.07,YBC-.16,a_),(q+.07,YBC,b_),1.2,.008,seg=.6)
for q,r in((8.75,.035),(8.9,.022)): tube(V('A','metal'),[(9.44,YB,q),(9.44,YB+2.2,q),(9.39,YB+2.35,q),(5.,YB+2.35,q)],r,8)
# ---- dining room: long table under its cloth, plates and cutlery
def ring(buf,loops,uvs,close=True):
    "skin over closed loops of points (same number each); normals from the surface itself"
    L=np.array(loops,float); K,n=L.shape[:2]; L=np.concatenate([L,L[:,:1]],1); du=np.roll(L[:,:-1],-1,1)-np.roll(L[:,:-1],1,1); du=np.concatenate([du,du[:,:1]],1); dv=np.gradient(L,axis=0); N=np.cross(dv,du); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(L[K//2],axis=0),axis=1)]); t=np.cumsum(np.r_[0,np.linalg.norm(np.diff(L[:,0],axis=0),axis=1)]); U=np.stack(np.meshgrid(s/uvs,t/uvs),2); I=[]
    for k in range(K-1):
        for j in range(n): a=k*(n+1)+j; I+=[(a,a+1,a+n+2),(a,a+n+2,a+n+1)]
    P_=L.reshape(-1,3);N_=N.reshape(-1,3);I=np.array(I); g=np.cross(P_[I[:,1]]-P_[I[:,0]],P_[I[:,2]]-P_[I[:,0]]); f=(g*N_[I[:,0]]).sum(1)<0; I[f]=I[f][:,::-1]; buf.add(P_,N_,U.reshape(-1,2),I)
def rrect(x0,x1,z0,z1,r,n=72):
    "points around a rectangle with round corners, evenly spread, with their outward direction"
    a=[];c=[((x1-r),(z0+r),-90),((x1-r),(z1-r),0),((x0+r),(z1-r),90),((x0+r),(z0+r),180)]
    for cx_,cz_,q in c:
        for t in np.linspace(q,q+90,7): a.append((cx_+r*np.cos(np.radians(t)),cz_+r*np.sin(np.radians(t)),np.cos(np.radians(t)),np.sin(np.radians(t))))
    a=np.array(a+[a[0]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False); o=np.c_[[np.interp(t,d,a[:,k]) for k in range(4)]].T; o[:,2:]/=np.linalg.norm(o[:,2:],axis=1,keepdims=True); return o,t
x0,x1,z0,z1,h=TABLE; g=V('T','cloth'); box(g,(x0,h-.03,z0),(x1,h,z1),.6,.012,seg=.35); O_,t=rrect(x0,x1,z0,z1,.05,150); lp=[]
for q,(dy,k) in enumerate(((.0,0.),(-.014,.45),(-.10,.7),(-.22,1.),(-.33,1.15),(-.335,.9),(-.22,.72),(-.10,.45))):
    w=.016+.022*k+.020*k*np.sin(t*15+.9*np.sin(t*2.3))+.010*k*np.sin(t*31+1); w=w-(.007 if q>4 else 0); lp.append(np.c_[O_[:,0]+O_[:,2]*w,np.full(len(t),h-.012+dy)+(.012*np.sin(t*4.1) if q in(4,5) else 0),O_[:,1]+O_[:,3]*w])
ring(g,lp,.6)
for a in(x0+.22,x1-.22):
    for b in(z0+.2,z1-.2): lathe(V('T','trim'),(a,0,b),[(.045,0),(.05,.05),(.03,.10),(.045,.30),(.05,.52),(.035,.62),(.05,.66),(.05,.75)],12)
PL=[(11.45,z0+.20,0),(13.55,z0+.20,0),(11.4,z1-.2,180),(12.5,z1-.2,180),(13.5,z1-.2,180),(x1-.24,2.9,-90),(x0+.24,2.9,90)]
for px,pz,q in PL:
    lathe(V('T','enamel'),(px,h,pz),[(0,.004),(.075,.004),(.085,.008),(.128,.022),(.130,.025),(.126,.0275),(.086,.014),(.070,.011),(0,.011)][::-1],26,.3); M_=R('y',q)
    for sx,ln in((-.165,.20),(.165,.22)): c_=np.array([px,h+.004,pz])+M_@np.array([sx,0,0]); box(V('T','steel'),(c_[0]-.006,h+.001,c_[2]-ln/2),(c_[0]+.006,h+.005,c_[2]+ln/2),.3,.001,rot=R('y',q+(3 if sx>0 else -4)))
# ---- bathroom: claw-foot tub with its curtain, basin, toilet
tx,tz,tw,tl=TUB; g=V('W','enamel')
def oval(rx,rz,y,n=44,p=2.5): t=np.linspace(0,2*np.pi,n,endpoint=False); c_,s_=np.cos(t),np.sin(t); return np.c_[tx+rx*np.sign(c_)*abs(c_)**(2/p),np.full(n,Y1+y),tz+rz*np.sign(s_)*abs(s_)**(2/p)]
w,l=tw/2,tl/2
ring(g,[oval(w*a,l*b,y) for a,b,y in((.05,.05,.145),(.45,.62,.145),(.62,.76,.165),(.74,.84,.23),(.82,.895,.34),(.875,.93,.46),(.90,.945,.565),(.97,.985,.572),(1.,1.,.592),(.985,.992,.612),(.93,.962,.616),(.875,.925,.60),(.85,.91,.50),(.79,.87,.36),(.70,.81,.25),(.56,.70,.195),(.35,.50,.182),(.04,.05,.18))],1.5)
for a in(-1,1):
    for b in(-1,1): tube(V('W','brass'),[(tx+a*w*.66,Y1+.26,tz+b*l*.72),(tx+a*w*.80,Y1+.19,tz+b*l*.80),(tx+a*w*.74,Y1+.09,tz+b*l*.78),(tx+a*w*.80,Y1+.03,tz+b*l*.82),(tx+a*w*.90,Y1+.012,tz+b*l*.86)],[.03,.045,.026,.022,.030],8)
for a in(-.07,.07): tube(V('W','brass'),[(tx+a,Y1,tz+l+.05),(tx+a,Y1+.70,tz+l+.05),(tx+a*.9,Y1+.74,tz+l-.02)],.011,8); lathe(V('W','brass'),(tx+a,Y1+.70,tz+l+.05),[(.0,0),(.03,.004),(.034,.018),(.022,.03),(0,.034)],10)
tube(V('W','brass'),[(tx-.07,Y1+.70,tz+l+.05),(tx,Y1+.715,tz+l+.05),(tx+.07,Y1+.70,tz+l+.05)],.012,8); tube(V('W','brass'),[(tx,Y1+.715,tz+l+.05),(tx,Y1+.76,tz+l-.04),(tx,Y1+.74,tz+l-.13),(tx,Y1+.69,tz+l-.15)],.014,8)
O_,t=rrect(tx-w-.03,tx+w+.03,tz-l-.03,tz+l+.03,.20,60); tube(V('W','brass'),[(a[0],Y1+2.02,a[1]) for a in O_]+[(O_[0][0],Y1+2.02,O_[0][1])],.011,7,cap=False)
for a in(-1,1): tube(V('W','brass'),[(tx,Y1+2.02,tz+a*(l+.03)),(tx,Y1C,tz+a*(l+.03))],.007,6)
for a0,a1,lo_ in((tz+.28,tz+l+.0,.10),(tz-l+.0,tz-l+.30,.16)):   # the curtain, pulled to both ends on the room side
    n=46;K=12;P=[];N=[];U=[]
    for j in np.linspace(0,1,K):
        for i in np.linspace(0,1,n): dd=.036*np.sin(i*(a1-a0)*52)*(.55+.45*j)+.014*np.sin(i*9+j*7); P.append((tx-w-.03+dd-.02*j,Y1+2.0+(lo_-2.0)*j,a0+(a1-a0)*i+.01*np.sin(j*6+i*4))); sl=.036*52*np.cos(i*(a1-a0)*52); q=np.array([-1.,0,sl*.55]); N.append(q/np.linalg.norm(q)); U.append((i*(a1-a0)*2.2,j*2.6))
    I=np.array([t_ for j in range(K-1) for i in range(n-1) for q in(j*n+i,) for t_ in((q,q+1,q+n+1),(q,q+n+1,q+n))]); P=np.array(P); g_=np.cross(P[I[0][1]]-P[I[0][0]],P[I[0][2]]-P[I[0][0]]); I=I if g_[0]<0 else I[:,::-1]; V('W','cloth').add(P,N,U,I); V('W','cloth').add(P+[.004,0,0],-np.array(N),U,I[:,::-1])
sx=12.2; box(g,(sx-.30,Y1+.72,T),(sx+.30,Y1+.84,.15),1.5,.02); lathe(g,(sx,Y1,.33),[(.13,0),(.12,.03),(.07,.10),(.06,.45),(.08,.60),(.13,.70)],20,1.)
def ov(rx,rz,y,cz_,n=40): t=np.linspace(0,2*np.pi,n,endpoint=False); return np.c_[sx+rx*np.cos(t),np.full(n,Y1+y),cz_+rz*np.sin(t)]
ring(g,[ov(a,b,y,.34) for a,b,y in((.06,.05,.66),(.17,.12,.68),(.26,.19,.74),(.295,.22,.815),(.30,.225,.83),(.292,.217,.842),(.25,.175,.838),(.22,.15,.80),(.15,.10,.755),(.03,.02,.745))],1.5)
for a in(-.13,.13): lathe(V('W','brass'),(sx+a,Y1+.84,.11),[(.016,0),(.012,.02),(.026,.03),(.026,.045),(0,.05)],12)
tube(V('W','brass'),[(sx,Y1+.84,.11),(sx,Y1+.95,.11),(sx,Y1+.97,.16),(sx,Y1+.93,.24)],.012,8)
wx=10.64; box(g,(wx-.21,Y1+.42,T),(wx+.21,Y1+.78,.25),1.5,.03); box(g,(wx-.225,Y1+.78,T),(wx+.225,Y1+.81,.265),1.5,.01); lathe(g,(wx,Y1,.45),[(.12,0),(.115,.03),(.09,.12),(.10,.22),(.16,.30)],20,1.)
def ow(rx,rz,y,cz_,n=36): t=np.linspace(0,2*np.pi,n,endpoint=False); return np.c_[wx+rx*np.cos(t),np.full(n,Y1+y),cz_+rz*np.sin(t)]
ring(g,[ow(a,b,y,.50) for a,b,y in((.10,.14,.26),(.155,.20,.32),(.18,.235,.385),(.175,.23,.395),(.13,.18,.39),(.11,.155,.34),(.05,.08,.24),(.01,.02,.235))],1.5); ring(V('W','trim'),[ow(a,b,y,.50) for a,b,y in((.19,.245,.397),(.195,.25,.408),(.185,.24,.418),(.125,.17,.418),(.118,.163,.408),(.122,.168,.397))],.6)
box(V('W','trim'),(wx-.19,Y1+.42,.26),(wx+.19,Y1+.86,.285),.6,.03,rot=R('x',-4)); tube(V('W','brass'),[(wx-.16,Y1+.70,.25),(wx-.16,Y1+.70,.275),(wx-.10,Y1+.69,.275)],.007,6)
# ---- child's room: small cubes, garland of flags
for q,(a,b,c_,m_,r) in enumerate(((11.05,9.5,0,'paintr',12),(11.16,9.52,0,'paintb',-20),(11.10,9.51,1,'painty',31),(11.4,10.9,0,'paintb',50),(13.3,10.3,0,'paintr',8),(11.75,10.75,0,'painty',-15))): box(V('E',m_),(a-.05,Y1+.013+c_*.1005,b-.05),(a+.05,Y1+.113+c_*.1005,b+.05),.4,.008,rot=R('y',r))
n=17; gz=[(XS+T+.05+(X1-2*T-XS-.1)*k/(n-1),Y1+2.30-.30*(1-(2*k/(n-1)-1)**2),Z1-T-.16) for k in range(n)]; tube(V('E','cloth'),gz,.004,5)
for k in range(n-1):
    a=(np.array(gz[k])+gz[k+1])/2; m_=('paintr','cloth','paintb','painty')[k%4]; P=[a+[-.10,-.004,0],a+[.10,-.004,0],a+[.015*(-1)**k,-.22,.012]]; V('E',m_).add(P,[(0,0,-1)]*3,[(0,0),(.4,0),(.2,.4)],[(0,2,1)] if np.cross(P[2]-P[0],P[1]-P[0])[2]<0 else [(0,1,2)]); V('E',m_).add(np.array(P)+[0,0,.003],[(0,0,1)]*3,[(0,0),(.4,0),(.2,.4)],[(0,1,2)] if np.cross(P[2]-P[0],P[1]-P[0])[2]<0 else [(0,2,1)])
# the child's drawings, pinned on the walls
def sheet(z,q,c,n,w=.30,tilt=0):
    "q: which of the four drawings; c: centre; n: where it looks"
    n=np.array(n,float); up=np.array([0,1.,0]); rt=np.cross(up,n); a=np.radians(tilt); r_,u_=rt*np.cos(a)+up*np.sin(a),up*np.cos(a)-rt*np.sin(a); k=np.linspace(0,1,5); P=[];N=[];U=[]
    for j in k:
        for i in k: P.append(np.array(c)+r_*(i-.5)*w+u_*(.5-j)*w+n*(.004+.020*max(0,j-.55)**1.5*(1.4 if i>.5 else .6))); N.append(n); U.append(((q%2+.015+i*.97)/2,(q//2+.015+j*.97)/2))
    I=np.array([t for j in range(4) for i in range(4) for o in(j*5+i,) for t in((o,o+5,o+6),(o,o+6,o+1))]); g_=np.cross(np.array(P[I[0][1]])-P[I[0][0]],np.array(P[I[0][2]])-P[I[0][0]]); V(z,'dessin').add(P,N,U,I if g_@n>0 else I[:,::-1])
sheet('E',1,(X1-T,Y1+1.52,7.45),(-1,0,0),.34,-3); sheet('E',0,(XS+T,Y1+1.42,8.98),(1,0,0),.34,4); sheet('E',2,(XS+T,Y1+1.50,9.38),(1,0,0),.34,-5); sheet('E',3,(XS+T,Y1+1.36,9.78),(1,0,0),.34,2); sheet('E',1,(XS+T,Y1+1.05,9.36),(1,0,0),.26,9)
# ---- books, on the real height of the shelves of wooden_bookshelf_worn
SHELF=(.108,.392,.672,.960,1.277,1.663); rb=np.random.default_rng(5)
def book(z,M,o,t,h,d,tilt=0,flat=False):
    "one book: rounded back towards the front, two covers, pages on top. M, o: place of the shelf; t, h, d: thickness, height, depth"
    q=rb.integers(64); u0=(q%32)/32;v0=(q//32)*448/1024; U_=lambda s:u0+(.04+.92*s)/32; P=[];N=[];U=[];I=[]
    def quad(p,n,u): c=len(P); P.extend(p); N.extend(n); U.extend(u); g=np.cross(np.array(p[1])-p[0],np.array(p[2])-p[0]); I.extend([(c,c+1,c+2),(c,c+2,c+3)] if g@np.array(n).sum(0)>0 else [(c,c+2,c+1),(c,c+3,c+2)])
    s=np.linspace(0,1,4); zf=.16*t*(1-(2*s-1)**2); na=[np.array([(2*a-1)*.75,0,1.]) for a in s]
    for k in range(3): quad([(s[k]*t,0,zf[k]),(s[k+1]*t,0,zf[k+1]),(s[k+1]*t,h,zf[k+1]),(s[k]*t,h,zf[k])],[na[k],na[k+1],na[k+1],na[k]],[(U_(s[k]),v0+.43),(U_(s[k+1]),v0+.43),(U_(s[k+1]),v0+.004),(U_(s[k]),v0+.004)])
    for x,sg in((0,-1),(t,1)): quad([(x,0,0),(x,0,-d),(x,h,-d),(x,h,0)],[(sg,0,0)]*4,[(U_(.2),v0+.432),(U_(.8),v0+.432),(U_(.8),v0+.422),(U_(.2),v0+.422)])
    a=rb.uniform(.05,.8); quad([(0,h,0),(t,h,0),(t,h,-d),(0,h,-d)],[(0,1,0)]*4,[(a,.89),(a,.89+t*1.4),(a+d*.6,.89+t*1.4),(a+d*.6,.89)])
    P=np.array(P);N=np.array(N); N/=np.linalg.norm(N,axis=1,keepdims=True); r=R('z',90 if flat else tilt); P=P@r.T;N=N@r.T
    if flat: P[:,0]+=h
    V(z,'book').add((P+np.array(o))@M[0].T+M[1],N@M[0].T,U,I)
def books(z,x,y,zz,rot,sc=1.,fill=(1,)*6,rows=1):
    for w in range(rows):
        M=(R('y',rot+180*w),np.array([x,y,zz],float)); zf=.20 if rows<2 else .245
        for k,ys in enumerate(SHELF):
            gap=((SHELF+(2.02,))[k+1]-ys)*sc-.045; a=-.585*sc; e=.585*sc
            while a<e-.05:
                if rb.random()>fill[k]: a+=rb.uniform(.10,.32); continue
                if rb.random()<.13 and a<e-.28:   # a small pile lying flat
                    yy=ys*sc; L=rb.uniform(.18,.235)
                    for _ in range(rb.integers(2,6)):
                        t=rb.uniform(.022,.05)
                        if yy+t>ys*sc+gap: break
                        h=L*rb.uniform(.86,1.); book(z,M,(a+rb.uniform(0,.02),yy,zf*sc-rb.uniform(0,.02)),t,h,min(.20,.16+rb.uniform(0,.04)) if rows<2 else .19,flat=True); yy+=t+.0015
                    a+=L+.02; continue
                H0=rb.uniform(.62,.95)*gap; n=rb.integers(3,13)
                for j in range(n):
                    t=rb.uniform(.018,.052); h=min(gap,H0*rb.uniform(.86,1.10)); d=rb.uniform(.13,.19)
                    if a+t>e: a=e; break
                    last=j==n-1 and a+t+.10<e and h>.14; book(z,M,(a+(.0 if not last else .012+h*.16),ys*sc,zf*sc-rb.uniform(0,.014)),t,h,d,tilt=9.2 if last else 0); a+=t+.0012+(h*.17+.03 if last else 0)
                if rb.random()<.35: a+=rb.uniform(.02,.12)
books('S',5.0,Y0,11.62,180,1.,(.75,.95,.9,1,.9,.6)); books('Q',10.38,Y0,9.35,90,1.,(.9,1,1,1,1,.85)); books('Q',10.38,Y0,10.75,90,1.,(.9,1,.95,1,1,.8)); books('Q',11.9,Y0,6.28,0,1.,(.95,1,1,.95,1,.9)); books('Q',16.22,Y0,7.75,-90,1.,(.8,1,1,1,.95,.7)); books('Q',12.45,Y0,8.1,180,1.,(.9,1,.95,1,.9,.6),2); books('T',10.45,Y0,5.52,180,.95,(.25,.45,0,0,0,.3)); books('Q',10.38,Y0,12.15,90,1.,(1,.9,1,.95,.9,.85)); books('Q',15.65,Y0,6.28,0,1.,(.95,1,.9,1,1,.8))
for k,q in((2,((-.42,7,.125),(-.10,4,.125),(.20,9,.105),(.44,5,.09))),(3,((-.40,5,.11),(-.12,8,.13),(.22,3,.13),(.46,6,.085))),(4,((-.30,6,.13),(.05,4,.10),(.34,7,.12)))):   # piles of plates in the dining room
    for a,n,r in q:
        for j in range(n): lathe(V('T','enamel'),(10.45-a,SHELF[k]*.95+.0085*j,5.53),([(0,.002),(r*.6,.002),(r*.66,.006),(r,.020),(r*1.01,.023),(r*.97,.0245),(r*.64,.011),(0,.010)] if j==n-1 else [(r*.66,.006),(r,.020),(r*1.01,.023),(r*.9,.021)])[::-1],14 if j<n-1 else 20,.3)
# ---- bathroom: radiator, towels on their rail, mat
for k in range(9): a=13.62+k*.075; box(V('W','steel'),(a,Y1+.10,.10),(a+.058,Y1+.74,.235),.5,.024,seg=.7)
for y in(.17,.66): tube(V('W','steel'),[(13.58,Y1+y,.168),(14.32,Y1+y,.168)],.026,8)
for a in(13.65,14.25): box(V('W','steel'),(a-.02,Y1,.13),(a+.02,Y1+.12,.21),.5,.006)
tube(V('W','steel'),[(14.32,Y1+.17,.168),(14.42,Y1+.17,.168),(14.42,Y1,.168)],.013,7)
tube(V('W','brass'),[(XS+T,Y1+1.28,2.1),(XS+T+.07,Y1+1.28,2.1),(XS+T+.07,Y1+1.28,3.3),(XS+T,Y1+1.28,3.3)],.010,7)
for a,b,lo_,m_ in((2.2,2.66,.62,'cloth'),(2.78,3.16,.80,'linen')):
    n=14;K=9
    for sd in(0,1):   # both sides of the rail
        P=[];N=[];U=[]
        for j in np.linspace(0,1,K):
            for i in np.linspace(0,1,n): P.append((XS+T+.07+(.013 if sd else -.013)+.006*np.sin(i*17+a)*j,Y1+1.292-(1.292-lo_-(.0 if sd else .12))*j**1.02,a+(b-a)*i+.006*np.sin(j*7+i*3))); N.append((1. if sd else -1.,0 if j else 1.,.2*np.cos(i*17+a))); U.append((i*(b-a)*2.2,j*1.5))
        I=np.array([t_ for j in range(K-1) for i in range(n-1) for q in(j*n+i,) for t_ in((q,q+1,q+n+1),(q,q+n+1,q+n))]); P=np.array(P);N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True); g_=np.cross(P[I[0][1]]-P[I[0][0]],P[I[0][2]]-P[I[0][0]]); V('W',m_).add(P,N,U,I if g_@N[0]>0 else I[:,::-1])
box(V('W','cloth'),(13.12,Y1,1.95),(13.72,Y1+.018,2.9),.6,.006,seg=.15)
# ---- wine cellar: bottles on the rack and on a barrel
def bottle(c,lying=None,m='bottle'):
    b=Buf(); lathe(b,(0,0,0),[(0,.0),(.034,.0),(.037,.006),(.037,.19),(.030,.215),(.014,.245),(.0135,.30),(.016,.302),(.016,.312),(0,.313)],10,.3); p,n_,u,l_,i=b.get()
    if lying is not None: M_=R('y',lying)@R('x',90); p=p@M_.T;n_=n_@M_.T
    V('V',m).add(p+np.array(c),n_,u,i)
for k,y in enumerate((.43,.92,1.41)):
    for q in range(7):
        if (k*7+q)%5!=3 and not(k==1 and q<3): bottle((13.15-.36+q*.12,YB+y+.037,.30),0)
for a,b in((10.2,.42),(10.5,.66),(14.1,4.72)): bottle((a,YB+(.839 if b<1 else 1.074),b))
# ---- workshop: bench with a shelf
x0,x1,z0,z1,h=BENCH; g=V('M','plank')
for k in range(4): a=z0+(z1-z0)*k/4; box(g,(x0,YB+h-.05,a+.002),(x1,YB+h,a+(z1-z0)/4-.002),1.1,.005,grain=0)
for a in(x0+.06,x1-.15):
    for b in(z0+.05,z1-.14): box(g,(a,YB,b),(a+.09,YB+h-.05,b+.09),1.1,.005)
box(g,(x0+.05,YB+h-.15,z0+.06),(x1-.05,YB+h-.05,z0+.09),1.1,.004); box(g,(x0+.04,YB+.20,z0+.06),(x1-.04,YB+.23,z1-.05),1.1,.004)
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
def shell(z):
    "walls, floor and ceiling of a room: {material: Buf}, with their place in its light picture"
    PAD=3; N=LMN.get(z,1024); L=[p for p in panels if p['z']==z]; lo,hi=20,300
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
    print(z,'px/m',round(lo,1),len(L)); out={}
    for p,x,y,w,h,rot in pack(lo):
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
        P=np.array(P);I=np.array(I);g_=np.cross(P[1]-P[0],P[2]-P[0]); I=I if g_@p['n']>0 else I[:,::-1]; out.setdefault(p['m'],Buf()).add(P,np.tile(p['n'],(len(P),1)),UV,I,LM)
    return out
if __name__=='__main__':
    pan={}; caster=Buf()
    for z in RECT:
        for m,b in shell(z).items(): pan[z,m]=b; p,n,u,l,i=b.get(); caster.add(p,n,u,i)
    strips=[b for (z,m),b in bufs.items() if m in('wains','plA','wpH')]
    for b in strips:
        q=b.get(); caster.add(q[0],q[1],q[2],q[4])
    pickle.dump(dict(pan={k:b.get() for k,b in pan.items()},vert={k:b.get() for k,b in bufs.items()},dyn={n:{m:b.get() for m,b in d.items()} for n,d in D.items()},caster=caster.get(),mv=MV),open(S+'house.pkl','wb'))
    tv=sum(len(b.get()[4]) for b in bufs.values()); print('trim tris',tv,'panel tris',sum(len(b.get()[4]) for b in pan.values()),'dyn',{n:sum(len(b.get()[4]) for b in d.values()) for n,d in D.items()})
