# 60" (5 ft) diameter wheelchair turning circles on the floor: bath + bedroom (ADA-1)
from matplotlib.patches import Circle as _TC
for _cx,_cy in ((801.35,-6.3),(807.42,-8.2)):
    ax.add_patch(_TC((_cx,_cy),2.5,fc='#C2D1DC',ec='none',alpha=0.35,zorder=6.63))
    ax.add_patch(_TC((_cx,_cy),2.5,fc='none',ec='#4E5661',lw=0.9,ls=(0,(5,3)),zorder=6.9))
    for _d in ((0.25,0),(0,0.25)): ax.plot([_cx-_d[0],_cx+_d[0]],[_cy-_d[1],_cy+_d[1]],color='#4E5661',lw=0.6,zorder=6.9)
# dump the patched ADA-1 geometry for the axon
import json as _js, pickle as _pk2, os as _os
if _os.environ.get('DUMP'):
    _bb=(795.3,-11.7,817.0,-1.2)
    def _inn(b): x0,y0,x1,y1=W(b); return _bb[0]<=(x0+x1)/2<=_bb[2] and _bb[1]<=(y0+y1)/2<=_bb[3]
    _items=[dict(m=i['m'],b=[i['b'][0]+G[0],i['b'][1]+G[1],i['b'][2]-ZF,i['b'][3]+G[0],i['b'][4]+G[1],i['b'][5]-ZF],top=i.get('top',0),kind=k) for k,L_ in (('i',IT),('w',WL)) for i in L_ if _inn(i['b'])]
    _dk=deck.intersection(sbox(790,-14,822,6))
    _dkp=[list(p.exterior.coords) for p in getattr(_dk,'geoms',[_dk]) if p.geom_type=='Polygon']
    _beams=[list(b[:6]) for b in _pk2.load(open(HERE+'data/struct9.pkl','rb')) if b[6].startswith('02 STRUCTURE (') and b[5]<=LV+0.1 and b[5]>=LV-3 and b[0]<822 and b[1]<6 and b[3]>790 and b[4]>-14]
    _cols=[c for c in C['cols'] if c[0]<822 and c[1]<6 and c[3]>790 and c[4]>-14 and c[2]<LV+12 and c[5]>LV-12]
    _js.dump(dict(items=_items,deck=_dkp,beams=_beams,cols=_cols,LV=LV,curtains=[c for c in S['curtains'] if 795<c['p'][0]+G[0]<817 and -12<c['p'][1]+G[1]<-1]),open('/tmp/work/ada/ada1_geom.json','w'))
    print('dumped',len(_items),len(_beams),len(_cols))
