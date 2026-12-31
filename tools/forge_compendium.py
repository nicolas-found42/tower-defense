#!/usr/bin/env python3
"""Emits a FigCraft script that lays out all 34 tower medallions into a single
print-ready Armament Compendium poster, then drives FigCraft's headless runner.

Inputs: docs/balance.csv (from tools/balance_report.py) and assets/tower_*.png
(VectorCraft medallions). Outputs:
  docs/armament-compendium.figscript.json
  docs/armament-compendium.figcraft
  docs/armament-compendium.png
  docs/armament-compendium.pdf
"""
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
INKS = ["#2b6a94", "#b35c3a", "#a6345a", "#3d6f78", "#7d4f9e", "#8c2c8a"]

W, H = 1800, 2280
MARGIN_X = 70
GAP_X, GAP_Y = 20, 18
COLS, ROWS = 6, 6
CARD_W, CARD_H = 260, 300
GRID_TOP = 244


def rect(x, y, w, h, name, fill, radius=0, stroke=None, stroke_w=0):
    props = {"fill": fill}
    if radius:
        props["cornerRadius"] = radius
    if stroke:
        props["stroke"] = stroke
        props["strokeWeight"] = stroke_w
    return {"command": "shape.rectangle", "params": {"x": x, "y": y, "width": w, "height": h, "name": name, "parent": 2, "props": props}}


def text(x, y, w, content, name, size, family, color, weight=400, align="left"):
    return {
        "command": "text.create",
        "params": {
            "text": content,
            "x": x,
            "y": y,
            "width": w,
            "name": name,
            "parent": 2,
            "props": {
                "fontSize": size,
                "fontFamily": family,
                "fontWeight": weight,
                "fill": color,
                "textAlign": align,
            },
        },
    }


def image(path, x, y, w, h, name):
    return {"command": "image.place", "params": {"path": os.path.relpath(path, ROOT), "x": x, "y": y, "width": w, "height": h, "name": name, "parent": 2}}


def build_script(rows):
    s = []
    s.append({"command": "frame.create", "params": {"x": 0, "y": 0, "width": W, "height": H, "name": "Armament Compendium", "props": {"fill": "#17130f"}}})
    # Header band and title block.
    s.append(rect(0, 0, W, 198, "Masthead", "#1b1612"))
    s.append(rect(0, 196, W, 3, "Masthead rule", "#7c6138"))
    s.append(image(os.path.join(ROOT, "assets/emblem_crest.png"), 70, 42, 112, 112, "Bastion crest"))
    s.append(text(206, 38, 760, "SHAPE BASTION", "Title", 62, "Georgia", "#f2ead8", 700))
    s.append(text(210, 120, 900, "ARMAMENT COMPENDIUM · 34 TOWERS · SIX FOLIO PAGES", "Subtitle", 20, "Menlo", "#c8a462", 700))
    s.append(text(1120, 58, 610, "WORKSHOP  /  FORGE V", "Header right 1", 21, "Menlo", "#e8c068", 700, "right"))
    s.append(text(1120, 94, 610, "ONE SIGNATURE PER KIND", "Header right 2", 18, "Menlo", "#b8a88e", 400, "right"))
    s.append(text(1120, 126, 610, "MAJOR V  +  MINOR II", "Header right 3", 16, "Menlo", "#b8a88e", 400, "right"))

    for i, r in enumerate(rows):
        col = i % COLS
        row = i // COLS
        x = MARGIN_X + col * (CARD_W + GAP_X)
        y = GRID_TOP + row * (CARD_H + GAP_Y)
        page = int(r["page"])
        accent = INKS[page - 1]
        idx = int(r["index"])
        s.append(rect(x, y, CARD_W, CARD_H, f"Card {idx:02d} {r['name']}", "#f2ead8", 10, "#9b783c", 2))
        s.append(rect(x + 10, y + 10, 44, 5, f"Accent {idx:02d}", accent, 2))
        s.append(text(x + 12, y + 18, 60, f"P{page} · {int(r['slot']):02d}", f"Page {idx:02d}", 12, "Menlo", "#705f49", 700))
        s.append(text(x + 176, y + 14, 72, f"{int(float(r['cost']))}g", f"Cost {idx:02d}", 16, "Menlo", "#7d4c0e", 700, "right"))
        med = os.path.join(ROOT, "assets", f"tower_{r['asset']}.png")
        s.append(image(med, x + (CARD_W - 122) / 2, y + 38, 122, 122, f"Medallion {r['key']}"))
        s.append(text(x + 12, y + 168, CARD_W - 24, r["name"], f"Name {idx:02d}", 19, "Georgia", "#1f1914", 700, "center"))
        s.append(rect(x + 76, y + 200, CARD_W - 152, 2, f"Rule {idx:02d}", accent))
        s.append(text(x + 10, y + 210, CARD_W - 20, r["desc"], f"Desc {idx:02d}", 11, "Menlo", "#5a4b39", 700, "center"))
        s.append(text(x + 10, y + 240, CARD_W - 20, f"RNG {int(float(r['range']))} · {r['attack'].upper()}", f"Meta {idx:02d}", 11, "Menlo", "#7a6a56", 400, "center"))
        s.append(text(x + 10, y + 264, CARD_W - 20, r["forge_v"], f"Role {idx:02d}", 11, "Menlo", "#2c5a50", 700, "center"))

    # Footer rule and colophon.
    s.append(rect(MARGIN_X, 2176, W - 2 * MARGIN_X, 2, "Footer rule", "#7c6138"))
    s.append(text(MARGIN_X, 2200, 900, "SHAPE BASTION · CARTOGRAPHER'S WAR-TABLE · PLATE IV", "Footer left", 16, "Menlo", "#c8a462", 700))
    s.append(text(900, 2200, W - MARGIN_X - 900, "MEDALLIONS: VECTORCRAFT · GRADING: PHOTOCRAFT · LAYOUT: FIGCRAFT", "Footer right", 15, "Menlo", "#9a886c", 400, "right"))
    return s


def main():
    os.chdir(ROOT)
    csv_path = os.path.join(DOCS, "balance.csv")
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["index"]))
    script = build_script(rows)
    script_path = os.path.join(DOCS, "armament-compendium.figscript.json")
    with open(script_path, "w", encoding="utf-8") as f:
        json.dump(script, f, indent=2)
        f.write("\n")
    doc_path = os.path.join(DOCS, "armament-compendium.figcraft")
    png_path = os.path.join(DOCS, "armament-compendium.png")
    pdf_path = os.path.join(DOCS, "armament-compendium.pdf")
    subprocess.run(["figcraft-cli", "run", script_path, "--out", doc_path], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["figcraft-cli", "render", doc_path, "--out", png_path], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["figcraft-cli", "export", doc_path, "--out", pdf_path, "--format", "pdf"], check=True, stdout=subprocess.DEVNULL)
    print(f"wrote {script_path}\nwrote {doc_path}\nwrote {png_path}\nwrote {pdf_path}")


if __name__ == "__main__":
    main()
