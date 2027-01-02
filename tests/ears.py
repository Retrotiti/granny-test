"""Does Mamie only hear people, never the game itself (phone loudspeaker, or television with its delay)? Mixes the real sounds of the game, a voice and a room, and plays them to Ears (game/js/audio.js).  python3 tests/ears.py"""
import numpy as np,subprocess,json,os,tempfile; A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/game/'; SR=48000; R=np.random.default_rng(3); D=75
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'<f4').copy()
def db(x): return 10**(x/20)
def lay(y,x,t,g=1): i=int(t*SR); n=min(len(x),len(y)-i); y[i:i+n]+=x[:n]*g
def loop(x,n): return np.tile(x,n//len(x)+1)[:n]
N=D*SR; fond,amb,chase=dec('data/m_fond.mp3'),dec('data/m_amb1.mp3'),dec('data/m_chase.mp3'); S={k:dec('snd/'+k+'.mp3') for k in('step1','step2','step3','creak','glass','thunder','squeak1','dooropen','rain')}
game=loop(fond,N)*.3*.8+loop(S['rain'],N)*.42*.5; lay(game,amb,8,.35); lay(game,chase,48,.55)
t=3.
while t<D-3: lay(game,S[['step1','step2','step3','creak','squeak1','dooropen'][R.integers(6)]],t,R.uniform(.2,.9)); t+=R.uniform(.5,1.6)
for t in(14,33,58): lay(game,S['thunder'],t,.9)
lay(game,S['glass'],26,1.1); game=np.tanh(game*.8); voice=dec('snd/'+next(f for f in sorted(os.listdir(A+'snd')) if f.startswith('v_s')))if any(f.startswith('v_s') for f in os.listdir(A+'snd')) else None
if voice is None: # a made up voice: a buzzing tone through moving formants
    n=int(1.6*SR); t=np.arange(n)/SR; f0=150+25*np.sin(t*5); b=np.sign(np.sin(2*np.pi*np.cumsum(f0)/SR)); F=np.fft.rfft(b); f=np.fft.rfftfreq(n,1/SR); F*=sum(np.exp(-((f-c)/w)**2)*g for c,w,g in((550,160,1),(1500,260,.5),(2500,350,.25),(3400,400,.1))); voice=np.fft.irfft(F,n)*np.clip(np.sin(t*9)+.6,0,1)
voice/=np.sqrt(np.mean(voice**2)); said=[20.5,30,37,41,46,52,62,66,70]
E=170*(4200/170)**(np.arange(15)/14); hz=SR/1024; B=np.array([next((k for k in range(14) if i*hz>=E[k] and i*hz<E[k+1]),-1) for i in range(512)]); w=np.blackman(1024)
def bands(x):
    o=[]
    for k in range(1,int(D*60)): i=int(k*SR/60); s=x[max(0,i-1024):i]; s=np.pad(s,(1024-len(s),0)); p=(np.abs(np.fft.rfft(s*w))[:512]/1024)**2; o.append([round(float(10*np.log10(p[B==b].sum()+1e-12)),1) for b in range(14)])
    return o
def room(x,d,g,lo):  # what comes back into the microphone: late, weaker, without bass, with a little echo of the room
    f=np.fft.rfftfreq(N,1/SR); F=np.fft.rfft(x)*(f/(f+lo))*np.exp(-f/9000); y=np.fft.irfft(F,N)*db(g); y=np.roll(y,int(d*SR)); y[:int(d*SR)]=0; h=np.r_[1,R.standard_normal(int(.25*SR))*np.exp(-np.arange(int(.25*SR))/SR*18)*.03]; return np.convolve(y,h)[:N] if 0 else np.fft.irfft(np.fft.rfft(y,2*N)*np.fft.rfft(h,2*N),2*N)[:N]
G=bands(game); C=[]
for n,d,g,lo in(('haut-parleur du telephone',.05,-14,500),('tele, retard 0,35 s',.35,-20,80),('tele, retard 1,2 s',1.2,-20,80),('tele tres forte, 0,35 s',.35,-8,80),('casque',.05,-90,80)):
    for v in(None,-38,-28):
        y=room(game,d,g,lo)+R.standard_normal(N)*db(-64)
        if v is not None:
            for t in said: lay(y,voice,t,db(v))
        C.append(dict(n=n,v=v,m=bands(y)))
p=tempfile.mktemp('.json'); json.dump(dict(G=G,C=C,said=said,len=len(voice)/SR),open(p,'w'))
js='''import fs from 'fs'; globalThis.window??={}; const src=fs.readFileSync(process.argv[2],'utf8'); const {Ears,Mic}=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')); const J=JSON.parse(fs.readFileSync(process.argv[3])); let bad=0;
for(const c of J.C){ const e=new Ears(),m=new Mic(); m.on=true; m.e=e; let wrong=0,evt=0,last=-9; const got=new Set(); J.G.forEach((g,i)=>{ const t=(i+1)/60, x=e.hear(1/60,c.m[i],g); if(i===120) e.calm(); if(i<=120) return; const v=m.weigh(1/60,x); if(v>.12&&t-last>.7){ last=t; const k=c.v===null?-1:J.said.findIndex(s=>t>s&&t<s+J.len+.35); if(k>=0) got.add(k); else { evt++; } } });
 const ok=evt<=(c.n.includes('tres forte')?3:2)&&(c.v===null||c.n.includes('tres forte')&&1/* plus forte que la voix : rien a faire */||got.size>=(c.v>-30||c.n==='casque'?8:3)); if(!ok) bad++; console.log((ok?'ok  ':'NON ')+c.n.padEnd(28),c.v===null?'personne ne parle':'voix '+c.v+' dB','| entendue',got.size+'/'+J.said.length,'| fausses alertes',evt,'| retard appris',e.lag<0?'-':(e.lag*.05).toFixed(2)+' s'); }
process.exit(bad?1:0)'''
q=tempfile.mktemp('.mjs'); open(q,'w').write(js); r=subprocess.run(['node',q,A+'js/audio.js',p]); os.remove(p); os.remove(q); raise SystemExit(r.returncode)
