# Number One Lorry Driver

A 2.5D packing puzzle about clockwork inspectors. Load differently shaped
cargo into a trailer. Then watch: deterministic inspectors walk looping
programmes through whatever gaps you left. Every gap you leave is their route.

Play in the browser: https://sugnauk.github.io/NumberOneLorryDriver/
(deployed by CI from the `main` branch).

Built with **Godot 4.6.2** (GDScript, Compatibility renderer) for the web and
Windows.

## How to play

* Pick cargo from the hold (click, or number keys), rotate it (**R**, right
  click on the board, or the Rotate button), and click or drag it onto the
  trailer. Right click or **Delete** returns a piece to the hold; **Z** undoes.
  Click a loaded crate for a Rotate / Put back bar beside it, or drag it to
  move it. Undo and Clear all sit right under the crates in the hold.
* Read the inspector's programme on the left. Press **Space** (Begin
  inspection) to run it.
* During playback: pause, step forwards and back, change speed, restart, or
  go back to editing. A failure says exactly which rule was broken and on
  which turn, and can jump straight to that turn.
* Camera: **V** rotates the view, **T** toggles the top-down view, **+/-**
  zoom. **H** (or the Hint button) shows a clue, and if you're
  still stuck it can load one piece where it belongs; each press reveals one more.
  Hinted pieces are locked in: undo and Clear all leave them be. Everything works with mouse, keyboard or touch.
* On phones and tablets: drag a crate card onto the trailer and it lands where
  you let go (it rides just above your finger so you can see it). The ⟳ on a
  card turns it before you drag it out. A Rotate /
  Put back bar then appears beside it; tap any loaded crate to bring the bar
  back, or drag it to move it. Undo and Clear all (press twice) sit under the
  crates. Pinch to zoom and drag with two fingers to pan. The layout
  rearranges itself for portrait screens.

The full rules and the exact order a turn is resolved in are in
[docs/RULES.md](docs/RULES.md).

## Project layout

| Path | Contents |
|---|---|
| `src/sim/` | Headless simulation: level parsing, the turn resolver, the solver, campaign loading. No rendering code. |
| `src/game/` | Presentation: 3D board, camera, play screen, audio, save data, flavour text. |
| `src/ui/` | Menus and widgets. |
| `src/editor/` | The level editor (Workshop). |
| `levels/` | The campaign: `campaign.json` plus one file per chapter. Format: [docs/LEVEL_FORMAT.md](docs/LEVEL_FORMAT.md). |
| `assets/` | Generated models (`tools/blender/build_assets.py`), generated audio (`tools/audio/build_audio.py`), Barlow fonts (OFL). |
| `tools/` | Design and verification tools (solver CLI, route generator, forge). |
| `tests/` | Headless test suite and browser test. |

## Running locally

```bash
godot --path .
```

Developer options: enable **Developer tools** in Settings to unlock every
level and the Workshop (level editor) on the title screen.

### Tests

```bash
godot --headless --path . --script res://tests/run_tests.gd
```

The suite checks the level format, one scenario per rule, determinism, the
save file round trip, the lazy solver against brute force enumeration, and
every campaign level: it parses, its reference solution is a legal packing
that wins, and the solver confirms it is solvable (and agrees with `par`).

```bash
godot --headless --path . -- --smoke
```

plays every campaign level's solution through the real game UI and visits
every screen.

### Solver

```bash
godot --headless --path . --script res://tools/solve.gd -- 3-4
godot --headless --path . --script res://tools/solve.gd -- my_level.json --trace
```

reports solvability, the number of winning packings and distinct solution
classes, the minimum number of turns, the most common failure reasons, a
difficulty estimate, and an ASCII replay of a solution.

### Level editor

Title screen → Workshop (developer tools must be on). Paint tiles, draw
cargo, place and programme inspectors, set goals, simulate and step through
the inspection, run the solver (which also flags alternative solutions and
shortcuts), playtest in 3D, save to the device, and export or import JSON.

### Web export

```bash
godot --headless --path . --export-release Web build/web/index.html
node tests/browser_test.js build/web
```

The web build is single-threaded, so it needs no special server headers.

## Continuous integration

`.github/workflows/build.yml` runs on every push and pull request: install
pinned Godot 4.6.2 and export templates, import, parse-check every script,
run the tests, run the gameplay smoke test, export web and Windows builds,
verify the exported files, load the web build in headless Chromium, and
upload the builds as artifacts. Pushes to `main` additionally deploy the web
build to GitHub Pages (the repository's Pages source must be set to
"GitHub Actions").

## Credits

Design, code, models and audio generated for this project. Fonts: Barlow and
Barlow Condensed by Jeremy Tribby, SIL Open Font License (see
`assets/fonts/LICENSE.md`). All inspection rules are fictional.
