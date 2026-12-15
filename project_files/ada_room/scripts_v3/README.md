# ADA room scripts v3 (7 Dec 2026)
- Plan v6: bath rearranged per Cindi's markup on plan v5 (shower along west wall north end, toilet SW corner on west wall with grab bars on south + west walls, sink + mirror on south wall by the partition, bench along north wall). ada_remap.py is exec'd by make_plan2.py output only when ADAREMAP=1.
  cd fp && ADAREMAP=1 DUMP=1 DUMPBOX='[795.3,-11.7,817.0,-1.2]' DUMPOUT=ada1_geom_v2.json WAVEA=0.26 LWF=2.5 OUTNAME=ADA_Room_Plan_v6 DPI=200 CIRCLES='[[801.35,-6.3],[807.42,-7.0]]' python3 fp_ada.py F3 style_ada_mt.py out/
- Cutaway v8: COLSHIFT=-0.45,-0.6 WHITEFURN=1 WHITEALL=1 prep2.py ada1_geom_v2.json sceneA8.json '#E9E2D5' -10.4 796.6 '[[801.35,-6.3],[807.42,-7.0]]' 818 0.5
  add_figure.py sceneA8.json joy_dec90.npz sceneA8f.json 801.35 -6.3 225 4.4
  python3 woodtex.py   (port of woodTex() from connection/scripts_v3/node.js -> wood_beam.npy, wood_col.npy)
  RIBC='#B9B1A3' DPI=200 python3 axon2.py sceneA8f.json ADA_Room_Cutaway_Axon_v8.png 230 55 "ADA Guest Room Cutaway Axon" 200
  axon2.py env: WOOD=1 (node wood texture on beams/columns, 30 in tile, grain along member), SHADOWS=1 white sun SUNAZ=185 SUNEL=45, SHADOWK=0.20 (shadow darkness), soft 3x3 shadow-map edges.
