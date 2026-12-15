# v80 plans: v79 (stair core glass) + F1 cafe furniture + one round planter removed (Cindi pins on F1 v79)
# + scale bar and north arrow taken from the midterm floor plans (04_floor_plans/midterm_plans/Hostel_First_Floor_Plan_v2.pdf,
# same 6800x4400 sheet and 1/16" scale, pasted at the same sheet position) replacing the v78 ones.
# usage: python3 make_v80.py V79_DIR MIDTERM_RENDER_400DPI.png OUT_DIR   (F1 cafe edit: run clear_cafe.py first -> F1 v80 input)
import sys, numpy as np
from PIL import Image
V79,MT,OUT=sys.argv[1:4]
mt=np.array(Image.open(MT).convert('RGB'))
bx0,by0,bx1,by1=1330,3700,2830,3890                       # midterm scale bar + north arrow block (sheet px)
blk=mt[by0:by1,bx0:bx1].copy(); L=blk.mean(axis=2)
for gc in (1397,2147,2647):                                # midterm grid lines running through the block
    s=slice(gc-4-bx0,gc+5-bx0); sub=blk[:,s]; sub[sub.mean(axis=2)>150]=255
def py(y): return 4400-(682+(y+25)*25)
def px(x): return 1112.5+(x-783)*25
floors={f:np.array(Image.open(f'{V79}/Floor_{f}_Plan_v79.png').convert('RGB')) for f in range(1,6)}
f1=np.array(Image.open(f'{OUT}/Floor_1_Plan_v80_cafe.png').convert('RGB'))
# F1 cafe: rebuild the grid-line strips with the lightest pixel over all five floors (the grid is identical on every floor)
c0,c1=int(px(795.5))+4,int(px(825.5))-4
# redraw the three grid lines through the cafe exactly as floor_plan_v78.py + style_v78.py draw them (lw 0.45*0.81, same dashes)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
for y in (68.55,49.55,30.55): r=int(py(y)); _s=f1[r-4:r+5,c0:c1]; _s[_s.mean(axis=2)>110]=255
fig=plt.figure(figsize=(34,22),dpi=200); fig.figimage(f1,0,0,zorder=0)
X0,X1,Y0,Y1=783,966,-25,100; _pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22
ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph]); ax.patch.set_alpha(0); ax.set_zorder(5)
ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
clip=Rectangle((795.5+0.2,-30),30-0.4,200,transform=ax.transData)
for y in (68.55,49.55,30.55):
    l,=ax.plot([X0+3.2,X1-3.2],[y,y],color='#B8BCC1',lw=0.45,ls=(0,(14,3,2,3)),zorder=0.5); l.set_linewidth(0.45*0.81); l.set_clip_path(clip)
fig.canvas.draw(); f1=np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy(); plt.close(fig)
floors[1]=f1
for f,a in floors.items():
    a=a.copy()
    a[3820:4250,4850:5800]=255; a[3900:4200,6200:6600]=255  # v78 scale bar + north arrow
    reg=a[by0:by1,bx0:bx1]; m=blk.mean(axis=2)<250; reg[m]=blk[m]
    Image.fromarray(a).save(f'{OUT}/Floor_{f}_Plan_v80.png'); print('ok',f)
