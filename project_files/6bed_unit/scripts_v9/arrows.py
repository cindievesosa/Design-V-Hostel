# exec'd by explode_axon.py after the image + edges are on `ax`: short open-V assembly arrows (beam-column node style), no text
_g=D['groups']; X0,Y0,X1,Y1=_g['box']; WT=_g['wtop']; RT=_g['rt']
AW=float(__import__('os').environ.get('ARROWLW','2.4')); HEAD=float(__import__('os').environ.get('ARROWHEAD','0.55'))
def _vis(P):
    S_=proj([P]); px=topix(S_)[0]; xi=int(np.clip(px[0],0,Wp-1)); yi=int(np.clip(px[1],0,Hp-1))
    return S_[0,2]>=Z[yi,xi]-0.3
def arrow3d(P,Q):
    M_=[(P[i]+Q[i])/2 for i in range(3)]
    if not _vis(M_): return
    a=proj([P])[0,:2]; b=proj([Q])[0,:2]; dvec=b-a; L=np.linalg.norm(dvec)
    if L<1e-6: return
    t=dvec/L; nrm=np.array([-t[1],t[0]]); h=min(HEAD,0.45*L)
    p1=b-t*h+nrm*h*0.62; p2=b-t*h-nrm*h*0.62
    ax.plot([a[0],b[0]],[a[1],b[1]],color='#111111',lw=AW,solid_capstyle='round',zorder=9)
    ax.plot([p1[0],b[0],p2[0]],[p1[1],b[1],p2[1]],color='#111111',lw=AW,solid_joinstyle='miter',solid_capstyle='round',zorder=9)
def harrow(face,s,z,o_from,o_to,frac=0.5):
    """horizontal arrow on a face: along the face at coordinate s, height z, from offset o_from to o_to (distance outside the CLT line)"""
    L=o_from-o_to; m=(o_from+o_to)/2; a=m+L*frac/2; b=m-L*frac/2
    if face=='S': P,Q=[s,Y0-a,z],[s,Y0-b,z]
    elif face=='N': P,Q=[s,Y1+a,z],[s,Y1+b,z]
    elif face=='W': P,Q=[X0-a,s,z],[X0-b,s,z]
    else: P,Q=[X1+a,s,z],[X1+b,s,z]
    arrow3d(P,Q)
def varrow(x,y,z_from,z_to,frac=0.5):
    L=z_from-z_to; m=(z_from+z_to)/2; arrow3d([x,y,m+L*frac/2],[x,y,m-L*frac/2])
WD,ND,SD=_g['walld'],_g['wind'],_g['skind']
ZA=float(__import__('os').environ.get('ARROWZ',str(WT+RT+0.9)))
# per face: skin -> window plane, window -> wall, wall -> floor edge.  positions along each face (plan ft)
_lx=(X1-X0)>(Y1-Y0)
POS=json.loads(__import__('os').environ['ARROWPOS']) if __import__('os').environ.get('ARROWPOS') else (
    {'S':[X0+4.5,X0+16.0],'N':[X0+4.5,X0+10.5],'W':[(Y0+Y1)/2],'E':[(Y0+Y1)/2]} if _lx else
    {'W':[Y0+0.3*(Y1-Y0),Y0+0.7*(Y1-Y0)],'E':[Y0+0.3*(Y1-Y0),Y0+0.7*(Y1-Y0)],'S':[(X0+X1)/2],'N':[(X0+X1)/2]})
for f,ss in POS.items():
    for s_ in ss:
        harrow(f,s_,ZA,SD+0.1,ND+0.35)
        harrow(f,s_,ZA,ND-0.05,WD+0.35)
        harrow(f,s_,ZA,WD-0.1,0.6)
# vertical: roof down onto the walls, interior down onto the floor, floor down onto the platform deck
for (x,y) in ((X0+2.0,Y0+1.5),(X1-2.0,Y1-1.5)):
    varrow(x,y,WT+_g['roofd']-0.05,WT+0.2)
for (x,y) in ((X1-1.2,Y0+1.2),(X0+1.2,Y1-1.2)):
    if _g.get('radiant'):
        varrow(x,y,-0.15,_g['find']+0.17); varrow(x,y,_g['find']-0.15,_g['radd']+0.15)
        varrow(x,y,_g['radd']-0.27,_g['floord']+0.15)
    else: varrow(x,y,-0.15,_g['floord']+0.15)
    varrow(x,y,_g['floord']-RT-0.15,_g['based']+0.15)

if any(M for M in D.get('meshes',[])):
    _sd=_g.get('solard',0)
    for (x,y) in ((X0+2.4,Y0+3.0),(X0+7.6,Y1-3.0)):
        varrow(x,y,WT+RT+_g['roofd']+_sd-0.1,WT+RT+_g['roofd']+0.3)
