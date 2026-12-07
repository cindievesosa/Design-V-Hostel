# v30 Floor 2: designed rooms from Hostel_Whole_Building_v8.3dm (CLT boxes + flat polycarbonate, gym glass, locker clerestory,
# timber doors, room furniture) + Library A v15 at +12 (210 + 110 gallery/void), drawn in the floor-sheet language.
# exec'd inside floor_plan_v30.py (uses ax, R, Ln, K, FL, FLW, Rectangle, Arc, Circle, sbox, pickle, np).
import importlib, sys as _sys
_RD=pickle.load(open(HERE+'data/rooms_f2_wb_v8.pkl','rb'))
CUTZ=16.0
def _cut(b): return b[2]<=CUTZ<b[5]
ROOMBOX={'Guest Kitchen':(795.5,-11.45,825.5,9.55,'201'),'FITNESS CENTER':(805.5,68.55,825.5,87.55,'202'),'LOCKER ROOMS':(795.5,68.55,805.5,87.55,'203'),
         'JANITORS ROOM':(795.5,60.55,801.5,68.55,'204'),'PUBLIC BATHROOMS 205/206':(845.5,30.55,861.5,40.55,None),'GENERAL STORAGE':(890.5,30.55,905.5,45.55,'207'),
         'LAUNDRY ROOM':(935.04,9.55,955.5,30.55,'208'),'HOUSEKEEPING':(925.5,-11.45,955.5,9.55,'209')}
# doors moved so each one opens onto its bridge branch (v26 deck): gym 5 ft door onto the x814-819 stub, storage door onto the x892-897 stub,
# locker door off the janitor room (it opened onto the janitor's roof) onto a new 4 ft stub x801.5-805.5
# baths: doors moved to the east end of each room (hinge on the partition / east wall) so the leaf clears the vanity, vanity shortened beside it
DOORMOVE={('FITNESS CENTER',68.55):[(813.0,818.0,814.0,819.0)],('GENERAL STORAGE',45.55):[(895.75,899.25,892.75,896.25)],('LOCKER ROOMS',68.55):[(799.0,802.0,None,None)],
          ('PUBLIC BATHROOMS 205/206',40.55):[(848.0,851.0,850.0,853.0),(856.0,859.0,857.3,860.3)]}   # v36: doors at the east end again (hinge east), both sinks together on one counter
HINGE_R={850.0,857.3}
VANITY={846.2:(846.2,849.85),853.8:(853.75,857.15)}
# v31: locker rooms are entered from the gym only -> south locker door + its bridge stub removed

def _ivminus(a,b,cuts):
    seg=[(a,b)]
    for c0,c1 in cuts:
        nx=[]
        for s0,s1 in seg:
            if c1<=s0 or c0>=s1: nx.append((s0,s1)); continue
            if c0>s0: nx.append((s0,c0))
            if c1<s1: nx.append((c1,s1))
        seg=nx
    return [s for s in seg if s[1]-s[0]>1e-3]

walls=[]; polys=[]; doors=[]; gym=[]; lock=[]; furn=[]
for p,n,b,c,t in _RD:
    if p.startswith('10 FURNITURE') and b[2]<23: furn.append((p.split('::')[1],b)); continue
    if not p.startswith('05 F2'): continue
    room=p.split('::')[1]; sub=p.split('::')[-1]
    if n in ('timber door','glass door'): doors.append([room,n,list(b)]); continue
    if room=='FITNESS CENTER' and sub=='glass + doors' and n in ('glass','mullion'): gym.append((n,b)); continue
    if room=='LOCKER ROOMS' and sub=='glass + doors' and n in ('glass','mullion'): lock.append((n,b)); continue
    if n.startswith('CLT wall') or n=='CLT partition':
        if _cut(b): walls.append([room,list(b)])
    elif n.startswith('polycarbonate') and 'over door' not in n: polys.append([room,list(b)])

