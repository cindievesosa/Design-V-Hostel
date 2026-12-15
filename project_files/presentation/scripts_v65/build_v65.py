import io,sys
import numpy as np
from PIL import Image
from pptx import Presentation
W,H=3400,2200
def erase(im,box):
    a=np.asarray(im).astype(float).copy(); x0,y0,x1,y1=box
    L=a[y0:y1,max(x0-6,0):x0].mean(1); Rr=a[y0:y1,x1:x1+6].mean(1)
    t=np.linspace(0,1,x1-x0)[None,:,None]
    a[y0:y1,x0:x1]=L[:,None,:]*(1-t)+Rr[:,None,:]*t
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
prs=Presentation(sys.argv[1]); s=list(prs.slides)[21]
p=[sh for sh in s.shapes if sh.shape_type==13][0]
im=Image.open('/mnt/project-files/sections/final_4k/Long_Section_A_v69_4K.png').convert('RGB').resize((W,H),Image.LANCZOS)
im=erase(im,(120,90,820,235)); im.resize((1200,777)).save('/tmp/work/v65chk/s22.jpg')
b=io.BytesIO(); im.save(b,'JPEG',quality=92)
s.part.related_part(p._element.xpath('.//a:blip/@r:embed')[0])._blob=b.getvalue()
p._element.xpath('.//p:cNvPr')[0].set('descr','Long_Section_A_v69_4K.png (title erased)')
prs.save(sys.argv[2]); print('ok',len(prs.slides))
