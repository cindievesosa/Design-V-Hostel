# tag skin ribc FY FX BX1 BY1 az title
run(){ BCLIP=$(python3 -c "import sys;sys.path.insert(0,'/tmp/work/ada');from units import U;a,b,c,d=U['$1'][2];print(f'{a-2},{b-1.75},{c+2},{d+1.7}')") WHITEFURN=1 WHITEALL=1 python3 prep2.py ${1}_geom.json scene_$1.json "$2" $4 $5 '[]' $6 $7 >/dev/null && RIBC="$3" DPI=${DPI:-200} python3 axon.py scene_$1.json ${OUTD:-out}/${OUTP}$1_axon.png $8 55 "$9" ${PPF:-200} 2>&1 | grep -v findfont | tail -1; }
#run 4bed  '#C2D1DC' '#98A8B5' 31.6   -885.15 887.55 42.75 310 "4-Bed Dorm Cutaway Axon"
run queen '#C2D1DC' '#98A8B5' 48.75  851.3   862.75 69.5  230 "Queen Room Cutaway Axon"
#run 6bed  '#C5D6C6' '#9DB09E' -10.4  -821.06 823.46 1.75  310 "6-Bed Dorm Cutaway Axon"
run single '#E9E2D5' '#B9B1A3' 62.93 -815.44 817.84 73.58 310 "Single Private Room Cutaway Axon"
#run twin  '#E9E2D5' '#B9B1A3' 5.1    935.6   956.9 15.0   230 "Twin Private Room Cutaway Axon"
#run shower '#DCE8DB' '#AFC0AE' -10.4 -947.1  949.5 0.9    310 "Shower Room Cutaway Axon"
wait
