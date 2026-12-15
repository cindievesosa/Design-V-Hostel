# v81 F4 (Cindi pin on v80: "fix this line, it's not supposed to cause a thermal break"): the hatched strip at the WC partition of the
# 4-bed unit by grid 6 ran out through the unit's south wall + polycarbonate skin into the bridge. Partition now stops at the wall;
# wall lines and skin run through unbroken.  usage: python3 fix_f4_wall.py IN.png OUT.png
import sys, numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB'))
C0,C1=3906,3916
a[1842:1862,C0:C1]=a[1835,C0:C1]                 # inside the partition: plain solid partition like above
a[1861:1884,C0:C1]=a[1861:1884,C0-30:C1-30]      # wall + skin wave (15 px period) copied from 2 waves west
a[1884:1898,C0:C1]=a[1884:1898,C0-41:C1-41]      # bridge boards (~13.7 px spacing) from 3 boards west
Image.fromarray(a).save(sys.argv[2]); print('ok')
