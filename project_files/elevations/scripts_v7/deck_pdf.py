# Elevations for the submission deck: one PDF, same format as Final_Template_11x17 (v66): 11x17 landscape pages
# (1224 x 792 pt), each one full-bleed 3400 x 2200 JPEG with the title baked in like the plan slides
# (Montserrat 500, cap top y=139, x=160, #22262A, 64 px, same width as the plan titles).
import sys, io, os
from PIL import Image, ImageDraw, ImageFont
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
OUT = sys.argv[1]; pages = sys.argv[2:]   # pairs: png "Title"
font = ImageFont.truetype(HERE + '../fonts/montserrat-500.ttf', 64)
doc = fitz.open()
for png, title in zip(pages[::2], pages[1::2]):
    im = Image.open(png).convert('RGB').resize((3400, 2200), Image.LANCZOS)
    d = ImageDraw.Draw(im); bb = font.getbbox(title)
    d.text((160 - bb[0], 139 - bb[1]), title, font=font, fill=(0x22, 0x26, 0x2A))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92)
    pg = doc.new_page(width=1224, height=792); pg.insert_image(pg.rect, stream=b.getvalue())
    im.resize((1700, 1100), Image.LANCZOS).save(os.path.splitext(OUT)[0] + '_' + title.split()[0] + '_check.jpg', quality=85)
doc.set_metadata({'title': 'Elevations'}); doc.save(OUT, deflate=True); print('saved', OUT, len(doc))
