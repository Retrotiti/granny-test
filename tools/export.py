"""Packs the world, textures, lightmaps, sounds and the grandmother for the game."""
from paths import ROOT,WORK
import json,glob,os,io,sys,pickle,numpy as np
from PIL import Image; from scipy import ndimage as ndi
from scene import *; from house import MAT,METAL
O=ROOT+'game/data/'; A=S+'cc0/files/'; os.makedirs(O,exist_ok=True); fast='fast' in sys.argv; sfx='_f' if fast else ''
RNG=4.; enc=lambda v:np.sqrt(np.clip(v/RNG,0,1))
bk={p:np.load(S+f'bake_{p}{sfx}.npz') for p in('lampD','lampI','other','ao')}; grp={z:i for i,g in enumerate(GROUPS) for z in g}; ZI={z:Z[z] for z in Z}
class Bin:
    def __init__(s): s.b=bytearray()
    def add(s,a): 
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); s.b+=a.tobytes(); return o
def q16(a): lo=a.min(0);hi=a.max(0);r=np.maximum(hi-lo,1e-6); return np.round((a-lo)/r*65535).astype('<u2'),lo.round(5).tolist(),r.round(6).tolist()
def q8n(n): return np.c_[np.round(np.clip(n,-1,1)*127).astype('i1'),np.zeros(len(n),'i1')]
def mesh(B,p,n,u,i,**k):
    P,pl,pr=q16(p);U,ul,ur=q16(u); P=np.c_[P,np.zeros(len(P),'<u2')]; d=dict(nv=len(p),ni=int(i.size),p=B.add(P),pl=pl,pr=pr,n=B.add(q8n(n)),u=B.add(U),ul=ul,ur=ur,i=B.add(i.astype('<u4' if len(p)>65535 else '<u2')))
    for a,v in k.items(): d[a]=B.add(v)
    return d
def sheets():
    # real picture sheets of 2048 px: big squares first, placed along a Z curve so that they never overlap
    import glob as G_; os.makedirs(O+'tex',exist_ok=True); [os.remove(f) for f in G_.glob(O+'tex/*')]; names=[]; total=0
    for k,L in SH.items():
        L=sorted(L,key=lambda q:-q[1][4]); pos=0; cur=None
        for im,e in L:
            u=e[4]//256
            if cur is None or pos+u*u>64: cur=[Image.new('RGBA' if k=='a' else 'RGB',(2048,2048)),f"tex/{k}{sum(n[4]==k for n in names)}.{'jpg' if k=='n' else 'webp'}",[]]; names.append(cur[1]); ALL.append((k,cur)); pos=0
            x=sum(((pos>>(2*b))&1)<<b for b in range(3)); y=sum(((pos>>(2*b+1))&1)<<b for b in range(3)); cur[0].paste(im,(x*256,y*256)); e[1]=names.index(cur[1]); e[2]=x*256; e[3]=y*256; pos+=u*u; cur[2].append(pos)
    for k,(im,n,ps) in ALL:
        h=2048 if ps[-1]>32 else 1024; im=im.crop((0,0,2048,h)); im.save(O+n,'JPEG',quality=90,subsampling=0) if k=='n' else im.save(O+n,'WEBP',quality=82,method=5,exact=True); total+=os.path.getsize(O+n)
    return names,total
ALL=[]
# ---- materials
mats={}; tix={}; SH={}
def img(path,px,kind):
    key=(path,px)
    if key in tix: return tix[key]
    im=Image.open(path); im=im.convert('RGBA' if kind=='alpha' else 'RGB')
    if im.size!=(px,px): im=im.resize((px,px),Image.LANCZOS)
    k_='a' if kind=='alpha' else 'n' if kind=='n' else 'c'; tix[key]=[len(tix),None,0,0,px]; SH.setdefault(k_,[]).append((im,tix[key])); return tix[key]
