"""Light already calculated for each piece, and the list of points that still need it.
light0.npz = first full calculation; light_<pass>.npz = pieces added or changed since (made by bake_new.py)."""
import os,pickle
from scene import *
PASS=('lampD','lampI','other','ao')
def old_parts():
    "light of the first version, by piece, and by point for the mouldings (big groups where only some planks changed)"
    L=np.load(S+'light0.npz'); D={}
    for k in L.files: h,p=k.split('|'); D.setdefault(h,{})[p]=L[k]
    V={}
    for (z,m),(p,n,u,l,i) in pickle.load(open(S+'house0.pkl','rb'))['vert'].items():
        h=key(dict(z=z,m='@'+m,p=p)); V[z,'@'+m]=({(*q,*w):j for j,(q,w) in enumerate(zip(np.round(p,3).tolist(),np.round(n,2).tolist()))},D[h])
    return D,V
def light(use_new=True):
    "one entry per piece: {pass: array (points,3)}; nan where nothing is known yet"
    D,V=old_parts(); K1=pickle.load(open(S+'light1.pkl','rb')) if use_new and os.path.exists(S+'light1.pkl') else {}; N={p:dict(np.load(S+f'light_{p}.npz')) if use_new and os.path.exists(S+f'light_{p}.npz') else {} for p in PASS}; out=[]
    for a in parts:
        h=key(a); e={}; same=None; near=None
        for p in PASS:
            if h in N[p]: e[p]=N[p][h].astype(float); continue
            if h in D and not(p=='other' and a['z'] in 'AK'): e[p]=D[h][p].astype(float); continue
            r=np.full((len(a['p']),3),np.nan)
            if (a['z'],a['m']) in V and not(p=='other' and a['z'] in 'AK') and a.get('mv') is None:
                ix,d=V[a['z'],a['m']]; 
                if same is None: same=np.array([ix.get((*q,*w),-1) for q,w in zip(np.round(a['p'],3).tolist(),np.round(a['n'],2).tolist())])
                r[same>=0]=d[p][same[same>=0]]
            q=K1.get((a['z'],a['m'],a.get('mv')))
            if q and np.isnan(r).any():   # a piece that only moved by a few millimetres keeps its light
                if near is None: from scipy.spatial import cKDTree; c=max(q,key=lambda c:-abs(len(c[0])-len(a['p']))); dd,ii=cKDTree(np.c_[c[0],c[1]*.05]).query(np.c_[a['p'],a['n']*.05]); near=(c,ii,dd<.009)
                c,ii,ok=near; w=ok&np.isnan(r[:,0]); r[w]=c[2][p][ii[w]]
            e[p]=r
        out.append(e)
    return out
if __name__=='__main__':
    E=light(False); print({p:int(sum(np.isnan(e[p][:,0]).sum() for e in E)) for p in PASS},'points to calculate'); E=light(); print({p:int(sum(np.isnan(e[p][:,0]).sum() for e in E)) for p in PASS},'left')
