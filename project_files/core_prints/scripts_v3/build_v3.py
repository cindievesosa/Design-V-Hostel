# Both cores -> STLs (print orientation, mm) + Rhino 3dm (mm, frame coordinates + print layout)
import sys, os, numpy as np, trimesh, rhino3dm
sys.path.insert(0,os.path.dirname(__file__))
import geom_v3 as g
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
MM=3.175
ORIG={'West':835.5,'East':906.1}
def tm(m):
    me=m.to_mesh(); v=np.array(me.vert_properties)[:,:3]; f=np.array(me.tri_verts)
    return trimesh.Trimesh(v,f,process=False)
def roty(deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg),[0,1,0])
pieces=[]
for core in ('West','East'):
    A,B=g.half('A'),g.half('B')
    E=g.elevator(g.EL,face='west') if core=='West' else g.elevator(g.EL_E,face='east')
    for nm,m,rot in (('Stair_Half_A',A,-90),('Stair_Half_B',B,90),('Elevators',E,0)):
        t=tm(m); assert t.is_watertight, (core,nm)
        # frame/model position in mm: x=(plan x-877)*3.175, y=plan y*3.175, z*3.175
        asm=t.copy(); asm.apply_translation([ORIG[core]-877,30.55,0]); asm.apply_scale(MM)
        pr=t.copy()
        if rot: pr.apply_transform(roty(rot))
        pr.apply_scale(MM); pr.apply_translation(-pr.bounds[0])
        pieces.append((core,nm,asm,pr))
        fn=f'{OUT}/Core_{core}_{nm}_1-8in_v2.stl'; pr.export(fn)
        print(core,nm,'print size mm',np.round(pr.extents,1),'vol cm3',round(pr.volume/1000,1))
f=rhino3dm.File3dm(); f.Settings.ModelUnitSystem=rhino3dm.UnitSystem.Millimeters
COL={'Stair_Half_A':(197,214,198),'Stair_Half_B':(221,183,191),'Elevators':(233,226,213)}
def layer(name,col,parent=None):
    L=rhino3dm.Layer(); L.Name=name; L.Color=(*col,255)
    if parent is not None: L.ParentLayerId=f.Layers[parent].Id
    return f.Layers.Add(L)
top1=layer('CORES ASSEMBLED (frame coordinates, mm)',(60,60,60))
top2=layer('CORES PRINT LAYOUT (stairs flat, elevators upright, mm)',(60,60,60))
def rmesh(t):
    m=rhino3dm.Mesh()
    for v in t.vertices: m.Vertices.Add(*map(float,v))
    for a,b,c in t.faces: m.Faces.AddFace(int(a),int(b),int(c))
    m.Normals.ComputeNormals(); m.Compact(); return m
lay={}
for core,nm,asm,pr in pieces:
    for top,geo,off in ((top1,asm,None),(top2,pr,True)):
        key=(top,core,nm)
        if key not in lay: lay[key]=layer(f'{core} core {nm.replace("_"," ")}',COL[nm],top)
        t=geo.copy()
        if off:  # lay pieces out in a row next to the building, west row then east row
            i=[p[1] for p in pieces[:3]].index(nm); t.apply_translation([400,i*90+(0 if core=='West' else 300),0])
        a=rhino3dm.ObjectAttributes(); a.LayerIndex=lay[key]; a.Name=f'{core} {nm}'
        f.Objects.AddMesh(rmesh(t),a)
fn=f'{OUT}/Core_Prints_Both_Cores_1-8in_v2.3dm'; print(f.Write(fn,7), fn)
