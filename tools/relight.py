"""Calculates again the light of one room of the finished house, without the work/ folder (needs: pip install bpy scipy). Same rules as bake.py: lamps, second light, moon and sky through the windows, corners.
bake(z, pan, parts) -> light pictures of the walls and light of each part, ready for world.json. See patch.py for its use."""
import numpy as np,time
from layout import *; from geo import R
RNG=4.; enc=lambda v:np.sqrt(np.clip(v/RNG,0,1)); dec=lambda b:(np.asarray(b,float)/255)**2*RNG; B=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); PASS=('lampD','lampI','other','ao')
def doors(z):
    "what closes the openings of a room"
    o=[]
    for d in DOORS:
        if z not in d[5:7]: continue
        a0,a1,c,y0,y1=d[3]-DW/2-.02,d[3]+DW/2+.02,d[2],d[4]-.02,d[4]+DH+.02; q=[(c,y0,a0),(c,y0,a1),(c,y1,a1),(c,y1,a0)] if d[1]=='x' else [(a0,y0,c),(a1,y0,c),(a1,y1,c),(a0,y1,c)]; o.append(np.array(q,float))
    if z=='A': g=GDOOR; o.append(np.array([(g['x']+s*(g['w']/2+.05),YB+y,g['z']) for s,y in((-1,-.05),(1,-.05),(1,g['h']+.05),(-1,g['h']+.05))],float))
    if z=='H': g=FRONT; o.append(np.array([(g['x']+s*(g['w']/2+.05),y,g['z']) for s,y in((-1,-.05),(1,-.05),(1,2.6),(-1,2.6))],float))
    return o
def pose(p,n,q,t):
    if q['kind']=='slide': return p+R('y',q['rot'])@np.array([0,0,q['amt']*t]),n
    a=np.radians(q['amt']*t); k=np.array([0,1.,0]) if q['kind']=='turn' else R('y',q['rot'])@np.array([1.,0,0]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); M=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; return (p-q['piv'])@M.T+q['piv'],n@M.T
