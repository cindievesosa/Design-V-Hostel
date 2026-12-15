# Build the ADA room enlarged plan from the v78 floor plan script (same graphics), cropped + zoomed.
import re,sys
SRC='/tmp/work/fp/'; Z=8.0   # 1/16 -> 1/2 in = 1 ft
X0,X1,Y0,Y1=[float(a) for a in sys.argv[1:5]]; TAG=sys.argv[5]; TTL=sys.argv[6]
fp=open(SRC+'floor_plan_v78.py').read()
fp=fp.replace("X0,X1,Y0,Y1=783,966,-25,100\n",f"X0,X1,Y0,Y1={X0},{X1},{Y0},{Y1}\n")
fp=fp.replace("_pw=(X1-X0)/8/34; _ph=(Y1-Y0)/8/22; ax=fig.add_axes([(1-_pw)/2,0.155,_pw,_ph])",
              f"_pw=(X1-X0)*{Z}/8/34; _ph=(Y1-Y0)*{Z}/8/22; ax=fig.add_axes([(1-_pw)/2,0.085,_pw,_ph])")
fp=fp.replace("[Y0+3.2,Y1-3.2]","[Y0+0.6,Y1-1.4]").replace("[X0+3.2,X1-3.2]","[X0+1.4,X1-0.6]")
fp=fp.replace("sp=0.75; segs=[]","sp=0.75/2.6; segs=[]")
fp=fp.replace('A=(y1-y0)*0.8','A=(y1-y0)*float(__import__("os").environ.get("WAVEA","0.8"))').replace('A=(x1-x0)*0.8','A=(x1-x0)*float(__import__("os").environ.get("WAVEA","0.8"))').replace("color=c,lw=lw,zorder=8.5)","color=c,lw=lw,zorder=8.5,solid_joinstyle='round',solid_capstyle='round')")
fp=fp.replace('\ncutp=lambda i',"\n# 8B-2 bath-suite jamb (Cindi pin on 8Bed_Dorm_Plan_v3): the stub 803.3-804.5 x -3.03..-2.7 only touched the wall 804.5-804.83 at a corner -> run it under the wall end so they form one L\nfor _w in WL+IT:\n    if _w['m']=='clt' and abs(_w['b'][0]+G[0]-803.3)<0.02 and abs(_w['b'][1]+G[1]+3.03)<0.02 and abs(_w['b'][3]+G[0]-804.5)<0.02: _w['b']=[_w['b'][0],_w['b'][1],_w['b'][2],804.83-G[0],_w['b'][4],_w['b'][5]]\nexec(open('/tmp/work/ada/ada_remap.py').read())\ncutp=lambda i",1)
fp=fp.replace('OUT=OUTDIR+f"Floor_{FLOOR[1]}_Plan_v78.png"','OUT=OUTDIR+OUTNAME')
fp=fp.replace("exec(open(STYLE).read())","exec(open(STYLE).read())\nexec(open('/tmp/work/ada/extra_plan2.py').read())")
st=open(SRC+'style_v78.py').read()
st=st.replace('fig.text(0.045,0.925,f"Floor {FLOOR[1]} Plan"','fig.text(0.045,0.925,TITLE')
# scale bar: 1/2" = 1'-0", ticks 0 1 2 4 ft (same bar look)
st=st.replace("_u=1/8/34",f"_u={Z}/8/34").replace("sa=fig.add_axes([_bx,_by,32*_u,0.012]); sa.set_xlim(0,32)","sa=fig.add_axes([_bx,_by,4*_u,0.012]); sa.set_xlim(0,4)")
st=st.replace("((0,4,1),(4,8,0),(8,16,1),(16,32,0))","((0,0.5,1),(0.5,1,0),(1,2,1),(2,4,0))").replace("for _v in (0,8,16,32)","for _v in (0,1,2,4)")
st=st.replace("""'SCALE 1/16" = 1\\'-0"'""","""'SCALE 1/2" = 1\\'-0"'""")
st=st.replace("_r=1.6;","_r=1.6/5;").replace("(Y1-3.2+_r,)","(Y1-1.4+_r,)").replace("(X0+3.2-_r,)","(X0+1.4-_r,)")
st=st.replace("_n=int(_w*_h*60)",f"_n=int(_w*_h*60*{Z*Z/4})")
st=st.replace("ax.text(_x,_yc","(X0<_x<X1) and ax.text(_x,_yc").replace("ax.add_patch(_GC((_x,_yc)","(X0<_x<X1) and ax.add_patch(_GC((_x,_yc)")
st=st.replace("ax.text(_xc,_y","(Y0<_y<Y1) and ax.text(_xc,_y").replace("ax.add_patch(_GC((_xc,_y)","(Y0<_y<Y1) and ax.add_patch(_GC((_xc,_y)")
assert "1/2" in st and "OUTNAME" in fp
open(f'/tmp/work/ada/fp_{TAG}.py','w').write(f"TITLE={TTL!r}; OUTNAME=__import__('os').environ['OUTNAME']\n"+fp)
open(f'/tmp/work/ada/style_{TAG}.py','w').write(st)
