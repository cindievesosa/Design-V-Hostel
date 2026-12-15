# Floor 5 RCP v1-v2 (15 Dec 2026)
Built on the v78 floor-plan pipeline (repo 04_floor_plans/final_plans_v78/scripts), same sheet, scale and grid as the F5 plans.
- rcp_base.py = floor_plan_v78.py with: core boxes + columns rebuilt in code (ctx_f5.json is not in the repo), v90 bridge grid 3-6 added,
  furniture / door leaves / stair treads removed, door openings drawn as heads only, deck 50% lighter (open to sky).
- rcp_style.py = style_v78.py with title "Floor 5 Reflected Ceiling Plan", no beams/columns below, no v78 scale/north.
- rcp_layer.py = the overhead layer: CLT soffit ceilings (grain + panel joints <= 8 ft), bath ceilings, SR skylight strip,
  lights from the model (scene_f4_f5.json lamps at 9'-0" units / 10'-6" shower rooms) + bunk sconces, sprinklers (<= 12 ft),
  smoke/CO per sleeping room, exhaust fan per bath/WC/stall, stair-core concrete soffit, LED handrail glow, Tree A/B/C canopies (+56-73 ft) dashed.
- Run: cd scripts_v1; RCP_LAYER=$PWD/rcp_layer.py PLAN_DIR=<repo>/04_floor_plans/final_plans_v78/scripts DPI=200 python3 rcp_base.py F5 rcp_style.py OUT/
  then finish_v1.py RAW stair_cores/Floor_5_Plan_v93.png tmp.png (midterm scale + north) and f5_8bed_wall.py tmp.png Floor_5_RCP_v1.png.

## v2 (her reference RCP, rcp/reference/RCP_Graphic_Reference_from_user.png)
Graphics match her reference: lettered circles (R = recessed light), linear LED rectangles, $ switches at each room's door,
dashed switching arcs through each room's lights + fans, exit lights at the stair doors, LED handrail as a row of small circles,
legend bottom right (Montserrat). Glow halos removed; sprinklers + smoke detectors left out (the reference shows lighting only).
rcp_base.py now writes Floor_5_RCP_raw_v2.png.

## v3 (Erickson, 15 Dec 00:28): trees removed (no canopies, no trunk circles), furniture from the F5 plan put back.
rcp_base.py now writes Floor_5_RCP_raw_v3.png.

## v4 (Erickson, 15 Dec 00:31: "the original floor plan, no legend, just RCP")
Base = stair_cores/Floor_5_Plan_v98.png unchanged (shadow backdrop, tree rings, furniture, doors). rcp_base.py renders a transparent
overlay (Floor_5_RCP_overlay_v4.png) with ONLY the RCP fixtures: R lights, linear LEDs, sconces, $ switches, switching arcs, exhaust fans,
exit lights, LED handrail circles. No legend, no ceiling fills, no trees. overlay_v4.py composites it onto v98 and swaps the title
for "Floor 5 Reflected Ceiling Plan" (title_v4.png = Montserrat Medium 48 pt at the plan title position).

## v5 (Erickson 00:33: "the only symbol I want is the R")
Same as v4 but only R lights: switches, switching, fans, exits, sconces, handrail LEDs off; shower-room linear LEDs drawn as R at their centres. Overlay = Floor_5_RCP_overlay_v5.png.

## v6 (Erickson 00:34: "move some of them to be in the center of the room")
v5 + each room keeps its model light count, re-placed on the room centre (1 light = centre, n = evenly spaced on the long axis). Overlay = Floor_5_RCP_overlay_v6.png.

## v7 (Erickson 00:36): 8-bed corner units: bath + room R lights aligned on the unit centre line.
