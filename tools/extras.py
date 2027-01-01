"""Paints three pictures made for this game: old book spines, chipped enamel, and the drawings of the child's room.
They go in work/cc0/files/ beside the downloaded materials, with the same file names."""
from paths import WORK
import os,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy import ndimage as nd
rg=np.random.default_rng(11)
def noise(n,s,m=None): a=nd.gaussian_filter(rg.normal(size=(n,m or n)),s,mode='wrap'); return a/a.std()
def normal(h,k):
    gy,gx=np.gradient(h); n=np.dstack([-gx*k,gy*k,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return Image.fromarray(np.round((n*.5+.5)*255).astype('u1'))
def put(name,d,h,k,ao,ro,me):
    o=WORK+f'cc0/files/{name}/1k/textures/'; os.makedirs(o,exist_ok=True); Image.fromarray(np.clip(d,0,255).astype('u1')).save(o+f'{name}_diff_1k.png'); normal(h,k).save(o+f'{name}_nor_gl_1k.png'); Image.fromarray(np.round(np.clip(np.dstack([ao,ro,me]),0,1)*255).astype('u1')).save(o+f'{name}_arm_1k.png')
def books(N=1024,C=32,H=448):
    "two rows of 32 spines; the lowest strip is the edge of old pages"
    d=np.zeros((N,N,3)); h=np.zeros((N,N)); ro=np.full((N,N),.62); me=np.zeros((N,N)); w=N//C; col=[(92,30,26),(44,58,40),(34,42,62),(84,58,34),(30,26,24),(128,98,62),(70,24,34),(58,50,40),(108,74,34),(40,54,56)]; x=np.arange(w); rd=np.sqrt(np.clip(1-((x-w/2+.5)/(w/2))**2,0,1)); gold=np.array([176,134,62.])
    for k in range(2*C):
        x0=(k%C)*w; y0=(k//C)*H; c=np.array(col[rg.integers(len(col))],float)*rg.uniform(.75,1.2); a=np.tile(c,(H,w,1)); g=np.zeros((H,w)); b=np.zeros((H,w)); kind=rg.integers(4)
        if kind<2:   # leather with raised bands and gold lines
            n=rg.integers(3,6); ys=np.linspace(40,H-50,n+1).astype(int)
            for y in ys: b[y-4:y+4]=1; g[y-7:y-5]=1; g[y+5:y+7]=1
            t=ys[1]; a[ys[0]+8:t-8]*=np.array([.55,.45,.45]) if rg.random()<.6 else 1.
            for y in range(ys[0]+18,t-14,7): l=rg.integers(3,10); g[y:y+3,w//2-l:w//2+l]=rg.random(2*l)>.28
        elif kind==2:   # cloth with two lines and an upright title
            g[24:26]=1; g[H-30:H-28]=1
            for y in range(70,70+rg.integers(90,220)): g[y,11:21]=rg.random(10)>.62 if y%9<6 else 0
        else: a[30:30+rg.integers(60,110),4:-4]=np.array([168,150,112])*rg.uniform(.7,1); a[H-90:H-60]*=.7
        g*=rg.random((H,w))>.16; a=a*(1-g[...,None]*.9)+gold*g[...,None]*.9; d[y0:y0+H,x0:x0+w]=a*(.52+.48*rd)[None,:,None]; h[y0:y0+H,x0:x0+w]=rd*3+b*1.6-.4*g; me[y0:y0+H,x0:x0+w]=g*.7; ro[y0:y0+H,x0:x0+w]-=g*.25
    n1,n2=noise(N,1.),noise(N,14); d[:2*H]*=(1+.07*n1+.10*n2)[:2*H,:,None]; wear=np.clip((n1*.5+n2*.9)-1.6,0,1)[:2*H,:,None]; d[:2*H]=d[:2*H]*(1-wear*.55)+np.array([138,112,82])*wear*.55
    p=np.cumsum(rg.normal(size=N)); s=noise(N,1.)[:, :]; L=.78+.16*np.sin(np.arange(N-2*H)*2.1)+.07*rg.normal(size=N-2*H); d[2*H:]=np.array([176,154,112])*L[:,None,None]*(1+.06*s[2*H:,:,None]); h[2*H:]=L[:,None]
    put('book_spines',d,h+.18*n1,.55,np.ones((N,N)),ro,me)
def enamel(N=1024):
    a=np.full((N,N,3),(226,224,214),float); n=noise(N,40); m=noise(N,5); f=noise(N,1.2); a*=(1+.03*n+.012*f)[...,None]; s=noise(N,1)[:1].repeat(N,0); s=nd.gaussian_filter(rg.normal(size=(N,N)),(90,2.2),mode='wrap'); s/=s.std(); v=np.clip(s-1.2,0,2)[...,None]*.20; a=a*(1-v)+np.array([150,104,58])*v   # thin rust runs
    c=np.clip((m+n*.8)*3-9.3,0,1); ring=np.clip((m+n*.8)*3-8.1,0,1); a=a*(1-ring[...,None]*.5)+np.array([128,74,38])*ring[...,None]*.5; a=a*(1-c[...,None])+np.array([46,38,34])*c[...,None]; put('old_enamel',a,-c*3+.05*f,.8,np.ones((N,N)),.22+.5*ring+.03*n,np.zeros((N,N)))
def drawings(N=1024):
    "four sheets of paper: house, old lady with her lantern, old lady behind a door, and the bed seen from under it"
    im=Image.new('RGB',(N,N)); f=ImageFont.truetype(WORK+'../game/fonts/'+next(x for x in sorted(os.listdir(WORK+'../game/fonts')) if x.endswith('ttf')),44) if os.path.isdir(WORK+'../game/fonts') and any(x.endswith('ttf') for x in os.listdir(WORK+'../game/fonts')) else ImageFont.load_default(44); n=N//2
    def sheet(q,F):
        p=Image.new('RGB',(n,n),(206,196,168)); D=ImageDraw.Draw(p)
        def l(P,c,w=6,j=3,r=2):
            for _ in range(r):
                pts=[]
                for (a,b),(a2,b2) in zip(P,P[1:]): k=max(2,int(np.hypot(a2-a,b2-b)/14)); t=np.linspace(0,1,k); pts+=list(zip((a+(a2-a)*t+rg.normal(size=k)*j),(b+(b2-b)*t+rg.normal(size=k)*j)))
                D.line(pts,fill=c,width=w,joint='curve')
        def o(cx,cy,a,b,c,w=6,r=2): t=np.linspace(0,6.6,26); l(list(zip(cx+a*np.cos(t),cy+b*np.sin(t))),c,w,1.6,r)
        def fill(x0,y0,x1,y1,c,w=7,s=13): P=[]; [P.extend([(x0 if k%2 else x1,y),(x1 if k%2 else x0,y+s/2)]) for k,y in enumerate(np.arange(y0,y1,s))]; l(P,c,w,2,1)
        F(l,o,fill,D); a=np.asarray(p,float); g=noise(n,1.1); h=noise(n,30); ink=np.abs(a-np.array([206,196,168])).sum(2)>30; a=np.where((ink&(g>.75))[...,None],a*.45+np.array([206,196,168])*.55,a)*(1+.03*g+.05*h)[...,None]; e=np.minimum.reduce(np.meshgrid(np.r_[0:n//2,n//2:0:-1],np.r_[0:n//2,n//2:0:-1])); a*=(.72+.28*np.clip(e/26,0,1))[...,None]; im.paste(Image.fromarray(np.clip(a,0,255).astype('u1')),((q%2)*n,(q//2)*n))
    K=(26,22,24);RD=(168,22,18);YE=(214,160,30);BL=(40,62,120);GR=(58,92,48);BR=(92,58,34)
    def lady(l,o,fill,x,y,s,eyes=RD):
        o(x,y,46*s,54*s,K); o(x,y-58*s,24*s,20*s,(110,110,112)); [(o(x+a*17*s,y-6*s,9*s,11*s,K,5,2),o(x+a*17*s,y-6*s,3*s,3*s,eyes,7,3)) for a in(-1,1)]; l([(x-28*s,y+24*s),(x-14*s,y+34*s),(x,y+28*s),(x+14*s,y+35*s),(x+28*s,y+22*s)],RD,7); l([(x-20*s,y+56*s),(x-62*s,y+220*s),(x+62*s,y+220*s),(x+20*s,y+56*s)],K); fill(x-44*s,y+84*s,x+44*s,y+214*s,K,7,15)
    def a1(l,o,fill,D): l([(110,420),(110,220),(256,100),(400,220),(400,420),(110,420)],BR,8); l([(110,220),(400,220)],BR,8); l([(230,420),(230,320),(290,320),(290,420)],K,8); [l([(x,250),(x+50,250),(x+50,300),(x,300),(x,250)],BL,6) for x in(145,320)]; fill(325,255,365,298,YE,8,8); fill(20,430,490,480,GR,8,12); l([(345,262),(345,296)],K,9); o(345,262,8,9,K,7); [l([(x,40+20*(x%3)),(x-12,80+20*(x%3))],BL,4) for x in range(40,500,42)]
    def a2(l,o,fill,D): lady(l,o,fill,220,130,1.15); l([(270,260),(350,300)],K,9); l([(335,300),(335,370),(375,370),(375,300),(335,300)],K,7); o(355,338,11,17,YE,9,4); [l([(355+34*np.cos(t),338+44*np.sin(t)),(355+74*np.cos(t),338+88*np.sin(t))],YE,6) for t in np.arange(0,6.2,.7)]; D.text((60,440),'elle entend tout',fill=K,font=f)
    def a3(l,o,fill,D): l([(130,470),(130,60),(390,60),(390,470)],BR,10); fill(140,70,215,465,BR,8,16); fill(222,70,384,460,K,11,11); o(290,170,12,13,RD,9,4); o(340,170,12,13,RD,9,4); l([(262,225),(285,240),(315,232),(345,242),(368,222)],RD,8)
    def a4(l,o,fill,D): l([(40,210),(470,210),(470,250),(40,250),(40,210)],RD,9); fill(48,214,464,246,RD,8,9); l([(60,250),(60,430)],BR,11); l([(450,250),(450,430)],BR,11); o(150,350,26,28,K,6); l([(150,378),(190,410),(300,414)],K,8); l([(330,40),(322,205)],K,13,4,3); [l([(x,300),(x-4,425)],K,15,2,3) for x in(345,400)]; D.text((70,445),'chut',fill=K,font=f)
    for q,F in enumerate((a1,a2,a3,a4)): sheet(q,F)
    a=np.asarray(im,float); put('child_drawings',a,noise(N,2)*.4,.5,np.ones((N,N)),np.full((N,N),.9),np.zeros((N,N)))
if __name__=='__main__': books(); enamel(); drawings(); print('ok')
