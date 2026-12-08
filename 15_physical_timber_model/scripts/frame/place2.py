import pickle, json, itertools, numpy as np
from jtypes_fn import shape
src=open('draw.py').read(); exec(src[src.index('IDS='):src.index('X=[')])
J=pickle.load(open('jmesh.pkl','rb')); arms=pickle.load(open('arms.pkl','rb'))
PA=[[(1,0,0),(0,1,0),(0,0,1)],[(1,0,0),(-1,0,0),(0,1,0),(0,0,1)],[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)],
    [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]]
import pickle as pk
geo=[]
for (s,n,T),A in zip(J,PA):
    P=np.array([p for t in T for p in t]); lo,hi=P.min(0),P.max(0)
    c=[(lo[a]+hi[a])/2 if any(v[a]<0 for v in A) and any(v[a]>0 for v in A) else lo[a]+10.95/4 for a in range(3)]
    V=((P-np.array(c))/3.175).round(3)
    geo.append(V.flatten().tolist())
    print('core',np.round(c,2),'extent ft',V.min(0),V.max(0))
geo.append(pk.load(open('flat4.pkl','rb')).flatten().tolist())
PA.append([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)])
rots=[]
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1,-1),repeat=3):
        R=np.zeros((3,3));
        for i in range(3): R[i,perm[i]]=sg[i]
        if round(np.linalg.det(R))==1: rots.append(R)
D={'up':(0,0,1),'dn':(0,0,-1),'+x':(1,0,0),'-x':(-1,0,0),'+y':(0,1,0),'-y':(0,-1,0)}
PI={'JNT-02':0,'JNT-03':1,'JNT-04':1,'JNT-06':2,'JNT-07':2,'JNT-05':4,'JNT-08':3}
inst=[];feet=[]
for k,a in arms.items():
    jid=IDS[shape(a)][0]
    if jid=='JNT-01': feet.append([k[0],k[1]]); continue
    p=PI[jid]; need={D[s] for s in a}
    for R in rots:
        got={tuple(int(v) for v in R@np.array(x)) for x in PA[p]}
        if need<=got: break
    else: raise Exception((k,jid))
    inst.append([p,k[0],k[1],k[2]-0.5]+R.astype(int).flatten().tolist())
print(len(inst),len(feet))
open('pieces.js','w').write('const PGEO='+json.dumps(geo,separators=(',',':'))+';const PINST='+json.dumps(inst,separators=(',',':'))+';const FEET='+json.dumps(feet)+';')
