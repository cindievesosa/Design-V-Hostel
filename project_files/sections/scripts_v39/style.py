# v38 shared style: colour/kind remap for every object (from scene.py v37, Cindi's palette rules)
import os,colorsys,numpy as np
XBEAM=lambda d: 'Timber Roof' in d['layer'] and (d['V'][:,2].max()-d['V'][:,2].min())>0.9   # Cindi: only the original structure's beams (no lobby roof joists)
NOFURN=lambda L: os.environ.get('NOFURN') and (L[:2] in ('10','11') or 'furniture' in L.lower() or 'reception' in L.lower())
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
