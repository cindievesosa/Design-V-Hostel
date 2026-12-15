# ADA cutaway v5 (7 Dec 2026): + woman in wheelchair
- Figure from project file joy-in-motion.zip (source/model.glb only; textures ignored), decimated to 90k faces with trimesh (fast_simplification), rendered plain white
  with light shading + grey silhouette lines.
- add_figure.py sceneA4.json joy_dec90.npz sceneA5.json 808.6 -8.2 90 4.4   (x y heading-deg seated-height-ft; she sits in the bedroom turning circle facing the door)
- then: RIBC='#B9B1A3' DPI=200 python3 axon.py sceneA5.json ADA_Room_Cutaway_Axon_v5.png 230 55 "ADA Guest Room Cutaway Axon" 200
- sceneA4.json = COLSHIFT=-0.45,-0.6 WHITEFURN=1 WHITEALL=1 prep2.py ada1_geom.json sceneA4.json '#E9E2D5' -10.4 796.6 '[[801.35,-6.3],[807.42,-8.2]]' 818 0.5
- v6 axon / v4 plan: bedroom turning circle moved to (807.42,-7.0) toward the room centre; figure centred on it: add_figure.py sceneA6.json joy_dec90.npz sceneA6f.json 807.42 -7.0 90 4.4
- axon v7: figure in the bath turning circle facing the viewer: add_figure.py sceneA6.json joy_dec90.npz sceneA7f.json 801.35 -6.3 225 4.4 ; plan v5: no centre crosses on the circles (extra_plan2.py).
