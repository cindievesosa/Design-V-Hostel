# v3: STEP with ONLY the 6 print pieces (print orientation, mm, laid out on the bed side by side), valid closed solids.
import sys, cadquery as cq
from cadquery import Vector
import geom_cq as C, geom_v3 as G
MM=3.175; OUT=sys.argv[1]
pieces=[]
for core in ('West','East'):
    A,B=C.half('A'),C.half('B')
    E=C.elevator(G.EL,'west') if core=='West' else C.elevator(G.EL_E,'east')
    for nm,sh,rot in (('Stair Half A',A,-90),('Stair Half B',B,90),('Elevators',E,0)):
        if rot: sh=sh.rotate(Vector(0,0,0),Vector(0,1,0),rot)
        sh=sh.scale(MM)
        bb=sh.BoundingBox(); sh=sh.translate(Vector(-bb.xmin,-bb.ymin,-bb.zmin))
        pieces.append((f'{core} {nm}',sh))
asm=cq.Assembly(name='Core_Prints_1-8in_v3')
y=0
COL={'Stair Half A':(0.77,0.84,0.78),'Stair Half B':(0.87,0.72,0.75),'Elevators':(0.91,0.89,0.84)}
for nm,sh in pieces:
    sh=sh.translate(Vector(0,y,0)); bb=sh.BoundingBox()
    solids=sh.Solids()
    print(nm,'valid',sh.isValid(),'solids',len(solids),'closed',all(s.Closed() if hasattr(s,'Closed') else True for s in solids),
          'size mm',round(bb.xlen,1),round(bb.ylen,1),round(bb.zlen,1),'vol',round(sh.Volume()/1000,1),'cm3')
    k=nm.split(' ',1)[1]
    asm.add(sh,name=nm.replace(' ','_'),color=cq.Color(*COL[k]))
    y+=bb.ylen+10
asm.save(OUT,exportType='STEP')
print('saved',OUT)
