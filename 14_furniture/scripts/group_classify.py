# raw_F*.json (from extract_style.py) -> furniture_F*.json: merged pieces + type/category per piece
import json,math,sys
D='/mnt/project-files/furniture_v1/'
def bb_union(a,b): return [min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
def gap(a,b):
    dx=max(0,max(a[0],b[0])-min(a[2],b[2])); dy=max(0,max(a[1],b[1])-min(a[3],b[3])); return max(dx,dy)
def area(b): return (b[2]-b[0])*(b[3]-b[1])
def zone(F,x,y,owner):
    if owner: return owner
    if F=='F1':
        if 795.5<=x<=825.5 and 7<=y<=72: return 'CAFE 102'
        if 825.5<=x<=905.5 and 30.5<=y<=52.6: return 'LOBBY 101'
        if 925.5<=x<=955.5 and 68.5<=y<=87.6: return 'LIBRARY 110'
        return 'COURTYARD'
    if F=='F2':
        if 925.5<=x<=955.5 and 68.5<=y<=87.6: return 'LIBRARY 110 GALLERY'
        if 925.5<=x<=955.5 and 49.5<=y<=68.6: return 'LIBRARY 210'
        if 845<=x<=861 and 30<=y<=50: return '205/206'
    return 'OPEN'
ROOMS={'201':'GUEST KITCHEN 201','202':'FITNESS 202','203':'LOCKERS 203','204':'JANITOR 204','207':'STORAGE 207','208':'LAUNDRY 208','209':'HOUSEKEEPING 209',
       'CAFE KITCHEN':'CAFE KITCHEN 103','ADJACENT OFFICE':'OFFICE 106','ADMIN SUITE':'ADMIN SUITE 107','TRASH ROOM':'TRASH 109','PUBLIC BATHROOMS 104/105':'BATHS 104/105','205':'BATHS 205/206','206':'BATHS 205/206'}
def _isround(q):
    import statistics
    xs=[v[0] for v in q['xy']]; ys=[v[1] for v in q['xy']]; cx=sum(xs)/len(xs); cy=sum(ys)/len(ys)
    r=[((x-cx)**2+(y-cy)**2)**0.5 for x,y in zip(xs,ys)]; m=sum(r)/len(r)
    return m>0 and statistics.pstdev(r)/m<0.03
def classify(z,ut,w,d,n,prims):
    a=w*d; circ=any(len(q['xy'])>=40 for q in prims)
    if n<=2 and not ut and abs(w-d)<0.15 and w<4.5 and all(q.get('codes') and 4 in q['codes'] for q in prims if not q['line']) and not any(q['line'] for q in prims) and len(prims[0]['xy'])<40:
        return ('Round low table' if z=='CAFE 102' else 'Round table','Tables + desks')
    L=lambda t,c:(t,c)
    if ut:   # inside a unit
        if 13.0<=w<=14.5 and 3.0<=d<=3.8: return L('Bunk bed pair (2 bunks head-to-foot)','Beds')
        if 6.5<=w<=7.2 and 3.0<=d<=3.8 and ut in('6-BED DORM','4-BED BUNK','8-BED DORM'): return L('Bunk bed (twin over twin)','Beds')
        if 6.3<=w<=7 and 4.8<=d<=5.4: return L('Queen bed','Beds')
        if 6.3<=w<=7 and 4.2<=d<4.8: return L('Full bed','Beds')
        if 6.3<=w<=7 and 2.9<=d<4.2: return L('Twin bed','Beds')
        if 7.8<=w<=8.4 and 1.8<=d<=2.2: return L('Window seat / daybed ledge','Seating')
        if 4.3<=w<=4.9 and 1.4<=d<=1.8: return L('Hanger bench (slatted)','Storage')
        if 3.0<=w<=4.2 and 1.5<=d<=2.0 and n>=8: return L('Hanger bench (slatted)','Storage')
        if 6.3<=w<=6.7 and 5.8<=d<=6.2: return L('Full bed + nightstand','Beds')
        if 3.3<=w<=3.7 and 3.2<=d<=3.6: return L('Armchair','Seating')
        if 3.3<=w<=3.7 and 2.7<=d<=3.1: return L('Desk / table','Tables + desks')
        if 0.9<=w<=1.1 and 0.9<=d<=1.1: return L('Compact wall sink','Bath fixtures')
        if 1.4<=w<=1.6 and 0.9<=d<=1.1: return L('Nightstand','Tables + desks')
        if 3.0<=w<=3.4 and 1.7<=d<=2.0: return L('Desk','Tables + desks')
        if 6.0<=w<=8 and d<=2.0 and ut=='SHOWERS': return L('Vanity, 3 basins' if d>1 else 'Shower curtain / glass front','Bath fixtures')
        if 3.6<=w<=3.9 and 1.0<=d<=1.3: return L('Double-basin vanity','Bath fixtures')
        if 4.4<=w<=4.8 and 1.0<=d<=1.3: return L('Double-basin vanity','Bath fixtures')
        if 1.6<=w<=2.1 and 1.1<=d<=1.5 and n>=4 and not circ: return L('WC (toilet)','Bath fixtures')
        if 1.2<=w<=1.6 and 0.9<=d<=1.5 and circ: return L('Nightstand + lamp','Tables + desks')
        if 1.2<=w<=1.6 and 1.0<=d<=1.5 and n>=4: return L('Wall-hung sink','Bath fixtures')
        if 1.2<=w<=1.6 and 1.0<=d<=1.5: return L('Desk chair / stool','Seating')
        if 1.8<=w<=2.2 and 1.2<=d<=1.5: return L('Desk chair','Seating')
        if 2.2<=w<=2.6 and 1.3<=d<=1.7: return L('Wall-hung sink (ADA)','Bath fixtures')
        if 3.3<=w<=3.7 and 1.5<=d<=1.9: return L('Shower bench (slatted)','Bath fixtures')
        if 6.0<=w<=6.6 and 4.8<=d<=5.4: return L('Queen bed','Beds')
        if 6.0<=w<=6.4 and 2.5<=d<=2.9: return L('Roll-in shower area','Bath fixtures')
        if w<=0.4: return L('Floor drain','Bath fixtures')
        if d<0.05: return L('Curtain track','Soft furnishings')
        if 1.5<=w<=1.8 and 1.5<=d<=1.8: return L('Shower seat (fold-down)','Bath fixtures')
        return L('Other unit item','Other')
    Z=z
    if Z in('CAFE 102',):
        if circ and n==1: return L('Planting (mound)','Planting')
        if 2.0<=w<=3.3 and 2.0<=d<=3.3 and n==3: return L('Low lounge chair','Seating')
        if 5<=w<=6 and d<=2.2: return L('Low planter','Planters')
        if w>5.5 and n>=3: return L('Planter island + seat ledge (with planting)','Planters')
        if 2.0<=w<=2.8 and 1.9<=d<=2.8 and n<=2: return L('Low lounge chair','Seating')
        if 3.0<=w<=3.4 and 2.0<=d<=2.7: return L('Low table','Tables + desks')
        if w>=8: return L('Wall planter / coffee bar','Planters')
        return L('Cafe item','Other')
    if Z=='COURTYARD':
        if circ and n<=2: return L('Planting / planter (round)','Planting')
        if w>5 and d<1: return L('Courtyard bench','Seating')
        if w>=6: return L('Courtyard planter + seat','Planters')
        if 1.8<=w<=3.4 and 1.8<=d<=3.4 and n<=3: return L('Courtyard lounge chair','Seating')
        return L('Courtyard furniture','Seating')
    if 'LIBRARY' in Z:
        if d<0.05: return None
        if w>=6 and d<=1.3: return L('Bookshelf (low, void edge)','Storage')
        if 3.0<=w<=3.3 and 2.0<=d<=2.7 and n==3: return L('Lounge chair','Seating')
        if 2.4<=w<=2.7 and 1.9<=d<=2.7 and n==3: return L('Reading chair','Seating')
        if 3.8<=w<=4.0 and 1.7<=d<=2.1: return L('Two-seat bench / sofa','Seating')
        if 2.9<=w<=3.1 and 2.8<=d<=3.0: return L('Carrel desk + seat','Tables + desks')
        if 3.4<=w<=3.7 and 1.5<=d<=3.3: return L('Book stack / shelf','Storage')
        if 5.0<=w<=6 and d<=1.3: return L('Bookshelf (low, void edge)','Storage')
        if 2.9<=w<=3.2 and 1.4<=d<=1.6: return L('Study carrel desk','Tables + desks')
        if 1.2<=w<=1.5 and 1.2<=d<=1.5: return L('Chair / cushion seat','Seating')
        if w>=4 and d>=2: return L('Library table','Tables + desks')
        return L('Library item','Other')
    if 'KITCHEN' in Z:
        if w>=10 and d<=3.6: return L('Kitchen counter run (with appliances)','Kitchen')
        if 1.2<=w<=1.5 and 1.2<=d<=1.5: return L('Bar stool','Seating')
        if 2.4<=w<=2.8 and 2.3<=d<=2.8: return L('Refrigerator / pantry (tall)','Kitchen')
        if w>=8 and d>=3: return L('Dining / island table','Tables + desks')
        if 5<=w<=7.5 and d<=2.6: return L('Prep table / counter','Kitchen')
        return L('Kitchen equipment','Kitchen')
    if 'BATHS' in Z or Z=='205/206' or 'LOCKERS' in Z:
        if 1.6<=w<=2.1 and d>=1.1 and n>=3: return L('WC (toilet)','Bath fixtures')
        if 3.4<=w<=4.6 and d<=2.0 and n>=4: return L('Vanity + basins','Bath fixtures')
        if 3.4<=w<=3.6 and 2.3<=d<=2.7: return L('Vanity + basin','Bath fixtures')
        if d<=0.8 and w>=1.8: return L('Stall partition / grab bar','Bath fixtures')
        if d<=0.15: return L('Stall partition','Bath fixtures')
        if 3.0<=w<=3.6 and 3.0<=d<=3.6: return L('Shower stall (tiled pan)','Bath fixtures')
        if 2.2<=w<=2.6 and 1.6<=d<=2.0: return L('Vanity + basin','Bath fixtures')
        if 3.3<=w<=3.5 and d<=1.1: return L('Bench','Seating')
        if 4.4<=w<=4.8 and 1.3<=d<=1.6: return L('Lockers (6 ft)','Storage')
        return L('Bath item','Other')
    if 'FITNESS' in Z:
        if w>=9: return L('Exercise mat area','Fitness')
        if w>=7: return L('Weight bench / rack','Fitness')
        if 3.5<=w<=4.2 and d<=1.5: return L('Dumbbell rack','Fitness')
        return L('Treadmill / bike','Fitness')
    if 'LAUNDRY' in Z:
        if 2.2<=w<=2.6 and 2.2<=d<=2.6: return L('Washer / dryer','Laundry')
        return L('Folding counter / sink','Laundry')
    if 'HOUSEKEEPING' in Z:
        if w>=10: return L('Linen shelving','Storage')
        if 3.8<=w<=4.2: return L('Housekeeping cart','Service')
        return L('Shelving / sink','Storage')
    if 'STORAGE' in Z or 'JANITOR' in Z or 'TRASH' in Z:
        if 'TRASH' in Z: return L('Trash / recycling bin','Service')
        if 'JANITOR' in Z: return L('Mop sink / shelf','Service')
        return L('Storage shelving','Storage')
    if 'OFFICE' in Z or 'ADMIN' in Z:
        if 1.2<=w<=1.6 and d>=1.2: return L('Office chair','Seating')
        if 4.5<=w<=5.2 and 2.1<=d<=2.5: return L('Office desk','Tables + desks')
        if 3.7<=w<=4 and 2.3<=d<=2.5: return L('Office desk (small)','Tables + desks')
        if w>=5 and d<=1.0: return L('Storage cabinet / shelf','Storage')
        if 6.5<=w<=7.2 and 2.8<=d<=3.2: return L('Meeting table','Tables + desks')
        return L('Office item','Other')
    if Z=='LOBBY 101':
        if w>=8 or d>=2.3: return L('Reception desk (part)','Tables + desks')
        return L('Lobby item','Other')
    return L('Other item','Other')

ALL=[]
for F in ['F1','F2','F3','F4','F5']:
    R=json.load(open(D+f'raw_{F}.json'))
    P=[dict(bbox=p['bbox'],prims=p['prims'],owner=p['owner'],unittype=p['unittype']) for p in R['pieces']]
    # merge pieces whose box sits inside a bigger piece's box (planter rings + soil + plants, pillows on beds)
    P.sort(key=lambda p:-area(p['bbox']))
    i=0
    while i<len(P):
        a=P[i]['bbox']; j=i+1
        while j<len(P):
            b=P[j]['bbox']
            if (P[j]['owner'] or '')==(P[i]['owner'] or '') and area(a)<400 and b[0]>=a[0]-0.1 and b[1]>=a[1]-0.1 and b[2]<=a[2]+0.1 and b[3]<=a[3]+0.1 \
               and not (all(q['line'] for q in P[j]['prims']) and min(b[2]-b[0],b[3]-b[1])<0.05):
                P[i]['prims']+=P[j]['prims']; P.pop(j)
            else: j+=1
        i+=1
    # merge small parts (posts, tanks, ladders, pillows) into the touching bigger piece
    changed=True
    while changed:
        changed=False
        P.sort(key=lambda p:area(p['bbox']))
        for i,p in enumerate(P):
            if area(p['bbox'])>=2.0 or len(p['prims'])==0: continue
            if all(q['line'] for q in p['prims']) and min(p['bbox'][2]-p['bbox'][0],p['bbox'][3]-p['bbox'][1])<0.05: continue   # curtain tracks
            best=None
            for j,q in enumerate(P):
                if j==i or area(q['bbox'])<=area(p['bbox']): continue
                if (q['owner'] or '')!=(p['owner'] or ''): continue
                g=gap(p['bbox'],q['bbox'])
                if g<=0.12 and (best is None or g<best[0]): best=(g,j)
            if best:
                q=P[best[1]]; q['bbox']=bb_union(q['bbox'],p['bbox']); q['prims']+=p['prims']; P.pop(i); changed=True; break
    out=[]
    for k,p in enumerate(P):
        x0,y0,x1,y1=p['bbox']; w,d=sorted((x1-x0,y1-y0),reverse=True); cx,cy=(x0+x1)/2,(y0+y1)/2
        z=p['owner'] or zone(F,cx,cy,'')
        z=ROOMS.get(z,z)
        if 6.8<=w<=7.2 and 6.3<=d<=6.7 and len(p['prims'])==1 and not p['unittype']: continue   # core landing fills, not furniture
        r=classify(z,p['unittype'],w,d,len(p['prims']),p['prims'])
        if r is None: continue
        t,c=r
        # prims relative to the centre (so the editor can move/rotate them)
        prims=[]
        for q in p['prims']:
            prims.append(dict(xy=[[round(v[0]-cx,3),round(v[1]-cy,3)] for v in q['xy']],codes=q.get('codes'),fc=q['fc'],ec=q['ec'],lw=q['lw'],ls=q['ls'],closed=q['closed'],z=q['z']))
        out.append(dict(id=f'{F}-{k+1:03d}',floor=F,type=t,cat=c,zone=z,unit=p['owner'] if p['unittype'] else '',unittype=p['unittype'],
                        cx=round(cx,3),cy=round(cy,3),w=round(x1-x0,2),h=round(y1-y0,2),rot=0,prims=prims))
    json.dump(dict(floor=F,pieces=out),open(D+f'furniture_{F}.json','w'))
    ALL+=out
from collections import Counter
c=Counter((p['cat'],p['type']) for p in ALL)
for k,v in sorted(c.items()): print(v,k)
print(len(ALL))
