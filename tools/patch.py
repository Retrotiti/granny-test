"""Changes made to the finished house without calculating it all again (the work/ folder is not needed). Each one is done once; its name is kept in world.json.
After a complete rebuild (export.py), run it again: it is the last step.
The steps that calculate light again need: pip install bpy scipy (about 5 minutes each; what is calculated is kept in work/).
usage: python3 tools/patch.py [again <name>]"""
import sys,os,pickle,numpy as np
from wd import House
from geo import Buf
import car as CAR
H=House(); W=H.W; P=W['plan']; done=W.setdefault('patch',[]); SX,T=P['SX'],P['T']; YB,YBC=-2.9,-.25
if len(sys.argv)>2 and sys.argv[1]=='again' and sys.argv[2] in done: done.remove(sys.argv[2])
def step(f):
    if f.__name__ in done: return
    f(); done.append(f.__name__); print('done:',f.__name__)
def find(z,m): return [d for d in W['stat'] if d['z']==z and d['m']==m and 'mv' not in d]
@step
def murs():   # the two ends of the wall along the cellar stairs had no thickness: one saw through the corner
    d=find(6,'@plA')[0]; p,n,u,i,l=H.pos(d),H.nor(d),H.uv(d),H.idx(d),H.light(d)
    def cap(pts,nn,lamp=1):
        nonlocal p,n,u,i,l
        q=np.array(pts,float); nn=np.array(nn,float); g=np.cross(q[1]-q[0],q[2]-q[0]); t=np.array([(0,1,2),(0,2,3)]); t=t if g@nn>0 else t[:,::-1]; o=[a for a in range(3) if abs(nn[a])<.9]
        k=[int(np.argmin(((p-a)**2).sum(1)+.4*(1-np.clip(n@np.array((1.,0,0)),0,1)))) for a in q]; i=np.r_[i,t+len(p)]; e=l[k].copy(); e[:,0]=e[:,0]*lamp; e[:,1]=e[:,1]*(.68 if not lamp else 1); l=np.r_[l,e]; p=np.r_[p,q]; n=np.r_[n,np.tile(nn,(4,1))]; u=np.r_[u,q[:,o]/2.6]
    cap([(SX,YB,2.33),(SX,YB,2.4),(SX,YBC,2.4),(SX,YBC,2.33)],(1,0,0)); cap([(SX-T,YB,6.6),(SX,YB,6.6),(SX,YBC,6.6),(SX-T,YBC,6.6)],(0,0,1),0); H.put(d,p,n,u,i,l)
@step
def serviettes():   # rail and second towel of the bathroom: clear of the door of Mamie's room
    for m,a,b,dz in(('@brass',2.05,3.35,-.46),('@linen',2.7,3.2,-1.04)):
        n=0
        for d in find(10,m):
            p=H.pos(d); s=(p[:,0]<10.2)&(p[:,1]>3.5)&(p[:,1]<4.4)&(p[:,2]>a)&(p[:,2]<b); n+=s.sum(); q=p.copy(); q[s,2]+=dz
            if s.any(): H.put(d,q)
        assert n>20,(m,n)
@step
def voiture():   # the car without its cover
    W['stat']=[d for d in W['stat'] if not d['m'].startswith('covered_car')]; [W['mats'].pop(k) for k in list(W['mats']) if k.startswith('covered_car')]
    c=next(c for c in P['cols'] if c[0]==6 and c[7] in('covered_car','voiture')); d=W['cast']['6'] if '6' in W['cast'] else W['cast'][6]; p,i=H.pos(d),H.idx(d); m=p[i].mean(1); s=(m[:,0]>c[1]-.05)&(m[:,0]<c[4]+.05)&(m[:,2]>c[3]-.05)&(m[:,2]<c[6]+.05)&(m[:,1]>YB+.03)&(m[:,1]<-1.3); print('shadow of the cover:',int(s.sum()),'triangles'); us,inv=np.unique(i[~s],return_inverse=True); H.put(d,p[us],i=inv.reshape(-1,3))
    for n,(m,t,rf,me) in CAR.MATS.items(): W['mats']['@'+n]=dict(W['mats']['@'+m],tint=list(t),rf=rf,metal=me)
    W['mats']['@verre']=dict(d=None,n=None,r=None,tint=[1,1,1],rf=1,metal=None,k='glass'); D={}
    def dyn(n): D[n]={}; return lambda m:D[n].setdefault(m,Buf())
    CAR.car(dyn)
    for n,ms in D.items():
        W['dyn'][n]=[]
        for m,b in ms.items(): p,nn,u,l,i=b.get(); W['dyn'][n].append(H.put(dict(m='@'+m),p,nn,u,i))
    c[7]='voiture'; import layout as L; h=next(h for h in L.HIDES if h[0]=='h7'); k=next(j for j,q in enumerate(P['hides']) if q[0]=='h7'); P['hides'][k]=['h7',6,*[list(x) if isinstance(x,tuple) else x for x in h[2:]]]; P['live']['car']=L.LIVE['car']
def kept(name,f):
    "long calculations are kept in work/"
    from paths import WORK
    n=WORK+f'light_{name}.pkl'
    if not os.path.exists(n): r=f(); pickle.dump(r,open(n,'wb'))
    return pickle.load(open(n,'rb'))
