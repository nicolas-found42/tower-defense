#!/usr/bin/env python3
"""Uses Storytold MaterialCraft to author and cook a reproducible Brass Enamel
PBR material for the Shape Bastion art bible.

Outputs:
  docs/materials/brass_enamel.sbs
  docs/materials/brass_enamel/*.png (basecolor, normal, roughness, metallic, height, AO)
  docs/materials/README.md
"""
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAT = os.path.join(ROOT, "docs", "materials")
PKG = os.path.join(MAT, "brass_enamel.sbs")
OUT = os.path.join(MAT, "brass_enamel")


def run(args, quiet=True):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"failed: {' '.join(args)}\n{r.stderr}\n{r.stdout}")
    if not quiet:
        print(r.stdout)
    return r.stdout


def main():
    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(PKG):
        os.unlink(PKG)
    run(["materialcraft-cli", "new", "pbr", PKG, "--size", "512", "--name", "Brass Enamel"])
    # Node IDs of the pbr template: 1 basecolor, 5 roughness, 7 metallic, 11 AO.
    for node_id, param, value in [
        (1, "color", [0.43, 0.27, 0.07, 1.0]),
        (5, "color", [0.33, 0.33, 0.33, 1.0]),
        (7, "color", [1.0, 1.0, 1.0, 1.0]),
        (11, "color", [1.0, 1.0, 1.0, 1.0]),
    ]:
        payload = json_dumps({"id": node_id, "param": param, "value": {"t": "color", "v": value}})
        run(["materialcraft-cli", "run", PKG, "graph.node.param", payload, "-o", PKG])
    run(["materialcraft-cli", "export", PKG, OUT, "--format", "png"])
    run(["materialcraft-cli", "cook", PKG])
    readme = """# MaterialCraft — Brass Enamel

`brass_enamel.sbs` is a Storytold MaterialCraft PBR package cooked at 512×512 by
`tools/forge_material.py`. Exported maps live in `brass_enamel/`:

- `Brass Enamel_basecolor.png` — warm drafting-brass albedo
- `Brass Enamel_normal.png` — tangent-space normal reference
- `Brass Enamel_roughness.png` — Matte lacquer roughness channel
- `Brass Enamel_metallic.png` — Full-metal response channel
- `Brass Enamel_height.png` / `Brass Enamel_ambientocclusion.png` — utility channels

The game medallions themselves are vector art rasterized by VectorCraft and graded
by PhotoCraft; this material package codifies the brass/enamel palette for reuse by
the compendium and future asset passes. No AI image generation is used.
"""
    with open(os.path.join(MAT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    empty_res = os.path.join(MAT, "resources")
    if os.path.isdir(empty_res) and not os.listdir(empty_res):
        os.rmdir(empty_res)
    print("wrote", PKG, "and exported PBR maps to", OUT)


def json_dumps(obj):
    import json
    return json.dumps(obj)


if __name__ == "__main__":
    main()
