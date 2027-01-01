"""Puts everything in world space: list of parts (zone, material, arrays) in a fixed order shared by the bake and the export."""
from paths import ROOT,WORK
import pickle,hashlib,numpy as np
from layout import *; from geo import R
S=WORK+''
H=pickle.load(open(S+'house.pkl','rb')); SKIP=('hanging_picture_frame_03_glass','mantel_clock_01_glass','alarm_clock_01_Glass','vintage_telephone_wall_clock_glass','vintage_grandfather_clock_01_glass','hanging_industrial_lamp_glass')
def xf(p,n,rot,sc,pos,ex):
    M=R('y',rot)
    if ex.get('flat'): M=M@R('x',90)
    if ex.get('hang'): M=M@R('x',90)
    if ex.get('lean'): M=M@R('x',ex['lean'])
    return p@M.T*sc+np.array(pos),n@M.T
parts=[];low=[];cols=[];mvs=[]   # mvs: drawers, doors and lids of the furniture
for (z,m),(p,n,u,l,i) in H['vert'].items(): parts.append(dict(z=z,m='@'+m,p=p,n=n,u=u,i=i,prop=-1,t=(1,1,1)))
LP=[(a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8]) for a in P]+[(a[0],a[1],a[2],a[3],a[4],a[5],a[6],None,{'fix':1}) for a in FIX]+[('bulb',b[0],b[1],b[2],b[3],0,1,None,{'fix':1}) for b in BULBS]
for k,(name,z,x,y,zz,rot,sc,col,ex) in enumerate(LP):
    if name=='bulb':
        for m,(p,n,u,l,i) in H['dyn']['bulb'].items(): parts.append(dict(z=z,m='@'+m,p=p+[x,y,zz],n=n,u=u,i=i,prop=k,t=(1,1,1),fix=1))
        continue
    d=np.load(S+f'props/{name}.npz'); p,n=xf(d['p'],d['n'],rot,sc,(x,y,zz),ex); mats=[str(a) for a in d['mats']]
    M0=len(mvs)
    mov=name in MOVE
    if mov:
        w=lambda a:xf(np.array(a,float).reshape(-1,3),np.zeros((1,3)),rot,sc,(x,y,zz),ex)[0]
        for q,(kind,am,cl,lb) in enumerate(MOVE[name].values()): mvs.append(dict(z=z,kind=kind,amt=am*(sc if kind=='slide' else 1),name=lb,piv=w(d['piv'][q])[0],rot=rot,spot=w(d['spot'][q])[0],room=(d['room'][q]*sc).tolist(),front=w([(d['box'][q][0]+d['box'][q][3])/2,(d['box'][q][1]+d['box'][q][4])/2,d['box'][q][5]])[0]))
    for g in range(int(d['g'].max())+1 if mov else 1):
        for q,mn in enumerate(mats):
            t=d['i'][(d['m']==q)&(d['g']==g if mov else True)]
            t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]   # flattened triangles would crash the light calculation
            if len(t)==0 or mn in SKIP: continue
            us,inv=np.unique(t,return_inverse=True); parts.append(dict(z=z,m=name+'|'+mn,p=p[us],n=n[us],u=d['u'][us],i=inv.reshape(-1,3),prop=k,t=ex.get('tint',(1,1,1)),fix=ex.get('fix',0),**({'mv':M0+g-1} if g else {}),**({'body':1} if mov and not g else {})))
    lp,_=xf(d['lp'],d['lp']*0,rot,sc,(x,y,zz),ex)
    if not ex.get('fix'): low.append((z,lp,d['li']))
    if col: cols.append([z,*p.min(0),*p.max(0),k])
for q in H['mv']:
    for m,(p,n,u,l,i) in q['mats'].items(): parts.append(dict(z=q['z'],m='@'+m,p=p,n=n,u=u,i=i,prop=-1,t=(1,1,1),mv=len(mvs)))
    b=q['box']; mvs.append(dict(z=q['z'],kind=q['kind'],amt=q['amt'],name=q['name'],piv=np.array(q['piv']),rot=q['rot'],spot=np.array(q['spot']),room=q['room'],front=np.array([(b[0]+b[3])/2,(b[1]+b[4])/2,b[5]])))
def pose(p,n,q,t):
    "moves a drawer or a door; t from 0 (closed) to 1 (open)"
    if q['kind']=='slide': return p+R('y',q['rot'])@np.array([0,0,q['amt']*t]),n
    a=np.radians(q['amt']*t); k=np.array([0,1.,0]) if q['kind']=='turn' else R('y',q['rot'])@np.array([1.,0,0]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); M=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return (p-q['piv'])@M.T+q['piv'],n@M.T
def key(a): return hashlib.md5(a['z'].encode()+a['m'].encode()+np.round(a['p'],4).astype('<f4').tobytes()).hexdigest()
if __name__=='__main__': print(len(parts),sum(len(a['p']) for a in parts),sum(len(a['i']) for a in parts),len(cols),sum(len(a[2]) for a in low)); [print(LP[c[7]][0],c[0],np.round(c[1:7],2)) for c in cols]