# apply door moves: merge the wall pieces on that line and re-cut them at the new opening
for (room,yl),mv in DOORMOVE.items():
    o0=min(m_[0] for m_ in mv)
    for d in doors:
        for a_,b_,n0,n1 in mv:
            if d[0]==room and abs((d[2][1]+d[2][4])/2-yl)<0.6 and abs(d[2][0]-a_)<0.05: d[2][0],d[2][3]=n0,n1
    doors[:]=[d for d in doors if d[2][0] is not None]
    for L in (walls,polys):
        on=[w for w in L if w[0]==room and abs((w[1][1]+w[1][4])/2-yl)<0.6 and (w[1][3]-w[1][0])>(w[1][4]-w[1][1])]
        if not on: continue
        y0,y1=on[0][1][1],on[0][1][4]; xa=min(w[1][0] for w in on); xb=max(w[1][3] for w in on)
        if L is polys:   # poly only on the exterior part (shared janitor edge x795.5-801.5 has none)
            xa=min(xa,o0)
        for w in on: L.remove(w)
        for s0,s1 in _ivminus(xa,xb,[(m_[2],m_[3]) for m_ in mv if m_[2] is not None]):
            L.append([room,[s0,y0,12,s1,y1,23.75]])

# ---- v31 (Cindi 2026-12-03 red markup): windows on the 201 kitchen north wall (both sides of the door), 208 laundry north wall, 209 housekeeping south wall
# library-style glass (as the gym): 2.4 in pane on the CLT wall line, timber mullions 3.6 x 4.8 in at ~5 ft
WIN=[('Guest Kitchen',9.1,796.2,814.25),('Guest Kitchen',9.1,817.75,824.8),('LAUNDRY ROOM',30.1,941.0,954.8),('HOUSEKEEPING',-11.0,926.2,954.8)]
for room,c,a,b in WIN:
    for L in (walls,polys):
        on=[w for w in L if w[0]==room and abs((w[1][1]+w[1][4])/2-c)<0.5 and (w[1][3]-w[1][0])>(w[1][4]-w[1][1]) and w[1][0]<b and w[1][3]>a]
        for w in on:
            L.remove(w)
            for s0,s1 in _ivminus(w[1][0],w[1][3],[(a,b)]): L.append([room,[s0]+w[1][1:3]+[s1]+w[1][4:]])
    n_=max(1,round((b-a)/5))
    for i in range(n_+1): gym.append(('mullion',(max(a,a+i*(b-a)/n_-0.15),c-0.2,12,min(b,a+i*(b-a)/n_+0.15),c+0.2,23.75)))
    gym.append(('glass',(a,c-0.1,12,b,c+0.1,23.75)))
# ---- v31 (black markup): locker room 203 split in two, 203A women (north) / 203B men (south), each with 2 showers; both entered from the gym
walls=[w for w in walls if not (w[0]=='LOCKER ROOMS' and w[1][0]>804.9 and w[1][3]-w[1][0]<0.6)]
walls=[w for w in walls if not (w[0]=='FITNESS CENTER' and w[1][0]<805.6 and w[1][3]-w[1][0]<0.6)]
doors=[d for d in doors if not (d[0]=='LOCKER ROOMS')]
LDOORS=[(73.8,76.8),(79.2,82.2)]
for s0,s1 in _ivminus(69.25,86.85,LDOORS):
    walls.append(['LOCKER ROOMS',[805.0,s0,12,805.5,s1,23.75]]); walls.append(['FITNESS CENTER',[805.5,s0,12,806.0,s1,23.75]])
walls.append(['LOCKER ROOMS',[795.7,77.75,12,805.5,78.25,23.75]])          # CLT partition between the two halves (v46: runs into the gym wall pier, no gap)
for y0,y1 in LDOORS: doors.append(['LOCKER ROOMS','timber door',[805.15,y0,12,805.35,y1,19]])
# gym floor mat pulled 1.5 ft east so there is a clear walk along the locker doors
furn=[(r_,(808.5,b[1],b[2],812.5)+tuple(b[4:])) if r_.startswith('F2 FITNESS') and b[5]-b[2]<0.2 else (r_,b) for r_,b in furn]
furn=[(r_,b) for r_,b in furn if not r_.startswith(('F2 LOCKER','F2 GUEST'))]
# ---- v31 (black markup on 207): walkway along the west side from the door to every aisle -> shelf rows start at x894.5
furn=[(r_,(max(b[0],894.5),)+tuple(b[1:])) if r_.startswith('F2 GENERAL') else (r_,b) for r_,b in furn]
# ---- v31: housekeeping linen shelf moved off the new south window onto the west wall
furn=[(r_,(926.2,-10.0,12,927.8,4.0,19)) if r_.startswith('F2 HOUSE') and b[0]<926.5 and b[3]-b[0]>5 else (r_,b) for r_,b in furn]

