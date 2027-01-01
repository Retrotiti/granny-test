"""Light already calculated for each piece (see bake.py), and the list of points that still need it.
Each pass has its folder in work/light/: light.npz (one entry per piece) and room_<letter>.npy (walls, floor and ceiling)."""
import os,pickle
from scene import *
PASS=('lampD','lampI','other','ao')
def folder(p,fast=False): d=S+f'light{"_f" if fast else ""}/{p}/'; os.makedirs(d,exist_ok=True); return d
def light(p,fast=False):
    "one array (points,3) per piece; nan where nothing is known yet"
    d=folder(p,fast); D=dict(np.load(d+'light.npz')) if os.path.exists(d+'light.npz') else {}; G=pickle.load(open(d+'geo.pkl','rb')) if os.path.exists(d+'geo.pkl') else {}; out=[]
    for a in parts:
        h=key(a); r=np.full((len(a['p']),3),np.nan)
        if h in D: r=D[h].astype(float)
        elif (a['z'],a['m'],a.get('mv')) in G and a['prop']<0:   # mouldings: big groups where only some planks changed keep the light of the others
            h0,p0,n0=G[a['z'],a['m'],a.get('mv')]; ix={(*q,*w):j for j,(q,w) in enumerate(zip(np.round(p0,3).tolist(),np.round(n0,2).tolist()))}; s=np.array([ix.get((*q,*w),-1) for q,w in zip(np.round(a['p'],3).tolist(),np.round(a['n'],2).tolist())]); r[s>=0]=D[h0][s[s>=0]]
        out.append(r)
    return out
def save(p,E,fast=False):
    d=folder(p,fast); np.savez(d+'light.npz',**{key(a):e.astype('f2') for a,e in zip(parts,E)}); pickle.dump({(a['z'],a['m'],a.get('mv')):(key(a),a['p'],a['n']) for a in parts if a['prop']<0},open(d+'geo.pkl','wb'))
if __name__=='__main__': print({p:int(sum(np.isnan(e[:,0]).sum() for e in light(p))) for p in PASS},'points to calculate')