@step
def mur_cave():   # the wall along the cellar stairs was 7 cm thick: 22 cm now, on the garage side
    import relight as RL; from layout import SW; P['SW']=SW; c=W['cast']['6']
    for d in find(6,'@plA')+[c]:
        p=H.pos(d).copy(); s=(abs(p[:,0]-SX)<2e-3)&(p[:,1]<YBC+.01)&(p[:,2]>2.32)&(p[:,2]<6.61)
        if d is not c: n=H.nor(d); s&=(n[:,0]>.9)|((abs(n[:,2])>.9)&((abs(p[:,2]-2.33)<2e-3)|(abs(p[:,2]-6.6)<2e-3))); u=H.uv(d).copy(); u[s&(abs(n[:,2])>.9),0]+=(SW-SX)/2.6; assert s.sum()>50
        p[s,0]=SW; H.put(d,p,u=None if d is c else u)
    pan,parts,mvs=RL.room(H,'A'); box=(1.0,2.3,YB-.1,YBC+.05,2.1,7.0); near=[k for k,a in enumerate(parts) if not a.get('fix') and ((a['p'][:,0]>box[0]-.3)&(a['p'][:,0]<box[1]+.3)&(a['p'][:,2]>box[4]-.3)&(a['p'][:,2]<box[5]+.3)).any()]
    M,V=kept('mur',lambda:RL.raw('A',pan,parts,mvs,.5,near)); RL.mend(H,'A',M,V,pan,parts,box)
@step
def ombre_serviettes():   # the towels were moved, their shadow on the wall was not
    import relight as RL; pan,parts,mvs=RL.room(H,'W'); near=[k for k,a in enumerate(parts) if a['d']['m'] in('@brass','@linen')]
    M,V=kept('serviettes',lambda:RL.raw('W',pan,parts,mvs,.6,near)); RL.mend(H,'W',M,V,pan,parts,(10.,10.5,3.3,4.65,1.2,3.3))
@step
def bibliotheque():   # a larger library: 6.6 m by 7.5 m instead of 5 m by 6.1 m, with room to walk around the chairs and in front of the drawers
    import layout as L,house as HS,relight as RL; from geo import R; z=8; x1,z1=L.XQ,L.ZQ; old=P['rect']['8']; P['rect']['8']=list(L.RECT['Q'])
    NEW={'wooden_bookshelf_worn','gothic_statue'}; at=lambda n:[a for a in L.P if a[1]=='Q' and a[0]==n]
    MOVES=[(('round_wooden_table_01','industrial_pipe_lamp','vintage_microscope'),(.6,.5)),(('GreenChair_01',),(.5,.3)),(('ArmChair_01',),(.5,.7)),(('vintage_wooden_drawer_01',),(1.6,.5)),(('horse_head',),(1.6,.5))]; mv=lambda m:next((d for n,d in MOVES if m.split('|')[0] in n),None)
    stat=[d for d in W['stat'] if d['z']==z]; shell=[d for d in stat if d['m'] in('@trim','@velvet','@brass','@plank','@rug','@book')]; W['stat']=[d for d in W['stat'] if not any(d is s for s in shell)]
    for d in stat:
        q=mv(d['m'])
        if q: p=H.pos(d).copy(); p[:,0]+=q[0]; p[:,2]+=q[1]; H.put(d,p)
    east=lambda p:(p[:,0]>14.2)&(p[:,2]<8.6)&(p[:,2]>6.9)
    def both(p,box,to): s=(p[:,0]>box[0])&(p[:,0]<box[1])&(p[:,2]>box[2])&(p[:,2]<box[3]); return s,p+np.array([to[0],0,to[1]])
    COPY=[((10.,10.75,8.6,10.05),(0,2.8)),((11.1,12.7,5.9,6.65),(3.75,0))]   # two more bookcases
    def more(d,light=True):
        p,i=H.pos(d).copy(),H.idx(d); s=east(p); p[s,0]+=1.6; A=[[p],[H.nor(d)],[H.uv(d)],[H.light(d)],[i]] if light else [[p],[i]]; c=len(p)
        for box,to in COPY:
            s,q=both(H.pos(d),box,to); t=s[i].all(1); us,inv=np.unique(i[t],return_inverse=True); new=[q[us]]+([H.nor(d)[us],H.uv(d)[us],H.light(d)[us]] if light else [])+[inv.reshape(-1,3)+c]; [a.append(b) for a,b in zip(A,new)]; c+=len(us)
        A=[np.concatenate(a) for a in A]; H.put(d,A[0],*(A[1:3] if light else ()),**(dict(i=A[4],l=A[3]) if light else dict(i=A[1])))
    more(next(d for d in stat if d['m'].startswith('wooden_bookshelf')))
    g=next(a for a in L.P if a[0]=='gothic_statue' and a[1]=='L'); q=at('gothic_statue')[0]; turn=R('y',q[5]-g[5]); o,to_=np.array(g[2:5],float),np.array(q[2:5],float)
    for d in [d for d in W['stat'] if d['z']==1 and d['m'].startswith('gothic_statue')]: W['stat'].append(H.put(dict(z=z,m=d['m'],t=d['t']),(H.pos(d)-o)@turn.T+to_,H.nor(d)@turn.T,H.uv(d),H.idx(d),H.light(d)))
    wire=next(d for d in W['dyn']['bulb'] if d['m']=='@trim'); b_=next(b for b in L.BULBS if b[0]=='Q')   # wire of the lamp
    d=next(d for d in stat if d['m']=='@metal'); p=H.pos(d).copy(); p[:,0]+=.8; p[:,2]+=.4; H.put(d,p)   # bulb
    for d in [d for d in stat if W['mats'][d['m']].get('k')=='bulb']: p=H.pos(d).copy(); p[:,0]+=.8; p[:,2]+=.4; H.put(d,p)
    # the shell
    W['pan']=[d for d in W['pan'] if d['z']!=z]; C=[[],[],0]
    def cast(p,i): C[0].append(p); C[1].append(np.asarray(i)+C[2]); C[2]+=len(p)
    for m,b in HS.shell('Q').items(): p,n,u,l,i=b.get(); W['pan'].append(H.put(dict(z=z,m='@'+m,t=(1,1,1)),p,n,u,i,lm=l)); cast(p,i)
    for (zz,m),b in HS.bufs.items():
        if zz!='Q': continue
        p,n,u,l,i=b.get()
        if m=='trim': i=np.r_[i,H.idx(wire)+len(p)]; p,n,u=np.r_[p,H.pos(wire)+b_[1:4]],np.r_[n,H.nor(wire)],np.r_[u,H.uv(wire)]
        W['stat'].append(H.put(dict(z=z,m='@'+m,t=(1,1,1)),p,n,u,i,np.zeros((len(p),8),'u1')))
        if m in('plank','velvet'): cast(p,i)
    # simple shapes for the shadows: the furniture keeps its own
    d=W['cast']['8']; p,i=H.pos(d),H.idx(d); par=np.arange(len(p)); _,same=np.unique(np.round(p,4),axis=0,return_inverse=True)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; same=same.ravel(); e=np.r_[i[:,:2],i[:,1:]]; lab=connected_components(coo_matrix((np.ones(len(e)),(same[e[:,0]],same[e[:,1]])),shape=(len(p),)*2))[1][same]
    BOX=[(c,mv(c[7]+'|')) for c in P['cols'] if c[0]==z]+[([z,14.3,.84,11.2,14.8,1.3,11.6,''],(1.6,.5)),([z,12.5,.74,10.0,13.3,1.2,10.8,''],(.6,.5))]; kp=np.zeros(len(p),bool); q=p.copy(); n0=0
    for k in np.unique(lab):
        s=lab==k; a,b=p[s].min(0),p[s].max(0); c=next(((c,t) for c,t in BOX if (a>np.array(c[1:4])-.05).all() and (b<np.array(c[4:7])+.05).all()),None)
        if c: kp|=s; n0+=1; q[s]+=np.array([c[1][0],0,c[1][1]]) if c[1] else 0
    t=kp[i].all(1); us,inv=np.unique(i[t],return_inverse=True); f=H.put(dict(d),q[us],i=inv.reshape(-1,3)); more(f,False); print('shadow shapes kept:',n0,'pieces',int(t.sum()),'triangles of',len(i)); cast(H.pos(f),H.idx(f)); s=next(a for a in W['cast'].items() if a[0]=='1')[1]; sp,si=H.pos(s),H.idx(s); g_=[c for c in P['cols'] if c[0]==1 and c[7]=='gothic_statue'][0]; k=((sp>np.array(g_[1:4])-.03)&(sp<np.array(g_[4:7])+.03)).all(1); tt=k[si].all(1); us,inv=np.unique(si[tt],return_inverse=True); cast((sp[us]-o)@turn.T+to_,inv.reshape(-1,3)) if len(us) else None
    H.put(d,np.concatenate(C[0]),i=np.concatenate(C[1]))
    # the plan
    for c in [c for c in P['cols'] if c[0]==z]:
        if c[7]=='wooden_bookshelf_worn':
            if c[1]>14: c[1]+=1.6; c[4]+=1.6
            for box,to in COPY:
                if box[0]<(c[1]+c[4])/2<box[1] and box[2]<(c[3]+c[6])/2<box[3]: P['cols'].append([z,c[1]+to[0],c[2],c[3]+to[1],c[4]+to[0],c[5],c[6]+to[1],c[7]])
        else: a,b=mv(c[7]+'|'); c[1]+=a; c[4]+=a; c[3]+=b; c[6]+=b
    b=np.concatenate([H.pos(d) for d in W['stat'] if d['z']==z and d['m'].startswith('gothic_statue')]); P['cols'].append([z,*b.min(0).round(3).tolist(),*b.max(0).round(3).tolist(),'gothic_statue'])
    for m in P['mv']:
        if m['z']==z:
            for k in('piv','spot','front'): m[k][0]=round(m[k][0]+1.6,4); m[k][2]=round(m[k][2]+.5,4)
    P['windows']=[[L.Z[w[0]],*w[1:],L.side(w[0],w[1],w[2])] for w in L.WINDOWS]; P['lamps']['8']=L.LAMPS['Q']; P['sec']['8']=L.SEC['Q']; P['spots']=[[s[0],L.Z[s[1]],*s[2:]] for s in L.SPOTS]; P['patrol']=[[L.Z[p[0]],*p[1:]] for p in L.PATROL]
    pan,parts,mvs=RL.room(H,'Q'); M,V=kept('bibliotheque',lambda:RL.raw('Q',pan,parts,mvs,1.)); six,W['avg'][z]=RL.maps(M); RL.images(H,'Q',six)
    for k,l in RL.points(V,parts).items(): H.put(parts[k]['d'],l=l)
