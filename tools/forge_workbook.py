#!/usr/bin/env python3
"""Builds docs/balance.xlsx from docs/balance.csv with Storytold GridCraft:
typed table styling, frozen panes, formula-driven KPI summary, top-attacker
table and a bar chart. Then verifies every formula with `gridcraft-cli check`.
"""
import csv
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")


def col_letter(idx):
    s = ""
    n = idx + 1
    while n:
        n, rem = divmod(n - 1, 26)
        s = chr(65 + rem) + s
    return s


def main():
    with open(os.path.join(DOCS, "balance.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    headers = list(rows[0].keys())
    col = {h: col_letter(i) for i, h in enumerate(headers)}
    last_col = col[headers[-1]]
    n = len(rows)
    last_row = n + 1

    cmds = []

    def cmd(cid, params):
        cmds.append({"command": cid, "params": params})

    cmd("sheet.rename", {"name": "Towers"})
    cmd("home.formatAsTable", {"range": f"A1:{last_col}{last_row}", "style": "TableStyleMedium4"})
    cmd("view.freezePanes", {"cell": "C2"})
    widths = {
        "index": 7, "page": 7, "slot": 7, "key": 17, "asset": 15, "name": 28,
        "cost": 8, "range": 8, "damage": 9, "fire_interval": 11, "attack": 12,
        "attack_kind": 12, "shots": 7, "splash_radius": 11, "tags": 46, "desc": 27,
        "sustained_dps": 13, "packed3_dps": 12, "dps_per_gold": 12, "packed3_per_gold": 13,
        "raw_dps": 10, "forge_v": 38,
    }
    for h, w in widths.items():
        if h in col:
            cmd("home.columnWidth", {"cols": f"{col[h]}:{col[h]}", "chars": w})
    cmd("home.columnWidth", {"cols": f"A:{last_col}", "chars": 11})
    for h in ("index", "page", "slot"):
        if h in col:
            cmd("home.columnWidth", {"cols": f"{col[h]}:{col[h]}", "chars": 7})
    for h in ("name", "tags", "desc", "forge_v"):
        if h in col:
            cmd("home.columnWidth", {"cols": f"{col[h]}:{col[h]}", "chars": widths[h]})
    for h in ("key", "asset"):
        if h in col:
            cmd("home.columnWidth", {"cols": f"{col[h]}:{col[h]}", "chars": widths[h]})

    # Summary sheet.
    cmd("home.insertSheet", {"name": "Summary", "before": 0})
    cmd("cell.set", {"sheet": "Summary", "cell": "A1", "input": "SHAPE BASTION · 34-TOWER BALANCE LEDGER"})
    cmd("home.fontSize", {"range": "Summary!A1:F1", "size": 18})
    cmd("home.fontColor", {"range": "Summary!A1:F1", "color": "#f2ead8"})
    cmd("home.fillColor", {"range": "Summary!A1:F1", "color": "#231d17"})
    cmd("home.columnWidth", {"cols": "Summary!A:A", "chars": 44})
    cmd("home.columnWidth", {"cols": "Summary!B:B", "chars": 19})
    cmd("home.columnWidth", {"cols": "Summary!C:C", "chars": 15})
    cmd("home.columnWidth", {"cols": "Summary!D:D", "chars": 28})
    cmd("home.columnWidth", {"cols": "Summary!E:E", "chars": 9})
    cmd("home.columnWidth", {"cols": "Summary!F:F", "chars": 16})
    cmd("home.columnWidth", {"cols": "Summary!G:G", "chars": 15})
    cmd("home.columnWidth", {"cols": "Summary!H:H", "chars": 16})

    cmd("cell.set", {"sheet": "Summary", "cell": "A3", "input": "ROSTER KPIs"})
    cmd("home.fontSize", {"range": "Summary!A3:B3", "size": 12})
    cmd("home.fontColor", {"range": "Summary!A3:B3", "color": "#f2ead8"})
    cmd("home.fillColor", {"range": "Summary!A3:B3", "color": "#7c6138"})
    cmd("cell.set", {"sheet": "Summary", "cell": "A4", "input": "Metric"})
    cmd("cell.set", {"sheet": "Summary", "cell": "B4", "input": "Value"})
    cmd("home.fillColor", {"range": "Summary!A4:B4", "color": "#e6dcc7"})

    t = "Towers"
    kpis = [
        ("Towers in roster", f"=COUNTA({t}!{col['name']}2:{col['name']}{last_row})", "0"),
        ("Founders + added towers", "4 founders + 30 added", "@"),
        ("Total roster build cost", f"=SUM({t}!{col['cost']}2:{col['cost']}{last_row})", "0"),
        ("Cheapest tower (gold)", f"=MIN({t}!{col['cost']}2:{col['cost']}{last_row})", "0"),
        ("Priciest tower (gold)", f"=MAX({t}!{col['cost']}2:{col['cost']}{last_row})", "0"),
        ("Attack towers", f'=COUNTIF({t}!{col["attack"]}2:{col["attack"]}{last_row},"<>Aura")', "0"),
        ("Support aura towers", f'=COUNTIF({t}!{col["attack"]}2:{col["attack"]}{last_row},"Aura")', "0"),
        ("Economy towers", f'=COUNTIF({t}!{col["income_on_wave"]}2:{col["income_on_wave"]}{last_row},">0")', "0"),
        ("Average sustained DPS (attackers)", f'=AVERAGEIF({t}!{col["attack"]}2:{col["attack"]}{last_row},"<>Aura",{t}!{col["sustained_dps"]}2:{col["sustained_dps"]}{last_row})', "0.00"),
        ("Best sustained DPS per gold", f"=MAX({t}!{col['dps_per_gold']}2:{col['dps_per_gold']}{last_row})", "0.00"),
        ("Mean packed x3 DPS per gold (attackers)", f'=AVERAGEIF({t}!{col["attack"]}2:{col["attack"]}{last_row},"<>Aura",{t}!{col["packed3_per_gold"]}2:{col["packed3_per_gold"]}{last_row})', "0.00"),
    ]
    for i, (label, formula, numfmt) in enumerate(kpis):
        r = 5 + i
        cmd("cell.set", {"sheet": "Summary", "cell": f"A{r}", "input": label})
        cmd("cell.set", {"sheet": "Summary", "cell": f"B{r}", "input": formula})
        if numfmt != "@":
            cmd("home.numberFormat", {"range": f"Summary!B{r}", "code": numfmt})
    cmd("home.borders", {"range": "Summary!A4:B15", "preset": "insideHorizontal", "style": "thin", "color": "#d8ccb7"})

    # Top 12 attackers by packed x3 efficiency for a clean bar chart.
    attackers = [r for r in rows if r["attack"] != "Aura"]
    top = sorted(attackers, key=lambda r: float(r["packed3_per_gold"]), reverse=True)[:12]
    cmd("cell.set", {"sheet": "Summary", "cell": "D3", "input": "TOP 12 ATTACKERS · PACKED ×3 DPS PER GOLD"})
    cmd("home.fontSize", {"range": "Summary!D3:H3", "size": 12})
    cmd("home.fontColor", {"range": "Summary!D3:H3", "color": "#f2ead8"})
    cmd("home.fillColor", {"range": "Summary!D3:H3", "color": "#7c6138"})
    for c, title in zip("DEFGH", ["Tower", "Cost", "Sustained DPS", "Packed ×3 DPS", "Packed ×3 / gold"]):
        cmd("cell.set", {"sheet": "Summary", "cell": f"{c}4", "input": title})
    cmd("home.fillColor", {"range": "Summary!D4:H4", "color": "#e6dcc7"})
    for i, r in enumerate(top):
        er = 5 + i
        vals = [r["name"], int(float(r["cost"])), float(r["sustained_dps"]), float(r["packed3_dps"]), float(r["packed3_per_gold"])]
        for c, v in zip("DEFGH", vals):
            cmd("cell.set", {"sheet": "Summary", "cell": f"{c}{er}", "input": v})
        cmd("home.numberFormat", {"range": f"Summary!G{er}", "code": "0.00"})

    # Compact label/value table for the bar chart at A18:B30.
    cmd("cell.set", {"sheet": "Summary", "cell": "A18", "input": "Tower"})
    cmd("cell.set", {"sheet": "Summary", "cell": "B18", "input": "Packed ×3 / gold"})
    cmd("home.fillColor", {"range": "Summary!A18:B18", "color": "#e6dcc7"})
    for i, r in enumerate(top):
        er = 19 + i
        cmd("cell.set", {"sheet": "Summary", "cell": f"A{er}", "input": r["name"]})
        cmd("cell.set", {"sheet": "Summary", "cell": f"B{er}", "input": float(r["packed3_per_gold"])})
        cmd("home.numberFormat", {"range": f"Summary!B{er}", "code": "0.00"})
    cmd("insert.chart", {"range": "Summary!A18:B30", "type": "bar", "subtype": "clustered", "title": "Top attackers · packed ×3 DPS per gold", "at": "D18", "width": 600, "height": 380})

    # Ensure Summary is the active sheet in the saved workbook.
    cmd("sheet.activate", {"sheet": "Summary"})

    out_path = os.path.join(DOCS, "balance.xlsx")
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
        script_path = f.name
        for c in cmds:
            f.write(json.dumps(c) + "\n")
    try:
        subprocess.run(["gridcraft-cli", "run", "--in", os.path.join(DOCS, "balance.csv"), "--script", script_path, "--out", out_path], check=True, stdout=subprocess.DEVNULL)
    finally:
        os.unlink(script_path)
    subprocess.run(["gridcraft-cli", "check", out_path], check=True, stdout=subprocess.DEVNULL)
    print("wrote", out_path, "(formula check passed)")


if __name__ == "__main__":
    main()
