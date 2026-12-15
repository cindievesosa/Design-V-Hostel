# build render groups for a perspective section. usage: scene.py <axis y|x> <cut> <keep: -1 keep below cut, +1 above> <outdir>
XBEAM=lambda d: 'Timber Roof' in d['layer'] and (d['V'][:,2].max()-d['V'][:,2].min())>0.9   # Cindi: only the original structure's beams (no lobby roof joists)
NOFURN=lambda L: os.environ.get('NOFURN') and (L[:2] in ('10','11') or 'furniture' in L.lower() or 'reception' in L.lower())   # set NOFURN=1 to hide furniture (Cindi showed it again 2026-12-07)
import sys,os,json,pickle,colorsys,collections,numpy as np
AX,CUT,KEEP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; os.makedirs(OUT,exist_ok=True)
ai=1 if AX=='y' else 0
D=[d for d in pickle.load(open('v9.pkl','rb')) if 'Fire stairs' not in d['layer'] and not NOFURN(d['layer']) and not XBEAM(d)]+pickle.load(open('extra.pkl','rb'))
for d in D:   # Cindi: bridges sit ON TOP of the beams -> lift the 8 in decks so their underside = beam top (floor level)
    if d['layer'][:2] in ('07','08','12'): d['V']=d['V'].copy(); d['V'][:,2]+=0.667   # v21 (Cindi): units + their PV move up with the bridges so unit floors align with the platform
T=pickle.load(open('trees12.pkl','rb'))
# v36 (Cindi: "the top of these are also wood" + "keep the colours consistent"): above each room door the small polycarbonate
# patch is dropped so the CLT header shows - door + header read as one wood panel, same Sandstone
D=[d for d in D if not (d['layer'][:2] in ('04','05') and 'polycarbonate' in d['layer'].split('::')[-1] and (lambda e: min(e[0],e[1])<0.4 and max(e[0],e[1])<4.0 and e[2]<6)(d['V'].max(0)-d['V'].min(0)))]
for d in D:
    if d['layer'][:2] in ('04','05') and 'polycarbonate' in d['layer'].split('::')[-1]: d['color']='#8e9da7'   # all room polycarbonate one colour
# v36 (Cindi: "this should show glass and mullions"): where a room has a glazed wall (glass + doors, Frost Blue panes), open the
# polycarbonate skin + CLT lining in front of it so the glass and its timber mullions show; room glass reads stronger
import collections as _co
_GL=_co.defaultdict(list)
for d in D:
    if d['layer'].endswith('glass + doors') and d['color'].lower()=='#aac8d7': _GL[d['layer'].rsplit('::',1)[0]].append((d['V'].min(0),d['V'].max(0)))
for d in D:
    room=d['layer'].rsplit('::',1)[0]
    if room not in _GL or not ('polycarbonate' in d['layer'].split('::')[-1] or 'CLT' in d['layer'].split('::')[-1]): continue
    P=d['V'][d['F']]; keep=np.ones(len(P),bool)
    for lo,hi in _GL[room]:
        thin=1 if (hi-lo)[1]<(hi-lo)[0] else 0          # glass plane normal axis (y or x)
        c=P.mean(1); flat=np.ptp(P[:,:,thin],axis=1)<0.01
        near=np.abs(c[:,thin]-(lo[thin]+hi[thin])/2)<0.8
        o=1-thin; inside=(c[:,o]>lo[o]-0.2)&(c[:,o]<hi[o]+0.2)&(c[:,2]>lo[2]-0.3)&(c[:,2]<hi[2]+0.3)
        keep&=~(flat&near&inside)
    d['F']=d['F'][keep]
for d in D:   # v31 (Cindi: "these areas should have wooden doors"): room doors (v78 plans) sit behind the polycarbonate skin in v9 -> bring them to the outer face
    if d['layer'].endswith('glass + doors') and d['color'].lower()=='#b08456':
        lo=d['V'].min(0); hi=d['V'].max(0); e=hi-lo; d['V']=d['V'].copy()
        if e[1]<0.4 and abs(lo[1]-45.0)<0.3: d['V'][:,1]+=0.6      # F2 general storage door, north face
        if e[0]<0.4 and abs(lo[0]-13.8)<0.3: d['V'][:,0]-=0.45     # F1 admin suite door, west face
        d['layer']=d['layer'].replace('glass + doors','DOOR')
SKIN={'969b76':'#C5D6C6','e9e2d5':'#E9E2D5','8e9da7':'#C2D1DC','d8bdb7':'#DDB7BF','ddd5c6':'#DCE8DB'}  # = floor plan UCOL (v76)
def hsl(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]; hh,l,s=colorsys.rgb_to_hls(r,g,b); return hh,s,l
def cool(l):  # neutral grey of lightness l, cool tinted
    v=np.clip(l,0,1); r,g,b=v*0.985,v*0.995,min(1,v*1.01+0.005); return '#%02x%02x%02x'%(int(r*255),int(g*255),int(b*255))
