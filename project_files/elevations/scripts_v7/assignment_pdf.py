# Elevations in Cindi's ASSIGNMENT submission format (repo 01_project/midterm/ARCH3512_E03_MM_*_CINDI.SOSA.pdf):
# 11x17 landscape (1224 x 792 pt), white.
# Cover: "Assignment NN" Cormorant Garamond 120 pt #52796F (top 246.8), subtitle 46 pt #253A35 (top 377.7),
#        peach rule #C98774 (138.75,456.75)-(189.75,459.75), "PROFESSOR MALDONADO" / "CINDI SOSA" Montserrat 14 pt caps,
#        tracked, #354F52 (tops 493.9 / 523.1); all at x 139.1.
# Pages: title Cormorant 30 pt #253A35 at x 139.1, top 54.8; drawing in the box (139,126)-(1085,738).
# usage: assignment_pdf.py out.pdf "Assignment 07" "Elevations" img1 "Title 1" img2 "Title 2" ...
import sys, os
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__)) + '/../fonts/'
OUT, ANUM, SUB = sys.argv[1:4]; rest = sys.argv[4:]
CG, CGL, MO = HERE + os.environ.get('CG_TEXT', 'cg500_lnum.ttf'), HERE + 'cg300_lnum.ttf', HERE + 'mont500.ttf'   # big title light (300), other Cormorant text 500
FCG, FCGL, FMO = fitz.Font(fontfile=CG), fitz.Font(fontfile=CGL), fitz.Font(fontfile=MO)
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
doc = fitz.open()
def text(pg, x, top, s, size, col, font='cg', track=0.0):
    F, ff = {'cg': (FCG, CG), 'cgl': (FCGL, CGL), 'mo': (FMO, MO)}[font]
    pg.insert_font(fontname=font, fontfile=ff)
    y = top + (F.ascender - (0.2 if font.startswith('cg') else 0.0)) * size   # matched to her Chromium PDFs by an ink check
    if not track:
        pg.insert_text((x, y), s, fontname=font, fontsize=size, color=hexrgb(col)); return
    for ch in s:   # tracked caps, like her cover
        pg.insert_text((x, y), ch, fontname=font, fontsize=size, color=hexrgb(col)); x += F.text_length(ch, size) + track
pg = doc.new_page(width=1224, height=792)
text(pg, 139.1, 246.8, ANUM, 120, '#52796F', 'cgl')
text(pg, 139.1, 377.7, SUB, 46, '#253A35')
pg.draw_rect(fitz.Rect(138.75, 456.75, 189.75, 459.75), color=None, fill=hexrgb('#C98774'))
text(pg, 139.1, 493.9, 'PROFESSOR MALDONADO', 14, '#354F52', 'mo', 3.3)
text(pg, 139.1, 523.1, 'CINDI SOSA', 14, '#354F52', 'mo', 3.3)
for img, title in zip(rest[::2], rest[1::2]):
    pg = doc.new_page(width=1224, height=792)
    if os.environ.get('FULL', '1') == '1':   # v2 (her ask): drawing full page (full bleed), title on top of the sky
        pg.insert_image(pg.rect, filename=img)
    else:
        pg.insert_image(fitz.Rect(139, 126, 1085, 738), filename=img)
    text(pg, 139.1, 54.8, title, 30, '#253A35')
doc.set_metadata({'title': f'{ANUM} {SUB}', 'author': 'Cindi Sosa'})
doc.save(OUT, deflate=True, garbage=3); print('saved', OUT, len(doc))
