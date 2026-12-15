import sys
from pptx import Presentation
prs=Presentation(sys.argv[1]); S=list(prs.slides); lst=prs.slides._sldIdLst
dividers=[i for i,s in enumerate(S,1) if not any(sh.shape_type==13 for sh in s.shapes)]
rm=sorted(set(dividers)|{11,22,23,31,32,43,45,46,50,51,53,54,57,61,64,80,81,82})
print('dividers',dividers); print('remove',rm)
ids=list(lst)
for i in rm:
    e=ids[i-1]; prs.part.drop_rel(e.rId); lst.remove(e)
prs.save(sys.argv[2]); print('slides',len(prs.slides))
