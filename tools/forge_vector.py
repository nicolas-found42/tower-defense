#!/usr/bin/env python3
"""Emits SVG sources for Shape Bastion's vector-crafted icons (crest, tower
medallions, enemy tokens). tools/forge_assets.sh rasterizes them with
Storytold VectorCraft (`vectorcraft-cli convert`), so every icon is real
vector artwork with gradients and ink linework — no AI image generation.

Usage: python3 tools/forge_vector.py <out_dir_for_svg>
"""
import math
import os
import sys

INK = "#241c12"


def lighten(hexcol, amt):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r = min(255, int(r + (255 - r) * amt))
    g = min(255, int(g + (255 - g) * amt))
    b = min(255, int(b + (255 - b) * amt))
    return f"#{r:02x}{g:02x}{b:02x}"


def darken(hexcol, amt):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"#{int(r * (1 - amt)):02x}{int(g * (1 - amt)):02x}{int(b * (1 - amt)):02x}"


def poly_points(cx, cy, r, sides, rot_deg):
    pts = []
    for i in range(sides):
        a = math.radians(rot_deg) + i * 2.0 * math.pi / sides
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def star_points(cx, cy, r_out, r_in, points, rot_deg):
    pts = []
    total = points * 2
    for i in range(total):
        a = math.radians(rot_deg) + i * math.pi / points
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def radial_defs(gid, base, light_amt=0.30, dark_amt=0.38):
    return (f'<radialGradient id="{gid}" cx="35%" cy="28%" r="85%">'
            f'<stop offset="0%" stop-color="{lighten(base, light_amt)}"/>'
            f'<stop offset="55%" stop-color="{base}"/>'
            f'<stop offset="100%" stop-color="{darken(base, dark_amt)}"/>'
            f'</radialGradient>')


BRASS = radial_defs("brass", "#b08d4a", 0.34, 0.42)
BRASS_DARK = radial_defs("brassDark", "#8a6a33", 0.25, 0.45)
BRASS_LIGHT = radial_defs("brassLight", "#d9b96e", 0.30, 0.35)


def svg(w, h, body, defs):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>')


def crest():
    body = []
    body.append(f'<polygon points="{poly_points(128, 128, 120, 8, 22.5)}" fill="url(#brass)" stroke="{INK}" stroke-width="7"/>')
    body.append(f'<polygon points="{poly_points(128, 128, 101, 8, 22.5)}" fill="url(#brassDark)" stroke="{INK}" stroke-width="3"/>')
    body.append(f'<polygon points="{poly_points(128, 128, 86, 8, 22.5)}" fill="url(#field)" stroke="{INK}" stroke-width="4"/>')
    # Engraved hairline groove inside the bezel.
    body.append(f'<polygon points="{poly_points(128, 128, 93, 8, 22.5)}" fill="none" stroke="{INK}" stroke-width="1.4" opacity="0.45"/>')
    # Crenellated bastion tower.
    tower = ("M104,196 L104,132 L112,132 L112,120 L122,120 L122,132 L134,132 L134,120 L144,120 L144,132 L152,132 L152,196 Z")
    body.append(f'<path d="{tower}" fill="url(#brassLight)" stroke="{INK}" stroke-width="3.5"/>')
    body.append(f'<rect x="122" y="164" width="12" height="32" fill="{INK}" opacity="0.85"/>')
    body.append(f'<line x1="110" y1="146" x2="146" y2="146" stroke="{INK}" stroke-width="2" opacity="0.5"/>')
    # Four-point star above the tower.
    body.append(f'<polygon points="{star_points(128, 82, 20, 6, 4, -90)}" fill="url(#brassLight)" stroke="{INK}" stroke-width="2.5"/>')
    defs = BRASS + BRASS_DARK + BRASS_LIGHT + radial_defs("field", "#1e5c4d", 0.22, 0.45)
    return svg(256, 256, "".join(body), defs)


TOWERS = {
    "tower_dart": ("#2b6a94", "dart"),
    "tower_cannon": ("#c77d20", "cannon"),
    "tower_frost": ("#267f74", "frost"),
    "tower_sniper": ("#be3b2b", "sniper"),
}


