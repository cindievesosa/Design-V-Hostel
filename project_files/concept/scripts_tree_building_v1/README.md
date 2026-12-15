Tree = building concept diagram v1 (7 Dec)
Model: models/Hostel_Whole_Building_v14_clean.3dm. People: her figures PDF uploads/hearth/60fc705b... parsed with trees_parse.py.
  python3 extract.py Hostel_Whole_Building_v14_clean.3dm v14.pkl
  python3 trees_parse.py <people pdf> people.pkl
  RES=3400 python3 axon.py v14.pkl people.pkl ax1      # exploded axon, camera from SE (AZ=225, EL=32), offsets O1..O4 = 70/135/185/240 ft
  python3 compose.py ../Tree_Concept_Diagram_v7.png ax1.png ax1_view.json people.pkl Montserrat-500.ttf out   # LABELS=0 for no text
Layers bottom->top: ruin walls (bark), timber frame + cores + piers (trunk), bridges (branches), units by type colour (fruit), PV (leaves); people on the bridges (biodiversity). Furniture, F1/F2 rooms, library, cafe, trees omitted.
