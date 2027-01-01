"""The icon of the app: her two faces in one, torn down the middle.
python icon.py <kind.png> <dead.png> : two square pictures of the game, same place, same pose"""
import sys; import numpy as np; from PIL import Image,ImageFilter; from scipy import ndimage as ndi
from paths import ROOT
n=1024; a,b=[np.asarray(Image.open(p).convert('RGB').resize((n,n),Image.LANCZOS)).astype(float)/255 for p in sys.argv[1:3]]; r=np.random.default_rng(4); y,x=np.mgrid[0:n,0:n]
z=lambda s:(lambda v:(v-v.mean())/v.std())(ndi.gaussian_filter(r.standard_normal((n,n)),s))
d=x-n*.492+z(38)*26+z(11)*9+z(3)*3                      # signed distance to the tear
k=np.clip(d/3+.5,0,1)[...,None]; c=a*(1-k)+b*k
c*=1-.80*np.exp(-np.abs(d-7)/9)[...,None]*(d>-4)[...,None]; e=np.exp(-((d+5)/3.2)**2)[...,None]*.75; c=c*(1-e)+np.array([.50,.05,.03])*e   # dark gap, raw edge
q=np.hypot((x-n/2)/(n/2),(y-n*.50)/(n/2)); c*=np.clip(1.16-.62*np.clip(q-.35,0,2)**1.3,.05,1.1)[...,None]; c=np.clip(c*1.12,0,1)**1.04
im=Image.fromarray((c*255).astype('u1')).filter(ImageFilter.UnsharpMask(2,60,2))
for s in(512,192): im.resize((s,s),Image.LANCZOS).save(ROOT+f'game/icon-{s}.png',optimize=True)