def tower_medallion(name, color, glyph):
    body = []
    body.append(f'<polygon points="{poly_points(96, 96, 92, 8, 22.5)}" fill="url(#brass)" stroke="{INK}" stroke-width="6"/>')
    body.append(f'<polygon points="{poly_points(96, 96, 77, 8, 22.5)}" fill="url(#brassDark)" stroke="{INK}" stroke-width="2.5"/>')
    body.append(f'<circle cx="96" cy="96" r="70" fill="none" stroke="{INK}" stroke-width="1.3" opacity="0.4"/>')
    body.append(f'<polygon points="{poly_points(96, 96, 64, 8, 22.5)}" fill="url(#enamel)" stroke="{INK}" stroke-width="4"/>')
    g = []
    if glyph == "dart":
        g.append(f'<polygon points="96,50 126,122 66,122" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<rect x="90" y="34" width="12" height="66" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<line x1="93" y1="40" x2="93" y2="92" stroke="#f4ecda" stroke-width="2.5" opacity="0.8"/>')
    elif glyph == "cannon":
        g.append(f'<rect x="62" y="62" width="68" height="68" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<rect x="86" y="28" width="20" height="72" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<circle cx="96" cy="32" r="10" fill="url(#brassDark)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<circle cx="96" cy="96" r="9" fill="{INK}" opacity="0.8"/>')
    elif glyph == "frost":
        g.append(f'<polygon points="{poly_points(96, 96, 36, 6, -90)}" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<polygon points="{poly_points(96, 96, 19, 3, 90)}" fill="#eafaf4" stroke="{INK}" stroke-width="2.5"/>')
        g.append(f'<polygon points="{poly_points(96, 96, 19, 3, -90)}" fill="url(#enamel)" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "sniper":
        g.append(f'<polygon points="{poly_points(96, 96, 32, 4, 0)}" fill="url(#brassLight)" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<rect x="92" y="20" width="8" height="104" fill="url(#brassLight)" stroke="{INK}" stroke-width="2.5"/>')
        g.append(f'<polygon points="96,14 102,26 90,26" fill="#f4ecda" stroke="{INK}" stroke-width="2"/>')
        g.append(f'<line x1="94" y1="26" x2="94" y2="118" stroke="#f4ecda" stroke-width="2" opacity="0.8"/>')
    body.extend(g)
    defs = BRASS + BRASS_DARK + BRASS_LIGHT + radial_defs("enamel", color, 0.26, 0.42)
    return svg(192, 192, "".join(body), defs)


ENEMIES = {
    "enemy_circle": ("#e06450", "circle"),
    "enemy_square": ("#db822d", "square"),
    "enemy_triangle": ("#e6b433", "triangle"),
    "enemy_pentagon": ("#8b5aa6", "pentagon"),
    "enemy_boss": ("#c73872", "boss"),
}


def enemy_token(name, color, kind):
    body = []
    inner = darken(color, 0.55)
    if kind == "circle":
        body.append(f'<circle cx="48" cy="48" r="40" fill="url(#face)" stroke="{INK}" stroke-width="5"/>')
        body.append(f'<circle cx="48" cy="48" r="16" fill="{inner}" stroke="{INK}" stroke-width="2.5"/>')
    elif kind == "square":
        body.append(f'<rect x="20" y="20" width="56" height="56" rx="3" fill="url(#face)" stroke="{INK}" stroke-width="5" transform="rotate(10 48 48)"/>')
        body.append(f'<rect x="36" y="36" width="24" height="24" fill="{inner}" stroke="{INK}" stroke-width="2.5" transform="rotate(-6 48 48)"/>')
    elif kind == "triangle":
        body.append(f'<polygon points="48,8 88,78 8,78" fill="url(#face)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
        body.append(f'<polygon points="48,34 66,66 30,66" fill="{inner}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
    elif kind == "pentagon":
        body.append(f'<polygon points="{poly_points(48, 50, 40, 5, -90)}" fill="url(#face)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
        body.append(f'<polygon points="{poly_points(48, 50, 19, 5, -90)}" fill="{inner}" stroke="{INK}" stroke-width="2.5"/>')
    elif kind == "boss":
        body.append(f'<circle cx="48" cy="48" r="31" fill="none" stroke="#e8bc64" stroke-width="3" opacity="0.9"/>')
        body.append(f'<polygon points="{star_points(48, 48, 44, 20, 8, -90)}" fill="url(#face)" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>')
        body.append(f'<polygon points="{poly_points(48, 48, 13, 8, 22.5)}" fill="#f0cc70" stroke="{INK}" stroke-width="2.5"/>')
    defs = radial_defs("face", color, 0.30, 0.40)
    return svg(96, 96, "".join(body), defs)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sb-svg"
    os.makedirs(out, exist_ok=True)
    files = {"emblem_crest": crest()}
    for name, (color, glyph) in TOWERS.items():
        files[name] = tower_medallion(name, color, glyph)
    for name, (color, kind) in ENEMIES.items():
        files[name] = enemy_token(name, color, kind)
    for name, content in files.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(content)
        print("wrote", name + ".svg")


if __name__ == "__main__":
    main()
