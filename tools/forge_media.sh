#!/bin/sh
# Shape Bastion media & documentation forge — Storytold Craft suite pipeline.
# No AI image generation anywhere.
#
# Usage: tools/forge_media.sh
# Prerequisites: Blood 0.0.26 on PATH, python3, and Storytold CLIs:
#   vectorcraft-cli photocraft-cli cadcraft-cli materialcraft-cli gridcraft-cli
#   figcraft-cli pdfcraft-cli lightcraft-cli anicraft-cli soundcraft-cli filmcraft-cli
#   texturecraft-cli stencilcraft-cli effectcraft-cli loopcraft-cli
#   designcraft-cli wordcraft-cli deckcraft-cli
set -e
cd "$(dirname "$0")/.."
if ! command -v blood >/dev/null 2>&1 && [ -x "$HOME/.blood/bin/blood" ]; then
  PATH="$HOME/.blood/bin:$PATH"
  export PATH
fi
mkdir -p docs/evidence docs/blueprints docs/materials

echo "== 1/9 balance ledger (model.blood source of truth) =="
python3 tools/balance_report.py >/dev/null

echo "== 2/9 GridCraft balance workbook =="
python3 tools/forge_workbook.py

echo "== 3/9 CADCraft survey blueprint =="
python3 tools/forge_blueprint.py >/dev/null

echo "== 4/9 MaterialCraft brass-enamel PBR package =="
python3 tools/forge_material.py >/dev/null
python3 tools/forge_insignia.py
python3 tools/forge_atlas.py

echo "== 5/9 FigCraft armament compendium poster =="
python3 tools/forge_compendium.py >/dev/null

echo "== 6/9 PDFCraft validation + thumbnail =="
pdfcraft-cli check docs/armament-compendium.pdf >/dev/null
pdfcraft-cli check docs/blueprints/shape-bastion-survey.pdf >/dev/null
pdfcraft-cli render docs/armament-compendium.pdf --page 1 --dpi 36 --out docs/armament-compendium-thumb.png >/dev/null

echo "== 7/9 AniCraft armament parade reel =="
python3 tools/forge_parade.py >/dev/null

echo "== 8/9 SoundCraft armament march =="
python3 tools/forge_audio.py >/dev/null

echo "== 9/9 Blood capture + LightCraft grading + FilmCraft mux =="
python3 tools/forge_evidence.py

echo "media forge complete"
