# v2 (Cindi 7 Dec): every figure gets a white-filled silhouette; inner lines at 30% of the original weight (-70%),
# outer outline at 80% (-20%). The outline is the traced outer edge of the figure (gaps bridged, holes filled).
# usage: python3 reweight_v2.py in_root(v1 plan/elevation) out_root
import pymupdf, glob, os, sys
import numpy as np
from scipy import ndimage
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
INNER, OUTER = 0.30, 0.80
def drawpath(sh,items,T=lambda p:p):
    for it in items:
        if it[0]=='l': sh.draw_line(T(it[1]),T(it[2]))
        elif it[0]=='c': sh.draw_bezier(T(it[1]),T(it[2]),T(it[3]),T(it[4]))
        elif it[0]=='re': sh.draw_rect(pymupdf.Rect(T(it[1].tl),T(it[1].br)))
        elif it[0]=='qu': q=it[1]; sh.draw_quad(pymupdf.Quad(T(q.ul),T(q.ur),T(q.ll),T(q.lr)))
def silhouette(page, px_per_pt=8, close_pt=1.2):
    pix=page.get_pixmap(matrix=pymupdf.Matrix(px_per_pt,px_per_pt),alpha=True)
    A=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.h,pix.w,4)[...,3]>20
    r=max(1,int(close_pt*px_per_pt)); pad=r+4
    A=np.pad(A,pad)
    st=ndimage.generate_binary_structure(2,1)
    m=ndimage.binary_dilation(A,st,iterations=r); m=ndimage.binary_fill_holes(m); m=ndimage.binary_erosion(m,st,iterations=r)|A
    m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1))
    fig=plt.figure(); cs=plt.contour(m.astype(float),levels=[0.5]); plt.close(fig)
    polys=[]
    for seg in cs.allsegs[0]:
        if len(seg)<8: continue
        x=seg[:,0]; y=seg[:,1]; area=0.5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
        if area<(px_per_pt*1.5)**2: continue
        seg=seg[::2] if len(seg)>200 else seg
        polys.append([pymupdf.Point((p[0]-pad)/px_per_pt,(p[1]-pad)/px_per_pt) for p in seg])
    return polys
def rebuild(src, dst_pdf, dst_svg, wscale=1.0):
    page=pymupdf.open(src)[0]; ds=page.get_drawings()
    base=max([d.get('width') or 0 for d in ds if d['type'] in ('s','fs')] or [0.1])
    polys=silhouette(page)
    out=pymupdf.open(); p=out.new_page(width=page.rect.width,height=page.rect.height)
    for poly in polys:  # white fill under everything
        sh=p.new_shape(); sh.draw_polyline(poly+[poly[0]]); sh.finish(color=None,fill=(1,1,1),closePath=True); sh.commit()
    for d in ds:        # original fills (white) and inner lines at 30%
        sh=p.new_shape(); drawpath(sh,d['items'])
        st=d['type'] in ('s','fs')
        sh.finish(color=d.get('color') if st else None, fill=d.get('fill'), width=(d.get('width') or base)*INNER*wscale,
                  closePath=d.get('closePath',False), lineCap=1, lineJoin=1); sh.commit()
    for poly in polys:  # outer outline at 80%
        sh=p.new_shape(); sh.draw_polyline(poly+[poly[0]]); sh.finish(color=(0,0,0),fill=None,width=base*OUTER*wscale,closePath=True,lineJoin=1,lineCap=1); sh.commit()
    os.makedirs(os.path.dirname(dst_pdf),exist_ok=True)
    out.save(dst_pdf)
    if dst_svg: open(dst_svg,'w').write(out[0].get_svg_image(text_as_path=True))
if __name__=='__main__':
    src_root,dst_root=sys.argv[1:3]
    for kind in ('plan','elevation'):
        for f in sorted(glob.glob(os.path.join(src_root,kind,'*','*.pdf'))):
            pack=os.path.basename(os.path.dirname(f)); stem=os.path.basename(f)[:-4]
            o=os.path.join(dst_root,kind+'_v2',pack,stem+'_v2')
            rebuild(f,o+'.pdf',o+'.svg')
    print('done')
