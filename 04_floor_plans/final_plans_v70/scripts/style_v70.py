# v42 post-process: no text on the plan, cool palette remap for the F1/F2 room scripts, line weights for the 34x22 sheet, title + scale + north
import matplotlib.colors as _mc
from matplotlib.patches import Ellipse as _El
for _t in list(ax.texts): _t.remove()
def _is(c,h): return _mc.to_hex(c)==h.lower()
from matplotlib.patches import Polygon as _Pg
def _ctr(p):
    try:
        bb=p.get_window_extent(); inv=ax.transData.inverted(); (x0,y0),(x1,y1)=inv.transform([[bb.x0,bb.y0],[bb.x1,bb.y1]]); return (x0+x1)/2,(y0+y1)/2
    except Exception: return None
def _inb(c,b): return c is not None and b[0]<=c[0]<=b[2] and b[1]<=c[1]<=b[3]
K103=(795.5,-11.5,826.0,7.0); GYM=(795.0,68.0,827.0,88.5); HK=(925.0,-12.0,956.0,10.0); JAN=(795.5,60.6,801.5,68.5)
def _wood(p,z):
    """interior wood furniture (F1/F2): tables, counters, benches, desks, stools, chairs, planter seats, open shelving.
    NOT wood: plants (polygons), soil, sanitary fixtures (ellipses), small circles, tall cut equipment (z 6.3: fridges, lockers,
    washers, treadmills, racks), cooktops/sinks (z>=6.35), the stainless commercial kitchen 103, gym mats + locker shower pans (z 6.1), housekeeping carts, janitor mop sink."""
    if not (5.99<=z<6.3): return False
    if isinstance(p,Circle): return abs(z-6.2)<0.005 and p.get_radius()>0.4
    if isinstance(p,(_El,_Pg)): return False
    c=_ctr(p)
    if FLOOR=='F1' and _inb(c,K103): return False
    if FLOOR=='F2' and _inb(c,GYM) and abs(z-6.1)<0.005: return False
    if FLOOR=='F2' and _inb(c,HK) and isinstance(p,FancyBboxPatch): return False
    if FLOOR=='F2' and _inb(c,JAN): return False   # mop sink
    if isinstance(p,Circle): return abs(z-6.2)<0.005 and p.get_radius()>0.4
    if isinstance(p,PathPatch) and z<6.04: return False
    return True
fig.canvas.draw()
for _p in ax.patches:
    z=_p.get_zorder(); fc=_p.get_facecolor()
    if fc[3]>0 and _is(fc,'#1F2328') or (fc[3]>0 and _is(fc,K) and z>=7.9 and FLOOR in ('F1','F2')):
        if z>=7.9: _p.set_facecolor('#1F2328'); _p.set_edgecolor('#1F2328')
        elif 6.4<z<6.6: _p.set_facecolor('#8B9097'); _p.set_edgecolor('#8B9097')
        elif 3.9<z<4.1: _p.set_facecolor(COLW)
    if fc[3]>0 and _is(fc,'#8f8f8f'): _p.set_facecolor('#A7B0B8')
    if FLOOR in ('F1','F2') and fc[3]>0 and _is(fc,'#ffffff') and _p.get_gid()!='soft' and _wood(_p,z):
        _p.set_facecolor(FW)
    _p.set_linewidth(_p.get_linewidth()*0.81)
# v47 (Cindi): room/unit interiors = light grey lines, no fill; black-filled cut partitions + door arcs stay
LG='#A9AEB5'
from matplotlib.patches import Arc as _Arc
for _p in ax.patches:
    z=_p.get_zorder()
    if not (5.85<=z<6.62) or isinstance(_p,_Arc): continue
    fc=_p.get_facecolor()
    if fc[3]>0 and (_is(fc,'#1F2328') or _is(fc,'#111111') or _is(fc,K)): continue
    if fc[3]>0: _p.set_facecolor('white')
    _p.set_edgecolor(LG)
for _l in ax.lines:
    if 5.85<=_l.get_zorder()<6.62: _l.set_color(LG)
for _c in ax.collections:
    if 5.85<=_c.get_zorder()<6.62:
        try: _c.set_edgecolor(LG)
        except Exception: pass
for _l in ax.lines:
    if _is(_l.get_color(),'#ffffff') and 9.6<_l.get_zorder()<9.8: _l.set_color('#E4E0D9')
    _l.set_linewidth(_l.get_linewidth()*0.81)
