# Physical model slides v1 (black background, 3400x2200 = 11x17 at 200 dpi)
Source: repo 15_physical_timber_model/rhino_files/Frame_Joints_Units_1-8in_v2.3dm (+ Joints_Print_Layout for joints1.json).
1. python3 export.py Frame_Joints_Units_1-8in_v2.3dm geom.json   (pip install rhino3dm)
2. npm install three@0.160.0 ; copy Montserrat woff files to fonts/
3. python3 shot.py <workdir> <slide 1-4> out.png   (playwright + /usr/bin/google-chrome; files served via request routing)
render.html?s=1 frame+units axon, s=2 printed joints, s=3 west elevation units in 14 ft frame, s=4 stick kit to scale.
