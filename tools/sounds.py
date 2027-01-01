"""Collects CC0 sounds + synthesised ones -> game/snd/*.mp3"""
from paths import ROOT,WORK
import glob,os,re,subprocess,sys,ssl,urllib.request,concurrent.futures as cf,numpy as np,wave
S=WORK+''; O=ROOT+'game/snd/'; os.makedirs(O,exist_ok=True); os.makedirs(S+'snd',exist_ok=True)
SR=44100; rng=np.random.default_rng(5); names={}
for f in glob.glob(S+'cc0/opengameart-sound-effect*.names'):
    for l in open(f).read().split('\n'): names[l]=os.path.basename(f)[:-6]
def find(rx):
    r=[n for n in names if re.search(rx,n)]
    if not r: print('NOT FOUND',rx); return None
    return sorted(r,key=len)[0]
MO='alimiter=limit=0.9'
W={ # name: regex, filters, kbit
'step1':('sfx100v2_footstep_wood_01','volume=1.3',64),'step2':('sfx100v2_footstep_wood_02','volume=1.3',64),'step3':('sfx100v2_footstep_wood_03','volume=1.3',64),'step4':('sfx100v2_footstep_wood_04','volume=1.3',64),
'thunder':('sfx100v2_thunder_01','bass=g=6,volume=1.4',96),'creak':('creaky_door_hinge.wav','atrim=0:3.5,afade=t=out:st=2.8:d=0.7,loudnorm=I=-18',80),'dooropen':('100-CC0-SFX_0/door_open.ogg','volume=1.4',80),'doorclose':('100-CC0-SFX_0/door_close_02','volume=1.4',80),'slam':('100-CC0-SFX_0/slam_03','volume=1.5',80),
'locked':('LockedDoorHandleJiggle.ogg','volume=1.5',80),'unlock':('DoorLockSounds/UnlockDoor.ogg','volume=1.5',80),'glass':('100-CC0-SFX_0/glass_02','volume=1.5',80),'metal':('100-CC0-SFX_0/metal_04','volume=1.3',80),'metal2':('100-CC0-SFX_0/metal_09','volume=1.3',80),'chain':('80-CC0-RPG-SFX_0/chain_02','volume=1.5',80),
'shot':('100-CC0-SFX_0/shot_01','lowpass=f=5000,volume=0.9',80),'laugh':('witchlaugh.wav','asetrate=44100*0.86,aresample=44100,aecho=0.8:0.7:60|140:0.3|0.2,loudnorm=I=-15',96),'scream':('80-CC0-creature-SFX_0/scream_01','aecho=0.8:0.6:45:0.3,loudnorm=I=-10',96),'breath':('breathing tired.wav','atrim=0:7,loudnorm=I=-20',64),
'engine':('generic_car_startengine.wav','loudnorm=I=-14',96),'motor':('Car_Engine_Loop.ogg','loudnorm=I=-15',96),'cardoor':('Car_Door_Close.ogg','volume=1.3',80),'whisper1':('whisper_1.ogg','aecho=0.8:0.7:90|170:0.4|0.3,loudnorm=I=-22',64),'whisper2':('whisper_3.ogg','aecho=0.8:0.7:90|170:0.4|0.3,loudnorm=I=-22',64),
'rain':('amb_rain_loop_1.ogg','atrim=0:24,loudnorm=I=-24',96),'drone':('ambient_horror_0.ogg','atrim=0:60,loudnorm=I=-24',96),'heart':('heartbeat_slow_0.wav','atrim=0:4,bass=g=5,loudnorm=I=-14',64),'tick':('tickloop-amp.wav','atrim=0:12,loudnorm=I=-24',64),'fire':('fire-crackling/fire-1_0.ogg','atrim=0:20,loudnorm=I=-24',80),
'woodhit':('sfx100v2_wood_hit','volume=1.4',80),'switch':('sfx100v2_switch','volume=1.5',64),'squeak1':('wood_squeak_01','volume=1.5',64),'squeak2':('wood_squeak_02','volume=1.5',64),'cloth':('Cloth/Cloth_03','volume=1.6',64),'hit':('horror-hit-soundpack-1/.*(wav|ogg|mp3)$','loudnorm=I=-12',96)}
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def job(k):
    rx,flt,br=W[k]; n=find(rx)
    if not n: return k+' MISSING'
    src=S+'snd/'+k+os.path.splitext(n)[1]
    if not os.path.exists(src): open(src,'wb').write(urllib.request.urlopen(f'https://raw.githubusercontent.com/zuujis-cc0/{names[n]}/HEAD/'+urllib.request.quote(n),context=ctx,timeout=40).read())
    r=subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-af',flt+','+MO,'-ar',str(SR),'-ac','1','-b:a',f'{br}k',O+k+'.mp3'],capture_output=True,text=True); return f'{k:10s} {n[:70]} {r.stderr[:80]}'