def raw(z,pan,parts,mvs={},q=1.,only=None):
    """pan: (p,n,lm,i) of the walls; parts: dicts p,n,i, and mv (drawer), body (furniture with drawers), fix (stops no light). only: numbers of the parts whose light is wanted (None: all). q: quality"""
    import bpy,mathutils
    N=LMN.get(z,1024); want=set(range(len(parts)) if only is None else only); M={}; V=[{} for _ in parts]; t0=time.time()
    for ps in PASS:
        bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; sc.render.threads_mode='AUTO'
        def mat(n,g,img=None):
            m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(g,g,g,1); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],o.inputs[0])
            if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.nodes.active=t; t.select=True
            return m
        def mesh(name,P,N_,I,uv=None):
            I=np.asarray(I); a=P[I]; ok=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1e-9; I=I[ok]   # flattened triangles would crash the light calculation
            me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',B(P).astype(np.float32).ravel()); me.loops.add(len(I)*3); me.loops.foreach_set('vertex_index',I.ravel().astype(np.int32)); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start',np.arange(len(I),dtype=np.int32)*3)
            if uv is not None: l=me.uv_layers.new(name='lm'); l.data.foreach_set('uv',np.c_[uv[:,0],1-uv[:,1]][I.ravel()].astype(np.float32).ravel())
            me.update(calc_edges=True); me.shade_smooth(); me.normals_split_custom_set_from_vertices(B(N_).tolist()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
        def join(L):
            c=0;P_=[];N_=[];I=[]
            for p,n,i in L: P_.append(p);N_.append(n);I.append(np.asarray(i)+c);c+=len(p)
            return np.concatenate(P_),np.concatenate(N_),np.concatenate(I)
        img=bpy.data.images.new('lm',N,N,float_buffer=True,alpha=False); img.colorspace_settings.name='Non-Color'; P_,N_,I_=join([(a[0],a[1],a[3]) for a in pan]); po=mesh('pan',P_,N_,I_,np.concatenate([a[2] for a in pan])); po.data.materials.append(mat('p',.5,img)); VM=mat('v',.42)
        for k,c in enumerate(doors(z)): g=np.cross(c[1]-c[0],c[2]-c[0]); o=mesh(f'door{k}',c,np.tile(g/np.linalg.norm(g),(4,1)),[(0,1,2),(0,2,3)]); o.data.materials.append(VM)
        def lamp(p,r): l=bpy.data.lights.new('l','POINT'); l.energy=4*np.pi*np.pi; l.color=(1,0,0) if ps=='other' else (1,1,1); l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=(p[0],-p[2],p[1]); sc.collection.objects.link(o)
        if ps[:4]=='lamp': lamp(LAMPS[z],.06)
        if ps=='other':
            lamp(SEC[z][:3],SEC[z][3]); [lamp(s[1:4],s[4]) for s in SEC2 if s[0]==z]
            s=bpy.data.lights.new('s','SUN'); s.energy=np.pi; s.color=(0,1,0); s.angle=.05; o=bpy.data.objects.new('s',s); el=np.radians(33); d=np.array([.62,.0,.78]); d/=np.linalg.norm(d); o.rotation_euler=mathutils.Vector((d[0]*np.cos(el),-d[2]*np.cos(el),np.sin(el))).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
            w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1; sc.world=w; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=64
        if ps=='ao': w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.55
        cy.samples=max(4,int({'lampD':48,'lampI':160,'other':112,'ao':96}[ps]*q)); cy.max_bounces=5; cy.diffuse_bounces=5; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=3
        bk=sc.render.bake; bk.use_pass_color=False; bk.use_pass_direct=ps!='lampI'; bk.use_pass_indirect=ps!='lampD'; bk.margin=0
        def run(o,tg): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bk.target=tg; bpy.ops.object.bake(type='AO' if ps=='ao' else 'DIFFUSE',use_clear=True,margin=0)
        R_=[np.zeros((4,len(a['p']),3)) for a in parts]
        for r in range(4):
            new=[];rest=[];fix=[]; c=0; ix=[]
            for k,a in enumerate(parts):
                m=a.get('mv'); g=(a['p'],a['n'],a['i']); op=m is not None and r and m%3==r-1
                if op: g=(*pose(a['p'],a['n'],mvs[m],1),a['i'])
                if k in want and not a.get('fix') and (r==0 or op or 'body' in a): new.append(g); ix.append((k,c)); c+=len(a['p'])
                else: (fix if a.get('fix') else rest).append(g)
            if not new: continue
            obs=[]
            for n,L in(('new',new),('rest',rest),('fix',fix)):
                if L: o=mesh(n,*join(L)); o.data.materials.append(VM); obs.append(o); o.visible_shadow=o.visible_diffuse=n!='fix'
            o=obs[0]; ca=o.data.color_attributes.new('bk','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=ca; o.data.attributes.active_color=ca; run(o,'VERTEX_COLORS'); v=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['bk'].data.foreach_get('color',v); v=v.reshape(-1,4)[:,:3]
            for k,c in ix: R_[k][r]=v[c:c+len(parts[k]['p'])]
            if r==0: run(po,'IMAGE_TEXTURES'); w=np.empty(N*N*4,np.float32); img.pixels.foreach_get(w); M[ps]=w.reshape(N,N,4)[::-1,:,:3].copy()
            [bpy.data.objects.remove(o) for o in obs]
        for k in want:
            a=parts[k]; m=a.get('mv'); w=R_[k][0]
            if m is not None: front=R('y',mvs[m]['rot'])@np.array([0,0,1.]); w=R_[k][1+m%3].copy(); f=a['n']@front>.3; w[f]=R_[k][0][f]
            elif 'body' in a: w=R_[k].max(0)
            V[k][ps]=w
        print('  light',z,ps,round(time.time()-t0),'s',flush=True)
    return M,V
def maps(M):
    "the six channels of the light pictures, and the averages of the room"
    from scipy import ndimage as ndi
    msk=(M['ao'][...,0]>0)|(M['lampD'].sum(2)>0)|(M['lampI'].sum(2)>0); msk=ndi.binary_opening(ndi.binary_closing(msk,iterations=2),iterations=1); ix=ndi.distance_transform_edt(~msk,return_distances=False,return_indices=True)
    def flt(a,med,sg): a=a[ix[0],ix[1]]; a=ndi.median_filter(a,med) if med>1 else a; return ndi.gaussian_filter(a,sg) if sg else a
    ch=[enc(flt(M['lampD'][...,0],1,.6)),enc(flt(M['lampI'][...,0],3,1.5)),enc(flt(M['other'][...,0],3,1.2)),enc(flt(M['other'][...,1],3,.8)),enc(flt(M['other'][...,2],3,1.6)),np.clip(flt(M['ao'][...,0],1,.9),0,1)]; mm=lambda a:float(a[msk].mean())
    return np.round(np.dstack(ch)*255).astype('u1'),[mm(M['lampD'][...,0]),mm(M['lampI'][...,0]),*[mm(M['other'][...,k]) for k in range(3)]]
def points(V,parts):
    "light of the parts (8 numbers per point); corners buried in a wall borrow it from the visible surfaces around"
    from scipy.spatial import cKDTree
    K=[k for k in range(len(parts)) if V[k]]; P=np.concatenate([parts[k]['p'] for k in K]); N_=np.concatenate([parts[k]['n'] for k in K]); A={p:np.concatenate([V[k][p] for k in K]) for p in PASS}; ao=A['ao'][:,0]; h=np.concatenate([np.full(len(parts[k]['p']),bool(parts[k].get('shell') or 'mv' in parts[k] or 'body' in parts[k])) for k in K]); bad=h&((ao<.12)|(A['lampD'].sum(1)+A['lampI'].sum(1)<2e-4)); gd=np.where(~bad&(ao>.2))[0]; bd=np.where(bad)[0]
    if len(bd):
        dd,ii=cKDTree(P[gd]).query(P[bd],k=24); ii=gd[ii]; w=(.15+np.clip((N_[ii]*N_[bd][:,None]).sum(2),0,1))/(dd+.04)**1.5; w/=w.sum(1,keepdims=True)
        for p in PASS: A[p][bd]=np.maximum(A[p][bd],(A[p][ii]*w[...,None]).sum(1)*(.85 if p!='ao' else .9))
    l=np.round(np.c_[enc(A['lampD'][:,0]),enc(A['lampI'][:,0]),enc(A['other'][:,0]),np.zeros(len(P)),enc(A['other'][:,1]),enc(A['other'][:,2]),np.clip(ao,0,1),np.zeros(len(P))]*255).astype('u1'); out={}; c=0
    for k in K: n=len(parts[k]['p']); out[k]=l[c:c+n]; c+=n
    return out
def room(H,z):
    "walls and parts of a room, as they are in the finished house"
    zi=Z[z]; W=H.W; T_=lambda d:dict(p=H.pos(d),n=H.nor(d),i=H.idx(d),d=d); pan=[(H.pos(d),H.nor(d),H.lm(d),H.idx(d)) for d in W['pan'] if d['z']==zi]; mvm={d['m'] for d in W['stat'] if d['z']==zi and 'mv' in d}; L=[]
    for d in W['stat']:
        if d['z']!=zi: continue
        a=T_(d); k=W['mats'][d['m']].get('k')
        if 'mv' in d: a['mv']=d['mv']
        elif d['m'] in mvm: a['body']=1
        if d['m'][0]=='@' : a['shell']=1
        if k in('bulb','flame') or any(w in d['m'] for w in('Chandelier','caged_hanging','hanging_ind','chandelier')) or (d['m']=='@metal' and H.pos(d).shape[0]<80): a['fix']=1
        L.append(a)
    return pan,L,{k:dict(q,piv=np.array(q['piv'])) for k,q in enumerate(W['plan']['mv'])}
def where(pan,N):
    "point of the house shown by each dot of the light picture (nan: none)"
    out=np.full((N,N,3),np.nan)
    for p,n,l,i in pan:
        for a,b,c in i:
            q=l[[a,b,c]]*N; M=np.array([q[1]-q[0],q[2]-q[0]]).T
            if abs(np.linalg.det(M))<1e-9: continue
            x0,y0=np.floor(q.min(0)).astype(int).clip(0); x1,y1=np.ceil(q.max(0)).astype(int).clip(0,N)+1; Y,X=np.mgrid[y0:min(y1,N),x0:min(x1,N)]; w=np.linalg.solve(M,np.stack([X.ravel()+.5-q[0,0],Y.ravel()+.5-q[0,1]])); s=(w[0]>-.02)&(w[1]>-.02)&(w.sum(0)<1.02); out[Y.ravel()[s],X.ravel()[s]]=p[a]+w[0,s][:,None]*(p[b]-p[a])+w[1,s][:,None]*(p[c]-p[a])
    return out
def images(H,z,six=None):
    "reads, or writes, the two light pictures of a room"
    from PIL import Image
    f=[H.O+n for n in H.W['lm'][Z[z]]]
    if six is None: return np.dstack([np.asarray(Image.open(n).convert('RGB')) for n in f])
    for k,n in enumerate(f): Image.fromarray(six[...,3*k:3*k+3]).save(n,'WEBP',lossless=True,quality=70,method=4)
def mend(H,z,M,V,pan,parts,box,soft=.25):
    "puts the new light only inside a box of the room (x0,x1,y0,y1,z0,z1), with a soft border: the rest does not change"
    lo,hi=np.array(box[::2],float),np.array(box[1::2],float); K=lambda p:np.clip(1-np.linalg.norm(np.maximum(0,np.maximum(lo-p,p-hi)),axis=-1)/soft,0,1)
    o=images(H,z).astype(float); m,_=maps(M); k=np.nan_to_num(K(np.nan_to_num(where(pan,len(o)),nan=1e3))); from scipy import ndimage as ndi; k=np.maximum(k,ndi.grey_dilation(k,5))[...,None]; images(H,z,np.round(o*(1-k)+m*k).astype('u1'))
    for j,l in points(V,parts).items():
        d=parts[j]['d']; w=K(parts[j]['p'])[:,None]
        if w.any(): H.put(d,l=np.round(H.light(d)*(1-w)+l*w).astype('u1'))