@step
def tableaux():   # one kind grandmother, one bad one, and 14 other frightening paintings (tableaux.py)
    import tableaux as TB; C=TB.cells(); sh='tex/tableaux.webp'; assert os.path.exists(H.O+sh),'run tableaux.py first'
    if sh not in W['sheets']: W['sheets'].append(sh)
    top=max(t[0] for m in W['mats'].values() for t in(m.get('d'),m.get('n'),m.get('r')) if t); W['mats']['tableaux']=dict(d=[top+1,W['sheets'].index(sh),0,0,2048],n=None,r=None,tint=[1,1,1],rf=1,metal=None)
    PLACE={(0,'03'):['poupee'],(0,'01'):['lit'],(1,'03'):['couloir1','couloir2'],(1,'02'):['cornu'],(2,'01'):['foret'],(3,'02'):['enfant'],(3,'01'):['maison'],(3,'03'):['serrure'],(4,'02'):['gentille'],(4,'03'):['puits'],(7,'02'):['promenade'],(9,'03'):['couloir3','fauteuil'],(9,'02'):['mechante'],(9,'01'):['repas']}
    # larger frames (not the one over the fireplace): the pictures were too small to be seen well
    F=[d for d in W['stat'] if 'picture_frame' in d['m']]; mid={}
    for d in F:
        if not d['m'].endswith(('_canvas','_artwork')): continue
        p=H.pos(d); n=2 if np.ptp(p,axis=0).max()>.9 else 1; mid[d['z'],d['m'].split('|')[0]]=[(q.min(0)+q.max(0))/2 for q in np.split(p,n)]
    for d in F:
        if d['z']==4 and '_02' in d['m']: continue
        p=H.pos(d); M=np.array(mid[d['z'],d['m'].split('|')[0]]); w=np.linalg.norm(p[:,None]-M[None],axis=2).argmin(1); c=M[w]; flat=int(np.argmin(np.ptp(p[w==0],axis=0))); k=np.full(3,1.35); k[flat]=1; H.put(d,c+(p-c)*k)
    for d in W['stat']:
        k=d['m'].split('|')
        if not(k[-1].endswith('_canvas') or k[-1].endswith('_artwork')): continue
        p,u,i=H.pos(d),H.uv(d).copy(),H.idx(d); names=PLACE[d['z'],k[0][-2:]]; lim=dict(zip(('03','01','02'),((.15,.85,.01,.99),(.03,.97,.13,.82),(.15,.85,.05,.95))))[k[0][-2:]]; n=len(names); g=len(p)//n   # one frame after the other
        for q,nm in enumerate(names):
            s=slice(q*g,(q+1)*g); assert np.ptp(p[s],axis=0).max()<1.1,(d['z'],k,np.ptp(p[s],axis=0)); x,y=C[nm]; v=u[s]; v=np.c_[(v[:,0]-lim[0])/(lim[1]-lim[0]),(v[:,1]-lim[2])/(lim[3]-lim[2])].clip(0,1)*.985+.0075; u[s]=(v+[x,y])/4
        H.put(d,u=u); d['m']='tableaux'
