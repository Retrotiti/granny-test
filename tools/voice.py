"""French voice lines of the grandmother -> wav in scratch/voice/out"""
from paths import ROOT,WORK
import wave,os,subprocess,sys
from piper import PiperVoice
try: from piper import SynthesisConfig
except ImportError: SynthesisConfig=None
S=WORK+'voice/'; os.makedirs(S+'out',exist_ok=True)
LINES=dict(c1="Qui est là ?",c2="J'ai entendu quelque chose.",c3="C'est toi, mon petit ?",c4="Hmm. Un bruit.",s1="Je sais que tu es là.",s2="Sors de là, mon trésor.",s3="Mamie va te trouver.",s4="Tu ne peux pas te cacher longtemps.",s5="Toujours la même cachette.",h1="Te voilà !",h2="Reviens ici !",h3="Je te vois !",h4="Viens voir Mamie !",l1="Où es-tu passé ?",l2="Personne ne sort de ma maison.",
n1="Qui a ouvert cette porte ?",n2="Qui a touché à ma lumière ?",n3="On a touché à mes affaires.",m1="Je t'entends respirer.",m2="Parle plus fort, mon petit.",m3="Chut. Mamie t'entend.",m4="Je connais cette voix.",d1="Tu ne m'auras pas deux fois.",k1="Il est l'heure de dormir.",k2="Bonne nuit, mon petit.",k3="Mamie est très fâchée.",z1="Aïe ! Petit monstre.",w1="Ma lumière.",e1="Non ! Ne me laisse pas seule !",i1="Bienvenue chez Mamie.")
if __name__=='__main__':
    v=PiperVoice.load(S+'siwis/fr-siwis-medium.onnx',config_path=S+'siwis/fr-siwis-medium.onnx.json')
    for k,t in LINES.items():
        slow=1.0 if k[0] in 'he' else 1.3
        with wave.open(S+f'out/{k}_raw.wav','wb') as w: v.synthesize_wav(t,w,syn_config=SynthesisConfig(length_scale=slow,noise_scale=.8,noise_w_scale=.95))
        p=.80 if k[0] in 'he' else .74
        f=f"asetrate=22050*{p},aresample=44100,vibrato=f=6.2:d=0.28,tremolo=f=8.5:d=0.35,highpass=f=110,equalizer=f=900:t=q:w=1:g=3,equalizer=f=2600:t=q:w=1:g=4,acrusher=bits=9:mix=0.10:mode=log,aecho=0.8:0.6:38|71|113:0.28|0.20|0.13,apad=pad_dur=0.35,loudnorm=I=-17:TP=-1.5"
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',S+f'out/{k}_raw.wav','-af',f,'-ar','32000','-ac','1',S+f'out/{k}.wav'],check=True)
    print(len(LINES),'lines')
