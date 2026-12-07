# builds the self-contained 2D furniture layout editor (one HTML file, all 5 floors embedded)
import json,base64,io,sys
from PIL import Image
D='/mnt/project-files/furniture_v1/'
OUT=sys.argv[1] if len(sys.argv)>1 else D+'Furniture_Layout_Editor_v1.html'
floors={}
CODES=json.load(open(D+'taxonomy/codes.json'))
for F in ['F1','F2','F3','F4','F5']:
    m=json.load(open(D+f'map_{F}.json')); R=json.load(open(D+f'furniture_{F}.json'))
    im=Image.open(D+f'bg_{F}.png').convert('RGB'); k=0.75
    im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=88); b64=base64.b64encode(b.getvalue()).decode()
    mp=dict(sx=m['sx']*k,ox=m['ox']*k,sy=m['sy']*k,oy=m['oy']*k,W=im.width,H=im.height)
    pcs=[]
    for p in R['pieces']:
        pr=[]
        for q in p['prims']:
            pr.append([q['xy'],q.get('codes'),q['fc'],q['ec'],q['lw'],q['ls'],1 if q['closed'] else 0])
        pcs.append(dict(id=p['id'],code=CODES.get(p['cat']+'|'+p['type'],''),type=p['type'],cat=p['cat'],zone=p['zone'],unit=p['unit'],cx=p['cx'],cy=p['cy'],w=p['w'],h=p['h'],rot=0,flip=0,prims=pr))
    floors[F]=dict(bg='data:image/jpeg;base64,'+b64,map=mp,pieces=pcs)
# points -> feet for stroke widths: plan figure is 200 dpi, 1 pt = 200/72 px
DATA=dict(floors=floors,ptpx=200/72*0.75)
html=open(D+'editor/editor_template.html').read().replace('/*__DATA__*/null',json.dumps(DATA,separators=(',',':')))
open(OUT,'w').write(html); print(OUT,len(html)//1024,'KB')
