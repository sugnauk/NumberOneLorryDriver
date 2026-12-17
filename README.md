# Number One Lorry Driver

A 2.5D deterministic cargo puzzle set on a fictional clockwork inspection deck. Place command crates on sockets, activate all seals, and end exactly at EXIT without touching unstable crystals. The mechanics are deliberately fantastical rather than a simulation of real customs procedures.

## Run

Import project.godot in Godot 4.x (4.3+ compatibility renderer), then press F6/F5 with the main scene selected or run `godot --path .`. No external assets or dependencies. The isometric board is rendered as layered vector polygons, not Blender models.

Select a crate and click a socket. R rotates a two-cell footprint; Delete or right-click removes a crate. Z undoes placement. Space starts/pauses inspection, Escape returns to editing. Step forwards/backwards to review the fixed instruction loop. All crates must be placed; the final beat must land at EXIT after activating all seals. The crystal hazard is fictional. Progress is stored locally.

## Architecture

- scripts/rules.gd: deterministic rules, footprint validation, exhaustive bounded solver.
- scripts/main.gd: isometric presentation, cargo editing, playback, progress.
- data/levels.json: 20 levels (one authored tutorial plus 19 seeded, generated and reference-solver-checked puzzles). Witness and counts are development metadata.
- tests/validate.gd: verifies each witness and solution count using Godot's own rules. Run `godot --headless --path . --script tests/validate.gd`.

The reference JavaScript solver checked the level data during generation. Godot runtime and visual playtesting were not available in the authoring environment; run the headless test and open the project before release. No Steam or browser build is configured yet. A visual level editor, sound and hand-curation of puzzle difficulty are next-stage features.
