import json,collections,csv
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
D='/mnt/project-files/furniture_v1/'; O=D+'taxonomy/'
PRE={'Beds':'BED','Bath fixtures':'BTH','Seating':'SEA','Tables + desks':'TAB','Storage':'STO','Kitchen':'KIT','Laundry':'LAU','Fitness':'FIT','Planters':'PLA','Planting':'PLT','Service':'SRV','Soft furnishings':'SOF','Other':'OTH'}
ORD=list(PRE)
FL=['F1','F2','F3','F4','F5']
P=[]
for F in FL: P+=json.load(open(D+f'furniture_{F}.json'))['pieces']
def fi(v):
    i=round(v*12); return f"{i//12}'-{i%12}\""
T=collections.OrderedDict()
for p in sorted(P,key=lambda p:(ORD.index(p['cat']),p['type'])):
    T.setdefault((p['cat'],p['type']),[]).append(p)
code={};n=collections.Counter()
for (c,t) in T: n[c]+=1; code[(c,t)]=f"{PRE[c]}-{n[c]:02d}"
wb=Workbook(); ws=wb.active; ws.title='Taxonomy'
H=['Code','Category','Type','Total','F1','F2','F3','F4','F5','Typical size (W x D)','Where it is used','Replace with detailed 3D? (Y/N)','3D model file / notes']
ws.append(H)
rows=[]
for k,ps in T.items():
    cnt=collections.Counter(p['floor'] for p in ps)
    sz=collections.Counter((round(min(p['w'],p['h'])*4)/4,round(max(p['w'],p['h'])*4)/4) for p in ps).most_common(1)[0][0]
    where=collections.Counter((p['unittype'] or p['zone'] or '').title() if p['unit'] else (p['zone'] or '') for p in ps)
    wh=', '.join(w for w,_ in where.most_common(4) if w)
    r=[code[k],k[0],k[1],len(ps)]+[cnt.get(F,0) or '' for F in FL]+[f"{fi(sz[0])} x {fi(sz[1])}",wh,'','']
    ws.append(r); rows.append(r)
ws.append([]); ws.append(['','','TOTAL',len(P)]+[sum(1 for p in P if p['floor']==F) for F in FL])
for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='33383F'); c.alignment=Alignment(wrap_text=True,vertical='center')
for col,w in zip('ABCDEFGHIJKLM',[9,16,38,7,5,5,5,5,5,16,40,16,30]): ws.column_dimensions[col].width=w
ws.freeze_panes='D2'
w2=wb.create_sheet('Every piece')
H2=['Piece id','Code','Type','Category','Floor','Room / unit','Unit type','X (ft)','Y (ft)','W (ft)','D (ft)']
w2.append(H2); rows2=[]
for p in sorted(P,key=lambda p:p['id']):
    r=[p['id'],code[(p['cat'],p['type'])],p['type'],p['cat'],p['floor'],p['zone'],p['unittype'] or '',round(p['cx'],2),round(p['cy'],2),round(p['w'],2),round(p['h'],2)]
    w2.append(r); rows2.append(r)
for c in w2[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='33383F')
for col,w in zip('ABCDEFGHIJK',[10,9,38,16,6,14,18,9,9,8,8]): w2.column_dimensions[col].width=w
w2.freeze_panes='A2'; w2.auto_filter.ref=w2.dimensions
wb.save(O+'Furniture_Taxonomy_v1.xlsx')
for name,h,rs in [('Furniture_Taxonomy_v1.csv',H,rows),('Furniture_Every_Piece_v1.csv',H2,rows2)]:
    with open(O+name,'w',newline='') as f: w=csv.writer(f); w.writerow(h); w.writerows(rs)
json.dump({f"{k[0]}|{k[1]}":v for k,v in code.items()},open(O+'codes.json','w'),indent=0)
print(len(T),'types',len(P),'pieces')
