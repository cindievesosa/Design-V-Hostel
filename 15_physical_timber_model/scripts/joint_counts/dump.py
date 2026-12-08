import rhino3dm, sys, pickle
m=rhino3dm.File3dm.Read(sys.argv[1])
out=[]
for o in m.Objects:
    l=m.Layers[o.Attributes.LayerIndex].FullPath
    if l.startswith('02 STRUCTURE'):
        g=o.Geometry; bb=g.GetBoundingBox()
        out.append((l,str(g.ObjectType),o.Attributes.Name,(bb.Min.X,bb.Min.Y,bb.Min.Z,bb.Max.X,bb.Max.Y,bb.Max.Z)))
pickle.dump(out,open('struct.pkl','wb'))
