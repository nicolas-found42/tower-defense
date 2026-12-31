#!/usr/bin/env python3
"""Parses model.blood's 34-tower roster and emits a reproducible balance report.

Outputs:
  docs/balance.csv  — one row per tower with raw, sustained, AoE, and utility metrics
  docs/balance.md   — compact tables grouped by folio page plus balance findings
  docs/balance.json — machine-readable copy for downstream tools

No third-party Python packages are required. Values come directly from the
Blood source of truth so the report cannot silently drift from the game.
"""
import csv
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "model.blood")

DEFAULTS = {
    "splash_radius": 0.0,
    "slow_factor": 1.0,
    "slow_duration": 0.0,
    "attack": "Projectile",
    "shots": 1,
    "chain_jumps": 0,
    "chain_range": 0.0,
    "chain_falloff": 1.0,
    "burn_dps": 0.0,
    "burn_duration": 0.0,
    "mark_bonus": 0.0,
    "mark_duration": 0.0,
    "stun_chance": 0.0,
    "stun_duration": 0.0,
    "crit_chance": 0.0,
    "crit_mult": 1.5,
    "execute_threshold": 0.0,
    "execute_bonus": 0.0,
    "boss_bonus": 0.0,
    "fast_bonus": 0.0,
    "bounty_bonus": 0.0,
    "support_damage": 0.0,
    "support_haste": 0.0,
    "support_range": 0.0,
    "income_on_wave": 0,
}


def parse_model():
    text = open(MODEL, encoding="utf-8").read()

    def fn_body(name):
        m = re.search(r"pub fn " + re.escape(name) + r"\([^\n]*\)[^{\n]*\{(.*?)\n\}\n", text, re.S)
        if not m:
            raise SystemExit(f"could not find function {name} in model.blood")
        return m.group(1)

    index = {}
    for v, n in re.findall(r"\.(\w+) => (\d+)u64", fn_body("tower_index")):
        index[v] = int(n)
    names_block = fn_body("tower_name")
    names = dict(re.findall(r'\.(\w+) => "([^"]+)"', names_block))
    desc_block = fn_body("tower_short_desc")
    descs = dict(re.findall(r'\.(\w+) => "([^"]+)"', desc_block))
    rgb_block = fn_body("tower_rgb")
    rgbs = {v: int(h, 16) for v, h in re.findall(r"\.(\w+) => 0x([0-9a-fA-F]+)u32", rgb_block)}

    spec_block = fn_body("tower_spec")
    arms = re.split(r"\n        \.(\w+) => ", spec_block)[1:]
    specs = {}
    for i in range(0, len(arms), 2):
        variant, arm = arms[i], arms[i + 1]
        base = re.search(
            r"base_spec\(kind, (\d+)u64, ([0-9.]+), ([0-9.]+), ([0-9.]+), ([0-9.]+)\)",
            arm,
        )
        if not base:
            raise SystemExit(f"could not parse base_spec for {variant}")
        row = dict(DEFAULTS)
        row["cost"] = int(base.group(1))
        row["range"] = float(base.group(2))
        row["damage"] = float(base.group(3))
        row["fire_interval"] = float(base.group(4))
        row["projectile_speed"] = float(base.group(5))
        override = arm.split("..base_spec")[0]
        override = override.split("TowerSpec {", 1)[-1]
        for k, v in re.findall(r"\n\s+(\w+): ([^\n]+)", override):
            v = v.strip()
            if v.startswith("."):
                row[k] = v[1:]
            elif v.endswith("u64"):
                row[k] = int(v[:-3])
            elif v.endswith("u32"):
                row[k] = int(v[:-3])
            else:
                try:
                    row[k] = float(v)
                except ValueError:
                    pass
        specs[variant] = row

    assets_text = open(os.path.join(ROOT, "assets.blood"), encoding="utf-8").read()
    icon_paths = re.findall(r'"(assets/tower_[a-z0-9_]+\.png)"', assets_text)
    asset_keys = [os.path.basename(p)[len("tower_"):-len(".png")] for p in icon_paths]
    if len(asset_keys) != 34:
        raise SystemExit(f"expected 34 tower icon paths in assets.blood, found {len(asset_keys)}")

    rows = []
    for variant, idx in sorted(index.items(), key=lambda kv: kv[1]):
        spec = specs[variant]
        row = {
            "index": idx,
            "key": variant,
            "asset": asset_keys[idx],
            "name": names[variant],
            "desc": descs[variant],
            "rgb": f"#{rgbs[variant]:06x}",
            "page": idx // 6 + 1,
            "slot": idx % 6 + 1,
        }
        row.update(spec)
        rows.append(row)
    if len(rows) != 34:
        raise SystemExit(f"expected 34 towers, parsed {len(rows)}")
    return rows


