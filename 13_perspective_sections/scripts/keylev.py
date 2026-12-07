import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, sys
from PIL import Image
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, Polygon as P
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf',): fm.fontManager.addfont(f)
MF='Montserrat Medium'; YA,XB,OUT=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
def px(x,y): return 1112.5+(x-783)*25, 3718-(y+25)*25
X0,X1,Y0,Y1=776,968,-27,104
fig=plt.figure(figsize=(34,22),dpi=100)
fig.text(0.03,0.955,'Section Cuts by Level',fontfamily=MF,fontsize=40,color='#1F2328')
INK='#1F2328'; RED='#B86A55'
pos=[(0,0),(1,0),(2,0),(0,1),(1,1)]
for fl,(c,r) in zip(range(1,6),pos):
    import glob,re; fs=glob.glob(f'/mnt/project-files/floor_plans_v1/Floor_{fl}_Plan_v*.png'); fs=[f for f in fs if re.search(r'_v\d+\.png$',f)]; f_=max(fs,key=lambda f:int(re.search(r'_v(\d+)\.png$',f).group(1))); print(f_)
    im=np.asarray(Image.open(f_).convert('RGB'))
    ax=fig.add_axes([0.01+c*0.33,0.49-r*0.465,0.32,0.43]); ax.axis('off')
    (a,b),(cc,d)=px(X0,Y1),px(X1,Y0)
    ax.imshow(im[int(b):int(d),int(a):int(cc)],extent=[X0,X1,Y0,Y1])
    ax.set_xlim(X0-6,X1+6); ax.set_ylim(Y0-6,Y1+8)
    ax.text(X0,Y1+5,f'Floor {fl}',fontfamily=MF,fontsize=24,color='#4E5661')
    ax.plot([786,965],[YA,YA],color=RED,lw=2.6,dashes=(12,4,3,4),zorder=5)
    for xe in (786,965):
        ax.add_patch(Circle((xe,YA),3.6,fc='white',ec=INK,lw=1.8,zorder=6)); ax.text(xe,YA,'A',ha='center',va='center',fontfamily=MF,fontsize=15,zorder=7)
        ax.add_patch(P([[xe-3.6,YA],[xe+3.6,YA],[xe,YA-7.5]],fc=INK,ec=INK,zorder=5.5))
    ax.plot([XB,XB],[-21,98],color=RED,lw=2.6,dashes=(12,4,3,4),zorder=5)
    for ye in (-21,98):
        ax.add_patch(Circle((XB,ye),3.6,fc='white',ec=INK,lw=1.8,zorder=6)); ax.text(XB,ye,'B',ha='center',va='center',fontfamily=MF,fontsize=15,zorder=7)
        ax.add_patch(P([[XB,ye-3.6],[XB,ye+3.6],[XB+7.5,ye]],fc=INK,ec=INK,zorder=5.5))
fig.savefig(OUT,dpi=100,facecolor='white')
