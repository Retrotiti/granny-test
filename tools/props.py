"""Simplifies each model for the phone. usage: props.py part nparts  -> scratch/props/<model>.npz"""
from paths import ROOT,WORK
import bpy,sys,glob,os,json,numpy as np
S=WORK+''; A=S+'cc0/files/'; os.makedirs(S+'props',exist_ok=True)
from layout import P
extra=['Chandelier_01','Chandelier_03','Chandelier_02','caged_hanging_light','hanging_industrial_lamp','Lantern_01','crowbar_01','bolt_cutters_01','metal_jerrycan','bolt_action_rifle_7_62','vintage_flashlight','ceramic_vase_01','painted_wooden_nightstand','Rockingchair_01']
names=sorted({p[0] for p in P}|set(extra)); k,n=int(sys.argv[1]),int(sys.argv[2])
if len(sys.argv)>3: names=[sys.argv[3]]
TGT={'covered_car':7000,'GothicBed_01':7000,'GothicCabinet_01':6000,'old_bed_frame':7000,'wheelchair_01':7000,'spinning_wheel_01':6000,'Chandelier_01':5000,'Chandelier_02':5000,'Chandelier_03':5500,'vintage_cabinet_01':6000,'treasure_chest':5000,'Lantern_01':4000,'Rockingchair_01':5000,'electric_stove':4000,'tea_set_01':4500,'wooden_bookshelf_worn':4500,'steel_frame_shelves_03':4000,'bolt_action_rifle_7_62':4000,'GothicCommode_01':3900,'ArmChair_01':4500,'Sofa_01':4100,
'mantel_clock_01':1500,'brass_vase_01':900,'alarm_clock_01':1200,'hanging_picture_frame_03':700,'fancy_picture_frame_02':2200,'ornate_mirror_01':2000,'brass_candleholders':3500,'marble_bust_01':3000,'crowbar_01':900,'brass_pan_01':700,'brass_pot_01':900,'pot_enamel_01':900,'vintage_electric_kettle':1800,'antique_ceramic_vase_01':1200,'ceramic_vase_01':1200,'wooden_broom':1200,'vintage_flashlight':1500}
ONLY={p[0]:p[8]['only'] for p in P if 'only' in p[8]}; CLOSE={p[0] for p in P if p[8].get('closed')}|{'vintage_cabinet_01'}
def tris(o,ratio,ang=42):
    m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; m.use_collapse_triangulate=True
    d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); d.calc_loop_triangles()
    nl=len(d.loops); V=np.empty(len(d.vertices)*3,np.float32); d.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.empty(nl,np.int32); d.loops.foreach_get('vertex_index',li)
    uv=np.zeros(nl*2,np.float32); d.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); nn=np.empty(nl*3,np.float32); 
    lt=np.empty(len(d.loop_triangles)*3,np.int32); d.loop_triangles.foreach_get('loops',lt); mi=np.empty(len(d.loop_triangles),np.int32); d.loop_triangles.foreach_get('material_index',mi)
    o.modifiers.clear(); T=lt.reshape(-1,3); P3=V[li]; 
    # smooth normals limited by angle
    fn=np.cross(P3[T[:,1]]-P3[T[:,0]],P3[T[:,2]]-P3[T[:,0]]); ar=np.linalg.norm(fn,axis=1,keepdims=True); fu=fn/np.maximum(ar,1e-12); key=li[T]; N=np.zeros((len(T),3,3)); by={}
    for f in range(len(T)):
        for c in range(3): by.setdefault(key[f,c],[]).append(f)
    cs=np.cos(np.radians(ang))
    for v,fs in by.items():
        fs=np.array(fs); D=fu[fs]@fu[fs].T; W=(D>cs)*ar[fs].T; s=W@fu[fs]; s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-12)
        for q,f in enumerate(fs): N[f][key[f]==v]=s[q]
    rec=np.c_[P3[T.ravel()],N.reshape(-1,3),uv[T.ravel()]]; M=np.repeat(mi,3); q=np.round(np.c_[rec*[2e4]*1,M*1.],0); _,first,inv=np.unique(q,axis=0,return_index=True,return_inverse=True)
    R=rec[first]; game=np.stack([R[:,0],R[:,2],-R[:,1]],1); gn=np.stack([R[:,3],R[:,5],-R[:,4]],1); u=R[:,6:8].copy(); u[:,1]=1-u[:,1]
    return game,gn,u,inv.reshape(-1,3),mi
for name in names[k::n]:
    bpy.ops.wm.read_factory_settings(use_empty=True); f=glob.glob(A+name+'/1k/*.gltf')[0]
    bpy.ops.import_scene.gltf(filepath=f,merge_vertices=True); obs=[o for o in bpy.data.objects if o.type=='MESH']
    if name in ONLY:
        for o in obs:
            if o.name!=ONLY[name]: bpy.data.objects.remove(o)
        obs=[o for o in bpy.data.objects if o.type=='MESH']; c=obs[0]; c.location=(0,0,c.location.z)
    if name in CLOSE:
        for o in obs:
            if 'door' in o.name: o.rotation_mode='XYZ'; o.rotation_euler=(0,0,0)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for o in obs: 
        o.select_set(True); mw=o.matrix_world.copy(); o.data=o.data.copy(); o.data.transform(mw); o.parent=None; o.matrix_world.identity()
        for l in o.data.uv_layers: l.name='UVMap'
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.data.calc_loop_triangles(); t=len(o.data.loop_triangles); tg=TGT.get(name,3000)
    full=tris(o,min(1,tg/t)); low=tris(o,min(1,min(420,tg*.3)/t),60); mats=[m.name for m in o.data.materials]
    np.savez(S+f'props/{name}.npz',p=full[0],n=full[1],u=full[2],i=full[3],m=full[4],lp=low[0],li=low[3],mats=np.array(mats)); print(name,t,'->',len(full[3]),len(full[0]),'low',len(low[3]),np.round(np.ptp(full[0],0),2),mats,flush=True)
