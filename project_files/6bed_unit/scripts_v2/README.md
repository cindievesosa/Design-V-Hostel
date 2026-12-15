# 6-bed dorm exploded axon v2 (7 Dec 2026): top unit 6B-3, F5 +48, west wing (plan x 795.5-807, y 48.84-72.26), with solar
Same pipeline as scripts_v1 (see its README), generalised:
- extract5.py = extract.py with the 6B-3 box -> 6b3_geom.json (python3 extract5.py F5 x out/)
- explode_prep.py env: UNITBOX, NOFURN=1 (no furniture or bath fixtures; partitions, bath tile walls, frosted sliding doors + frames kept),
  SOLAR=1: two PV rows (plan x 796.4 + 801.6, as in model v14 '12 PV'), 3.5 ft slope at 35 deg facing plan -x (true south), legs on the roof, own layer SOLARD above the roof.
  UNITBOX='[795.5,48.84,807.0,72.26]' NOFURN=1 SOLAR=1 WALLD=9 WIND=16 SKIND=23 ROOFD=21 SOLARD=9 FLOORD=-9 BASED=-19 python3 explode_prep.py 6b3_geom.json sc7.json
- NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc7.json 6Bed_Dorm_Exploded_Axon_v2.png 230 45 "6-Bed Dorm Exploded Axon" 150   (view from plan SW = glazed south face + solar side)
