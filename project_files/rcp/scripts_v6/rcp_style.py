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
fig.text(0.045,0.925,f"Floor {FLOOR[1]} Reflected Ceiling Plan",fontsize=48,family='Montserrat Medium',color='#1F2328',va='center')
# RCP v1 (midterm scale + north pasted after): _bx=0.72; _by=0.075; _u=1/8/34          # fig fraction per foot
# RCP v1 (midterm scale + north pasted after): sa=fig.add_axes([_bx,_by,32*_u,0.012]); sa.set_xlim(0,32); sa.set_ylim(0,1); sa.axis('off')
# RCP v1 (midterm scale + north pasted after): for _a,_b,_f in ((0,4,1),(4,8,0),(8,16,1),(16,32,0)): sa.add_patch(Rectangle((_a,0),_b-_a,1,fc='#1F2328' if _f else 'white',ec='#1F2328',lw=1.0,clip_on=False))
# RCP v1 (midterm scale + north pasted after): for _v in (0,8,16,32): fig.text(_bx+_v*_u,_by-0.012,f"{_v}'",fontsize=16,family='Montserrat Medium',ha='center',va='top')
# RCP v1 (midterm scale + north pasted after): fig.text(_bx,_by+0.03,'SCALE 1/16" = 1\'-0"',fontsize=16,family='Montserrat',weight='bold',va='bottom')
# north: true north is ~29 deg counter-clockwise from plan +x (island axis = +x, Manhattan = +y)
# v52 (Cindi): north arrow = the site plan's arrow (shaft + split head, black/white, bold N, no circle), same 36 deg angle
# RCP v1 (midterm scale + north pasted after): na=fig.add_axes([0.915,0.045,0.07*22/34,0.07]); na.set_xlim(0,680); na.set_ylim(520,0); na.set_aspect('equal'); na.axis('off')
# RCP v1 (midterm scale + north pasted after): na.plot([85,285],[462,320],color='#1F2328',lw=2.0,solid_capstyle='butt')
# RCP v1 (midterm scale + north pasted after): na.add_patch(MPoly([(472,178),(245,270),(285,320)],closed=True,fc='#1F2328',ec='#1F2328',lw=1.2,joinstyle='miter'))
# RCP v1 (midterm scale + north pasted after): na.add_patch(MPoly([(472,178),(315,367),(285,320)],closed=True,fc='white',ec='#1F2328',lw=1.6,joinstyle='miter'))
# RCP v1 (midterm scale + north pasted after): na.text(562,115,'N',fontsize=22,family='Montserrat',weight='bold',color='#1F2328',ha='center',va='center',clip_on=False)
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
for _b in []:   # RCP v1: beams are below this floor, not overhead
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

# v72 (Cindi pin on F5 at grid 4/D: "make sure these columns show up with the grainy texture but make them a slightly darker wood"):
# columns that stop at this floor level (no segment above; all of them on F5) = below the floor like the beams:
# same grain + dashed outline, fill one step darker than the beams (Sandstone #C9B79F vs #DDD1BF)
_top={(round(c[0],1),round(c[1],1)) for c in C['cols'] if abs(c[2]-LV)<0.1}
_CB=[]; _CB0=[c for c in C['cols'] if abs(c[5]-LV)<0.1 and (round(c[0],1),round(c[1],1)) not in _top and X0<c[0]<X1 and Y0<c[1]<Y1]
_rng2=_np.random.default_rng(11)
for c in _CB:
    _w=c[3]-c[0]; _h=c[4]-c[1]
    ax.add_patch(Rectangle((c[0],c[1]),_w,_h,fc='#C9B79F',ec='none',lw=0,zorder=1.96))
    _n=int(_w*_h*60); _x=c[0]+_rng2.random(_n)*_w; _y=c[1]+_rng2.random(_n)*_h; _d=_rng2.random(_n)<0.6
    ax.scatter(_x[_d],_y[_d],s=0.35,c='#9E8865',lw=0,alpha=0.7,zorder=1.97,rasterized=True)
    ax.scatter(_x[~_d],_y[~_d],s=0.35,c='#EFE8DC',lw=0,alpha=0.6,zorder=1.97,rasterized=True)
    ax.add_patch(Rectangle((c[0],c[1]),_w,_h,fc='none',ec='#33383F',lw=0.5,ls=(0,(12,4)),zorder=1.98))
print('below-floor columns',len(_CB))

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
for _n,_x,_y,_r in []:   # RCP v3 (Erickson): no trees
    if _n not in ('Tree A','Tree B','Tree C') or deck.is_empty or not deck.buffer(0.3).contains(Point(_x,_y)): continue   # v62 (Cindi pins): only where a trunk comes up through a bridge
    ax.add_patch(Circle((_x,_y),_r,fc='white',ec='#8B9097',lw=0.6,zorder=10.8))

