import io,sys
import numpy as np
from PIL import Image
from pptx import Presentation
PF='/mnt/project-files/'; R='/home/user/cindievesosa/design-v-hostel/'; W,H=3400,2200
def jpg(im):
    b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=92); return b.getvalue()
def fit(path,bg=(255,255,255)):
    im=Image.open(path).convert('RGB')
    if abs(im.width/im.height-W/H)<0.01: return im.resize((W,H),Image.LANCZOS)
    c=Image.new('RGB',(W,H),bg); im.thumbnail((W,H),Image.LANCZOS); c.paste(im,((W-im.width)//2,(H-im.height)//2)); return c
def erase(im,box):
    a=np.asarray(im).astype(float).copy(); x0,y0,x1,y1=box
    L=a[y0:y1,max(x0-6,0):x0].mean(1); Rr=a[y0:y1,x1:x1+6].mean(1)
    t=np.linspace(0,1,x1-x0)[None,:,None]
    a[y0:y1,x0:x1]=L[:,None,:]*(1-t)+Rr[:,None,:]*t
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
prs=Presentation(sys.argv[1]); S=list(prs.slides)
def cur(n):
    p=[sh for sh in S[n-1].shapes if sh.shape_type==13][0]
    return p,Image.open(io.BytesIO(p.image.blob)).convert('RGB')
def put(n,img,tag):
    p,_=cur(n); S[n-1].part.related_part(p._element.xpath('.//a:blip/@r:embed')[0])._blob=jpg(img)
    c=p._element.xpath('.//p:cNvPr')[0]; c.set('descr',(c.get('descr') or '').split('/')[-1]+tag)
    img.resize((850,550)).save(f'/tmp/work/v56chk/s{n:02d}.jpg',quality=80)
import os; os.makedirs('/tmp/work/v56chk',exist_ok=True)
# slides whose titles I added: rebuild from source with no title
put(3,Image.open(PF+'site_analysis/Train_Diagram_v1.png').convert('RGB').resize((W,H),Image.LANCZOS),' (no title)')
put(22,fit(R+'03_massing_and_structure/Hostel_Axo_Exploded_SE_v1.jpg'),' (no title)')
im=Image.open(R+'06_facades_and_materials/Roofs_bridge_enchanted_v1.jpg').convert('RGB').resize((W,H),Image.LANCZOS); put(32,im,' (no title)')
put(43,fit(R+'08_F1_lobby/F1_Lobby_Views_v7.png'),' (no title)')
# erase titles baked into images (floor plans 24-28 keep theirs)
boxes={4:[(85,150,178,2040)],8:[(80,120,1035,222)],23:[(110,130,1290,475)],29:[(170,135,850,252)],30:[(145,110,1040,215)],
 31:[(145,128,980,199)],33:[(140,129,918,199)],34:[(140,131,1246,212)],35:[(145,129,746,199)],36:[(145,129,1074,212)],37:[(145,129,1100,211)],
 38:[(1580,40,1830,100)],40:[(80,30,1310,285)],41:[(560,350,1460,525)],42:[(560,350,2305,485)]}
for n,bx in boxes.items():
    _,im=cur(n)
    for b in bx: im=erase(im,b)
    put(n,im,' (title erased)')
prs.save(sys.argv[2]); print('ok',len(prs.slides))
