# Contact sheet: every figure at the same scale (1:50 PDFs rendered at one dpi), grouped by pack, with file numbers + 1 m bar.
import pymupdf, glob, os, sys
from PIL import Image, ImageDraw, ImageFont
root,kind,outp=sys.argv[1],sys.argv[2],sys.argv[3]
DPI=int(sys.argv[4]) if len(sys.argv)>4 else 300
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',40)
W=3600; M=60; pad=40
rows=[]  # (header,[(img,label)])
for packdir in sorted(glob.glob(os.path.join(root,kind,'*'))):
    items=[]
    for f in sorted(glob.glob(packdir+'/*.pdf')):
        p=pymupdf.open(f)[0].get_pixmap(dpi=DPI,alpha=True)
        im=Image.frombytes('RGBA',(p.w,p.h),p.samples)
        lab=os.path.basename(f)[:-4].split('_'+kind.split('_')[0]+'_')[1].removesuffix('_v2')
        items.append((im,lab))
    rows.append((os.path.basename(packdir),items))
# layout
y=M+90; placed=[]
for hdr,items in rows:
    placed.append(('h',hdr,M,y)); y+=60
    x=M; rowh=0
    for im,lab in items:
        cw=max(im.width,int(font.getlength(lab))+10)
        if x+cw>W-M: x=M; y+=rowh+pad+30; rowh=0
        placed.append(('i',(im,lab),x,y)); x+=cw+pad; rowh=max(rowh,im.height)
    y+=rowh+pad+80
H=y+120
sheet=Image.new('RGB',(W,H),(238,232,223)); d=ImageDraw.Draw(sheet)  # v2: deck tint so the white fills show
d.text((M,M),f"Studio Alternativi / CAD Lab Studio free packs: {kind} figures, white fill, inner lines -70%, outline -20% (one scale, 1:50)",fill='black',font=big)
for t,v,x,yy in placed:
    if t=='h': d.text((x,yy),v,fill=(90,90,90),font=big)
    else:
        im,lab=v; sheet.paste(im,(x,yy),im); d.text((x,yy+im.height+4),lab,fill=(70,70,70),font=font)
# 1 m bar: 1 m = 2 cm at 1:50
L=int(2/2.54*DPI); d.rectangle([M,H-80,M+L,H-60],fill='black'); d.text((M+L+15,H-88),'1 m',fill='black',font=big)
sheet.save(outp); print(sheet.size)
