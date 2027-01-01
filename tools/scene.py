"""Puts everything in world space: list of parts (zone, material, arrays) in a fixed order shared by the bake and the export."""
from paths import ROOT,WORK
import pickle,numpy as np
from layout import *; from geo import R
S=WORK+''
H=pickle.load(open(S+'house.pkl','rb')); SKIP=('hanging_picture_frame_03_glass','mantel_clock_01_glass','alarm_clock_01_Glass','vintage_telephone_wall_clock_glass','vintage_grandfather_clock_01_glass','electric_stove_glass')
def xf(p,n,rot,sc,pos,ex):
    M=R('y',rot)
    if ex.get('flat'): M=M@R('x',90)
    if ex.get('hang'): M=M@R('x',90)
    return p@M.T*sc+np.array(pos),n@M.T
parts=[];low=[];cols=[]
for (z,m),(p,n,u,l,i) in H['vert'].items(): parts.append(dict(z=z,m='@'+m,p=p,n=n,u=u,i=i,prop=-1,t=(1,1,1)))
LP=[(a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8]) for a in P]+[(a[0],a[1],a[2],a[3],a[4],a[5],a[6],None,{'fix':1}) for a in FIX]+[('bulb',b[0],b[1],b[2],b[3],0,1,None,{'fix':1}) for b in BULBS]
for k,(name,z,x,y,zz,rot,sc,col,ex) in enumerate(LP):
    if name=='bulb':
        for m,(p,n,u,l,i) in H['dyn']['bulb'].items(): parts.append(dict(z=z,m='@'+m,p=p+[x,y,zz],n=n,u=u,i=i,prop=k,t=(1,1,1),fix=1))
        continue
    d=np.load(S+f'props/{name}.npz'); p,n=xf(d['p'],d['n'],rot,sc,(x,y,zz),ex); mats=[str(a) for a in d['mats']]
    for q,mn in enumerate(mats):
        t=d['i'][d['m']==q]
        if len(t)==0 or mn in SKIP: continue
        us,inv=np.unique(t,return_inverse=True); parts.append(dict(z=z,m=name+'|'+mn,p=p[us],n=n[us],u=d['u'][us],i=inv.reshape(-1,3),prop=k,t=ex.get('tint',(1,1,1)),fix=ex.get('fix',0)))
    lp,_=xf(d['lp'],d['lp']*0,rot,sc,(x,y,zz),ex)
    if not ex.get('fix'): low.append((z,lp,d['li']))
    if col: cols.append([z,*p.min(0),*p.max(0),k])
if __name__=='__main__': print(len(parts),sum(len(a['p']) for a in parts),sum(len(a['i']) for a in parts),len(cols),sum(len(a[2]) for a in low)); [print(LP[c[7]][0],c[0],np.round(c[1:7],2)) for c in cols]
