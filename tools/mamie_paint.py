"""The two skins. A: an old lady who smiles. B: what she really is."""
from mamie_face import *
def wrinkles(dead):
    """returns fine and broad crease drawings"""
    f=new(); b=new(); k=1.0
    # forehead
    for i,(y,a) in enumerate([(5.985,.6),(6.06,.95),(6.145,1),(6.235,.85),(6.33,.5)]):
        for x0,x1 in ((-.50,-.02),(-.10,.46)) if i%2 else ((-.46,.10),(.0,.50)):
            x0+=R_.normal(0,.03); x1+=R_.normal(0,.03); o=R_.normal(0,.007); xs=np.linspace(x0,x1,7); stroke(b,[(x,y+o+.022*np.cos(x*9+i)-.11*x*x) for x in xs],.0068,a*(.7+.3*R_.random()),both=False,jit=.0035,taper=(.3,.3))
    for i in range(26): y=5.95+R_.random()*.48; x=R_.normal(0,.28); l=.08+R_.random()*.12; stroke(f,[(x-l,y+R_.normal(0,.01)),(x,y+.01),(x+l,y+R_.normal(0,.012))],.0032,.35+.4*R_.random(),both=False)
    # between the brows
    stroke(b,[(.045,5.79),(.055,5.88),(.05,5.98)],.0075,.9 if dead else .45); stroke(b,[(.10,5.84),(.095,5.90),(.10,5.965)],.006,.6 if dead else .25); stroke(b,[(-.07,5.735),(0,5.75),(.07,5.735)],.007,.55,both=False); stroke(f,[(-.06,5.70),(0,5.715),(.06,5.70)],.005,.5,both=False)
    # lids
    stroke(b,[(.155,5.775),(.20,5.822),(.28,5.843),(.37,5.825),(.425,5.775)],.0065,1,taper=(.12,.2)); stroke(f,[(.16,5.81),(.22,5.862),(.30,5.875),(.38,5.85),(.44,5.79)],.004,.6)
    # bags and the lines below them
    for j,(d,a) in enumerate([(0,.95),(.035,.7),(.075,.85),(.12,.6),(.165,.4)]): stroke(b if j in(0,2) else f,[(.15-.02*j*.4,5.72-d*.9),(.20,5.672-d),(.28,5.645-d*1.08),(.37,5.665-d),(.44+.03*j,5.715-d*.75)],.0062 if j in(0,2) else .004,a,jit=.005)
    for i in range(22): x=.17+R_.random()*.27; y=5.66-R_.random()*.15; l=.03+.04*R_.random(); stroke(f,[(x-l,y+.008),(x,y-.004),(x+l,y+.010)],.0028,.35+.4*R_.random())
    # crow's feet
    for i,an in enumerate(np.linspace(-.95,.85,9)):
        L=.13+.07*R_.random(); p=[(.43+np.cos(an)*t*L,5.735+np.sin(an)*t*L-.10*(t*L)**1*(1 if an>0 else -.4)) for t in(0,.35,.7,1)]; stroke(b if i%2==0 else f,p,.0058 if i%2==0 else .0038,(.95 if i%2==0 else .7)*(1 if not dead else .85),taper=(.1,.6))
    # nose to mouth, and the arcs a smile makes
    stroke(b,[(.135,5.455),(.19,5.40),(.245,5.30),(.285,5.19),(.295,5.09)],.0115,1.0,taper=(.1,.45),jit=.004)
    for j,(d,a) in enumerate([(.055,.75),(.105,.6),(.155,.45)]): stroke(b if j==0 else f,[(.20+d*.9,5.43-d*.1),(.265+d,5.33),(.305+d,5.21),(.31+d,5.08),(.285+d*.8,4.97)],.0075-.0015*j,a*(1.1 if not dead else .8),jit=.007)
    stroke(b,[(.245,5.13),(.262,5.05),(.25,4.95),(.235,4.88)],.0085,.85 if dead else .5,taper=(.15,.5))
    # cheeks: fine hanging lines
    for i in range(38 if dead else 22): x=.38+R_.random()*.30; y=5.55-R_.random()*.35; l=.10+.14*R_.random(); c=.05*R_.random(); stroke(f,[(x,y),(x-c*.3,y-l*.5),(x-c,y-l)],.0034+.0015*R_.random(),.3+.5*R_.random(),jit=.008)
    for i in range(20): x=.30+R_.random()*.4; y=5.0+R_.random()*.5; l=.04+.05*R_.random(); stroke(f,[(x-l,y+R_.normal(0,.02)),(x,y),(x+l,y+R_.normal(0,.02))],.0026,.25+.3*R_.random())
    # round the lips
    for i in range(13): x=-.19+i*.0317+R_.normal(0,.004); l=.045+.035*R_.random(); stroke(b if dead else f,[(x,5.215),(x*1.06,5.215+l*.5),(x*1.10+R_.normal(0,.004),5.215+l)],.0042,.45+.5*R_.random(),both=False,taper=(.15,.6))
    for i in range(11): x=-.17+i*.034+R_.normal(0,.004); l=.03+.03*R_.random(); stroke(f,[(x,5.10),(x*1.05,5.10-l*.5),(x*1.08,5.10-l)],.0038,.3+.4*R_.random(),both=False,taper=(.15,.6))
    for i in range(46): x=-.215+.43*R_.random(); stroke(f,[(x,5.172+R_.normal(0,.03)),(x*1.01,5.15+R_.normal(0,.02)),(x,5.13+R_.normal(0,.012))],.0022,.35+.4*R_.random(),both=False)
    stroke(b,[(-.13,5.03),(-.06,5.045),(0,5.04),(.06,5.046),(.13,5.03)],.0085,.6,both=False)
    # neck (drawn on the sheet itself)
    for i in range(9):
        y=4.97-i*.045; c=[((SW/2+(s*K)),(Y0-(y-.05*abs(s)+.16*s*s+R_.normal(0,.008)))*K) for s in np.linspace(-1.25,1.25,9)]; stroke(b if i%2 else f,c,.006,(.45+.3*R_.random())*(.35 if i<3 else 1),both=False,sheetpts=True)
    return f,b
