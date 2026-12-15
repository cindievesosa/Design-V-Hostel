# v80 (Cindi pin on F1 v79: "remove the furniture in the cafe"): clears the cafe seating (tables, chairs, planter booths,
# wall benches) between grid 1-2 and B-F on the F1 plan. Keeps walls/columns (dark pixels), grid lines, the toilets and room 103.
# usage: python3 clear_cafe.py IN.png OUT.png
import sys, numpy as np
from PIL import Image
X0,Y0=783,-25
def px(x): return 1112.5+(x-X0)*25
def py(y): return 4400-(682+(y-Y0)*25)
a=np.array(Image.open(sys.argv[1]).convert('RGB'))
lum=a.mean(axis=2)
r0,r1=int(py(87.55))-60,int(py(9.55))-3          # from the F line (+margin up to the ruin) down to just above grid B
c0,c1=int(px(795.5))+4,int(px(825.5))-4
m=np.zeros(lum.shape,bool); m[r0:r1,c0:c1]=True
m&=lum>110                                         # never touch dark linework (walls, columns, outlines)
for y in (87.55,68.55,49.55,30.55):                # keep the grid lines
    m[int(py(y))-3:int(py(y))+4,:]=False
for x in (795.5,825.5): m[:,int(px(x))-3:int(px(x))+4]=False
m[int(py(87.55))-10:int(py(71.0))+18, int(px(816.5)):int(px(825.5))+4]=False   # toilet block
a[m]=255
Image.fromarray(a).save(sys.argv[2]); print('ok', m.sum())
# grid strips: where furniture crossed a grid line, clear those few columns/rows of the strip too
o=np.array(Image.open(sys.argv[1]).convert('RGB')).mean(axis=2)
for y in (68.55,49.55,30.55):
    r=int(py(y))
    for c in range(c0+8,c1-8):
        if o[r-9:r-4,c].min()<235 and o[r+5:r+10,c].min()<235:
            a[r-3:r+4,c][a[r-3:r+4,c].mean(axis=1)>110]=255
# v80 (Cindi pin on F1 v79: "remove this specific circle planter"): the round tree planter between grid 4-5, south of C
yy,xx=np.ogrid[:a.shape[0],:a.shape[1]]
a[(yy-2562)**2+(xx-3412)**2<=104**2]=255
Image.fromarray(a).save(sys.argv[2]); print('ok2')
