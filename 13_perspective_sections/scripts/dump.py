import sys,pickle,collections,numpy as np, rhino3dm as r
sys.argv=['x','/tmp/none']
exec(open('lib.py').read())
m=r.File3dm.Read('/mnt/project-files/whole_building_v1/Hostel_Whole_Building_v9.3dm')
def vis(li):
    L=m.Layers; l=L[li]
    while True:
        if not l.Visible: return False
        pid=str(l.ParentLayerId)
        if pid=='00000000-0000-0000-0000-000000000000': return True
        l=[x for x in L if str(x.Id)==pid][0]
out=[];miss=collections.Counter()
for o in m.Objects:
    li=o.Attributes.LayerIndex; path=m.Layers[li].FullPath
    V,F=geom(o.Geometry)
    if not F: miss[path.split('::')[0]+' '+type(o.Geometry).__name__]+=1; continue
    out.append(dict(layer=path,vis=vis(li),color=col(m,o),V=np.asarray(V,np.float32).reshape(-1,3),F=np.asarray(F,np.int32).reshape(-1,3),gid=list(o.Attributes.GetGroupList() or [])))
pickle.dump(out,open('/tmp/ps/w/v9.pkl','wb'))
print(len(out),dict(miss))
c=collections.Counter((d['layer'].split('::')[0],d['vis']) for d in out)
for k,v in sorted(c.items()): print(k,v)