@step
def planches():   # planks lying at the very same level fought for the picture (every door, skirting boards, fireplace): one millimetre apart now
    import check_twins as TW; WOOD=('@trim','@brick','@stone','@plank','@door','@metal')
    for n in('door','front'): TW.apart(H,[d for d in W['dyn'][n] if d['m'].startswith('@door')])
    for z in range(14):
        D=[d for d in W['stat'] if d['z']==z and d['m'].split('|')[0] in WOOD and 'mv' not in d]
        if D: TW.apart(H,D)
@step
def retouches():   # small things seen in the pictures
    # two low cupboards turned around the middle of the furniture: their door went inside instead of opening
    for k,q in enumerate(P['mv']):
        if q['kind']!='turn': continue
        v=np.concatenate([H.pos(d) for d in W['stat'] if d.get('mv')==k]); lo,hi=v.min(0),v.max(0)
        if all(lo[a]-.02<=q['piv'][a]<=hi[a]+.02 for a in(0,2)): continue
        r=np.radians(q['rot']); left=np.array([-np.cos(r),0,np.sin(r)])*(1 if q['amt']<0 else -1); c=(lo+hi)/2; e=(hi-lo)/2; q['piv']=[round(float(x),4) for x in c+left*np.abs(e@np.abs(left))]; print('  hinge',k,q['name'],q['piv'])
    # the curtains of the child's room came through the back of the bed: they stop above it
    d=find(11,'@velvet')[0]; p,i=H.pos(d),H.idx(d); m=(p[:,0]>14.7)&(p[:,2]>8.3)&(p[:,2]<10.3); cut=4.135; low=m&(p[:,1]<cut); print('  curtain',m.sum(),low.sum()); p[low,1]=cut; a=np.linalg.norm(np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]),axis=1); H.put(d,p=p,i=i[~(low[i].all(1)|((a<1e-7)&low[i].any(1)))])
    # the box on the child's bedside table hung over the edge
    d=find(11,'CheeseBox_01|CheeseBox_01')[0]; p=H.pos(d); lo=p.min(0); H.put(d,p=(p-lo)*.7+[14.362,lo[1],7.376])
    # the grey sacks of the garage had holes at their corners
    d=find(6,'@linen')[0]; p,i=H.pos(d),H.idx(d); _,w=np.unique(np.round(p*4000).astype(int),axis=0,return_inverse=True); w=w.ravel(); E={}
    for t in i:
        for a,b in((0,1),(1,2),(2,0)): E[(w[t[a]],w[t[b]])]=(t[a],t[b])
    edge={a:(b,E[(a,b)]) for a,b in E if (b,a) not in E}; new=[]
    for a in list(edge):
        b=edge.get(a,(None,))[0]; c=edge.get(b,(None,))[0]
        if c is not None and edge.get(c,(None,))[0]==a and a<b and a<c: new.append([edge[a][1][0],edge[c][1][0],edge[b][1][0]])
    print('  corners',len(new)); H.put(d,i=np.r_[i,new])
@step
def ombre_rideau():   # the shadow of the long curtain stayed on the back of the bed: light taken from around it
    from scipy.spatial import cKDTree
    for d in W['stat']:
        if d['z']!=11 or not d['m'].startswith('vintage_day_bed'): continue
        p,n,l=H.pos(d),H.nor(d),H.light(d).astype(float).copy(); s=np.where((p[:,1]>3.45)&(n[:,0]<-.3))[0]; 
        if not len(s): continue
        t=cKDTree(p[s]); new=l.copy()
        for k in s:
            q=s[t.query_ball_point(p[k],.30)]; q=q[(n[q]@n[k])>.6]
            if len(q)>5: new[k]=np.maximum(l[k],np.percentile(l[q],70,axis=0))
        print('  bed',d['m'],len(s),(abs(new-l).max(1)>20).sum()); H.put(d,l=np.clip(np.round(new),0,255))
