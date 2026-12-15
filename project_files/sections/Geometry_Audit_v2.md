# Geometry audit v2: Long Section A + whole-building model (7 Dec 2026)

v2 = v1 plus the fixes from your v38 review. Cleaned model: models/Hostel_Whole_Building_v11_clean.3dm.

## New in v2
- **Platforms on beams:** where a platform stopped at a beam face or at the beam centreline, it now runs across the full beam width (only across the beam, so nothing sticks out past the platform ends). Added: F2 129 sq ft, F3 113 sq ft, F4 244 sq ft, F5 214 sq ft. Every beam cut in the section that carries a platform, unit or room is now fully covered.
- **Lobby roof:** the roof plate sat at +13'-0" to +13'-3", 4 in above the F2 platform. It is now an 8 in slab flush with the platform (+12'-0" to +12'-8"). The joists dropped 1 ft to sit between the beams (model only; hidden in the section).
- **Stair cores:** full-height glass on the east (grid C) face of both cores, from F1 to the underside of the core roof (+58'-7"). The concrete wall behind the glass is now opened: west core x 836.00-844.40, east core x 906.60-915.00.
- **Masonry in the section:** both end walls were cut through a window bay (y=48), so only sills and lintels showed as hatch. They are now cut through the solid piers (y=43), so the hatch runs the full height of each wall.
- **Cafe planting** is unchanged in the model. In the section it is drawn as 2D CAD plants.


Audited and cleaned: timber structure (beams + columns), units, platforms + floor surfaces, roofs; also F1-F2 rooms and cores.
Model checked: Hostel_Whole_Building_v9.3dm plus the section extras (stair cores, curtain wall, PV). 3463 pieces in those groups.

## Main finding (the section)
The 3D view behind the cut was mirrored against the cut. The cut was drawn with grid 1 on the left, but the view looking south shows grid 1 on the right, so east-side units, decks and beams sat behind west-side cut pieces. The building is almost symmetric about grid 4-5, which hid it. This caused most of the odd overlaps: cut frames over the wrong units, floating deck and beam cuts, and "pink" units where the plans have privates.
**Fix:** cut and view now come from the same camera. The section is the true view looking south (grid 8 on the left, grid 1 on the right).

## Timber structure
- 43 column lines were modelled as 151 stacked 12 ft pieces, with a joint line at every floor. Each line is now one continuous column. Gaps or overlaps between pieces: 0 / 0.
- 222 beams. Two were off by 1 ft and are snapped to the column faces:
  - F4 beam on grid 7/D: ends 925.00-954.00 -> 926.00-955.00
  - F2 beam on grid 8/D: ends 31.05-51.05 -> 31.05-49.05
- The grid D beams ran straight through both stair cores and elevator shafts (152.95 cu ft inside columns and cores). Beams now stop at the core walls.
- Beam-to-beam overlaps (3) are merged. Every beam now frames into a column face.
- New: concrete pier (1'-9" sq, 3'-6" deep) and spread footing (4'-6" sq x 1'-6") under each of the 43 ground columns, on layer 14 FOUNDATIONS.

## Units (34 units)
- 2869 overlaps inside units (333.61 cu ft) and 2073 flush seams between same-material pieces. These made the stray lines on walls and the flicker between colours. Each unit is now one clean solid per material, with no seams.
- Every unit floor sits at platform top (+8 in above each level): 34 units at 0.667 ft above level.
- Unit to unit overlaps: 38 (4.52 cu ft), resolved.
- Beams cutting into units: 109 small overlaps (6.82 cu ft), resolved.
- **Design check: a column passes through these units' walls.** The model now notches the unit round the column. You may want to shift these units in the plans:
  - F4: SR-1 (2/B, 2/C), 4B-7 (8/C), 4B-2 (1/C), 4B-4 (4/C, 5/C), P-2 (2/F), P-1 (1/E), 4B-6 (8/D), 4B-1 (1/D)
  - F3: P-6 (8/A), P-5 (8/F), ADA-2 (1/F), ADA-1 (1/A)

## Platforms + floors
- 6 deck pieces are rebuilt as one 8 in slab per floor from their plan outlines. Tops: 12.667, 24.667, 36.667, 48.667 ft, sitting on the beams.
- Each slab is notched round columns and cores, and stops at unit and room walls. Trimmed per floor: F2 3.4 cu ft, F3 6.1 cu ft, F4 6.2 cu ft, F5 3.1 cu ft.

## Roofs
- 413 overlaps inside unit roof build-ups (63.04 cu ft). These included double roof slabs and fascias running through the slab. Merged per material.
- Library roof vs unit at F3 grid 8/F: 52.61 cu ft total roof/unit overlap, resolved (unit wins).
- PV racks are merged into one frame per unit and sit on the cleaned roofs.

## F1-F2 rooms + cores
- Rooms: 521 internal overlaps, 9 room-to-room overlaps (339.62 cu ft, e.g. CLT boxes at F2 1/A), 1 duplicate piece.
- Structure running through room boxes: beams 189, columns 134. Rooms are now notched.
- Elevators were solid boxes. They are now hollow shafts with a 5 ft pit, a landing door at every platform level (sills at 0, 12'-8", 24'-8", 36'-8", 48'-8") and a roof slab flush with the stair cores.

## After cleaning
Overlap volume left between columns, beams, cores, units and rooms: 0 cu ft (381 clean solids).
Unchanged: masonry, furniture, cafe planting and trees.
