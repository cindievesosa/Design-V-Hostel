import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from PIL import Image
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, Polygon as P
fm.fontManager.addfont('/root/.fonts/montserrat-latin-500-normal.ttf')
MF='Montserrat Medium'
YA=float(__import__('sys').argv[1]); XB=float(__import__('sys').argv[2]); OUT=__import__('sys').argv[3]
def px(x,y): return 1112.5+(x-783)*25, 3718-(y+25)*25
X0,X1,Y0,Y1=783,968,-24,100
fig=plt.figure(figsize=(34,22),dpi=100)
fig.text(0.04,0.93,'Section Cut Key',fontfamily=MF,fontsize=44,color='#1F2328')
INK='#1F2328'; RED='#B86A55'
for i,(fl,lab) in enumerate([(1,'Floor 1'),(4,'Floor 4')]):
    im=np.asarray(Image.open(f'/mnt/project-files/floor_plans_v1/Floor_{fl}_Plan_v76.png').convert('RGB'))
    ax=fig.add_axes([0.03+i*0.485,0.12,0.455,0.72]); ax.axis('off')
    (a,b),(c,d)=px(X0,Y1),px(X1,Y0)
    ax.imshow(im[int(b):int(d),int(a):int(c)],extent=[X0,X1,Y0,Y1])
    ax.set_xlim(X0-6,X1+6); ax.set_ylim(Y0-6,Y1+6)
    ax.text(X0,Y1+4,lab,fontfamily=MF,fontsize=26,color='#4E5661')
    # section A (long) y=YA, looking -y
    ax.plot([786,965],[YA,YA],color=RED,lw=3.2,dashes=(14,4,3,4),zorder=5)
    for xe in (786,965):
        ax.add_patch(Circle((xe,YA),3.4,fc='white',ec=INK,lw=2.2,zorder=6))
        ax.text(xe,YA,'A',ha='center',va='center',fontfamily=MF,fontsize=20,zorder=7,color=INK)
        ax.add_patch(P([[xe-3.4,YA],[xe+3.4,YA],[xe,YA-7.5]],fc=INK,ec=INK,zorder=5.5))
    ax.plot([XB,XB],[-21,96],color=RED,lw=3.2,dashes=(14,4,3,4),zorder=5)
    for ye in (-21,96):
        ax.add_patch(Circle((XB,ye),3.4,fc='white',ec=INK,lw=2.2,zorder=6))
        ax.text(XB,ye,'B',ha='center',va='center',fontfamily=MF,fontsize=20,zorder=7,color=INK)
        ax.add_patch(P([[XB,ye-3.4],[XB,ye+3.4],[XB+7.5,ye]],fc=INK,ec=INK,zorder=5.5))
fig.savefig(OUT,dpi=100,facecolor='white')