# v68 (Cindi: "the poche of the columns also white fill + black stroke, stroke offset OUTWARD; all poche strokes the same"):
# columns (black z4) and window mullions (z9.25) = white fill, 1.3 pt black stroke sitting fully outside the element edge.
fig.canvas.draw()
_p0=ax.transData.transform((0,0)); _p1=ax.transData.transform((1,0))
_ft_per_pt=1.0/((_p1[0]-_p0[0])*72.0/fig.dpi)          # data feet per typographic point
_off=0.65*_ft_per_pt                                    # half of the 1.3 pt stroke
# v75 (Cindi pin F2 library corner: "no mullions on the columns, bring the columns to the front"):
# a mullion that sits on a column is dropped, and columns draw above the glazing + wall outlines
_COLR=[(_p.get_x(),_p.get_y(),_p.get_x()+_p.get_width(),_p.get_y()+_p.get_height()) for _p in ax.patches
       if isinstance(_p,Rectangle) and abs(_p.get_zorder()-4)<0.01 and _p.get_facecolor()[3]>0 and _is(_p.get_facecolor(),'#1F2328')]
for _p in list(ax.patches):
    if not isinstance(_p,Rectangle): continue
    _z=_p.get_zorder(); _fc=_p.get_facecolor()
    _col=abs(_z-4)<0.01 and _fc[3]>0 and _is(_fc,'#1F2328')
    _mul=abs(_z-9.25)<0.01 and _fc[3]>0 and _is(_fc,'#ffffff')
    if not (_col or _mul): continue
    _x,_y=_p.get_xy(); _w,_h=_p.get_width(),_p.get_height(); _p.remove()
    if _mul:
        _cx,_cy=_x+_w/2,_y+_h/2
        if any(a-0.3<=_cx<=c+0.3 and b-0.3<=_cy<=d+0.3 for a,b,c,d in _COLR): continue
    if _col: _z=10.46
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
    # v75 (Cindi: "the rails don't go where door openings are"): glass-walled rooms (F2 library 210/110, F1/F2 rooms) count as facades too
    if FLOOR=='F2': _obs.append(_bx(925.5,49.55,955.5,87.55))
    if 'ROOMBOX' in dir():
        for _rb in ROOMBOX.values(): _obs.append(_bx(_rb[0],_rb[1],_rb[2],_rb[3]))
    # v73 (Cindi pin F5: "the railings should touch the facade and be the same color as the beams"): no 1 ft gap any more -
    # drop only the rail that would run along a facade (within 0.45 ft), then extend each free end straight to the face it meets.
    from shapely.geometry import LineString as _LSr
    _O0=_uu(_obs); _O=_O0.buffer(1.2,join_style=2)
    _ins=deck.buffer(-0.35,join_style=2)
    _rail=_ins.boundary.difference(_O)
    from shapely.ops import linemerge as _lm
    _rail=_lm(_rail) if _rail.geom_type=='MultiLineString' else _rail
    for _ln in getattr(_rail,'geoms',[_rail]):
        if _ln.is_empty or _ln.length<0.8: continue
        _cs=list(_ln.coords)
        for _end in (0,-1):
            _p=_cs[_end]
            _seq=_cs[1:] if _end==0 else _cs[-2::-1]
            _q=next((c for c in _seq if Point(c).distance(Point(_p))>0.5),_seq[0])   # direction of the straight run, not a corner fillet
            _d=_O0.distance(Point(_p))
            if _d<1.7:
                _vx,_vy=_p[0]-_q[0],_p[1]-_q[1]; _L=(_vx*_vx+_vy*_vy)**0.5 or 1
                _ext=_LSr([_p,(_p[0]+_vx/_L*(_d+1.0),_p[1]+_vy/_L*(_d+1.0))]).difference(_O0)
                _seg=[g for g in getattr(_ext,'geoms',[_ext]) if not g.is_empty and Point(_p).distance(g)<1e-6]
                if _seg and _seg[0].length<_d+0.9:   # only when it actually reaches a face
                    _c2=list(_seg[0].coords); _far=_c2[-1] if Point(_c2[0]).distance(Point(_p))<1e-6 else _c2[0]
                    if _end==0: _cs.insert(0,_far)
                    else: _cs.append(_far)
                else:
                    # corner condition: the straight run passes just beside a unit/core corner -> run on to the corner line, then a short return onto the face
                    from shapely.ops import nearest_points as _np2
                    _n=_np2(Point(_p),_O0)[1]
                    _hz=abs(_vx)>=abs(_vy)
                    _mid=(_n.x,_p[1]) if _hz else (_p[0],_n.y)
                    _add=[_mid,(_n.x,_n.y)]
                    if _end==0: _cs[0:0]=_add[::-1]
                    else: _cs+=_add
        _xs=[c[0] for c in _cs]; _ys=[c[1] for c in _cs]
        # rail = 2 in timber strip in the beam colour, thin charcoal edge so it still reads where it passes over a beam
        _strip=_LSr(list(zip(_xs,_ys))).buffer(1/12,cap_style=2,join_style=2)
        fillgeom(_strip,fc='#DDD1BF',ec='#33383F',lw=0.3,zorder=2.2)

# v70 (Cindi: "fill the furniture as white"): every room/unit furniture + fixture outline that had no fill gets a white fill
for _p in ax.patches:
    _z=_p.get_zorder()
    if 5.95<=_z<6.62 and not isinstance(_p,_Arc) and _p.get_facecolor()[3]==0 and _p.get_fill() is not False:
        _p.set_facecolor('white')
