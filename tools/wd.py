"""Reads and writes the finished house (game/data/world.json + world.bin) without the heavy work/ folder.
Every mesh becomes real arrays; save() packs them again, without leftovers."""
from paths import ROOT
import json,gzip,os,glob,numpy as np
O=ROOT+'game/data/'
def q16(a): lo=a.min(0);hi=a.max(0);r=np.maximum(hi-lo,1e-6); return np.round((a-lo)/r*65535).astype('<u2'),[round(float(x),5) for x in lo],[round(float(x),6) for x in r]
class House:
    O=O
    def __init__(s):
        s.W=json.load(open(O+'world.json')); raw=open(O+'world.bin','rb').read(); s.b=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw; s.old=len(raw)
    def lists(s): yield from (s.W['stat'],s.W['pan'],list(s.W['cast'].values()),*s.W['dyn'].values())
    def a(s,o,t,n,k): return np.frombuffer(s.b,t,n*k,o).reshape(n,k)
    def pos(s,d): return s.a(d['p'],'<u2',d['nv'],4)[:,:3]/65535*np.array(d['pr'])+np.array(d['pl'])
    def nor(s,d): return s.a(d['n'],'i1',d['nv'],4)[:,:3]/127.
    def uv(s,d): return s.a(d['u'],'<u2',d['nv'],2)/65535*np.array(d['ur'])+np.array(d['ul'])
    def idx(s,d): return s.a(d['i'],'<u4' if d['nv']>65535 else '<u2',d['ni']//3,3).astype(int)
    def light(s,d): return s.a(d['l'],'u1',d['nv'],8)
    def lm(s,d): return s.a(d['lm'],'<u2',d['nv'],2)/65535
    def add(s,x):
        while len(s.b)%4: s.b+=b'\0'
        o=len(s.b); s.b+=x.tobytes(); return o
    def put(s,d,p=None,n=None,u=None,i=None,l=None,lm=None):
        "gives new arrays to a mesh (all those whose length changes together)"
        if p is not None: P,d['pl'],d['pr']=q16(np.asarray(p,float)); d['nv']=len(P); d['p']=s.add(np.c_[P,np.zeros(len(P),'<u2')])
        if n is not None: d['n']=s.add(np.c_[np.round(np.clip(n,-1,1)*127).astype('i1'),np.zeros(len(n),'i1')])
        if u is not None: U,d['ul'],d['ur']=q16(np.asarray(u,float)); d['u']=s.add(U)
        if i is not None: i=np.asarray(i); d['ni']=int(i.size); d['i']=s.add(i.astype('<u4' if d['nv']>65535 else '<u2'))
        if l is not None: d['l']=s.add(np.asarray(l,'u1'))
        if lm is not None: d['lm']=s.add(np.round(np.clip(lm,0,1)*65535).astype('<u2'))
        return d
    def save(s):
        src=bytes(s.b); out=bytearray()
        for L in s.lists():
            for d in L:
                z={'p':d['nv']*8,'n':d['nv']*4,'u':d['nv']*4,'l':d['nv']*8,'lm':d['nv']*4,'i':d['ni']*(4 if d['nv']>65535 else 2)}
                for k,m in z.items():
                    if k in d:
                        while len(out)%4: out.append(0)
                        o=len(out); out+=src[d[k]:d[k]+m]; d[k]=o
        gz=gzip.compress(bytes(out),9,mtime=0); open(O+'world.bin','wb').write(gz); W=s.W
        W['bytes']=len(gz)+sum(os.path.getsize(O+f) for f in W['sheets'])+sum(os.path.getsize(O+f) for L in W['lm'] for f in L)+sum(os.path.getsize(f) for f in glob.glob(O+'mamie/*'))
        json.dump(W,open(O+'world.json','w'),separators=(',',':')); s.b=bytes(out); print('world.bin',round(s.old/1e6,2),'->',round(len(gz)/1e6,2),'MB')
