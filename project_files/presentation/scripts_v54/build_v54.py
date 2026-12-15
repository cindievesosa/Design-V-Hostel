import io, copy, sys
from PIL import Image, ImageFont, ImageDraw
from pptx import Presentation
from pptx.util import Emu
PF='/mnt/project-files/'; FONT='/home/user/cindievesosa/design-v-hostel/11_render_style_guide/fonts/montserrat-latin-500-normal.woff'
W,H=3400,2200
def jpg(im):
    b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=92); return b.getvalue()
def fit(path,bg=(255,255,255)):
    im=Image.open(path).convert('RGB')
    if abs(im.width/im.height-W/H)<0.01: return im.resize((W,H),Image.LANCZOS)
    c=Image.new('RGB',(W,H),bg); im.thumbnail((W,H),Image.LANCZOS); c.paste(im,((W-im.width)//2,(H-im.height)//2)); return c
def title(c,t):
    d=ImageDraw.Draw(c); d.text((160,130),t,font=ImageFont.truetype(FONT,58),fill=(45,45,45)); return c
# node: assembled + exploded side by side
def node():
    c=Image.new('RGB',(W,H),'white')
    a=Image.open(PF+'connection/Beam_Column_Node_Assembled_v3.jpg').convert('RGB'); a.thumbnail((1500,1500),Image.LANCZOS)
    e=Image.open(PF+'connection/Beam_Column_Node_Exploded_v3.png').convert('RGB'); e.thumbnail((1650,1500),Image.LANCZOS)
    y=(H-1500)//2+80
    c.paste(a,(150+(1500-a.width)//2,y+(1500-a.height)//2)); c.paste(e,(1650+(1650-e.width)//2,y+(1500-e.height)//2))
    return title(c,'Beam-Column Node')
def concept():
    im=Image.open(PF+'concept/Tree_Concept_Diagram_v7.png').convert('RGB')
    bg=im.getpixel((5,5)); tree=im.crop((0,250,im.width,im.height))
    c=Image.new('RGB',(W,H),bg); tree.thumbnail((W,H-330),Image.LANCZOS)
    c.paste(tree,((W-tree.width)//2,H-tree.height-80)); return title(c,'The Building as a Tree')


R='/home/user/cindievesosa/design-v-hostel/'
def cover(path):
    im=Image.open(path).convert('RGB'); r=W/H
    if im.width/im.height>r: nw=int(im.height*r); im=im.crop(((im.width-nw)//2,0,(im.width-nw)//2+nw,im.height))
    else: nh=int(im.width/r); im=im.crop((0,(im.height-nh)//2,im.width,(im.height-nh)//2+nh))
    return im.resize((W,H),Image.LANCZOS)
def concept8():
    im=Image.open(PF+'concept/Tree_Concept_Diagram_v8_tree_only.png').convert('RGB')
    bg=im.getpixel((5,5)); tree=im.crop((0,250,im.width,im.height))
    c=Image.new('RGB',(W,H),bg); tree.thumbnail((W,H-330),Image.LANCZOS)
    c.paste(tree,((W-tree.width)//2,H-tree.height-80)); return title(c,'The Building as a Tree')
prs=Presentation(sys.argv[1]); S=list(prs.slides)
def blip(p): return p._element.xpath('.//a:blip/@r:embed')[0]
def set_img(n,img,label):
    s=S[n-1]; pics=[sh for sh in s.shapes if sh.shape_type==13]; assert len(pics)==1,n
    p=pics[0]; s.part.related_part(blip(p))._blob=jpg(img); p._element.xpath('.//p:cNvPr')[0].set('descr',label)
new=[]
def add_after(n,img,label):
    s=prs.slides.add_slide(S[30].slide_layout)
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    pic=s.shapes.add_picture(io.BytesIO(jpg(img)),0,0,prs.slide_width,prs.slide_height)
    c=pic._element.xpath('.//p:cNvPr')[0]; c.set('name','Image: '+label.rsplit('_v',1)[0].replace('_',' ')); c.set('descr',label)
    new.append((S[n-1],s))

img=Image.open('/mnt/project-files/site_analysis/Train_Diagram_v1.png').convert('RGB').resize((W,H),Image.LANCZOS)
add_after(3,title(img,'Transit Diagram'),'Train_Diagram_v1')
lst=prs.slides._sldIdLst
def eid(slide):
    for e in lst:
        if prs.part.related_part(e.rId) is slide.part: return e
for anchor,s in new:
    e=eid(s); lst.remove(e); eid(anchor).addnext(e)
prs.save(sys.argv[2]); print('saved',len(prs.slides))
