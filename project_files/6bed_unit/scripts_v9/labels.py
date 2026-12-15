# exec'd by explode_axon.py at the end: Montserrat component labels with thin leader lines (Cindi asked for annotations, 7 Dec)
import os as _o
_g=D['groups']; X0,Y0,X1,Y1=_g['box']
FS=float(_o.environ.get('LABELFS','17'))
PREF=[None]
def _visible_pt(b,face=None):
    x0,y0,z0,x1,y1,z1=b; best=None; c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])
    P=[]
    for fx in np.linspace(0.08,0.92,9):
        for fy in np.linspace(0.08,0.92,9):
            if face in ('W','E'): P.append([x0 if face=='W' else x1,y0+(y1-y0)*fx,z0+(z1-z0)*fy])
            elif face in ('S','N'): P.append([x0+(x1-x0)*fx,y0 if face=='S' else y1,z0+(z1-z0)*fy])
            else: P.append([x0+(x1-x0)*fx,y0+(y1-y0)*fy,z1])
    for p in P:
        S_=proj([p]); px=topix(S_)[0]; xi=int(np.clip(px[0],0,Wp-1)); yi=int(np.clip(px[1],0,Hp-1))
        if S_[0,2]>=Z[yi,xi]-0.08:
            d=np.linalg.norm(np.array(p)-c) if PREF[0] is None else PREF[0]*S_[0,0]
            if best is None or d<best[0]: best=(d,p)
    return best[1] if best else None
def _pick(layer,face=None,m=None,key=None):
    bs=[o for o in D['boxes'] if o.get('layer')==layer and (face is None or o.get('face')==face) and (m is None or o['m']==m)]
    if not bs: return None
    bs.sort(key=key or (lambda o:-(o['b'][3]-o['b'][0])*(o['b'][4]-o['b'][1])*(o['b'][5]-o['b'][2]+0.01) if face is None else -max(o['b'][3]-o['b'][0],o['b'][4]-o['b'][1])*(o['b'][5]-o['b'][2])))
    for o in bs[:4]:
        p=_visible_pt(o['b'],face if layer not in ('roof','floor','radiant','finish') else None)
        if p: return p
    return None
LBL=[]
def L(text,p,side):
    if p is not None: LBL.append((text,proj([p])[0,:2],side))
WF=_o.environ.get('LABELFACE','W')
L('Corrugated tinted polycarbonate skin',_pick('skin',WF),'L')
L('Window + door frames',_pick('window',WF,'band'),'L')
L('3-ply CLT outer wall',_pick('wallout',WF),'L')
L('4" batt insulation',_pick('batt',WF),'L')
L('3-ply CLT inner wall',_pick('wall',WF,'clt'),'L')
if D.get('meshes'): L('Solar panels, 35° tilt facing south',np.mean(np.array(D['meshes'][0]['v'])[4:],axis=0).tolist(),'R')
L('CLT roof panel',_pick('roof'),'R')
L('CLT partitions + frosted sliding doors',_pick('interior',None,'clt'),'R')
PREF[0]=-1; L('Finish floor: wood + bath tile',_pick('finish'),'R'); PREF[0]=None
PREF[0]=-1; L('Radiant heating panel + PEX loop',_pick('radiant'),'R'); PREF[0]=None
PREF[0]=-1; L('CLT floor panel',_pick('floor',None,'floor'),'R'); PREF[0]=None
if D['deck']:
    from shapely.geometry import Polygon as _P, Point as _Pt
    _pg=_P(D['deck'][0]); _bx=_pg.bounds; _dz=D.get('deckz',0); _c=None; _cen=np.array([_pg.centroid.x,_pg.centroid.y])
    _cands=[]
    for fx in np.linspace(0.05,0.95,19):
        for fy in np.linspace(0.05,0.95,19):
            x_=_bx[0]+(_bx[2]-_bx[0])*fx; y_=_bx[1]+(_bx[3]-_bx[1])*fy
            if not _pg.contains(_Pt(x_,y_)): continue
            S_=proj([[x_,y_,_dz]]); px=topix(S_)[0]; xi=int(np.clip(px[0],0,Wp-1)); yi=int(np.clip(px[1],0,Hp-1))
            if S_[0,2]>=Z[yi,xi]-0.08: _cands.append((-S_[0,0],[x_,y_,_dz]))
    if _cands: L('CLT platform deck on glulam beams',min(_cands)[1],'R')