def lam(x0,y0,x1,y1):
    if x1-x0>=y1-y0:
        for f in (1/3,2/3): yy=y0+(y1-y0)*f; ax.plot([x0+0.04,x1-0.04],[yy,yy],color='white',lw=0.35,zorder=9.7)
    else:
        for f in (1/3,2/3): xx=x0+(x1-x0)*f; ax.plot([xx,xx],[y0+0.04,y1-0.04],color='white',lw=0.35,zorder=9.7)
# white under the room boxes (hide faint lower-floor outlines inside rooms)
for k,(a,b,c,d,_) in ROOMBOX.items(): ax.add_patch(Rectangle((a,b),c-a,d-b,fc='white',ec='none',zorder=3.5))
# ---- v38 (Cindi: "make sure all the walls match up correctly"): walls rebuilt as ONE clean geometry per cluster of rooms
# instead of each room's own box pieces: outer CLT ring 0.2-0.7 ft inside the cluster outline (continuous corners),
# shared walls between neighbouring rooms = ONE 6 in wall centred on the shared line (no doubled walls / gaps),
# polycarbonate = one continuous sheet on the outer face, openings cut for doors and windows.
from shapely.geometry import box as _bx, LineString as _LS
from shapely.ops import unary_union as _uu
_BX=[_bx(a,b,c,d) for k,(a,b,c,d,_) in ROOMBOX.items()]
_U=_uu(_BX)
_ring=_U.buffer(-0.2,join_style=2).difference(_U.buffer(-0.7,join_style=2))
_sh=[]
for i in range(len(_BX)):
    for j in range(i+1,len(_BX)):
        g=_BX[i].boundary.intersection(_BX[j].boundary)
        for l in getattr(g,'geoms',[g]):
            if l.length<=0.5: continue
            # v39: a shared wall that continues an outside wall in line is placed on that outside wall's line
            # (same 0.2-0.7 ft inset, into the room on that side) so the two read as ONE straight wall - no jog
            (x0,y0),(x1,y1)=l.coords[0],l.coords[-1]; best=(0,l.buffer(0.25,cap_style=2))
            for sg in (1,-1):
                if abs(y1-y0)<1e-6:
                    a0,a1=min(x0,x1),max(x0,x1); st=_bx(a0-1.5,min(y0+sg*0.2,y0+sg*0.7),a1+1.5,max(y0+sg*0.2,y0+sg*0.7)); fin=_bx(a0,st.bounds[1],a1,st.bounds[3])
                else:
                    a0,a1=min(y0,y1),max(y0,y1); st=_bx(min(x0+sg*0.2,x0+sg*0.7),a0-1.5,max(x0+sg*0.2,x0+sg*0.7),a1+1.5); fin=_bx(st.bounds[0],a0,st.bounds[2],a1)
                ov=st.difference(fin).intersection(_ring).area
                if ov>best[0]+0.05: best=(ov,fin.buffer(0.0))
            _sh.append(best[1])
_extra=[_bx(b[0],b[1],b[3],b[4]) for room,b in walls if b[1]==77.75 or (b[3]-b[0]<0.6 and abs((b[0]+b[3])/2-853.5)<0.1)]   # locker partition + 205/206 partition
_wall=_uu([_ring]+[g.intersection(_U.buffer(-0.2,join_style=2)) for g in _sh]+_extra)
_cuts=[]
for room,n,b in doors:
    x0,y0,_,x1,y1,_=b
    _cuts.append(_bx(x0,y0-0.8,x1,y1+0.8) if x1-x0>y1-y0 else _bx(x0-0.8,y0,x1+0.8,y1))
for room,c,a,b_ in WIN: _cuts.append(_bx(a,c-0.8,b_,c+0.8))
_cuts.append(_bx(805.75,86.8,825.3,87.6))                       # gym north glass
_wall=_wall.difference(_uu(_cuts))
_poly=_U.difference(_U.buffer(-0.15,join_style=2)).difference(_uu(_cuts+[_bx(795.4,68.6,795.8,87.5)]))   # no sheet on the locker clerestory wall
fillgeom(_wall,fc=K,ec=K,lw=0.3,zorder=8)
_core=_wall.buffer(-0.5/6,join_style=2)                         # lamella: the two inner lines of each 6 in wall
for p in getattr(_core,'geoms',[_core]):
    if p.is_empty: continue
    for r in [p.exterior]+list(p.interiors):
        x,y=r.xy; ax.plot(x,y,color='white',lw=0.35,zorder=9.7)
