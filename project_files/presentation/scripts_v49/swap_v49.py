import io,sys
from PIL import Image
from pptx import Presentation
PF='/mnt/project-files/'
prs=Presentation(sys.argv[1]); S=list(prs.slides)
for n,f in [(39,'sections/Long_Section_A_preview_v66.png'),(62,'6bed_unit/6Bed_Dorm_Exploded_Axon_v9.png')]:
    im=Image.open(PF+f).convert('RGB'); print(f,im.size); im=im.resize((3400,2200),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=92)
    p=[sh for sh in S[n-1].shapes if sh.shape_type==13]; assert len(p)==1
    c=p[0]._element.xpath('.//p:cNvPr')[0]; print(n,'was',c.get('descr'))
    S[n-1].part.related_part(p[0]._element.xpath('.//a:blip/@r:embed')[0])._blob=b.getvalue(); c.set('descr',f.split('/')[-1])
prs.save(sys.argv[2])
