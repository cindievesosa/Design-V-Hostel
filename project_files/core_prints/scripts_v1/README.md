# Core print split diagram v1 (8 Dec 2026)
1/8" = 1'-0" prints of the fire stair + elevator cores, west core shown (east core = same stair, elevators on the east side, 10 ft wide block).
- geom.py OUT.json: builds Half A (outer wall x'0, run 1 per floor), Half B (run 2), elevator block (2 cars, door indents 3.5x7 ft, 0.5 ft deep, F1-F5) with manifold3d, in feet. Local coords x'=plan x-835.5, y'=plan y-30.55.
  Floors at 14 ft (physical frame README), top 68 ft, base plinth -1 ft. Cut at x'=4.7 (long centre line). Mullions thickened to 0.3 ft (~1 mm). 4 pin holes dia 1.9 mm in plinth + roof on the cut face.
- render.html + shot.py: three.js sheet (npm three@0.160.0, @fontsource/montserrat woff in fonts/), python3 shot.py . 1 out.png (playwright + /usr/bin/google-chrome).
