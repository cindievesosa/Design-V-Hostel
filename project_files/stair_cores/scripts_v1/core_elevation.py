# v1: east elevation (grid C face, y=30.55, looking +y) of both fire stair cores with the full-height Frost Blue curtain wall,
# switchback stairs seen through the glass. Same sheet + line language as the v78 plans. 34x22 sheet, 1/4" = 1'-0"
# (1/8" = 1'-0" printed at 11x17).  usage: python3 core_elevation.py OUT.png
import sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib import font_manager as fm
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
K='#1F2328'; FL='#4E5661'; CORE='#E2E4E7'; BACK='#F1F2F4'; SOFF='#C9CED5'; FROST='#C2D1DC'; GRID='#B8BCC1'
OL=1.3; TW=0.5; TOP=60.0; LEVELS=[0,12,24,36,48]; SLAB=0.67
# (elevator x0,x1, stair x0,x1, grid x) in plan feet; elevators sit beside each stair, flush with grid C
CORES=[dict(el=(829.0,835.5),st=(835.5,844.9),gx=845.5,gn='3'),dict(el=(915.5,925.5),st=(906.1,915.5),gx=905.5,gn='6')]
GAP=14.0                                   # drawn gap between the two cores (ft)
S=1/4/34                                   # fig fraction per ft (width); height uses 1/4/22
fig=plt.figure(figsize=(34,22))
W0=CORES[0]['el'][0]-2; W1=CORES[0]['gx']+2
E0=CORES[1]['gx']-2;   E1=CORES[1]['el'][1]+2
tot=(W1-W0)+GAP+(E1-E0); left=(1-tot*S)/2; bot=0.17
def panel(x0,x1,off):
    ax=fig.add_axes([left+off*S,bot,(x1-x0)*S,(TOP+8)/4/22]); ax.set_xlim(x0,x1); ax.set_ylim(-2,TOP+6)
    ax.set_aspect('equal'); ax.axis('off'); return ax
