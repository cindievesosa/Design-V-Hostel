# stepped perspective section: each floor band cut at its own orthogonal polyline, unfolded onto one picture plane.
# usage: stepped.py cuts.json A|B title out.png   (A looks -y, B looks +x)
import sys,json,subprocess,pickle,urllib.parse,numpy as np
from PIL import Image
from shapely.geometry import box
J=json.load(open(sys.argv[1])); SEC=sys.argv[2]; TITLE=sys.argv[3]; OUT=sys.argv[4]
AX='y' if SEC=='A' else 'x'; W,H=3400,2200
import os; ONECAM=bool(os.environ.get('ONECAM'))   # v22 (Cindi: cuts must read as one level, aligned vertically): one camera for every tile
BANDS={'F1':(-30,12),'F2':(12,24),'F3':(24,36),'F4':(36,48),'F5':(48,120)}
BIG=(-200,200)
tiles=[]   # (cut value [model coords], u0,u1 [model u], z0,z1)
for f,(z0,z1) in BANDS.items():
    L=J[SEC][f]; segs=[]
    for (xa,ya),(xb,yb) in zip(L[:-1],L[1:]):
        if SEC=='A' and ya==yb: segs.append((ya,min(xa,xb)-877,max(xa,xb)-877))
        if SEC=='B' and xa==xb: segs.append((xa-877,min(ya,yb),max(ya,yb)))
    segs.sort(key=lambda s:s[1])
    for i,(c,u0,u1) in enumerate(segs):   # extend first/last to the frame, close jogs
        u0=BIG[0] if i==0 else u0; u1=BIG[1] if i==len(segs)-1 else u1
        tiles.append((c,u0,u1,z0,z1))
cuts=sorted(set(t[0] for t in tiles)); print('tiles',tiles)
base=json.load(open('cam'+SEC+'.json')); Dd=abs(base['p'][1 if AX=='y' else 0]-base['c'])
renders={}; slices={}
for c in cuts:
    cam=dict(base); cam['c']=c; p=list(base['p'])
    if not ONECAM:
        if AX=='y': p[1]=c+Dd
        else: p[0]=c-Dd
    cam['p']=p; tg=list(base['t']); cam['t']=tg
    json.dump(cam,open(f'cam_{SEC}_{c}.json','w'))
    subprocess.run(['python3','slice.py',AX,str(c),f'cut_{SEC}_{c}.pkl'],check=True)
    q='d=scene'+SEC+'&cam='+urllib.parse.quote(json.dumps(cam))
    subprocess.run(['node','shoot.js',q,f'r_{SEC}_{c}.png',str(W),str(H)],check=True,capture_output=True)
    renders[c]=Image.open(f'r_{SEC}_{c}.png').convert('RGBA'); slices[c]=pickle.load(open(f'cut_{SEC}_{c}.pkl','rb'))
# common picture-plane mapping (same for every tile because D is constant)
k=(H/2)/np.tan(np.radians(base['fov']/2))/Dd; ui=0 if AX=='y' else 1
sgn=1 if AX=='y' else -1
cu=base['p'][ui]; cz=base['p'][2]; sy=base.get('sy',0)
P=lambda u,z:(W/2+sgn*k*(u-cu), H/2-sy-k*(z-cz))
comp=Image.new('RGBA',(W,H),(0,0,0,0)); merged={}
for c,u0,u1,z0,z1 in tiles:
    xa,ya=P(u0,z1); xb,yb=P(u1,z0); x0,x1=sorted((xa,xb))
    x0,x1,y0,y1=max(0,int(round(x0))),min(W,int(round(x1))),max(0,int(round(ya))),min(H,int(round(yb)))
    if x1>x0 and y1>y0: comp.paste(renders[c].crop((x0,y0,x1,y1)),(x0,y0))
    R=box(u0,z0,u1,z1)
    from shapely import affinity
    sc=(Dd/abs(base['p'][1 if AX=='y' else 0]-c)) if ONECAM else 1.0   # true perspective size of a deeper/nearer cut
    for kind,L in slices[c].items():
        for g,col,l in L:
            h=g.buffer(0).intersection(R)
            if sc!=1.0 and not h.is_empty: h=affinity.scale(h,sc,sc,origin=(cu,cz))
            if not h.is_empty: merged.setdefault(kind,[]).append((h,col,l))
comp.save(f'r_{SEC}_stepped.png'); pickle.dump(merged,open(f'cut_{SEC}_stepped.pkl','wb'))
subprocess.run(['python3','compose.py','cam'+SEC+'.json',f'r_{SEC}_stepped.png',f'cut_{SEC}_stepped.pkl',AX,TITLE,OUT],check=True)
