"""bake_new.py <pass> [rooms]: light of the new or changed pieces only, and of the walls of the rooms given. lampD | lampI | other | ao
Each drawer and door is calculated closed for its front, and open for its inside."""
import bpy,sys,time,numpy as np,pickle
from light import *
ps=sys.argv[1]; fast=False; ROOMS=sys.argv[2] if len(sys.argv)>2 else ''; t0=time.time(); N=1024 if not fast else 256
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles
B=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)
def mat(n,g,img=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(g,g,g,1); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],o.inputs[0])
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.nodes.active=t; t.select=True
    return m
def mesh(name,P,N_,I,uv=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',B(P).astype(np.float32).ravel()); me.loops.add(len(I)*3); me.loops.foreach_set('vertex_index',I.ravel().astype(np.int32)); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start',np.arange(len(I),dtype=np.int32)*3)
    try: me.polygons.foreach_set('loop_total',np.full(len(I),3,np.int32))
    except Exception: pass
    if uv is not None: l=me.uv_layers.new(name='lm'); l.data.foreach_set('uv',np.c_[uv[:,0],1-uv[:,1]][I.ravel()].astype(np.float32).ravel())
    me.update(calc_edges=True); me.shade_smooth(); me.normals_split_custom_set_from_vertices(B(N_).tolist()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def joinp(L):
    c=0;P_=[];N_=[];I=[]
    for a in L: P_.append(a['p']);N_.append(a['n']);I.append(a['i']+c);c+=len(a['p'])
    return np.concatenate(P_),np.concatenate(N_),np.concatenate(I)
E=light(); miss=[np.isnan(e[ps][:,0]) for e in E]; RES=[np.zeros((4,len(a['p']),3),np.float32) for a in parts]; VM=mat('v',.42)
def scene(r):
    "r = 0: everything closed; 1 to 3: a third of the drawers and doors open"
    for o in [o for o in sc.objects if o.name.startswith('v_')]: bpy.data.objects.remove(o)
    T_=[];O_=[];F_=[]; c=0; idx=[]
    for k,a in enumerate(parts):
        q=a.get('mv'); p,n=a['p'],a['n']
        if q is not None and r and q%3==r-1: p,n=pose(p,n,mvs[q],1)
        want=miss[k]&(True if r==0 else ('body' in a or (q is not None and q%3==r-1))); b=dict(p=p,n=n,i=a['i'])
        if want.any():
            t=want[a['i']].any(1); us,inv=np.unique(a['i'][t],return_inverse=True); T_.append(dict(p=p[us],n=n[us],i=inv.reshape(-1,3))); idx.append((k,us,c,c+len(us),a.get('fix',0))); c+=len(us)
            if (~t).any(): (F_ if a.get('fix') else O_).append(dict(p=p,n=n,i=a['i'][~t]))
        else: (F_ if a.get('fix') else O_).append(b)
    for nme,L in(('v_rest',O_),('v_fix',F_)):
        if L: o=mesh(nme,*joinp(L)); o.data.materials.append(VM); 
        if nme=='v_fix' and L: o.visible_shadow=False; o.visible_diffuse=False
    if not T_: return None,idx
    o=mesh('v_new',*joinp(T_)); o.data.materials.append(VM); ca=o.data.color_attributes.new('bk','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=ca; o.data.attributes.active_color=ca; return o,idx
po=[]
for z in RECT:
    L=[v for (zz,m),v in H['pan'].items() if zz==z]; c=0;P_=[];N_=[];U=[];I=[]
    for p,n,u,l,i in L: P_.append(p);N_.append(n);U.append(l);I.append(i+c);c+=len(p)
    img=bpy.data.images.new('lm'+z,N,N,float_buffer=True,alpha=False); img.colorspace_settings.name='Non-Color'; o=mesh('pan'+z,np.concatenate(P_),np.concatenate(N_),np.concatenate(I),np.concatenate(U)); o.data.materials.append(mat('p'+z,.5,img)); po.append((z,o,img))
def lamp(p,c,power=1.,r=.06):
    l=bpy.data.lights.new('l','POINT'); l.energy=power*4*np.pi*np.pi; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); o.location=(p[0],-p[2],p[1]); sc.collection.objects.link(o)
if ps.startswith('lamp'):
    for g,zs in enumerate(GROUPS):
        for z in zs: lamp(LAMPS[z],[1. if g==k else 0. for k in range(3)])
if ps=='other':
    for z,(x,y,zz,r) in SEC.items(): lamp((x,y,zz),(1,0,0),1.,r)
    import mathutils
    s=bpy.data.lights.new('s','SUN'); s.energy=np.pi; s.color=(0,1,0); s.angle=.05; o=bpy.data.objects.new('s',s); el=np.radians(33); d=np.array([.62,.0,.78]); d/=np.linalg.norm(d); v=mathutils.Vector((d[0]*np.cos(el),-d[2]*np.cos(el),np.sin(el))); o.rotation_euler=v.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1; sc.world=w; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=64
if ps=='ao': w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.55
cy.samples={'lampD':48,'lampI':160,'other':112,'ao':96}[ps]//(8 if fast else 1); cy.max_bounces=5; cy.diffuse_bounces=5; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=3
bk=sc.render.bake; bk.use_pass_color=False; bk.use_pass_direct=ps!='lampI'; bk.use_pass_indirect=ps!='lampD'; bk.margin=0; T_='AO' if ps=='ao' else 'DIFFUSE'
def run(obs,tg):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]; bk.target=tg; bpy.ops.object.bake(type=T_,use_clear=True,margin=0)
for r in range(4):
    o,idx=scene(r)
    if o is None: continue
    run([o],'VERTEX_COLORS'); q=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['bk'].data.foreach_get('color',q); q=q.reshape(-1,4)[:,:3]; print(ps,'round',r,len(q),'points',round(time.time()-t0),'s',flush=True)
    for k,us,a_,b_,fx in idx: RES[k][r][us]=q[a_:b_]
    if r==0:
        for z,ob,img in po:
            if z in ROOMS: run([ob],'IMAGE_TEXTURES'); w=np.empty(N*N*4,np.float32); img.pixels.foreach_get(w); np.save(S+f'room_{ps}_{z}.npy',w.reshape(N,N,4)[::-1,:,:3]); print(ps,'room',z,round(time.time()-t0),'s',flush=True)
F=S+f'light_{ps}.npz'; out=dict(np.load(F)) if os.path.exists(F) else {}
for k,a in enumerate(parts):
    if not miss[k].any(): continue
    v=E[k][ps].copy(); q=a.get('mv'); res=RES[k]
    if q is not None: front=R('y',mvs[q]['rot'])@np.array([0,0,1.]); w=res[1+q%3].copy(); f=a['n']@front>.3; w[f]=res[0][f]
    elif 'body' in a: w=res.max(0)
    else: w=res[0]
    v[miss[k]]=w[miss[k]]; out[key(a)]=v.astype('f2')
np.savez(F,**out); print('done',ps,round(time.time()-t0),'s',flush=True)
