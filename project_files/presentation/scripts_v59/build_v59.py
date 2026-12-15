import io,sys
from PIL import Image
from pptx import Presentation
prs=Presentation(sys.argv[1]); n=0
for s in prs.slides:
    for p in [sh for sh in s.shapes if sh.shape_type==13]:
        c=p._element.xpath('.//p:cNvPr')[0]; d=(c.get('descr') or '')
        for k in range(1,7):
            if f'Massing_Step_0{k}_v2' in d:
                im=Image.open(f'/mnt/project-files/storyline/Massing_Story_Step_0{k}_v1.png').convert('RGB').resize((3400,2200)); b=io.BytesIO(); im.save(b,'JPEG',quality=92)
                s.part.related_part(p._element.xpath('.//a:blip/@r:embed')[0])._blob=b.getvalue(); c.set('descr',f'Massing_Story_Step_0{k}_v1'); n+=1
prs.save(sys.argv[2]); print('swapped',n)
