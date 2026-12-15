import pymupdf,glob,os,json,sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
out={}
for f in sorted(glob.glob('/tmp/sa/**/*.ai',recursive=True)):
    d=pymupdf.open(f);p=d[0]
    sc=2000/p.rect.width
    pix=p.get_pixmap(matrix=pymupdf.Matrix(sc,sc),colorspace=pymupdf.csGRAY)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.h,pix.w)
    ink=a<200
    dil=ndimage.binary_dilation(ink,iterations=int(sys.argv[1]) if len(sys.argv)>1 else 8)
    dil=ndimage.binary_fill_holes(dil)
    lab,n=ndimage.label(dil)
    objs=ndimage.find_objects(lab)
    boxes=[]
    for s in objs:
        y0,y1=s[0].start,s[0].stop;x0,x1=s[1].start,s[1].stop
        if (x1-x0)*(y1-y0)<400: continue
        boxes.append([x0/sc,y0/sc,x1/sc,y1/sc])
    name=os.path.basename(f)
    out[f]=boxes
    im=Image.fromarray(a).convert('RGB');dr=ImageDraw.Draw(im)
    for i,b in enumerate(boxes):
        bb=[v*sc for v in b];dr.rectangle(bb,outline=(255,0,0),width=3);dr.text((bb[0]+3,bb[1]+3),str(i),fill=(0,0,255))
    im.thumbnail((1400,1400));im.save('/tmp/work/seg_'+name.replace(' ','_')+'.png')
    print(name,len(boxes))
json.dump(out,open('/tmp/work/boxes.json','w'),indent=0)
