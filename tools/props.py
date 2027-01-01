"""Simplifies each model for the phone. usage: props.py part nparts  -> scratch/props/<model>.npz"""
from paths import ROOT,WORK
import bpy,sys,glob,os,json,numpy as np
S=WORK+''; A=S+'cc0/files/'; os.makedirs(S+'props',exist_ok=True)
from layout import P,FIX,MOVE,CLOSED,PUSH,DROP
extra=['Chandelier_01','Chandelier_03','Chandelier_02','caged_hanging_light','hanging_industrial_lamp','Lantern_01','crowbar_01','bolt_cutters_01','metal_jerrycan','bolt_action_rifle_7_62','vintage_flashlight','ceramic_vase_01','painted_wooden_nightstand','Rockingchair_01']
names=sorted({p[0] for p in P+FIX}|set(extra)); k,n=int(sys.argv[1]),int(sys.argv[2])
if len(sys.argv)>3: names=sorted({q for q in names if not os.path.exists(S+f'props/{q}.npz')}) if sys.argv[3]=='new' else [sys.argv[3]]   # new: only what is missing
TGT={'covered_car':7000,'GothicBed_01':7000,'GothicCabinet_01':6000,'old_bed_frame':7000,'wheelchair_01':7000,'spinning_wheel_01':6000,'Chandelier_01':5000,'Chandelier_02':5000,'Chandelier_03':5500,'vintage_cabinet_01':6000,'treasure_chest':5000,'Lantern_01':4000,'Rockingchair_01':5000,'electric_stove':4000,'tea_set_01':4500,'wooden_bookshelf_worn':4500,'steel_frame_shelves_03':4000,'bolt_action_rifle_7_62':4000,'GothicCommode_01':3900,'ArmChair_01':4500,'Sofa_01':4100,
'mantel_clock_01':1500,'brass_vase_01':900,'alarm_clock_01':1200,'hanging_picture_frame_03':700,'fancy_picture_frame_02':2200,'ornate_mirror_01':2000,'brass_candleholders':3500,'marble_bust_01':3000,'crowbar_01':900,'brass_pan_01':700,'brass_pot_01':900,'pot_enamel_01':900,'vintage_electric_kettle':1800,'antique_ceramic_vase_01':1200,'ceramic_vase_01':1200,'wooden_broom':1200,'vintage_flashlight':1500,
'WoodenChair_01':4200,'painted_wooden_chair_02':1246,'gallinera_table':2600,'vintage_wooden_drawer_01':3600,'small_wooden_table_01':1200,'round_wooden_table_01':2600,'side_table_tall_01':1400,'brass_vase_03':700,'gothic_statue':6000,'horse_head':2000,'bull_head':3000,'carved_wooden_elephant':900,'ceramic_vase_02':700,'vintage_microscope':2600,'scandinavian_masonry_heater':3600,'brass_goblets':2000,'carrot_cake':1500,'metal_jug':900,'ceramic_pot':1300,'lantern_chandelier_01':4200,'industrial_pipe_lamp':2200,'plunger':500,'rusted_spade_01':800,'bench_vice_01':1800,'old_drill_press':3600,'handsaw_wood':600,'wooden_axe_02':500,'wooden_hammer_01':500,'metal_toolbox':2400,'wicker_basket_01':1400,'wicker_basket_02':1600,'CheeseBox_01':500,'rubber_duck_toy':700,'Ukulele_01':1500,'dirty_football':600,'vintage_crutches_01':1500,'medical_box':1400,'rusted_wheel_rim_01':1300,'hand_truck':2400,'tool_cart':4200,'wooden_stool_01':1200}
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
    mv=MOVE.get(name,{})
    for o in obs:
        if o.name in mv: o.rotation_mode='XYZ'; o.rotation_euler=(np.radians(CLOSED.get(o.name,0)),0,0); o.location.y+=PUSH.get(o.name,0)
    bpy.context.view_layer.update(); obs=[o for o in obs if not(mv and o.name.startswith(DROP))]; piv=[np.array(next(o for o in obs if o.name==k).matrix_world.translation)[[0,2,1]]*[1,1,-1] for k in mv]
    names_=[o.name for o in obs]
    for o in obs:
        mw=o.matrix_world.copy(); o.data=o.data.copy(); o.data.transform(mw); o.parent=None; o.matrix_world.identity()
        for l in o.data.uv_layers: l.name='UVMap'
    def join(L):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
        if len(L)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active; o.data.calc_loop_triangles(); return o,len(o.data.loop_triangles)
    groups=[[o for o,k in zip(obs,names_) if k not in mv]]+[[o for o,k in zip(obs,names_) if k==q] for q in mv]; J=[join(L) for L in groups]; t=sum(a[1] for a in J); tg=TGT.get(name,3000)+(900 if mv else 0); mats=[]; acc=[]; c=0
    for g,(o,tt) in enumerate(J):
        r=min(1,max(tg/t,90/tt)); f_=tris(o,r); mm=[mats.index(m.name) if m.name in mats else (mats.append(m.name) or len(mats)-1) for m in o.data.materials]; acc.append((f_[0],f_[1],f_[2],f_[3]+c,np.array(mm)[f_[4]],np.full(len(f_[3]),g))); c+=len(f_[0])
    full=[np.concatenate([a[q] for a in acc]) for q in range(6)]
    # where a thing can lie inside each drawer or cupboard: drop a line from above and keep the first board it meets
    def drop(x,z,y1,g,y0=-9):
        T=full[0][full[3][full[5]==g]]; a=T[:,0][:,[0,2]];b=T[:,1][:,[0,2]]-a;c_=T[:,2][:,[0,2]]-a; d=b[:,0]*c_[:,1]-b[:,1]*c_[:,0]; d[abs(d)<1e-9]=1e9; q=np.array([x,z])-a; u=(q[:,0]*c_[:,1]-q[:,1]*c_[:,0])/d; v=(b[:,0]*q[:,1]-b[:,1]*q[:,0])/d; ok=(u>=0)&(v>=0)&(u+v<=1); y=T[:,0,1]+u*(T[:,1,1]-T[:,0,1])+v*(T[:,2,1]-T[:,0,1]); nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nn=nn[:,1]/np.maximum(np.linalg.norm(nn,axis=1),1e-12); up=y[ok&(nn>.6)&(y<y1)&(y>y0)]; lo_=float(up.max()) if len(up) else -1.; dn=y[ok&(abs(nn)>.6)&(y>lo_+.05)]; return lo_,(float(dn.min())-lo_ if len(dn) else 1.)
    spot=[]; box=[]; room=[]
    for g,(k,(kind,am,cl,lb)) in enumerate(mv.items(),1):
        V=full[0][np.unique(full[3][full[5]==g])]; lo,hi=V.min(0),V.max(0); cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2; 
        if kind=='slide': z=hi[2]-(hi[2]-lo[2])*.36; y,h=drop(cx,z,hi[1]-.006,g); h=hi[1]-y-.012
        elif kind=='turn': z=lo[2]-.15; y,h=drop(cx,z,lo[1]+(hi[1]-lo[1])*(.42 if lb=='placard' else .30),0,lo[1]-.12)
        elif 'chest' in k: z=cz; y,h=drop(cx,z,lo[1]-.01,0); h=.10
        else: z=cz-.17; y,h=drop(cx,z,lo[1]+(hi[1]-lo[1])*.25,0)
        spot.append((cx,y,z)); room.append((hi[0]-lo[0]-.05,h)); box.append((*lo,*hi)); print('   ',k,kind,'inside y',round(y,3),'free',np.round(room[-1],2),'box',lo.round(2),hi.round(2))
    if name=='treasure_chest':   # its iron bands lie exactly on the wood: lift them by one millimetre
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
        _,w=np.unique(np.round(full[0],4),axis=0,return_inverse=True); w=w.ravel(); j=w[full[3]]; _,l=cc(coo_matrix((np.ones(len(j)*2),(np.r_[j[:,0],j[:,1]],np.r_[j[:,1],j[:,2]])),shape=(w.max()+1,)*2)); T=full[0][full[3]]; ar=np.bincount(l[j[:,0]],weights=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2,minlength=l.max()+1); sm=ar[l[w]]<.2; full[0][sm]+=full[1][sm]*.0011
    o,_=join([a[0] for a in J]); low=tris(o,min(1,min(420,tg*.3)/t),60)
    np.savez(S+f'props/{name}.npz',p=full[0],n=full[1],u=full[2],i=full[3],m=full[4],g=full[5],lp=low[0],li=low[3],mats=np.array(mats),piv=np.array(piv),spot=np.array(spot),box=np.array(box),room=np.array(room)); print(name,t,'->',len(full[3]),len(full[0]),'low',len(low[3]),np.round(np.ptp(full[0],0),2),mats,flush=True)
