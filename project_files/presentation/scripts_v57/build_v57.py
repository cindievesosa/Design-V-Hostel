import sys
from pptx import Presentation
prs=Presentation(sys.argv[1]); lst=prs.slides._sldIdLst; ids=list(lst)
rm=[23,31,32,38,39,40,41,42,43,45,46,47,48]
for i in rm:
    e=ids[i-1]; prs.part.drop_rel(e.rId); lst.remove(e)
prs.save(sys.argv[2]); print('slides',len(prs.slides))
