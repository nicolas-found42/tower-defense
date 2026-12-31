#!/usr/bin/env python3
"""Deterministic procedural asset forge for Shape Bastion.

No AI image generation anywhere in this pipeline: every texture is computed
from seeded value-noise / fBm fields and height-map lighting (numpy), with
cartographic linework drawn from the same grid constants as model.blood.
Finishing passes (PhotoCraft adjustments, VectorCraft vector renders) are
driven separately by tools/forge_assets.sh so the Craft suite stays in the
loop for grading, grain and vector rasterization.

Usage: python3 tools/forge_assets.py [out_dir]   (default: assets/)
"""
import math
import os
import re
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --- Grid constants mirrored from model.blood (keep in sync) -----------------
GRID_COLS, GRID_ROWS = 16, 10
TILE_PT = 52.0
BOARD_W_PT, BOARD_H_PT = 832.0, 520.0
SS = 2  # supersample / retina scale for baked plates
TILE = int(TILE_PT * SS)          # 104 px
BOARD_W, BOARD_H = int(BOARD_W_PT * SS), int(BOARD_H_PT * SS)  # 1664 x 1040


def charts():
    source = (Path(__file__).resolve().parents[1] / "model.blood").read_text()
    rows = source.split("pub const ROUTES:", 1)[1].split("= [", 1)[1].split("\n]", 1)[0]
    for row in rows.strip().splitlines():
        points = list(map(int, re.findall(r"(\d+)u64", row)))
        assert len(points) == 16
        yield list(zip(points[::2], points[1::2]))


FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
MONO = os.path.join(FONT_DIR, "LiberationMono-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "SourceSerif4-Bold.ttf")


# --- Noise helpers -----------------------------------------------------------
def value_noise(h, w, cells, rng):
    """Smooth value noise: random grid upsampled bicubically."""
    gh = max(2, int(round(cells * h / max(h, w))))
    gw = max(2, int(round(cells * w / max(h, w))))
    grid = rng.random((gh, gw)).astype(np.float32)
    img = Image.fromarray((grid * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm(h, w, base_cells, octaves, rng, persistence=0.5, elong_x=1.0, elong_y=1.0):
    """Fractal Brownian motion. elong_x>1 stretches features ALONG x (wood grain)."""
    total = np.zeros((h, w), dtype=np.float32)
    amp, norm, cells = 1.0, 0.0, float(base_cells)
    for _ in range(octaves):
        ch = max(2, int(round(h / max(elong_y, 1e-3))))
        cw = max(2, int(round(w / max(elong_x, 1e-3))))
        n = value_noise(ch, cw, cells, rng)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC),
                       dtype=np.float32) / 255.0
        total += n * amp
        norm += amp
        amp *= persistence
        cells *= 2
    return total / norm


def ridged(h, w, base_cells, octaves, rng, elong_x=1.0, elong_y=1.0, sharp=3.0):
    """Ridged noise: thin bright crests (1-|2n-1|)^sharp — grain lines, fibers."""
    n = fbm(h, w, base_cells, octaves, rng, elong_x=elong_x, elong_y=elong_y)
    return np.power(1.0 - np.abs(2.0 * n - 1.0), sharp)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def height_to_shaded_rgb(height, albedo, light=(-0.45, -0.60, 0.66), ambient=0.55,
                         diffuse=0.45, spec=0.0, spec_power=24.0):
    """Lambert + Blinn spec from a height field; albedo is (h,w,3) float."""
    gy, gx = np.gradient(height)
    nx, ny, nz = -gx, -gy, np.ones_like(height)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    lx, ly, lz = light
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    dot = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    shade = ambient + diffuse * dot
    out = albedo * shade[..., None]
    if spec > 0.0:
        hx, hy, hz = lx, ly, lz + 1.0
        hl = math.sqrt(hx * hx + hy * hy + hz * hz)
        hx, hy, hz = hx / hl, hy / hl, hz / hl
        sdot = np.clip(nx * hx + ny * hy + nz * hz, 0.0, 1.0)
        out = out + (spec * np.power(sdot, spec_power))[..., None]
    return np.clip(out, 0.0, 1.0)


def to_img(rgb):
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB")


def add_grain(rgb, rng, amount=0.012):
    noise = rng.normal(0.0, amount, rgb.shape[:2]).astype(np.float32)
    return np.clip(rgb + noise[..., None], 0.0, 1.0)


def vignette(h, w, strength=0.35, power=2.2):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / math.sqrt(2.0)
    return 1.0 - strength * np.power(r, power)


# --- Path geometry (mirrors is_path_cell / sample_path) ----------------------
def path_cell_mask(points):
    mask = np.zeros((GRID_ROWS, GRID_COLS), dtype=bool)
    for i in range(len(points) - 1):
        (c0, r0), (c1, r1) = points[i], points[i + 1]
        for c in range(min(c0, c1), max(c0, c1) + 1):
            for r in range(min(r0, r1), max(r0, r1) + 1):
                mask[r, c] = True
    return mask


def waypoint_px(points):
    return [((c + 0.5) * TILE, (r + 0.5) * TILE) for c, r in points]


def dist_to_polyline(h, w, pts):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    best = np.full((h, w), 1e9, dtype=np.float32)
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        vx, vy = bx - ax, by - ay
        len_sq = vx * vx + vy * vy
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / max(len_sq, 1e-6), 0.0, 1.0)
        px, py = ax + vx * t, ay + vy * t
        d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2)
        best = np.minimum(best, d)
    return best


