Long Section A v70 (Erickson, 8 Dec 7:36 PM ET) = v69 with the fire-stair railings removed (well-side guard, posts and wall handrail).
clean.py (from scripts_v44): railings are left out unless env STAIR_RAILS=1. vec.py = scripts_v69 (unchanged).
Full rebuild from scratch (9 Dec), in an empty folder:
  npm i three playwright-core @fontsource/montserrat   (convert montserrat-latin-500/700-normal.woff2 to /root/.fonts/*.ttf, family names "Montserrat Medium"/"Montserrat Bold")
  repo 13_perspective_sections/scripts/dump.py + lib.py (point at repo models/Hostel_Whole_Building_v9.3dm, write v9.pkl); scripts_v36/extra.py -> extra.pkl
  python3 clean.py; python3 prep.py (scripts_v66)
  trees_parse.py uploads/hearth/6edfe517... trees/trees_v1.pkl ; trees_parse.py uploads/hearth/60fc705b... trees/people_v1.pkl
  wheelchair_fig.py (v55); construction_fig.py (v61) '{"tip_dx": -105.5, "tip_dz": 155.9, "hook_z": 145.0}'; birds_fig.py (v65); roots.py (v63)
  callout/ from scripts_v58; trees/ground_texture_v1.png from scripts_v44; cutsA_v6.json from scripts_v60; style/view_id.html/shoot_id.js from scripts_v39
  GTEX_LIGHT=0.5 python3 vec.py cutsA_v6.json "Long Section" Long_Section_A_v70
4K: final_4k/Long_Section_A_v70_4K.png/.jpg (3840x2485).
