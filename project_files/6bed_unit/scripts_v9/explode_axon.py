# 6-bed exploded axon (from ada_room/scripts_v3/axon2.py) + open-V assembly arrows: z-buffer raster fills + vector hidden-line edges, composed on the 34x22 sheet.
# usage: python3 axon.py scene.json out.png [az el]
import sys, json, numpy as np
from PIL import Image, ImageDraw
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.collections import LineCollection
for f in ('/root/.fonts/montserrat-latin-500-normal.ttf','/root/.fonts/montserrat-latin-700-normal.ttf'): fm.fontManager.addfont(f)
D=json.load(open(sys.argv[1])); OUT=sys.argv[2]
az=np.radians(float(sys.argv[3]) if len(sys.argv)>3 else 225); el=np.radians(float(sys.argv[4]) if len(sys.argv)>4 else 40)
TITLE=sys.argv[5] if len(sys.argv)>5 else 'ADA Guest Room Cutaway Axon'
v=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])     # towards camera
f=-v; r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
def proj(P): P=np.asarray(P,float); return np.c_[P@r,P@u,P@v]
PPF=float(sys.argv[6]) if len(sys.argv)>6 else 150.0   # raster px per ft
# screen bounds
allp=[]
for M in D.get('meshes',[]): allp+=M['v']
for o in D['boxes']:
    x0,y0,z0,x1,y1,z1=o['b']; allp+= [[x,y,z] for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
DZ=D.get('deckz',0.0)
for ring in D['deck']: allp+=[[p[0],p[1],DZ] for p in ring]+[[p[0],p[1],DZ-0.67] for p in ring]
S=proj(allp); sx0,sy0=S[:,0].min()-1,S[:,1].min()-1; sx1,sy1=S[:,0].max()+1,S[:,1].max()+1
Wp=int((sx1-sx0)*PPF); Hp=int((sy1-sy0)*PPF)
def topix(Sp): return np.c_[(Sp[:,0]-sx0)*PPF,(sy1-Sp[:,1])*PPF]
Z=np.full((Hp,Wp),-1e9); MM=np.zeros((Hp,Wp),bool); INMESH=[False]; IMG=np.ones((Hp,Wp,3))
YY,XX=None,None
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def raster(P3, colfn, blend=None, eps=0.0):
    """P3: polygon world verts (planar). colfn(worldpts Nx3)->Nx3 colours. blend: alpha for transparent pass."""
    if blend is None and SHADOWS: POLYS.append(np.asarray(P3,float))
    Sp=proj(P3); pix=topix(Sp)
    if len(Sp)<3: return
    x0=max(int(np.floor(pix[:,0].min())),0); x1=min(int(np.ceil(pix[:,0].max()))+1,Wp)
    y0=max(int(np.floor(pix[:,1].min())),0); y1=min(int(np.ceil(pix[:,1].max()))+1,Hp)
    if x1<=x0 or y1<=y0: return
    im=Image.new('1',(x1-x0,y1-y0),0); ImageDraw.Draw(im).polygon([(p[0]-x0,p[1]-y0) for p in pix],fill=1,outline=1)
    M=np.array(im,bool)
    if not M.any(): return
    # plane: depth as function of pixel (px,py)
    A=np.c_[pix[:3],np.ones(3)]
    # pick 3 non-collinear
    idx=[0,1,2]
    for k in range(2,len(pix)):
        A=np.c_[pix[[0,1,k]],np.ones(3)]
        if abs(np.linalg.det(A))>1e-6: idx=[0,1,k]; break
    else: return
    coef=np.linalg.solve(A,Sp[idx,2])
    ys,xs=np.nonzero(M); px=xs+x0+0.5; py=ys+y0+0.5
    d=coef[0]*px+coef[1]*py+coef[2]
    zb=Z[ys+y0,xs+x0]
    ok=d>=zb-eps if blend is not None else d>zb
    if not ok.any(): return
    px,py,d,ys,xs=px[ok],py[ok],d[ok],ys[ok],xs[ok]
    # world point back from screen
    sx=px/PPF+sx0; sy=sy1-py/PPF
    W3=np.outer(sx,r)+np.outer(sy,u)+np.outer(d,v)
    c=colfn(W3)
    if blend is None: Z[ys+y0,xs+x0]=d; IMG[ys+y0,xs+x0]=c; MM[ys+y0,xs+x0]=INMESH[0]
    else: IMG[ys+y0,xs+x0]=IMG[ys+y0,xs+x0]*(1-blend)+c*blend
import os as _os0
WOOD=_os0.environ.get('WOOD','1')=='1'; SHADOWS=_os0.environ.get('SHADOWS','1')=='1'; POLYS=[]
SHADE={'top':1.0,'bot':0.8,'x':0.95,'y':0.88}
rng=np.random.default_rng(7)
def solid(c,s): cc=hexc(c)*s; return lambda W3: np.tile(cc,(len(W3),1))
PITCH=0.3
def corr(c,s,axis):  # corrugated skin: rounded ribs, lit crest -> shaded trough in the unit colour
    c0=hexc('#FBFAF8'); c1=hexc(c)
    def fn(W3):
        t=0.5-0.5*np.cos(2*np.pi*W3[:,axis]/PITCH); k=(0.15+0.85*t)[:,None]
        sh=(1.0-0.16*t)[:,None]
        return (c0*(1-k)+c1*k)*s*sh
    return fn
    return fn
def grain(c,dk,lt,s):
    b=hexc(c); d=hexc(dk); l=hexc(lt)
    def fn(W3):
        q=np.floor(W3*14).astype(np.int64); h=(q[:,0]*73856093 ^ q[:,1]*19349663 ^ q[:,2]*83492791)%1000/1000
        out=np.tile(b,(len(W3),1)); out[h<0.05]=b*0.6+d*0.4; out[(h>0.05)&(h<0.10)]=b*0.6+l*0.4   # light grain
        return out*s
    return fn
_WT={'beam':np.load('/tmp/work/axon/wood_beam.npy'),'column':np.load('/tmp/work/axon/wood_col.npy')}
TILE=2.5
def woodfn(kind,b,fk,s):
    T=_WT[kind]; n=T.shape[0]
    dims=[b[3]-b[0],b[4]-b[1],b[5]-b[2]]; ga=int(np.argmax(dims)); na={'t':2,'b':2,'x':0,'y':1}[fk[0]]
    oth=[a for a in (0,1,2) if a!=na]
    ua=ga if ga in oth else oth[0]; va=[a for a in oth if a!=ua][0]
    def fn(W3):
        uu=((W3[:,ua]/TILE)%1*n).astype(int)%n; vv=((W3[:,va]/TILE)%1*n).astype(int)%n
        return T[vv,uu]*s
    return fn
def tile(c,s):  # bathroom floor mosaic: 4 in grid
    b=hexc(c); g=hexc('#C9CDD1')
    def fn(W3):
        gx=np.abs(((W3[:,0]+0.1667)%0.3333)-0.1667)<0.012; gy=np.abs(((W3[:,1]+0.1667)%0.3333)-0.1667)<0.012
        out=np.tile(b,(len(W3),1)); out[gx|gy]=g; return out*s
    return fn
def boards(c,s):
    b=hexc(c); g=hexc('#D8CCBB')
    def fn(W3):
        m=np.abs(((W3[:,0])%0.55)-0.275)>0.262; out=np.tile(b,(len(W3),1)); out[m]=g; return out*s
    return fn
def battfn(c,s,b):   # batt: soft quilted fibre waves along the long side of the panel
    base=hexc(c); ln=hexc(__import__('os').environ.get('BATTLINE','#E9E1CC')); la=0 if (b[3]-b[0])>=(b[4]-b[1]) else 1
    def fn(W3):
        t=W3[:,la]; z=W3[:,2]
        w=np.abs(((z+0.18*np.sin(t*2*np.pi/1.2))%0.55)-0.275)<0.018
        out=np.tile(base,(len(W3),1)); out[w]=ln; return out*s
    return fn
def faces(b):
    x0,y0,z0,x1,y1,z1=b
    return {'top':[[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],'bot':[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]],
            'xm':[[x0,y0,z0],[x0,y1,z0],[x0,y1,z1],[x0,y0,z1]],'xp':[[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[x1,y0,z1]],
            'ym':[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]],'yp':[[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]]}
NRM={'top':[0,0,1],'bot':[0,0,-1],'xm':[-1,0,0],'xp':[1,0,0],'ym':[0,-1,0],'yp':[0,1,0]}
EDGES=[]   # (P,Q,style)
CUTS={}    # cut height -> top rects, merged so the section cut reads as one continuous poche
trans=[]

# ---- 3D corrugated skin (from the model's skin boxes): real sinusoidal ribs, lit, so the facade reads in depth
import os as _os3
CORR3D=_os3.environ.get('CORR3D','1')=='1'
_cl=[o['b'] for o in D['boxes'] if o['k']=='wall']
_bx=D['groups']['box']; UC=np.array([(_bx[0]+_bx[2])/2,(_bx[1]+_bx[3])/2])
LGT=-0.55*r+0.45*u+0.70*v; LGT/=np.linalg.norm(LGT)
def corr3d(o):
    b=o['b']; x0,y0,z0,x1,y1,z1=b
    a=0 if (x1-x0)>=(y1-y0) else 1; t=1-a
    lo=(b[a],b[a+3]); tl,th_=(b[t],b[t+3])
    outer=1 if ((tl+th_)/2>UC[t]) else -1
    inner=tl if outer>0 else th_; th=th_-tl
    P=PITCH; n=int(np.ceil((lo[1]-lo[0])/(P/10)))
    ss=np.linspace(lo[0],lo[1],n+1)
    ww=inner+outer*th*(0.30+0.70*(0.5-0.5*np.cos(2*np.pi*ss/P)))
    def X(sv,wv,z):
        p=[0,0,z]; p[a]=sv; p[t]=wv; return p
    c0=hexc('#FBFAF8'); c1=hexc(o['c']); base=c0*0.35+c1*0.65
    for i in range(n):
        ds=ss[i+1]-ss[i]; dw=ww[i+1]-ww[i]
        nn=np.zeros(3); nn[a]=-dw*outer; nn[t]=ds*outer; nn/=np.linalg.norm(nn)
        if np.dot(nn,v)<0: nn=-nn
        sh=0.86+0.18*max(0.0,float(np.dot(nn,LGT)))
        raster([X(ss[i],ww[i],z0),X(ss[i+1],ww[i+1],z0),X(ss[i+1],ww[i+1],z1),X(ss[i],ww[i],z1)],solid('#FFFFFF',1.0) if False else (lambda W3,_c=np.clip(base*sh,0,1): np.tile(_c,(len(W3),1))))
    # top: wave-profile cap
    cap=[X(ss[0],inner,z1)]+[X(sv,wv,z1) for sv,wv in zip(ss,ww)]+[X(ss[-1],inner,z1)]
    if np.dot([0,0,1],v)>0: raster(cap,solid('#FFFFFF' if o.get('cut') else '#F4F2EE',1.0))
    st='cut' if o.get('cut') else 'wall'
    for i in range(n): EDGES.append((X(ss[i],ww[i],z1),X(ss[i+1],ww[i+1],z1),st))
    EDGES.append((X(ss[0],inner,z1),X(ss[0],ww[0],z1),st)); EDGES.append((X(ss[-1],inner,z1),X(ss[-1],ww[-1],z1),st))
    # ends
    for j in (0,-1):
        raster([X(ss[j],inner,z0),X(ss[j],ww[j],z0),X(ss[j],ww[j],z1),X(ss[j],inner,z1)],solid(o['c'],0.9))
        EDGES.append((X(ss[j],ww[j],z0),X(ss[j],ww[j],z1),'wall'))
    for i in range(n): EDGES.append((X(ss[i],ww[i],z0),X(ss[i+1],ww[i+1],z0),'wall'))
    # crest lines
    k0=np.ceil((lo[0]-P/2)/P)
    for kk in np.arange(k0,(lo[1]-P/2)/P+1):
        sc=kk*P+P/2
        if lo[0]<sc<lo[1]: EDGES.append((X(sc,inner+outer*th,z0),X(sc,inner+outer*th,z1),'rib'))
for o in D['boxes']:
    b=o['b']; k=o['k']; m=o['m']
    if k=='glass': trans.append(o); continue
    if k=='skin' and CORR3D: corr3d(o); continue
    for fk,P in faces(b).items():
        if np.dot(NRM[fk],v)<=0: continue
        s=SHADE['top' if fk=='top' else 'bot' if fk=='bot' else fk[0]]
        if o.get('cut') and fk=='top': fn=solid('#FFFFFF',1.0)
        elif k=='skin': fn=corr(o['c'],s,1 if fk[0]=='x' else 0) if fk[0] in 'xy' else solid('#F4F2EE',s)
        elif k=='beam': fn=woodfn('beam',b,fk,s) if WOOD else grain('#DDD1BF','#B5A386','#F3EEE6',s)
        elif k=='column': fn=woodfn('column',b,fk,s) if WOOD else grain('#C9B79F','#9E8865','#EFE8DC',s)
        elif m=='mosaicfloor' and fk=='top': fn=tile(o['c'],s)
        elif k=='batt': fn=battfn(o['c'],s,b)
        elif __import__('os').environ.get('NODEWOOD') and (m in ('clt','floor','band','door','woodfloor','roof') or k=='floorclt'): fn=woodfn('beam',b,fk,s)
        elif k=='floorclt' or (m=='clt'): fn=grain(o['c'],'#B5A386','#F3EEE6',s)
        else: fn=solid(o['c'],s)
        raster(P,fn)
    x0,y0,z0,x1,y1,z1=b
    if k=='skin':
        for fk in ('xm','xp','ym','yp'):
            if np.dot(NRM[fk],v)<=0: continue
            if fk[0]=='y':
                yy=y0 if fk=='ym' else y1
                for xx in np.arange(np.ceil(x0/PITCH)*PITCH,x1,PITCH): EDGES.append(([xx,yy,z0],[xx,yy,z1],'rib'))
            else:
                xx=x0 if fk=='xm' else x1
                for yy in np.arange(np.ceil(y0/PITCH)*PITCH,y1,PITCH): EDGES.append(([xx,yy,z0],[xx,yy,z1],'rib'))
    V=[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]
    st={'furn':'furn','floor':'furn','beam':'beam','column':'beam','floorclt':'wall','batt':'furn'}.get(k,'wall')
    for a,c in [[0,1],[1,2],[2,3],[3,0],[0,4],[1,5],[2,6],[3,7]]: EDGES.append((V[a],V[c],st))
    if o.get('ply') and min(x1-x0,y1-y0)<0.6:   # CLT lamination lines on the top and both end faces
        th_ax=0 if (x1-x0)<(y1-y0) else 1
        for k_ in range(1,o['ply']):
            if th_ax==0:
                xx=x0+(x1-x0)*k_/o['ply']; EDGES.append(([xx,y0,z1],[xx,y1,z1],'ply')); EDGES.append(([xx,y0,z0],[xx,y0,z1],'ply')); EDGES.append(([xx,y1,z0],[xx,y1,z1],'ply'))
            else:
                yy=y0+(y1-y0)*k_/o['ply']; EDGES.append(([x0,yy,z1],[x1,yy,z1],'ply')); EDGES.append(([x0,yy,z0],[x0,yy,z1],'ply')); EDGES.append(([x1,yy,z0],[x1,yy,z1],'ply'))
    if o.get('cut'): CUTS.setdefault((round(z1,3),'col' if k=='column' else 'wall'),[]).append((x0,y0,x1,y1))   # columns keep their own outline
    else:
        for a,c in [[4,5],[5,6],[6,7],[7,4]]: EDGES.append((V[a],V[c],st))
# continuous section cut: union the cut tops at each height, outline only the outer boundary
from shapely.geometry import box as _sb
from shapely.ops import unary_union as _uu
for (zc,_g),rs in CUTS.items():
    U=_uu([_sb(*r).buffer(0.02,join_style=2) for r in rs]).buffer(-0.02,join_style=2)
    for p in getattr(U,'geoms',[U]):
        if p.is_empty: continue
        for ring in [p.exterior]+list(p.interiors):
            c=list(ring.coords)
            for i in range(len(c)-1): EDGES.append(([c[i][0],c[i][1],zc+0.003],[c[i+1][0],c[i+1][1],zc+0.003],'cut'))
# bridge deck
for ring in D['deck']:
    R2=[p for i,p in enumerate(ring[:-1]) if np.hypot(p[0]-ring[i+1][0],p[1]-ring[i+1][1])>0.04]
    raster([[p[0],p[1],DZ] for p in R2],(lambda W3: woodfn('beam',[0,0,0,1,9,0],'top',1.0)(W3)) if __import__('os').environ.get('NODEWOOD') else boards('#EEE8DF',1.0))
    for i in range(len(R2)):
        p,q=R2[i],R2[(i+1)%len(R2)]
        n=np.array([q[1]-p[1],-(q[0]-p[0]),0.0])
        raster([[p[0],p[1],DZ],[q[0],q[1],DZ],[q[0],q[1],DZ-0.67],[p[0],p[1],DZ-0.67]],solid('#D3C6B1' if __import__('os').environ.get('NODEWOOD') else '#E4DCCF',0.9))
        EDGES.append(([p[0],p[1],DZ],[q[0],q[1],DZ],'wall')); EDGES.append(([p[0],p[1],DZ-0.67],[q[0],q[1],DZ-0.67],'wall'))

# ---- people / props from meshes (white, light shading, grey silhouette + crease lines like the furniture)
INMESH[0]=True
for M in D.get('meshes',[]):
    MV=np.array(M['v']); MF=np.array(M['f']); MN=np.array(M['n']); base=hexc(M['c'])
    for fi,(a_,b_,c_) in enumerate(MF):
        nd=float(np.dot(MN[fi],LGT)); sh=0.84+0.18*abs(nd)
        cc=np.clip(base*sh,0,1)
        raster([MV[a_],MV[b_],MV[c_]],(lambda W3,_c=cc: np.tile(_c,(len(W3),1))))
    adj=np.array(M['adj']); ae=np.array(M['adje']); dv=MN@v
    sil=ae[np.sign(dv[adj[:,0]])!=np.sign(dv[adj[:,1]])]
    for e in list(sil)+[tuple(x) for x in M['crease']][:int(__import__('os').environ.get('NCREASE','0'))]:
        EDGES.append((MV[e[0]].tolist(),MV[e[1]].tolist(),'fig'))
INMESH[0]=False
for L_ in D.get('lines3d',[]): EDGES.append((L_[0],L_[1],L_[2] if len(L_)>2 else 'pv'))
if SHADOWS:
    saz=np.radians(float(_os0.environ.get('SUNAZ','185'))); sel=np.radians(float(_os0.environ.get('SUNEL','45')))
    SD=float(_os0.environ.get('SHADOWK','0.20'))
    vL=np.array([np.cos(sel)*np.cos(saz),np.cos(sel)*np.sin(saz),np.sin(sel)]); rL=np.cross(-vL,[0,0,1]); rL/=np.linalg.norm(rL); uL=np.cross(rL,-vL)
    LP=float(_os0.environ.get('LPPF','110'))
    allP=np.vstack(POLYS); Lx=allP@rL; Ly=allP@uL; lx0,ly0=Lx.min()-0.5,Ly.min()-0.5
    LW=int((Lx.max()+0.5-lx0)*LP); LH=int((Ly.max()+0.5-ly0)*LP); LZ=np.full((LH,LW),-1e9)
    for P3 in POLYS:
        if len(P3)<3: continue
        px=(P3@rL-lx0)*LP; py=(P3@uL-ly0)*LP; pd=P3@vL
        x0=max(int(px.min()),0); x1=min(int(np.ceil(px.max()))+1,LW); y0=max(int(py.min()),0); y1=min(int(np.ceil(py.max()))+1,LH)
        if x1<=x0 or y1<=y0: continue
        im=Image.new('1',(x1-x0,y1-y0),0); ImageDraw.Draw(im).polygon([(a-x0,c-y0) for a,c in zip(px,py)],fill=1,outline=1); Mk=np.array(im,bool)
        if not Mk.any(): continue
        for k in range(2,len(px)):
            A=np.c_[[px[0],px[1],px[k]],[py[0],py[1],py[k]],np.ones(3)]
            if abs(np.linalg.det(A))>1e-6: break
        else: continue
        cf=np.linalg.solve(A,[pd[0],pd[1],pd[k]]); ys,xs=np.nonzero(Mk)
        d=cf[0]*(xs+x0+0.5)+cf[1]*(ys+y0+0.5)+cf[2]
        cur=LZ[ys+y0,xs+x0]; m=d>cur; LZ[ys[m]+y0,xs[m]+x0]=d[m]
    BIAS=float(_os0.environ.get('SBIAS','0.06'))
    for y0 in range(0,Hp,256):
        y1=min(y0+256,Hp); zz=Z[y0:y1]; yy,xx=np.nonzero(zz>-1e8)
        if not len(yy): continue
        sx=(xx+0.5)/PPF+sx0; sy=sy1-(yy+y0+0.5)/PPF; d=zz[yy,xx]
        W3=np.outer(sx,r)+np.outer(sy,u)+np.outer(d,v)
        qx=(W3@rL-lx0)*LP; qy=(W3@uL-ly0)*LP; qd=W3@vL
        acc=np.zeros(len(yy))
        for dx in (-1.5,0,1.5):
            for dy in (-1.5,0,1.5):
                ix=np.clip((qx+dx).astype(int),0,LW-1); iy=np.clip((qy+dy).astype(int),0,LH-1)
                acc+=(qd<LZ[iy,ix]-BIAS)
        f=1-SD*acc/9; f[MM[yy+y0,xx]]=1.0   # the figure casts shadows but doesn't take self-shadow acne
        IMG[yy+y0,xx]*=f[:,None]
    print('shadows',LW,LH)
# transparent: glass, turning circles
for o in trans:
    for fk,P in faces(o['b']).items():
        if np.dot(NRM[fk],v)<=0: continue
        raster(P,solid(o['c'],1.0),blend=0.35,eps=0.02)
CIRC=[]
for cx,cy in D['circles']:
    t=np.linspace(0,2*np.pi,181)[:-1]; P=[[cx+2.5*np.cos(a),cy+2.5*np.sin(a),0.035] for a in t]
    raster(P,solid('#C2D1DC',1.0),blend=0.55,eps=0.06)
    for i in range(len(P)): CIRC.append((P[i],P[(i+1)%len(P)]))
# visible runs of each edge
def runs(P,Q,tol=0.04):
    P=np.array(P,float); Q=np.array(Q,float); L=np.linalg.norm(Q-P)
    n=max(int(L*PPF/2),2); tt=np.linspace(0,1,n); W3=P+np.outer(tt,Q-P); Sp=proj(W3); pix=topix(Sp)
    xi=np.clip(pix[:,0].astype(int),0,Wp-1); yi=np.clip(pix[:,1].astype(int),0,Hp-1)
    # sample the max depth in a 3x3 neighbourhood-free way: compare to buffer at the pixel and its neighbours
    zb=np.minimum.reduce([Z[np.clip(yi+dy,0,Hp-1),np.clip(xi+dx,0,Wp-1)] for dx in (-1,0,1) for dy in (-1,0,1)])
    vis=Sp[:,2]>=zb-tol
    out=[];start=None
    for i,ok in enumerate(vis):
        if ok and start is None: start=i
        if (not ok or i==n-1) and start is not None:
            e=i if ok else i-1
            if e>start: out.append((Sp[start,:2],Sp[e,:2]))
            start=None
    return out
RIBC=__import__('os').environ.get('RIBC','#B98F98')
STY={'ply':(__import__('os').environ.get('PLYC','#8A7C66'),0.35,'-'),'pex':(__import__('os').environ.get('PEXC','#C98A78'),1.1,'-'),'pv':('#C9D2DB',0.45,'-'),'fig':('#2E353D',0.6,'-'),'rib':(RIBC,0.35,'-'),'furn':('#A9AEB5',0.45,'-'),'wall':('#6B737D',0.55,'-'),'cut':('#1F2328',1.3,'-'),'beam':('#33383F',0.6,(0,(6,2.5))),'mark':('#4E5661',0.5,'-'),'circ':('#4E5661',0.8,'-')}
SEG={k:[] for k in STY}
if __import__('os').environ.get('CONLINES'): exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'conlines.py')).read())
for P,Q,st in EDGES:
    for a,b in runs(P,Q): SEG[st].append([a,b])
