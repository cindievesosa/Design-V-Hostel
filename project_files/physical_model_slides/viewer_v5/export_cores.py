import rhino3dm as r, json, sys
m=r.File3dm.Read(sys.argv[1]); out=[]
for o in m.Objects:
    lay=m.Layers[o.Attributes.LayerIndex].FullPath
    if not lay.startswith('CORES ASSEMBLED'): continue
    g=o.Geometry; v=g.Vertices; f=g.Faces
    P=[round(v[i].X/3.175,3) for i in range(len(v)) for _ in [0]]
    pos=[]
    for i in range(len(v)): pos+= [round(v[i].X/3.175,3),round(v[i].Y/3.175,3),round(v[i].Z/3.175,3)]
    idx=[]
    for i in range(f.Count):
        q=f[i]; idx+=[q[0],q[1],q[2]]
        if q[2]!=q[3]: idx+=[q[0],q[2],q[3]]
    out.append({'n':lay.split('::')[1],'v':pos,'f':idx})
    print(lay, len(v), len(idx)//3)
open(sys.argv[2],'w').write('const CORES='+json.dumps(out,separators=(',',':'))+';\n')
