"""mamie_view.py <state 0-1> <out.png> angle zoom [w h samples look_y dist] : portrait of her, straight from the parts that go in the game (CLEAR=1: without background, for the paintings)"""
import sys,bpy,mathutils,math,pickle,os,numpy as np
from paths import WORK
S=WORK+''; a=sys.argv[1:]; ph=float(a[0]); out=a[1]; f=lambda i,d:float(a[i]) if len(a)>i else d; ang,zoom,w,h,smp,ly,r=f(2,14),f(3,20),int(f(4,620)),int(f(5,720)),int(f(6,24)),f(7,5.72),f(8,8.5); mood=os.environ.get('MOOD','studio'); k_='b' if ph>=.5 else 'a'; jw=float(os.environ.get('JAW','0'))
parts=pickle.load(open(S+'m_parts.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; R=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)
def img(nt,f,nc=False): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(S+f); t.image.alpha_mode='CHANNEL_PACKED'; t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return t
TEX=dict(head='head',flesh='flesh',mouth='mouth',teeth='teeth',gums='gum',eye_l='eye',eye_r='eye',thread='thread',cap='cap',locks='lock',bun='bun',rims='rim',lens='lens'); ALPHA={'head':'b','flesh':'ab','cap':'ab','locks':'ab','bun':'b'}; RO=dict(head=.5,flesh=.22,mouth=.35,teeth=.28,gums=.2,eye_l=.04,eye_r=.04,thread=.6,cap=.55,locks=.5,bun=.55,rims=.25,lens=.02)
for s in parts:
    n=s['name']; P=s['pos']*(1-ph)+s['posB']*ph; 
    if np.abs(s['d1']).max()>1e-6 and jw: P=P+s['d1']*jw
    N_=s['nor']*(1-ph)+s['norB']*ph; me=bpy.data.meshes.new(n); me.from_pydata(R(P).tolist(),[],s['idx'].tolist()); l=me.uv_layers.new(); li=np.array([x.vertex_index for x in me.loops]); l.data.foreach_set('uv',s['uv'][li].ravel().astype(np.float32)); me.shade_smooth()
    if n in('head','eye_l','eye_r') and not jw: me.normals_split_custom_set_from_vertices(R(N_).tolist())
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; tx=s.get('tex',TEX.get(n)); fn=f'm_{tx}_{k_}.png' if tx!='flesh' else 'm_flesh.png'; t=img(nt,fn); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=s.get('ro',RO.get(n,.85))
    al=ALPHA.get(n,s.get('alpha',''))
    if n=='lens': b.inputs['Metallic'].default_value=0; nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Coat Weight'].default_value=0; o.visible_shadow=False; gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35 if k_=='a' else .25; mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs[0],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    elif k_ in al: g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5 if n in('head','flesh') else .4; nt.links.new(t.outputs[1],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Alpha'])
    nf=s.get('nrm') or ('m_head_n%s.png'%k_ if n=='head' else None)
    if nf: q=img(nt,nf,True); nn=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0],nn.inputs['Color']); nt.links.new(nn.outputs[0],b.inputs['Normal'])
    if n=='rims': b.inputs['Metallic'].default_value=1
    if n in('head','hands'): b.inputs['Subsurface Weight'].default_value=.25 if k_=='a' else .10; b.inputs['Subsurface Radius'].default_value=(.06,.025,.015); b.inputs['Subsurface Scale'].default_value=1
    if n=='head' and k_=='b': q=img(nt,'m_head_w.png',True); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.62; mr.inputs[4].default_value=.18; nt.links.new(q.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
    if n=='mouth': # only its inner side exists
        ge=nt.nodes.new('ShaderNodeNewGeometry'); iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; nt.links.new(ge.outputs['Backfacing'],iv.inputs[1]); nt.links.new(iv.outputs[0],b.inputs['Alpha'])
    me.materials.append(m)
def light(l,e,s,c,t=(0,-1,5.7)):
    a=bpy.data.lights.new('l','AREA'); a.energy=e; a.size=s; a.color=c; o=bpy.data.objects.new('l',a); o.location=l; sc.collection.objects.link(o); o.rotation_euler=(mathutils.Vector(t)-mathutils.Vector(l)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('w')
if mood=='studio': light((5,-7,8.5),1100,1.6,(1,.93,.84)); light((-8,-4,5.5),350,3,(.65,.8,1)); light((-3,5,9),500,2,(.8,.9,1)); sc.world.color=(.02,.02,.022)
elif mood=='warm': light((5,-9,9),1500,3,(1,.80,.55)); light((-8,-7,6.5),500,4,(1,.85,.7)); light((3,6,9),700,2,(1,.75,.5)); sc.world.color=(.020,.015,.011)
else: light((3.2,-5.2,2.9),330,.35,(1,.62,.28)); light((-5,3,8.5),420,1.2,(.45,.62,1)); light((-7,-5,6.5),60,3,(.5,.65,1)); sc.world.color=(.0025,.003,.004)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.angle=math.radians(zoom); q=math.radians(ang); l=(math.sin(q)*r,-.9-math.cos(q)*r,ly+f(9,.18)); co.location=l; co.rotation_euler=(mathutils.Vector((0,-.9,ly))-mathutils.Vector(l)).to_track_quat('-Z','Y').to_euler()
sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=24; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.film_transparent=bool(os.environ.get('CLEAR')); sc.render.filepath=os.path.join(S,out); bpy.ops.render.render(write_still=True)