polyline(_U,_cuts)   # v71
# gym north glass (library style): pane + timber mullions (cut = black)
for n,b in gym:
    x0,y0,_,x1,y1,_=b
    _hz=(x1-x0)>=(y1-y0) if n=='glass' else None
    if n=='glass': _tg(x0,y0,x1,y1)                                  # v71 triple IGU
    else:
        g_=[bb for nn,bb in gym if nn=='glass']; g_=min(g_,key=lambda q:sbox(q[0],q[1],q[3],q[4]).distance(Point((x0+x1)/2,(y0+y1)/2)))
        hz_=(g_[3]-g_[0])>=(g_[4]-g_[1]); _mullr((x0+x1)/2 if hz_ else (g_[0]+g_[3])/2,(g_[1]+g_[4])/2 if hz_ else (y0+y1)/2,hz_)
# locker clerestory (z20.8-23, above the cut): dashed in the wall
ax.plot([795.75,795.75],[69.25,86.85],color='white',lw=0.7,ls=(0,(3,2)),zorder=9.8)
# doors: leaf + swing into the room (timber); gym 5 ft glass door = pair of leaves
for room,n,b in doors:
    x0,y0,_,x1,y1,_=b; a,bb,c,d,_=ROOMBOX[room]; cx,cy=(x0+x1)/2,(y0+y1)/2
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='white',ec='none',zorder=8.6))
    horiz=x1-x0>y1-y0
    if horiz:
        s=1 if (bb+d)/2>cy else -1; w=x1-x0
        lv=([(x1,w,1)] if round(x0,2) in HINGE_R else [(x0,w,0)]) if w<4 else [(x0,w/2,0),(x1,w/2,1)]
        for hx,lw_,right in lv:
            ax.add_patch(Rectangle((hx-(0.13 if right else 0),cy),0.13,s*lw_,fc='white',ec=K,lw=0.8,zorder=10.5))
            t1,t2=((0,90) if not right else (90,180)) if s>0 else ((270,360) if not right else (180,270))
            ax.add_patch(Arc((hx,cy),2*lw_,2*lw_,theta1=t1,theta2=t2,color=K,lw=0.5,zorder=10.5))
    else:
        s=1 if (a+c)/2>cx else -1; w=y1-y0
        ax.add_patch(Rectangle((cx,y0),s*w,0.13,fc='white',ec=K,lw=0.8,zorder=10.5))
        ax.add_patch(Arc((cx,y0),2*w,2*w,theta1=0 if s>0 else 90,theta2=90 if s>0 else 180,color=K,lw=0.5,zorder=10.5))

# ---------------- room furniture + fixtures (fine lines; anything taller than the 4 ft cut drawn as cut, lw 1.1)
CUTLW=1.1
def shelf(x0,y0,x1,y1):
    R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3)
    if x1-x0>=y1-y0: Ln([x0,x1],[(y0+y1)/2]*2,lw=0.3,c=K,z=6.35)
    else: Ln([(x0+x1)/2]*2,[y0,y1],lw=0.3,c=K,z=6.35)
def wc(x0,y0,x1,y1):   # back to the wall at y0 (south wall)
    R(x0+0.15,y0,x1-0.15,y0+0.55,r=0.08,z=6.2,lw=0.45)
    cx=(x0+x1)/2; ax.add_patch(matplotlib.patches.Ellipse((cx,y0+0.55+0.62),1.15,1.35,fc='white',ec=FL,lw=0.45,zorder=6.25))
    ax.add_patch(matplotlib.patches.Ellipse((cx,y0+0.55+0.66),0.8,1.0,fc='none',ec=FL,lw=0.28,zorder=6.3))
def basin(cx,cy,w=1.3,h=0.95):
    ax.add_patch(matplotlib.patches.Ellipse((cx,cy),w,h,fc='white',ec=FL,lw=0.45,zorder=6.4)); ax.add_patch(Circle((cx,cy),0.06,fc='white',ec=FL,lw=0.3,zorder=6.45))
def cooktop(x0,y0):
    R(x0,y0,x0+2.5,y0+1.7,z=6.4,lw=0.4)
    for dx in (0.6,1.9):
        for dy in (0.45,1.25): ax.add_patch(Circle((x0+dx,y0+dy),0.3,fc='none',ec=FL,lw=0.35,zorder=6.45))
