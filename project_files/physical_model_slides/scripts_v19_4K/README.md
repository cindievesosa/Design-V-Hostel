# Slide 1 v19 at 4K (3840x2485)
Same drawing as v19, rendered at a higher pixel ratio.
PR=2.258823529
DSF=$PR python3 shot.py <root> "1b&dark=1&pr=$PR" k4.png
DSF=$PR python3 shot.py <root> "1b&dark=1&mask=1&pr=$PR" k4mask.png
python3 outline.py k4.png k4mask.png out_4K.png 3 1A1A1A in
