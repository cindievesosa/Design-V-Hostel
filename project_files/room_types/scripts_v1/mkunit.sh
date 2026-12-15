# usage: mkunit.sh TAG "Title" X0 X1 Y0 Y1 FLOOR   (ZOOM env optional)
set -e
TAG=$1; TTL=$2; X0=$3; X1=$4; Y0=$5; Y1=$6
cd /tmp/work/ada
python3 make_plan2.py $X0 $X1 $Y0 $Y1 $TAG "$TTL"
python3 - $TAG <<'PY'
import sys,re
t=sys.argv[1]; s=open(f'/tmp/work/ada/style_{t}.py').read()
a=s.index('_bx=0.72'); b=s.index('# v49 (Cindi): grid bubbles')
s=s[:a]+"exec(open('/tmp/work/ada/mt_block.py').read())\n"+s[b:]
open(f'/tmp/work/ada/style_{t}_mt.py','w').write(s)
PY