def sink2(x0,y0,horiz=True):
    if horiz:
        for k in range(2): R(x0+0.15+k*1.35,y0+0.3,x0+1.35+k*1.35,y0+1.5,r=0.12,z=6.4,lw=0.4)
    else:
        for k in range(2): R(x0+0.3,y0+0.15+k*1.35,x0+1.5,y0+1.35+k*1.35,r=0.12,z=6.4,lw=0.4)
# storage: the shelf behind the door blocked its swing -> north shelf starts past the door arc
furn=[(r_,(897.0,)+tuple(b[1:])) if r_.startswith('F2 GENERAL') and b[1]>43 else (r_,b) for r_,b in furn]
for room,b in furn:
    x0,y0,z0,x1,y1,z1=b; dx,dy=x1-x0,y1-y0; lo=min(dx,dy); h=z1-12
    cut=z1>CUTZ
    if lo<0.15 and z0>12.3 and z1<14.6: continue                 # table tops' thin slab legs
    if room.startswith('F2 PUBLIC'):
        if lo<0.15: ax.add_patch(Rectangle((x0,y0),dx,dy,fc=K,ec=K,lw=0.3,zorder=6.5)); continue   # stall partitions (cut)
        if dx<2 and dy<2: wc(x0,y0,x1,y1); continue
        if z0>14: continue
        a_,b_=VANITY[round(x0,1)]; R(a_,y0,b_,y1,z=6.2,lw=0.5); L_=b_-a_
        for f in (0.25,0.75): basin(a_+L_*f,(y0+y1)/2,1.1,0.85)      # two sinks on one counter, evenly spaced
        continue
    if room.startswith('F2 GUEST'):
        if z0>14.8 and z1<15.1: continue                           # counter top slab (same footprint)
        if z0>14.3: R(x0,y0,x1,y1,z=6.3,lw=FLW); continue          # dining table top
        if h>6: R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3); Ln([x0,x1],[y0,y1],lw=0.3,c=K,z=6.35); continue   # tall fridge / pantry
        if h<1.6: R(x0,y0,x1,y1,r=0.2,z=6.2); continue              # benches
        R(x0,y0,x1,y1,z=6.2,lw=0.5); continue                      # counters
    if room.startswith('F2 GENERAL') or (room.startswith('F2 HOUSE') and h>6) or (room.startswith('F2 JANITOR') and h>6):
        shelf(x0,y0,x1,y1); continue
    if room.startswith('F2 HOUSE'):
        if h>3.3 and dx<3 and dy>3:                               # linen carts
            R(x0,y0,x1,y1,r=0.2,z=6.2,lw=0.5); R(x0+0.25,y0+0.25,x1-0.25,(y0+y1)/2-0.1,r=0.1,z=6.25,lw=0.3); R(x0+0.25,(y0+y1)/2+0.1,x1-0.25,y1-0.25,r=0.1,z=6.25,lw=0.3); continue
        if z0>14.3: R(x0,y0,x1,y1,z=6.3); continue
        if h<1.6: R(x0,y0,x1,y1,r=0.2,z=6.2); continue
        R(x0,y0,x1,y1,z=6.2,lw=0.5); continue                      # folding / sorting table
    if room.startswith('F2 LAUNDRY'):
        if abs(dx-2.4)<0.05 and abs(dy-2.4)<0.05:                  # washer/dryer stack
            R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3); ax.add_patch(Circle(((x0+x1)/2,(y0+y1)/2),0.75,fc='none',ec=K,lw=0.4,zorder=6.35)); continue
        if h<1.6: R(x0,y0,x1,y1,r=0.2,z=6.2); continue
        R(x0,y0,x1,y1,z=6.2,lw=0.5)
        if y0>26: basin(x0+1.4,(y0+y1)/2,1.6,1.4)                    # utility sink in the counter
        continue
    if room.startswith('F2 LOCKER'):
        if h<1.6: R(x0,y0,x1,y1,r=0.2,z=6.2); continue              # bench
        if dx<2:                                                   # locker bank
            R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3); t=y0+1.25
            while t<y1-0.3: Ln([x0,x1],[t,t],lw=0.3,c=K,z=6.35); t+=1.25
            continue
        R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3); Ln([x0+0.2,x0+0.2],[y0+0.15,y1-0.15],lw=0.3,c=K,z=6.35); continue   # changing cubicles
    if room.startswith('F2 JANITOR'):
        R(x0,y0,x1,y1,z=6.2,lw=0.5); R(x0+0.2,y0+0.2,x1-0.2,y1-0.2,r=0.15,z=6.25,lw=0.3); ax.add_patch(Circle(((x0+x1)/2,(y0+y1)/2),0.08,fc='white',ec=FL,lw=0.3,zorder=6.3)); continue
    if room.startswith('F2 FITNESS'):
        if h<0.2:                                                  # floor mats
            R(x0,y0,x1,y1,z=6.1,lw=0.35)
            for yy in np.arange(y0+2,y1-0.1,2): Ln([x0,x1],[yy,yy],lw=0.2,z=6.12)
            continue
        if dy>dx*2:                                                # dumbbell rack + mirror wall
            R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3)
            for yy in np.arange(y0+0.8,y1-0.4,1.1): Ln([x0+0.5,x1-0.5],[yy,yy],lw=0.35,c=K,z=6.35)
            continue
        if h<2: R(x0,y0,x1,y1,r=0.2,z=6.2); R(x0+0.2,y0+0.2,x1-0.2,y1-0.2,r=0.15,lw=0.25,z=6.25); continue   # benches
        # treadmill facing the north glass: belt + console at the glass end (cut)
        R(x0,y0,x1,y1,r=0.1,ec=K,lw=CUTLW,z=6.3); R(x0+0.45,y0+0.25,x1-0.45,y1-0.75,r=0.05,lw=0.3,z=6.35)
        Ln([x0+0.1,x1-0.1],[y1-0.4]*2,lw=0.6,c=K,z=6.36); continue
