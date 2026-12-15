# midterm-style scale bar (as on the v80+ floor plans) redrawn for 1/2" = 1'-0", + the midterm north arrow (raster from the v90 sheet)
_bx=0.55; _by=0.052; _Z=float(__import__('os').environ.get('ZOOM','8')); _u=_Z/8/34; _bh=27/4400
sa=fig.add_axes([_bx,_by,8*_u,_bh]); sa.set_xlim(0,8); sa.set_ylim(0,1); sa.axis('off')
for _a,_b,_f in ((0,1,1),(1,2,0),(2,4,1),(4,8,0)): sa.add_patch(Rectangle((_a,0),_b-_a,1,fc='#1F2A26' if _f else 'white',ec='#1F2A26',lw=1.4,clip_on=False))
for _v in (0,1,2,4,8): fig.text(_bx+_v*_u,_by+_bh+0.008,str(_v),fontsize=15,family='Montserrat Medium',color='#1F2328',ha='center',va='bottom')
fig.text(_bx+8*_u+0.012,_by+_bh/2,'FEET',fontsize=15,family='Montserrat Medium',color='#1F2328',ha='left',va='center')
fig.text(_bx,_by-0.012,('1/2"=1\'' if _Z==8 else '3/8"=1\''),fontsize=15,family='Montserrat Medium',color='#1F2328',ha='left',va='top')
from PIL import Image as _PI
_na=np.asarray(_PI.open('/tmp/work/ada/mt_north.png').convert('RGB')).astype(float)/255
_nx=_bx+8*_u+0.075; _dpi=int(__import__('os').environ.get('DPI','100')); _im=_PI.open('/tmp/work/ada/mt_north.png').convert('RGB')
_im=_im.resize((max(1,_im.width*_dpi//200),max(1,_im.height*_dpi//200)),_PI.LANCZOS)
fig.figimage(np.asarray(_im),xo=int(_nx*34*_dpi),yo=int((_by-0.022)*22*_dpi),zorder=20)
