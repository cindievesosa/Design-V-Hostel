# v34 kitchens (Cindi 2026-12-03 8:46pm ET: "use these plan images of furniture for both kitchens", Tami Faulkner kitchen plan reference):
# drawn kitchen symbols - counters with dashed uppers, ranges with grates, sinks with faucet, tall fridges, dishwasher, island with overhang + stools,
# open shelving hatch, hood dashed above. exec'd inside floor_plan_v34.py after the rooms (uses ax, R, Ln, K, FL, FLW, Circle, Rectangle, np).
CUTLW=1.1
def kcounter(x0,y0,x1,y1,wall='S',uppers=True):
    R(x0,y0,x1,y1,z=6.2,lw=0.5)
    if uppers:                                   # upper cabinets above the cut, dashed 1.1 ft off the wall
        if wall=='S': Ln([x0,x1],[y0+1.1]*2,lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
        if wall=='N': Ln([x0,x1],[y1-1.1]*2,lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
        if wall=='W': Ln([x0+1.1]*2,[y0,y1],lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
        if wall=='E': Ln([x1-1.1]*2,[y0,y1],lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
def _grate(cx,cy,s):
    R(cx-s/2,cy-s/2,cx+s/2,cy+s/2,z=6.4,lw=0.35); Ln([cx-s/2,cx+s/2],[cy,cy],lw=0.2,z=6.41); Ln([cx,cx],[cy-s/2,cy+s/2],lw=0.2,z=6.41)
    ax.add_patch(Circle((cx,cy),s*0.18,fc='white',ec=FL,lw=0.3,zorder=6.42))
def krange(x0,y0,x1,y1,wall='S',griddle=True):   # 6 burner range (grates) + griddle, knob strip on the front
    R(x0,y0,x1,y1,z=6.35,lw=0.6)
    horiz=wall in ('S','N'); L=(x1-x0) if horiz else (y1-y0); D=(y1-y0) if horiz else (x1-x0)
    n=3 if L<3.4 else 4; s=min(L/(n+0.6),D*0.38)
    def P(u,v):   # u along the wall, v out from the wall
        if wall=='S': return x0+u, y0+v
        if wall=='N': return x0+u, y1-v
        if wall=='W': return x0+v, y0+u
        return x1-v, y0+u
    us=[L*(i+0.5)/n for i in range(n)]
    for k,u in enumerate(us):
        if griddle and k==n//2 and n==3:
            a=P(u-s/2,D*0.15); b=P(u+s/2,D*0.15+2*s*1.05)
            R(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]),z=6.4,lw=0.35)
            for f in np.linspace(0.15,0.85,6):
                p,q=P(u-s/2+0.05,D*0.15+f*2*s*1.05),P(u+s/2-0.05,D*0.15+f*2*s*1.05); Ln([p[0],q[0]],[p[1],q[1]],lw=0.15,z=6.41)
            continue
        for v in (D*0.15+s*0.55,D*0.15+s*1.6): _grate(*P(u,v),s)
    a,b=P(0.15,D-0.22),P(L-0.15,D-0.22); Ln([a[0],b[0]],[a[1],b[1]],lw=0.3,z=6.41)
    for u in np.linspace(0.4,L-0.4,6): ax.add_patch(Circle(P(u,D-0.11),0.05,fc=FL,ec=FL,lw=0.2,zorder=6.42))
def khood(x0,y0,x1,y1): R(x0,y0,x1,y1,fc='none',ec=FL,lw=0.35,z=6.6,ls=(0,(4,2)))
def ksink(cx,cy,wall='S',w=2.6,d=1.5,bowls=2):    # under-mount sink(s) + faucet on the wall side
    horiz=wall in ('S','N','I')
    ww,dd=(w,d) if horiz else (d,w)
    if bowls==1: R(cx-ww/2,cy-dd/2,cx+ww/2,cy+dd/2,r=0.15,z=6.4,lw=0.45)
    else:
        if horiz:
            g=w/bowls
            for k in range(bowls): R(cx-w/2+k*g+0.05,cy-d/2,cx-w/2+(k+1)*g-0.05,cy+d/2,r=0.12,z=6.4,lw=0.45)
        else:
            g=w/bowls
            for k in range(bowls): R(cx-d/2,cy-w/2+k*g+0.05,cx+d/2,cy-w/2+(k+1)*g-0.05,r=0.12,z=6.4,lw=0.45)
    fx,fy={'S':(cx,cy-dd/2-0.22),'N':(cx,cy+dd/2+0.22),'W':(cx-ww/2-0.22,cy),'E':(cx+ww/2+0.22,cy),'I':(cx,cy-dd/2-0.22)}[wall]
    ax.add_patch(Circle((fx,fy),0.09,fc='white',ec=FL,lw=0.35,zorder=6.45)); Ln([fx,cx],[fy,cy],lw=0.3,z=6.44)
def kfridge(x0,y0,x1,y1,wall='S',split=True):       # tall unit (cut): door line at the front, french doors split
    R(x0,y0,x1,y1,ec=K,lw=CUTLW,z=6.3)
    if wall=='S': Ln([x0,x1],[y1-0.18]*2,lw=0.35,c=K,z=6.35); split and Ln([(x0+x1)/2]*2,[y1-0.18,y1],lw=0.35,c=K,z=6.35)
    if wall=='E': Ln([x0+0.18]*2,[y0,y1],lw=0.35,c=K,z=6.35); split and Ln([x0,x0+0.18],[(y0+y1)/2]*2,lw=0.35,c=K,z=6.35)
    if wall=='N': Ln([x0,x1],[y0+0.18]*2,lw=0.35,c=K,z=6.35)
def kdw(x0,y0,x1,y1):  R(x0+0.04,y0+0.04,x1-0.04,y1-0.04,fc='none',ec=FL,lw=0.3,z=6.42,ls=(0,(1.5,1.2)))   # dishwasher under the counter
def kstool(cx,cy,s=1.35): R(cx-s/2,cy-s/2,cx+s/2,cy+s/2,r=0.25,z=6.1); R(cx-s/2+0.17,cy-s/2+0.17,cx+s/2-0.17,cy+s/2-0.17,r=0.18,lw=0.22,z=6.15)
def kshelf(x0,y0,x1,y1,step=0.28,cut=True):          # open shelving: hatched like the reference pantry shelves
    R(x0,y0,x1,y1,ec=K if cut else FL,lw=CUTLW if cut else 0.5,z=6.3)
    if x1-x0>=y1-y0:
        for t in np.arange(x0+step,x1-0.05,step): Ln([t,t],[y0,y1],lw=0.15,z=6.32)
    else:
        for t in np.arange(y0+step,y1-0.05,step): Ln([x0,x1],[t,t],lw=0.15,z=6.32)
def kisland(x0,y0,x1,y1,seat='N',ov=1.0):
    R(x0,y0,x1,y1,z=6.2,lw=0.55)
    if seat=='N': Ln([x0,x1],[y1-ov]*2,lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
    if seat=='S': Ln([x0,x1],[y0+ov]*2,lw=0.3,c=FL,z=6.25,ls=(0,(3,2)))
def ktable(x0,y0,x1,y1): R(x0,y0,x1,y1,z=6.2,lw=0.5); R(x0+0.12,y0+0.12,x1-0.12,y1-0.12,z=6.21,lw=0.2)
def kprep(x0,y0,x1,y1):                               # stainless prep table, undershelf dashed
    R(x0,y0,x1,y1,z=6.2,lw=0.5); R(x0+0.2,y0+0.2,x1-0.2,y1-0.2,fc='none',ec=FL,lw=0.25,z=6.22,ls=(0,(2,1.5)))

def kitchen_201():   # F2 guest kitchen 201, interior x796.2-824.8, y-10.75..8.85; island + 2 cooking walls
    kcounter(798.3,-10.75,817.8,-8.65,'S'); kcounter(796.2,-10.75,798.3,7.0,'W')
    krange(800.3,-10.75,803.3,-8.65,'S'); khood(800.0,-10.75,803.6,-8.15)            # cooking wall 1 (south)
    ksink(808.2,-9.7,'S',3.0,1.45,2); kdw(810.0,-10.65,812.0,-8.75)
    krange(796.2,-2.0,798.3,1.0,'W'); khood(796.2,-2.3,798.9,1.3)                    # cooking wall 2 (west)
    kfridge(818.0,-10.75,820.55,-8.2,'S'); kfridge(820.55,-10.75,823.1,-8.2,'S'); kshelf(823.1,-10.75,824.8,-8.2)   # 2 fridges + pantry shelves
    kisland(802.5,-5.0,813.5,-1.0,'N'); ksink(805.4,-3.65,'I',1.6,1.3,1)                # island: prep sink, seats on the north overhang
    for x in (807.2,809.4,811.6): kstool(x,-0.2)
    ktable(819.6,-6.2,822.6,5.0)                                                       # communal table, east
    for y in (-5.1,-2.85,-0.6,1.65,3.9): kstool(818.75,y); kstool(823.45,y)
    kcounter(799.0,7.35,813.6,8.85,'N',uppers=False)                                   # window bar on the north glass
    for x in np.linspace(800.2,812.4,6): kstool(x,6.5)
def kitchen_103():   # F1 cafe kitchen 103, interior x796.2-824.8, y-10.75..6.35; commercial line for the cafe
    kcounter(798.4,-10.75,816.0,-8.25,'S')
    krange(800.4,-10.75,803.4,-8.25,'S',griddle=False); krange(803.4,-10.75,806.4,-8.25,'S'); krange(807.9,-10.75,810.9,-8.25,'S',griddle=False)
    R(806.45,-10.7,807.85,-8.3,z=6.36,lw=0.5); R(806.65,-10.5,807.65,-9.0,r=0.08,z=6.37,lw=0.3)      # fryer
    khood(800.0,-10.75,811.3,-7.25)
    kcounter(796.2,-10.75,798.4,6.35,'W')
    ksink(797.3,-3.0,'W',6.0,1.5,3); R(796.3,0.6,798.3,2.9,ec=K,lw=0.6,z=6.4); ax.add_patch(Circle((797.3,1.75),0.7,fc='none',ec=FL,lw=0.35,zorder=6.45))   # 3-bowl sink + dish machine
    # walk-in cooler (model box 816.3-824.8 x -10.75..-2.75): insulated panels, door on the west, shelving inside
    R(816.3,-10.75,824.8,-2.75,fc='white',ec=K,lw=CUTLW,z=6.3); R(816.63,-10.42,824.47,-3.08,fc='none',ec=K,lw=0.6,z=6.31)
    ax.add_patch(Rectangle((818.0,-3.15),2.8,0.45,fc='white',ec='none',zorder=6.33))      # door on the north face, swinging out
    ax.add_patch(Rectangle((818.0,-2.75),0.13,2.8,fc='white',ec=K,lw=0.8,zorder=6.4)); ax.add_patch(matplotlib.patches.Arc((818.0,-2.75),5.6,5.6,theta1=0,theta2=90,color=K,lw=0.5,zorder=6.4))
    kshelf(822.9,-10.4,824.45,-3.1,cut=False); kshelf(817.0,-10.4,822.9,-9.0,cut=False)
    for a in (802.0,809.5): kprep(a,-4.6,a+6.0,-2.1)                                    # two stainless prep tables
    kfridge(822.3,-1.6,824.8,1.2,'E',split=False); kfridge(822.3,1.2,824.8,4.0,'E',split=False)   # reach-ins
    kcounter(800.0,4.35,812.0,6.35,'N',uppers=False); R(800.2,4.55,811.8,6.15,fc='none',ec=FL,lw=0.3,z=6.25,ls=(0,(4,2)))   # pass / plating counter to the cafe, heat lamps over
    ksink(819.8,5.6,'N',1.3,1.0,1)                                                      # hand sink by the door
