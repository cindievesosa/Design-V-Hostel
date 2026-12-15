# 6-bed exploded axon v5 (7 Dec 2026): exterior wall = inner CLT | 4 in batt | outer CLT | skin (Cindi card: "Inside a CLT sandwich")
- SANDWICH=1 adds the outer CLT leaf (OUTT=0.333 ft, layer 'wallout', offset OUTD), same openings as batt/skin.
  UNITBOX='[795.5,48.84,807.0,72.26]' SANDWICH=1 OUTD=17.5 BATT=1 BATTD=13 RADIANT=1 FIND=-5 RADD=-11 NOFURN=1 SOLAR=1 WALLD=8.5 WIND=22 SKIND=27.5 ROOFD=21 SOLARD=9 FLOORD=-17 BASED=-25 python3 explode_prep.py 6b3_geom.json sc13.json
  CONLINES=1 NOARROWS=1 NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc13.json 6Bed_Dorm_Exploded_Axon_v5.png 230 45 "6-Bed Dorm Exploded Axon" 150