def out(k,x,br=80,norm=.85):
    x=x/np.abs(x).max()*norm; w=wave.open(S+f'snd/{k}_s.wav','wb'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close(); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',S+f'snd/{k}_s.wav','-b:a',f'{br}k',O+k+'.mp3'],check=True)
from scipy.signal import butter,sosfilt,fftconvolve
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def room(x,t=.5,m=.25): 
    n=int(SR*t); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*7/t); ir=lp(ir,3500); ir/=np.sqrt((ir**2).sum()); return np.r_[x,np.zeros(n)]+m*fftconvolve(np.r_[x,np.zeros(n)],ir)[:len(x)+n]
def synth():
    # hummed "Au clair de la lune", in minor, old wavering voice
    mi={0:0,2:2,4:3,7:7,-5:-5,-3:-4,-1:-2}; seq=[(0,1),(0,1),(0,1),(2,1),(4,2),(2,2),(0,1),(4,1),(2,1),(2,1),(0,4)]; seq=seq+seq+[(2,1),(2,1),(2,1),(2,1),(-3,2),(-3,2),(2,1),(0,1),(-1,1),(-3,1),(-5,4)]+seq
    beat=.56; f=[];a=[]
    for s,d in seq: n=int(beat*d*SR); f.append(np.full(n,196*2**(mi[s]/12))); e=np.ones(n); k=int(.07*SR); e[:k]=np.linspace(.25,1,k); e[-k*2:]=np.linspace(1,.3,k*2); a.append(e)
    f=np.concatenate(f);a=np.concatenate(a); n=len(f);t=np.arange(n)/SR; f=np.convolve(np.r_[np.full(4000,f[0]),f,np.full(4000,f[-1])],np.hanning(3600)/np.hanning(3600).sum(),'same')[4000:-4000]
    dr=lp(rng.standard_normal(n),2.5); dr/=np.abs(dr).max(); f=f*(1+.011*np.sin(2*np.pi*5.4*t+.6*np.sin(t))+.022*dr); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*h)/h**1.35 for h in range(1,14)); x=bp(x,140,520)*1.3+.35*bp(x,800,1150)+.16*bp(x,2100,2700); br=bp(rng.standard_normal(n),900,3800)*.045; x=(x/np.abs(x).max()+br)*a*(1+.14*np.sin(2*np.pi*7.1*t)*np.abs(dr)); out('hum',room(x,1.1,.5),80,.8)
    # cane on wood
    for k,(f0,d) in enumerate(((150,.06),(132,.07),(165,.055)),1):
        t=np.arange(int(.35*SR))/SR; x=np.sin(2*np.pi*f0*t)*np.exp(-t/d)+.7*np.sin(2*np.pi*f0*2.7*t)*np.exp(-t/.03)+.4*np.sin(2*np.pi*f0*6.1*t)*np.exp(-t/.012)+.5*bp(rng.standard_normal(len(t)),700,3500)*np.exp(-t/.006); out(f'cane{k}',room(x,.4,.3))
    # slippers
    for k in(1,2,3):
        t=np.arange(int(.42*SR))/SR; e=np.exp(-((t-.15-.02*k)/.075)**2); x=bp(rng.standard_normal(len(t)),350+40*k,2400)*e*(1+.5*np.sin(2*np.pi*31*t)); x+=.9*lp(rng.standard_normal(len(t)),180)*np.exp(-((t-.29)/.03)**2)*3; out(f'slip{k}',room(x,.3,.2),64,.6)
    # rocking chair
    t=np.arange(int(2.6*SR))/SR; x=np.zeros(len(t))
    for c,f0 in((.35,420),(1.65,330)):
        e=np.exp(-((t-c)/.24)**2); fr=f0*(1+.25*np.sin(2*np.pi*1.1*(t-c))); g=(np.sin(2*np.pi*np.cumsum(fr)/SR)>.93)*1.; x+=bp(g*e,300,2600)*1.4+.25*lp(rng.standard_normal(len(t)),240)*e
    out('rock',x,64,.6)
    t=np.arange(int(.5*SR))/SR; out('trap',room(sum(np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d in((1870,.16),(2630,.11),(3410,.08),(930,.12)))+2*rng.standard_normal(len(t))*np.exp(-t/.008),.4,.3),80,.95)
    t=np.arange(int(1.2*SR))/SR; out('whoosh',bp(rng.standard_normal(len(t)),180,1400)*np.sin(np.pi*t/1.2)**2,64,.7)
    t=np.arange(int(3.*SR))/SR; out('buzz',sum(np.sin(2*np.pi*f*t)/k for k,f in enumerate((100,200,300,700,1100),1))*(.8+.2*np.sign(np.sin(2*np.pi*13*t))),48,.5)
    t=np.arange(int(2.*SR))/SR; out('static',(rng.standard_normal(len(t))*.5+.3*np.sin(2*np.pi*15625/4*t)),64,.5)
