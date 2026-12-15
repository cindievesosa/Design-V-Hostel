# Place plan-view people on Floor_1_Plan_v92 at true scale (25 px per ft = 82.02 px per m).
# v2: white-filled silhouettes, inner lines -70%, outer outline -20% (reweight_v2.rebuild).
# usage: python3 populate_f1_v2.py plan_in.png figures_root(v1 split figures) out.png
import pymupdf, sys, os, glob, tempfile
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from reweight_v2 import rebuild
V1_PX=1.4   # effective line weight of the v1 plan figures, in plan pixels; v2 = outer 80%, inner 30% of this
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
    S=4
    base=max(d.get('width') or 0 for d in pymupdf.open(f)[0].get_drawings())
    wscale=V1_PX/(base*DPI/72)
    tmp=tempfile.mktemp(suffix='.pdf'); rebuild(f,tmp,None,wscale)
    p=pymupdf.open(tmp)[0].get_pixmap(matrix=pymupdf.Matrix(S*DPI/72,S*DPI/72),alpha=True)
    big=Image.frombytes('RGBA',(p.w,p.h),p.samples)
    im=big.resize((max(1,big.width//S),max(1,big.height//S)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
    cx,cy=px(x,y)
    plan.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
plan.convert('RGB').save(outp); print('ok',len(PLACE),'figures')
