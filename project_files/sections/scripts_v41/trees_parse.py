# v41: Cindi's 1/8" elevation trees (Illustrator PDF) -> plain path lists per species, in feet, trunk base at (0, 0)
import sys, pickle, numpy as np, pikepdf
SRC, OUT = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(SRC); pg = pdf.pages[0]
names = {}
for op in pikepdf.parse_content_stream(pg): pass
NAMES = ['Fir / spruce 9 m', 'Birch 14 m', 'Apricot 6 m', 'Italian cypress 13 m', 'Pine (forest-grown) 20 m', 'Olive 7 m', 'Pine 15 m', 'Large deciduous 18 m',
         'Chestnut (young) 10 m', 'Small maple 7 m', 'Palm 10 m', 'Bare deciduous 11 m']
def mul(a, b): return a @ b
def M6(v): a, b, c, d, e, f = map(float, v); return np.array([[a, b, 0], [c, d, 0], [e, f, 1]])
def parse(x, ctm, out):
    st = []; g = dict(ctm=ctm, fill=(0, 0, 0), stroke=(0, 0, 0), lw=1.0); path = []; cur = None; sub = []
    def pt(xv, yv): p = np.array([float(xv), float(yv), 1]) @ g['ctm']; return (p[0], p[1])
    for o in pikepdf.parse_content_stream(x):
        op = str(o.operator); a = o.operands
        if op == 'q': st.append(dict(g))
        elif op == 'Q': g = st.pop()
        elif op == 'cm': g['ctm'] = M6(a) @ g['ctm']
        elif op == 'rg': g['fill'] = tuple(map(float, a))
        elif op == 'RG': g['stroke'] = tuple(map(float, a))
        elif op == 'g': g['fill'] = (float(a[0]),) * 3
        elif op == 'G': g['stroke'] = (float(a[0]),) * 3
        elif op == 'w': g['lw'] = float(a[0])
        elif op == 'm': cur = [('M', pt(*a))]; path.append(cur); last = (a[0], a[1])
        elif op == 'l': cur.append(('L', pt(*a))); last = (a[0], a[1])
        elif op == 'c': cur.append(('C', pt(a[0], a[1]), pt(a[2], a[3]), pt(a[4], a[5]))); last = (a[4], a[5])
        elif op == 'v': cur.append(('C', pt(*last), pt(a[0], a[1]), pt(a[2], a[3]))); last = (a[2], a[3])
        elif op == 'y': cur.append(('C', pt(a[0], a[1]), pt(a[2], a[3]), pt(a[2], a[3]))); last = (a[2], a[3])
        elif op == 'h':
            if cur: cur.append(('Z',))
        elif op == 're':
            x0, y0, w, h = map(float, a); cur = [('M', pt(x0, y0)), ('L', pt(x0 + w, y0)), ('L', pt(x0 + w, y0 + h)), ('L', pt(x0, y0 + h)), ('Z',)]; path.append(cur)
        elif op in ('f', 'f*', 'F', 'S', 's', 'B', 'B*', 'b', 'b*', 'n'):
            sc = np.sqrt(abs(np.linalg.det(g['ctm'][:2, :2])))
            if op != 'n' and path: out.append(dict(sub=path, fill=g['fill'] if op[0] in 'fFBb' else None, stroke=g['stroke'] if op[0] in 'SsBb' else None, lw=g['lw'] * sc, evenodd='*' in op))
            path = []; cur = None
        elif op == 'Do':
            xo = x.Resources.XObject[a[0]]; mm = M6(xo.get('/Matrix', [1, 0, 0, 1, 0, 0])) @ g['ctm']; parse(xo, mm, out)
T = {}
for i, nm in enumerate(NAMES):
    fx = pg.Resources.XObject[f'/fzFrm{i}']; out = []; parse(fx, np.eye(3), out)   # local coords of the form (pt, y up)
    P = np.array([p for it in out for s in it['sub'] for seg in s if seg[0] != 'Z' for p in seg[1:]])
    lo = P.min(0); hi = P.max(0); hgt = hi[1] - lo[1]
    low = P[P[:, 1] < lo[1] + 0.04 * hgt]; tx = float(np.median(low[:, 0]))
    for it in out:   # -> feet, trunk base at origin (1/8" = 1'-0": 9 pt per ft)
        it['sub'] = [[(seg[0],) + tuple(((p[0] - tx) / 9.0, (p[1] - lo[1]) / 9.0) for p in seg[1:]) for seg in s] for s in it['sub']]; it['lw'] /= 9.0
    T[nm] = dict(items=out, h=hgt / 9.0, w=(hi[0] - lo[0]) / 9.0, x0=(lo[0] - tx) / 9.0, x1=(hi[0] - tx) / 9.0)
    print(nm, len(out), 'paths', round(hgt / 9, 1), 'ft tall', round((hi[0] - lo[0]) / 9, 1), 'ft wide', 'fills', sum(1 for it in out if it['fill'] is not None), 'lw ft', round(np.median([it['lw'] for it in out]), 4))
pickle.dump(T, open(OUT, 'wb'))