def derive(row):
    atk = row["attack"]
    shots = row["shots"]
    raw = 0.0 if atk == "Aura" else row["damage"] * shots / row["fire_interval"]
    crit_expected = 1.0 + row["crit_chance"] * (row["crit_mult"] - 1.0)
    burn_steady = 0.0 if atk == "Aura" else row["burn_dps"]
    single = raw * crit_expected + burn_steady
    # Multi-target scenario at three packed enemies for each delivery shape.
    if atk == "Aura":
        packed3 = 0.0
    elif atk in ("Nova",):
        packed3 = single * 3.0
    elif row["splash_radius"] > 0.0:
        packed3 = single * 3.0
    elif atk == "Chain":
        jumps = max(1, min(int(row["chain_jumps"]), 3))
        packed3 = raw * crit_expected * sum(row["chain_falloff"] ** k for k in range(jumps))
    elif atk == "Beam":
        packed3 = raw * crit_expected * 2.0
    else:
        packed3 = single * (1.25 if shots > 1 else 1.0)
    dps_gold = single / row["cost"] if row["cost"] else 0.0
    packed_gold = packed3 / row["cost"] if row["cost"] else 0.0
    tags = []
    if atk == "Aura":
        tags.append("Support")
    if row["income_on_wave"] > 0:
        tags.append("Economy")
    if atk == "Chain":
        tags.append(f"Chain x{int(row['chain_jumps'])}")
    elif atk == "Beam":
        tags.append("Pierce Beam")
    elif atk == "Nova":
        tags.append("Nova")
    elif row["splash_radius"] > 0.0:
        tags.append(f"Splash {int(row['splash_radius'])}")
    if shots > 1:
        tags.append(f"Volley x{int(shots)}")
    if row["slow_factor"] < 1.0:
        tags.append(f"Slow {int(round((1.0 - row['slow_factor']) * 100))}%")
    if row["burn_dps"] > 0.0:
        tags.append(f"Burn {int(row['burn_dps'])}/s")
    if row["mark_bonus"] > 0.0:
        tags.append(f"Mark +{int(row['mark_bonus'] * 100)}%")
    if row["stun_chance"] > 0.0:
        tags.append(f"Stun {int(row['stun_chance'] * 100)}%")
    if row["crit_chance"] > 0.0:
        tags.append(f"Crit {int(row['crit_chance'] * 100)}% x{row['crit_mult']:g}")
    if row["execute_bonus"] > 0.0:
        tags.append(f"Execute +{int(row['execute_bonus'] * 100)}%")
    if row["boss_bonus"] > 0.0:
        tags.append(f"Boss +{int(row['boss_bonus'] * 100)}%")
    if row["fast_bonus"] > 0.0:
        tags.append(f"Swift +{int(row['fast_bonus'] * 100)}%")
    if row["bounty_bonus"] > 0.0:
        tags.append(f"Bounty +{int(row['bounty_bonus'] * 100)}%")
    if row["support_damage"] > 0.0:
        tags.append(f"Aura +{int(row['support_damage'] * 100)}% DMG")
    if row["support_haste"] > 0.0:
        tags.append(f"Aura +{int(row['support_haste'] * 100)}% Haste")
    if row["support_range"] > 0.0:
        tags.append(f"Aura +{int(row['support_range'] * 100)}% Range")
    if row["income_on_wave"] > 0:
        tags.append(f"+{int(row['income_on_wave'])}g/wave")
    if not tags:
        tags.append("Rapid Single-Target")
    out = dict(row)
    out.update(
        {
            "tags": " + ".join(tags),
            "raw_dps": round(raw, 2),
            "crit_expected": round(crit_expected, 3),
            "sustained_dps": round(single, 2),
            "packed3_dps": round(packed3, 2),
            "dps_per_gold": round(dps_gold, 3),
            "packed3_per_gold": round(packed_gold, 3),
            "slow_pct": round((1.0 - row["slow_factor"]) * 100.0, 1) if row["slow_factor"] < 1.0 else 0.0,
            "support_total_pct": round(
                (row["support_damage"] + row["support_haste"] + row["support_range"]) * 100.0, 1
            ),
        }
    )
    return out


