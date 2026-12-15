import io,sys
from PIL import Image
from pptx import Presentation
prs=Presentation(sys.argv[1]); s=list(prs.slides)[0]
p=[sh for sh in s.shapes if sh.shape_type==13][0]
im=Image.open(sys.argv[3]).convert('RGB').resize((3400,2200),Image.LANCZOS); b=io.BytesIO(); im.save(b,'JPEG',quality=92)
s.part.related_part(p._element.xpath('.//a:blip/@r:embed')[0])._blob=b.getvalue()
p._element.xpath('.//p:cNvPr')[0].set('descr','Cover_Hero_Current_Building_v3.jpg')
n=0
for sh in s.shapes:
    if sh.has_text_frame:
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                if r.text.strip()=='Cindi': r.text=r.text.replace('Cindi','Cindi Sosa'); n+=1
print('name runs',n); prs.save(sys.argv[2])