def veins(n,seeds,L=.5,w=.006,bend=.28,split=.13,seed=1):
    r=np.random.default_rng(seed); im=new(); st=[(x,y,a,w*(1 if k<len(seeds) else .6),L) for k,(x,y,a) in enumerate(seeds)]; q=0
    while st and q<n:
        x,y,a,ww,l=st.pop(0); q+=1; p=[(x,y)]; t=0
        while t<l:
            a+=r.normal(0,bend); x+=np.cos(a)*.017; y+=np.sin(a)*.017; p.append((x,y)); t+=.017
            if r.random()<split and ww>.0014: st.append((x,y,a+r.choice([-1,1])*(.5+.5*r.random()),ww*.62,l*.55))
        p=np.array(p); c=np.stack([p[:,0]*K+SW/2,(Y0-p[:,1])*K],1); d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; m=max(3,int(d[-1]/1.1)); t_=np.linspace(0,1,m); c=np.stack([np.interp(t_*d[-1],d,c[:,k]) for k in(0,1)],1); splat(im,c,np.maximum(ww*K*(1-.65*t_),.8),.9*(1-.5*t_))
    return im
sh=lambda x,y:tuple((on([x],[y])[0]-[SW/2,0])*[1/K,-1/K]+[0,Y0])   # front x,y -> sheet units
# --- the smile that was sewn: from the corners of the mouth up to the cheekbones
TEAR={1:[(.205,5.168),(.27,5.182),(.345,5.225),(.42,5.30),(.485,5.395),(.535,5.50)],-1:[(.205,5.168),(.27,5.18),(.34,5.215),(.41,5.275),(.465,5.345)]}
def tear(s,w,t0=0,t1=1,rag=.0,seed=3,tp=.16):
    r=np.random.default_rng(seed); im=new(); c=curve([(x*s,y) for x,y in TEAR[s]],160); p=on(c[:,0],c[:,1]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=int(L[-1]); t=np.linspace(0,1,n); p=np.stack([np.interp(t*L[-1],L,p[:,k]) for k in(0,1)],1)
    ww=w*K*SS(-tp*.6,tp,t-t0)*SS(0,.45,t1-t)**.8*(1+rag*np.interp(t,np.linspace(0,1,26),r.normal(0,1,26))); d=np.full((SH,SW),9.,np.float32); g=np.ones((SH,SW),np.uint8)
    poly=np.gradient(p,axis=0); nn=np.stack([-poly[:,1],poly[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; r2=np.interp(t,np.linspace(0,1,40),r.normal(0,rag,40)); up=p+nn*(ww*(1+r2))[:,None]; dn=p-nn*(ww*(1-r2))[:,None]; cv2.fillPoly(g,[np.round(np.vstack([up,dn[::-1]])).astype(np.int32)],0)
    return (ndi.distance_transform_edt(g)-ndi.distance_transform_edt(1-g)).astype(np.float32)/K, p, nn, ww   # signed distance to the edge of the cut, in units

# --- the thread: where each stitch goes in, above and below the cut (side, place along it, slant, broken?)
STITCH=[(-1,t,sl,0) for t,sl in((.13,.02),(.27,-.03),(.41,.03),(.55,-.02),(.69,.03),(.84,-.02))]+[(1,t,sl,br) for t,sl,br in((.10,.02,0),(.22,-.03,1),(.36,.02,1),(.50,-.02,1),(.64,.03,1),(.78,-.02,1),(.91,.02,0))]
def stitch_points(w1,w2):
    o=[]
    for s_,t,sl,br in STITCH:
        c=curve([(x*s_,y) for x,y in TEAR[s_]],160); p=on(c[:,0],c[:,1]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]/1.; L/=L[-1]; at=lambda q:np.array([np.interp(q,L,p[:,k]) for k in(0,1)]); c0=at(t); d=at(min(t+.02,1))-at(max(t-.02,0)); d/=np.linalg.norm(d); n=np.array([d[1],-d[0]])*(1 if d[0]>0 else -1); w=(.030+.050*np.sin(np.pi*min(1,t*.9+.1)) if s_>0 else .030)*K
        o.append((c0+n*w+d*sl*K*.5,c0-n*w-d*sl*K*.5))   # above, below (sheet pixels)
    return o
