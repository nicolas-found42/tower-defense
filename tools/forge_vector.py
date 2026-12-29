#!/usr/bin/env python3
"""Emits SVG sources for Shape Bastion's vector-crafted icons (crest, 34 tower
medallions, enemy tokens). tools/forge_assets.sh rasterizes them with
Storytold VectorCraft (`vectorcraft-cli convert`), so every icon is real
vector artwork with gradients and ink linework — no AI image generation.

Usage: python3 tools/forge_vector.py <out_dir_for_svg>
"""
import math
import os
import sys

INK = "#241c12"
GLEAM = "#f4ecda"
BRASS_FILL = "url(#brassLight)"
ENAMEL_FILL = "url(#enamel)"
DARK_FILL = "url(#brassDark)"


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
    body.append(f'<polygon points="{poly_points(128, 128, 93, 8, 22.5)}" fill="none" stroke="{INK}" stroke-width="1.4" opacity="0.45"/>')
    tower = ("M104,196 L104,132 L112,132 L112,120 L122,120 L122,132 L134,132 L134,120 L144,120 L144,132 L152,132 L152,196 Z")
    body.append(f'<path d="{tower}" fill="url(#brassLight)" stroke="{INK}" stroke-width="3.5"/>')
    body.append(f'<rect x="122" y="164" width="12" height="32" fill="{INK}" opacity="0.85"/>')
    body.append(f'<line x1="110" y1="146" x2="146" y2="146" stroke="{INK}" stroke-width="2" opacity="0.5"/>')
    body.append(f'<polygon points="{star_points(128, 82, 20, 6, 4, -90)}" fill="url(#brassLight)" stroke="{INK}" stroke-width="2.5"/>')
    defs = BRASS + BRASS_DARK + BRASS_LIGHT + radial_defs("field", "#1e5c4d", 0.22, 0.45)
    return svg(256, 256, "".join(body), defs)


# Ordered roster: (asset key, sRGB pigment, emblem glyph). Keys match model.blood
# TowerKind order and assets.blood's TOWER_ICON_PATHS.
TOWERS = [
    ("tower_dart", "#2b6a94", "dart"),
    ("tower_cannon", "#c77d20", "cannon"),
    ("tower_frost", "#267f74", "frost"),
    ("tower_sniper", "#be3b2b", "sniper"),
    ("tower_repeater", "#3f7f8c", "repeater"),
    ("tower_chevron", "#9a6b2e", "chevron"),
    ("tower_pulse", "#b35c3a", "pulse"),
    ("tower_hive", "#a8872b", "hive"),
    ("tower_hammer", "#6f5a45", "hammer"),
    ("tower_obelisk", "#4d6b3f", "obelisk"),
    ("tower_needle", "#4a5fa3", "needle"),
    ("tower_dynamo", "#7d4f9e", "dynamo"),
    ("tower_pentagram", "#a6345a", "pentagram"),
    ("tower_cardinal", "#7a2f35", "cardinal"),
    ("tower_reaper", "#5c4a8a", "reaper"),
    ("tower_tar", "#3d3b42", "tar"),
    ("tower_ricochet", "#2f7f66", "ricochet"),
    ("tower_piercer", "#6f8f2f", "piercer"),
    ("tower_ballista", "#8c4b2c", "ballista"),
    ("tower_overwatch", "#31718f", "overwatch"),
    ("tower_toxin", "#5a8f3d", "toxin"),
    ("tower_vortex", "#3d6f78", "vortex"),
    ("tower_compass", "#9b7a2b", "compass"),
    ("tower_aegis", "#4f587a", "aegis"),
    ("tower_hydra", "#2e7556", "hydra"),
    ("tower_dirge", "#5f3b6b", "dirge"),
    ("tower_hail", "#5d8ca3", "hail"),
    ("tower_overdrive", "#ad3e26", "overdrive"),
    ("tower_echo", "#8b5a2e", "echo"),
    ("tower_doom", "#7a2238", "doom"),
    ("tower_mint", "#8a8a2e", "mint"),
    ("tower_scald", "#c05a22", "scald"),
    ("tower_larcenist", "#59602f", "larcenist"),
    ("tower_cataclysm", "#8c2c8a", "cataclysm"),
]