@step
def tonneaux():   # the barrels lying in the cellar had no head: one saw a black hole
    b=next(d for d in W['stat'] if d['z']==12 and d['m'].startswith('wine_barrel')); bp,bn,bl=H.pos(b),H.nor(b),H.light(b).astype(float); d=find(12,'@plank')[0]; p,n,u,i,l=H.pos(d),H.nor(d),H.uv(d),H.idx(d),H.light(d); r=.279; A=[]
    for z,y in((1.,-2.524),(1.78,-2.524),(2.56,-2.524),(1.39,-1.876),(2.17,-1.876)):
        for k in range(5):   # five boards, each a little forward or back
            a,c=-r+k*2*r/5+.0015,-r+(k+1)*2*r/5-.0015; t=np.linspace(a,c,5); e=np.sqrt(np.maximum(r*r-t*t,1e-6)); x=14.046+.003*((k*7+int(z*10))%3); m=len(t)
            q=np.r_[np.c_[np.full(m,x),y-e,z+t],np.c_[np.full(m,x),y+e,z+t]]; f=[v for j in range(m-1) for v in((j,j+1,m+j),(j+1,m+j+1,m+j))]; f=np.array(f); g=np.cross(q[f[0][1]]-q[f[0][0]],q[f[0][2]]-q[f[0][0]])[0]; f=f if g<0 else f[:,::-1]
            s_=(bp[:,0]<14.05)&(bn[:,0]<-.4)&(np.hypot(bp[:,1]-y,bp[:,2]-z)<.40); assert s_.sum()>20; L=np.median(bl[s_],axis=0); lt=np.tile(L,(2*m,1)); lt[m:]*=.9; A.append((q,np.tile([-1.,0,0],(2*m,1)),np.c_[q[:,2]+.31*k+z,q[:,1]],f,lt))
    c=len(p); I=[i]
    for q in A: I.append(q[3]+c); c+=len(q[0])
    H.put(d,p=np.r_[p,*[a[0] for a in A]],n=np.r_[n,*[a[1] for a in A]],u=np.r_[u,*[a[2] for a in A]],i=np.concatenate(I),l=np.clip(np.round(np.r_[l,*[a[4] for a in A]]),0,255)); print('  heads',len(A),L.round())
@step
def poele():   # the stove of the workshop: its rings touch each other, and the light there was zero: thin black lines
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    d=next(d for d in W['stat'] if d['z']==13 and d['m'].startswith('scandinavian_masonry')); p,n,i,l=H.pos(d),H.nor(d),H.idx(d),H.light(d).astype(float); q,v=np.unique(np.round(p,4),axis=0,return_inverse=True); v=v.ravel(); j=v[i]
    c=connected_components(coo_matrix((np.ones(2*len(j)),(np.r_[j[:,0],j[:,1]],np.r_[j[:,1],j[:,2]])),shape=(len(q),)*2),directed=False)[1][v]; lo=np.array([p[c==k].min(0) for k in range(c.max()+1)]); hi=np.array([p[c==k].max(0) for k in range(c.max()+1)])
    wide=((hi-lo)[:,0]>.7)[c]; lit=wide&(l[:,6]>70)&(l[:,:3].sum(1)>60); t=cKDTree(p[lit]); D,K=t.query(p[wide],k=40,distance_upper_bound=.16); N,L=np.r_[n[lit],[[0,0,0]]],np.r_[l[lit],[[0]*8]]
    w=np.clip((N[K]*n[wide][:,None]).sum(2)-.3,0,1)*np.exp(-(np.minimum(D,1)/.05)**2); s=w.sum(1,keepdims=True); m=(w[...,None]*L[K]).sum(1)/np.maximum(s,1e-9); ok=s[:,0]>1e-3; a=l[wide]; b=np.where(ok[:,None],np.maximum(a,m*.9),a); l[wide]=b
    # two rods and a string as thin as a hair stuck out of its side: seen from afar they flickered
    thin=((lo[:,2]<7.77)&(hi[:,2]<7.83)&(lo[:,1]>-1.7)&(lo[:,2]<7.76)); g=thin[c]; print('  stove',int(wide.sum()),'lifted',int((b.sum(1)-a.sum(1)>40).sum()),'thin',[(lo[k].round(2).tolist(),hi[k].round(2).tolist()) for k in np.where(thin)[0]])
    i=i[~g[i[:,0]]]; l=np.clip(l,0,255)
    # and between the rings there were real slits: a lining just behind them, seen only through the slits
    ax,az=(p[wide&(p[:,1]>-1.9)][:,[0,2]].min(0)+p[wide&(p[:,1]>-1.9)][:,[0,2]].max(0))/2; T_=p[i[wide[i].all(1)]]; A=np.radians(np.arange(150,391,7.5)); M=len(A); P2,I2=[],[]; c0=0
    A=np.r_[A]; dr=np.c_[np.sin(A),np.zeros(M),np.cos(A)]; e1,e2=T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]
    def far(y):   # distance from the axis to the outside, all around at height y
        o=np.array([ax,y,az]); R=np.zeros(M); s0=o-T_[:,0]; qv=np.cross(s0,e1)
        for k in range(M):
            h_=np.cross(dr[k],e2); a_=(e1*h_).sum(1); ok=abs(a_)>1e-12; f_=1/np.where(ok,a_,1); u_=f_*(s0*h_).sum(1); v_=f_*(qv@dr[k]); t_=f_*(e2*qv).sum(1); hit=ok&(u_>=0)&(v_>=0)&(u_+v_<=1)&(t_>.2); R[k]=t_[hit].max() if hit.any() else np.nan
        return R
    for y0,y1 in((-2.2,-2.03),(-1.68,-1.5),(-1.2,-1.0)):
        Y=np.arange(y0,y1+1e-6,.01); R=np.array([far(y) for y in Y]); R=np.where(np.isnan(R),np.nanmedian(R),R); E=np.pad(R,1,mode='edge'); R=np.min([E[1+a:len(Y)+1+a,1+b:M+1+b] for a in(-1,0,1) for b in(-1,0,1)],axis=0)-.003; r=len(Y)
        P2.append(np.stack([ax+R*np.sin(A),np.repeat(Y[:,None],M,1),az+R*np.cos(A)],2).reshape(-1,3)); f_=np.array([v for a in range(r-1) for b in range(M-1) for v in((a*M+b,a*M+b+1,(a+1)*M+b+1),(a*M+b,(a+1)*M+b+1,(a+1)*M+b))]); I2.append(f_+c0+len(p)); c0+=r*M
    P2=np.concatenate(P2); N2=np.c_[P2[:,0]-ax,np.zeros(len(P2)),P2[:,2]-az]; N2/=np.linalg.norm(N2,axis=1,keepdims=True); D,K=cKDTree(p[wide]).query(P2,k=40); w=(np.clip((n[wide][K]*N2[:,None]).sum(2)-.3,0,1)+1e-4)*np.exp(-(D/.05)**2); L2=(w[...,None]*l[wide][K]).sum(1)/w.sum(1,keepdims=True)*[.72,.72,.72,.72,.72,.72,.72,1]
    uv=H.uv(d); mid=p[i].mean(1); b_=i[wide[i].all(1)&(abs(mid[:,1]+1.33)<.1)&(mid[:,0]<14.15)]; big=b_[np.argmax(np.linalg.norm(np.cross(p[b_[:,1]]-p[b_[:,0]],p[b_[:,2]]-p[b_[:,0]]),axis=1))]; u0=uv[big].mean(0); U2=u0+np.c_[N2[:,2],P2[:,1]+1.6]*.004; print('  lining',len(P2),sum(map(len,I2)),'axis',ax.round(3),az.round(3))
    H.put(d,p=np.r_[p,P2],n=np.r_[n,N2],u=np.r_[uv,U2],i=np.r_[i,np.concatenate(I2)],l=np.clip(np.round(np.r_[l,L2]),0,255))
