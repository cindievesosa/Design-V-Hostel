import rhino3dm as r, pickle, numpy as np, collections, sys
m=r.File3dm.Read(sys.argv[1])
L={l.Index:l for l in m.Layers}; byid={l.Id:l for l in m.Layers}
def path(i):
    l=L[i]; n=[]
    while l: n.append(l.Name); l=byid.get(l.ParentLayerId)
    return '::'.join(reversed(n))
T=collections.Counter(); out=[]
for o in m.Objects:
    p=path(o.Attributes.LayerIndex)
    if not p.startswith('MASONRY'): continue
    g=o.Geometry; T[(type(g).__name__,p)]+=1
    if isinstance(g,r.Brep):
        VV=[];FF=[];n=0
        for i in range(len(g.Faces)):
            mm=g.Faces[i].GetMesh(r.MeshType.Any)
            if not mm: continue
            V=[[v.X,v.Y,v.Z] for v in mm.Vertices]; VV+=V
            FF+=[[a+n for a in mm.Faces[j]] for j in range(len(mm.Faces))]; n+=len(V)
        if VV: out.append((np.array(VV),np.array(FF),p))
        continue
    if isinstance(g,r.Extrusion): g=g.GetMesh(r.MeshType.Any)
    if isinstance(g,r.Mesh):
        V=np.array([[v.X,v.Y,v.Z] for v in g.Vertices]); F=[]
        for i in range(len(g.Faces)):
            f=g.Faces[i]; F.append(f)
        out.append((V,np.array(F),p))
print(T); print(len(out))
pickle.dump(out,open('mason_mesh.pkl','wb'))