BIG={'GothicCabinet_01','GothicBed_01','covered_car','vintage_cabinet_01','Sofa_01','ArmChair_01','wooden_bookshelf_worn','dining_table','GothicCommode_01','vintage_grandfather_clock_01','ClassicConsole_01','electric_stove','painted_wooden_cabinet_02'}
def material(key):
    if key in mats: return
    if key[0]=='@':
        t,rep,tint,rf=MAT[key[1:]]; f=lambda s:glob.glob(A+f'{t}/**/*{s}*1k.*',recursive=True); d=f('_diff')or f('_col'); n=f('_nor_gl'); r=f('_arm'); shell=key[1:] in {p[1] for p in H['pan']}|{'door'}
        mats[key]=dict(d=img(d[0],1024 if shell else 512,'d'),n=img(n[0],1024 if shell else 512,'n') if n else None,r=img(r[0],512 if shell else 256,'d') if r else None,tint=tint,rf=rf,metal=METAL.get(key[1:],None)); 
        if not r or not n: print('partial',key,bool(n),bool(r))
        return
    mod,mn=key.split('|'); gf=glob.glob(A+mod+'/1k/*.gltf')[0]; g=json.load(open(gf)); base=mn.split('.')[0]; m=next((x for x in g['materials'] if x['name']==mn),None) or next(x for x in g['materials'] if x['name']==base); pb=m.get('pbrMetallicRoughness',{}); px=1024 if mod in BIG else 512
    fn=lambda t:os.path.join(os.path.dirname(gf),g['images'][g['textures'][t['index']].get('source',g['textures'][t['index']].get('extensions',{}).get('EXT_texture_webp',{}).get('source',0))]['uri']) if t else None
    d=fn(pb.get('baseColorTexture'));n=fn(m.get('normalTexture'));r=fn(pb.get('metallicRoughnessTexture')); low=mn.lower(); pic={'fancy_picture_frame_02_canvas':'paint_a.png','hanging_picture_frame_03_artwork':'paint_c.png','pot_enamel_01':'pot_clean.png'}.get(mn); px=1024 if pic and pic[:2]=='pa' else px; d=S+pic if pic else d; q=dict(d=img(d,px,'d') if d else None,n=img(n,512,'n') if n else None,r=img(r,256,'d') if r else None,tint=pb.get('baseColorFactor',[1,1,1])[:3] if not d else [1,1,1],rf=1,metal=None)
    fixm=('Chandelier','caged','hanging_ind','Lantern_01')
    if 'flame' in low: q['k']='flame'
    elif mod.startswith(fixm) and any(w in low for w in('bulb','lamps','glass')): q['k']='bulb'
    elif 'glass' in low: q['k']='glass'
    mats[key]=q
