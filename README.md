# Shape Bastion

A geometric tower defense game written entirely in [Blood](https://blood-lang.org) (`v0.0.26`), styled as a tactile **Cartographer's War-Table** (archival cotton-rag vellum, carved basalt track trench, smoked-walnut drafting desk, machined brass octagonal tower medallions, and editorial typography) with zero AI image generation.

All static visual textures, survey blueprints, medallions, plaques, and fonts are authored by the reproducible pipeline in `tools/` (`forge_assets.sh`): deterministic numpy/fBm procedural bases with height-map lighting, SVG icon sources rasterized by Storytold **VectorCraft**, and grading passes (levels, color balance) by Storytold **PhotoCraft**, plus OFL `craft-fonts` (Source Serif 4, Figtree, Liberation Mono, **Playfair Display**). Dynamic entities and effects are rendered natively on the GPU via Blood's first-party `ui` (`View.image` + `View.tris` + `View.canvas`) and `image` packages, using per-vertex-color triangles under a single fixed key light so brass, enamel and lacquer read as lit physical objects.

## Gameplay

Defend the **Octagon Nexus** across **10 escalating waves** (`I`–`X`, with Star Boss encounters on Waves `V` and `X`) along a winding 16×10 cartographic survey grid (`A–P`, `01–10`).

### Armament Folio (Tower Shapes)

| Key | Shape | Tower | Cost | Role |
| :-: | --- | --- | :-: | --- |
| `1` | Prussian-Cobalt Triangle | **Triangle Dart** | 50g | Rapid single-target kinetic shards (`RNG 145`) |
| `2` | Ochre-Brass Square | **Square Cannon** | 85g | Heavy mortar shells with circular splash AoE (`AOE 68`) |
| `3` | Glacial-Verdigris Hexagon | **Hexagon Frost** | 75g | Chilling cryo pulses that damage and slow (`48%`) |
| `4` | Cinnabar-Vermilion Diamond | **Diamond Sniper** | 110g | Ultra-long-range instant piercing rail lance (`RNG 265`) |

Each tower upgrades up to **Tier III** (`U`), cycles **FIRST / STRONGEST / CLOSEST** targeting priorities, and salvages (`S`) for a **70%** treasury refund.

### Enemy Shapes

- **Circle Scout** — fast terracotta runner
- **Square Grunt** — balanced burnt-sienna trooper
- **Triangle Swarm** — rapid ochre-gold pack attackers
- **Pentagon Tank** — high-HP royal-plum bruiser
- **Star Boss** — 8-point carmine-and-gold boss arriving on Waves `V` and `X`

## Controls

- **Left-click** survey sector: deploy armed tower (or open Field Dossier for an existing tower)
- **Right-click** / `Esc`: clear selection
- `1`–`4`: arm tower archetype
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
# Typecheck, lint, and run all simulation + headless UI tests
blood check
blood lint
blood test

# Run the native GPU game window
blood run

# Build a standalone executable
blood build tower_defense.main -o shape-bastion
./shape-bastion

# Background-safe headless GPU capture modes (Metal / wgpu / D3D12 offscreen readback)
./shape-bastion --headless-demo ./out-shots
./shape-bastion --headless-video ./out-frames
```

## Asset Forge (reproducible, no AI image generation)

```sh
# Regenerate every texture and icon in assets/ from scratch:
#   1. numpy procedural bases (walnut desk, vellum board plate with carved
#      basalt trench, laid-parchment folio, engraved brass plaque)
#   2. SVG icon sources (crest, 4 tower medallions, 5 enemy tokens)
#   3. Storytold VectorCraft rasterizes the SVG sources to PNG
#   4. Storytold PhotoCraft applies levels + color-balance grading passes
sh tools/forge_assets.sh assets
```

Requires `python3` with `numpy` + `Pillow`, and the Storytold Craft CLIs
(`vectorcraft-cli`, `photocraft-cli`) on `PATH`. All noise is seeded and
deterministic; the board plate's grid, trench and labels are computed from the
same constants as `model.blood`, so baked cartography always aligns with play.

## Architecture

Every executable source file is pure Blood:

- `model.blood` — grid geometry, S-curve waypoints, surveyor coordinates (`A·01`–`P·10`), tower/enemy specs, wave manifests, shared pigment constants, state & `Msg`, FX records (beams, rings, shards, sparks, smoke, decals, flashes)
- `sim.blood` — deterministic simulation (deployment, economy, targeting, projectiles, splash AoE, frost slow, sniper rail beams, kill attribution) plus physical FX spawning: muzzle flashes, gravity sparks, rising smoke, persistent scorch/frost/ink decals
- `assets.blood` — GPU texture atlas loader (`image.decode` -> `ui.Window.upload_image`) and Storytold OFL font registration (`ui.Window.font`) with procedural fallback
- `shapes.blood` — key-lit 2D renderer (`View.tris` with per-vertex-color `ui.engine.tri_inst`): Lambert + specular rim shading under one fixed upper-left light, soft radial-falloff shadows, tapered rail beams with hot cores and impact flares, soft-edged shockwave rings, engraved inset health gauges, and `View.canvas` surveyor range arcs
- `view.blood` — native `pkg/ui` Cartographer's War-Table layout: masthead, hairline-ruled tabular ledger, framed vellum battlefield, parchment Armament Folio, Field Dossier, Campaign Track (`I`–`X`), and engraved brass Victory/Breached plaque
- `main.blood` — 60 FPS native GPU window loop plus `--headless-demo` / `--headless-video` / `--frames` CLI modes
- `game_tests.blood` — 8 automated unit, 10-wave victory, coordinate/atlas-preservation, and headless `ui.Scene`/`ui.FakeShell` + `ui.lint_layout` integration tests
- `tools/forge_assets.py` — deterministic numpy/Pillow texture forge (seeded fBm, height-map lighting, cartographic linework)
- `tools/forge_vector.py` — SVG sources for the crest, medallions and tokens
- `tools/forge_assets.sh` — pipeline driver (numpy bases -> VectorCraft raster -> PhotoCraft grading)
- `assets/` — crafted non-AI textures & medallions (`board_plate.jpg`, `desk_bg.jpg`, `folio_bg.jpg`, `plaque_frame.jpg`, `emblem_crest.png`, `tower_*.png`, `enemy_*.png`) plus OFL `craft-fonts` (`SourceSerif4-Bold.ttf`, `Figtree-SemiBold.ttf`, `LiberationMono-Bold.ttf`, `PlayfairDisplay.ttf`)