# kitchen appliances on the counters (sink + cooktop) - plan symbols on the model counters
exec(open(HERE+'kitchens_draw.py').read()); kitchen_201()   # v34: reference-style kitchen
def locker_half(north):
    my=(lambda y:156.0-y) if north else (lambda y:y)
    def RR(x0,y0,x1,y1,**kw):
        a,b=sorted((my(y0),my(y1))); R(x0,a,x1,b,**kw)
    def LL(xs,ys,**kw): Ln(xs,[my(y) for y in ys],**kw)
    # 2 showers on the outer wall: tiled pan + drain, CLT/solid partitions (cut), curtain line
    for xa,xb in ((796.2,799.2),(799.3,802.5)):
        RR(xa,69.25,xb,72.75,z=6.1,lw=0.45)
        for xx in np.arange(xa+0.33,xb-0.05,0.33): LL([xx,xx],[69.25,72.75],lw=0.12,c='#9a9a9a',z=6.11)
        for yy in np.arange(69.25+0.33,72.7,0.33): LL([xa,xb],[yy,yy],lw=0.12,c='#9a9a9a',z=6.11)
        ax.add_patch(Circle(((xa+xb)/2,my(71.0)),0.16,fc='white',ec=FL,lw=0.4,zorder=6.2))
        LL([xa+0.15,xb-0.15],[72.75,72.75],lw=0.6,c='#777',z=6.3,ls=(0,(1.2,1.2)))     # curtain
        a,b=sorted((my(70.0),my(70.35))); ax.add_patch(Circle((xa+0.5,(a+b)/2),0.17,fc='white',ec=FL,lw=0.35,zorder=6.25))  # shower head
    for xx in (799.2,802.5): RR(xx,69.25,xx+0.1,72.75,fc=K,ec=K,lw=0.3,z=6.5)
    # vanity + basin beside the showers
    RR(802.6,69.25,805.0,71.0,z=6.2,lw=0.5); a,b=sorted((my(69.25),my(71.0))); basin(803.8,(a+b)/2,1.3,0.95)
    # lockers on the west wall (cut, 6 ft) + bench
    RR(796.2,73.0,797.7,77.6,ec=K,lw=CUTLW,z=6.3)
    t=73.0+1.15
    while t<77.5: LL([796.2,797.7],[t,t],lw=0.3,c=K,z=6.35); t+=1.15
    RR(798.3,73.6,799.3,77.0,r=0.2,z=6.2)
locker_half(False); locker_half(True)
# v36: stall fronts + 2 ft stall doors swinging into the stalls (partitions end at y35.75)
for xa,xb,da in ((846.2,848.9,846.45),(849.0,852.1,849.55),(853.75,856.9,854.3),(857.0,860.1,857.55)):
    for s0,s1 in _ivminus(xa,xb,[(da,da+2.0)]): ax.add_patch(Rectangle((s0,35.65),s1-s0,0.1,fc=K,ec=K,lw=0.3,zorder=6.5))
    ax.add_patch(Rectangle((da,35.7),0.1,-2.0,fc='white',ec=K,lw=0.6,zorder=6.6))
    ax.add_patch(Arc((da,35.7),4.0,4.0,theta1=270,theta2=360,color=K,lw=0.4,zorder=6.6))
