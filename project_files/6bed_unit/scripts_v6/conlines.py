# exec'd by explode_axon.py before the edges are traced: thin dashed construction (alignment) lines showing where each exploded piece lands.
# hidden-line tested like every other edge. Vertical lines at the CLT box corners (deck -> floor layers -> walls' home -> roof -> PV),
# horizontal lines on each face from the CLT line out through the window plane to the skin, at the box ends and at every window/door frame corner.
_g=D['groups']; X0,Y0,X1,Y1=_g['box']; WT=_g['wtop']; RT=_g['rt']
CX0,CY0,CX1,CY1=X0+0.25,Y0+0.25,X1-0.25,Y1-0.25
ztop=WT+RT+_g['roofd']
zbot=_g['based']
for (x,y) in ((CX0,CY0),(CX1,CY0),(CX1,CY1),(CX0,CY1)):
    EDGES.append(([x,y,zbot],[x,y,ztop-RT],'con'))
# PV: from the rack legs' feet on the roof up to the panels
for o in D['boxes']:
    if o.get('layer')=='solar' and o['m']=='metal':
        b=o['b']; x=(b[0]+b[3])/2; y=(b[1]+b[4])/2; dzs=o['off'][2]
        EDGES.append(([x,y,ztop],[x,y,b[2]],'con'))
# faces
NRMF={'W':(-1,0),'E':(1,0),'S':(0,-1),'N':(0,1)}
SK=_g['skind']
def hline(f,s,z,d0,d1):
    ux,uy=NRMF[f]
    if f in 'WE':
        xb=CX0 if f=='W' else CX1; EDGES.append(([xb+ux*d0,s,z],[xb+ux*d1,s,z],'con'))
    else:
        yb=CY0 if f=='S' else CY1; EDGES.append(([s,yb+uy*d0,z],[s,yb+uy*d1,z],'con'))
for f in 'WESN':
    ends=(Y0,Y1) if f in 'WE' else (X0,X1)
    for s in ends:
        for z in (0.0,WT):
            hline(f,s,z,0.0,SK)
# window / door frame corners: from the wall opening out to the skin opening
for o in D['boxes']:
    if o.get('layer')=='window' and o['m'] in ('glass','door') and o.get('face'):
        f=o['face']; b=o['b']; dx,dy,_=o['off']; b0=[b[0]-dx,b[1]-dy,b[2],b[3]-dx,b[4]-dy,b[5]]
        ss=(b0[1],b0[4]) if f in 'WE' else (b0[0],b0[3])
        for s in ss:
            for z in (b0[2],b0[5]):
                hline(f,s,z,0.0,SK)
STY['con']=('#7A828C',0.5,(0,(5,4)))
SEG['con']=[]
