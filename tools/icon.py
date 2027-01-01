"""The icon of the app: her two faces in one, torn down the middle.
python icon.py <kind.png> <dead.png> : two square pictures of the game, same place, same pose
Chrome only looks at the NAME of the icon: to change it on phones where the game is installed, change NAME below, in app.webmanifest and in index.html."""
NAME='mamie-duo'
import sys; import numpy as np; from PIL import Image,ImageFilter; from scipy import ndimage as ndi
from paths import ROOT
n=1024; a,b=[np.asarray(Image.open(p).convert('RGB').resize((n,n),Image.LANCZOS)).astype(float)/255 for p in sys.argv[1:3]]; r=np.random.default_rng(4); y,x=np.mgrid[0:n,0:n]
z=lambda s:(lambda v:(v-v.mean())/v.std())(ndi.gaussian_filter(r.standard_normal((n,n)),s))
d=x-n*.492+z(38)*26+z(11)*9+z(3)*3                      # signed distance to the tear
k=np.clip(d/3+.5,0,1)[...,None]; c=a*(1-k)+b*k
c*=1-.80*np.exp(-np.abs(d-7)/9)[...,None]*(d>-4)[...,None]; e=np.exp(-((d+5)/3.2)**2)[...,None]*.75; c=c*(1-e)+np.array([.50,.05,.03])*e   # dark gap, raw edge
def finish(c,sizes,name,light=1.12):
    q=np.hypot((x-n/2)/(n/2),(y-n*.50)/(n/2)); v=np.clip(1.16-.62*np.clip(q-.35,0,2)**1.3,.05,1.1)[...,None]; v=np.clip(c*v*light,0,1)**1.04; im=Image.fromarray((v*255).astype('u1')).filter(ImageFilter.UnsharpMask(2,60,2))
    for s in sizes: im.resize((s,s),Image.LANCZOS).save(ROOT+f'game/{name}-{s}.png',optimize=True)
finish(c,(512,192),NAME)
# the same for phones that cut the icon in their own shape: her whole face stays inside the middle circle, the background goes on around it
p=150; w=np.pad(c,((p,p),(p,p),(0,0)),'edge'); g=ndi.gaussian_filter(w,(14,14,0)); Y,X=np.mgrid[0:n+2*p,0:n+2*p]; o=np.clip(np.maximum.reduce([p-X,X-(n+p),p-Y,Y-(n+p)])/30+.5,0,1)[...,None]; w=w*(1-o)+g*o; m=int(n*.96); x0,y0=p+int(n*.478)-m//2,p+int(n*.475)-m//2; w=w[y0:y0+m,x0:x0+m]
finish(np.asarray(Image.fromarray((w*255).clip(0,255).astype('u1')).resize((n,n),Image.LANCZOS)).astype(float)/255,(512,),NAME+'-plein',1.45)
