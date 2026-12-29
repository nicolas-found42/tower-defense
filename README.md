# Shape Bastion

A geometric tower defense game written entirely in [Blood](https://blood-lang.org) (`v0.0.26`), styled as a tactile **Cartographer's War-Table** (archival cotton-rag vellum, carved basalt track trench, smoked-walnut drafting desk, machined brass octagonal tower medallions, and editorial typography) with **zero AI image generation**.

The armory now fields **34 distinct towers** — the four founding archetypes plus **30 new additions** — across a **six-page Armament Folio** with balanced roles, twelve distinct combat mechanics, support auras, crowd control, marks, and an economy tower.

All static textures, survey blueprints, medallions, plaques, fonts, balance ledgers, blueprints, compendiums, reels, and video evidence are authored by reproducible pipelines in `tools/` using **Storytold Craft suite** programs (`VectorCraft`, `PhotoCraft`, `CADCraft`, `MaterialCraft`, `GridCraft`, `FigCraft`, `PDFCraft`, `LightCraft`, `AniCraft`, `SoundCraft`, `FilmCraft`) plus OFL `craft-fonts` and deterministic Python/numpy bases. Dynamic entities and effects render natively on the GPU via Blood's first-party `ui` (`View.image` + `View.tris` + `View.canvas`) and `image` packages.

## Gameplay

Defend the **Octagon Nexus** across **10 escalating waves** (`I`–`X`, with Star Boss encounters on Waves `V` and `X`) along a winding 16×10 cartographic survey grid (`A–P`, `01–10`).

### Armament Folio — 34 Towers on 6 Pages

Open the folio to page with the header `<` / `>` buttons or **`[`** / **`]`**. Digits **`1`–`6`** arm the slot on the *visible* page (`01`–`06`); the first page keeps the four founders on keys `1`–`4` and adds the first two new towers on `5`–`6`. Each tower upgrades to **Tier III** (`U`), cycles **FIRST / STRONGEST / CLOSEST** priority, and salvages (`S`) for a **70%** treasury refund.

| Page · Slot | Tower | Cost | Role & mechanic |
| :-: | --- | ---: | --- |
| 1·01 | **Triangle Dart** | 50g | Rapid single-target kinetic shards (`RNG 145`) |
| 1·02 | **Square Cannon** | 85g | Heavy splash mortar (`AOE 68`) |
| 1·03 | **Hexagon Frost** | 75g | Cryo splash that slows (`48%`, `2.4s`) |
| 1·04 | **Diamond Sniper** | 110g | Long-range instant piercing rail (`RNG 265`) |
| 1·05 | **Circle Repeater** | 65g | Three-shard volley (`×3` shots, spreads across targets) |
| 1·06 | **Chevron Chaser** | 52g | Fast pursuit bolts, `+55%` vs swift shapes (Circle/Triangle) |
| 2·01 | **Pentagon Pulse** | 80g | Instant radial nova pulse (`RNG 105`) |
| 2·02 | **Hexagram Hive** | 104g | Four mini-splash shards (`AOE 28` each) |
| 2·03 | **Heptagon Hammer** | 118g | Concussive mortar (`AOE 86`, `35%` stun chance) |
| 2·04 | **Octagon Obelisk** | 80g | Support aura: `+18%` damage to towers in range |
| 2·05 | **Nonagon Needle** | 88g | Precision needle, `25%` crit for `×2.0` |
| 2·06 | **Decagon Dynamo** | 122g | Chain lightning across `4` targets (`72%` falloff) |
| 3·01 | **Star Pentagram** | 108g | Piercing mark beam (`+18%` team damage on marked targets) |
| 3·02 | **Cross Cardinal** | 78g | Support aura: `+15%` fire haste to nearby towers |
| 3·03 | **Crescent Reaper** | 86g | Execute finisher: `+90%` damage below `35%` health |
| 3·04 | **Trapezoid Tar** | 72g | Tar splash (`AOE 62`) with heavy `58%` slow for `2.8s` |
| 3·05 | **Rhombus Ricochet** | 94g | Chain arc across `3` targets with no falloff |
| 3·06 | **Parallelogram Piercer** | 90g | Rapid short-range piercing rail (`RNG 178`) |
| 4·01 | **Arrow Ballista** | 112g | Long-range bolt, `+65%` vs Star Bosses |
| 4·02 | **Oval Overwatch** | 96g | Long-range spotter that marks targets (`+20%`) |
| 4·03 | **Teardrop Toxin** | 62g | Toxin bolts with lingering burn (`20 dps` for `4s`) |
| 4·04 | **Spiral Vortex** | 105g | Radial gravity nova that slows (`54%`) in radius |
| 4·05 | **Ring Compass** | 72g | Support aura: `+22%` range to nearby attack towers |
| 4·06 | **Shield Aegis** | 118g | Combined command aura: `+12%` damage and `+9%` haste |
| 5·01 | **Hendecagon Hydra** | 150g | Six-target chain lightning barrage (`80%` falloff) |
| 5·02 | **Dodecagon Dirge** | 155g | Wide tolling nova (`RNG 140`) with `38%` slow |
| 5·03 | **Heptagram Hail** | 108g | Freezing mortar (`AOE 60`): `45%` slow + `25%` stun |
| 5·04 | **Octagram Overdrive** | 168g | Premium rapid projector, `20%` crit for `×2.2` |
| 5·05 | **Enneagram Echo** | 134g | Twin splash echoes (`AOE 38` each) |
| 5·06 | **Decagram Doom** | 145g | Long piercing siege beam, `+30%` vs Star Bosses |
| 6·01 | **Quatrefoil Mint** | 100g | Economy: issues `+20g` at every wave clear (tier scales income) |
| 6·02 | **Semicircle Scald** | 102g | Burning oil splash (`AOE 44`, `14 dps` burn) |
| 6·03 | **Lozenge Larcenist** | 78g | Finisher that adds `+50%` bounty gold on its kills |
| 6·04 | **Crown Cataclysm** | 200g | Premium storm nova with burn (`18 dps`) and slow |

**Squad-building notes**

- Support auras do **not** stack; the strongest single aura of each type applies. `Shield Aegis` compresses a weaker damage + haste pair into one tower slot.
- Upgrades follow one uniform curve: damage `×1.55 / ×2.35`, range `×1.12 / ×1.24`, interval `×0.87 / ×0.75`, splash `×1.15 / ×1.30`; support auras scale `×1.35 / ×1.70` and Mint income `×2 / ×3` (upgrade costs `85% / 145%` of base).
- Burn, slow, stun, mark, crit, execute, boss/speed bonuses, multi-shot volleys, bouncing chains, and nova pulses are all simulated deterministically in `sim.blood`; see [Balance ledger](#balance-evidence-and-tooling) for the full numbers.

### Enemy Shapes

- **Circle Scout** — fast terracotta runner
- **Square Grunt** — balanced burnt-sienna trooper
- **Triangle Swarm** — rapid ochre-gold pack attackers
- **Pentagon Tank** — high-HP royal-plum bruiser
- **Star Boss** — 8-point carmine-and-gold boss arriving on Waves `V` and `X`

## Controls

- **Left-click** survey sector: deploy armed tower (or open Field Dossier for an existing tower)
- **Right-click** / `Esc`: clear selection
- `1`–`6`: arm tower slot on the visible folio page
- `[` / `]` (or header `<` / `>`): previous / next folio page
- `Space`: launch next wave (or hold/resume mid-wave)
- `F`: toggle `1X` / `2X` simulation tempo
- `P`: hold / resume
- `A`: toggle auto-dispatch
- `U`: upgrade selected tower
- `S` / `Backspace`: salvage selected tower
- `R`: reset / new campaign
- `Q`: quit

## Build, Test, and Run

Requires [Blood `0.0.26`](https://blood-lang.org) (and Xcode Command Line Tools 16.3+ on macOS, or `ui` platform prerequisites on Linux/Windows).

```sh
# Typecheck, lint, and run all simulation + headless UI tests (16 tests)
blood check
blood lint
blood test

# Run the native GPU game window
blood run

# Build a standalone executable
blood build tower_defense.main -o shape-bastion
./shape-bastion

# Background-safe headless GPU capture modes (Metal / wgpu / D3D12 offscreen readback)
./shape-bastion --headless-demo ./out-shots   # 6 Retina screenshots incl. folio page 6
./shape-bastion --headless-video ./out-frames # 300 frames (10s) gameplay capture
```

If `blood` is not on your `PATH`, use `~/.blood/bin/blood` or add `~/.blood/bin` to `PATH`.

## Balance, Evidence, and Tooling

All numbers come from `model.blood`; the report generator parses the actual Blood source so code and documentation cannot drift.

| Artifact | Producer | Contents |
| --- | --- | --- |
| [`docs/balance.md`](docs/balance.md), [`docs/balance.csv`](docs/balance.csv), [`docs/balance.json`](docs/balance.json) | `tools/balance_report.py` | Per-tower costs, ranges, sustained DPS, AoE estimates, utility tags, balance guardrails, tier curve |
| [`docs/balance.xlsx`](docs/balance.xlsx) | **GridCraft** | Styled tower table with frozen headers, formula-driven KPI summary, top-12 attacker table, bar chart; verified with `gridcraft-cli check` |
| [`docs/armament-compendium.pdf`](docs/armament-compendium.pdf) / [`.png`](docs/armament-compendium.png) / [`.figcraft`](docs/armament-compendium.figcraft) | **FigCraft** + **PDFCraft** | Print-ready 34-tower compendium poster with all VectorCraft medallions; PDFCraft validates and renders the PDF thumbnail |
| [`docs/blueprints/shape-bastion-survey.dxf`](docs/blueprints/shape-bastion-survey.dxf) / [`.svg`](docs/blueprints/shape-bastion-survey.svg) / [`.pdf`](docs/blueprints/shape-bastion-survey.pdf) | **CADCraft** | Survey blueprint of the 16×10 grid, carved track, spawn/nexus sockets and sample range arcs |
| [`docs/materials/brass_enamel.sbs`](docs/materials/brass_enamel.sbs) + `brass_enamel/*.png` | **MaterialCraft** | Cooked PBR brass-enamel material maps for the art bible |
| [`docs/evidence/armament-parade.gif`](docs/evidence/armament-parade.gif) + [`.anicraft`](docs/evidence/armament-parade.anicraft) | **AniCraft** | 136-frame armament parade reel through all 34 medallions |
| [`docs/evidence/armament-march.wav`](docs/evidence/armament-march.wav) + [`.scraft`](docs/evidence/armament-march.scraft) | **SoundCraft** | 10-second synthesized armament march backing track (normalized 48 kHz / 24-bit) |
| [`docs/evidence/after-gameplay.mp4`](docs/evidence/after-gameplay.mp4) | **FilmCraft** | 10-second H.264/AAC gameplay evidence video with sound |
| [`docs/evidence/after-open.jpg`](docs/evidence/after-open.jpg), [after-combat](docs/evidence/after-combat.jpg), [after-inspector](docs/evidence/after-inspector.jpg), [after-boss](docs/evidence/after-boss.jpg), [after-win](docs/evidence/after-win.jpg), [after-folio](docs/evidence/after-folio.jpg) | **LightCraft** | Developed Retina screenshots from the current build |
| `assets/tower_*.png`, paper/brass plates, tokens, crest | **VectorCraft** + **PhotoCraft** | 34 vector medallions + crest + tokens rasterized by VectorCraft; levels/color-balance passes by PhotoCraft |

Test coverage in `game_tests.blood` includes: roster uniqueness across 34 towers, every tower attacking or projecting a measurable aura, chain falloff vs no-falloff, burn persistence after salvage, mark/execute/boss/fast/stun/bounty bonuses, aura non-stacking + upgrades + Mint income, folio paging/hotkeys/placement/layout lint, and a **real-economy 10-wave campaign victory using a mixed roster** (starting at 175g, no gold cheats).

## Reproducible Asset Forge

```sh
# Regenerate every texture, icon and medallion in assets/ from scratch:
#   1. numpy procedural bases (walnut desk, vellum board with carved basalt trench,
#      laid-parchment folio, engraved brass plaque)
#   2. SVG icon sources (crest, 34 tower medallions, 5 enemy tokens)
#   3. Storytold VectorCraft rasterizes every SVG source to PNG
#   4. Storytold PhotoCraft grades all 34 medallions (alpha preserved) + plate passes
sh tools/forge_assets.sh assets
```

Requires `python3` with `numpy` + `Pillow`, and the Storytold Craft CLIs on `PATH`. All noise is seeded and deterministic; the board plate's grid, trench and labels are computed from the same constants as `model.blood`, so baked cartography always aligns with play.

## Reproducible Media Forge

```sh
# Regenerate balance ledger/workbook, CAD blueprint, material, poster, PDF validation,
# AniCraft parade, SoundCraft march, Blood headless captures, LightCraft stills and FilmCraft video:
sh tools/forge_media.sh
```

Requires `blood` (or `~/.blood/bin/blood`), `python3`, and Storytold CLIs:
`vectorcraft-cli`, `photocraft-cli`, `cadcraft-cli`, `materialcraft-cli`, `gridcraft-cli`, `figcraft-cli`, `pdfcraft-cli`, `lightcraft-cli`, `anicraft-cli`, `soundcraft-cli`, `filmcraft-cli` (repositories at <https://github.com/storytold>), plus `craft-fonts` in `assets/fonts/`. No AI image generation is used anywhere in the pipelines.

## Architecture

Every executable source file is pure Blood:

- `model.blood` — grid geometry, S-curve waypoints, surveyor coordinates (`A·01`–`P·10`), 34 tower specs/names/descriptions/pigments, page/slot indexing, enemy specs, wave manifests, state & `Msg`, FX records
- `sim.blood` — deterministic simulation: placement, economy (including Mint wave stipends and Larcenist bounties), targeting, projectiles/volleys, splash AoE, slows/stuns, burn DoT, marks, crits/executes/bonuses, chain lightning, piercing beams, radial novas, non-stacking support auras, and physical FX spawning
- `assets.blood` — GPU texture atlas loader (`image.decode` -> `ui.Window.upload_image`) for all 34 medallions + plates, and Storytold OFL font registration
- `shapes.blood` — key-lit 2D renderer (`View.tris` with per-vertex-color `ui.engine.tri_inst`) for the 4 founder silhouettes and a data-driven geometric hull/barrel system for the 30 additions, plus projectiles, beams, auras, status rings, health gauges, and `View.canvas` range arcs
- `view.blood` — native `pkg/ui` Cartographer's War-Table layout: masthead, ledger strip, framed vellum battlefield, six-page Armament Folio with pager/cards/Field Dossier, and Campaign Track
- `main.blood` — 60 FPS native GPU window loop plus `--headless-demo` / `--headless-video` / `--frames` CLI modes
- `game_tests.blood` — automated simulation, balance invariant, real-economy campaign, and headless `ui.Scene`/`ui.FakeShell` + `ui.lint_layout` tests
- `tools/` — reproducible asset and media forges (`forge_assets.sh`, `forge_media.sh`, and their Python drivers)