# room numbers
LBL={'201':(803.5,3.8),'202':(818.6,81.0),'203A':(800.8,80.6),'203B':(800.8,75.4),'204':(799.6,66.6),'205':(850.6,36.6),'206':(857.6,36.6),'207':(899.6,38.0),'208':(944.5,20.2),'209':(934.0,1.6)}
def _lab(t,x,y,c=K): ax.text(x,y,t,ha='center',va='center',fontsize=11,weight='bold',color=c,zorder=12,bbox=dict(fc='white',ec='none',pad=0.5))
for t,(x,y) in LBL.items(): _lab(t,x,y)

# ---------------- Library A v15 at +12: 210 study floor + 110 gallery ring around the double-height void
_sys.path.insert(0,'/mnt/project-files/whole_building_v1/scripts'); LA=importlib.import_module('libA15_fixed')
GLC='#7a7a7a'
for r_ in (LA.R210,LA.GAL_N,LA.GAL_E): ax.add_patch(Rectangle((r_[0],r_[1]),r_[2]-r_[0],r_[3]-r_[1],fc='white',ec='none',zorder=3.6))
ax.add_patch(Rectangle((925.5,68.55),30,19,fc='white',ec='none',zorder=3.55))
def lglass(x0,y0,x1,y1,door=None):
    horiz=abs(y1-y0)<abs(x1-x0); a,b=(x0,x1) if horiz else (y0,y1); c=y0 if horiz else x0
    def rect(s0,s1,t0,t1,**kw):
        if horiz: ax.add_patch(Rectangle((s0,t0),s1-s0,t1-t0,**kw))
        else: ax.add_patch(Rectangle((t0,s0),t1-t0,s1-s0,**kw))
    segs=[(a,b)] if not door else [(a,door[0]),(door[1],b)]
    for s0,s1 in segs:
        (_tg(s0,c,s1,c) if horiz else _tg(c,s0,c,s1))   # v71 triple IGU
    n=max(1,round((b-a)/5)); ps=[a+i*(b-a)/n for i in range(n+1)]
    if door: ps=[p for p in ps if not (door[0]-0.2<p<door[1]+0.2)]+[door[0]-0.15,door[1]+0.15]
    for p in ps: (_mullr(p,c,True) if horiz else _mullr(c,p,False))   # v71 mullion 2.5x6 in, white + outward stroke
    if door and horiz:      # double door swinging into 210 (north)
        w=(door[1]-door[0])/2
        for hx,t1,t2,sg in [(door[0],0,90,1),(door[1],90,180,-1)]:
            ax.add_patch(Arc((hx,y0),2*w,2*w,theta1=t1,theta2=t2,color=K,lw=0.5,zorder=10.5))
            ax.add_patch(Rectangle((hx if sg>0 else hx-0.13,y0),0.13,w,fc='white',ec=K,lw=0.8,zorder=10.5))
lglass(925.5,49.55,925.5,68.55); lglass(925.5,68.55,925.5,87.55); lglass(925.5,87.55,955.5,87.55); lglass(955.5,49.55,955.5,68.55); lglass(955.5,68.55,955.5,87.55)
lglass(925.5,49.55,955.5,49.55,door=LA.DOOR_BR)
def books(r,along,cut=False):
    x0,y0,x1,y1=r; R(x0,y0,x1,y1,ec=K,lw=CUTLW if cut else 0.5,z=6)
    import random; random.seed(7)
    if along[0]=='x':
        t=x0+0.15
        while t<x1-0.15: Ln([t,t],[y0+0.12,y1-0.12],lw=0.2,z=6.1); t+=random.uniform(0.3,0.65)
    else:
        t=y0+0.15
        while t<y1-0.15: Ln([x0+0.12,x1-0.12],[t,t],lw=0.2,z=6.1); t+=random.uniform(0.3,0.65)
def odk(a,b,c,d):
    R(a,b,c,d,ec=K,lw=0.5,z=6.2)
    if c-a>=d-b: R(a,b,a+0.12,d,ec=K,lw=0.3,z=6.3); R(c-0.12,b,c,d,ec=K,lw=0.3,z=6.3)
    else: R(a,b,c,b+0.12,ec=K,lw=0.3,z=6.3); R(a,d-0.12,c,d,ec=K,lw=0.3,z=6.3)
