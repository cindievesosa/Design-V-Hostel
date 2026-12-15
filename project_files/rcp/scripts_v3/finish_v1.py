# RCP finish (v1, v2): paste the midterm scale bar + north arrow block from Floor_5_Plan_v93.png (same sheet position as plans v80+),
# then run the v93 8-bed L-wall patch (stair_cores/scripts_v7/f5_8bed_wall.py) on the result.
# usage: python3 finish_v1.py RAW.png Floor_5_Plan_v93.png OUT.png
import sys, numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB')); p=np.array(Image.open(sys.argv[2]).convert('RGB'))
bx0,by0,bx1,by1=1330,3700,2830,3890
a[by0:by1,bx0:bx1]=p[by0:by1,bx0:bx1]
Image.fromarray(a).save(sys.argv[3]); print('ok')
