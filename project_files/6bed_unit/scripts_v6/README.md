# 6-bed exploded axon v6 (7 Dec 2026): both wall leaves 3-ply CLT (4 1/8 in, ply lines) + Montserrat component labels with leaders
- PLYT=0.344 thins the inner leaf to 3-ply (outer face kept on the CLT line), OUTT=0.344 outer leaf; ply lamination lines on tops + ends ('ply' style).
  UNITBOX='[795.5,48.84,807.0,72.26]' PLYT=0.344 OUTT=0.344 SANDWICH=1 OUTD=17.5 BATT=1 BATTD=13 RADIANT=1 FIND=-5 RADD=-11 NOFURN=1 SOLAR=1 WALLD=8.5 WIND=22 SKIND=27.5 ROOFD=21 SOLARD=9 FLOORD=-17 BASED=-25 python3 explode_prep.py 6b3_geom.json sc14.json
- LABELS=1: labels.py (Montserrat Medium 17 pt, leader + dot to a visible point on each component; wall layers on the left from the W face, roof/PV/partitions/floor stack on the right).
  LABELS=1 CONLINES=1 NOARROWS=1 NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc14.json 6Bed_Dorm_Exploded_Axon_v6.png 230 45 "6-Bed Dorm Exploded Axon" 150
