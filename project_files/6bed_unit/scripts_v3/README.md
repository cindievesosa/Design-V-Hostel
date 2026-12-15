# 6-bed exploded axon v3 (7 Dec 2026): v2 + radiant floor layer, arrows replaced by dashed construction lines
- RADIANT=1: floor stack = finish floor (FIND) / radiant panel #E7E9EA with serpentine PEX loop at 8 in (line style 'pex' #C98A78) (RADD) / floor CLT (FLOORD) / platform deck + beams (BASED).
  UNITBOX='[795.5,48.84,807.0,72.26]' RADIANT=1 FIND=-5 RADD=-11 NOFURN=1 SOLAR=1 WALLD=9 WIND=16 SKIND=23 ROOFD=21 SOLARD=9 FLOORD=-17 BASED=-25 python3 explode_prep.py 6b3_geom.json sc9.json
- CONLINES=1 NOARROWS=1: conlines.py adds hidden-line-tested dashed lines (#7A828C, 0.5) at the CLT box corners (deck to roof), PV leg feet to the roof,
  and on each face from the CLT line out to the skin at the box ends (floor + wall top) and at every window/door frame corner.
  CONLINES=1 NOARROWS=1 NCREASE=999 RIBC='#9DB09E' DPI=200 python3 explode_axon.py sc9.json 6Bed_Dorm_Exploded_Axon_v3.png 230 45 "6-Bed Dorm Exploded Axon" 150