def stool(x,y,w=1.4,h=1.4): R(x,y,x+w,y+h,r=0.22,z=6.1); R(x+0.18,y+0.18,x+w-0.18,y+h-0.18,r=0.16,lw=0.22,z=6.15)
def lounge(x,y): R(x,y,x+2.6,y+2.6,r=0.35,z=6.1); R(x+2.1,y+0.05,x+2.55,y+2.55,r=0.2,lw=0.3,z=6.2); R(x+0.25,y+0.25,x+2.0,y+2.35,r=0.3,lw=0.22,z=6.15)
# void edge + glass guards
Ln([929.4,949.5],[81.5,81.5],lw=0.9,c=K,z=7); Ln([949.5,949.5],[68.55,81.5],lw=0.9,c=K,z=7); Ln([925.5,929.4],[68.55,68.55],lw=0.9,c=K,z=7)
for (x0,y0,x1,y1) in [(929.4,81.38,949.5,81.62),(949.38,68.55,949.62,81.5)]: R(x0,y0,x1,y1,fc='white',ec=K,lw=0.4,z=7.1)
v=LA.VOID; Ln([v[0],v[2]],[v[1],v[3]],lw=0.35,c='#b0b0b0',z=3.7,ls=(0,(4,3))); Ln([v[0],v[2]],[v[3],v[1]],lw=0.35,c='#b0b0b0',z=3.7,ls=(0,(4,3)))
for r_,z0,z1,al in LA.EDGE_SHELF+LA.LOWSHELF2+LA.GLASSSHELF2+LA.SHELF2: books(r_,al,cut=(z1-z0)>4)
# stair arriving from 110 below (up run ends at the N gallery)
x0,y0,x1,y1=LA.STAIR; nu=LA.NR-LA.NLOW; run=(y1-y0)/(nu-1)
a,b,c,d=LA.LAND; R(a,b,c,d,ec=K,lw=0.5,z=6)
la,lb,lc,ld=LA.LOWF; rl=(lc-la)/(LA.NLOW-1); R(la,lb,lc,ld,ec=K,lw=0.5,z=6)
for i in range(1,LA.NLOW-1): Ln([lc-i*rl]*2,[lb,ld],lw=0.3,c=K)
R(x0,y0,x1,y1,ec=K,lw=0.5,z=6)
for i in range(1,nu-1): Ln([x0,x1],[y0+i*run]*2,lw=0.3,c=K)
xm=(x0+x1)/2; ym=(b+d)/2
ax.add_patch(Circle((xm,y1-0.4),0.13,fc=K,ec=K,zorder=7)); Ln([xm,xm],[y1-0.4,ym],lw=0.5,c=K,z=7)
ax.annotate('',xy=(lc-0.3,ym),xytext=(xm,ym),arrowprops=dict(arrowstyle='-|>',lw=0.5,color=K,mutation_scale=8),zorder=7)
Ln([x1+0.08,x1+0.08],[y0,y1],lw=0.6,c=K,z=7)
# v37 (Cindi pin on the N gallery desks: 'turn these 90 degrees and put them next to the window'): 6 single desks, short end on the N glass,
# cushion seat beside each (east side); ~2.8 ft walkway kept along the void guard
for a,b,c,d in LA.WDESK:
    x0=a; odk(x0,84.35,x0+1.5,87.35); cy=85.85
    ax.add_patch(Circle((x0+2.25,cy),0.68,fc='white',ec=FL,lw=FLW,zorder=6)); ax.add_patch(Circle((x0+2.25,cy),0.47,fc='none',ec=FL,lw=0.22,zorder=6.1))
for a,b,c,d,sd in LA.PRIV2:
    odk(a,b,c,d)
    if sd=='ER': stool(a+0.5,d+0.15)
a,b,c,d=LA.GROUP_TABLE; odk(a,b,c,d)
for x in (a+0.3,a+2.3,a+4.3,a+6.3): stool(x,b-1.6); stool(x,d+0.2)
for cx,cy in LA.COLLAB2:
    odk(cx-2.2,cy-1.3,cx+2.2,cy+1.3)
    for ddx in (-1.1,1.1):
        for ddy in (-2.2,2.2): stool(cx+ddx-0.7,cy+ddy-0.7)
for x,y in LA.LOUNGE2: lounge(x,y)
_lab('210',941.8,63.5); _lab('110',939.5,75.0,'#8c8c8c')