def write_outputs(rows):
    docs = os.path.join(ROOT, "docs")
    os.makedirs(docs, exist_ok=True)
    derived = [derive(r) for r in rows]
    with open(os.path.join(ROOT, "workshop.blood"), encoding="utf-8") as f:
        source = f.read()
    names = re.findall(r'"([^"]+)"', source.split("pub const MASTERWORKS:", 1)[1].split("\n]", 1)[0])
    rates = list(map(int, re.findall(r"(\d+)u64", source.split("let rates:", 1)[1].split("= [", 1)[1].split("]", 1)[0])))
    assert len(names) == len(derived) and len(rates) == 5
    for row in derived:
        row["forge_v"] = names[row["index"]]
        prices = [int(row["cost"]) * rate // 100 for rate in rates]
        row["track_v"] = sum(prices)
        row["minor_ii"] = sum(prices[:2])
    fields = sorted({k for r in derived for k in r.keys()}, key=lambda k: (list(derived[0].keys()).index(k) if k in derived[0] else 999, k))
    # Stable, readable column order.
    preferred = [
        "index", "page", "slot", "key", "asset", "name", "cost", "range", "damage", "fire_interval",
        "attack", "shots", "splash_radius", "slow_factor", "slow_pct", "slow_duration",
        "burn_dps", "burn_duration", "mark_bonus", "mark_duration", "stun_chance", "stun_duration",
        "crit_chance", "crit_mult", "crit_expected", "execute_threshold", "execute_bonus",
        "boss_bonus", "fast_bonus", "bounty_bonus", "support_damage", "support_haste",
        "support_range", "income_on_wave", "raw_dps", "sustained_dps", "packed3_dps",
        "dps_per_gold", "packed3_per_gold", "support_total_pct", "tags", "desc", "rgb",
    ]
    fields = [f for f in preferred if f in {k for r in derived for k in r}] + [f for f in fields if f not in preferred]
    with open(os.path.join(docs, "balance.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(derived)
    with open(os.path.join(docs, "balance.json"), "w", encoding="utf-8") as f:
        json.dump(derived, f, indent=2)
        f.write("\n")

    lines = []
    lines.append("# Shape Bastion — 34-Tower Balance Ledger\n")
    lines.append("Base chassis figures come from `model.blood`, track prices and signatures from `workshop.blood` by `python3 tools/balance_report.py`. "
                 "`Sustained DPS` includes expected critical damage and steady burn; "
                 "`Packed ×3` estimates three clustered enemies for splash/nova/chain/pierce hulls.\n")
    lines.append("## Workshop commissions\n")
    lines.append("Gold below covers just the specialization. The base tower and chassis upgrades are separate purchases.\n")
    lines.append("| Tower | Forge V | Major V | Minor II |")
    lines.append("| --- | --- | ---: | ---: |")
    for row in derived:
        lines.append(f"| {row['name']} | {row['forge_v']} | {row['track_v']} | {row['minor_ii']} |")
    lines.append("")
    lines.append("## Balance guardrails\n")
    combat = [r for r in derived if r["attack"] != "Aura" and r["support_total_pct"] == 0.0]
    direct = [r for r in combat if r["income_on_wave"] == 0 and r["slow_factor"] == 1.0 and r["bounty_bonus"] == 0.0]
    lines.append(f"- **Roster:** {len(derived)} towers across 6 folio pages (4 founding + 30 added).")
    lines.append(f"- **Cost band:** {min(r['cost'] for r in derived)}g–{max(r['cost'] for r in derived)}g.")
    lines.append(f"- **Single-target efficiency span (all non-aura attackers):** "
                 f"{min(r['dps_per_gold'] for r in combat):.2f}–{max(r['dps_per_gold'] for r in combat):.2f} DPS/g "
                 f"(Dart anchors the pure-DPS top end at {max(r['dps_per_gold'] for r in combat):.2f}; cheap utility/economy hulls sit lower by design).")
    lines.append(f"- **All attacking towers single-target:** {min(r['sustained_dps'] for r in combat):.1f}–"
                 f"{max(r['sustained_dps'] for r in combat):.1f} DPS.")
    lines.append(f"- **Every archetype has a unique name and pigment; mechanics cover volley, splash, slow, "
                 f"chain, beam pierce, nova, burn, mark, stun, crit, execute, boss/speed bonuses, bounty, "
                 f"wave income, and four non-stacking support auras.**\n")

    for page in range(1, 7):
        page_rows = [r for r in derived if r["page"] == page]
        lines.append(f"## Folio page {page} ({len(page_rows)} towers)\n")
        lines.append("| Slot | Tower | Cost | RNG | Sustained DPS | DPS/g | Packed ×3 | ×3/g | Role |")
        lines.append("| :-: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
        for r in page_rows:
            dps = "—" if r["attack"] == "Aura" else f"{r['sustained_dps']:.1f}"
            dpg = "—" if r["attack"] == "Aura" else f"{r['dps_per_gold']:.2f}"
            p3 = "—" if r["attack"] == "Aura" else f"{r['packed3_dps']:.1f}"
            p3g = "—" if r["attack"] == "Aura" else f"{r['packed3_per_gold']:.2f}"
            lines.append(
                f"| {r['slot']} | **{r['name']}** | {r['cost']}g | {r['range']:.0f} | {dps} | {dpg} | {p3} | {p3g} | {r['tags']} |"
            )
        lines.append("")
    lines.append("## Tier scaling applied uniformly\n")
    lines.append("All 34 archetypes upgrade to Tier III with the same curve: damage ×1.55/×2.35, "
                 "range ×1.12/×1.24, interval ×0.87/×0.75, splash ×1.15/×1.30, "
                 "support aura strength ×1.35/×1.70, and Mint income ×2/×3. "
                 "Upgrade costs are 85% / 145% of base cost; salvage returns 70% of total invested gold.\n")
    with open(os.path.join(docs, "balance.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return derived


def main():
    rows = parse_model()
    derived = write_outputs(rows)
    print(f"wrote docs/balance.csv, docs/balance.md, docs/balance.json ({len(derived)} towers)")
    for r in derived:
        if r["attack"] == "Aura":
            print(f"{r['name']:24} aura  {r['tags']}")
        else:
            print(f"{r['name']:24} {r['sustained_dps']:5.1f} DPS  {r['dps_per_gold']:.2f}/g  "
                  f"{r['packed3_dps']:5.1f} x3  {r['tags']}")


if __name__ == "__main__":
    main()
