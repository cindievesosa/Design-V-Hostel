import json,sys,os
d=json.load(open(sys.argv[1])); OUTS=sys.argv[2]; SKIN=sys.argv[3]; FY,FX=float(sys.argv[4]),float(sys.argv[5]); CIRC=json.loads(sys.argv[6]); BX1,BY1=float(sys.argv[7]),float(sys.argv[8])
SAND='#C9B79F'; CLT='#E6DCCB'; WHITE='#FBFBF9'; FROST='#C2D1DC'
COL={'clt':CLT,'band':CLT,'liner':'#F5F5F2','mosaic':'#EEF1F2','floor':'#E6DCCB','woodfloor':'#DCCDB6','mosaicfloor':'#F0F1EF',
 'slat':SAND,'oak':SAND,'counter':SAND,'birchbase':SAND,'door':'#D8CAB3','linen':WHITE,'duvet':WHITE,'throw':os.environ.get('THROWC','#DDE4E9') if 'os' in dir() else '#DDE4E9','rug':'#ECE7DE',
 'basin':WHITE,'chrome':'#B9BEC4','metal':'#B9BEC4','glass':FROST,'mirror':'#DDE3E8','shade':WHITE,'lamp':WHITE,'shoe':'#D8CAB3',
 'coat1':'#E4E6E8','coat2':'#D5D9DD','towel':WHITE,'fabric':'#ECE7DE','skin':SKIN,'skinflat':SKIN,'cushion':WHITE,'cane':SAND,'drawer':SAND,'frostdoor':'#EEF0F0','terrazzo':'#EEEDEA'}
LOW=2.5; HIGH=8.0
import os
if os.environ.get('WHITEFURN'):
    for _m in ('slat','counter','birchbase','shoe','coat1','coat2','towel','fabric','rug','shade','lamp','cushion'): COL[_m]='#FBFBF9'
if os.environ.get('WHITEALL'):
    for _m in ('oak','cane','drawer','door'): COL[_m]='#FBFBF9'
B=[]
for i in d['items']:
    m=i['m']; x0,y0,z0,x1,y1,z1=i['b']
    if m=='clt' and abs(x0-803.3)<0.02 and abs(y0+3.03)<0.02 and abs(x1-804.5)<0.02: x1=804.83   # 8B-2 bath-suite jamb: one L with the partition
    if m not in COL: print('skip',m); continue
    wallish=m in ('clt','skin','skinflat','liner','mosaic','band','glass','metal','chrome','mirror','towel','fabric','door','frostdoor')
    front=(y1<FY) or ((x1<FX) if FX>0 else (x0>-FX))
    cut=LOW if (front and wallish) or (front and z0>LOW) else HIGH
    if z0>=cut-0.5: continue
    cz=min(z1,cut)
    kind='skin' if m.startswith('skin') else ('wall' if m in ('clt','liner','mosaic','band') else ('glass' if m=='glass' else ('floor' if m in ('floor','woodfloor','mosaicfloor') else 'furn')))
    B.append(dict(b=[x0,y0,z0,x1,y1,cz],c=COL[m],k=kind,cut=cz<z1-1e-6,m=m))
LV=d['LV']
_bc=[float(v) for v in os.environ.get('BCLIP','-1e9,-1e9,1e9,1e9').split(',')]
for b in [b for b in d['beams'] if b[5]-b[2]<3]:
    _x0,_y0,_x1,_y1=max(b[0],_bc[0]),max(b[1],_bc[1]),min(b[3],BX1,_bc[2]),min(b[4],BY1,_bc[3])
    if _x1>_x0 and _y1>_y0: B.append(dict(b=[_x0,_y0,b[2]-LV,_x1,_y1,b[5]-LV-0.67],c='#DDD1BF',k='beam',cut=False,m='beam'))
_cs=[float(v) for v in os.environ.get('COLSHIFT','0,0').split(',')]
for c in d['cols']:
    c=[c[0]+_cs[0],c[1]+_cs[1],c[2],c[3]+_cs[0],c[4]+_cs[1],c[5]]
    z0=max(c[2]-LV,-1.67); z1=min(c[5]-LV,HIGH if c[1]>FY else LOW)
    if z1>z0: B.append(dict(b=[c[0],c[1],z0,c[3],c[4],z1],c=SAND,k='column',cut=c[5]-LV>z1,m='col'))
json.dump(dict(boxes=B,deck=d['deck'],circles=CIRC),open(OUTS,'w'))
print(len(B))
