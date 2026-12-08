# Physical 1/8" mass timber model (wood sticks + 3D-printed joints)

A physical 1/8" = 1'-0" model of the hostel's mass timber frame. The frame is built from 1/8" (3.175 mm) square wood sticks, joined by 3D-printed joints, with the 3D-printed unit models (see `05_units/unit_print_models_v11`) sitting on the beams.

Built from `models/Hostel_Whole_Building_v9.3dm` (layer 02 STRUCTURE). The floor levels are raised from 12 ft to **14 ft** so the 12 ft units fit between the beams with the joints in place.

## Joints to print (151 needed, plus 2 spares of each type = 161)

| Cindi's piece | Where it goes | Needed | In print file |
|---|---|---|---|
| 3-way corner | top corners (JNT-02) | 15 | 17 |
| 4-way T | top T (JNT-03) + mid corners, printed on its side (JNT-04) | 43 | 45 |
| 4-way flat cross (new) | mid straight runs (JNT-05) | 8 | 10 |
| 5-way cross | top cross (JNT-06) + mid T, on its side (JNT-07) | 58 | 60 |
| 6-way | mid crossings (JNT-08) | 27 | 29 |

Joint sizes: core and arms 5.475 mm square, sockets 3.47 mm square (0.15 mm play on each side of a 1/8" stick), socket floor 2.7375 mm from the joint centre. The columns stand straight on the base, so there are no joints at the bottom of the columns. The 6-way needs supports when printed.

## Wood sticks to cut (373 total)

Length = centre-to-centre distance minus 2.7375 mm at each socket end, so each stick bottoms out in its sockets.

| ID | Stick | Length | Qty |
|---|---|---|---|
| W-01 | Ground floor column | 40.12 mm (1.580") | 43 |
| W-02 | Upper column (F2 to F4) | 38.97 mm (1.534") | 108 |
| W-03 | Beam, 30 ft bay | 89.78 mm (3.535") | 45 |
| W-04 | Beam, 21 ft bay | 61.20 mm (2.409") | 39 |
| W-05 | Beam, 20 ft bay | 58.02 mm (2.284") | 63 |
| W-06 | Beam, 19 ft bay | 54.85 mm (2.159") | 75 |

Per-floor breakdown: `cut_list/Stick_Cut_List_1-8in_v2.csv`.

## Folders

| Folder | Contents |
|---|---|
| `rhino_files/` | `Frame_Joints_Units_1-8in_v2.3dm`: whole frame in mm (layers STICKS / JOINTS / UNITS / LABELS); the 13 units that need **mirrored** prints are named "MIRRORED". `Joints_Print_Layout_1-8in_v2.3dm`: all 161 joints lined up ready to print, one layer per type |
| `print_pieces/` | New 4-way flat cross (.3dm + .stl); footing scaled from 1/16" to 1/8" (exact, and a version with a 3.47 mm stick socket) |
| `cut_list/` | Stick cut list CSV, cut sheet (PDF + PNG), stick plans per level |
| `sheets/` | Joint counts by piece, joints in the frame, frame axons, unit fit section, unit orientation check |
| `joint_counts/` | First joint count by node type JNT-01 to JNT-08 (plan, axons, counts.json) |
| `3d_viewer/` | Interactive 3D page (open `index.html` in a browser): frame, colour-coded joints, footings, units on/off, level filters |
| `scripts/` | Python used for counts, stick lengths, joint placement and the flat cross |

## Units mirrored for printing

4B-3, 4B-5, 4B-6, 4B-7, 6B-2, 8B-2, 8B-3, P-1, P-2, P-4, P-6, P-7, P-12.
