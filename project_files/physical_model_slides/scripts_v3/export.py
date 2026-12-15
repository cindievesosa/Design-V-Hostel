# export frame/joints/units from the 1/8" Rhino file to JSON for three.js
import rhino3dm as r, json, sys
f=r.File3dm.Read(sys.argv[1]); out={'sticks':[],'joints':[],'units':[]}
def mesh(g):
    V=[];F=[]
    ms=[g] if isinstance(g,r.Mesh) else [fc.GetMesh(r.MeshType.Any) for fc in g.Faces]
    for m in ms:
        if not m: continue
        o=len(V)//3
        for i in range(len(m.Vertices)):
            p=m.Vertices[i]; V+= [round(p.X,3),round(p.Y,3),round(p.Z,3)]
        for i in range(len(m.Faces)):
            q=m.Faces[i]; F+=[o+q[0],o+q[1],o+q[2]]
            if q[2]!=q[3]: F+=[o+q[0],o+q[2],o+q[3]]
    return V,F
for o in f.Objects:
    li=o.Attributes.LayerIndex; g=o.Geometry; n=o.Attributes.Name or ''
    if li==0:
        b=g.GetBoundingBox(); out['sticks'].append([b.Min.X,b.Min.Y,b.Min.Z,b.Max.X,b.Max.Y,b.Max.Z,n])
    elif li==1:
        V,F=mesh(g); out['joints'].append({'n':n,'v':V,'f':F})
    elif li==2:
        V,F=mesh(g); out['units'].append({'n':n,'v':V,'f':F})
json.dump(out,open(sys.argv[2],'w'))
print({k:len(v) for k,v in out.items()})
