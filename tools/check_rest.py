"""Does everything stand on something? For each ornament and each hiding place of an object, measures the height of what is just below."""
import numpy as np
from scene import *
import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
V_=[];I_=[];O=[];c=0
for a in parts: V_.append(a['p']);I_.append(a['i']+c);O+=[a['prop']]*len(a['i']);c+=len(a['p'])
for (z,m),(p,n,u,l,i) in H['pan'].items(): V_.append(p);I_.append(i+c);O+=[-2]*len(i);c+=len(p)
T=BVHTree.FromPolygons(np.concatenate(V_).tolist(),np.concatenate(I_).tolist()); O=np.array(O)
def below(x,y,z,own=-9,up=.12):
    "height of the first surface under the point, starting a little above it"
    q=Vector((x,y+up,z))
    for _ in range(60):
        h,n,i,d=T.ray_cast(q,Vector((0,-1,0)))
        if h is None: return None
        if O[i]!=own and abs(n[1])>.5: return h[1]
        q=Vector((x,h[1]-1e-4,z))
bad=0
for k,a in enumerate(LP):
    if a[8].get('fix') or a[8].get('hang') or a[0] in('fancy_picture_frame_01','fancy_picture_frame_02','hanging_picture_frame_03','ornate_mirror_01','vintage_telephone_wall_clock','handsaw_wood','wooden_axe_02','power_box_01','brass_pan_01'): continue
    q=[b for b in parts if b['prop']==k]; p=np.concatenate([b['p'] for b in q]); lo=p[:,1].min(); w=p[p[:,1]<lo+.015]; hs=[below(x,lo,z,k) for x,z in w[np.linspace(0,len(w)-1,min(len(w),9)).astype(int)][:,[0,2]]]; hs=[h for h in hs if h is not None]; g=lo-max(hs) if hs else 9
    if not -.03<g<.02: bad+=1; print(f"{a[0]:28s} {a[1]} {a[2]:6.2f} {a[4]:6.2f} bottom {lo:6.3f} support {max(hs) if hs else 0:6.3f} gap {g:+.3f}")
for s in SPOTS:
    h=below(*s[2:5],own=-9,up=.06); g=9 if h is None else s[3]-h
    if not -.01<g<.05: bad+=1; print('spot',s[0],s[5],s[1],'gap',round(g,3),'support',h and round(h,3))
print(bad,'to look at')
