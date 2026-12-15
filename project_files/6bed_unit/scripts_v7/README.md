# 6-bed exploded axon v7 (7 Dec 2026): v6 spread much wider + batt much lighter (#F8F5EC, fibre lines #E9E1CC)
UNITBOX='[795.5,48.84,807.0,72.26]' PLYT=0.344 OUTT=0.344 SANDWICH=1 WALLD=12 BATTD=19.5 OUTD=27 WIND=34.5 SKIND=42 FIND=-8 RADD=-16.5 FLOORD=-25 BASED=-35 ROOFD=31 SOLARD=13 BATT=1 RADIANT=1 NOFURN=1 SOLAR=1 python3 explode_prep.py 6b3_geom.json sc16.json
LABELS=1 CONLINES=1 NOARROWS=1 NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc16.json 6Bed_Dorm_Exploded_Axon_v7.png 230 45 "6-Bed Dorm Exploded Axon" 115   (PPF 150 ran out of memory at this spread)
