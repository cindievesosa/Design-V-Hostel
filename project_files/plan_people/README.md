# plan_people: scale-figure library (v1, 7 Dec 2026)

Source: 5 free packs from Studio Alternativi (studioalternativi.com/collections/free), drawn by CAD Lab Studio
(the School set is by Studio Alternativi): Mixed People Set, Line Drawing People Pack 01, Pack 02, People Mix,
School Students Sitting Top View (Educational licence).

LICENCE / CREDIT (free products): academic and commercial use OK. Credit "Studio Alternativi" (with a link if online)
and the creator (CAD Lab Studio). Tag Studio Alternativi if you post work on social media. Do not resell the figures
on their own; they must be part of a larger drawing. Suggested credit line:
"Scale figures: CAD Lab Studio / Studio Alternativi (studioalternativi.com)".

## Folders
- originals/<pack>/ : the untouched .ai and .dwg files from each zip.
- plan/<pack>/ : 44 top-view figures, one per file (PDF opens in Illustrator, SVG anywhere).
- elevation/<pack>/ : 52 side/front-view figures, one per file.
- Every split figure is redrawn at 1:50 (1 m = 2 cm), so all packs share one scale. Scale up 1:50 -> your sheet scale.
  Pack scale was set from standing elevation figures (~1.72 m); School set from desk/laptop size (estimate).
- figure_index_v1.csv : every figure with its real width and depth/height in metres.
- Plan_Figures_Contact_Sheet_v1.png / Elevation_Figures_Contact_Sheet_v1.png : previews at one scale with a 1 m bar.
- Floor_1_Plan_v92_people_v1.png : F1 v92 with 8 plan figures (10 people) at true scale (25 px per ft).
  Figure ink thickened slightly so it reads at 1/8" = 1'-0"; white body fills kept.
- scripts_v1/ : seg.py (find figures), extract_figs.py (split + sort + scale), contact.py, populate_f1.py.

## v2 (7 Dec 2026, Cindi): white fill + new line weights
- plan_v2/, elevation_v2/ : every figure has a white-filled silhouette; inner lines 30% of the original weight (-70%),
  outer outline 80% (-20%). The outline is traced from each figure's outer edge (scripts_v2/reweight_v2.py). v1 folders kept.
- Plan_/Elevation_Figures_Contact_Sheet_v2.png : shown on the deck tint so the white fills read.
- Floor_1_Plan_v92_people_v2.png : same 10 people, v2 style; outline ~1.1 px, inner ~0.4 px at 25 px/ft
  (= 80% / 30% of the v1 plan weight). scripts_v2/populate_f1_v2.py.