for _c in ax.collections:
    try: _c.set_linewidths(np.asarray(_c.get_linewidths())*0.81)
    except Exception: pass
# title (midterm sheet-title style), scale bar + north arrow
from matplotlib import font_manager as _fm
for _f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): _fm.fontManager.addfont(_f)
fig.text(0.045,0.925,f"Floor {FLOOR[1]} Plan",fontsize=48,family='Montserrat Medium',color='#1F2328',va='center')
_bx=0.72; _by=0.075; _u=1/8/34          # fig fraction per foot
sa=fig.add_axes([_bx,_by,32*_u,0.012]); sa.set_xlim(0,32); sa.set_ylim(0,1); sa.axis('off')
for _a,_b,_f in ((0,4,1),(4,8,0),(8,16,1),(16,32,0)): sa.add_patch(Rectangle((_a,0),_b-_a,1,fc='#1F2328' if _f else 'white',ec='#1F2328',lw=1.0,clip_on=False))
for _v in (0,8,16,32): fig.text(_bx+_v*_u,_by-0.012,f"{_v}'",fontsize=16,family='Montserrat Medium',ha='center',va='top')
fig.text(_bx,_by+0.03,'SCALE 1/16" = 1\'-0"',fontsize=16,family='Montserrat',weight='bold',va='bottom')
# north: true north is ~29 deg counter-clockwise from plan +x (island axis = +x, Manhattan = +y)
# v52 (Cindi): north arrow = the site plan's arrow (shaft + split head, black/white, bold N, no circle), same 36 deg angle
na=fig.add_axes([0.915,0.045,0.07*22/34,0.07]); na.set_xlim(0,680); na.set_ylim(520,0); na.set_aspect('equal'); na.axis('off')
na.plot([85,285],[462,320],color='#1F2328',lw=2.0,solid_capstyle='butt')
na.add_patch(MPoly([(472,178),(245,270),(285,320)],closed=True,fc='#1F2328',ec='#1F2328',lw=1.2,joinstyle='miter'))
na.add_patch(MPoly([(472,178),(315,367),(285,320)],closed=True,fc='white',ec='#1F2328',lw=1.6,joinstyle='miter'))
na.text(562,115,'N',fontsize=22,family='Montserrat',weight='bold',color='#1F2328',ha='center',va='center',clip_on=False)
# v49 (Cindi): grid bubbles, numbers 1-8 on the x lines, letters A-F on the y lines, same grey + line weight as the grid
from matplotlib.patches import Circle as _GC
_r=1.6; _glw=0.45*0.81
for _i,_x in enumerate(GX):
    for _yc in (Y1-3.2+_r,):
        ax.add_patch(_GC((_x,_yc),_r,fc='white',ec='#B8BCC1',lw=_glw,zorder=0.6))
        ax.text(_x,_yc,str(_i+1),ha='center',va='center',fontsize=13,family='Montserrat Medium',color='#8B9097',zorder=0.7)
for _j,_y in enumerate(GY):
    for _xc in (X0+3.2-_r,):
        ax.add_patch(_GC((_xc,_y),_r,fc='white',ec='#B8BCC1',lw=_glw,zorder=0.6))
        ax.text(_xc,_y,'ABCDEF'[_j],ha='center',va='center',fontsize=13,family='Montserrat Medium',color='#8B9097',zorder=0.7)

# v53 (Cindi): timber beams under this floor (from Hostel_Whole_Building_v9 layer 02), dashed, a little darker than the grid
import pickle as _pk
_BEAMS=[]
for _b in _pk.load(open(HERE+'data/struct9.pkl','rb')):
    if not _b[6].startswith('02 STRUCTURE (') or abs(_b[5]-LV)>0.1 or _b[5]-_b[2]>3 or max(_b[3]-_b[0],_b[4]-_b[1])<3: continue
    ax.add_patch(Rectangle((_b[0],_b[1]),_b[3]-_b[0],_b[4]-_b[1],fc='#DDD1BF',ec='none',lw=0,zorder=1.9))   # v54: twice as dark as the deck #EEE8DF, under the bridges
    _BEAMS.append(_b)
