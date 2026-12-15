# Floor 5 RCP v1 (15 Dec 2026)
Built on the v78 floor-plan pipeline (repo 04_floor_plans/final_plans_v78/scripts), same sheet, scale and grid as the F5 plans.
- rcp_base.py = floor_plan_v78.py with: core boxes + columns rebuilt in code (ctx_f5.json is not in the repo), v90 bridge grid 3-6 added,
  furniture / door leaves / stair treads removed, door openings drawn as heads only, deck 50% lighter (open to sky).
- rcp_style.py = style_v78.py with title "Floor 5 Reflected Ceiling Plan", no beams/columns below, no v78 scale/north.
- rcp_layer.py = the overhead layer: CLT soffit ceilings (grain + panel joints <= 8 ft), bath ceilings, SR skylight strip,
  lights from the model (scene_f4_f5.json lamps at 9'-0" units / 10'-6" shower rooms) + bunk sconces, sprinklers (<= 12 ft),
  smoke/CO per sleeping room, exhaust fan per bath/WC/stall, stair-core concrete soffit, LED handrail glow, Tree A/B/C canopies (+56-73 ft) dashed.
- Run: cd scripts_v1; RCP_LAYER=$PWD/rcp_layer.py PLAN_DIR=<repo>/04_floor_plans/final_plans_v78/scripts DPI=200 python3 rcp_base.py F5 rcp_style.py OUT/
  then finish_v1.py RAW stair_cores/Floor_5_Plan_v93.png tmp.png (midterm scale + north) and f5_8bed_wall.py tmp.png Floor_5_RCP_v1.png.
