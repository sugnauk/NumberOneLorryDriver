# Level format

Levels are JSON. The campaign index is `levels/campaign.json`, which lists
chapters; each chapter file (`levels/chNN.json`) holds `{"levels": [...]}`.
The level editor (Workshop) reads and writes the same format.

```json
{
  "title": "Mind the Gap",
  "map": ["#######",
          "#.....#",
          "#..*..D",
          "#.....#",
          "#######"],
  "inspectors": [{"name": "rookie", "at": [1, 2], "dir": 0,
                  "program": ["F", "F", "R"], "period": 1, "offset": 0}],
  "pieces": [{"shape": [[0, 0], [1, 0]]},
             {"shape": [[0, 0]], "kind": "arrow", "dir": 1},
             {"shape": [[0, 0]], "fixed": true, "at": [4, 3]}],
  "solution": [{"x": 2, "y": 1, "rot": 0, "layer": 0},
               {"x": 4, "y": 1, "rot": 0, "layer": 0}],
  "turns": 30,
  "goals": {"exact_turns": 0, "sync_exit": false, "stacking": false},
  "par": 12,
  "intro": "Line spoken by the inspector before the level.",
  "outro": "Line after a win.",
  "hint": "Optional hint."
}
```

## Map characters

| Char | Tile |
|---|---|
| `#` or space | wall |
| `.` | floor |
| `D` | door |
| `*` | seal |
| `>` `v` `<` `^` | conveyor belt moving east / south / west / north |
| `@` / `&` | clockwise / anticlockwise turntable |
| `=` | raised deck (one layer high) |
| `a`–`h` | pressure plate of group a–h |
| `A`–`H` | gate opened by plates of the same letter |
| `1`–`9` | delivery bay |
| `%` | magnet plate (pulls magnetic crates) |

## Inspectors

`name` picks the character (rookie, jobsworth, perfectionist, veteran,
manager, chief, algorithm, or `dog` for a sniffer dog). `at` is the start tile, `dir` 0–3 is east, south,
west, north. `program` is a list of instruction codes (see RULES.md).
`period` (default 1) makes the inspector act every N turns, starting on turn
`offset + 1`.

`shifts` (optional) lists later inspection rounds of the same arrangement:
`"shifts": [{"inspectors": [...]}, ...]`. Each round must have the same
number of inspectors with the same names, in the same order; their start
tiles, facings, programmes and rhythms may differ. See RULES.md, Shifts.

## Pieces

`shape` lists cells relative to the piece's origin. `kind` defaults to
`crate`; other kinds are `arrow` (`dir`), `phase` (`phase` 0 or 1), `toggle`
(`group` letter), `wheel`, `parcel` (optional `deliver` bay number),
`crystal`, `clock`, `tall`, `magnet`, `contraband` (optional `label` names the goods). A piece with `"fixed": true` and `"at"` is part
of the trailer and is not in the player's hold.

## Solution and metadata

`solution` lists a placement for each movable piece, in order:
`x`, `y` (origin), `rot` (quarter turns clockwise) and `layer`. Every campaign
level ships a reference solution, and the test suite checks that it wins.
`par` is the fewest turns the solver found; finishing within par earns the
optional "Clockwork" rating. `turns` is the shift length.
