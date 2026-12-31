"""Mint three octagonal workshop badges from brass, a cylinder bake and cut dies."""
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from forge_vector import poly_points, radial_defs, svg

ROOT = Path(__file__).resolve().parents[1]
DIES = [
    ("forge", "#982f21", "38,55 154,55 135,87 111,96 111,119 136,138 56,138 81,119 81,96 55,87"),
    ("relay", "#29675a", "101,35 52,108 86,108 74,157 143,77 107,77 128,35"),
    ("watch", "#2f517b", "96,34 109,82 157,96 109,110 96,158 83,110 35,96 83,82"),
]


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        mesh = tmp / "medal.tcraft"
        run("texturecraft-cli", "new", "builtin:cylinder", mesh, "--resolution", "256", "--sample")
        run("texturecraft-cli", "export", mesh, tmp / "bake", "--format", "png")
        roughness = Image.open(next((tmp / "bake").glob("*roughness.png")))
        metal = Image.open(next((ROOT / "docs/materials/brass_enamel").glob("*basecolor.png")))
        brass = "#%02x%02x%02x" % metal.getpixel((0, 0))[:3]
        for name, color, points in DIES:
            cut = tmp / f"{name}.svg"
            die = tmp / f"{name}.stencilcraft"
            cut.write_text(svg(192, 192, f'<polygon points="{points}"/>', ""))
            run("stencilcraft-cli", "import-svg", "--in", cut, "--out", die)
            run("stencilcraft-cli", "run", "--in", die, "--export", tmp / f"{name}.dxf")
            defs = radial_defs("rim", brass) + radial_defs("ink", color)
            body = "".join(
                f'<polygon points="{poly_points(96, 96, r, 8, 22.5)}" fill="{fill}" stroke="#26180e" stroke-width="5"/>'
                for r, fill in [(98, "url(#rim)"), (81, "url(#ink)")]
            )
            # Modulate individual cut facets with the baked roughness samples.
            for i in range(8):
                shade = roughness.getpixel((16 + 29 * i, 128)) / 160
                body += f'<path d="M66 16 H126 L119 22 H73 Z" fill="#ffdf8d" opacity="{shade:.3f}" transform="rotate({45*i} 96 96)"/>'
            body += f'<polygon points="{points}" stroke="#25170d" stroke-width="6" fill="#ffe3a1"/>'
            cut.write_text(svg(192, 192, body, defs))
            png = tmp / f"{name}.png"
            run("vectorcraft-cli", "convert", cut, png, "--width", "192")
            run("photocraft-cli", "run", png, "--in-place", "--cmd", "image.adjustments.levels",
                "--params", '{"gamma":1.03}', "--out", png)
            out = ROOT / f"assets/track_{name}.png"
            run("effectcraft-cli", "run", "file.import", json.dumps({"paths": [str(png)], "newComp": True}),
                "comp.saveFrameAs", json.dumps({"path": str(out), "time": 0}))
            with Image.open(out) as badge:
                assert badge.size == (192, 192) and badge.getpixel((0, 0))[3] == 0


if __name__ == "__main__":
    main()
