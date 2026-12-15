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

prs=Presentation(sys.argv[1]); S=list(prs.slides)
def set_img(n,img,label):
    s=S[n-1]; pics=[sh for sh in s.shapes if sh.shape_type==13]; assert len(pics)==1,n
    p=pics[0]; part=s.part.related_part(p._element.blipFill.blip.rEmbed if hasattr(p._element,'blipFill') else p._element.xpath('.//a:blip/@r:embed')[0])
    part._blob=jpg(img); p._element.xpath('.//p:cNvPr')[0].set('descr',label)
def blip(p): return p._element.xpath('.//a:blip/@r:embed')[0]
def set_img(n,img,label):
    s=S[n-1]; pics=[sh for sh in s.shapes if sh.shape_type==13]; assert len(pics)==1,n
    p=pics[0]; s.part.related_part(blip(p))._blob=jpg(img); p._element.xpath('.//p:cNvPr')[0].set('descr',label)
    img.save(f'/tmp/work/v48img/slide{n}_{label}.jpg',quality=80)
new=[]
def add_after(n,img,label):
    s=prs.slides.add_slide(S[30].slide_layout)
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    b=io.BytesIO(jpg(img)); pic=s.shapes.add_picture(b,0,0,prs.slide_width,prs.slide_height)
    pic._element.xpath('.//p:cNvPr')[0].set('name','Image: '+label.rsplit('_v',1)[0].replace('_',' ')); pic._element.xpath('.//p:cNvPr')[0].set('descr',label)
    new.append((S[n-1],s))
plans=[(31,'stair_cores/Floor_1_Plan_v92.png'),(32,'stair_cores/Floor_2_Plan_v90.png'),(33,'stair_cores/Floor_3_Plan_v82.png'),(34,'stair_cores/Floor_4_Plan_v82.png'),(35,'stair_cores/Floor_5_Plan_v93.png'),
 (38,'sections/Long_Section_A_preview_v65.png'),(45,'ada_room/ADA_Room_Plan_v6.png'),(50,'ada_room/ADA_Room_Cutaway_Axon_v8.png'),(52,'8bed_unit/8Bed_Dorm_Plan_v4.png'),(57,'8bed_unit/8Bed_Dorm_Cutaway_Axon_v4.png')]
for n,f in plans: set_img(n,fit(PF+f),f.split('/')[-1])
add_after(10,concept(),'Tree_Concept_Diagram_v7')
add_after(39,node(),'Beam_Column_Node_v3')
add_after(40,fit(PF+'elevations/South_Elevation_v2.png'),'South_Elevation_v2')
add_after(40,fit(PF+'stair_cores/Stair_Core_East_Elevation_v1.png'),'Stair_Core_East_Elevation_v1')
add_after(57,fit(PF+'6bed_unit/6Bed_Dorm_Exploded_Axon_v8.png'),'6Bed_Dorm_Exploded_Axon_v8')
# reorder: insert each new slide after its anchor (later ones for same anchor go after earlier ones)
lst=prs.slides._sldIdLst; ids={}
for e in lst: ids[e.rId]=e
def eid(slide):
    for e in lst:
        if prs.part.related_part(e.rId) is slide.part: return e
last={}
for anchor,s in new:
    e=eid(s); lst.remove(e)
    ref=last.get(id(anchor),eid(anchor)); ref.addnext(e); last[id(anchor)]=e
prs.save(sys.argv[2]); print('saved',len(prs.slides))