def remap(layer,c):
    L=layer.lower(); h,s,l=hsl(c)
    if L.startswith('01'): return '#E9EBEE',1,'ruin'
    if L.startswith('12'): return ('#F7F7F4' if 'panel' in L else '#C3C7CC'),1,'pv'
    if L.startswith('03') and 'flights' in L: return '#E2E4E7',1,'stair'
    if L.startswith('03'): return '#E2E4E7',1,'core'
    if L.startswith('07'): return '#E9E1D4',1,'deck'
    if L.startswith('02'): return '#D6C8B0',1,'struct'
    if L.endswith('::door'): return '#C9B79F',1,'door'
    if L[:2] in ('04','05') and L.endswith('glass + doors') and c.lower()=='#967855': return '#FFFFFF',1,'mullion'   # v37 (Cindi): glazing mullions white, fine outline
    if 'glass' in L and ('sliding' in L or '::glass' in L) and not ('frame' in L): 
        if 0.45<h<0.65 or s<0.15: return ('#C2D1DC',0.3,'glass') if L[:2] in ('04','05') else ('#DDE8F1',0.12,'glass')
    if L[:2] in ('04','05') and ('polycarbonate' in L.split('::')[-1] or 'clt' in L.split('::')[-1]): return '#E3D9C8',1,'poly'   # v37 (Cindi: room boxes are CLT - wood, all one colour)
    if 'polycarbonate' in L: return '#E4E8EC',1,'poly'
    if c[1:] in SKIN:
        if L.startswith('04') or L.startswith('05'): return '#E4E8EC',1,'poly'
        return SKIN[c[1:]],1,('skin' if L.startswith('08') else 'grey')
    if 0.45<h<0.62 and s>0.12 and l>0.55: return '#DDE8F1',0.12,'glass'
    if 0.2<h<0.45 and s>0.12: return '#C5D3C4',1,'plant'
    if 0.03<h<0.17 and s>0.18 and l>0.3: return ('#C9B79F' if l<0.72 else '#E3D9C8'),1,'wood'
    if l<0.36: return '#A9AEB5',1,'dark'
    return '#FFFFFF',1,'grey'
G=collections.defaultdict(lambda:[[],[],0])
def add(k,V,F):
    g=G[k]; g[0].append(V); g[1].append(F+g[2]); g[2]+=len(V)
for d in D:
    if d['layer'].startswith('09'): continue
    V=d['V']; lo=V[:,ai].min(); hi=V[:,ai].max()
    if KEEP<0 and lo>CUT: continue
    if KEEP>0 and hi<CUT: continue
    col,op,kind=remap(d['layer'],d['color'])
    if kind=='struct':   # plan colours: beams #DDD1BF, columns Sandstone #C9B79F (both with speckle grain)
        e=V.max(0)-V.min(0); col,kind=('#C9B79F','column') if e[2]>max(e[0],e[1]) else ('#DDD1BF','beam')
    if kind=='deck': col='#EEE8DF'
    FL=d['layer'].lower()   # v18: furniture like the plans: white fill + light grey lines; wood pieces muted Sandstone
    if FL[:2] in ('10','11') or 'furniture' in FL or 'reception' in FL or 'bed' in FL.split('::')[-1]:
        if kind in ('grey','dark','wood'): col,kind=('#E3D9C8','furnwood') if kind=='wood' else ('#FFFFFF','furn')
    add((col,op,kind,1),V,d['F'])
# trees: only those still in v9 (her trunks); whole (unclipped) if within 2 ft of the kept side
TK=np.array([d['V'][:,:2].mean(0) for d in pickle.load(open('v9.pkl','rb')) if d['layer'].startswith('09')])
for t in (T if os.environ.get('TREES') else []):
    V=t['V']; cen=V.mean(0)
    if np.min(np.hypot(*(TK-cen[:2]).T))>4.0: continue
    side=(cen[ai]-CUT)*KEEP
    if side< -2.0: continue
    canopy='canopy' in t['layer']
    k=('#A8BDA7',0.6,'canopy',0) if canopy else ('#958174',1,'trunk',0)
    add(k,V,t['F'])
# ground plane (very light), unclipped beyond the cut only
gV=np.array([[-88,-14,-0.05],[84,-14,-0.05],[84,90,-0.05],[-88,90,-0.05]],np.float32)
if AX=='y': gV[:,1]=np.where(gV[:,1]>0,CUT,-14) if KEEP<0 else np.where(gV[:,1]>0,90,CUT)
else: gV[:,0]=np.where(gV[:,0]>0,CUT,-88) if KEEP<0 else np.where(gV[:,0]>0,84,CUT)
add(('#F4F4F2',1,'ground',0),gV,np.array([[0,1,2],[0,2,3]],np.int32))
groups=[]
for i,((col,op,kind,clip),(v,f,n)) in enumerate(G.items()):
    V=np.concatenate(v).astype(np.float32); F=np.concatenate(f).astype(np.uint32)
    nm=f'g{i}_{kind}'; V.tofile(f'{OUT}/{nm}_v.bin'); F.tofile(f'{OUT}/{nm}_f.bin')
    groups.append(dict(name=nm,color=col,op=op,kind=kind,clip=clip,n=len(V)))
json.dump(groups,open(f'{OUT}/groups.json','w'))
print(collections.Counter(g['kind'] for g in groups), sum(g['n'] for g in groups))
