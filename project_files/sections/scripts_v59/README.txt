Long Section A v59 (Cindi 08:51): truck + crane.
- construction_fig.py: ORIGINAL side-elevation drawings in feet (not traced from her reference images):
  day-cab tractor + 22 ft flatbed trailer carrying a Frost Blue 4-bed unit (20.1 x 10 ft, model 4B size), and a crawler crane
  (38 ft tracks, ~180 ft lattice boom) lifting a pink private unit (20.3 x 10 ft, model P size) on a spreader + slings.
  Run: python3 figs/construction_fig.py '{"tip_dx": -105.5, "tip_dz": 155.9, "hook_z": 145.0}'
  -> trees/construction_v1.pkl (for vec.py) + figs/Truck_v1.svg + figs/Crawler_Crane_v1.svg (also in sections/figures/).
- vec.py: truck at the picture plane on the ground line, right of the grid-1 end wall (page x 4330-5012), entourage line style
  (white fill, silhouette 1.5x the light grey inside lines). Crane ~290 ft from the eye (12 px/ft), faded (fills 35% to white,
  pale lines), layer just above the ground plane so the building, trees and truck cover it. Layers: Landscape/Construction/Truck,
  Landscape/Construction/Crane (far). Callout as v58.