for P,Q in CIRC:
    for a,b in runs(P,Q,tol=0.08): SEG['circ'].append([a,b])
# ---- compose the sheet (34x22 = 2x 11x17), title only (no scale, no north on the axon)
fig=plt.figure(figsize=(34,22));
w_in=(sx1-sx0); h_in=(sy1-sy0); k=min((17.5 if __import__('os').environ.get('LABELS') else 27)/w_in,16.5/h_in)
pw=w_in*k/34; ph=h_in*k/22
ax=fig.add_axes([((1-pw)/2-float(__import__('os').environ.get('SHIFTX','0'))),0.08+(0.78-ph)/2,pw,ph]); ax.set_xlim(sx0,sx1); ax.set_ylim(sy0,sy1); ax.axis('off'); ax.set_aspect('equal')
ax.imshow(IMG,extent=[sx0,sx1,sy0,sy1],interpolation='lanczos',zorder=1)
for st,(c,lw,ls) in STY.items():
    if SEG[st]:
        if st=='circ':   # dashed ring: draw every other short segment
            segs=[s for i,s in enumerate(SEG[st]) if (i//2)%2==0]
            ax.add_collection(LineCollection(segs,colors=c,linewidths=lw,zorder=3,capstyle='butt'))
        else: ax.add_collection(LineCollection(SEG[st],colors=c,linewidths=lw,linestyles=ls,zorder=2 if st!='cut' else 4,capstyle='round' if st=='cut' else 'butt'))
if not __import__('os').environ.get('NOARROWS'): exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'arrows.py')).read())
if __import__('os').environ.get('LABELS'): exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__),'labels.py')).read())
fig.text(0.045,0.925,TITLE,fontsize=48,family='Montserrat Medium',color='#1F2328',va='center')
import os
fig.savefig(OUT,dpi=int(os.environ.get('DPI','100')),facecolor='white'); print('ok',OUT,Wp,Hp)
