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
set_img(11,concept8(),'Tree_Concept_Diagram_v8_tree_only')
set_img(32,fit(PF+'plan_people/Floor_1_Plan_v92_people_v2.png'),'Floor_1_Plan_v92_people_v2.png')
for n,fl in [(34,3),(35,4),(36,5)]: set_img(n,fit(PF+f'stair_cores/Floor_{fl}_Plan_v97.png'),f'Floor_{fl}_Plan_v97.png')
set_img(40,fit(R+'13_perspective_sections/Short_Section_B_preview_v2.jpg'),'Short_Section_B_preview_v2.jpg')
add_after(11,fit(PF+'concept/Tree_Building_Concept_Diagram_v14.png'),'Tree_Building_Concept_Diagram_v14')
add_after(28,title(fit(R+'07_substructure_bridges/F2_to_F5_Bridges_in_ruin_axon_v1.png'),'Bridges in the Ruin'),'F2_to_F5_Bridges_in_ruin_axon_v1')
add_after(47,title(cover(R+'06_facades_and_materials/Poly_wave_cindiview_v9.jpg'),'Corrugated Polycarbonate Skin'),'Poly_wave_cindiview_v9')
add_after(47,title(cover(R+'06_facades_and_materials/Roofs_aerial_enchanted_v1.jpg'),'Roofs from Above'),'Roofs_aerial_enchanted_v1')
add_after(47,title(cover(R+'06_facades_and_materials/Roofs_bridge_enchanted_v1.jpg'),'Roofs from the Bridge'),'Roofs_bridge_enchanted_v1')
add_after(69,fit(R+'08_F1_lobby/Lobby_Exterior_v10.png',(251,250,247)),'Lobby_Exterior_v10')
add_after(69,fit(R+'08_F1_lobby/Glass_Detail_Sheet_v10.png',(251,250,247)),'Glass_Detail_Sheet_v10')
lst=prs.slides._sldIdLst
def eid(slide):
    for e in lst:
        if prs.part.related_part(e.rId) is slide.part: return e
last={}
for anchor,s in new:
    e=eid(s); lst.remove(e); ref=last.get(id(anchor),eid(anchor)); ref.addnext(e); last[id(anchor)]=e
# remove exterior materials placeholder (old 47)
e=eid(S[46]); assert 'EXTERIOR MATERIALS' in ''.join(sh.text_frame.text for sh in S[46].shapes if sh.has_text_frame)
prs.part.drop_rel(e.rId); lst.remove(e)
prs.save(sys.argv[2]); print('saved',len(prs.slides))
