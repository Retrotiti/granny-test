from paths import ROOT,WORK
import bpy,pickle,sys,numpy as np,math
S=WORK+''; d=pickle.load(open(S+'granny.pkl','rb')); mor=float(sys.argv[2]) if len(sys.argv)>2 else 0; grin=float(sys.argv[3]) if len(sys.argv)>3 else 0
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for s in d['subs']:
    P=s['pos']+s['d1']*mor+s['d2']*grin; me=bpy.data.meshes.new(s['name']); R=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); me.from_pydata(R(P).tolist(),[],s['idx'].tolist()); uv=me.uv_layers.new(); li=np.array([l.vertex_index for l in me.loops]); uv.data.foreach_set('uv',s['uv'][li].ravel().astype(np.float32)); me.shade_smooth(); 
    try: me.normals_split_custom_set_from_vertices(R(s['nor']).tolist())
    except Exception as e: print(e)
    o=bpy.data.objects.new(s['name'],me); sc.collection.objects.link(o); m=bpy.data.materials.new(s['name']); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value={'eyes':.08,'teeth':.3,'head':.55,'body':.6}.get(s['name'],.85)
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(S+'tx_'+s['name']+'.png'); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if s['name'] in('hair','lashes'): nt.links.new(t.outputs[1],b.inputs['Alpha'])
    if s['name'] in('head','sweater'):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(S+'tx_'+s['name']+'_n.png'); n.image.colorspace_settings.name='Non-Color'; nn=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nn.inputs['Color']); nt.links.new(nn.outputs[0],b.inputs['Normal'])
    o.data.materials.append(m)
def light(l,e,s,c):
    a=bpy.data.lights.new('l','AREA'); a.energy=e; a.size=s; a.color=c; o=bpy.data.objects.new('l',a); o.location=l; sc.collection.objects.link(o); import mathutils; o.rotation_euler=(mathutils.Vector((0,-1,5))-mathutils.Vector(l)).to_track_quat('-Z','Y').to_euler()
light((7,-10,8),2600,3,(1,.78,.5)); light((-9,-4,7),900,4,(.5,.65,1)); 
sc.world=bpy.data.worlds.new('w'); sc.world.color=(.02,.02,.025)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'
import mathutils
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'
for i,(loc,tg,res,f) in enumerate([((2.4,-7.3,5.9),(0,-.9,5.45),(560,700),30),((7,-26,2),(0,0,-.6),(420,700),42)]):
    co.location=loc; co.rotation_euler=(mathutils.Vector(tg)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.angle=math.radians(f); sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=S+f'g{i}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
a=Image.open(S+'g0.png').convert('RGB'); b=Image.open(S+'g1.png').convert('RGB'); c=Image.new('RGB',(980,700)); c.paste(a,(0,0)); c.paste(b,(560,0)); c.save(S+(sys.argv[1] if len(sys.argv)>1 else 'gv.png'))
