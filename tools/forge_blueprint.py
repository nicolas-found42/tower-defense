#!/usr/bin/env python3
"""Generates a CADCraft survey blueprint of the Shape Bastion board:
16x10 grid A-P / 01-10, carved S-curve track, spawn/nexus sockets, sample
range-finder circles, legend and sheet notes.

Outputs (via Storytold CADCraft):
  docs/blueprints/shape-bastion-survey.dxf
  docs/blueprints/shape-bastion-survey.svg
  docs/blueprints/shape-bastion-survey.png
  docs/blueprints/shape-bastion-survey.pdf
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "blueprints")
os.makedirs(OUT, exist_ok=True)

COLS, ROWS = 16, 10
TILE = 52
W, H = 832, 520
WAYPOINTS_GAME = [(0, 1), (4, 1), (4, 7), (8, 7), (8, 2), (12, 2), (12, 8), (15, 8)]


def waypoint_cad(c, r):
    return [(c + 0.5) * TILE, H - (r + 0.5) * TILE]


def main():
    cmds = []

    def cmd(cid, params):
        cmds.append((cid, params))

    cmd("layer.new", {"name": "FRAME", "color": 8})
    cmd("layer.new", {"name": "GRID", "color": 9})
    cmd("layer.new", {"name": "TRACK", "color": 1})
    cmd("layer.new", {"name": "RANGE", "color": 3})
    cmd("layer.new", {"name": "TEXT", "color": 7})

    cmd("layer.current", {"name": "FRAME"})
    cmd("rectang", {"p1": [0, 0], "p2": [W, H]})
    cmd("rectang", {"p1": [-14, -70], "p2": [W + 14, 640]})

    cmd("layer.current", {"name": "GRID"})
    for c in range(1, COLS):
        cmd("line", {"points": [[c * TILE, 0], [c * TILE, H]]})
    for r in range(1, ROWS):
        cmd("line", {"points": [[0, r * TILE], [W, r * TILE]]})

    cmd("layer.current", {"name": "TRACK"})
    pts = [waypoint_cad(c, r) for c, r in WAYPOINTS_GAME]
    cmd("pline", {"vertices": pts, "width": 12})
    spawn = pts[0]
    nexus = pts[-1]
    cmd("circle", {"center": spawn, "radius": 18})
    cmd("circle", {"center": nexus, "radius": 18})
    cmd("circle", {"center": spawn, "radius": 27})
    cmd("circle", {"center": nexus, "radius": 27})

    # Range-finder sample rings: Dart (145) and Sniper (265).
    cmd("layer.current", {"name": "RANGE"})
    dart = [(5 + 0.5) * TILE, H - (2 + 0.5) * TILE]
    sniper = [(9 + 0.5) * TILE, H - (4 + 0.5) * TILE]
    cmd("circle", {"center": dart, "radius": 145})
    cmd("circle", {"center": sniper, "radius": 265})
    cmd("line", {"points": [[dart[0] - 12, dart[1]], [dart[0] + 12, dart[1]]]})
    cmd("line", {"points": [[dart[0], dart[1] - 12], [dart[0], dart[1] + 12]]})
    cmd("line", {"points": [[sniper[0] - 12, sniper[1]], [sniper[0] + 12, sniper[1]]]})
    cmd("line", {"points": [[sniper[0], sniper[1] - 12], [sniper[0], sniper[1] + 12]]})

    cmd("layer.current", {"name": "TEXT"})
    letters = "ABCDEFGHIJKLMNOP"
    for c in range(COLS):
        x = (c + 0.5) * TILE
        cmd("text", {"at": [x - 4, H + 10], "text": letters[c], "height": 11})
    for r in range(ROWS):
        y = H - (r + 0.5) * TILE
        cmd("text", {"at": [-30, y - 4], "text": f"{r + 1:02d}", "height": 10})

    cmd("text", {"at": [-14, 604], "text": "SHAPE BASTION - SECTOR IV SURVEY", "height": 22})
    cmd("text", {"at": [-14, 580], "text": "CARTOGRAPHER'S WAR-TABLE / 16x10 GRID (A-P, 01-10) / TILE 52 PT", "height": 10})
    cmd("text", {"at": [620, 604], "text": "SHEET 01 / 34 TOWERS", "height": 10})
    cmd("text", {"at": [620, 580], "text": "34 ARMAMENTS / 6 FOLIO PAGES", "height": 10})
    cmd("text", {"at": [dart[0] + 14, dart[1] + 14], "text": "DART 145", "height": 9})
    cmd("text", {"at": [sniper[0] + 14, sniper[1] + 14], "text": "SNIPER 265", "height": 9})
    cmd("text", {"at": [-14, -34], "text": "LEGEND: RED = CARVED TRACK / GREY = 52 PT SURVEY GRID / GREEN = SAMPLE RANGE FINDER ARCS", "height": 9})
    cmd("text", {"at": [-14, -52], "text": "SPAWN PORTAL (LEFT) > WINDING TRACK > OCTAGON NEXUS (RIGHT) / 34 ARMAMENTS / SIX FOLIO PAGES", "height": 9})

    dxf_path = os.path.join(OUT, "shape-bastion-survey.dxf")
    svg_path = os.path.join(OUT, "shape-bastion-survey.svg")
    png_path = os.path.join(OUT, "shape-bastion-survey.png")
    pdf_path = os.path.join(OUT, "shape-bastion-survey.pdf")

    args = ["cadcraft-cli", "run", "--metric"]
    for cid, params in cmds:
        args += ["--cmd", f"{cid} {json.dumps(params)}"]
    args += ["--save", dxf_path]
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cadcraft-cli", "convert", dxf_path, svg_path], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cadcraft-cli", "convert", dxf_path, png_path], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cadcraft-cli", "convert", dxf_path, pdf_path], check=True, stdout=subprocess.DEVNULL)
    print("wrote", dxf_path, svg_path, png_path, pdf_path)


if __name__ == "__main__":
    main()
