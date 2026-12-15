import sys
from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage
src,site,out=sys.argv[1:4]
s=np.asarray(Image.open(site).convert('RGB')).astype(float)
w=s[1100:1130,2000:2030].reshape(-1,3); tgt=w.mean(0); grain=min(w.std(0).mean(),8)
t=np.asarray(Image.open(src).convert('RGB')).astype(float)
L=t.mean(2); sp=t.max(2)-t.min(2)
m=(L<205)&(sp<25)&(t[...,2]-t[...,0]>=5)
lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1))
big=np.isin(lab,1+np.where(sizes>5000)[0])
near=ndimage.binary_dilation(big,iterations=25)
ids=np.unique(lab[near&m]); ids=ids[ids>0]
keep=np.isin(lab,[i for i in ids if sizes[i-1]>150])
keep=ndimage.binary_closing(keep,iterations=1)
# soft edge: water-likeness in a 2px band
band=ndimage.binary_dilation(keep,iterations=2)&~keep
lum_w=t[keep].mean(); 
alpha=np.zeros(L.shape); alpha[keep]=1
landL=240.0
a_band=np.clip((landL-L)/(landL-lum_w),0,1)*(sp<25)
alpha[band]=a_band[band]
# new water: target colour, keep the original's gentle tonal variation, add grain like the site map
dev=(L-lum_w)[...,None]*1.0
rng=np.random.default_rng(1); g=rng.normal(0,grain*0.8,L.shape)[...,None]
new=np.clip(tgt+dev+g,0,255)
o=t*(1-alpha[...,None])+new*alpha[...,None]
Image.fromarray(o.astype('uint8')).save(out); print('target',tgt.round(1),'grain',round(grain,1),'water px',keep.sum())