def R(ax,x0,y0,x1,y1,**k): ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,**k))
def L(ax,xs,ys,**k): ax.plot(xs,ys,solid_capstyle='butt',**k)
for c,(x0,x1,off) in zip(CORES,((W0,W1,0),(E0,E1,(W1-W0)+GAP))):
    ax=panel(x0,x1,off)
    # grid line + bubble (as the plans)
    L(ax,[c['gx']]*2,[-1.5,TOP+2.2],color=GRID,lw=0.45,ls=(0,(12,3,2,3)),zorder=0.5)
    ax.add_patch(Circle((c['gx'],TOP+3.8),1.6,fc='white',ec=GRID,lw=0.45,zorder=0.6))
    ax.text(c['gx'],TOP+3.8,c['gn'],ha='center',va='center',fontsize=13,family='Montserrat Medium',color='#8B9097')
    # floor levels: faint dashed reference lines
    for z in LEVELS+[TOP]: L(ax,[x0+0.5,x1-0.5],[z,z],color=GRID,lw=0.45,ls=(0,(6,4)),zorder=0.4)
    # elevator shaft: solid concrete
    e0,e1=c['el']; R(ax,e0,0,e1,TOP,fc=CORE,ec='none',zorder=2)
    s0,s1=c['st']; g0,g1=s0+TW,s1-TW
    R(ax,s0,0,g0,TOP,fc=CORE,ec='none',zorder=2); R(ax,g1,0,s1,TOP,fc=CORE,ec='none',zorder=2)   # jamb returns
    R(ax,g0,TOP-SLAB,g1,TOP,fc=CORE,ec='none',zorder=2)                                        # roof slab edge
    # one merged outline round the whole core (elevator + stair), plus the opening
    a,b=min(e0,s0),max(e1,s1)
    R(ax,a,0,b,TOP,fc='none',ec=K,lw=OL,zorder=6,joinstyle='miter')
    L(ax,[e1 if e1<=s0+0.01 else e0]*2,[0,TOP],color=K,lw=0.6,zorder=6)                        # shaft / stair joint
    # ---- inside the core, behind the glass
    R(ax,g0,0,g1,TOP-SLAB,fc=BACK,ec='none',zorder=1)                                          # back wall
    mid=(g0+g1)/2; rA=(g0+0.1,mid-0.25); rB=(mid+0.25,g1-0.1)
    if s0>875: rA,rB=rB,rA                 # east core is the mirror: the up run is on the right
    for Lv in LEVELS:
        top=Lv+12
        # near (glass-side) floor landing slab
        if Lv>0: R(ax,g0,Lv-SLAB,g1,Lv,fc='white',ec=K,lw=0.6,zorder=3)
        # far half landing, visible over the up run
        R(ax,rA[0],Lv+6-SLAB,rA[1],Lv+6,fc='white',ec=FL,lw=0.45,zorder=2.6)
        # up run (risers face the glass): white treads with nosing lines, solid stringers
        R(ax,rA[0],Lv,rA[1],Lv+6,fc='white',ec='none',zorder=2.5)
        for i in range(1,13): L(ax,[rA[0],rA[1]],[Lv+i*0.5]*2,color=K,lw=0.45,zorder=2.7)
        for xs in rA: L(ax,[xs,xs],[Lv,Lv+6],color=K,lw=0.8,zorder=2.8)
        # return run (rises back toward the glass): soffit seen from below
        if top<=TOP:
            R(ax,rB[0],Lv+6-SLAB-0.3,rB[1],top-SLAB,fc=SOFF,ec=K,lw=0.55,zorder=2.5)
            # handrail at 3'-0" over the treads of the return run
            L(ax,[rB[0]+0.05,rB[1]-0.05],[top-SLAB+0.02]*2,color=K,lw=0.4,zorder=2.9)
        # guard + handrail along the well on the up run
        L(ax,[rA[1]-0.18]*2,[Lv+3,Lv+9],color=K,lw=0.45,zorder=2.75)
    # ---- curtain wall: Frost Blue glass, mullions at 2 bays (centre one in front of the stair well), transoms every 6 ft (floor + half landing)
    R(ax,g0,0,g1,TOP-SLAB,fc=FROST,ec='none',alpha=0.30,zorder=4)
    m=1.875/12*1.6
    for i in range(3):
        x=g0+(g1-g0)*i/2; x=min(max(x,g0+m/2),g1-m/2)
        R(ax,x-m/2,0,x+m/2,TOP-SLAB,fc='white',ec=K,lw=0.45,zorder=5)
    for z in range(6,60,6):
        zz=z-SLAB/2 if z%12==0 else z
        R(ax,g0,zz-m/2,g1,zz+m/2,fc='white',ec=K,lw=0.45,zorder=5)
    R(ax,g0,0,g1,m,fc='white',ec=K,lw=0.45,zorder=5)
    L(ax,[g0,g0],[0,TOP-SLAB],color=K,lw=0.8,zorder=6); L(ax,[g1,g1],[0,TOP-SLAB],color=K,lw=0.8,zorder=6)
    # ground line
    L(ax,[x0+0.3,x1-0.3],[0,0],color=K,lw=2.2,zorder=7)
fig.text(0.045,0.925,"Stair Core East Elevation",fontsize=48,family='Montserrat Medium',color=K,va='center')
_bx=0.72; _by=0.075; _u=1/4/34
sa=fig.add_axes([_bx,_by,16*_u,0.012]); sa.set_xlim(0,16); sa.set_ylim(0,1); sa.axis('off')
for _a,_b,_f in ((0,2,1),(2,4,0),(4,8,1),(8,16,0)): sa.add_patch(Rectangle((_a,0),_b-_a,1,fc=K if _f else 'white',ec=K,lw=1.0,clip_on=False))
for _v in (0,4,8,16): fig.text(_bx+_v*_u,_by-0.012,f"{_v}'",fontsize=16,family='Montserrat Medium',ha='center',va='top')
fig.text(_bx,_by+0.03,'SCALE 1/8" = 1\'-0"',fontsize=16,family='Montserrat',weight='bold',va='bottom')
fig.savefig(sys.argv[1],dpi=200,facecolor='white'); print('ok')
