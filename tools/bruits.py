"""Small sounds made by calculation alone (numpy, scipy, ffmpeg): petrol poured into a tank, ratchet of a spanner.
python3 tools/bruits.py   writes them in game/snd/; then python3 tools/pack.py"""
from paths import ROOT
import os,subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; O=ROOT+'game/snd/'; rng=np.random.default_rng(11)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def out(k,x,br=80,norm=.85):
    x=np.asarray(x,float); x=x/np.abs(x).max()*norm; subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1' if x.ndim==1 else '2','-i','-','-b:a',f'{br}k',O+k+'.mp3'],input=(x*32767).astype('<i2').tobytes(),check=True); print(k,round(len(x)/SR,2),'s')
def loop(x,n):   # the end melts into the beginning
    m=len(x)-n; w=np.linspace(0,1,m); y=x[:n].copy(); y[:m]=x[:m]*w**.5+x[n:]*(1-w)**.5; return y
def room(x,t=.5,m=.25):
    n=int(SR*t); ir=lp(rng.standard_normal(n)*np.exp(-np.arange(n)/SR*7/t),3500); ir/=np.sqrt((ir**2).sum()); return np.r_[x,np.zeros(n)]+m*fftconvolve(np.r_[x,np.zeros(n)],ir)[:len(x)+n]
def pour():
    # a thin stream, and the big bubbles of air that go back into the can: "glou, glou"
    n=int(4*SR); N=n+SR//2; t=np.arange(N)/SR; x=.10*bp(rng.standard_normal(N),900,5200)*(1+.5*lp(rng.standard_normal(N),9)/.02*.15)+.16*bp(rng.standard_normal(N),260,760)
    at=.06
    while at<4.45:
        f0=rng.uniform(150,235); d=rng.uniform(.085,.15); k=int(d*SR*1.6); u=np.arange(k)/SR; f=f0*(1+.9*(u/d)**1.5); g=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-((u-d*.42)/(d*.34))**2); g+=.35*np.sin(2*np.pi*np.cumsum(f*2.03)/SR)*np.exp(-((u-d*.5)/(d*.25))**2); a=int(at*SR); e=min(N,a+k); x[a:e]+=g[:e-a]*rng.uniform(.55,1.); at+=rng.uniform(.19,.33)
    # small drops in the tank
    for _ in range(90): a=int(rng.uniform(0,4.4)*SR); f=rng.uniform(700,1900); u=np.arange(int(.03*SR))/SR; x[a:a+len(u)]+=.10*rng.uniform(.3,1)*np.sin(2*np.pi*f*(1+6*u)*u)*np.exp(-u/.007)
    out('pour',loop(x,n),80,.8)
def ratchet():
    # one turn of the spanner: six small clicks that tighten, and the metal that complains a little
    t=np.arange(int(.52*SR))/SR; x=np.zeros(len(t))
    for k in range(6): a=int((.02+k*.052-.0012*k*k)*SR); u=t[:len(t)-a]; x[a:]+=(.6+.08*k)*(sum(np.sin(2*np.pi*f*u+p)*np.exp(-u/d) for f,d,p in((2350,.010,0),(3720,.007,1),(5150,.005,2),(1180,.014,.5)))+1.5*bp(rng.standard_normal(len(u)),1500,7000)*np.exp(-u/.0025))
    u=t; x+=.22*np.sign(np.sin(2*np.pi*np.cumsum(310+120*np.exp(-((u-.34)/.06)**2))/SR))*np.exp(-((u-.34)/.055)**2)*bp(rng.standard_normal(len(u)),600,2600)
    out('ratchet',room(x,.35,.22),80,.8)
if __name__=='__main__': [f() for n,f in(('pour',pour),('ratchet',ratchet)) if len(sys.argv)<2 or n in sys.argv[1:]]
