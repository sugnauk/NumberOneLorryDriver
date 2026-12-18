extends RefCounted
## Parsed, immutable description of one puzzle. Built from the JSON level format
## (see docs/LEVEL_FORMAT.md). Pure data: no rendering, no scene tree.

const DIRS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]
const DIR_NAMES = ["east", "south", "west", "north"]

# Tile codes
const WALL = 0
const FLOOR = 1
const DOOR = 2
const SEAL = 3
const BELT = 4
const SPIN_CW = 5
const SPIN_CCW = 6
const PLATE = 7
const GATE = 8
const DECK = 9
const PAD = 10
const MAGNET = 11

const KINDS = ["crate", "arrow", "phase", "toggle", "wheel", "parcel", "crystal", "clock", "tall", "magnet", "contraband"]
const INSTRUCTIONS = ["F", "B", "L", "R", "U", "W", "D", "S", "C", "X"]
const MAX_LAYERS = 3  # cargo layers 0..1, inspector may stand at height 2

var id := ""
var chapter := 1
var title := ""
var source: Dictionary = {}
var w := 0
var h := 0
var tiles := PackedByteArray()
var tile_param := PackedInt32Array()  # belt dir, plate/gate group, pad id
var floor_h := PackedByteArray()      # 1 on raised decks
var inspectors: Array = []           # [{name, at:Vector2i, dir, program:Array[String], period, offset}]
var shifts: Array = []               # crews of successive inspections; shifts[0] == inspectors
var pieces: Array = []               # [{shape:Array[Vector2i], kind, fixed, place:{x,y,rot,layer}, dir, group, phase, deliver, height, label}]
var shapes: Array = []               # shapes[i][rot] -> Array[Vector2i] normalised
var turns := 30
var goals: Dictionary = {}
var seals: Array[Vector2i] = []
var pads: Array = []                 # [{at, id}]
var groups: Array[String] = []       # plate/gate/toggle group letters, index = group id
var errors: Array[String] = []


static func from_dict(d: Dictionary):
	var L = load("res://src/sim/level.gd").new()
	L._parse(d)
	return L


func _group_id(letter: String) -> int:
	var g := letter.to_lower()
	var i := groups.find(g)
	if i == -1:
		groups.append(g)
		i = groups.size() - 1
	return i


func _parse(d: Dictionary) -> void:
	source = d
	id = str(d.get("id", ""))
	chapter = int(d.get("chapter", 1))
	title = str(d.get("title", id))
	turns = int(d.get("turns", 30))
	goals = d.get("goals", {})
	var rows: Array = d.get("map", [])
	h = rows.size()
	w = 0
	for r in rows:
		w = maxi(w, str(r).length())
	tiles.resize(w * h)
	tile_param.resize(w * h)
	floor_h.resize(w * h)
	tiles.fill(WALL)
	tile_param.fill(-1)
	floor_h.fill(0)
	for y in range(h):
		var row := str(rows[y])
		for x in range(row.length()):
			var c := row[x]
			var i := y * w + x
			match c:
				"#", " ":
					tiles[i] = WALL
				".":
					tiles[i] = FLOOR
				"D":
					tiles[i] = DOOR
				"*":
					tiles[i] = SEAL
					seals.append(Vector2i(x, y))
				">":
					tiles[i] = BELT; tile_param[i] = 0
				"v":
					tiles[i] = BELT; tile_param[i] = 1
				"<":
					tiles[i] = BELT; tile_param[i] = 2
				"^":
					tiles[i] = BELT; tile_param[i] = 3
				"@":
					tiles[i] = SPIN_CW
				"&":
					tiles[i] = SPIN_CCW
				"=":
					tiles[i] = DECK; floor_h[i] = 1
				"%":
					tiles[i] = MAGNET
				_:
					if c >= "a" and c <= "h":
						tiles[i] = PLATE; tile_param[i] = _group_id(c)
					elif c >= "A" and c <= "H":
						tiles[i] = GATE; tile_param[i] = _group_id(c)
					elif c >= "1" and c <= "9":
						tiles[i] = PAD; tile_param[i] = int(c)
						pads.append({"at": Vector2i(x, y), "id": int(c)})
					else:
						errors.append("Unknown map character '%s' at %d,%d" % [c, x, y])
	inspectors = _parse_crew(d.get("inspectors", []))
	shifts = [inspectors]
	for sh in d.get("shifts", []):
		var crew := _parse_crew(sh.get("inspectors", []) if sh is Dictionary else [])
		if crew.size() != inspectors.size():
			errors.append("Every shift needs the same number of inspectors")
		else:
			for k in range(crew.size()):
				if crew[k].name != inspectors[k].name:
					errors.append("Shift inspectors must keep their order and names")
		shifts.append(crew)
	for p in d.get("pieces", []):
		var shape: Array[Vector2i] = []
		for c in p.get("shape", [[0, 0]]):
			shape.append(_vec(c))
		var kind := str(p.get("kind", "crate"))
		if not KINDS.has(kind):
			errors.append("Unknown cargo kind " + kind)
		var piece := {
			"shape": shape,
			"kind": kind,
			"fixed": bool(p.get("fixed", false)),
			"dir": int(p.get("dir", 0)),
			"group": _group_id(str(p.get("group", "a"))) if kind == "toggle" else -1,
			"solid_start": bool(p.get("solid", true)),
			"phase": int(p.get("phase", 0)),
			"deliver": int(p.get("deliver", 0)),
			"height": 2 if kind == "tall" else 1,
			"label": str(p.get("label", "")),
			"proxy": bool(p.get("proxy", false)),
			"place": null,
		}
		if p.has("at"):
			var a := _vec(p["at"])
			piece["place"] = {"x": a.x, "y": a.y, "rot": int(p.get("rot", 0)), "layer": int(p.get("layer", 0))}
		if piece.fixed and piece.place == null:
			errors.append("Fixed piece without position")
		pieces.append(piece)
		var rots := []
		for r in range(4):
			rots.append(rotate_shape(shape, r))
		shapes.append(rots)
	if inspectors.is_empty():
		errors.append("Level has no inspector")


