#!/usr/bin/env bash
# End-to-end check of the pipeline on a small generated hall (no cutouts, so step 4 is skipped).
# usage: bash run_example.sh [palette.json]   (run from a folder that has node_modules/three, or set THREE_DIR)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; GUIDE="$HERE/../.."; S="$GUIDE/scripts"
THREE_DIR="${THREE_DIR:-$PWD/node_modules/three}"
OUT="${OUT:-$PWD/test_out}"; mkdir -p "$OUT/scene"
python3 -I "$HERE/make_test_scene.py" "$OUT/scene/model.glb"
if [ $# -ge 1 ]; then   # swap in another palette, keep the test camera
  python3 -I - "$1" "$HERE/style.json" "$OUT/scene/style.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1])); p["camera"] = json.load(open(sys.argv[2]))["camera"]; json.dump(p, open(sys.argv[3], "w"), indent=1)
PY
else cp "$HERE/style.json" "$OUT/scene/style.json"; fi
python3 -I "$S/check_palette.py" "$OUT/scene/style.json" | tail -1
node "$S/plate/shoot_plate.js" "$OUT/scene" "$OUT/hall" "$THREE_DIR"
python3 -I "$S/grade_plate.py" "$OUT/hall_color.png" "$OUT/hall_mask.png" "$OUT/scene/style.json" "$OUT/hall_graded.png"
python3 -I "$S/enchant.py" "$OUT/hall_graded.png" "$OUT/hall_final.png" --style "$OUT/scene/style.json" --fade top-left --window-side right
python3 -I "$S/title.py" "$OUT/hall_final.png" "$OUT/hall_sheet.png" --kicker "Secondary program  ·  F1" --title "The Test Hall" --subtitle "a pipeline check, before any cutouts go in"
echo "done: compare $OUT/hall_sheet.png with $HERE/test_out_3_atmosphere_and_title_no_cutouts.jpg"
