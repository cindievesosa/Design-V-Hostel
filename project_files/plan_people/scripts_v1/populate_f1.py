# Place plan-view people on Floor_1_Plan_v92 at true scale (25 px per ft = 82.02 px per m).
# usage: python3 populate_f1.py plan_in.png figures_root out.png
import pymupdf, sys, os, glob
from PIL import Image, ImageFilter
INK=5   # ink growth in 4x pixels (about 0.6 px at plan scale)
src,root,outp=sys.argv[1:4]
X0,X1,Y0=783,966,-25
pw=(X1-X0)/8/34; LEFT=(1-pw)/2*34*200; BOT=0.155*22*200
def px(x,y): return (LEFT+(x-X0)*25, 4400-(BOT+(y-Y0)*25))
PX_PER_M=25/0.3048
DPI=PX_PER_M/(2/2.54)          # figure PDFs are 1:50 (1 m = 2 cm)
# (file stem, plan x ft, plan y ft, rotation deg CCW; figures face/walk toward the top of their file)
PLACE=[
 ('SA-MixedSet_plan_17_two_people_passing', 868.0, 59.2, -90),   # main east-west walk, lobby north side
 ('SA-Pack01_plan_14_walking_with_backpack', 899.0, 58.6, -90),   # main walk heading east
 ('SA-MixedSet_plan_13_walking_on_phone',    812.2, 46.0, 180),   # west walk heading south
 ('SA-PeopleMix_plan_08_standing_on_phone',  861.0, 44.5, 20),    # lobby
 ('SA-PeopleMix_plan_15_holding_phone',      876.0, 37.5, 160),   # lobby, near the desk zone
 ('SA-PeopleMix_plan_13_sitting_on_floor_reading', 950.0, 83.5, 0), # library, clear of the stair and label
 ('SA-Pack02_plan_11_two_kids_playing',      940.5, 47.0, 30),    # east wing among the trees
 ('SA-Pack02_plan_08_running',               946.7, 30.0, 180),   # long east walk heading south
]
plan=Image.open(src).convert('RGBA')
for stem,x,y,rot in PLACE:
    f=glob.glob(os.path.join(root,'plan','*',stem+'.pdf'))[0]
    S=4  # render 4x, thicken the ink so it reads at 1/8" = 1'-0", then scale down
    p=pymupdf.open(f)[0].get_pixmap(matrix=pymupdf.Matrix(S*DPI/72,S*DPI/72),alpha=True)
    big=Image.frombytes('RGBA',(p.w,p.h),p.samples)
    a=big.getchannel('A'); lum=big.convert('L')
    ink=Image.eval(Image.merge('LA',(lum,a)).convert('L'),lambda v:0)  # placeholder
    import numpy as np
    A=np.asarray(a); L=np.asarray(lum)
    inkm=Image.fromarray(((A>40)&(L<140)).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(INK))
    body=Image.new('RGBA',big.size,(255,255,255,0)); body.putalpha(a)       # keep white body fills
    blk=Image.new('RGBA',big.size,(25,25,25,255)); body.paste(blk,(0,0),inkm)
    im=body.resize((max(1,big.width//S),max(1,big.height//S)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
    cx,cy=px(x,y)
    plan.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
plan.convert('RGB').save(outp); print('ok',len(PLACE),'figures')