def house():
    # the wind around the house (loop), the beams that complain, the clock of the landing, something in the walls
    n=int(22*SR); t=np.arange(n)/SR; x=np.zeros(n); g=lambda a,b,c:.5+.5*np.sin(2*np.pi*t*a/22+b)*np.sin(2*np.pi*t*c/22+b*2)
    for k,(f0,a,b,c) in enumerate(((230,2,0,5),(410,3,1.7,7),(690,1,3.1,4))):
        z=rng.standard_normal(n*2); z=(lambda y:y[:n]*np.linspace(0,1,n)**.5+y[n:]*np.linspace(1,0,n)**.5)(z); S_=np.fft.rfft(z); fr=np.fft.rfftfreq(n,1/SR); y=np.fft.irfft(S_*np.exp(-((fr-f0)/(f0*.10))**2),n); y=y/np.abs(y).max()*g(a,b,c)**2.2/(1+k*.7); x+=y
    out('wind',x+.25*bp(np.r_[rng.standard_normal(n)],120,900)/3*g(2,0,5),56,.7)
    t=np.arange(int(2.4*SR))/SR
    for k,(f0,d) in enumerate(((92,1.),(71,1.3)),1):
        e=np.exp(-((t-d)/.55)**2); ph=np.cumsum(f0*(1+.22*np.sin(2*np.pi*.7*t+k)+.03*lp(rng.standard_normal(len(t)),9)))/SR; x=bp(((ph%1)<.13)*1.-.13,120,1500)*e*(1+.6*lp(rng.standard_normal(len(t)),14)); out(f'groan{k}',room(x,1.6,.6),56,.7)
    t=np.arange(int(4.5*SR))/SR; x=sum(a*np.sin(2*np.pi*196*r*t)*np.exp(-t/d) for r,a,d in((.5,.5,2.4),(1,1,1.7),(1.19,.6,1.3),(1.5,.45,1.),(2.01,.5,.8),(2.74,.25,.5),(3.02,.2,.35)))+.3*bp(rng.standard_normal(len(t)),900,4000)*np.exp(-t/.01); out('chime',room(x,1.8,.35),64,.8)
    t=np.arange(int(1.7*SR))/SR; x=np.zeros(len(t))
    for c in np.sort(rng.uniform(.05,1.45,26)): i=int(c*SR); m=int(.03*SR); x[i:i+m]+=bp(rng.standard_normal(m),1200,5200)*np.exp(-np.arange(m)/SR/.005)*rng.uniform(.3,1)
    out('scratch',room(x,.5,.3),56,.5)
if __name__=='__main__' and 'house' in sys.argv: house(); sys.exit()
if __name__=='__main__' and 'voice' in sys.argv: W={}; synth=house=lambda:0                # only the lines of tools/voice.py
if __name__=='__main__':
    with cf.ThreadPoolExecutor(8) as ex: print('\n'.join(ex.map(job,W)))
    synth(); house()
    for f in glob.glob(S+'voice/out/*.wav'):
        k=os.path.basename(f)[:-4]
        if not k.endswith('_raw'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-b:a','80k',O+(k if k=='hum' else 'v_'+k)+'.mp3'],check=True)
    print(len(os.listdir(O)),'files',sum(os.path.getsize(O+f) for f in os.listdir(O))//1000,'kB')
