"""Old family paintings for the frames, made from our own grandmother model, the kind one (gv.png: CLEAR=1 python mamie_view.py 0 gv.png 24 23.4 600 680 10 5.52)."""
from paths import ROOT,WORK
import numpy as np; from PIL import Image,ImageFilter; from scipy import ndimage as ndi
S=WORK+''; R=np.random.default_rng(7); g=Image.open(S+'gv.png').convert('RGBA')
def noise(n,s): a=ndi.gaussian_filter(R.standard_normal((n,n)),s); return (a-a.mean())/a.std()
def figure(grow): a=np.asarray(g.resize((grow,round(grow*g.size[1]/g.size[0])),Image.LANCZOS)).astype(float)/255; x=np.arange(grow); e=np.clip(np.minimum(x,grow-1-x)/130,0,1); return a[...,:3],ndi.gaussian_filter(a[...,3],1.2)*(e*e*(3-2*e))
def finish(c,name,scr=None):
    n=1024; im=Image.fromarray((np.clip(c,0,1)*255).astype('u1')).filter(ImageFilter.ModeFilter(7)).filter(ImageFilter.GaussianBlur(.8)); c=np.asarray(im).astype(float)/255; lum=c.mean(2,keepdims=True); c=lum*np.array([1.06,.90,.62])*.72+c*np.array([1.,.86,.64])*.28
    q=np.abs(noise(n,9)); q2=np.abs(noise(n,16)); cr=np.exp(-(q/.035)**2)*.45+np.exp(-(q2/.02)**2)*.5; br=noise(n,1.2)*.018+ndi.gaussian_filter1d(R.standard_normal((n,n)),9,axis=1)*.05; c=c*(1-cr[...,None]*.55)+br[...,None]*(.3+c)
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; c*=np.clip(1.18-.75*(x**2+y**2)**1.1,.08,1)[...,None]; c*=(1-.22*np.clip(noise(n,70),0,2))[...,None]
    if scr:
        for cx,cy in scr:
            for _ in range(26):
                t=np.linspace(-1,1,260); a=R.uniform(-.7,.7); L=R.uniform(38,78); px=cx+t*L*np.cos(a)+R.normal(0,9)+np.cumsum(R.normal(0,.25,260)); py=cy+t*L*np.sin(a)+R.normal(0,11); w=R.uniform(.8,2.2)
                for u,v in zip(px,py): i,j=int(v),int(u); k=int(w); c[max(0,i-k):i+k+1,max(0,j-k):j+k+1]=np.array([.60,.52,.38])*R.uniform(.75,1.05)
        for L_ in SMILE:
            q=np.array(L_,float); t=np.linspace(0,1,300)[:,None]; b=(1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t*t*q[2]+t**3*q[3]
            def line(p,w,g):
                for u,v in p: i,j=int(v),int(u); c[max(0,i-w):i+w+1,max(0,j-w):j+w+1]=np.array(g)*R.uniform(.75,1.05)
            for _ in range(7): line(b+R.normal(0,2.6,2)+np.cumsum(R.normal(0,.22,(300,2)),0),int(R.integers(1,3)),(.60,.52,.38))
            for u in np.linspace(.12,.94,6): a=b[int(u*299)]; line(a+np.linspace(-1,1,90)[:,None]*[R.uniform(-5,5),17]+R.normal(0,1.5,2),1,(.60,.52,.38))
    Image.fromarray((np.clip(c,0,1)**.92*255).astype('u1')).save(S+name)
EYES=[(518,454),(676,454)]   # where somebody scratched the second one
SMILE=[[(536,620),(480,606),(434,572),(408,528)],[(664,628),(700,612),(724,580),(734,546)]]   # and drew her a longer smile
def back(top,bot): y=np.linspace(0,1,1024)[:,None,None]; c=np.array(top)*(1-y)+np.array(bot)*y; c=np.broadcast_to(c,(1024,1024,3)).copy(); return c*(1+.16*noise(1024,38)[...,None])
def put(c,a,m,x,y,k=1.): 
    h,w=m.shape; y0,x0=max(0,y),max(0,x); y1,x1=min(1024,y+h),min(1024,x+w); s=(slice(y0-y,y1-y),slice(x0-x,x1-x)); c[y0:y1,x0:x1]=c[y0:y1,x0:x1]*(1-m[s][...,None])+a[s]*k*m[s][...,None]
a,m=figure(900); c=back((.13,.11,.08),(.05,.04,.03)); put(c,a,m,62,1024-m.shape[0]+6,.80); finish(c,'paint_a.png')
a,m=a[:,::-1],m[:,::-1]; c=back((.12,.12,.10),(.05,.04,.04)); put(c,a,m,62,1024-m.shape[0]+6,.74); finish(c,'paint_c.png',EYES)
