# export ruin wall meshes (layers "01 RUIN WALLS") from the whole-building model, scaled ft -> 1/8" model mm
import rhino3dm as r, json, numpy as np, sys
src=sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/models/Hostel_Whole_Building_v14_clean.3dm'
m=r.File3dm.Read(src)
L=[l.FullPath for l in m.Layers]
S=3.175
walls={}
def addmesh(w,me):
    if me is None or len(me.Vertices)==0 or len(me.Faces)==0: return
    V=np.array([[p.X,p.Y,p.Z] for p in me.Vertices])*S
    F=[]
    for i in range(len(me.Faces)):
        f=me.Faces[i]
        F.append((f[0],f[1],f[2]))
        if f[2]!=f[3]: F.append((f[0],f[2],f[3]))
    d=walls.setdefault(w,{'v':[],'f':[],'n':0})
    d['v'].append(V); d['f'].append(np.array(F)+d['n']); d['n']+=len(V)
for o in m.Objects:
    li=o.Attributes.LayerIndex
    if not L[li].startswith('01 RUIN WALLS'): continue
    name=L[li].split('::')[1]
    g=o.Geometry
    if isinstance(g,r.Extrusion): addmesh(name,g.GetMesh(r.MeshType.Any))
    elif isinstance(g,r.Brep):
        for f in g.Faces: addmesh(name,f.GetMesh(r.MeshType.Any))
out=[]
for k,d in walls.items():
    V=np.vstack(d['v']); F=np.vstack(d['f'])
    # weld coincident vertices
    q=np.round(V,2); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel()
    F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    out.append({'n':k,'v':np.round(u,2).ravel().tolist(),'f':F.ravel().tolist()})
    print(k,len(u),len(F),u.min(0).round(1),u.max(0).round(1))
json.dump(out,open('walls.json','w'))
