import trimesh, numpy as np, json, pickle
H=5.475/2; L=8.21; S=3.47/2; F=H
def box(lo,hi): return trimesh.creation.box(bounds=[lo,hi])
parts=[box([-H,-H,-H],[H,H,H])]
holes=[]
for ax,sg in [(0,1),(0,-1),(1,1),(1,-1)]:
    lo=[-H]*3;hi=[H]*3
    if sg>0: lo[ax]=0;hi[ax]=L
    else: lo[ax]=-L;hi[ax]=0
    parts.append(box(lo,hi))
    lo=[-S]*3;hi=[S]*3
    if sg>0: lo[ax]=F;hi[ax]=L+1
    else: lo[ax]=-L-1;hi[ax]=-F
    holes.append(box(lo,hi))
m=trimesh.boolean.union(parts,engine='manifold'); m=trimesh.boolean.difference([m]+holes,engine='manifold')
print(m.is_watertight,m.bounds,len(m.faces))
m.export('Joint_4-way_Flat_Cross_1-8in.stl')
V=(m.vertices[m.faces].reshape(-1,3)/3.175).round(3)
pickle.dump(V,open('flat4.pkl','wb'))