def draw_engraved_line(draw, pts, dark=(58, 44, 28, 110), light=(255, 248, 232, 70), width=2, offset=1):
    """Incise a line: dark cut plus a light lower-right lip (engraved illusion).
    Draw on an RGB image with Draw(img, 'RGBA') so alpha blends."""
    draw.line(pts, fill=dark, width=width)
    draw.line([(x + offset, y + offset) for x, y in pts], fill=light, width=1)


# --- Desk: smoked walnut -----------------------------------------------------
def forge_desk(out_dir):
    w, h = 2336, 1320
    rng = np.random.default_rng(11)
    base = np.array([0.215, 0.150, 0.105], dtype=np.float32)
    # Cathedral figure: low-freq warp bends long grain lines running along x.
    warp = fbm(h, w, 5, 4, rng, elong_x=5.0)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    rings = 0.5 + 0.5 * np.sin(yy * 0.030 + warp * 22.0)
    # Fine dark grain streaks: ridged noise elongated along x.
    streaks = ridged(h, w, 26, 4, rng, elong_x=14.0, sharp=4.0)
    pores = ridged(h, w, 160, 2, rng, elong_x=20.0, sharp=2.0)
    tone = 0.80 + 0.20 * rings
    tone *= 1.0 - 0.38 * streaks          # dark streaks between lighter earlywood
    tone *= 1.0 - 0.18 * pores
    mottle = fbm(h, w, 3, 3, rng)
    tone *= 0.93 + 0.14 * mottle
    rgb = base[None, None, :] * tone[..., None]
    # Oiled sheen: broad soft highlight upper-left, gentle falloff, light vignette.
    yy2, xx2 = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx2 - 0.28 * w) / w) ** 2 + ((yy2 - 0.22 * h) / h) ** 2)
    sheen = 1.0 + 0.28 * np.exp(-(d / 0.55) ** 2)
    rgb *= sheen[..., None]
    rgb *= vignette(h, w, 0.30, 2.0)[..., None]
    rgb[..., 0] *= 1.05  # warm the highlights (aged oil finish)
    rgb = add_grain(rgb, rng, 0.009)
    to_img(rgb).save(os.path.join(out_dir, "desk_bg.jpg"), quality=87)
    print("desk_bg.jpg", w, "x", h)


# --- Vellum base shared by board plate and folio -----------------------------
def vellum_field(h, w, rng, base_rgb, elong=(3.0, 1.0), foxing=36, mottle_amt=0.07):
    base = np.array(base_rgb, dtype=np.float32)
    mottle = fbm(h, w, 4, 4, rng)
    fiber = ridged(h, w, 70, 3, rng, elong_x=elong[0], elong_y=elong[1], sharp=2.0)
    cloud = fbm(h, w, 9, 3, rng)
    tone = (1.0 - mottle_amt / 2 + mottle_amt * mottle)
    tone *= 0.965 + 0.07 * fiber
    tone *= 0.99 + 0.025 * cloud
    rgb = base[None, None, :] * tone[..., None]
    img = to_img(rgb).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(foxing):
        cx = rng.uniform(0, w)
        cy = rng.uniform(0, h)
        r = rng.uniform(2.0, 10.0) * SS
        a = int(rng.uniform(8, 22))
        od.ellipse([cx - r, cy - r * rng.uniform(0.6, 1.4), cx + r, cy + r * rng.uniform(0.6, 1.4)],
                   fill=(96, 68, 38, a))
    ov = ov.filter(ImageFilter.GaussianBlur(1.4))
    img = Image.alpha_composite(img, ov).convert("RGB")
    return np.asarray(img, dtype=np.float32) / 255.0