@step
def portes_cuisine():   # the white cupboard and the sink opened one through the other
    for m in W['plan']['mv']:
        if m['z']==5 and m['name']=='placard' and(abs(m['piv'][0]-7.4894)<.01 or abs(m['piv'][0]-7.58)<.01): m['amt']=88.*np.sign(m['amt']); print('  door',m['piv'],m['amt'])
@step
def batterie():   # a real battery (its posts on the side of the cables), its clamps, the spanner, the cells of the torch; the cables are no longer part of the car
    import objets; D={}
    for n,(m,t,rf,me) in CAR.MATS.items(): W['mats']['@'+n]=dict(W['mats']['@'+m],tint=list(t),rf=rf,metal=me)
    def dyn(n): D[n]={}; return lambda m:D[n].setdefault(m,Buf())
    CAR.car(dyn); objets.objets(dyn)
    for n,ms in D.items():
        W['dyn'][n]=[]
        for m,b in ms.items(): p,nn,u,l,i=b.get(); W['dyn'][n].append(H.put(dict(m='@'+m),p,nn,u,i))
    print('  ',{n:sum(d['ni']//3 for d in W['dyn'][n]) for n in D})
@step
def couvercles():   # the barrels standing in the cellar had a head without any light: one saw a black hole, and what was put on them floated. New boards on it, lit like the edge around
    b=next(d for d in W['stat'] if d['z']==12 and d['m'].startswith('wine_barrel')); bp,bn,bl=H.pos(b),H.nor(b),H.light(b).astype(float); d=find(12,'@plank')[0]; p,n,u,i,l=H.pos(d),H.nor(d),H.uv(d),H.idx(d),H.light(d); P2,N2,U2,I2,L2=[p],[n],[u],[i],[l.astype(float)]; c=len(p)
    for x,z,y,r,turn in((10.35,.527,-2.0605,.284,.5),(11.75,.50,-2.0605,.284,-.35),(14.35,4.95,-1.8255,.362,1.1)):
        rim=(abs(bp[:,1]-y-.03)<.03)&(np.hypot(bp[:,0]-x,bp[:,2]-z)<r+.06)&(bn[:,1]>.5)&(bl[:,6]>100); assert rim.sum()>20; co,si=np.cos(turn),np.sin(turn)
        for k in range(6):
            a,e_=-r+k*2*r/6+.001,-r+(k+1)*2*r/6-.001; t=np.linspace(a,e_,6); e=np.sqrt(np.maximum(r*r-t*t,1e-6)); m=len(t); h=y-.0006*((k*5+1)%3); q=np.r_[np.c_[t,-e],np.c_[t,e]]; w=np.c_[x+q[:,0]*co-q[:,1]*si,np.full(2*m,h),z+q[:,0]*si+q[:,1]*co]
            f=np.array([v for j in range(m-1) for v in((j,m+j,j+1),(j+1,m+j,m+j+1))]); g=np.cross(w[f[0][1]]-w[f[0][0]],w[f[0][2]]-w[f[0][0]])[1]; f=f if g>0 else f[:,::-1]
            g=np.hypot(bp[rim][:,0][None]-w[:,0][:,None],bp[rim][:,2][None]-w[:,2][:,None]); v=1/(g+.12)**2; lt=(v@bl[rim])/v.sum(1,keepdims=True)*.92
            P2.append(w); N2.append(np.tile([0,1.,0],(2*m,1))); U2.append(np.c_[q[:,0]+.37*k+x,q[:,1]*.9+.21*k]); I2.append(f+c); L2.append(lt); c+=2*m
    H.put(d,p=np.concatenate(P2),n=np.concatenate(N2),u=np.concatenate(U2),i=np.concatenate(I2),l=np.clip(np.round(np.concatenate(L2)),0,255))
@step
def vide_linge():   # the laundry chute going through the kitchen was a raw wooden block: tiles, paint and mouldings like the walls of the room
    from scipy.spatial import cKDTree
    from geo import box
    d=find(5,'@trim')[0]; p,n,u,i,l=H.pos(d),H.nor(d),H.uv(d),H.idx(d),H.light(d).astype(float); X0,X1,Z1=4.62,5.38,.62; A=p[i]; inn=((A>(X0-.006,-.01,-.01))&(A<(X1+.006,2.76,Z1+.006))).all((1,2)); own=np.unique(i[inn]); print('  block',int(inn.sum()))
    def lit(q,m,k=6):   # the light already calculated on the block, side by side
        o=np.empty((len(q),8))
        for ax,s in((0,-1),(0,1),(2,1),(1,1),(1,-1),(2,-1)):
            w=np.where((m[:,ax]*s>.7))[0]
            if not len(w): continue
            e=own[n[own][:,ax]*s>.9] if ax!=1 and not(ax==2 and s<0) else own[n[own][:,2]>.9]; D,K=cKDTree(p[e]).query(q[w],k=k); v=1/(D+.02)**2; o[w]=(v[...,None]*l[e][K]).sum(1)/v.sum(1,keepdims=True)
        return o
    R={}
    for (a,b,nn,len_),off in zip((((X0,.07),(X0,Z1),(-1,0,0),.55),((X0,Z1),(X1,Z1),(0,0,1),.76),((X1,Z1),(X1,.07),(1,0,0),.55)),(0,.55,1.31)):
        for m,y0,y1,rows,sc in(('@tile',0,1.45,7,.9),('@plK',1.45,2.75,6,2.2)):
            s=np.linspace(0,1,5); y=np.linspace(y0,y1,rows); S_,Y=np.meshgrid(s,y); q=np.c_[(a[0]+(b[0]-a[0])*S_).ravel(),Y.ravel(),(a[1]+(b[1]-a[1])*S_).ravel()]; f=np.array([v for r in range(rows-1) for k in range(4) for v in((r*5+k,r*5+k+1,(r+1)*5+k+1),(r*5+k,(r+1)*5+k+1,(r+1)*5+k))]); g=np.cross(q[f[0][1]]-q[f[0][0]],q[f[0][2]]-q[f[0][0]])@np.array(nn); f=f if g>0 else f[:,::-1]
            N=np.tile(np.array(nn,float),(len(q),1)); z=R.setdefault(m,[[],[],[],[],[],0]); z[0].append(q); z[1].append(N); z[2].append(np.c_[(off+S_.ravel()*len_)/sc+.078,Y.ravel()/sc]); z[3].append(f+z[5]); z[4].append(lit(q,N)); z[5]+=len(q)
    for m,z in R.items(): W['stat'].append(H.put(dict(z=5,m=m,t=[1,1,1]),*[np.concatenate(v) for v in z[:4]],np.clip(np.round(np.concatenate(z[4])),0,255)))
    b=Buf()
    for y0,y1,o in((.0,.13,.022),(.13,.15,.014),(1.435,1.48,.018),(2.655,2.70,.022),(2.69,2.75,.048)):   # skirting board, rail, cornice: same heights as on the walls
        box(b,(X0-o,y0,Z1-.03),(X1+o,y1,Z1+o),grain=0); box(b,(X0-o,y0,.07),(X0+.03,y1,Z1-.03),grain=2); box(b,(X1-.03,y0,.07),(X1+o,y1,Z1-.03),grain=2)
    bp,bn,bu,_,bi=b.get(); i=i[~inn]; H.put(d,p=np.r_[p,bp],n=np.r_[n,bn],u=np.r_[u,bu],i=np.r_[i,bi+len(p)],l=np.clip(np.round(np.r_[l,lit(bp,bn)]),0,255))
@step
def envers():   # the cloth hanging around the large table and all the plates were inside out: one saw the wood of the table through the cloth (check_back.py)
    import relight as RL
    c=find(7,'@cloth')[0]; e=find(7,'@enamel')[0]; p,n,i=H.pos(c),H.nor(c).copy(),H.idx(c).copy(); q=p[i]; S_=((q>(10.8,.3,2.1))&(q<(14.3,.79,3.75))).all((1,2)); out=np.array([12.5,0,2.9]); g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); box=S_&(q[:,:,1].min(1)>.745)&((abs(q[:,:,0]-12.5)<1.5005).all(1))&((abs(q[:,:,2]-2.9)<.5405).all(1))
    sk=S_&~box; print('  cloth',int(S_.sum()),'hanging',int(sk.sum())); assert sk.sum()==2100
    i[sk]=i[sk][:,::-1]; v=np.unique(i[sk]); assert not np.isin(v,i[~sk]).any(); n[v]*=-1; H.put(c,p,n,H.uv(c),i,H.light(c)); H.put(e,n=-H.nor(e),i=H.idx(e)[:,::-1])
    pan,parts,mvs=RL.room(H,'T'); k=[j for j,a in enumerate(parts) if a['d'] is c or a['d'] is e]; M,V=kept('nappe',lambda:RL.raw('T',pan,parts,mvs,.6,k))
    for j,l in RL.points(V,parts).items():
        if j in k: H.put(parts[j]['d'],l=l)
@step
def bord_nappe():   # a slit between the top of the table and the hanging cloth: its first row now touches the edge
    c=find(7,'@cloth')[0]; p,n=H.pos(c).copy(),H.nor(c).copy(); out=np.maximum(abs(p[:,0]-12.5)-1.5,abs(p[:,2]-2.9)-.54); m=(abs(p[:,1]-.768)<.003)&(out>.008)&(out<.03); print('  edge',int(m.sum())); assert 140<m.sum()<170; q=p[m]; q[:,0]=q[:,0].clip(11.006,13.994); q[:,2]=q[:,2].clip(2.366,3.434); q[:,1]=.7765; p[m]=q; n[m]=n[m]*.6+[0,.8,0]; H.put(c,p,n,H.uv(c),H.idx(c),H.light(c))
@step
def noirs():   # boards whose corners are hidden inside their neighbours had no light at all: black backs of chairs, black crates, black bands on the wardrobes (check_dark.py). They take the light of what is around and faces the same way
    import check_dark as CD; from scipy.spatial import cKDTree
    Z={}; todo=list(CD.seen(H))
    for z in {d['z'] for _,d,*_ in todo}:
        D=[d for d in W['stat'] if d['z']==z]; P_,N_,L_=(np.concatenate([f(d) for d in D]) for f in(H.pos,H.nor,H.light)); m=L_[:,:7].astype(int).sum(1)>60; Z[z]=(cKDTree(P_[m]),N_[m],L_[m].astype(float))
    tot=0
    for k,d,T,N,C,a,n0 in todo:
        t=H.idx(d); l=H.light(d).astype(float).copy(); dark=l[:,:7].sum(1)<CD.DARK; tree,NN,LL=Z[d['z']]; S_=np.zeros_like(l); w_=np.zeros(len(l)); big=(n0==3)|(a>4e-4)
        D,K=tree.query(C,k=400,distance_upper_bound=.8); K0=np.minimum(K,len(NN)-1); al=(NN[K0]*N[:,None]).sum(2); w=np.where(np.isfinite(D),np.clip(al-.35,0,1)/(np.minimum(D,9)+.05)**2,0); s=w.sum(1); ok=big&(s>1e-3)
        new=(w[...,None]*LL[K0]).sum(1)/np.maximum(s,1e-9)[:,None]*.9
        for j in np.where(ok)[0]:
            for v in t[T[j]]:
                if dark[v]: S_[v]+=new[j]*a[j]; w_[v]+=a[j]
        m=w_>0
        if m.any(): l[m]=S_[m]/w_[m][:,None]; H.put(d,l=np.clip(np.round(l),0,255)); tot+=int(m.sum())
    print('  corners lit again',tot)
@step
def seuil_cave():   # above the first step of the cellar stairs the wall stopped 2 cm under the floor: one saw the garage through the bevel of the board
    d=next(d for d in find(6,'@plA') if (abs(H.pos(d)-(1.1,-.02,2.4))<2e-3).all(1).any()); p=H.pos(d).copy(); n=H.nor(d); m=(abs(p[:,2]-2.4)<2e-3)&(abs(p[:,1]+.02)<2e-3)&(p[:,0]<1.11)&(n[:,2]>.9); assert m.sum() in(2,3,4),m.sum(); p[m,1]=-.0006; H.put(d,p)
@step
def solides():   # what one saw and what one bumped into were not the same (tests/solid.mjs, check_solid.py)
    import relief; C=relief.C; maps=relief.build(H)[1]
    # seen, but one walked through it: room, x0, x1, y0, y1, z0, z1
    P['extra']+=[[z,*b,''] for z,*b in ((6,8.73,9.37,-2.9,-2.42,11.15,11.77),(6,4.69,5.36,-2.9,-2.54,.19,.86),(6,7.14,7.92,-2.9,-2.54,.28,.83),(6,9.22,9.53,-2.9,-1.76,7.05,8.19),(6,9.2,9.53,-1.65,-1.15,3.21,3.67),(6,9.4,9.53,-2.9,-.7,8.7,8.93),(12,10.94,11.26,-2.9,-2.44,.22,.54),(4,9.36,9.83,.6,1.12,9.2,9.8),(3,1.03,1.13,0,1.24,6.6,6.72),(3,1.06,1.54,0,1.46,.18,.38),(10,10.19,10.37,3,3.42,.96,1.14),(12,12.22,12.38,-2.9,-1.81,5.62,5.8),(11,10.18,10.3,3,3.6,8.75,8.95),
    # slots too narrow for the player, where he was wedged and the picture shook
    (0,4.07,4.6,3,3.5,6.77,7.14),(6,1.88,2.42,-2.9,-2.05,.07,.48),(12,9.67,10.01,-2.9,-2.03,.18,.875),(11,10.07,10.45,3,3.34,7.63,7.95),(2,9.45,9.93,3,3.97,4.07,5.13),(12,13.9,14.93,-2.9,-1.78,5.4,5.83),(7,14.345,14.93,0,.54,5.43,5.83),(6,9.15,9.53,-2.9,-1.5,4.25,4.86),(6,9.25,9.53,-2.9,-1.76,6.7,7.08),(5,5.38,5.7,0,.94,.07,.6),(7,12.8,13.13,0,.45,3.71,4.15),(10,13.59,13.97,3,3.43,1.37,1.58),(8,15.76,16.53,0,.85,12.22,12.6))]
    # invisible walls: one box around a thing that is not a box. It is cut in slices that follow its outline
    new=[]
    for c in P['cols']:
        if c[7] not in('gothic_statue','scandinavian_masonry_heater','wooden_ladder','chinese_screen_panels','spinning_wheel_01','hand_truck','BarberShopChair_01'): new.append(c); continue
        m=maps[int(np.argmin([abs(c[2]-y) for y in relief.FLOORS]))]&0x7fff; i0,i1,k0,k1=[int(round(v/C)) for v in(c[1],c[4],c[3],c[6])]; o=m[k0:k1,i0:i1]>=280; flip=o.shape[0]>o.shape[1]; o=o.T if flip else o; u0,v0=(k0,i0) if flip else(i0,k0); S_=[]
        for a in range(0,o.shape[1],4):
            r=np.flatnonzero(o[:,a:a+4].any(1)); q=np.flatnonzero(o[:,a:a+4].any(0))
            if not len(r): continue
            b=[(u0+a+q[0])*C,(u0+a+q[-1]+1)*C,(v0+r[0])*C,(v0+r[-1]+1)*C]
            if S_ and abs(S_[-1][1]-b[0])<.01 and abs(S_[-1][2]-b[2])<.06 and abs(S_[-1][3]-b[3])<.06: L=S_[-1]; L[1]=b[1]; L[2]=min(L[2],b[2]); L[3]=max(L[3],b[3])
            else: S_.append(b)
        for b in S_:
            x0,x1,z0,z1=(*b[2:],*b[:2]) if flip else b; new.append([c[0],round(x0-.03,3),c[2],round(z0-.03,3),round(x1+.03,3),c[5],round(z1+.03,3),c[7]])   # World takes 3 cm off on each side
        print('  ',c[7],len(S_),'slices,',round(sum((b[1]-b[0])*(b[3]-b[2]) for b in S_)/((c[4]-c[1])*(c[6]-c[3]))*100),'% of the box')
    P['cols']=new; P['relief']=relief.build(H)[0]
H.save()
