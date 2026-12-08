# Design V: Hostel in the Smallpox Hospital Ruin, Roosevelt Island

**Student:** Cindi Sosa  
**Course:** ARCH 3512, Design V  
**Professor:** Miguel Maldonado  
**Last organized:** 8 Dec 2026

A hostel built inside and above the ruin of the Smallpox Hospital at the south tip of Roosevelt Island, next to Four Freedoms Park. The ruin's masonry walls stay; a mass-timber frame rises through them, and the sleeping units sit at different heights on that frame like fruit on a tree, linked by CLT bridges that weave around the existing trees.

> **Concept: the building as a tree**
> - **Bark:** the ruin's masonry walls
> - **Inner wood / trunk:** the mass-timber columns and beams
> - **Branches:** the substructure of 5 ft CLT bridges
> - **Fruit:** the units, spread across all floors at varied heights (zigzag, some stacked, double and triple height voids so the spaces feel calm and "under the trees")

## What's in this repo

| Folder | Contents |
|---|---|
| [`01_project/`](01_project) | Midterm presentation and assignment PDFs, program matrix, bubble diagrams, unit size study |
| [`02_site/`](02_site) | Site renders, site plans, existing trees plan |
| [`03_massing_and_structure/`](03_massing_and_structure) | Massing diagram, exploded axons, sections A and B, tree-units study |
| [`04_floor_plans/`](04_floor_plans) | **Final F1 to F5 plans (`final_plans_v78/`, latest; v70 kept)**, F1 to F5 base plans, the finished 4th floor, the settled top floor, midterm F1 to F3 plans |
| [`05_units/`](05_units) | Every unit type: 8-bed, 6-bed, 4-bed, private, ADA private, shower rooms (plans, renders, Rhino files) |
| [`06_facades_and_materials/`](06_facades_and_materials) | Corrugated tinted polycarbonate skin, unit colour palette, window boxes, roofs |
| [`07_substructure_bridges/`](07_substructure_bridges) | Bridge plans for F2 to F5 and stacked axons |
| [`08_F1_lobby/`](08_F1_lobby) | Lobby renders, telescoping glass wall, glass detail model |
| [`09_physical_site_model/`](09_physical_site_model) | 1/16" laser cut + 3D printed site model of Roosevelt Island |
| [`10_precedents/`](10_precedents) | Scaffold building precedents and whole-building image precedents |
| [`11_render_style_guide/`](11_render_style_guide) | The pastel collage "Indoor Garden" render style, with scripts |
| [`12_final_presentation/`](12_final_presentation) | **Final review deck v47 (11x17 .pptx + PDF)**, presentation renders, colour palette |
| [`13_perspective_sections/`](13_perspective_sections) | Perspective long section A and short section B, cut key, cut editor, scripts |
| [`14_furniture/`](14_furniture) | Furniture taxonomy (every piece counted and coded) and the furniture layout editor |
| [`15_physical_timber_model/`](15_physical_timber_model) | **1/8" physical timber frame model:** joints to 3D print (print-ready Rhino file), wood stick cut list, frame + units Rhino file, 3D viewer |
| [`models/`](models) | Site model v12, whole-building model v9, and an index of every Rhino file |
| [`docs/`](docs) | Project notes: program, floors, units, materials, decisions |

## Most current 3D models

The newest site model is in [`models/`](models), stored with Git LFS because it is over GitHub's 100 MB limit. The other big models are kept in the Claude project files. See [`models/README.md`](models/README.md) for the full list.

| File | Where | What it is |
|---|---|---|
| `models/Hostel_Whole_Building_v9.3dm` (69 MB) | In the repo | **Newest whole-building model.** Every plan update: bridges with tree-trunk holes, unit windows, F1/F2 rooms, cafe (no site) |
| `Design V Site Model_pines_2.1_v12.3dm` (318 MB) | `models/` (LFS) | Newest combined site model. Site + ruin + hostel massing 2.1 + umbrella pines + hand-sketched bridges F2 to F5 |
| `Massing_Rhino_2.1.3dm` (78 MB) | Project files only | Latest hostel massing on its own |
| `axon low file.3dm` (114 MB) | Project files only | Source of the exploded axon drawing |
| `Design V Site Model.3dm` (118 MB) | Project files only | Clean base site model (no hostel) |
| Unit and detail files (under 3 MB each) | In the unit folders | 8-bed dorm, 8-bed shared bath, ADA room, shower rooms, lobby glass detail, physical site model |

Ignore layers that are turned off in the Rhino files; they hold older versions.

## Program (from the midterm program matrix)

| Space | Count | Each | Total |
|---|---|---|---|
| 4-bed dorm | 8 | 211 SF | 1,688 SF |
| 6-bed dorm | 4 | 269 SF | 1,077 SF |
| 8-bed dorm | 4 | 288 SF | 1,152 SF |
| Private room (incl. 2 ADA) | 14 | 203 SF | 2,848 SF |
| Shower rooms | 4 | 224 SF | (program 469 SF) |
| Public bathroom | 2 | 80 SF | 160 SF |

Full notes: [`docs/program.md`](docs/program.md).

## Design status (30 Nov 2026)

| Part | Status |
|---|---|
| Top floor F5 (8-beds, privates, 6-beds, showers) | **Settled** (top-floor sheet v37) |
| 4th floor F4 (15 units) | **Done** (sheet and plan v14) |
| 8-bed dorm | Settled at v25/v26, plan v27 |
| 6-bed dorm | Approved v17 |
| 4-bed dorm | Bunk room v7 approved, queen room "A" approved |
| Private rooms | Settled v33 (single), v35 (twin) |
| ADA private room | v8, interior D2 Oak + Blue |
| Shower rooms | Option A v7, interior "D Glow", Rhino v2 |
| Bridges | Hand-sketched F2 to F5 modeled in site model v12 |
| F1 lobby | Telescoping glass v10; window restyle options v1 open |
| Whole-building atrium direction | Dropped (rejected 25 Nov) |

The newest unit designs (8-bed v25, privates v37, 6-bed v17, F4 units) exist as drawings and renders; they have not been modeled into the Rhino site file yet. Design changes are reviewed as images first, and the Rhino file is made once a design is settled.

More detail: [`docs/`](docs).
