# v4: Floor_5_Plan_v98.png (her original plan: shadow backdrop, tree rings, furniture, doors) + RCP overlay (fixtures only, no legend);
# title "Floor 5 Plan" replaced by "Floor 5 Reflected Ceiling Plan" in the same Montserrat Medium 48 pt.
# usage: python3 overlay_v4.py Floor_5_Plan_v98.png Floor_5_RCP_overlay_v4.png title.png OUT.png
import sys
from PIL import Image
base=Image.open(sys.argv[1]).convert('RGBA'); ov=Image.open(sys.argv[2]).convert('RGBA'); tt=Image.open(sys.argv[3]).convert('RGBA')
base.paste((255,255,255,255),(0,150,3000,520))
base.alpha_composite(tt); base.alpha_composite(ov)
base.convert('RGB').save(sys.argv[4]); print('ok')
