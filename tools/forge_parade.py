#!/usr/bin/env python3
"""Builds an AniCraft armament parade reel: 34 medallions on a cartographic
war-table card, 4 frames each (10 fps, 13.6s), exported as animated GIF.

Outputs:
  docs/evidence/armament-parade.anicraft
  docs/evidence/armament-parade.gif
"""
import csv
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "docs", "evidence")
os.makedirs(EVIDENCE, exist_ok=True)


def main():
    with open(os.path.join(ROOT, "docs", "balance.csv"), newline="", encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["index"]))
    os.chdir(ROOT)
    hold = 4
    total = len(rows) * hold
    steps = []

    def add(cmd, **params):
        steps.append({"cmd": cmd, "params": params})

    add("doc.set_stage", width=960, height=540, fps=10, background="#17130f")
    add("layer.rename", name="Backdrop", layer=1)
    add("layer.new", name="Medallions")
    add("layer.new", name="Captions")
    # Layer IDs are deterministic because all three layers exist before any element is drawn.
    add("layer.select", layer=1)
    add("timeline.goto", frame=0)
    add("draw.rect", x=0, y=0, w=960, h=540, fill="#17130f")
    add("draw.rect", x=0, y=64, w=960, h=2, fill="#7c6138")
    add("draw.rect", x=0, y=486, w=960, h=2, fill="#7c6138")
    add("draw.rect", x=360, y=392, w=240, h=2, fill="#9b783c")
    add("text.create", text="SHAPE BASTION · FORGE V MASTERWORKS", x=120, y=26, width=720, font="Menlo", size=18, bold=True, color="#c8a462", align="center")
    add("text.create", text="VECTORCRAFT MEDALLIONS · ANICRAFT REEL · NO AI IMAGE GENERATION", x=100, y=504, width=760, font="Menlo", size=12, color="#9a886c", align="center")
    add("timeline.insert_frame", layer=1, frame=0, count=total - 1)

    for i, r in enumerate(rows):
        start = i * hold
        if i > 0:
            add("timeline.insert_blank_keyframe", layer=2, frame=start)
            add("timeline.insert_blank_keyframe", layer=3, frame=start)
        add("timeline.goto", frame=start)
        add("layer.select", layer=2)
        add("file.import", path=os.path.join(ROOT, "assets", f"tower_{r['asset']}.png"), layer="active", cx=480, cy=226)
        add("timeline.insert_frame", layer=2, frame=start, count=hold - 1)
        add("layer.select", layer=3)
        add("text.create", text=f"{int(r['index']) + 1:02d}/34 · {r['name']} · {int(float(r['cost']))}g", x=120, y=402, width=720, font="Georgia", size=30, bold=True, color="#f2ead8", align="center")
        add("text.create", text=f"PAGE {r['page']} · SLOT {int(r['slot']):02d} · {r['forge_v']}", x=100, y=448, width=760, font="Menlo", size=14, color="#b8a88e", align="center")
        add("timeline.insert_frame", layer=3, frame=start, count=hold - 1)

    # Keep media references portable across checkouts.
    for step in steps:
        if step["cmd"] == "file.import":
            step["params"]["path"] = os.path.relpath(step["params"]["path"], ROOT)
    script_path = os.path.join(EVIDENCE, "armament-parade.script.json")
    with open(script_path, "w", encoding="utf-8") as f:
        json.dump(steps, f, indent=2)
        f.write("\n")

    doc_path = os.path.join(EVIDENCE, "armament-parade.anicraft")
    gif_path = os.path.join(EVIDENCE, "armament-parade.gif")
    if os.path.exists(doc_path):
        os.unlink(doc_path)
    with tempfile.TemporaryDirectory() as td:
        base = os.path.join(td, "base.anicraft")
        subprocess.run(["anicraft-cli", "new", "--out", base, "--width", "960", "--height", "540", "--fps", "10"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["anicraft-cli", "run", base, script_path, "--save", doc_path], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["anicraft-cli", "gif", doc_path, "--out", gif_path, "--from", "1", "--to", str(total), "--scale", "0.5", "--overwrite", "yes"], check=True, stdout=subprocess.DEVNULL)
    print(f"wrote {script_path}\nwrote {doc_path}\nwrote {gif_path} ({total} frames)")


if __name__ == "__main__":
    main()
