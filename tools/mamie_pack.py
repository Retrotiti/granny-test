"""Packs her for the game: mamie_pack.py [folder] -> mamie.json, mamie.bin, m_*.webp (by default in game/data/mamie)"""
import sys,json,pickle,os,numpy as np
from paths import ROOT,WORK
from PIL import Image
S=WORK+''; OUT=sys.argv[1] if len(sys.argv)>1 else ROOT+'game/data/mamie'; os.makedirs(OUT,exist_ok=True); parts=pickle.load(open(S+'m_parts.pkl','rb')); d=pickle.load(open(S+'m_bones.pkl','rb')); bones,g=d['bones'],d['ground']; f=lambda p:(np.asarray(p)-[0,g,0])*.1; ix={b['n']:i for i,b in enumerate(bones)}
hb=np.array([b['h'] for b in bones]); hb0=hb.copy()   # where the finger joints go once the fingers have grown
for s in 'lr':
    for n in('index','middle','ring','pinky','thumb'):
        h=bones[ix[f'{n}_01_{s}']]['h']; t3=bones[ix[f'{n}_03_{s}']]['t']; a=t3-h; L=np.linalg.norm(a); a/=L
        for k in(2,3): i=ix[f'{n}_0{k}_{s}']; hb[i]=hb0[i]+a*((hb0[i]-h)@a)*.42
bn=[b['n'] for b in bones]; B=bytearray(); J=dict(bones=[dict(n=b['n'],p=(int(b['p']) if isinstance(b['p'],(int,np.integer)) else bn.index(b['p']) if b['p'] in bn else -1),h=f(b['h']).round(5).tolist(),t=f(b['t']).round(5).tolist(),hb=f(hb[i]).round(5).tolist()) for i,b in enumerate(bones)],subs=[],tex={})
def put(a):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(a.tobytes()); return o
n8=lambda n:np.c_[np.round(np.clip(n,-1,1)*127),np.zeros(len(n))].astype('i1')
TEX=dict(head='head',flesh='flesh',mouth='mouth',teeth='teeth',gums='gum',eye_l='eye',eye_r='eye',thread='thread',cap='cap',locks='lock',bun='bun',rims='rim',lens='lens'); SIZE=dict(head=2048,flesh=1024,eye=512,cap=(1024,512),lock=1024,bun=512,apron=1024,cardigan=1024,skirt=1024,hands=1024,collar=(1024,256),lens=(512,256),teeth=512,neck=512,apron_n=512,cardigan_n=512)
def pic(name,out,q,alpha=True,extra=None):
    if out in J['tex']: return out
    im=Image.open(S+name); im=im.convert('RGBA' if alpha and im.mode=='RGBA' else 'RGB')
    if extra is not None: im=im.convert('RGB'); im.putalpha(Image.open(S+extra).convert('L'))
    z=SIZE.get(out) or SIZE.get(out.split('_')[0]); z=(z,z) if isinstance(z,int) else z
    if z and im.size[0]>z[0]: im=im.resize(z,Image.LANCZOS)
    im.save(OUT+f'/m_{out}.webp',quality=q,method=4,exact=True,alpha_quality=92); J['tex'][out]=im.size; return out
for s in parts:
    t=s.get('tex',TEX.get(s['name'])); w=s['w']; w8=np.round(w*255).astype(int); w8[np.arange(len(w)),w8.argmax(1)]+=255-w8.sum(1); pB=s['posB']-(hb-hb0)[s['j']].__mul__(w[...,None]).sum(1)
    e=dict(name=s['name'],nv=len(s['pos']),ni=int(s['idx'].size),p=put(f(s['pos']).astype('<f4')),n=put(n8(s['nor'])),u=put((s['uv']*[1,-1]+[0,1]).astype('<f4')),pb=put(((pB-s['pos'])*.1).astype('<f4')),nb=put(n8(s['norB'])),j=put(s['j'].astype('u1')),w=put(w8.astype('u1')),i=put(s['idx'].astype('<u2')),two=bool(s.get('double')))
    if np.abs(s['d1']).max()>1e-4: e['d1']=put((s['d1']*.1).astype('<f4'))
    if t=='flesh': e['a']=e['b']=pic('m_flesh.png','flesh',84)
    else: e['a']=pic(f'm_{t}_a.png',t+'_a',86,t!='head'); e['b']=pic(f'm_{t}_b.png',t+'_b',86)
    if t=='head': e['na']=pic('m_head_na.png','head_na',88); e['nb_']=pic('m_head_nb.png','head_nb',88,extra='m_head_w.png')
    elif os.path.exists(S+f'm_{t}_n.png'): e['na']=e['nb_']=pic(f'm_{t}_n.png',t+'_n',84)
    J['subs'].append(e)
# her shadow: one single light shape, points closer than a small step are melted together
CELL=dict(head=.11,cap=.13,bun=.13,neck=.16,cardigan=.20,skirt=.26,hands=.075,legs=.2,shoes=.14); Q=dict(p=[],pb=[],j=[],w=[],i=[]); n0=0
for s in parts:
    c=CELL.get(s['name'])
    if not c: continue
    w=s['w']; w8=np.round(w*255).astype(int); w8[np.arange(len(w)),w8.argmax(1)]+=255-w8.sum(1); pB=s['posB']-(hb-hb0)[s['j']].__mul__(w[...,None]).sum(1); k=np.floor(s['pos']/c).astype(int); _,inv,cnt=np.unique(k,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); m=np.stack([np.bincount(inv,s['pos'][:,a])/cnt for a in range(3)],1); d2=((s['pos']-m[inv])**2).sum(1); o=np.lexsort((d2,inv)); rep=o[np.r_[True,inv[o][1:]!=inv[o][:-1]]]
    t=inv[s['idx'].reshape(-1,3)]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; t=t[np.unique(np.sort(t,1),axis=0,return_index=True)[1]]
    Q['p'].append(f(s['pos'][rep]).astype('<f4')); Q['pb'].append(((pB-s['pos'])[rep]*.1).astype('<f4')); Q['j'].append(s['j'][rep].astype('u1')); Q['w'].append(w8[rep].astype('u1')); Q['i'].append((t+n0).astype('<u2')); n0+=len(rep)
Q={k:np.concatenate(v) for k,v in Q.items()}; J['shadow']=dict(nv=n0,ni=int(Q['i'].size),**{k:put(v) for k,v in Q.items()}); print('shadow',n0,'points',Q['i'].size//3,'triangles')
open(OUT+'/mamie.bin','wb').write(B); json.dump(J,open(OUT+'/mamie.json','w'),separators=(',',':')); print(len(J['subs']),'parts',round(len(B)/1e6,1),'MB shapes',round(sum(os.path.getsize(OUT+'/'+x) for x in os.listdir(OUT) if x.endswith('.webp'))/1e6,1),'MB pictures')
