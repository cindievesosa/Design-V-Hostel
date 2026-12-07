# Rebuild the final template with new floor plans: copies a template .pptx and swaps the 5 floor-plan images
# (slides 31-35) for floor_plans_v1/Floor_N_Plan_v<V>.png, resized to 3400x2200 full-bleed JPGs.
# usage: python3 swap_plans.py <base.pptx> <plan version> <out.pptx>
import sys,zipfile,io,re
from PIL import Image
base,ver,out=sys.argv[1],sys.argv[2],sys.argv[3]
zi=zipfile.ZipFile(base); zo=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
new={}
for n in range(1,6):
    im=Image.open(f'/mnt/project-files/floor_plans_v1/Floor_{n}_Plan_v{ver}.png').convert('RGB').resize((3400,2200),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=92); new[f'ppt/media/image-{30+n}-1.jpg']=b.getvalue()
for it in zi.infolist():
    d=new.get(it.filename) or zi.read(it.filename)
    if re.match(r'ppt/slides/slide3[1-5]\.xml$',it.filename):
        d=re.sub(rb'Floor_(\d)_Plan_v\d+\.jpg',lambda m:b'Floor_'+m.group(1)+b'_Plan_v'+ver.encode()+b'.jpg',d)
    zo.writestr(it,d)
zo.close(); print('wrote',out)
