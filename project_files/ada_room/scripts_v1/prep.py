import json
d=json.load(open('/tmp/work/ada/ada1_geom.json'))
SAND='#C9B79F'; CLT='#E6DCCB'; WHITE='#FBFBF9'; FROST='#C2D1DC'
COL={'clt':CLT,'band':CLT,'liner':'#F5F5F2','mosaic':'#EEF1F2','floor':'#E6DCCB','woodfloor':'#DCCDB6','mosaicfloor':'#F0F1EF',
 'slat':SAND,'oak':SAND,'counter':SAND,'birchbase':SAND,'door':'#D8CAB3','linen':WHITE,'duvet':WHITE,'throw':FROST,'rug':'#ECE7DE',
 'basin':WHITE,'chrome':'#B9BEC4','metal':'#B9BEC4','glass':FROST,'mirror':'#DDE3E8','shade':WHITE,'lamp':WHITE,'shoe':'#D8CAB3',
 'coat1':'#E4E6E8','coat2':'#D5D9DD','towel':WHITE,'fabric':'#ECE7DE','skin':'#E9E2D5','skinflat':'#E9E2D5','cushion':WHITE,'cane':SAND}
LOW=2.5; HIGH=8.0
B=[]
for i in d['items']:
    m=i['m']; x0,y0,z0,x1,y1,z1=i['b']
    if m not in COL: print('skip',m); continue
    wallish=m in ('clt','skin','skinflat','liner','mosaic','band','glass','metal','chrome','mirror','towel','fabric')
    front=(y1<-10.4) or (x1<796.6)
    cut=LOW if (front and wallish) or (front and z0>LOW) else HIGH
    if z0>=cut: continue
    cz=min(z1,cut)
    kind='skin' if m.startswith('skin') else ('wall' if m in ('clt','liner','mosaic','band') else ('glass' if m=='glass' else ('floor' if m in ('floor','woodfloor','mosaicfloor') else 'furn')))
    B.append(dict(b=[x0,y0,z0,x1,y1,cz],c=COL[m],k=kind,cut=cz<z1-1e-6,m=m))
LV=d['LV']
for b in [b for b in d['beams'] if b[5]-b[2]<3]: B.append(dict(b=[b[0],b[1],b[2]-LV,min(b[3],818.0),min(b[4],0.5),b[5]-LV-0.67],c='#DDD1BF',k='beam',cut=False,m='beam'))
for c in d['cols']:
    z0=max(c[2]-LV,-1.67); z1=min(c[5]-LV,HIGH if c[1]>-10.4 else LOW)
    if z1>z0: B.append(dict(b=[c[0],c[1],z0,c[3],c[4],z1],c=SAND,k='column',cut=c[5]-LV>z1,m='col'))
json.dump(dict(boxes=B,deck=d['deck'],circles=[[801.35,-6.3],[807.42,-8.2]]),open('scene.json','w'))
print(len(B))
