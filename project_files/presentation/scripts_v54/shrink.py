import sys,zipfile,io
from PIL import Image
src,out,w,q=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
zi=zipfile.ZipFile(src); zo=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for it in zi.infolist():
    d=zi.read(it.filename)
    if it.filename.startswith('ppt/media/') and it.filename.lower().endswith(('.jpg','.jpeg')):
        im=Image.open(io.BytesIO(d))
        if im.width>w: im=im.convert('RGB').resize((w,round(im.height*w/im.width)),Image.LANCZOS)
        b=io.BytesIO(); im.convert('RGB').save(b,'JPEG',quality=q,optimize=True,progressive=True)
        if len(b.getvalue())<len(d): d=b.getvalue()
    zo.writestr(it,d)
zo.close()