# --- Board plate: vellum + survey linework + carved basalt trench ------------
def forge_board(out_dir, points, chart):
    w, h = BOARD_W, BOARD_H
    rng = np.random.default_rng(22)
    rgb = vellum_field(h, w, rng, (0.935, 0.893, 0.805), elong=(3.0, 1.0), foxing=48, mottle_amt=0.06)
    img = to_img(rgb)  # RGB: Draw(..., 'RGBA') alpha-blends inks correctly
    d = ImageDraw.Draw(img, "RGBA")

    ink = (72, 58, 38)
    for i in range(GRID_COLS + 1):
        a = int(rng.uniform(30, 48))
        d.line([(i * TILE, 0), (i * TILE, h)], fill=ink + (a,), width=1)
    for j in range(GRID_ROWS + 1):
        a = int(rng.uniform(30, 48))
        d.line([(0, j * TILE), (w, j * TILE)], fill=ink + (a,), width=1)
    for i in range(GRID_COLS + 1):
        for j in range(GRID_ROWS + 1):
            x, y = i * TILE, j * TILE
            d.line([(x - 3, y), (x + 3, y)], fill=ink + (80,), width=1)
            d.line([(x, y - 3), (x, y + 3)], fill=ink + (80,), width=1)

    mask = path_cell_mask(points)
    mono_s = ImageFont.truetype(MONO, 17)
    mono_xs = ImageFont.truetype(MONO, 15)
    letters = "ABCDEFGHIJKLMNOP"
    for c in range(GRID_COLS):
        on_path = mask[0, c]
        col = (235, 225, 203, 170) if on_path else (84, 68, 46, 185)
        txt = letters[c]
        bb = d.textbbox((0, 0), txt, font=mono_s)
        d.text(((c + 0.5) * TILE - (bb[2] - bb[0]) / 2, 6), txt, font=mono_s, fill=col)
    for r in range(GRID_ROWS):
        on_path = mask[r, 0]
        col = (235, 225, 203, 170) if on_path else (84, 68, 46, 185)
        d.text((6, (r + 0.5) * TILE - 8), f"{r + 1:02d}", font=mono_xs, fill=col)

    # Cartouche top-right, below the letter labels (row 0, cols 13-15 off-path).
    x0, y0 = 13.12 * TILE, 30
    x1, y1 = 15.88 * TILE, 0.90 * TILE
    draw_engraved_line(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], width=2)
    draw_engraved_line(d, [(x0 + 5, y0 + 5), (x1 - 5, y0 + 5), (x1 - 5, y1 - 5), (x0 + 5, y1 - 5), (x0 + 5, y0 + 5)],
                       dark=(58, 44, 28, 90), light=(255, 248, 232, 60), width=1)
    serif_s = ImageFont.truetype(SERIF, 21)
    mono_t = ImageFont.truetype(MONO, 12)
    t1 = "SECTOR " + ("IV", "V", "VI", "VII", "VIII", "IX")[chart]
    bb = d.textbbox((0, 0), t1, font=serif_s)
    d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, y0 + 10), t1, font=serif_s, fill=(70, 56, 36, 210))
    t2 = "BASTION SURVEY"
    bb = d.textbbox((0, 0), t2, font=mono_t)
    d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2, y1 - 22), t2, font=mono_t, fill=(96, 78, 52, 180))

    # Compass rose, bottom-left off-path field (cols 0-3, rows 7-9).
    cx, cy, R = 1.55 * TILE, 8.45 * TILE, 1.05 * TILE
    rose = (76, 60, 40, 150)
    faint = (76, 60, 40, 95)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=rose, width=2)
    d.ellipse([cx - R * 0.84, cy - R * 0.84, cx + R * 0.84, cy + R * 0.84], outline=faint, width=1)
    d.ellipse([cx - R * 0.26, cy - R * 0.26, cx + R * 0.26, cy + R * 0.26], outline=faint, width=1)
    for k in range(16):
        a = k * math.pi / 8.0
        r0 = R * (0.88 if k % 4 == 0 else 0.91)
        r1 = R * (0.98 if k % 4 == 0 else 0.95)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=rose, width=1)
    for k in range(8):
        a = k * math.pi / 4.0 - math.pi / 2.0
        long = (k % 2 == 0)
        rl = R * (0.80 if long else 0.50)
        rw = R * 0.075
        px, py = math.cos(a), math.sin(a)
        qx, qy = -py, px
        tip = (cx + rl * px, cy + rl * py)
        left = (cx + rw * qx, cy + rw * qy)
        right = (cx - rw * qx, cy - rw * qy)
        d.polygon([tip, left, (cx, cy), right], outline=rose, fill=(76, 60, 40, 30))
        d.line([tip, (cx, cy)], fill=faint, width=1)
    mono_n = ImageFont.truetype(MONO, 15)
    d.text((cx - 5, cy - R - 22), "N", font=mono_n, fill=(76, 60, 40, 190))

    # Scale bar + imprint below the rose.
    sx, sy = 0.35 * TILE, 9.60 * TILE
    seg = TILE * 0.5
    for k in range(8):
        x = sx + k * seg
        if k % 2 == 0:
            d.rectangle([x, sy, x + seg, sy + 5], fill=(76, 60, 40, 130))
        else:
            d.rectangle([x, sy, x + seg, sy + 5], outline=(76, 60, 40, 130), width=1)
    mono_t2 = ImageFont.truetype(MONO, 12)
    d.text((sx, sy + 12), "SCALE 1:52 · GRID A-P", font=mono_t2, fill=(88, 70, 46, 170))

    # Plate mark: incised intaglio border near the plate edge.
    m = 10 * SS
    draw_engraved_line(d, [(m, m), (w - m, m), (w - m, h - m), (m, h - m), (m, m)],
                       dark=(60, 46, 30, 100), light=(255, 250, 236, 70), width=2, offset=2)

    rgb = np.asarray(img, dtype=np.float32) / 255.0

    # --- Carved basalt trench: crisp arris, block joints, height lighting ----
    cell_img = Image.fromarray((mask * 255).astype(np.uint8), "L").resize((w, h), Image.NEAREST)
    m64 = np.asarray(cell_img, dtype=np.float32) / 255.0
    soft = np.asarray(Image.fromarray((m64 * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(2.2 * SS)),
                      dtype=np.float32) / 255.0
    pts = waypoint_px(points)
    dist_center = dist_to_polyline(h, w, pts)
    floor_noise = fbm(h, w, 50, 4, rng)
    speckle = ridged(h, w, 260, 2, rng, sharp=2.0)
    # Per-block tone variation (stone blocks read as individual cut stones).
    block_tone = rng.uniform(0.88, 1.10, size=(GRID_ROWS, GRID_COLS)).astype(np.float32)
    block64 = block_tone.repeat(TILE, axis=0).repeat(TILE, axis=1)[:h, :w]

    depth = 6.0 * SS
    height = -depth * smoothstep(soft * 1.9)                       # crisp bevel (narrow transition)
    height += (floor_noise - 0.5) * 2.2 * m64                      # rough-hewn floor
    height -= 1.0 * SS * np.exp(-(dist_center / (0.28 * TILE)) ** 2) * m64  # worn center track

    basalt = np.zeros((h, w, 3), dtype=np.float32)
    basalt[:] = np.array([0.165, 0.172, 0.190], dtype=np.float32)
    basalt *= (0.80 + 0.40 * floor_noise)[..., None]
    basalt *= block64[..., None]
    basalt += ((speckle - 0.35) * 0.06)[..., None]
    rim = np.clip(soft * (1.0 - soft) * 4.0, 0.0, 1.0)
    basalt = basalt * (1 - rim[..., None] * 0.30) + np.array([0.45, 0.39, 0.30]) * rim[..., None] * 0.30

    shaded = height_to_shaded_rgb(height, basalt, ambient=0.52, diffuse=0.52, spec=0.08, spec_power=16.0)

    alpha = smoothstep(soft * 2.2)[..., None]
    rgb = rgb * (1 - alpha) + shaded * alpha
    ao = 1.0 - 0.32 * np.clip(soft * 2.4, 0, 1) * (1.0 - m64)
    rgb *= ao[..., None]

    # Linework on the trench: block joints, dashed centerline, engraved chevrons.
    img = to_img(rgb)
    d = ImageDraw.Draw(img, "RGBA")
    joint_dark = (10, 9, 8, 170)
    joint_light = (208, 192, 160, 80)
    inset = 5 * SS
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            if not mask[r, c]:
                continue
            # Joint with right neighbor (vertical joint line) when both are path.
            if c + 1 < GRID_COLS and mask[r, c + 1]:
                x = (c + 1) * TILE
                draw_engraved_line(d, [(x, r * TILE + inset), (x, (r + 1) * TILE - inset)],
                                   dark=joint_dark, light=joint_light, width=2)
            if r + 1 < GRID_ROWS and mask[r + 1, c]:
                y = (r + 1) * TILE
                draw_engraved_line(d, [(c * TILE + inset, y), ((c + 1) * TILE - inset, y)],
                                   dark=joint_dark, light=joint_light, width=2)
    # Crisp arris: incised line exactly on the trench lip.
    lip = Image.fromarray(((soft > 0.42) & (soft < 0.58)).astype(np.uint8) * 255, "L")
    lip = lip.filter(ImageFilter.MaxFilter(3))
    lip_a = np.asarray(lip, dtype=np.float32) / 255.0
    lip_rgb = np.array([0.06, 0.05, 0.04], dtype=np.float32)
    rgb2 = np.asarray(img, dtype=np.float32) / 255.0
    rgb2 = rgb2 * (1 - lip_a[..., None] * 0.55) + lip_rgb * lip_a[..., None] * 0.55
    img = to_img(rgb2)
    d = ImageDraw.Draw(img, "RGBA")

    seglens = []
    total = 0.0
    for i in range(len(pts) - 1):
        L = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
        seglens.append(L)
        total += L

    def point_at(s):
        for i, L in enumerate(seglens):
            if s <= L or i == len(seglens) - 1:
                t = max(0.0, min(1.0, s / max(L, 1e-6)))
                x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t
                y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
                ang = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
                return x, y, ang
            s -= L
        return pts[-1][0], pts[-1][1], 0.0

    s = 0.0
    while s < total:
        x0, y0, _ = point_at(s)
        x1, y1, _ = point_at(min(s + 9 * SS, total))
        d.line([(x0, y0), (x1, y1)], fill=(200, 186, 156, 60), width=1)
        s += 17 * SS
    s = 0.9 * TILE
    while s < total - 0.4 * TILE:
        x, y, ang = point_at(s)
        size = 6.5 * SS
        ca, sa = math.cos(ang), math.sin(ang)
        tip = (x + ca * size, y + sa * size)
        a1 = (x - ca * size * 0.7 - sa * size * 0.8, y - sa * size * 0.7 + ca * size * 0.8)
        a2 = (x - ca * size * 0.7 + sa * size * 0.8, y - sa * size * 0.7 - ca * size * 0.8)
        draw_engraved_line(d, [a1, tip, a2], dark=(10, 9, 8, 160), light=(216, 200, 166, 90), width=2, offset=1)
        s += 1.6 * TILE

    rgb = np.asarray(img, dtype=np.float32) / 255.0
    rgb *= vignette(h, w, 0.14, 2.4)[..., None]
    rgb = add_grain(rgb, rng, 0.006)
    to_img(rgb).save(os.path.join(out_dir, f"board_plate{chart or ''}.jpg"), quality=90)
    print(f"board_plate{chart or ''}.jpg", w, "x", h)


# --- Folio: laid parchment for the sidebar -----------------------------------
def forge_folio(out_dir):
    w, h = 640, 1280
    rng = np.random.default_rng(33)
    rgb = vellum_field(h, w, rng, (0.905, 0.858, 0.752), elong=(1.0, 3.0), foxing=26, mottle_amt=0.07)
    img = to_img(rgb)
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, h, 13 * SS):
        d.line([(0, y), (w, y)], fill=(96, 78, 52, 9), width=1)
    for x in range(0, w, 60 * SS):
        d.line([(x, 0), (x, h)], fill=(96, 78, 52, 7), width=1)
    rgb = np.asarray(img, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = 1.0 - 0.15 * smoothstep((xx / w - 0.82) / 0.18)
    rgb *= edge[..., None]
    rgb *= vignette(h, w, 0.15, 2.2)[..., None]
    rgb = add_grain(rgb, rng, 0.007)
    to_img(rgb).save(os.path.join(out_dir, "folio_bg.jpg"), quality=88)
    print("folio_bg.jpg", w, "x", h)


# --- Plaque: aged engraved brass ---------------------------------------------
def forge_plaque(out_dir):
    w, h = 820, 520
    rng = np.random.default_rng(44)
    base = np.array([0.72, 0.58, 0.32], dtype=np.float32)
    brushed = ridged(h, w, 90, 3, rng, elong_y=16.0, sharp=2.0)
    mottle = fbm(h, w, 5, 4, rng)
    tone = (0.94 + 0.12 * brushed) * (0.95 + 0.10 * mottle)
    rgb = base[None, None, :] * tone[..., None]
    img = to_img(rgb).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(30):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(4, 22)
        od.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(46, 56, 40, int(rng.uniform(8, 20))))
    ov = ov.filter(ImageFilter.GaussianBlur(2.0))
    img = Image.alpha_composite(img, ov).convert("RGB")
    rgb = np.asarray(img, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb *= (1.08 - 0.22 * (yy / h))[..., None]
    rgb *= vignette(h, w, 0.26, 2.0)[..., None]
    # Broad polished sheen from the upper-left (lacquered brass, not brushed steel).
    d_sheen = np.sqrt(((xx - 0.30 * w) / w) ** 2 + ((yy - 0.25 * h) / h) ** 2)
    rgb *= (1.0 + 0.16 * np.exp(-(d_sheen / 0.60) ** 2))[..., None]

    img = to_img(rgb)
    d = ImageDraw.Draw(img, "RGBA")
    dark = (38, 26, 12, 170)
    light = (255, 238, 200, 100)
    # Recessed center panel: slight darkening + incised border + top inner shadow.
    px0, py0, px1, py1 = 46 * SS, 40 * SS, w - 46 * SS, h - 40 * SS
    d.rectangle([px0, py0, px1, py1], fill=(24, 18, 10, 18))
    d.rectangle([px0, py0, px1, py0 + 6 * SS], fill=(16, 12, 8, 40))
    draw_engraved_line(d, [(px0, py0), (px1, py0), (px1, py1), (px0, py1), (px0, py0)], dark=dark, light=light, width=2)
    b0 = 20 * SS
    draw_engraved_line(d, [(b0, b0), (w - b0, b0), (w - b0, h - b0), (b0, h - b0), (b0, b0)], dark=dark, light=light, width=3)
    b1 = 27 * SS
    draw_engraved_line(d, [(b1, b1), (w - b1, b1), (w - b1, h - b1), (b1, h - b1), (b1, b1)],
                       dark=(38, 26, 12, 130), light=light, width=1)
    for cx, cy in [(b0 + 14 * SS, b0 + 14 * SS), (w - b0 - 14 * SS, b0 + 14 * SS),
                   (b0 + 14 * SS, h - b0 - 14 * SS), (w - b0 - 14 * SS, h - b0 - 14 * SS)]:
        r = 5 * SS
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=dark, width=2)
        d.ellipse([cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4], fill=(38, 26, 12, 150))
    for cx, cy in [(b0 + 7 * SS, b0 + 7 * SS), (w - b0 - 7 * SS, b0 + 7 * SS),
                   (b0 + 7 * SS, h - b0 - 7 * SS), (w - b0 - 7 * SS, h - b0 - 7 * SS)]:
        r = 4.5 * SS
        for k in range(10, 0, -1):
            t = k / 10.0
            rr = r * t
            shade = int(120 + 110 * (1 - t))
            d.ellipse([cx - rr - 1.5, cy - rr - 1.5, cx + rr - 1.5, cy + rr - 1.5],
                      fill=(min(255, shade + 40), min(255, int(shade * 0.85)), int(shade * 0.5), 255))
    rgb = np.asarray(img, dtype=np.float32) / 255.0
    rgb = add_grain(rgb, rng, 0.008)
    to_img(rgb).save(os.path.join(out_dir, "plaque_frame.jpg"), quality=90)
    print("plaque_frame.jpg", w, "x", h)


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    forge_desk(out_dir)
    for chart, points in enumerate(charts()):
        forge_board(out_dir, points, chart)
    forge_folio(out_dir)
    forge_plaque(out_dir)
    print("raster forge complete ->", out_dir)


if __name__ == "__main__":
    main()