def glyph_art(glyph):
    """Returns SVG primitives centered around (96, 96) inside the enamel field."""
    out = []
    if glyph == "dart":
        out.append(f'<polygon points="96,50 126,122 66,122" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<rect x="90" y="34" width="12" height="66" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<line x1="93" y1="40" x2="93" y2="92" stroke="{GLEAM}" stroke-width="2.5" opacity="0.8"/>')
    elif glyph == "cannon":
        out.append(f'<rect x="62" y="62" width="68" height="68" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<rect x="86" y="28" width="20" height="72" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="32" r="10" fill="{DARK_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="9" fill="{INK}" opacity="0.8"/>')
    elif glyph == "frost":
        out.append(f'<polygon points="{poly_points(96, 96, 36, 6, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 19, 3, 90)}" fill="#eafaf4" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 19, 3, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "sniper":
        out.append(f'<polygon points="{poly_points(96, 96, 32, 4, 0)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<rect x="92" y="20" width="8" height="104" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="96,14 102,26 90,26" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<line x1="94" y1="26" x2="94" y2="118" stroke="{GLEAM}" stroke-width="2" opacity="0.8"/>')
    elif glyph == "repeater":
        out.append(f'<circle cx="96" cy="96" r="40" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="25" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        for deg in (-90, 30, 150):
            a = math.radians(deg)
            x0, y0 = 96 + 10 * math.cos(a), 96 + 10 * math.sin(a)
            x1, y1 = 96 + 37 * math.cos(a), 96 + 37 * math.sin(a)
            out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')
            out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{GLEAM}" stroke-width="5" stroke-linecap="round"/>')
        out.append(f'<circle cx="96" cy="96" r="9" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
    elif glyph == "chevron":
        for idx, (yy, w) in enumerate(((82, 42), (112, 34), (136, 24))):
            col = GLEAM if idx == 0 else BRASS_FILL
            out.append(f'<polyline points="{96 - w},{yy} 96,{yy - 30} {96 + w},{yy}" fill="none" stroke="{INK}" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/>')
            out.append(f'<polyline points="{96 - w},{yy} 96,{yy - 30} {96 + w},{yy}" fill="none" stroke="{col}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>')
    elif glyph == "pulse":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 5, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 28, 5, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="96" r="15" fill="none" stroke="{GLEAM}" stroke-width="3.5"/>')
        out.append(f'<circle cx="96" cy="96" r="6" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        for deg in range(0, 360, 72):
            a = math.radians(deg - 90)
            out.append(f'<line x1="{96 + 32 * math.cos(a):.1f}" y1="{96 + 32 * math.sin(a):.1f}" x2="{96 + 40 * math.cos(a):.1f}" y2="{96 + 40 * math.sin(a):.1f}" stroke="{GLEAM}" stroke-width="3"/>')
    elif glyph == "hive":
        out.append(f'<polygon points="{star_points(96, 96, 45, 22, 6, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        for cx, cy, r in ((96, 74, 11), (80, 104, 11), (112, 104, 11)):
            out.append(f'<polygon points="{poly_points(cx, cy, r, 6, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="96" cy="96" r="6" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "hammer":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 7, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 27, 7, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<rect x="91" y="62" width="10" height="64" rx="3" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<rect x="68" y="42" width="56" height="26" rx="4" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<line x1="78" y1="50" x2="114" y2="50" stroke="{GLEAM}" stroke-width="2.5" opacity="0.8"/>')
    elif glyph == "obelisk":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 8, 22.5)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 27, 8, 22.5)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        for r in (18, 30, 42):
            out.append(f'<circle cx="96" cy="96" r="{r}" fill="none" stroke="{GLEAM}" stroke-width="2" opacity="0.55"/>')
        out.append(f'<polygon points="96,48 109,66 106,130 86,130 83,66" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<line x1="96" y1="60" x2="96" y2="118" stroke="{GLEAM}" stroke-width="2.5" opacity="0.8"/>')
    elif glyph == "needle":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 9, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 28, 9, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<rect x="92" y="28" width="8" height="88" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="96,16 104,40 88,40" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="96" cy="96" r="9" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "dynamo":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 10, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 29, 10, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<polygon points="106,30 70,94 92,94 80,142 126,76 102,76" fill="{GLEAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    elif glyph == "pentagram":
        out.append(f'<polygon points="{star_points(96, 96, 46, 21, 5, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 21, 5, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="96" cy="96" r="7" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "cardinal":
        out.append(f'<rect x="79" y="38" width="34" height="116" rx="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<rect x="38" y="79" width="116" height="34" rx="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="19" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="7" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<line x1="96" y1="44" x2="96" y2="70" stroke="{GLEAM}" stroke-width="2.5" opacity="0.8"/>')
    elif glyph == "reaper":
        out.append(f'<path d="M96 96 m -44 0 a 44 44 0 1 0 88 0 a 44 44 0 1 0 -88 0 M116 88 m -37 0 a 37 37 0 1 0 74 0 a 37 37 0 1 0 -74 0" fill="{BRASS_FILL}" fill-rule="evenodd" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="112" cy="72" r="5" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "tar":
        out.append(f'<polygon points="64,50 128,50 146,136 46,136" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="76,66 118,66 130,122 62,122" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M96 72 C82 92 78 102 96 116 C114 102 110 92 96 72 Z" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="96" cy="104" r="4" fill="{ENAMEL_FILL}" opacity="0.9"/>')
    elif glyph == "ricochet":
        out.append(f'<polygon points="96,32 150,96 96,160 42,96" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="96,56 126,96 96,136 66,96" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<polyline points="60,118 82,86 100,108 132,66" fill="none" stroke="{GLEAM}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(f'<polygon points="132,50 140,78 116,68" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "piercer":
        out.append(f'<polygon points="72,42 152,42 120,150 40,150" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="85,60 132,60 111,132 64,132" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<rect x="91" y="20" width="10" height="132" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="96,8 108,34 84,34" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
    elif glyph == "ballista":
        out.append(f'<rect x="90" y="56" width="12" height="96" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<polygon points="96,18 130,80 96,66 62,80" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<line x1="96" y1="28" x2="96" y2="142" stroke="{GLEAM}" stroke-width="3" opacity="0.85"/>')
        out.append(f'<polygon points="76,112 56,146 88,138" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<polygon points="116,112 136,146 104,138" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
    elif glyph == "overwatch":
        out.append(f'<ellipse cx="96" cy="96" rx="48" ry="32" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<ellipse cx="96" cy="96" rx="31" ry="20" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        for a in (0, 90, 180, 270):
            ar = math.radians(a)
            out.append(f'<line x1="{96 + 35 * math.cos(ar):.1f}" y1="{96 + 35 * math.sin(ar):.1f}" x2="{96 + 54 * math.cos(ar):.1f}" y2="{96 + 54 * math.sin(ar):.1f}" stroke="{BRASS_FILL}" stroke-width="4" stroke-linecap="round"/>')
        out.append(f'<circle cx="96" cy="96" r="13" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="96" cy="96" r="5" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "toxin":
        out.append(f'<path d="M96 24 C74 64 52 86 52 112 A44 44 0 0 0 140 112 C140 86 118 64 96 24 Z" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<path d="M96 50 C82 78 68 92 68 112 A28 28 0 0 0 124 112 C124 92 110 78 96 50 Z" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="88" cy="104" r="5" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<circle cx="106" cy="90" r="4" fill="{GLEAM}" stroke="{INK}" stroke-width="1.8"/>')
        out.append(f'<circle cx="110" cy="116" r="3" fill="{GLEAM}" stroke="{INK}" stroke-width="1.5"/>')
    elif glyph == "vortex":
        pts = []
        for i in range(48):
            t = i / 47.0
            ang = -math.pi / 2 + t * math.pi * 3.6
            r = 6 + 37 * t
            pts.append(f"{96 + r * math.cos(ang):.1f},{96 + r * math.sin(ang):.1f}")
        d = "M" + " L".join(pts)
        out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{BRASS_FILL}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="96" r="9" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
    elif glyph == "compass":
        out.append(f'<circle cx="96" cy="96" r="38" fill="none" stroke="{INK}" stroke-width="18"/>')
        out.append(f'<circle cx="96" cy="96" r="38" fill="none" stroke="{BRASS_FILL}" stroke-width="11"/>')
        for a in range(0, 360, 45):
            ar = math.radians(a)
            out.append(f'<line x1="{96 + 30 * math.cos(ar):.1f}" y1="{96 + 30 * math.sin(ar):.1f}" x2="{96 + 46 * math.cos(ar):.1f}" y2="{96 + 46 * math.sin(ar):.1f}" stroke="{GLEAM}" stroke-width="2.5"/>')
        out.append(f'<polygon points="96,42 107,96 96,150 85,96" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<polygon points="42,96 96,85 150,96 96,107" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="96" r="7" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "aegis":
        out.append(f'<path d="M96 26 L148 46 L142 98 C136 128 116 148 96 162 C76 148 56 128 50 98 L44 46 Z" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M96 46 L130 59 L126 96 C122 116 109 132 96 141 C83 132 70 116 66 96 L62 59 Z" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M96 58 L96 128 M76 88 L116 88" stroke="{GLEAM}" stroke-width="5" stroke-linecap="round"/>')
        out.append(f'<circle cx="96" cy="88" r="7" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "hydra":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 11, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 28, 11, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        for i in range(6):
            a = math.radians(-90 + i * 60)
            x, y = 96 + 18 * math.cos(a), 96 + 18 * math.sin(a)
            out.append(f'<line x1="96" y1="96" x2="{x:.1f}" y2="{y:.1f}" stroke="{GLEAM}" stroke-width="2.5"/>')
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<circle cx="96" cy="96" r="7" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "dirge":
        out.append(f'<polygon points="{poly_points(96, 96, 43, 12, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 29, 12, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        for r in (10, 19, 28):
            out.append(f'<circle cx="96" cy="96" r="{r}" fill="none" stroke="{GLEAM}" stroke-width="2.5" opacity="{0.95 - r * 0.012:.2f}"/>')
        out.append(f'<polygon points="96,88 104,96 96,104 88,96" fill="{GLEAM}" stroke="{INK}" stroke-width="1.8"/>')
    elif glyph == "hail":
        out.append(f'<polygon points="{star_points(96, 96, 46, 22, 7, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{star_points(96, 96, 28, 13, 7, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        for a in (0, 60, 120):
            ar = math.radians(a)
            x1, y1 = 96 - 20 * math.cos(ar), 96 - 20 * math.sin(ar)
            x2, y2 = 96 + 20 * math.cos(ar), 96 + 20 * math.sin(ar)
            out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GLEAM}" stroke-width="3" stroke-linecap="round"/>')
            for sign in (-1, 1):
                bx, by = 96 + sign * 13 * math.cos(ar), 96 + sign * 13 * math.sin(ar)
                out.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + 5 * math.cos(ar + 1.0):.1f}" y2="{by + 5 * math.sin(ar + 1.0):.1f}" stroke="{GLEAM}" stroke-width="2.5" stroke-linecap="round"/>')
                out.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx + 5 * math.cos(ar - 1.0):.1f}" y2="{by + 5 * math.sin(ar - 1.0):.1f}" stroke="{GLEAM}" stroke-width="2.5" stroke-linecap="round"/>')
    elif glyph == "overdrive":
        out.append(f'<polygon points="{star_points(96, 96, 46, 22, 8, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 21, 8, 22.5)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polyline points="80,92 96,66 112,92" fill="none" stroke="{GLEAM}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(f'<polyline points="80,116 96,90 112,116" fill="none" stroke="{GLEAM}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(f'<circle cx="96" cy="124" r="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "echo":
        out.append(f'<polygon points="{star_points(96, 96, 46, 22, 9, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="{poly_points(96, 96, 24, 9, -90)}" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="86" cy="96" r="12" fill="none" stroke="{GLEAM}" stroke-width="3.5"/>')
        out.append(f'<circle cx="106" cy="96" r="12" fill="none" stroke="{GLEAM}" stroke-width="3.5"/>')
        out.append(f'<circle cx="96" cy="96" r="5" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "doom":
        out.append(f'<polygon points="{star_points(96, 96, 46, 23, 10, -90)}" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="96" r="25" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<rect x="93" y="26" width="6" height="140" fill="{GLEAM}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<line x1="74" y1="96" x2="118" y2="96" stroke="{GLEAM}" stroke-width="4" stroke-linecap="round"/>')
        out.append(f'<circle cx="96" cy="96" r="8" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "mint":
        for cx, cy in ((96, 64), (128, 96), (96, 128), (64, 96)):
            out.append(f'<circle cx="{cx}" cy="{cy}" r="25" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="23" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<circle cx="96" cy="96" r="11" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="{star_points(96, 96, 8, 3, 4, -90)}" fill="{GLEAM}"/>')
    elif glyph == "scald":
        out.append(f'<path d="M50 120 A46 46 0 0 1 142 120 Z" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<path d="M66 120 A30 30 0 0 1 126 120 Z" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<line x1="42" y1="120" x2="150" y2="120" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
        out.append(f'<line x1="42" y1="120" x2="150" y2="120" stroke="{GLEAM}" stroke-width="3" stroke-linecap="round"/>')
        out.append(f'<path d="M96 34 C84 52 76 62 76 74 A20 20 0 0 0 116 74 C116 62 108 52 96 34 Z" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<circle cx="58" cy="70" r="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<circle cx="134" cy="70" r="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    elif glyph == "larcenist":
        out.append(f'<polygon points="96,22 132,96 96,170 60,96" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<polygon points="96,50 116,96 96,142 76,96" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="96" r="17" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2.5"/>')
        out.append(f'<polygon points="{star_points(96, 96, 10, 4, 4, -90)}" fill="{GLEAM}"/>')
        out.append(f'<line x1="70" y1="66" x2="122" y2="126" stroke="{GLEAM}" stroke-width="3.5" stroke-linecap="round"/>')
    elif glyph == "cataclysm":
        out.append(f'<polygon points="46,138 38,60 72,90 96,34 120,90 154,60 146,138" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
        out.append(f'<rect x="46" y="116" width="100" height="30" rx="4" fill="{DARK_FILL}" stroke="{INK}" stroke-width="3"/>')
        out.append(f'<polygon points="{star_points(96, 104, 24, 9, 8, -90)}" fill="{GLEAM}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(f'<circle cx="96" cy="104" r="7" fill="{ENAMEL_FILL}" stroke="{INK}" stroke-width="2"/>')
        for cx in (64, 128):
            out.append(f'<circle cx="{cx}" cy="131" r="5" fill="{BRASS_FILL}" stroke="{INK}" stroke-width="2"/>')
    return "".join(out)


def tower_medallion(color, glyph):
    body = []
    body.append(f'<polygon points="{poly_points(96, 96, 92, 8, 22.5)}" fill="url(#brass)" stroke="{INK}" stroke-width="6"/>')
    body.append(f'<polygon points="{poly_points(96, 96, 77, 8, 22.5)}" fill="url(#brassDark)" stroke="{INK}" stroke-width="2.5"/>')
    body.append(f'<circle cx="96" cy="96" r="70" fill="none" stroke="{INK}" stroke-width="1.3" opacity="0.4"/>')
    body.append(f'<polygon points="{poly_points(96, 96, 64, 8, 22.5)}" fill="url(#enamel)" stroke="{INK}" stroke-width="4"/>')
    body.append(glyph_art(glyph))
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
    for name, color, glyph in TOWERS:
        files[name] = tower_medallion(color, glyph)
    for name, (color, kind) in ENEMIES.items():
        files[name] = enemy_token(name, color, kind)
    for name, content in files.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(content)
        print("wrote", name + ".svg")


if __name__ == "__main__":
    main()
