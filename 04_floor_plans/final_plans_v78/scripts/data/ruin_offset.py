# Offsets the ruin wall drawing so no wall touches the timber columns (grid unchanged), per Cindi 2026-11-30:
# "structure offset by 1-1.5 ft from the masonry, just enough that the masonry doesn't bear load".
# Wall faces measured in v12: west outer inner face 794.95 (col face 795.0), west wing inner wall 824.4-826.4 (cols 825-826 inside it),
# east wing inner wall 922.8-924.8 (col face 925.0), east outer 954.05-956.8 (cols 955-956 inside), centre bar south wall 28.8-31.1 (cols 30.05-31.05 inside).
# North/south ends (about 1 ft clear) and the bar's north wall (1.08 ft) are already clear and stay put.
import numpy as np
from shapely.ops import transform
KX=[(770,-1.05),(796.2,-1.05),(823.8,2.6),(827.8,2.6),(922.2,-0.8),(925.6,-0.8),(953.6,2.95),(980,2.95)]
KY=[(-40,0),(-13.2,0),(28.2,-2.05),(31.7,-2.05),(69.6,0),(120,0)]
def warp(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    dx=np.interp(x,[k[0] for k in KX],[k[1] for k in KX])
    w=np.clip((x-820)/4,0,1)*np.clip((929-x)/4,0,1)
    dy=w*np.interp(y,[k[0] for k in KY],[k[1] for k in KY])
    dy+=np.interp(y,[86.5,88.7,120],[0,0.3,0.3])                       # north ends: just over 1 ft clear
    we=np.clip((x-920.5)/1.0,0,1)
    dy+=we*np.interp(y,[-40,-12.3,-6],[-0.5,-0.5,0])                   # east wing south end
    return x+dx,y+dy
def offset(g):
    if g.is_empty: return g
    return transform(warp,g.segmentize(0.5)).buffer(0)