ORDER=['Solar panels, 35° tilt facing south','CLT roof panel','Corrugated tinted polycarbonate skin','Window + door frames','3-ply CLT outer wall','4" batt insulation',
       '3-ply CLT inner wall','CLT partitions + frosted sliding doors','Finish floor: wood + bath tile','Radiant heating panel + PEX loop','CLT floor panel','CLT platform deck on glulam beams']
if _o.environ.get('LEGEND'):
    from matplotlib.patches import Circle as _Ci
    cx_,cy_=(sx0+sx1)/2,(sy0+sy1)/2; W_=sx1-sx0; R_=0.0095*W_
    byname={t:(a,side) for t,a,side in LBL}
    for n,t in enumerate(ORDER,1):
        if t not in byname: continue
        a,side=byname[t]
        dvec=np.array([-1.0,0.35]) if side=='L' else np.array([1.0,0.35]); dvec/=np.linalg.norm(dvec)
        c=a+dvec*0.045*W_
        ax.plot([a[0],c[0]-dvec[0]*R_],[a[1],c[1]-dvec[1]*R_],color='#1F2328',lw=0.7,zorder=10,clip_on=False)
        ax.plot([a[0]],[a[1]],'o',ms=3.2,color='#1F2328',zorder=10,clip_on=False)
        ax.add_patch(_Ci((c[0],c[1]),R_,fc='white',ec='#1F2328',lw=0.9,zorder=11,clip_on=False))
        ax.text(c[0],c[1],str(n),ha='center',va='center',fontsize=FS*0.8,family='Montserrat Medium',color='#1F2328',zorder=12,clip_on=False)
    # legend block, right of the drawing
    lx=float(_o.environ.get('LEGX','0.80')); ly=float(_o.environ.get('LEGY','0.62')); dy=0.032
    for n,t in enumerate([t for t in ORDER if t in byname],1):
        y_=ly-(n-1)*dy
        fig.text(lx,y_,f"{n}",fontsize=FS,family='Montserrat Medium',color='#1F2328',va='center',ha='right')
        fig.text(lx+0.012,y_,t,fontsize=FS,family='Montserrat Medium',color='#1F2328',va='center',ha='left')
else:
    # columns: stack labels on each side, ordered by anchor height, evenly spaced over the drawing height
    x_l=sx0-0.02*(sx1-sx0); x_r=sx1+0.02*(sx1-sx0)
    for side in 'LR':
        it=sorted([l for l in LBL if l[2]==side],key=lambda l:-l[1][1])
        if not it: continue
        top=max(l[1][1] for l in it); bot=min(l[1][1] for l in it)
        n=len(it); ys=[top-(top-bot)*k/(max(n-1,1)) for k in range(n)] if n>1 else [it[0][1][1]]
        for (t,a,_),yy in zip(it,ys):
            xt=x_l if side=='L' else x_r
            knee=xt+(0.03*(sx1-sx0) if side=='L' else -0.03*(sx1-sx0))
            ax.plot([a[0],knee,xt],[a[1],yy,yy],color='#1F2328',lw=0.7,zorder=10,clip_on=False)
            ax.plot([a[0]],[a[1]],'o',ms=3.2,color='#1F2328',zorder=10,clip_on=False)
            ax.text(xt+(-0.006 if side=='L' else 0.006)*(sx1-sx0),yy,t,ha='right' if side=='L' else 'left',va='center',fontsize=FS,family='Montserrat Medium',color='#1F2328',zorder=10,clip_on=False)
    