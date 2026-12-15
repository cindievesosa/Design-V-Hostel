# 6-bed exploded axon v4 (7 Dec 2026): v3 + 4 in batt insulation layer in the exterior walls (between CLT and skin, own exploded layer)
- BATT=1 (BATTT=0.333 ft, BATTD offset), same openings as the skin, floor to wall top, colour #EDE6D2 with quilted wave lines (battfn in explode_axon.py).
  UNITBOX='[795.5,48.84,807.0,72.26]' BATT=1 BATTD=13 RADIANT=1 FIND=-5 RADD=-11 NOFURN=1 SOLAR=1 WALLD=8.5 WIND=18 SKIND=24 ROOFD=21 SOLARD=9 FLOORD=-17 BASED=-25 python3 explode_prep.py 6b3_geom.json sc11.json
  CONLINES=1 NOARROWS=1 NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc11.json 6Bed_Dorm_Exploded_Axon_v4.png 230 45 "6-Bed Dorm Exploded Axon" 150
