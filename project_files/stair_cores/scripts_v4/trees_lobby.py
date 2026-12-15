# v82 (Cindi 7 Dec): "add the positions of the trees, just a simple circle" + F1 pin "also add lobby here".
# Trunk positions from repo data/trunk_cuts9.pkl (Hostel_Whole_Building_v9 layer 09 TREES sliced per floor).
# F1: Trees A/B/C + existing trees inside the ruin footprint (court trees 2 + 4 already show as planters, court tree 3's planter was removed
# at her request so it is left out). F2-F5: Trees A/B/C on every floor. Simple thin grey circle: 1 ft radius on F1, the trunk's own radius at that floor on F2-F5.
# usage: python3 trees_lobby.py TRUNK_PKL OUT_DIR F1.png F2.png F3.png F4.png F5.png
import sys, pickle, numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib import font_manager as fm
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
TC=pickle.load(open(sys.argv[1],'rb')); OUT=sys.argv[2]; SRC=sys.argv[3:8]
X0,X1,Y0,Y1=783,966,-25,100; R=1.0; GREY='#8B9097'
ABC=('Tree A','Tree B','Tree C')
for f,src in enumerate(SRC,1):
    a=np.array(Image.open(src).convert('RGB'))
    fig=plt.figure(figsize=(34,22),dpi=200); fig.figimage(a,0,0,zorder=0)
    _pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph]); ax.patch.set_alpha(0); ax.set_zorder(5)
    ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.axis('off')
    pts=[]
    for n,x,y,r in TC[0 if f==1 else 12*(f-1)]:
        if n in ABC: pts.append((x,y,R if f==1 else r))
        elif f==1 and n.startswith('existing') and 795.5<x<955.5 and -11.45<y<87.55: pts.append((x,y,R))
    # F2-F5: the floor's own trunk size + the same circle as the v78 bridge trunks, so where one is already drawn they coincide
    for x,y,rr in pts: ax.add_patch(Circle((x,y),rr,fc='none' if f==1 else 'white',ec=GREY,lw=0.8 if f==1 else 0.6*0.81))
    if f==1: ax.text(875.5,42.0,'LOBBY',ha='center',va='center',fontsize=15,family='Montserrat Medium',color='#1F2328')
    fig.canvas.draw(); Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3]).save(f'{OUT}/Floor_{f}_Plan_v82.png'); plt.close(fig)
    print('ok',f,len(pts))