if __name__=='__main__':
    B=Bin(); W=dict(stat=[],pan=[],dyn={},cast={},prop={})
    # vertex lit parts, merged by zone+material+tint
    off={0:0,1:0}; groups={}
    def light(arrD,arrI,arrO,arrA,z):
        g=grp[z]; return np.round(np.c_[enc(arrD[:,g]),enc(arrI[:,g]),enc(arrO[:,0]),np.zeros(len(arrD)),enc(arrO[:,1]),enc(arrO[:,2]),np.clip(arrA[:,0],0,1),np.zeros(len(arrD))]*255).astype('u1')
    # corners buried in a wall got no light at all: borrow it from the visible surfaces around
    from scipy.spatial import cKDTree
    import light as LT; E_=LT.light(); assert not any(np.isnan(e[p]).any() for e in E_ for p in LT.PASS),'light missing: run bake_new.py'
    sp=[k for k,a in enumerate(parts) if not a.get('fix')]; c=np.cumsum([0]+[len(parts[k]['p']) for k in sp]); SL={k:slice(c[q],c[q+1]) for q,k in enumerate(sp)}; AP=np.concatenate([parts[k]['p'] for k in sp]); AN=np.concatenate([parts[k]['n'] for k in sp]); AZ=np.concatenate([np.full(len(parts[k]['p']),Z[parts[k]['z']]) for k in sp]); HV=np.concatenate([np.full(len(parts[k]['p']),parts[k]['prop']<0 or 'canvas' in parts[k]['m'] or 'artwork' in parts[k]['m'] or 'mv' in parts[k] or 'body' in parts[k]) for k in sp]); bk={p:dict(v.items()) for p,v in bk.items()}
    for p in bk:
        bk[p]['solid']=np.concatenate([E_[k][p] for k in sp])
        for z in Z:
            if os.path.exists(S+f'room_{p}_{z}.npy'): bk[p][z]=np.load(S+f'room_{p}_{z}.npy')
    ao=bk['ao']['solid'][:,0]; lit=bk['lampD']['solid'].sum(1)+bk['lampI']['solid'].sum(1); bad=HV&((ao<.12)|(lit<2e-4))
    for z in range(7):
        gd=np.where((AZ==z)&~bad&(ao>.2))[0]; bd=np.where((AZ==z)&bad)[0]
        if not len(bd): continue
        dd,ii=cKDTree(AP[gd]).query(AP[bd],k=24); ii=gd[ii]; w=(.15+np.clip((AN[ii]*AN[bd][:,None]).sum(2),0,1))/(dd+.04)**1.5; w/=w.sum(1,keepdims=True)
        for p_ in bk: bk[p_]['solid'][bd]=np.maximum(bk[p_]['solid'][bd],(bk[p_]['solid'][ii]*w[...,None]).sum(1)*(.85 if p_!='ao' else .9))
    def borrow(P,N_,z):
        gd=np.where((AZ==z)&~bad&(ao>.2))[0]; dd,ii=cKDTree(AP[gd]).query(P,k=24); ii=gd[ii]; w=(.15+np.clip((AN[ii]*N_[:,None]).sum(2),0,1))/(dd+.04)**1.5; w/=w.sum(1,keepdims=True); return [(bk[p_]['solid'][ii]*w[...,None]).sum(1)*.85 for p_ in('lampD','lampI','other','ao')]
    print('relit corners',int(bad.sum()),'of',int(HV.sum()))
    for k,a in enumerate(parts): groups.setdefault((a['z'],a['m'],tuple(a['t']),a.get('mv')),[]).append((a,light(*[E_[k][p] if a.get('fix') else bk[p]['solid'][SL[k]] for p in('lampD','lampI','other','ao')],a['z'])))
    # thickness of the floor around the stairwell
    x0,x1,z0,z1=HOLE1[:4]; y0,y1=2.735,3.012; e=.003; P=[];N_=[];U=[];I=[]
    for A_,B_,nn in(((x0+e,z0),(x0+e,z1),(1,0)),((x1-e,z0),(x1-e,z1),(-1,0)),((x0,z0+e),(x1,z0+e),(0,1)),((x0,z1-e),(x1,z1-e),(0,-1))):
        ln=np.hypot(B_[0]-A_[0],B_[1]-A_[1]); k=max(2,int(ln/.3)); c=len(P)
        for j in range(k+1):
            f=j/k; x,zz=A_[0]+(B_[0]-A_[0])*f,A_[1]+(B_[1]-A_[1])*f
            for y in(y0,y1): P.append((x,y,zz)); N_.append((nn[0],0,nn[1])); U.append((y*1.0,ln*f))
        for j in range(k):
            a,b,c_,d_=c+2*j,c+2*j+1,c+2*j+2,c+2*j+3; q=np.array(P); nr=np.cross(q[b]-q[a],q[c_]-q[a]); I+=[(a,b,c_),(b,d_,c_)] if nr@np.array((nn[0],0,nn[1]))>0 else [(a,c_,b),(b,c_,d_)]
    pt=dict(z='H',m='@trim',p=np.array(P,np.float32),n=np.array(N_,np.float32),u=np.array(U,np.float32),i=np.array(I),prop=-1,t=(1,1,1)); ky=next(k for k in groups if k[0]=='H' and k[1]=='@trim' and k[3] is None); groups[ky].append((pt,light(*borrow(pt['p'],pt['n'],Z['H']),'H')))
    for (z,m,t,mv),L in groups.items():
        material(m); c=0;I=[]
        for a,_ in L: I.append(a['i']+c);c+=len(a['p'])
        l=np.concatenate([x[1] for x in L]); W['stat'].append(dict(z=Z[z],m=m,t=t,**({} if mv is None else {'mv':mv}),**mesh(B,*[np.concatenate([x[0][k] for x in L]) for k in 'pnu'],np.concatenate(I),l=l)))
    for (z,m),(p,n,u,l,i) in H['pan'].items(): material('@'+m); W['pan'].append(dict(z=Z[z],m='@'+m,t=(1,1,1),**mesh(B,p,n,u,i,lm=np.round(np.clip(l,0,1)*65535).astype('<u2'))))
    # lightmaps
    os.makedirs(O+'lm',exist_ok=True); lmb=0; W['lm']=[]; W['avg']=[]
    for z in Z:
        g=grp[z]; lmuv=np.zeros(bk['ao'][z].shape[:2],bool); msk=bk['ao'][z][...,0]>0; msk|=bk['lampD'][z].sum(2)>0; msk|=bk['lampI'][z].sum(2)>0; msk=ndi.binary_opening(ndi.binary_closing(msk,iterations=2),iterations=1); ix=ndi.distance_transform_edt(~msk,return_distances=False,return_indices=True)
        def flt(a,med,sg):
            a=a[ix[0],ix[1]]; a=ndi.median_filter(a,med) if med>1 else a; return ndi.gaussian_filter(a,sg) if sg else a
        ch=[enc(flt(bk['lampD'][z][...,g],1,.6)),enc(flt(bk['lampI'][z][...,g],3,1.5)),enc(flt(bk['other'][z][...,0],3,1.2)),enc(flt(bk['other'][z][...,1],3,.8)),enc(flt(bk['other'][z][...,2],3,1.6)),np.clip(flt(bk['ao'][z][...,0],1,.9),0,1)]
        e=[]
        for q in(0,3): n=f'lm/{z}{q//3}.webp'; Image.fromarray(np.round(np.dstack(ch[q:q+3])*255).astype('u1')).save(O+n,'WEBP',lossless=True,quality=70,method=4); lmb+=os.path.getsize(O+n); e.append(n)
        W['lm'].append(e); mm=lambda a:float(a[msk].mean()); W['avg'].append([mm(bk['lampD'][z][...,g]),mm(bk['lampI'][z][...,g]),mm(bk['other'][z][...,0]),mm(bk['other'][z][...,1]),mm(bk['other'][z][...,2])])
    print('zone averages',[[round(x,3) for x in a] for a in W['avg']])
    # shadow casters
    cz={z:[[],[],0] for z in Z}
    def addc(z,p,i): c=cz[z];c[0].append(p);c[1].append(i+c[2]);c[2]+=len(p)
    for (z,m),(p,n,u,l,i) in H['pan'].items(): addc(z,p,i)
    for (z,m),(p,n,u,l,i) in H['vert'].items():
        if m in('wains','plA','wpH') or (m in('stair','plank','stone','brick') and z in 'HAKSL') or m=='velvet': addc(z,p,i)
    for z,p,i in low: addc(z,p,i)
    for z,(p,i,_) in cz.items(): p=np.concatenate(p);i=np.concatenate(i); P_,pl,pr=q16(p); W['cast'][Z[z]]=dict(nv=len(p),ni=int(i.size),p=B.add(np.c_[P_,np.zeros(len(P_),'<u2')]),pl=pl,pr=pr,i=B.add(i.astype('<u4' if len(p)>65535 else '<u2')))
    # movable things
    for n,d in H['dyn'].items():
        W['dyn'][n]=[]
        for m,(p,nn,u,l,i) in d.items(): material('@'+m); W['dyn'][n].append(dict(m='@'+m,**mesh(B,p,nn,u,i)))
    for n in('Lantern_01','crowbar_01','bolt_cutters_01','metal_jerrycan','bolt_action_rifle_7_62','vintage_flashlight','ceramic_vase_01','antique_ceramic_vase_01','Rockingchair_01' if os.path.exists(S+'props/Rockingchair_01.npz') else 'painted_wooden_chair_01'):
        d=np.load(S+f'props/{n}.npz'); L=[]
        for q,mn in enumerate(d['mats']):
            t=d['i'][d['m']==q]
            if len(t)==0: continue
            material(f'{n}|{mn}'); us,inv=np.unique(t,return_inverse=True); L.append(dict(m=f'{n}|{mn}',**mesh(B,d['p'][us],d['n'][us],d['u'][us],inv.reshape(-1,3))))
        W['dyn'][n]=L
    # glass of the television, taken from the model itself so that it fits exactly
    d=np.load(S+'props/Television_01.npz'); a=next(a for a in LP if a[0]=='Television_01'); c=d['p'][d['i']].mean(1); nn=np.cross(d['p'][d['i'][:,1]]-d['p'][d['i'][:,0]],d['p'][d['i'][:,2]]-d['p'][d['i'][:,0]]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    t=d['i'][(nn[:,2]>.9)&(c[:,2]>.166)&(c[:,2]<.1935)&(c[:,0]>-.257)&(c[:,0]<.126)&(c[:,1]>.114)&(c[:,1]<.404)]; us,inv=np.unique(t,return_inverse=True); q=d['p'][us]; uv=np.c_[(q[:,0]+.257)/.383,(q[:,1]-.114)/.29]; p_,n_=xf(q+d['n'][us]*.0015,d['n'][us],a[5],a[6],(a[2],a[3],a[4]),a[8]); W['dyn']['tvscreen']=[dict(m=next(k for k in mats if k.startswith('Television_01|')),**mesh(B,p_,n_,uv,inv.reshape(-1,3)))]; print('tv glass',len(t),p_.min(0).round(3),p_.max(0).round(3))
    # the grandmother
    g=pickle.load(open(S+'granny.pkl','rb')); bones=g['bones']; bn=[b['n'] for b in bones]; f=lambda p:(p-[0,g['ground'],0])*.1; G=dict(bones=[dict(n=b['n'],p=(int(b['p']) if isinstance(b['p'],(int,np.integer)) else bn.index(b['p']) if b['p'] in bn else -1),h=f(b['h']).round(5).tolist(),t=f(b['t']).round(5).tolist()) for b in bones],subs=[])
    pel=bn.index('pelvis')
    for s in g['subs']:
        w=s['w'].copy();j=s['j'].copy()
        if s['name']=='skirt': w*=.62; k=w.argmin(1); r=np.arange(len(w)); w[r,k]=0; j[r,k]=pel; w[r,k]=1-w.sum(1)
        w8=np.round(w*255).astype(int); w8[np.arange(len(w)),w8.argmax(1)]+=255-w8.sum(1); px={'head':1024,'body':1024,'sweater':1024,'skirt':1024,'hair':1024}.get(s['name'],256); al=s['name'] in('hair','lashes'); mats['g_'+s['name']]=dict(d=img(S+f"tx_{s['name']}.png",px,'alpha' if al else 'd'),n=img(S+f"tx_{s['name']}_n.png",1024,'n') if s['name'] in('head','sweater') else None,r=None,tint=[1,1,1],rf=1,metal=None)
        k={}
        if np.abs(s['d1']).max()>1e-4: k['d1']=(s['d1']*.1).astype('<f4'); k['d2']=(s['d2']*.1).astype('<f4')
        G['subs'].append(dict(name=s['name'],m='g_'+s['name'],**mesh(B,f(s['pos']),s['nor'],s['uv']*[1,-1]+[0,1],s['idx'],j=j.astype('u1'),w=w8.astype('u1'),**k)))
    W['granny']=G; W['mats']=mats; W['rng']=RNG
    import layout as Lx
    W['plan']=dict(rect={Z[z]:r for z,r in RECT.items()},names=ZN,doors=[[d[0],d[1],d[2],d[3],d[4],Z[d[5]],Z[d[6]],d[7],d[8]] for d in DOORS],windows=[[Z[w[0]],*w[1:]] for w in WINDOWS],lamps={Z[z]:v for z,v in LAMPS.items()},sec={Z[z]:v for z,v in SEC.items()},spots=[[s[0],Z[s[1]],*s[2:]] for s in SPOTS],hides=[[h[0],Z[h[1]],*h[2:]] for h in HIDES],patrol=[[Z[p[0]],*p[1:]] for p in PATROL],spawns=[[Z[p[0]],*p[1:]] for p in SPAWNS],creaks=CREAKS,chute=CHUTE,front=FRONT,gdoor=GDOOR,stairs=STAIRS,hole=HOLE1,mv=[dict(z=Z[q['z']],kind=q['kind'],amt=round(float(q['amt']),3),name=q['name'],rot=q['rot'],room=np.round(q['room'],2).tolist(),**{k:np.round(q[k],4).tolist() for k in('piv','spot','front')}) for q in mvs],T=Lx.T,SX=SX,DW=DW,DH=DH,WW=WW,WH=WH,WS=WS,cols=[[Z[c[0]],*[round(float(x),3) for x in c[1:7]],LP[c[7]][0]] for c in cols])
    open(O+'world.bin','wb').write(B.b); W['sheets'],tb=sheets(); W['bytes']=len(B.b)+tb+lmb; json.dump(W,open(O+'world.json','w'),separators=(',',':'))
    ix={};SN=Bin()
    for p in sorted(glob.glob(ROOT+'game/snd/*.mp3')): d=np.frombuffer(open(p,'rb').read(),'u1'); ix[os.path.basename(p)[:-4]]=[SN.add(d),len(d)]
    open(O+'sound.mp3','wb').write(SN.b); json.dump(ix,open(O+'sound.json','w'),separators=(',',':'))
    print({f:round(os.path.getsize(O+f)/1e6,1) for f in os.listdir(O)},'materials',len(mats),'draws',len(W['stat'])+len(W['pan']))
