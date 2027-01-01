"""Paints the face: wrinkles, sunken sockets, veins, grime. Textures of cloth and hair."""
from granny import *
import pickle
d=pickle.load(open(S+'granny.pkl','rb')); u0,v0,u1,v1=d['crop']; head=d['subs'][0]
N=2048
def fbm(shape,base=4,oct=6,seed=0,asp=1):
    r=np.random.default_rng(seed); o=np.zeros(shape); a=1;t=0
    for k in range(oct):
        n=base*2**k; g=r.random((max(2,int(n*asp))+1,n+1)); o+=a*ndi.zoom(g,(shape[0]/g.shape[0],shape[1]/g.shape[1]),order=3 if n<300 else 1,mode='nearest',grid_mode=True)[:shape[0],:shape[1]]; t+=a; a*=.5
    return o/t
def raster(uv,idx,attr,n):
    """attribute map in uv space (row 0 = v 1)"""
    im=np.zeros((n,n,attr.shape[1])); m=np.zeros((n,n),bool); p=np.stack([uv[:,0]*n-.5,(1-uv[:,1])*n-.5],1)
    for t in idx:
        a,b,c=p[t]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,n-1);y1=min(y1,n-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); dt=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(dt)<1e-9 or X.size==0: continue
        w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/dt; w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/dt; w2=1-w0-w1
        i=(w0>=-.02)&(w1>=-.02)&(w2>=-.02); v=w0[...,None]*attr[t[0]]+w1[...,None]*attr[t[1]]+w2[...,None]*attr[t[2]]
        im[Y[i],X[i]]=v[i]; m[Y[i],X[i]]=True
    return im,m
def fill(im,m):
    ix=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); return im[ix[0],ix[1]]
