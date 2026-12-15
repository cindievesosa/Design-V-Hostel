v6 (7 Dec, her pins): tree greens replaced Photoshop-style (hue 55-170 selected with feathering) by a muted dark pastel green (replace_green_v8.py -> Tree_Concept_Diagram_v8_tree_only.png); PV lighter (#8E9DB1 panels, #E3E8EE cell grid); icons in their own muted colours (leaf #6F8A73, apple #D58B7E, branch #8A7A66, bird #7F95A8, log #A88F6E, roots #858A8F) inside the black rings.
  python3 -I replace_green_v8.py ../Tree_Concept_Diagram_v7.png tree_v8.png
  RES=3400 O3=232 python3 axon_v6.py v14.pkl people.pkl ax6
  ICONS=1 ICONDIR=icons_muted/ python3 compose_v4.py tree_v8.png ax6.png ax6_view.json people.pkl Montserrat-500.ttf out
