"""The 16 paintings of the house: one kind grandmother, one bad one, and 14 other frightening pictures, all made here (small scenes calculated with Blender, then an oil painting look).
python3 tools/tableaux.py [names]: pictures in work/tab/, then the sheet game/data/tex/tableaux.webp (4 x 4). Needs: pip install bpy scikit-image scipy. patch.py (step tableaux) hangs them."""
from paths import ROOT,WORK
import sys,os,numpy as np; from PIL import Image,ImageFilter; from scipy import ndimage as ndi
NAMES=['gentille','mechante','couloir1','couloir2','couloir3','enfant','puits','fauteuil','poupee','serrure','promenade','cornu','maison','foret','repas','lit']; WIDE=NAMES[12:]; D=WORK+'tab/'; os.makedirs(D,exist_ok=True)
SP,SL=(480,600),(660,480)   # portrait, landscape
def noise(h,w,s,sd): a=ndi.gaussian_filter(np.random.default_rng(sd).standard_normal((h,w)),s); return (a-a.mean())/a.std()
def oil(c,r=3):
    "brush look: each point takes the calmest of the four areas around it"
    best=None; lum=c.mean(2)
    for dy in(-1,1):
        for dx in(-1,1):
            sh=(dy*r//1,dx*r//1); m=ndi.shift(ndi.uniform_filter(c,(r*2+1,r*2+1,1)),(*sh,0),order=0,mode='nearest'); l=ndi.uniform_filter(lum,r*2+1); v=ndi.shift(ndi.uniform_filter(lum**2,r*2+1)-l*l,sh,order=0,mode='nearest')
            if best is None: best,bv=m,v
            else: k=v<bv; best=np.where(k[...,None],m,best); bv=np.minimum(v,bv)
    return best
def finish(c,sd,r=3,warm=.35,vig=.8,crack=1.,gain=1.):
    h,w=c.shape[:2]; c=c*gain; fine=c-ndi.gaussian_filter(c,(2,2,0)); c=oil(c,r)+fine*.35; lum=c.mean(2,keepdims=True); c=c*(1-warm)+lum*np.array([1.12,.92,.62])*warm
    q,q2=abs(noise(h,w,6,sd)),abs(noise(h,w,11,sd+1)); cr=np.exp(-(q/.03)**2)*.4+np.exp(-(q2/.018)**2)*.5; br=noise(h,w,1.,sd+2)*.016+ndi.gaussian_filter1d(np.random.default_rng(sd+3).standard_normal((h,w)),6,axis=1)*.045; c=c*(1-cr[...,None]*.5*crack)+br[...,None]*(.25+c)
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; c=c*np.clip(1.15-vig*.6*(x**2+y**2)**1.1,.1,1)[...,None]*(1-.16*np.clip(noise(h,w,50,sd+4),0,2))[...,None]; return (np.clip(c,0,1)**.92*255).astype('u1')
# ---- small 3D scenes. x right, y away from us, z up
def start(size,eye,to,lens=40):
    global bpy,sc; import bpy,mathutils
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=72; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x,sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=eye; o.rotation_euler=(mathutils.Vector(to)-mathutils.Vector(eye)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sky((.02,.02,.03))
def sky(c,k=1.): n=sc.world.node_tree.nodes['Background']; n.inputs[0].default_value=(*c,1); n.inputs[1].default_value=k
FOG=[(0,0,0),0.]
def mat(c,rough=.8,var=.25,scale=6,glow=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; out=N('ShaderNodeOutputMaterial')
    if glow: e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=glow; L(e.outputs[0],out.inputs[0]); return m
    b=N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6; g=N('ShaderNodeTexCoord'); L(g.outputs['Object'],n.inputs['Vector']); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*[v*(1-var*1.6) for v in c],1); mx.inputs[7].default_value=(*[min(1,v*(1+var*1.6)) for v in c],1); L(n.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color']); sh=b.outputs[0]
    if FOG[1]:
        cd=N('ShaderNodeCameraData'); ex=N('ShaderNodeMath'); ex.operation='MULTIPLY'; ex.inputs[1].default_value=-FOG[1]; L(cd.outputs['View Distance'],ex.inputs[0]); p=N('ShaderNodeMath'); p.operation='EXPONENT'; L(ex.outputs[0],p.inputs[0]); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG[0],1); ms=N('ShaderNodeMixShader'); L(p.outputs[0],ms.inputs[0]); L(e.outputs[0],ms.inputs[1]); L(sh,ms.inputs[2]); sh=ms.outputs[0]
    L(sh,out.inputs[0]); return m
def mesh(P,I,m,smooth=False,hide=False):
    me=bpy.data.meshes.new('o'); me.from_pydata(np.asarray(P,float).tolist(),[],[[int(v) for v in f] for f in I]); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o=bpy.data.objects.new('o',me); sc.collection.objects.link(o); o.visible_camera=not hide; return o
def box(a,b,m): a,b=np.array(a,float),np.array(b,float); P=[[(a,b)[i][0],(a,b)[j][1],(a,b)[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)]; return mesh(P,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
def ball(c,r,m,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=40,ring_count=24); o=bpy.context.object; o.scale=s; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def light(p,c,e,r=.1,to=None):
    l=bpy.data.lights.new('l','POINT' if to is None else 'SPOT'); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=p
    if to is not None: import mathutils; o.rotation_euler=(mathutils.Vector(to)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); l.spot_size=1.5; l.spot_blend=.7
    sc.collection.objects.link(o)
def cone(a,ra,b,rb): a,b=np.array(a,float),np.array(b,float); return lambda P:(lambda t:np.linalg.norm(P-a-t[...,None]*(b-a),axis=-1)-(ra+(rb-ra)*t))(np.clip(((P-a)@(b-a))/max((b-a)@(b-a),1e-9),0,1))
def egg(c,r): c,r=np.array(c,float),np.array(r,float); return lambda P:(lambda k:k*(k-1)/np.maximum(np.linalg.norm((P-c)/r**2,axis=-1),1e-6))(np.linalg.norm((P-c)/r,axis=-1))
def flesh(parts,m,lo,hi,step,k=.04,cut=(),bump=0,sd=0,hide=False,kc=.02,grow=0,keep=None):
    "one skin around simple shapes that melt together"
    from skimage.measure import marching_cubes
    ax=[np.arange(l,h,step) for l,h in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=None
    for f in parts: v=f(P); d=v if d is None else (lambda h:v*(1-h)+d*h-k*h*(1-h))(np.clip(.5+.5*(v-d)/k,0,1))
    for f in cut: v=-f(P); h=np.clip(.5-.5*(d-v)/kc,0,1); d=d*(1-h)+v*h+kc*h*(1-h)
    if bump: d=d+bump*ndi.zoom(ndi.gaussian_filter(np.random.default_rng(sd).standard_normal([max(4,int(s*step/.05)) for s in d.shape]),1)*3,[a/max(4,int(a*step/.05)) for a in d.shape],order=1)[:d.shape[0],:d.shape[1],:d.shape[2]]
    if keep: d=np.maximum(d-grow,keep(P))
    v,f,_,_=marching_cubes(d,0); return mesh(v*step+np.array([a[0] for a in ax]),f[:,::-1],m,True,hide)
def limb(pts,rs): return [cone(pts[i],rs[i],pts[i+1],rs[i+1]) for i in range(len(pts)-1)]
def hand(w,d,up,sp,L=.11,r=.009,curl=.5):
    "long fingers from the wrist w, towards d; sp: side direction"
    w,d,up,sp=[np.array(v,float) for v in(w,d,up,sp)]; out=[cone(w,.022,w+d*.07,.032)]
    for j,(s,l) in enumerate(((-.030,.85),(-.011,1.05),(.010,1.),(.030,.8))): a=w+d*.085+sp*s; b=a+d*L*l*.5+sp*s*.5+up*.01; c=b+d*L*l*.55-up*L*curl*l*.6; out+=limb([a,b,c],[r*1.15,r,r*.55])
    a=w+d*.03+sp*.03; return out+limb([a,a+d*.05+sp*.04,a+d*.10+sp*.045-up*.02],[r*1.2,r,r*.6])
def model(name,zone,m,M):
    "furniture of the house"
    from wd import House; global HOUSE
    try: H=HOUSE
    except NameError: H=HOUSE=House()
    L=[d for d in H.W['stat'] if d['z']==zone and d['m'].startswith(name+'|')] or [d for d in H.W['dyn'].get(name,[])]; out=[]
    for d in L: p=H.pos(d); q=np.c_[p[:,0],-p[:,2],p[:,1]]; out.append((q,H.idx(d)))
    lo=np.min([q.min(0) for q,_ in out],0); hi=np.max([q.max(0) for q,_ in out],0); c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]); [mesh(M(q-c),i,m,True) for q,i in out]; return hi-lo
def turn(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def shot(name):
    f=D+name+'_raw.png'; sc.render.filepath=f; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); return np.asarray(Image.open(f).convert('RGB')).astype(float)/255
def thin(x,y,h,m,lean=0,arms=1.,step=.018,reach=None,hide=False):
    "a very tall and thin figure; h = height"
    k=h/2.3; o=np.array([x,y,0]); J=lambda *q:o+np.array(q)*k; S=[cone(J(0,0,1.15),.10*k,J(lean*.3,0,1.72),.15*k),cone(J(-.17+lean*.3,0,1.78),.05*k,J(.17+lean*.3,0,1.78),.05*k),cone(J(lean*.35,0,1.8),.045*k,J(lean*.6,-.02,1.98),.04*k),egg(J(lean*.8,-.03,2.13),(.088*k,.10*k,.145*k))]
    for s in(-1,1): S+=limb([J(s*.08,0,1.15),J(s*.10,.01,.6),J(s*.10,0,.03)],[.075*k,.05*k,.035*k])+[cone(J(s*.10,0,.03),.035*k,J(s*.11,-.14,.02),.025*k)]
    for s in(-1,1):
        if reach is not None and s==reach[0]: w=np.array(reach[1],float); e=(J(s*.2,0,1.75)+w)/2+[s*.05*k,0,.02]; S+=limb([J(s*.2+lean*.3,0,1.77),e,w],[.045*k,.03*k,.022*k]); continue
        w=J(s*.33,-.06,.66/arms); S+=limb([J(s*.2+lean*.3,0,1.77),J(s*.30,.02,1.22),w],[.045*k,.032*k,.022*k]); flesh([cone(J(s*.30,.02,1.22),.032*k,w,.022*k)]+hand(w,(s*.05,-.05,-1),(0,-1,0),(1,0,0),.24*k,.011*k,.25),m,w+[-.12*k,-.14*k,-.42*k],w+[.12*k,.12*k,.1*k],.006*k,.012*k,hide=hide)
    b=.75*k; flesh(S,m,o+[-b,-.45*k,-.02],o+[b,.3*k,2.36*k],step*k,.05*k,hide=hide)
# ---- the pictures
def couloir(n,d):
    FOG[:]=[(.030,.022,.014),.10]; start(SP,(0,-1.4,1.45),(0,8,1.32),30); w=mat((.20,.075,.055),.8,.5,3); lo=mat((.075,.035,.02),.5,.4,4); fl=mat((.10,.055,.03),.35,.5,5); ce=mat((.16,.13,.10)); tr=mat((.05,.022,.014),.4)
    for s in(-1,1):
        box((s*.95-.05,-3,1.0),(s*.95+.05,9,2.7),w); box((s*.93-.05,-3,0),(s*.93+.05,9,1.0),lo); box((s*.90-.03,-3,.97),(s*.90+.03,9,1.04),tr); box((s*.90-.02,-3,0),(s*.90+.02,9,.13),tr)
        for y in(1.,3.4,5.8): box((s*.90-.05,y-.45,0),(s*.90+.05,y-.37,2.15),tr); box((s*.90-.05,y+.37,0),(s*.90+.05,y+.45,2.15),tr); box((s*.90-.05,y-.45,2.08),(s*.90+.05,y+.45,2.18),tr); box((s*.90-.02,y-.37,0),(s*.90+.02,y+.37,2.08),mat((.09,.05,.03),.45))
    box((-1,-3,-.1),(1,12,0),fl); box((-1,-3,2.7),(1,9,2.8),ce); box((-1,9,0),(-.42,9.1,2.8),w); box((.42,9,0),(1,9.1,2.8),w); box((-.5,9,2.12),(.5,9.1,2.8),w); box((-.5,8.95,0),(-.42,9.05,2.2),tr); box((.42,8.95,0),(.5,9.05,2.2),tr); box((-3,13,-.1),(3,13.1,4),mat((1,.72,.34),glow=2.6)); light((0,10.4,1.7),(1,.70,.36),260,.5); light((0,-1.2,2.4),(1,.60,.32),6,.3); light((0,3.4,2.5),(1,.55,.28),9,.1); box((-.45,-3,.002),(.45,8.6,.008),mat((.16,.02,.02),.9,.4,8))
    dk=mat((.012,.010,.010),.6,.1); thin(.02,d,2.35,dk,lean={1:0,2:.12,3:.28}[n],step=.016)
    if n==3: light((.1,-1.25,1.75),(.8,.75,.6),2.2,.1)
    c=shot(f'couloir{n}')
    c=finish(c,40+n,2,.25,.7,gain=1.35)
    return c if n<3 else (np.clip(eyes(c/255.,[(.612,.168),(.664,.180)],3.6,(1,.95,.78)),0,1)*255).astype('u1')
def eyes(c,pts,r,col=(1,.93,.70)):
    h,w=c.shape[:2]; y,x=np.mgrid[:h,:w]
    for u,v in pts: d=np.hypot(x-u*w,(y-v*h)); c=c+(np.exp(-(d/r)**2)[...,None]*1.1+np.exp(-(d/(r*4))**2)[...,None]*.10)*np.array(col)
    return c
def bust(skin,dress,collar,step=.007,wide=1.):
    flesh([cone((-.15*wide,.02,-.34),.10,(.15*wide,.02,-.34),.10),cone((0,.02,-.36),.15,(0,.03,-.9),.24),*limb([(-.19*wide,.02,-.36),(-.27*wide,-.02,-.62),(-.20*wide,-.17,-.86)],[.075,.06,.05]),*limb([(.19*wide,.02,-.36),(.27*wide,-.02,-.62),(.20*wide,-.17,-.86)],[.075,.06,.05])],dress,(-.5,-.4,-1),(.5,.35,-.15),step*1.6,.05,bump=.006); flesh([cone((0,.02,-.32),.055,(0,.0,-.12),.05)],skin,(-.1,-.1,-.4),(.1,.12,-.05),step,.03)
    if collar:   # two round flaps lying on the shoulders
        B=[cone((-.15*wide,.02,-.34),.10,(.15*wide,.02,-.34),.10),cone((0,.02,-.36),.15,(0,.03,-.9),.24),cone((0,.02,-.32),.055,(0,.0,-.12),.05)]
        def flap(P): x,y,z=P[...,0],P[...,1],P[...,2]; lobe=np.minimum(np.hypot(x-.068,(z+.305)*.95)-.088,np.hypot(x+.068,(z+.305)*.95)-.088); ring=np.hypot(x,y-.02)-.165; return np.maximum(np.where(y<-.02,np.minimum(lobe,ring+.03),ring),z+.235)
        flesh(B,collar,(-.25,-.25,-.45),(.25,.25,-.16),.0045,.05,grow=.014,keep=flap)
def enfant():
    FOG[1]=0; start(SP,(0,-1.75,.02),(0,0,-.13),62); sky((.03,.03,.03)); box((-2,.9,-2),(2,1,2),mat((.085,.10,.075),.9,.5,2)); skin=mat((.72,.56,.44),.45,.06,20); bust(skin,mat((.10,.13,.19),.9,.3,12),mat((.75,.70,.60),.8,.1,30))
    flesh([egg((0,0,.02),(.108,.122,.140)),egg((0,-.02,-.055),(.080,.095,.085)),egg((-.108,.02,0),(.016,.026,.034)),egg((.108,.02,0),(.016,.026,.034)),egg((0,-.118,-.008),(.011,.010,.030))],skin,(-.16,-.17,-.2),(.16,.17,.2),.0045,.03)   # no eyes, no mouth
    hair=mat((.030,.016,.010),.4,.5,26); flesh([egg((0,.016,.040),(.130,.138,.140)),egg((-.108,.035,-.07),(.036,.085,.125)),egg((.108,.035,-.07),(.036,.085,.125)),egg((0,.075,-.06),(.125,.085,.13))],hair,(-.2,-.2,-.26),(.2,.25,.24),.005,.025,cut=[egg((0,-.155,-.055),(.094,.115,.135))],bump=.002,kc=.008); ball((.085,-.06,.155),.022,mat((.45,.02,.03),.6)); ball((.060,-.07,.160),.030,mat((.45,.02,.03),.6),(1.3,.6,.8)); ball((.112,-.05,.140),.030,mat((.45,.02,.03),.6),(1.3,.6,.8))
    light((-.9,-1.2,.9),(1,.82,.58),38,.25); light((1.2,-.6,.2),(.45,.55,.7),5,.4); return finish(shot('enfant'),50,2,.30,.9)
def puits():
    FOG[:]=[(.030,.042,.050),.10]; start(SP,(.22,-2.45,1.95),(.02,-.1,.97),47); sky((.05,.075,.10),.8); box((-30,-5,-.1),(30,40,0),mat((.05,.06,.035),.95,.6,5)); st=mat((.19,.19,.17),.85,.5,9); r=np.random.default_rng(3)
    for k in range(7):
        n=17
        for j in range(n): a=(j+.5*(k%2))/n*2*np.pi; R_=.72+r.uniform(-.015,.02); flesh([egg((R_*np.cos(a),R_*np.sin(a),.07+.135*k),(.15,.15,.078))],st,(R_*np.cos(a)-.2,R_*np.sin(a)-.2,-.05+.135*k),(R_*np.cos(a)+.2,R_*np.sin(a)+.2,.18+.135*k),.022,bump=.012,sd=k*n+j)
    wd_=mat((.07,.05,.035),.9,.5,8); box((-.95,-.06,0),(-.83,.06,2.25),wd_); box((.83,-.06,0),(.95,.06,2.25),wd_); box((-1.05,-.05,2.15),(1.05,.05,2.27),wd_)
    sk=mat((.50,.52,.47),.5,.2,14); S=[]
    for s in(-1,1): w=(s*.27,-.50,1.10); S+=limb([(s*.24,-.20,.75),(s*.28,-.36,1.06),w],[.035,.028,.022])+hand(w,(s*.10,-.95,-.10),(0,-.25,1),(1,0,0),.24,.013,1.25)
    flesh(S,sk,(-.6,-1.1,.7),(.6,-.1,1.3),.009,.02); hz=mat((.012,.012,.014),.35,.3,30); flesh([egg((0,-.22,1.17),(.135,.14,.165))],sk,(-.2,-.45,.95),(.2,0,1.4),.009); flesh([egg((0,-.19,1.20),(.155,.155,.17)),cone((-.14,-.24,1.18),.05,(-.17,-.38,.96),.03),cone((.14,-.24,1.18),.05,(.17,-.36,.96),.03),cone((-.05,-.32,1.30),.035,(-.085,-.365,1.06),.018),cone((.06,-.32,1.30),.035,(.10,-.36,1.08),.016)],hz,(-.3,-.5,.85),(.3,.05,1.45),.009,.02,cut=[egg((0,-.37,1.13),(.082,.1,.10))],bump=.004)
    for s in(-1,1): ball((s*.045,-.345,1.165),.017,mat((.9,.95,.85),glow=1.0))
    for x,y,h in((-3.5,8,7),(-1.9,11,8),(2.4,9,7.5),(4.2,12,8),(.6,14,9),(-5,13,8)): flesh(limb([(x,y,0),(x+.1,y,h*.5),(x-.2,y,h)],[.22,.16,.05])+[c for q in range(7) for c in limb([(x,y,h*(.35+.08*q)),(x+r.uniform(-1,1),y,h*(.45+.08*q)),(x+r.uniform(-1.6,1.6),y,h*(.55+.08*q))],[.07,.045,.02])],mat((.02,.022,.02),.9),(x-2,y-.3,0),(x+2,y+.3,h+1.3),.07,.05)
    light((-2.2,-2.6,4.2),(.62,.78,.95),170,.3); light((1.8,1.5,3),(.5,.65,.8),30,.3); return finish(shot('puits'),60,2,.16,.8,gain=1.7)
def fauteuil():
    FOG[1]=0; start(SP,(.15,-3.1,1.15),(.05,0,.98),34); box((-4,.75,0),(4,.85,4),mat((.30,.23,.13),.9,.35,2)); box((-4,-5,-.1),(4,.8,0),mat((.10,.05,.03),.4,.5,5)); box((-4,.72,0),(4,.76,.16),mat((.06,.03,.02),.5)); K=turn(28)
    model('GreenChair_01',2,mat((.13,.045,.035),.7,.3,20),lambda q:(q@turn(-130+0).T)@np.eye(3)*1.0+[.28,-.15,0])
    hid=mat((0,0,0)); o=np.array([.28,-.12,0]); J=lambda *q:o+np.array(q)   # only its shadow is seen
    flesh([cone(J(0,.05,.5),.15,J(0,.08,1.02),.16),cone(J(-.19,.08,1.10),.06,J(.19,.08,1.10),.06),cone(J(0,.06,1.1),.05,J(0,.02,1.25),.045),egg(J(0,.0,1.40),(.095,.11,.14)),egg(J(0,.03,1.56),(.055,.055,.05)),*limb([J(-.22,.08,1.08),J(-.52,-.05,1.25),J(-.62,-.1,1.62)],[.05,.035,.022]),*limb([J(.22,.08,1.08),J(.36,0,.75),J(.3,-.2,.68)],[.05,.04,.025])],hid,(-.75,-.6,.3),(.85,.5,2.15),.016,.04,hide=True)
    flesh(hand(J(-.62,-.1,1.62),(-.12,0,1),(0,1,0),(1.25,0,0),.27,.011,.1),hid,(-.62,-.45,1.55),(-.1,.15,2.1),.006,.012,hide=True); light((1.55,-3.0,.75),(1,.66,.34),330,.03); light((-1.5,-3,2.6),(.5,.6,.8),10,.5); return finish(shot('fauteuil'),70,2,.20,.8)
def poupee():
    FOG[1]=0; start(SP,(0,-1.55,.03),(0,0,-.045),86); sky((.02,.02,.025)); box((-2,.9,-2),(2,1,2),mat((.10,.045,.05),.9,.5,2)); por=mat((.80,.71,.62),.18,.04,8); bust(por,mat((.35,.30,.24),.9,.25,18),mat((.62,.57,.46),.8,.15,30),wide=.9); E=[(s*.043,-.118,.018) for s in(-1,1)]
    flesh([egg((0,0,.03),(.118,.125,.138)),egg((0,-.025,-.055),(.090,.095,.080)),egg((-.055,-.085,-.040),(.042,.036,.038)),egg((.055,-.085,-.040),(.042,.036,.038)),egg((0,-.123,-.012),(.011,.014,.016)),egg((0,-.108,-.105),(.028,.022,.020))],por,(-.17,-.19,-.2),(.17,.17,.21),.0036,.022,cut=[egg(E[0],(.026,.040,.019)),egg(E[1],(.033,.055,.029))],kc=.005); ball((.043,-.060,.018),.030,mat((.002,.002,.002),1,0),(1.25,.9,1.15)); [ball((x_,-.1235+abs(x_)*.18,-.070+z_),.011,mat((.40,.03,.03),.3,.1),(1.15,.45,.42)) for x_,z_ in((-.011,.003),(.011,.003),(0,-.003))]; [ball((.043+x_,-.114,.018-.02-z_),.006,mat((.05,.003,.003),.2,.1),(.7,.5,3.2)) for x_,z_ in((-.006,.022),(.008,.040))]
    ball((-.043,-.088,.018),.024,mat((.85,.84,.80),.1,.02)); ball((-.043,-.1085,.018),.0085,mat((.10,.17,.22),.05,.1)); ball((-.043,-.1142,.018),.0042,mat((.003,.003,.003),.05,0))   # the other eye is missing
    for s in(-1,1): ball((s*.062,-.118,-.040),.017,mat((.62,.22,.18),.4,.1),(1,.28,1))
    r=np.random.default_rng(5); hz=mat((.30,.17,.06),.45,.4,30); C=[]
    for a in np.linspace(-2.1,2.1,25):
        for lay in(0,1):
            if abs(a)<.62 and lay: continue
            x,y=.125*np.sin(a),.02-.12*np.cos(a); z=.125 if abs(a)<.7 else .03+.02*lay; C.append(egg((x*1.02,y*1.02,z-(.09*lay)),(.027,.027,.032)))
    flesh([egg((0,.03,.07),(.128,.13,.125)),*C],hz,(-.2,-.2,-.16),(.2,.22,.24),.0048,.012,cut=[egg((0,-.17,-.01),(.096,.10,.118))],bump=.002,kc=.006)
    light((-.7,-1.3,.6),(1,.84,.62),26,.12); light((1.1,-.3,.5),(.5,.6,.8),8,.3); c=shot('poupee'); h,w=c.shape[:2]; r=np.random.default_rng(8); from bpy_extras.object_utils import world_to_camera_view as wv; import mathutils; bpy.context.view_layer.update(); v_=wv(sc,sc.camera,mathutils.Vector((.043,-.115,.018))); ex,ey=v_.x*w,(1-v_.y)*h
    for k in range(13):   # cracks from the empty eye
        L=int(r.uniform(45,150))
        x,y=ex,ey; a=k/13*6.28+r.uniform(-.2,.2)
        for t in range(L):
            a+=r.normal(0,.17); x+=np.cos(a); y+=np.sin(a); i,j=int(y),int(x)
            if 0<=i<h-1 and 0<=j<w-1 and c[i,j].mean()>.18: c[i:i+2,j:j+1+(t<L*.4)]*=.22
    return finish(c,80,2,.18,.9,crack=.7)
def serrure():
    w,h=SP; y,x=np.mgrid[:h,:w].astype(float); cx,cy=w/2,h*.40; wood=.5+.5*np.sin(x*.05+noise(h,w,22,1)*2.2+noise(1,w,3,2)*1.2); c=np.array([.17,.085,.04])*(.55+.55*wood[...,None])*(1+.25*noise(h,w,2,3)[...,None]*np.array([1,1,1])*.5)
    px,py=(x-cx)/118,(y-h*.47)/205; pl=(abs(px)**3.2+abs(py)**3.2)**(1/3.2); m=np.clip((1-pl)*60,0,1)[...,None]; gold=np.array([.50,.34,.13])*(.50+.35*np.clip(-px*.5-py*.6+.5,0,1)+.12*noise(h,w,5,4)*.6)[...,None]; edge=np.exp(-((pl-.94)/.03)**2)[...,None]; c=c*(1-m)+(gold*(1+edge*.7))*m; c*=1-.55*np.clip(1-abs(pl-1.02)/.05,0,1)[...,None]
    for sx,sy in((0,-.86),(0,.86)): d=np.hypot(x-cx-sx*118,y-h*.47-sy*205); c=np.where((d<11)[...,None],np.array([.34,.24,.10])*(1.3-d/16)[...,None]*(1-.7*(abs((x-cx)*.5-(y-h*.47-sy*205))<1.8))[...,None],c)
    R_=78; d=np.hypot(x-cx,y-cy); hole=np.maximum(R_-d,np.minimum(np.minimum((34+(y-cy)*.13)-abs(x-cx),y-cy),h*.40+185-y)); k=np.clip(hole/1.6,0,1)[...,None]
    # the eye behind
    ex,ey=(x-cx)/74,(y-cy+2)/74; lid=.62*(1-ex**2)**.75*(abs(ex)<1) if 0 else .62*np.clip(1-ex**2,0,1)**.7; eye=np.clip((lid-abs(ey-.02))*30,0,1)[...,None]; skin=np.array([.42,.27,.20])*(.55+.25*noise(h,w,4,6)*.5+.25*np.clip(-ey,0,1))[...,None]*(1-.5*np.exp(-((abs(ey)-lid)/.07)**2))[...,None]; skin*=np.clip(1.15-.35*np.hypot(ex,ey)**2,.05,1)[...,None]; ir=np.hypot(ex,ey+.02); an=np.arctan2(ey+.02,ex); fib=noise(1,720,1.5,9)[0][((an+np.pi)/(2*np.pi)*719).astype(int)]
    white=np.array([.86,.80,.68])*(1-.50*np.clip(ir-.25,0,1)**1.)[...,None]; vein=np.exp(-(noise(h,w,7,11)/.10)**2)*np.clip((ir-.42)*2.2,0,1)*.75; white=white*(1-vein[...,None]*np.array([.15,.80,.85])); iris=np.array([.50,.55,.42])*(.62+.20*fib+.35*np.clip(ir*2,0,1))[...,None]*(1-.8*np.exp(-((ir-.36)/.035)**2))[...,None]; e=np.where((ir<.37)[...,None],iris,white); e=np.where((ir<.10)[...,None],np.array([.01,.01,.01]),e); e+=np.exp(-(np.hypot(ex+.13,ey+.17)/.055)**2)[...,None]*.9; e*=(1-.55*np.clip(1-(ey-.02+lid)/.25,0,1))[...,None]; ins=skin*(1-eye)+e*eye; ins*=np.clip(1.25-np.clip((y-cy-50)/60,0,1.25),0,1)[...,None]; ins*=(1-.75*np.clip(1-hole/16,0,1))[...,None]
    c=c*(1-k)+ins*k; c*=np.clip(1.25-.8*np.hypot((x-cx)/w*1.6,(y-cy)/h*1.5)**1.4,.12,1)[...,None]; return finish(c,90,2,.10,.5,crack=.6)
def tree(x,y,h,m,r,br=8,w=.2): flesh(limb([(x,y,-.1),(x+r.uniform(-.1,.1),y,h*.5),(x+r.uniform(-.3,.3),y,h)],[w,w*.7,w*.25])+[c for q in range(br) for c in (lambda z0,s:limb([(x,y,z0),(x+s*r.uniform(.4,.9),y,z0+r.uniform(.2,.6)),(x+s*r.uniform(1.,1.9),y,z0+r.uniform(.3,1.3))],[w*.35,w*.2,w*.08]))(h*r.uniform(.3,.9),r.choice([-1,1]))],m,(x-2.1,y-.35,-.1),(x+2.1,y+.35,h+1.3),.055,.05)
def promenade():
    FOG[:]=[(.13,.14,.13),.075]; start(SP,(0,-5.2,1.35),(0,2,1.52),40); sky((.20,.215,.20),.9); r=np.random.default_rng(4); box((-40,-8,-.1),(40,60,0),mat((.085,.075,.04),.95,.5,3)); box((-.8,-8,.0),(.8,40,.01),mat((.17,.14,.10),.95,.3,6)); bk=mat((.022,.022,.02),.9)
    for x,y,h in((-2.6,1,7),(2.9,.2,7),(-3.9,4,8),(3.8,4.5,8),(-2.2,7,8),(2.3,8,8),(-5.5,8,8),(5.8,9,8),(-1.5,13,9),(1.8,14,9),(-4,15,9),(4.3,16,9)): tree(x,y,h,bk,r)
    dk=mat((.010,.010,.010),.8,.1); thin(.38,.6,3.15,dk,lean=-.16,reach=(-1,(-.30,.58,.86)),step=.016)
    dr=mat((.36,.035,.03),.9,.25,12); hr=mat((.05,.03,.015),.6); sk=mat((.55,.40,.30),.6); o=np.array([-.52,.55,0]); J=lambda *q:o+np.array(q)
    flesh([cone(J(0,0,.50),.19,J(0,0,.92),.085),cone(J(-.10,0,.92),.04,J(.10,0,.92),.04),*limb([J(.11,0,.91),J(.17,0,.88),J(.20,.02,.87)],[.038,.03,.026]),*limb([J(-.11,0,.91),J(-.17,0,.72),J(-.17,-.02,.58)],[.038,.032,.026])],dr,o+[-.35,-.3,.25],o+[.35,.3,1.05],.014,.03); flesh([egg(J(0,0,1.12),(.088,.10,.115))],sk,o+[-.15,-.15,.95],o+[.15,.15,1.3],.011); flesh([egg(J(0,-.015,1.135),(.10,.108,.115)),egg(J(-.11,-.02,1.04),(.03,.03,.10)),egg(J(.11,-.02,1.04),(.03,.03,.10))],hr,o+[-.2,-.2,.9],o+[.2,.2,1.3],.011,.02); flesh([c for s in(-1,1) for c in limb([J(s*.06,0,.5),J(s*.06,0,.05)],[.035,.028])],mat((.6,.55,.47)),o+[-.15,-.1,0],o+[.15,.1,.55],.011)
    light((-3,-4,6),(.9,.9,.8),260,1.); return finish(shot('promenade'),100,2,.14,.8,gain=1.1)
def cornu():
    FOG[1]=0; start(SP,(0,-2.5,.02),(0,0,-.13),64); sky((.02,.02,.02)); box((-2,.9,-2),(2,1,2),mat((.10,.055,.03),.9,.5,2)); su=mat((.022,.020,.022),.75,.3,15); S=[cone((-.24,.03,-.42),.11,(.24,.03,-.42),.11),cone((0,.03,-.5),.20,(0,.05,-1.1),.24),*limb([(-.30,.03,-.44),(-.38,-.02,-.72),(-.14,-.26,-.80)],[.09,.075,.055]),*limb([(.30,.03,-.44),(.38,-.02,-.72),(.14,-.26,-.80)],[.09,.075,.055]),cone((0,.02,-.34),.10,(0,.02,-.2),.085)]
    flesh(S,su,(-.6,-.45,-1.1),(.6,.4,-.14),.011,.04); wh=mat((.66,.60,.50),.8,.1,20); flesh([egg((0,-.155,-.47),(.065,.05,.16))],wh,(-.1,-.25,-.7),(.1,0,-.25),.007); flesh([egg((-.045,-.20,-.335),(.045,.02,.026)),egg((.045,-.20,-.335),(.045,.02,.026)),egg((0,-.21,-.335),(.016,.02,.018))],mat((.25,.015,.02),.5),(-.12,-.26,-.4),(.12,-.15,-.28),.005,.01)
    for s in(-1,1): flesh(hand((s*.14,-.27,-.80),(-s*.75,-.25,.1),(0,-1,.2),(0,.2,1),.13,.014,.4),mat((.45,.33,.26),.6),(-.35,-.55,-1),(.35,-.15,-.6),.007,.015)
    m=mat((.40,.33,.24),.55,.35,10); import wd; H=wd.House(); d=next(d for d in H.W['stat'] if d['m'].startswith('bull_head')); p=H.pos(d); q=np.c_[p[:,0],-p[:,2],p[:,1]]; c=(q.min(0)+q.max(0))/2; k=.62/(q.max(0)-q.min(0)).max(); q=(q-c)*k*1.25+[0,-.10,-.06]; t=H.idx(d); z_=q[:,2]; t=t[z_[t].min(1)>-.27]; mesh(q,t,m,True); bx=q[t].reshape(-1,3); print('bull',bx.min(0).round(2),bx.max(0).round(2)); [ball((s_*.088,-.150,.025),.013,mat((.95,.9,.75),glow=.8)) for s_ in(-1,1)]; [ball((s_*.090,-.161,.024),.006,mat((.003,.003,.003),.2,0)) for s_ in(-1,1)]
    light((-1.,-1.5,1.),(1,.78,.50),62,.15); light((1.3,-.4,.5),(.5,.55,.7),12,.3); return finish(shot('cornu'),110,2,.22,.9)
def maison():
    FOG[:]=[(.050,.060,.070),.030]; start(SL,(-1.5,-15,1.5),(0,0,3.4),32); sky((.065,.085,.11),.9); r=np.random.default_rng(6); box((-60,-16,-.1),(60,60,0),mat((.045,.05,.03),.95,.6,1)); wa=mat((.10,.095,.085),.9,.5,2); rf=mat((.030,.028,.032),.8,.4,3); bk=mat((.012,.012,.012),.9)
    box((-4,0,0),(4,6,5.4),wa); mesh([(-4.4,-.4,5.3),(4.4,-.4,5.3),(4.4,6.4,5.3),(-4.4,6.4,5.3),(-2.6,3,8.2),(2.6,3,8.2)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],rf); box((2.4,2,6),(3.1,2.7,9.1),wa); box((-3.4,-1.6,2.55),(1.6,0,2.7),rf)
    for x in(-3.3,-1.7,-.1,1.5): box((x-.07,-1.55,0),(x+.07,-1.4,2.6),mat((.13,.12,.11)))
    lit=mat((1,.60,.18),glow=3.2); dkw=mat((.012,.015,.02),.1,0)
    for x in(-2.7,0,2.7): box((x-.50,-.05,3.35),(x+.50,.0,4.75),mat((.15,.14,.12))); box((x-.42,-.07,3.42),(x+.42,-.02,4.68),lit if x==2.7 else dkw); box((x-.03,-.10,3.4),(x+.03,-.05,4.7),mat((.15,.14,.12))) if x!=2.7 else None; box((x-.42,-.10,4.03),(x+.42,-.05,4.08),mat((.10,.09,.08))) if x!=2.7 else None
    for x in(-2.3,.9): box((x-.4,-.06,.9),(x+.4,-.02,2.2),dkw)
    box((-1.2,-.06,0),(-.3,-.01,2.15),mat((.05,.02,.015)))
    flesh([cone((2.7,-.14,3.2),.20,(2.7,-.14,3.98),.17),cone((2.52,-.14,4.02),.06,(2.88,-.14,4.02),.06),egg((2.72,-.14,4.28),(.105,.10,.145)),egg((2.72,-.12,4.43),(.06,.06,.05)),*limb([(2.50,-.14,4.02),(2.38,-.16,3.72),(2.44,-.18,4.15)],[.05,.04,.03]),*hand((2.44,-.18,4.15),(0,0,1),(0,-1,0),(1,0,0),.15,.011,.1)],mat((.004,.004,.004),.9,0),(2.2,-.5,3.42),(3.2,.1,4.68),.014,.03)
    for x,y,h in((-7.5,-4,9),(-9.5,2,10),(7.,-3,9.5),(9.5,3,10),(-6.5,6,11),(6.5,7,11)): tree(x,y,h,bk,r,14,.28)
    for x in np.arange(-10,10,.45):
        if -1.9<x<-.2: continue
        box((x-.025,-6.5,0),(x+.025,-6.46,1.15+.06*np.sin(x*9)),bk)
    for a,b in((-10.,-1.9),(-.2,10.)): box((a,-6.5,.85),(b,-6.47,.9),bk)
    light((2.7,-1.2,4.),(1,.55,.18),22,.2); light((-9,-13,12),(.55,.70,.95),900,1.); c=shot('maison'); return finish(c,120,2,.10,.75,gain=1.35)
def foret():
    FOG[:]=[(.085,.105,.095),.085]; start(SL,(0,-4,1.5),(0,3,1.75),34); sky((.10,.125,.115),.9); r=np.random.default_rng(12); box((-40,-8,-.1),(40,60,0),mat((.045,.045,.025),.95,.6,3)); bk=mat((.030,.026,.020),.95,.5,5); T=[]
    for y in(-.6,1.2,3,5,7.5,10,14,18):
        for x in np.arange(-7-y*.3,7+y*.3,1.35+y*.07): x+=r.uniform(-.45,.45); T.append((x,y+r.uniform(-.6,.6)))
    for x,y in T:
        if abs(x-.75)<1.0 and y<3: continue
        w=r.uniform(.10,.26); flesh(limb([(x,y,-.1),(x+r.uniform(-.1,.1),y,2.5),(x+r.uniform(-.3,.3),y,6.2)],[w*1.25,w,w*.8]),bk,(x-.7,y-.45,-.1),(x+.7,y+.45,6),.07,bump=.03,sd=int(abs(x*100)))
    flesh(limb([(1.02,-1.0,-.1),(1.06,-1.0,3),(1.10,-1.0,6)],[.34,.29,.26]),bk,(.4,-1.5,-.1),(1.7,-.5,4),.035,bump=.03); pa=mat((.80,.78,.70),.5,.10,12)
    flesh([egg((.63,-1.12,1.86),(.112,.12,.185)),cone((.72,-1.0,1.72),.05,(.90,-.9,1.1),.07)],pa,(.42,-1.36,1.0),(1.1,-.7,2.2),.008,.03,cut=[egg((.585,-1.235,1.895),(.027,.05,.036)),egg((.675,-1.235,1.895),(.027,.05,.036)),egg((.630,-1.235,1.755),(.022,.05,.055))],kc=.008); flesh(hand((.93,-1.34,1.42),(-.85,-.02,.08),(0,-1,0),(0,0,1),.25,.014,.25),pa,(.36,-1.6,1.25),(1.05,-1.15,1.6),.006,.012); light((-.5,-3.2,2.1),(.85,.95,.85),24,.1,(.68,-1.2,1.7))   # somebody watches from behind the tree
    light((-2,-4,5),(.75,.9,.8),210,.6); c=shot('foret'); c=eyes(c,[(.155,.47),(.178,.47),(.305,.415),(.322,.415),(.845,.50),(.866,.50),(.442,.505),(.452,.505),(.945,.40),(.962,.40)],1.9,(1,.90,.55)); return finish(c,130,2,.10,.75,gain=1.2)
def repas():
    FOG[1]=0; start(SL,(0,-3.1,1.75),(0,.4,.98),34); sky((.012,.012,.016)); box((-5,2.6,0),(5,2.7,4),mat((.11,.05,.04),.9,.5,2)); box((-5,-5,-.1),(5,3,0),mat((.05,.03,.02),.5)); cl=mat((.58,.53,.43),.95,.14,6); sh=mat((.66,.62,.54),.95,.14,5); dk=mat((.004,.004,.004),1,0)
    box((-1.95,-.42,.72),(1.95,.58,.775),cl); box((-1.97,-.44,.16),(1.97,-.425,.772),cl); [flesh([cone((x,-.45,.17),.030,(x,-.44,.74),.012)],cl,(x-.06,-.52,.12),(x+.06,-.38,.78),.012) for x in np.arange(-1.9,1.95,.19)]; su=mat((.020,.017,.018),.8,.2,12); pa=mat((.78,.72,.60),.45,.06,14)
    for j,(x,h,t) in enumerate(((-1.45,1.46,.03),(-.73,1.55,-.03),(0,1.74,.05),(.74,1.53,.11),(1.45,1.44,-.02))):
        y=1.02+.05*(j%2); flesh([cone((x,y,.4),.20,(x,y,h-.42),.17),cone((x-.19,y,h-.38),.075,(x+.19,y,h-.38),.075),cone((x,y,h-.34),.06,(x+t*.7,y-.03,h-.12),.05),*limb([(x-.21,y,h-.38),(x-.27,y-.22,.92),(x-.17,y-.50,.82)],[.07,.05,.035]),*limb([(x+.21,y,h-.38),(x+.27,y-.22,.92),(x+.17,y-.50,.82)],[.07,.05,.035]),egg((x+t,y+.03,h+.02),(.12,.13,.17))],su,(x-.45,y-.65,.3),(x+.45,y+.3,h+.25),.013,.04)
        flesh([egg((x+t,y-.06,h),(.092,.085,.145))],pa,(x+t-.15,y-.2,h-.2),(x+t+.15,y+.1,h+.2),.0065,cut=[egg((x+t+s*.036,y-.145,h+.022),(.019,.04,.012)) for s in(-1,1)]+([egg((x+t,y-.145,h-.07),(.020,.04,.030))] if j==2 else []),kc=.006)   # white masks around the table, and an empty plate for you
        for s in(-1,1): flesh(hand((x+s*.17,y-.50,.815),(-s*.35,-.9,-.05),(0,0,1),(1,0,0),.13,.009,.15),pa,(x+s*.17-.2,y-.85,.77),(x+s*.17+.2,y-.42,.9),.006,.01)
    ball((0,-.18,.785),.17,mat((.52,.50,.45),.2,.1),(1,1,.08))
    for x in(-1.08,.38,1.1): ball((x,.25,.80),.045,mat((.35,.22,.08),.3)); flesh([cone((x,.25,.82),.014,(x,.25,1.04),.012)],mat((.7,.62,.45)),(x-.03,.2,.78),(x+.03,.3,1.07),.006); ball((x,.25,1.085),.014,mat((1,.62,.2),glow=14),(1,1,2.1)); light((x,.18,1.12),(1,.58,.22),9,.03)
    light((0,-2.6,2.4),(.7,.7,.85),14,.4); return finish(shot('repas'),140,2,.14,.8,gain=1.15)
def lit():
    FOG[1]=0; start(SL,(-.5,-3.0,1.05),(.05,0,.60),33); sky((.014,.016,.024)); box((-5,1.2,0),(5,1.3,4),mat((.10,.12,.15),.9,.4,2)); box((-5,-5,-.1),(5,1.3,0),mat((.085,.05,.032),.45,.5,4)); box((-5,1.16,0),(5,1.21,.15),mat((.05,.035,.03))); me=mat((.035,.032,.032),.4)
    for x in(-1.0,1.0):
        for y in(-.45,.45): box((x-.03,y-.03,0),(x+.03,y+.03,1.05 if x<0 else .85),me); ball((x,y,1.07 if x<0 else .87),.045,me)
        for z in((.55,.78,1.0) if x<0 else(.55,.8)): box((x-.018,-.45,z-.018),(x+.018,.45,z+.018),me)
        for y in(-.27,-.09,.09,.27): box((x-.012,y-.012,.5),(x+.012,y+.012,1.0 if x<0 else .8),me)
    box((-1,-.46,.44),(1,-.42,.50),me); ln=mat((.52,.50,.46),.95,.12,8); flesh([cone((-.85,-.25,.58),.10,(.9,-.25,.58),.10),cone((-.85,.25,.58),.10,(.9,.25,.58),.10),cone((-.85,0,.58),.10,(.9,0,.58),.10)],ln,(-1,-.5,.42),(1.03,.5,.75),.02,.1,bump=.006); flesh([egg((-.76,0,.72),(.17,.32,.08))],ln,(-1,-.4,.6),(-.5,.4,.85),.015,bump=.006)
    hr=mat((.05,.028,.015),.6); flesh([egg((-.70,0,.82),(.10,.095,.10))],mat((.6,.43,.33),.6),(-.85,-.15,.68),(-.55,.15,.96),.01); flesh([egg((-.73,.01,.84),(.105,.105,.105))],hr,(-.9,-.15,.68),(-.6,.15,1.),.01,cut=[egg((-.62,-.05,.80),(.09,.09,.08))]); bl=mat((.20,.045,.045),.95,.25,7)
    flesh([cone((-.45,0,.70),.17,(.80,0,.66),.13),cone((-.45,-.36,.60),.09,(.92,-.38,.58),.09),cone((-.45,.36,.60),.09,(.92,.36,.58),.09),cone((-.40,-.43,.50),.06,(.9,-.44,.47),.06)],bl,(-.65,-.6,.38),(1.03,.5,.92),.018,.1,bump=.014)
    sk=mat((.42,.44,.40),.55,.2,14); S=limb([(.15,.05,.09),(.02,-.35,.17),(-.16,-.68,.07)],[.05,.04,.028])+hand((-.16,-.68,.075),(-.45,-.88,-.03),(0,0,1),(.88,-.45,0),.30,.014,.28); flesh(S,sk,(-.75,-1.3,-.01),(.35,.2,.3),.009,.02)
    light((-2.6,-2.3,2.5),(.58,.72,1.),95,.25); light((1.8,-2.2,1.6),(1,.62,.35),14,.2); c=shot('lit'); c=eyes(c,[(.562,.700),(.604,.702)],3.4,(1,.92,.66)); return finish(c,150,2,.10,.8,gain=1.35)
def gentille(): im=Image.open(ROOT+'tools/tableaux/gentille.webp').convert('RGB').crop((70,0,582,640)).resize(SP,Image.LANCZOS); return np.asarray(im)
def mechante():
    w,h=SP; im=Image.open(ROOT+'tools/tableaux/mechante.webp').convert('RGB').resize((w,round(w*820/700)),Image.LANCZOS); a=np.asarray(im).astype(float)/255; c=np.zeros((h,w,3)); o=h-len(a); c[o:]=a; y,x=np.mgrid[:h,:w].astype(float)
    from PIL import ImageDraw; m=Image.new('L',(w,h)); q=ImageDraw.Draw(m); q.ellipse((84,o+52,w-96,o+520),fill=255); q.polygon([(0,h),(0,o+470),(90,o+385),(w-100,o+380),(w,o+460),(w,h)],fill=255); k=np.asarray(m.filter(ImageFilter.GaussianBlur(13))).astype(float)[...,None]/255; k=np.clip(k*1.7-.45,0,1); bg=np.array([.075,.05,.03])*(1+.25*noise(h,w,24,5)[...,None]); return finish(c*.95*k+bg*(1-k),160,1,.42,.9,crack=1.1)
FN=dict(couloir1=lambda:couloir(1,6.6),couloir2=lambda:couloir(2,3.3),couloir3=lambda:couloir(3,.55)); FN.update({n:globals()[n] for n in NAMES if n not in FN})
def cells(): return {n:(k%4,k//4) for k,n in enumerate(NAMES)}
def assemble():
    o=Image.new('RGB',(2048,2048))
    for n,(i,j) in cells().items():
        a=np.asarray(Image.open(D+n+'.png').convert('RGB').resize((512,512),Image.LANCZOS)).astype(float)/255; top=np.percentile(a.max(2),96); k=.62 if n=='mechante' else .5 if n=='fauteuil' else 1.1 if n in('couloir1','couloir2') else 1 if n in('gentille','promenade') else 1.35 if n in('puits','maison','foret') else min(2.2,.74/top); a=np.clip(a*k,0,1)**(.88 if k>1 else 1)   # bright enough to be seen in a dark room
        o.paste(Image.fromarray((a*255).astype('u1')),(i*512,j*512))
    o.save(ROOT+'game/data/tex/tableaux.webp','WEBP',quality=86,method=6)
if __name__=='__main__':
    todo=sys.argv[1:] or NAMES; import time
    for n in todo: t=time.time(); Image.fromarray(FN[n]()).save(D+n+'.png'); print(n,round(time.time()-t,1),'s',flush=True)
    if all(os.path.exists(D+n+'.png') for n in NAMES): assemble(); print('sheet done')