pm,mask=raster(head['uv'],head['idx'],np.c_[head['pos'],head['nor']],N//2)
pm=fill(pm,mask); pm=ndi.zoom(pm,(2,2,1),order=1); mask=ndi.zoom(mask.astype(float),2,order=1)>.5
X,Y,Z=pm[...,0],pm[...,1],pm[...,2]; nz=pm[...,5]; ax=np.abs(X)
eye=bones[bi['eye_l']]['h']; ex,ey,ez=eye; lip=teeth['P'].mean(0); my=lip[1]; 
front=head['pos'][np.abs(head['pos'][:,0])<.06]; face=front[front[:,2]>1.2]; nose=face[face[:,2].argmax()]; chin=face[(face[:,1]<my-.2)]; cy=chin[chin[:,2].argmax()][1]
print('eye',eye.round(2),'nose',nose.round(2),'mouth',my.round(2),'chin',cy.round(2))
G=lambda x,s:np.exp(-(x/s)**2); SS=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wb=(fbm((N,N),6,4,1)-.5)*.16; wb2=(fbm((N,N),14,4,2)-.5)*.10
H=np.zeros((N,N)); C=np.zeros((N,N))   # height, crease darkness
def crease(dist,width,amp,mk):
    global H,C
    g=G(dist,width)*mk; H-=amp*g; H+=amp*.45*(G(dist-width*2.1,width*1.3)+G(dist+width*2.1,width*1.3))*mk; C=np.maximum(C,np.clip(G(dist,width*.55)*mk*amp,0,1))
F=SS(.55,.9,Z)*SS(.0,.25,nz)            # front of the head
# forehead
for i,(yy,am) in enumerate([(ey+.34,.8),(ey+.45,1),(ey+.56,.9),(ey+.67,.75),(ey+.78,.5)]):
    y=yy+.05*np.sin(ax*6+i)+.03*np.sin(X*9+i*2)+wb*.45-.10*ax**2; crease(Y-y,.0125,am,F*SS(.62,.42,ax+.05*np.sin(i*3.))*(.55+.9*fbm((N,N),9,3,20+i)))
# frown
for s in(-1,1):
    for o,am in((.055,1),(.10,.6)): crease(X-s*(o+.10*(Y-ey-.12))-wb*.25,.011,am,F*SS(ey+.02,ey+.10,Y)*SS(ey+.34,ey+.22,Y))
# under the eyes: three bags, and crow's feet
r=np.hypot((ax-ex)*.82,(Y-ey+.02)*1.25); below=SS(ey+.02,ey-.06,Y)*SS(.48,.34,np.abs(ax-ex)); 
for rr,am in((.175,.9),(.235,1),(.30,.75),(.36,.4)): crease(r-rr-wb2*.5,.0105,am,F*below)
above=SS(ey+.02,ey+.08,Y)*SS(.4,.28,np.abs(ax-ex))
for rr,am in((.17,.7),(.225,.5)): crease(r-rr-wb2*.4,.010,am,F*above)
for k,an in enumerate((-.55,-.3,-.08,.14,.38,.62)):
    dx,dy=ax-(ex+.20),Y-(ey-.03); al=dx*np.cos(an)+dy*np.sin(an); ac=-dx*np.sin(an)+dy*np.cos(an)+.25*(al**2)*(1 if an>0 else -1)
    crease(ac-wb2*.35,.0095,.95,SS(.02,.07,al)*SS(.40,.20,al)*SS(-.1,.2,pm[...,5]+.35))
# nose to mouth, mouth to chin, cheeks
for o,am in((0,1.25),(.085,.7),(.165,.5)):
    t=np.clip((nose[1]+.12-Y)/(nose[1]+.12-(my-.22)),0,1); cx=.155+o+.17*t+.05*np.sin(t*3.1); crease(ax-cx-wb*.35,.0155,am,F*SS(my-.34,my-.16,Y)*SS(nose[1]+.16,nose[1]+.02,Y))
for o,am in((0,1),(.075,.6)): crease(ax-(.27+o+.12*(my-.1-Y))-wb*.3,.012,am,F*SS(cy-.12,cy+.02,Y)*SS(my-.04,my-.12,Y))
for k in range(7):
    c0=.36+k*.055; crease(ax-(c0+.16*np.sin((Y-my)*2.2+k)+wb*.8),.0085,.55,SS(.2,.6,Z)*SS(cy-.1,cy+.15,Y)*SS(ey-.25,ey-.42,Y)*fbm((N,N),7,3,40+k)*1.5)
# lips: purse-string lines
an=X*58+wb*18; lipm=F*G(Y-my,.17)*SS(.36,.24,ax)*SS(.02,.05,np.abs(Y-my)); H-=.55*lipm*(.5+.5*np.sin(an))**5; C=np.maximum(C,.5*lipm*(.5+.5*np.sin(an))**6)
# neck cords and rings
nk=SS(cy-.05,cy-.28,Y)
for k in range(7): crease(Y-(cy-.30-k*.12+.05*np.cos(X*5+k)+wb*.9),.012,.7,nk*(.4+fbm((N,N),8,3,60+k)))
for s in(-1,1): H+=.9*G(X-s*(.17+.16*(cy-.3-Y))-wb*.3,.045)*nk; C=np.maximum(C,.35*G(X-s*(.24+.16*(cy-.3-Y)),.04)*nk)
# crepe skin and pores
crepe=fbm((N,N),90,3,3); crepe2=fbm((N,N),48,3,4); H+=.55*(np.abs(crepe-.5)-.12)*1.6+.5*(crepe2-.5); pores=ndi.gaussian_filter(rng.standard_normal((N,N)),1.1); H+=.10*pores
H*=mask
# --- metric gradient -> tangent space normal
def nmap(h,px,py,k):
    gy,gx=np.gradient(h); n=np.dstack([-gx/px*k,gy/py*k,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return Image.fromarray(((n*.5+.5)*255).clip(0,255).astype(np.uint8))
P3=pm[...,:3]; px=np.linalg.norm(np.gradient(P3,axis=1),axis=2); py=np.linalg.norm(np.gradient(P3,axis=0),axis=2); px=np.clip(ndi.gaussian_filter(px,20),6e-4,.01); py=np.clip(ndi.gaussian_filter(py,20),6e-4,.01)
nmap(ndi.gaussian_filter(H,1.0),px,py,.0115).resize((1024,1024),Image.LANCZOS).save(S+'tx_head_n.png')
# --- colour
sk=Image.open(W+'textures/skin_old_caucasian_female.jpg').convert('RGB'); w=sk.size[0]; cr=sk.crop((int(u0*w),int((1-v1)*w),int(u1*w),int((1-v0)*w))).resize((N,N),Image.LANCZOS)
A=np.asarray(cr).astype(float)/255; g=A.mean(2,keepdims=True); A=g+(A-g)*.5
A*=np.array([.86,.84,.79]); n1=fbm((N,N),5,6,8); n2=fbm((N,N),22,5,9)
def tint(c,m): 
    global A; m=np.clip(m,0,1)[...,None]; A=A*(1-m)+A*np.array(c)*1.0*m
tint([.66,.60,.62],.75*SS(.45,.68,n1)); tint([.80,.55,.50],.55*F*(G(np.hypot(X,Y-nose[1]),.16)+.6*G(np.hypot(ax-.42,Y-(nose[1]+.02)),.2)))
sock=np.exp(-((ax-ex)/.255)**2-((Y-ey+.03)/.20)**2); tint([.30,.20,.24],F*sock*1.0); tint([.55,.16,.14],F*G(r-.13,.045)*.9)   # bruised sockets, raw rims
tint([.45,.30,.33],F*G(Y-my,.045)*SS(.34,.24,ax)); tint([.16,.06,.05],F*G(Y-my,.015)*SS(.33,.25,ax))
spots=SS(.69,.75,fbm((N,N),60,3,10)); tint([.70,.56,.46],spots*.55)
ve=np.abs(fbm((N,N),9,5,11)-.5); tint([.62,.64,.80],SS(.018,.004,ve)*.55*SS(.35,.6,fbm((N,N),4,2,12)))
ve=np.abs(fbm((N,N),26,4,13)-.5); tint([.80,.36,.34],SS(.02,.004,ve)*.45*F*G(np.hypot(ax-.3,Y-nose[1]),.35))
tint([.52,.37,.33],np.clip(C,0,1)*.62*(.5+fbm((N,N),12,3,77))); tint([.70,.64,.52],SS(.50,.72,n2)*.6)
drip=sum(G(X-x0-.012*np.sin(Y*16+x0*30),.011+.004*np.sin(Y*23))*SS(my-.05,my-.09,Y)*SS(l,l+.10,Y) for x0,l in((-.17,cy-.05),(-.10,cy+.10),(.19,cy+.02),(.05,my-.26)))
tint([.30,.03,.03],F*np.clip(drip,0,1)*.9)      # dried blood below the lips
A=A.clip(0,1); Image.fromarray((A*255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save(S+'tx_head.png')
# body (hands, feet): old, spotted; the torso area is flattened because cloth always covers it
b=np.asarray(sk.resize((1024,1024),Image.LANCZOS)).astype(float)/255; g=b.mean(2,keepdims=True); b=(g+(b-g)*.5)*np.array([.82,.76,.69]); M=1024
b=b*(1-.35*SS(.45,.7,fbm((M,M),6,6,30)))[...,None]; b=b*(1-.25*SS(.66,.74,fbm((M,M),80,3,31)))[...,None]; b[int(.06*M):int(.80*M),int(.17*M):int(.64*M)]=b[int(.3*M),int(.3*M)]
ve=np.abs(fbm((M,M),30,4,32)-.5); b*=1-(SS(.03,.0,ve)*.25)[...,None]*np.array([1,.8,.4]); Image.fromarray((b.clip(0,1)*255).astype(np.uint8)).save(S+'tx_body.png')
# eyes: milky, red rimmed
e=np.asarray(Image.open(W+'textures/eye_ice.jpg').convert('RGB').resize((512,512))).astype(float)/255; yy,xx=np.mgrid[0:512,0:512]/512.
for c in((.706,.297),(.286,.699)):
    r=np.hypot(xx-c[0],yy-c[1]); ir=SS(.125,.105,r)[...,None]; e=e*(1-ir*.55)+np.array([.78,.80,.76])*ir*.55; e*=1-(SS(.15,.24,r)*SS(.30,.26,r))[...,None]*np.array([.15,.75,.75]); pu=SS(.030,.022,r)[...,None]; e=e*(1-pu)+np.array([.03,.03,.03])*pu
Image.fromarray((e.clip(0,1)*255).astype(np.uint8)).save(S+'tx_eyes.png')
t=np.asarray(Image.open(W+'textures/teeth_front.jpg').convert('RGB').resize((256,256))).astype(float)/255*np.array([.80,.62,.36]); Image.fromarray((t.clip(0,1)*255).astype(np.uint8)).save(S+'tx_teeth.png')
h=np.asarray(Image.open(W+'textures/ponytail01.webp').convert('RGBA')).astype(float)/255; l=h[...,:3].mean(2); l=.24+.95*l; h[...,:3]=l[...,None]*np.array([.86,.84,.79]); Image.fromarray((h.clip(0,1)*255).astype(np.uint8)).save(S+'tx_hair.png')
Image.open(W+'textures/eyelashes01.webp').convert('RGBA').resize((256,256)).save(S+'tx_lashes.png')
def cloth(f,sz,col,sat,seed,out,stain=.55):
    a=np.asarray(Image.open(W+'textures/'+f).convert('RGB').resize((sz,sz),Image.LANCZOS)).astype(float)/255; g=a.mean(2,keepdims=True); a=(g+(a-g)*sat)*np.array(col); n=SS(.48,.72,fbm((sz,sz),5,6,seed)); a*=(1-stain*n)[...,None]; n=SS(.62,.74,fbm((sz,sz),3,6,seed+1)); a=a*(1-.75*n[...,None])+a*np.array([.42,.07,.06])*.75*n[...,None]; Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(S+out); return a
a=cloth('toigo_fisherman_sweater.jpg',1024,[.92,.80,.72],.12,50,'tx_sweater.png',.6); cloth('toigo_long_full_skirt.jpg',1024,[1.1,.85,.8],.45,60,'tx_skirt.png',.5); cloth('toigo_mj_cloth_shoes.jpg',256,[1,.8,.7],.5,70,'tx_shoes.png')
lum=np.asarray(Image.open(W+'textures/toigo_fisherman_sweater.jpg').convert('L').resize((1024,1024),Image.LANCZOS)).astype(float)/255; nmap(ndi.gaussian_filter(lum,1),1,1,9).save(S+'tx_sweater_n.png')
