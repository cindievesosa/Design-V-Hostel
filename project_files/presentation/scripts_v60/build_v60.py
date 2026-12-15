import io,sys
from PIL import Image
from pptx import Presentation
prs=Presentation(sys.argv[1]); n=0
for s in prs.slides:
    for p in [sh for sh in s.shapes if sh.shape_type==13]:
        c=p._element.xpath('.//p:cNvPr')[0]; d=(c.get('descr') or '')
        for k in range(1,7):
            if f'Massing_Story_Step_0{k}_v1' in d:
                im=Image.open(f'/mnt/project-files/storyline/Massing_Story_Step_0{k}_v2.png').convert('RGB'); b=io.BytesIO(); im.save(b,'JPEG',quality=92)
                s.part.related_part(p._element.xpath('.//a:blip/@r:embed')[0])._blob=b.getvalue(); c.set('descr',f'Massing_Story_Step_0{k}_v2'); n+=1
lst=prs.slides._sldIdLst; ids=list(lst); s29=list(prs.slides)[28]
d=[(sh._element.xpath('.//p:cNvPr')[0].get('descr') or '') for sh in s29.shapes]; print('removing 29:',d); assert any('South_Elevation' in x for x in d)
prs.part.drop_rel(ids[28].rId); lst.remove(ids[28])
prs.save(sys.argv[2]); print('swapped',n,'slides',len(prs.slides))
