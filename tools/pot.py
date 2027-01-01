"""Removes the flames painted on the kitchen pot (the game has real ones): work/pot_clean.png"""
from paths import WORK; import numpy as np; from PIL import Image; from scipy import ndimage as nd
a=np.array(Image.open(WORK+'cc0/files/pot_enamel_01/1k/textures/pot_enamel_01_diff_1k.jpg').convert('RGB')).astype(float); mx=a.max(2);mn=a.min(2); sat=(mx-mn)/np.maximum(mx,1); N=a.shape[0]; yy,xx=np.mgrid[:N,:N]/N*800
reg=((xx>30)&(xx<345)&(yy>350)&(yy<455))|((xx>345)&(xx<448)&(yy>455)&(yy<765)); m=reg&((mx>110)&(sat>.55)|(mx<38)); m=nd.binary_dilation(nd.binary_closing(m,iterations=6),iterations=7)
ix=nd.distance_transform_edt(m,return_distances=False,return_indices=True); b=a[ix[0],ix[1]]; lo=np.dstack([nd.gaussian_filter(b[...,c],14) for c in range(3)]); q=a[640:940,50:190]; h=q-np.dstack([nd.gaussian_filter(q[...,c],8) for c in range(3)]); h=np.concatenate([h,h[:,::-1]],1); h=np.concatenate([h,h[::-1]],0); hi=np.tile(h,(3,5,1))[:N,:N]
w=nd.gaussian_filter(m.astype(float),2.5)[...,None]; Image.fromarray(np.clip(a*(1-w)+(lo+hi)*w,0,255).astype('u1')).save(WORK+'pot_clean.png')
