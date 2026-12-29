#!/bin/sh
# Shape Bastion asset pipeline — deterministic procedural bases (numpy) +
# Storytold Craft suite finishing (VectorCraft rasterizes the SVG icon sources,
# PhotoCraft grades the baked plates). No AI image generation anywhere.
#
# Usage: tools/forge_assets.sh [out_dir]    (default: assets/)
set -e
cd "$(dirname "$0")/.."
OUT="${1:-assets}"
mkdir -p "$OUT"
SVG_DIR="$(mktemp -d /tmp/sb-svg.XXXXXX)"

echo "== 1/4 numpy procedural bases (desk, board plate, folio, plaque) =="
python3 tools/forge_assets.py "$OUT"

echo "== 2/4 SVG icon sources =="
python3 tools/forge_vector.py "$SVG_DIR"

echo "== 3/4 VectorCraft rasterization =="
vectorcraft-cli convert "$SVG_DIR/emblem_crest.svg" "$OUT/emblem_crest.png" --width 256 >/dev/null
for t in dart cannon frost sniper; do
  vectorcraft-cli convert "$SVG_DIR/tower_$t.svg" "$OUT/tower_$t.png" --width 192 >/dev/null
done
for e in circle square triangle pentagon boss; do
  vectorcraft-cli convert "$SVG_DIR/enemy_$e.svg" "$OUT/enemy_$e.png" --width 96 >/dev/null
done
echo "   crest + 4 medallions + 5 tokens rasterized"

echo "== 4/4 PhotoCraft grading passes =="
photocraft-cli run "$OUT/desk_bg.jpg" --in-place \
  --cmd image.adjustments.levels --params '{"inBlack":8,"inWhite":248,"gamma":1.03}' \
  --cmd image.adjustments.colorBalance --params '{"midtones":[3,1,-4],"shadows":[2,0,-3],"preserveLuminosity":true}' \
  --out "$OUT/desk_bg.jpg" >/dev/null
photocraft-cli run "$OUT/board_plate.jpg" --in-place \
  --cmd image.adjustments.levels --params '{"inBlack":4,"inWhite":252,"gamma":1.0}' \
  --cmd image.adjustments.colorBalance --params '{"highlights":[2,1,-3],"preserveLuminosity":true}' \
  --out "$OUT/board_plate.jpg" >/dev/null
photocraft-cli run "$OUT/folio_bg.jpg" --in-place \
  --cmd image.adjustments.levels --params '{"gamma":1.02}' \
  --cmd image.adjustments.colorBalance --params '{"midtones":[2,1,-3],"preserveLuminosity":true}' \
  --out "$OUT/folio_bg.jpg" >/dev/null
photocraft-cli run "$OUT/plaque_frame.jpg" --in-place \
  --cmd image.adjustments.levels --params '{"inBlack":6,"inWhite":250,"gamma":1.05}' \
  --cmd image.adjustments.colorBalance --params '{"highlights":[3,2,-5],"preserveLuminosity":true}' \
  --out "$OUT/plaque_frame.jpg" >/dev/null
echo "   PhotoCraft levels + color balance applied"

rm -rf "$SVG_DIR"
echo "asset forge complete -> $OUT"
