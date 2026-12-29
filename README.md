# Shape Bastion

A geometric tower defense game written entirely in [Blood](https://blood-lang.org) (`v0.0.26`), rendered natively on the GPU via Blood's first-party `ui` package (`View.tris` vector triangle meshes + `View.canvas` anti-aliased strokes).

## Gameplay

Defend the **Octagon Nexus** against **10 escalating waves** of geometric invaders marching down a winding 16×10 tactical grid.

### Tower Shapes

| Key | Shape | Tower | Cost | Role |
| :-: | --- | --- | :-: | --- |
| `1` | Cyan Triangle | **Triangle Dart** | 50g | Rapid single-target kinetic shards |
| `2` | Amber Square | **Square Cannon** | 85g | Heavy mortar shells with circular splash AoE |
| `3` | Ice Hexagon | **Hexagon Frost** | 75g | Chilling frost pulses that damage and slow enemies |
| `4` | Crimson Diamond | **Diamond Sniper** | 110g | Ultra-long-range instant piercing railgun beam |

Each tower can be upgraded up to **Lv.3** (`U`), switched between **First / Strongest / Closest** targeting priorities, or sold (`S`) for a **70%** gold refund.

### Enemy Shapes

- **Circle Scout** — fast coral runner
- **Square Grunt** — balanced orange-red trooper
- **Triangle Swarm** — rapid yellow-gold pack attackers
- **Pentagon Tank** — high-HP armored violet bruiser
- **Star Boss** — massive 8-point magenta boss arriving on Waves 5 and 10

## Controls

- **Left-click** dark tile: build selected tower (or select an existing tower)
- **Right-click** / `Esc`: clear selection
- `1`–`4`: select tower archetype
- `Space`: start next wave (or pause/resume mid-wave)
- `F`: toggle `1×` / `2×` simulation speed
- `P`: pause / resume
- `A`: toggle auto-wave progression
- `U`: upgrade selected tower
- `S` / `Backspace`: sell selected tower
- `R`: restart match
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

# Optional headless GPU capture modes (no window / background-safe)
./shape-bastion --headless-demo ./out-shots
./shape-bastion --headless-video ./out-frames
```

## Architecture

Every source file is pure Blood:

- `model.blood` — grid geometry, S-curve path waypoints, tower/enemy specs, wave tables, state & message types
- `sim.blood` — deterministic simulation (placement, economy, targeting, projectiles, splash AoE, frost slow, sniper beams, particles, win/loss)
- `shapes.blood` — 2D polygon/star/ring/segment mesh builder (`View.tris`) and anti-aliased range/portal accents (`View.canvas`)
- `view.blood` — native `pkg/ui` HUD, tower shop with live vector shape swatches, tower inspector, input routing, and Victory/Game Over overlays
- `main.blood` — native GPU event loop plus headless Retina PNG and 30 FPS frame-sequence capture modes
- `game_tests.blood` — unit, full 10-wave victory, and `ui.Scene`/`ui.FakeShell` + `ui.lint_layout` integration tests