func _parse_crew(list: Array) -> Array:
	var crew := []
	for insp in list:
		var prog: Array[String] = []
		for p in insp.get("program", []):
			var s := str(p)
			if not INSTRUCTIONS.has(s):
				errors.append("Unknown instruction " + s)
			prog.append(s)
		if str(insp.get("name", "")) == "dog" and prog.has("S"):
			errors.append("Sniffer dogs can't use the scanner (S)")
		if prog.is_empty():
			errors.append("Inspector without program")
			prog.append("W")
		crew.append({
			"name": str(insp.get("name", "rookie")),
			"at": _vec(insp.get("at", [0, 0])),
			"dir": int(insp.get("dir", 0)),
			"program": prog,
			"period": maxi(1, int(insp.get("period", 1))),
			"offset": int(insp.get("offset", 0)),
		})
	return crew


static func _vec(a) -> Vector2i:
	if a is Vector2i:
		return a
	return Vector2i(int(a[0]), int(a[1]))


## Rotate a polyomino clockwise r quarter turns and normalise to a (0,0) origin.
static func rotate_shape(shape: Array, r: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var minx := 1 << 20
	var miny := 1 << 20
	for c in shape:
		var v: Vector2i = c
		for _i in range(posmod(r, 4)):
			v = Vector2i(-v.y, v.x)
		out.append(v)
		minx = mini(minx, v.x)
		miny = mini(miny, v.y)
	for k in range(out.size()):
		out[k] = out[k] - Vector2i(minx, miny)
	out.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
	return out


func in_bounds(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < w and c.y < h


func tile(c: Vector2i) -> int:
	if not in_bounds(c):
		return WALL
	return tiles[c.y * w + c.x]


func param(c: Vector2i) -> int:
	return tile_param[c.y * w + c.x] if in_bounds(c) else -1


func fh(c: Vector2i) -> int:
	return floor_h[c.y * w + c.x] if in_bounds(c) else 0


## Can cargo of this piece occupy this cell at this layer (terrain only)?
func cargo_allowed(piece_index: int, c: Vector2i, layer: int) -> bool:
	var t := tile(c)
	var piece: Dictionary = pieces[piece_index]
	if layer < fh(c) or layer + int(piece.height) > 2:
		return false
	match t:
		FLOOR, PLATE, PAD, DECK:
			pass
		BELT:
			if piece.kind != "wheel" or layer != 0:
				return false
		SPIN_CW, SPIN_CCW:
			if piece.shape.size() != 1 or layer != 0:
				return false
		_:
			return false
	for crew in shifts:
		for insp in crew:
			if insp.at == c:
				return false
	return true


func movable_indices() -> Array[int]:
	var out: Array[int] = []
	for i in range(pieces.size()):
		if not pieces[i].fixed:
			out.append(i)
	return out


## Absolute arrow direction of an arrow crate at a rotation.
static func arrow_dir(piece: Dictionary, rot: int) -> int:
	return posmod(int(piece.dir) + rot, 4)


## Cells (x,y) covered by a piece at a placement.
func cells_of(piece_index: int, place: Dictionary) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var base := Vector2i(int(place.x), int(place.y))
	for off in shapes[piece_index][posmod(int(place.rot), 4)]:
		out.append(base + off)
	return out
