import sys
from pptx import Presentation
prs=Presentation(sys.argv[1]); lst=prs.slides._sldIdLst; ids=list(lst); S=list(prs.slides)
for i in range(16,22):
    d=[(sh._element.xpath('.//p:cNvPr')[0].get('descr') or '') for sh in S[i-1].shapes]; print(i,d)
    prs.part.drop_rel(ids[i-1].rId); lst.remove(ids[i-1])
prs.save(sys.argv[2]); print('slides',len(prs.slides))