# v56 (Cindi: "keep the dash line, make it double as dark, add a grainy texture"): grain speckle inside each beam + dashed outline
# twice as dark as the v53 dash #8B9097 (Charcoal #33383F); all still under the bridges (deck zorder 2)
import numpy as _np
_rng=_np.random.default_rng(7)
_gx=[];_gy=[];_gc=[]
for _b in _BEAMS:
    _w=_b[3]-_b[0]; _h=_b[4]-_b[1]; _n=int(_w*_h*60)
    _gx.append(_b[0]+_rng.random(_n)*_w); _gy.append(_b[1]+_rng.random(_n)*_h)
    _gc.append(_rng.random(_n))
if _BEAMS:
    _gx=_np.concatenate(_gx); _gy=_np.concatenate(_gy); _gc=_np.concatenate(_gc)
    _dark=_gc<0.6
    ax.scatter(_gx[_dark],_gy[_dark],s=0.35,c='#B5A386',lw=0,alpha=0.65,zorder=1.92,rasterized=True)
    ax.scatter(_gx[~_dark],_gy[~_dark],s=0.35,c='#F3EEE6',lw=0,alpha=0.6,zorder=1.92,rasterized=True)
for _b in _BEAMS:
    ax.add_patch(Rectangle((_b[0],_b[1]),_b[3]-_b[0],_b[4]-_b[1],fc='none',ec='#33383F',lw=0.5,ls=(0,(12,4)),zorder=1.95))

# v57 (Cindi: "change the poche of the section to a light grey and add a thick black stroke boundary around each wall"):
# cut CLT unit/room walls (black fills at z 8 and 9.6) -> merged per wall cluster, light grey poche + thick black outline.
# Columns (z 4) and small glazing posts (z 9.2) stay solid black.
from shapely.geometry import Polygon as _SP
from shapely.ops import unary_union as _uu
_POCHE='white'   # v65 (Cindi): cut wall fill white, one consistent thick border
_g=[]   # v63 (Cindi: "all the walls that are connected make them a continuous silhouette"): both wall groups merged into one outline
for _zz in (8.0,9.6):
    _ps=[_p for _p in ax.patches if abs(_p.get_zorder()-_zz)<0.05 and _p.get_facecolor()[3]>0 and _is(_p.get_facecolor(),'#1F2328')]
    for _p in _ps:
        _path=_p.get_path().transformed(_p.get_patch_transform())
        for _poly in _path.to_polygons():
            if len(_poly)>=3:
                _q=_SP(_poly).buffer(0)
                if not _q.is_empty: _g.append(_q)
        _p.remove()
_zz=9.6
if _g:
    _u=_uu([q.buffer(0.05,join_style=2) for q in _g]).buffer(-0.05,join_style=2)
    for _q in getattr(_u,'geoms',[_u]):
        if _q.is_empty: continue
        _xs,_ys=_q.exterior.xy
        ax.fill(_xs,_ys,fc=_POCHE,ec='none',zorder=_zz)
        for _r in [_q.exterior]+list(_q.interiors):
            _xs,_ys=_r.xy; ax.plot(_xs,_ys,color='#1F2328',lw=1.3,zorder=10.45,solid_joinstyle='miter')
        for _r in _q.interiors:
            _xs,_ys=_r.xy; ax.fill(_xs,_ys,fc='white',ec='none',zorder=_zz+0.005)
_UW=_u if _g else None
for _l in ax.lines:   # v65: no lamella lines inside the white walls
    if abs(_l.get_zorder()-9.7)<0.01 and _is(_l.get_color(),'#E4E0D9'): _l.set_visible(False)

# v59 (Cindi: "make the cut line of the cores black too"): concrete stair/elevator shaft walls keep their grey, merged, with the same thick black outline
_ps=[_p for _p in ax.patches if abs(_p.get_zorder()-8.0)<0.05 and isinstance(_p,Rectangle) and _p.get_facecolor()[3]>0 and _is(_p.get_facecolor(),'#A9AEB5')]
_g=[]
for _p in _ps:
    _x,_y=_p.get_xy(); _g.append(_SP([(_x,_y),(_x+_p.get_width(),_y),(_x+_p.get_width(),_y+_p.get_height()),(_x,_y+_p.get_height())])); _p.remove()
if _g:
    _u=_uu([q.buffer(0.02,join_style=2) for q in _g]).buffer(-0.02,join_style=2)
    for _q in getattr(_u,'geoms',[_u]):
        if _q.is_empty: continue
        _xs,_ys=_q.exterior.xy; ax.fill(_xs,_ys,fc='white',ec='none',zorder=8.0)   # v65 (Cindi: "do the same for the cores"): white fill, same thick border
        for _r in _q.interiors:
            _xs,_ys=_r.xy; ax.fill(_xs,_ys,fc='white',ec='none',zorder=8.005)
        for _r in [_q.exterior]+list(_q.interiors):
            _xs,_ys=_r.xy; ax.plot(_xs,_ys,color='#1F2328',lw=1.3,zorder=10.45,solid_joinstyle='miter')

