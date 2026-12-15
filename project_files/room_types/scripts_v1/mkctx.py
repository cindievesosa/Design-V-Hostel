import rhino3dm as r, json, sys
m=r.File3dm.Read(sys.argv[1])
L={i:l.FullPath for i,l in enumerate(m.Layers)}
mass=[];cols=[]
for o in m.Objects:
  l=L[o.Attributes.LayerIndex]
  if 'CORES' in l or 'STRUCTURE (' in l:
    b=o.Geometry.GetBoundingBox(True); bb=[b.Min.X+877,b.Min.Y,b.Min.Z,b.Max.X+877,b.Max.Y,b.Max.Z]
    if 'CORES' in l:
      nm=(o.Attributes.Name or l.split('::')[-1]).upper()
      lay='STAIR' if 'STAIR' in l.split('::')[-1].upper() else 'ELEVATOR'
      mass.append(dict(layer=lay+' '+nm,b=bb)); print(lay,nm,[round(v,2) for v in bb])
    elif bb[5]-bb[2]>6 and bb[3]-bb[0]<2.5 and bb[4]-bb[1]<2.5: cols.append(bb)
json.dump(dict(mass=mass,cols=cols),open(sys.argv[2],'w')); print(len(cols),'cols')
