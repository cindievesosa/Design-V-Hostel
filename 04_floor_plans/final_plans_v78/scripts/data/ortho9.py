# Regularise the ruin cut: every straight wall becomes a band with one inner + one outer face, so all corners are clean 90 deg.
import pickle,sys,numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
R=pickle.load(open(sys.argv[1],'rb'))
# approx wall windows: (orient, along0, along1, across0, across1)   V: along=y, across=x ; H: along=x, across=y
WIN=[('V',-16,92,789.5,797),('V',-16,32,824,831),('V',67,92,824,831),('V',-16,32,919.5,926),('V',67,92,919.5,926),('V',-16,92,954,961),
     ('H',789,831,-16,-11),('H',919,961,-16,-11),('H',789,831,87,92),('H',919,961,87,92),('H',824,926,25.5,32),('H',824,926,67.5,73.5)]
def faces(U,o,a0,a1,c0,c1):
    cs=np.arange(c0,c1,0.05); prof=[]
    for c in cs:
        ln=box(c,a0,c+0.05,a1) if o=='V' else box(a0,c,a1,c+0.05)
        prof.append(U.intersection(ln).area/0.05)
    prof=np.array(prof); m=prof>0.35*prof.max(); i=np.nonzero(m)[0]
    # largest contiguous run
    runs=np.split(i,np.nonzero(np.diff(i)>1)[0]+1); r=max(runs,key=lambda r:prof[r].sum())
    return cs[r[0]],cs[r[-1]]+0.05
def reg(G,bands):
    out=[]; used=[]
    for o,a0,a1,f0,f1 in bands:
        B=box(f0,a0,f1,a1) if o=='V' else box(a0,f0,a1,f1); used.append(B)
        g=G.intersection(B); t=f1-f0
        s=np.arange(a0,a1,0.05); fill=[]
        for v in s:
            ln=box(f0,v,f1,v+0.05) if o=='V' else box(v,f0,v+0.05,f1)
            fill.append(g.intersection(ln).area/(0.05*t)>0.45)
        fill=np.array(fill+[False]); iv=[]; st=None
        for k,fv in enumerate(fill):
            if fv and st is None: st=k
            if not fv and st is not None: iv.append([s[st],s[k-1]+0.05]); st=None
        mg=[]
        for p in iv:
            if mg and p[0]-mg[-1][1]<0.35: mg[-1][1]=p[1]
            else: mg.append(p)
        for p0,p1 in mg:
            if p1-p0<0.3: continue
            for c in bands:
                if c[0]==o or not (c[1]-0.5<=f0 and f1<=c[2]+0.5): continue
                g0,g1=c[3],c[4]
                if g0-1.0<=p1<=g1+3: p1=g1
                if g0-3<=p0<=g1+1.0: p0=g0
            out.append(box(f0,p0,f1,p1) if o=='V' else box(p0,f0,p1,f1))
    U=unary_union(used)
    rest=G.difference(U.buffer(0.01))
    keep=[p for p in getattr(rest,'geoms',[rest]) if p.area>3.0 and p.buffer(-0.6).area>0]
    return unary_union(out+keep).buffer(0.02,join_style=2).buffer(-0.02,join_style=2)
OUT={}
for fl,z in R.items():
    U=unary_union([z['cut'],z['low'],z['beyond']])
    bands=[]
    for o,a0,a1,c0,c1 in WIN:
        f0,f1=faces(U,o,a0,a1,c0,c1); bands.append([o,a0,a1,f0,f1])
    OUT[fl]={k:reg(v,bands) for k,v in z.items()}
    # a piece can't be both: cut wins, then low
    OUT[fl]['low']=OUT[fl]['low'].difference(OUT[fl]['cut'])
    OUT[fl]['beyond']=OUT[fl]['beyond'].difference(unary_union([OUT[fl]['cut'],OUT[fl]['low']]))
    print(fl,[(b[0],round(b[3],2),round(b[4],2)) for b in bands])
pickle.dump(OUT,open(sys.argv[2],'wb'))