# v61 (Cindi: "include the circles as a thin grey line of where the tree trunks come through"): Trees A/B/C trunks
# (Hostel_Whole_Building_v9 layer 09 TREES, sliced at this floor's cut height, data/trunk_cuts9.pkl) = thin grey circle, white inside
_TC=pickle.load(open(HERE+'data/trunk_cuts9.pkl','rb')) if 'pickle' in dir() else __import__('pickle').load(open(HERE+'data/trunk_cuts9.pkl','rb'))
for _n,_x,_y,_r in _TC.get(int(round(LV)),[]):
    if _n not in ('Tree A','Tree B','Tree C') or deck.is_empty or not deck.buffer(0.3).contains(Point(_x,_y)): continue   # v62 (Cindi pins): only where a trunk comes up through a bridge
    ax.add_patch(Circle((_x,_y),_r,fc='white',ec='#8B9097',lw=0.6,zorder=10.8))

# v68 (Cindi: "the poche of the columns also white fill + black stroke, stroke offset OUTWARD; all poche strokes the same"):
# columns (black z4) and window mullions (z9.25) = white fill, 1.3 pt black stroke sitting fully outside the element edge.
fig.canvas.draw()
_p0=ax.transData.transform((0,0)); _p1=ax.transData.transform((1,0))
_ft_per_pt=1.0/((_p1[0]-_p0[0])*72.0/fig.dpi)          # data feet per typographic point
_off=0.65*_ft_per_pt                                    # half of the 1.3 pt stroke
for _p in list(ax.patches):
    if not isinstance(_p,Rectangle): continue
    _z=_p.get_zorder(); _fc=_p.get_facecolor()
    _col=abs(_z-4)<0.01 and _fc[3]>0 and _is(_fc,'#1F2328')
    _mul=abs(_z-9.25)<0.01 and _fc[3]>0 and _is(_fc,'#ffffff')
    if not (_col or _mul): continue
    _x,_y=_p.get_xy(); _w,_h=_p.get_width(),_p.get_height(); _p.remove()
    ax.add_patch(Rectangle((_x,_y),_w,_h,fc='white',ec='none',zorder=_z))
    ax.add_patch(Rectangle((_x-_off,_y-_off),_w+2*_off,_h+2*_off,fc='none',ec='#1F2328',lw=1.3,zorder=_z+0.01,joinstyle='miter'))

# v69 (Cindi: "a rail around the wooden platform, a line offset inward close to the edge, not crossing doors, ending at the units,
# never blocking entrances or openings"): inset the deck outline 0.35 ft and keep only the open edges
# (drop it within 1 ft of units, room/core walls, cores, cut masonry, so every door and landing stays open).
if not deck.is_empty:
    from shapely.geometry import box as _bx
    _obs=[_bx(a,b,c,d) for a,b,c,d in UNITS.values()]
    if _UW is not None: _obs.append(_UW)
    for _m in C['mass']:
        _bb=_m['b']
        if _bb[2]<=CUT<_bb[5] and ('STAIR' in _m['layer'] or 'ELEVATOR' in _m['layer']): _obs.append(_bx(_bb[0],_bb[1],_bb[3],_bb[4]))
    if not rz['cut'].is_empty: _obs.append(rz['cut'])
    _O=_uu(_obs).buffer(1.0)
    _ins=deck.buffer(-0.35,join_style=2)
    _rail=_ins.boundary.difference(_O)
    for _ln in getattr(_rail,'geoms',[_rail]):
        if _ln.is_empty or _ln.length<0.8: continue
        _xs,_ys=_ln.xy; ax.plot(_xs,_ys,color='#1F2328',lw=0.5,zorder=2.2,solid_capstyle='butt',solid_joinstyle='miter')

# v70 (Cindi: "fill the furniture as white"): every room/unit furniture + fixture outline that had no fill gets a white fill
for _p in ax.patches:
    _z=_p.get_zorder()
    if 5.95<=_z<6.62 and not isinstance(_p,_Arc) and _p.get_facecolor()[3]==0 and _p.get_fill() is not False:
        _p.set_facecolor('white')
