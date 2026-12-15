# numpy/PIL port of woodTex() from the beam-column node v3 (connection/scripts_v3/node.js): 1024 tile, 520 grain streaks along u, 9000 speckles
import numpy as np
from PIL import Image, ImageDraw
def wood_tex(hexc, seed):
    W=1024; base=Image.new('RGBA',(W,W),hexc); s=[seed]
    def r(): s[0]=(s[0]*16807)%2147483647; return s[0]/2147483647
    lay=Image.new('RGBA',(W,W),(0,0,0,0))
    for i in range(520):
        y=r()*W; a=0.03+r()*0.07; dark=r()<0.7
        col=(120,95,65,int(a*255)) if dark else (255,250,240,int(a*255))
        lw=0.6+r()*2.2; amp=r()*5; f=0.004+r()*0.01; ph=r()*6
        pts=[(x,y+amp*np.sin(x*f+ph)) for x in range(-10,1035,16)]
        l2=Image.new('RGBA',(W,W),(0,0,0,0)); ImageDraw.Draw(l2).line(pts,fill=col,width=max(1,int(round(lw))))
        lay=Image.alpha_composite(lay,l2) if i%1==0 else lay
    base=Image.alpha_composite(base,lay)
    sp=Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(sp)
    for i in range(9000):
        x=r()*W; y=r()*W; rad=0.4+r()*1.3
        col=(90,70,45,int((0.12+r()*0.25)*255)) if r()<0.8 else (255,255,255,int((0.2+r()*0.3)*255))
        d.ellipse([x-rad*1.8,y-rad,x+rad*1.8,y+rad],fill=col)
    base=Image.alpha_composite(base,sp)
    return np.asarray(base.convert('RGB'),float)/255
if __name__=='__main__':
    import sys
    np.save('/tmp/work/axon/wood_beam.npy',wood_tex('#DDD1BF',7)); np.save('/tmp/work/axon/wood_col.npy',wood_tex('#C9B79F',11)); print('ok')
