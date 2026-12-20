extends RefCounted
## Deterministic turn resolver. Given a level and a full set of placements it
## produces the complete inspection: per-turn snapshots, events and an outcome.
## The resolution order is documented in docs/RULES.md and must not change
## without re-validating every level (tests/run_tests.gd does this).

const Level = preload("res://src/sim/level.gd")
const DIRS = Level.DIRS

var L  # Level
var record := true

# --- mutable state ---------------------------------------------------------
var turn := 0
var total_turns := 0             # turns across every shift (the par count)
var clock := 0
var frozen := 0
var place: Array = []           # per piece: {x,y,rot,layer} or null (unplaced)
var occ := PackedInt32Array()   # (layer*h + y)*w + x -> piece index or -1
var insp: Array = []            # [{x,y,h,dir,ip,gone,left,last}]
var group_solid: Array = []     # toggle group -> bool
var gate_open: Array = []       # plate/gate group -> bool
var stamped := {}               # Vector2i -> turn stamped
var scanned := {}               # piece index -> turn scanned
var touched := {}               # event types seen (for mechanic-usage checks)
var events: Array = []          # events of the current turn
var fail := ""
var fail_turn := -1
var fail_at := Vector2i(-1, -1)
var won := false
var done := false
var history: Array = []         # snapshots, history[0] = before turn 1
var has_belts := false
var has_spin := false
var has_plates := false
var has_layers := false
var has_magnets := false
var has_contraband := false
var shift := 0                  # index of the inspection round (level "shifts")
var crew: Array = []            # inspector definitions of the current shift
var start_place: Array = []     # the player's arrangement, restored for each shift
var shift_sigs: Array = []      # signatures of finished shifts
var pending_shift := false
var plates: Array[Vector2i] = []
var gates: Array[Vector2i] = []


var oracle = null              # lazy solver: answers undecided cells
var aborted := false


func _init(level, placements: Array, record_history := true, lazy_oracle = null) -> void:
	L = level
	record = record_history
	oracle = lazy_oracle
	place.resize(L.pieces.size())
	var mov: Array[int] = L.movable_indices()
	for i in range(L.pieces.size()):
		place[i] = L.pieces[i].place.duplicate() if L.pieces[i].fixed else null
	for k in range(mov.size()):
		if k < placements.size() and placements[k] != null:
			var p: Dictionary = placements[k]
			place[mov[k]] = {"x": int(p.x), "y": int(p.y), "rot": int(p.get("rot", 0)), "layer": int(p.get("layer", 0))}
	for i in range(place.size()):
		start_place.append(place[i].duplicate() if place[i] != null else null)
		has_magnets = has_magnets or (place[i] != null and L.pieces[i].kind == "magnet")
		has_contraband = has_contraband or L.pieces[i].kind == "contraband"
	crew = L.shifts[0]
	_spawn_crew()
	for y in range(L.h):
		for x in range(L.w):
			var t: int = L.tiles[y * L.w + x]
			has_belts = has_belts or t == Level.BELT
			has_spin = has_spin or t == Level.SPIN_CW or t == Level.SPIN_CCW
			has_layers = has_layers or t == Level.DECK
			if t == Level.PLATE:
				plates.append(Vector2i(x, y))
			elif t == Level.GATE:
				gates.append(Vector2i(x, y))
	has_plates = not gates.is_empty()
	for i in range(place.size()):
		if place[i] != null and (int(place[i].layer) > 0 or int(L.pieces[i].height) > 1):
			has_layers = true
	group_solid.resize(L.groups.size())
	gate_open.resize(L.groups.size())
	group_solid.fill(true)
	_reset_board()
	_sniff()
	if aborted:
		done = true
	if record:
		history.append(snapshot())


# --- placement validation --------------------------------------------------

## Returns "" when every piece is legally placed, otherwise a readable reason.
static func validate(level, placements: Array, require_all := true) -> String:
	var mov: Array[int] = level.movable_indices()
	var used := {}
	var all_place: Array = []
	all_place.resize(level.pieces.size())
	for i in range(level.pieces.size()):
		if level.pieces[i].fixed:
			all_place[i] = level.pieces[i].place
	for k in range(mov.size()):
		all_place[mov[k]] = placements[k] if k < placements.size() else null
	for i in range(level.pieces.size()):
		var p = all_place[i]
		if p == null:
			if require_all:
				return "Every piece of cargo must be loaded."
			continue
		var piece: Dictionary = level.pieces[i]
		var layer := int(p.get("layer", 0))
		for c in level.cells_of(i, p):
			if not level.cargo_allowed(i, c, layer):
				return "%s cannot go there." % _piece_name(piece)
			for l in range(layer, layer + int(piece.height)):
				var key := Vector3i(c.x, c.y, l)
				if used.has(key):
					return "Cargo cannot overlap."
				used[key] = i
	# support: anything above its floor must rest on cargo underneath every cell
	for i in range(level.pieces.size()):
		var p = all_place[i]
		if p == null:
			continue
		var layer := int(p.get("layer", 0))
		for c in level.cells_of(i, p):
			if layer > level.fh(c) and not used.has(Vector3i(c.x, c.y, layer - 1)):
				return "Stacked cargo needs support under every corner."
	return ""


static func _piece_name(piece: Dictionary) -> String:
	if piece.label != "":
		return piece.label
	return {"crate": "That crate", "arrow": "That decoy sign", "phase": "That ghost crate",
		"toggle": "That false bottom", "wheel": "That getaway case", "parcel": "That parcel",
		"crystal": "That crystal lab", "contraband": "That stash", "clock": "The tea trolley", "tall": "That stack",
		"magnet": "That cash safe"}.get(piece.kind, "That cargo")


# --- helpers ---------------------------------------------------------------

func _rebuild_occ() -> void:
	occ.resize(L.w * L.h * Level.MAX_LAYERS)
	occ.fill(-1)
	for i in range(place.size()):
		var p = place[i]
		if p == null or L.pieces[i].proxy:
			continue
		var hgt := int(L.pieces[i].height)
		for c in L.cells_of(i, p):
			for l in range(int(p.layer), int(p.layer) + hgt):
				occ[(l * L.h + c.y) * L.w + c.x] = i


func piece_at(c: Vector2i, layer: int) -> int:
	if not L.in_bounds(c) or layer < 0 or layer >= Level.MAX_LAYERS:
		return -1
	var key: int = (layer * L.h + c.y) * L.w + c.x
	var v: int = occ[key]
	if v >= 0 or oracle == null:
		return v
	if oracle.virt[key] >= 0:
		return oracle.virt[key]
	if oracle.empty[key] != 0:
		return -1
	if oracle.pending < 0:
		oracle.pending = key
	aborted = true
	return -1


func is_solid(i: int) -> bool:
	var piece: Dictionary = L.pieces[i]
	match piece.kind:
		"phase":
			return posmod(clock, 2) == int(piece.phase)
		"toggle":
			return group_solid[piece.group]
	return true


func solid_piece_at(c: Vector2i, layer: int) -> int:
	var i := piece_at(c, layer)
	return i if i >= 0 and is_solid(i) else -1


func inspector_at(c: Vector2i, except := -1) -> int:
	for k in range(insp.size()):
		if k != except and not insp[k].gone and insp[k].x == c.x and insp[k].y == c.y:
			return k
	return -1


## What blocks a body at (c, layer)? Returns "" when free, "wall", "gate",
## "inspector" or "cargo".
func blocker(c: Vector2i, layer: int, me := -1) -> String:
	var t: int = L.tile(c)
	if t == Level.WALL:
		return "wall"
	if t == Level.GATE and not gate_open[L.param(c)]:
		return "gate"
	if layer < L.fh(c):
		return "wall"
	if solid_piece_at(c, layer) >= 0:
		return "cargo"
	var o := inspector_at(c, me)
	if o >= 0 and int(insp[o].h) == layer:
		return "inspector"
	if o >= 0:
		return "inspector"
	return ""


## Height a body would stand at if it were in column c at or below `layer`.
func support_height(c: Vector2i, layer: int) -> int:
	var hgt: int = L.fh(c)
	if not has_layers:
		return hgt
	for l in range(hgt, mini(layer, Level.MAX_LAYERS)):
		if solid_piece_at(c, l) >= 0:
			hgt = l + 1
	return hgt


func _ev(type: String, k: int, c: Vector2i, extra = null) -> void:
	touched[type] = true
	if not record:
		return
	if extra == null:
		extra = {}
	var e := {"type": type, "insp": k, "at": [c.x, c.y], "turn": turn}
	e.merge(extra)
	events.append(e)


func _spawn_crew() -> void:
	insp.clear()
	for d in crew:
		insp.append({"x": d.at.x, "y": d.at.y, "h": L.fh(d.at), "dir": int(d.dir), "ip": 0,
			"gone": false, "left": -1, "last": "W", "instr": ""})


func _reset_board() -> void:
	group_solid.fill(true)
	for p in L.pieces:
		if p.kind == "toggle" and not p.solid_start:
			group_solid[p.group] = false
	gate_open.fill(null)
	_rebuild_occ()
	_update_gates()


## The next inspection round starts on the same arrangement, from scratch.
func _begin_shift() -> void:
	pending_shift = false
	shift_sigs.append(signature())
	shift += 1
	crew = L.shifts[shift]
	for i in range(place.size()):
		place[i] = start_place[i].duplicate() if start_place[i] != null else null
	turn = 0
	clock = 0
	frozen = 0
	events = []  # seals stamped and parcels scanned stay done: the paperwork carries over
	done = false
	_spawn_crew()
	_reset_board()
	_sniff()
	_ev("shift", -1, Vector2i(-1, -1), {"shift": shift})


## What the smuggled goods are (fictional and silly): the piece's label,
## or a default picked from its index.
func contraband_name(i: int) -> String:
	var lbl := str(L.pieces[i].label)
	if lbl != "":
		return lbl
	var goods := ["undeclared garden gnomes", "black-market Stilton", "unlicensed bagpipes",
		"bootleg custard creams", "smuggled novelty teapots", "contraband bunting"]
	return goods[i % goods.size()]


func _fail(reason: String, c := Vector2i(-1, -1)) -> void:
	if L.shifts.size() > 1:
		reason = "Shift %d of %d — %s" % [shift + 1, L.shifts.size(), reason]
	if fail == "":
		fail = reason
		fail_turn = turn
		fail_at = c
		done = true


func _name(k: int) -> String:
	var n := str(crew[k].name)
	if n == "dog":
		return "Biscuit the sniffer dog"
	return "The " + n.capitalize()


func is_dog(k: int) -> bool:
	return str(crew[k].name) == "dog"


## Sniffer dogs smell contraband anywhere in the 3x3 square around them, at
## any height and straight through other cargo.
func _sniff() -> void:
	if not has_contraband:
		return
	for k in range(insp.size()):
		var a: Dictionary = insp[k]
		if a.gone or not is_dog(k) or done:
			continue
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var c := Vector2i(int(a.x) + dx, int(a.y) + dy)
				var t: int = L.tile(c)
				if t == Level.WALL or t == Level.DOOR or t == Level.SEAL:
					continue  # no cargo can be there (and the lazy solver must not be asked)
				for l in range(Level.MAX_LAYERS if has_layers else 1):
					var i := piece_at(c, l)
					if aborted:
						return
					if i >= 0 and L.pieces[i].kind == "contraband":
						_ev("sniffed", k, c, {"piece": i})
						_fail("Turn %d: Biscuit the sniffer dog smelled the %s. Caught red-handed." % [turn, contraband_name(i)], c)
						return


# --- inspector actions -----------------------------------------------------

func _bump(k: int, c: Vector2i, layer: int) -> void:
	var i := solid_piece_at(c, layer)
	if i < 0:
		_ev("bump", k, c)
		return
	var piece: Dictionary = L.pieces[i]
	match piece.kind:
		"arrow":
			insp[k].dir = Level.arrow_dir(piece, int(place[i].rot))
			_ev("arrow", k, c, {"piece": i, "dir": insp[k].dir})
		"toggle":
			var g: int = piece.group
			group_solid[g] = not group_solid[g]
			_ev("toggle", k, c, {"piece": i, "group": g})
		"crystal":
			_ev("crystal", k, c, {"piece": i})
			_fail("Turn %d: %s jostled an unstable crystal." % [turn, _name(k)], c)
		"contraband":
			_ev("caught", k, c, {"piece": i})
			_fail("Turn %d: %s bumped the crate of %s. The lid came off. Caught red-handed." % [turn, _name(k), contraband_name(i)], c)
		"clock":
			frozen = 2
			_ev("clock", k, c, {"piece": i})
		_:
			_ev("bump", k, c, {"piece": i})


func _enter(k: int, c: Vector2i) -> void:
	var a: Dictionary = insp[k]
	a.x = c.x
	a.y = c.y
	var t: int = L.tile(c)
	if int(a.h) != L.fh(c):
		return
	if t == Level.SEAL and not stamped.has(c) and not is_dog(k):
		stamped[c] = turn
		_ev("stamp", k, c)
	elif t == Level.DOOR:
		a.gone = true
		a.left = turn
		_ev("exit", k, c)
		_on_exit(k)


## One step in direction d. climb=true allows a one-level change of height.
func _step(k: int, d: int, climb := false) -> bool:
	var a: Dictionary = insp[k]
	var c := Vector2i(a.x, a.y) + DIRS[d]
	var hh: int = a.h
	var b := blocker(c, hh, k)
	if not climb:
		if b != "":
			if b == "cargo":
				_bump(k, c, hh)
			else:
				_ev("bump", k, c)
			return false
		if support_height(c, hh) != hh:
			_ev("ledge", k, c)
			return false
		_ev("move", k, c)
		_enter(k, c)
		return true
	# climbing: up onto a one-high obstacle, or down a one-high drop
	if b == "cargo" or (b == "wall" and L.tile(c) == Level.DECK and hh < L.fh(c)):
		if hh + 1 >= Level.MAX_LAYERS or blocker(c, hh + 1, k) != "" or support_height(c, hh + 1) != hh + 1:
			if b == "cargo":
				_bump(k, c, hh)
			else:
				_ev("bump", k, c)
			return false
		a.h = hh + 1
		_ev("climb", k, c)
		_enter(k, c)
		return true
	if b != "":
		_ev("bump", k, c)
		return false
	var s := support_height(c, hh)
	if s == hh - 1 or s == hh:
		a.h = s
		_ev("climb" if s != hh else "move", k, c)
		_enter(k, c)
		return true
	_ev("ledge", k, c)
	return false


func _scan(k: int) -> void:
	var a: Dictionary = insp[k]
	var d: int = a.dir
	var c := Vector2i(a.x, a.y)
	var hh: int = a.h
	var path := []
	while true:
		c += DIRS[d]
		var b := blocker(c, hh, k)
		if b == "":
			path.append([c.x, c.y])
			continue
		var i := solid_piece_at(c, hh) if b == "cargo" else -1
		var hit := {"path": path, "end": [c.x, c.y], "piece": i}
		if i >= 0 and L.pieces[i].kind == "parcel":
			if not scanned.has(i):
				scanned[i] = turn
			_ev("scan", k, c, hit)
			_ev("parcel", k, c, {"piece": i})
		elif i >= 0 and L.pieces[i].kind == "contraband":
			_ev("scan", k, c, hit)
			_ev("caught", k, c, {"piece": i})
			_fail("Turn %d: %s scanned the crate of %s. Nothing to declare? Caught red-handed." % [turn, _name(k), contraband_name(i)], c)
		elif i >= 0 and L.pieces[i].kind == "crystal":
			_ev("scan", k, c, hit)
			_ev("crystal", k, c, {"piece": i})
			_fail("Turn %d: %s scanned an unstable crystal." % [turn, _name(k)], c)
		else:
			_ev("scan", k, c, hit)
		return


func _execute(k: int, ins: String) -> void:
	var a: Dictionary = insp[k]
	a.instr = ins
	match ins:
		"F":
			_step(k, a.dir)
		"B":
			_step(k, posmod(int(a.dir) + 2, 4))
		"D":
			if _step(k, a.dir) and not a.gone and not done:
				_step(k, a.dir)
		"C":
			_step(k, a.dir, true)
		"L":
			a.dir = posmod(int(a.dir) - 1, 4)
			_ev("turn", k, Vector2i(a.x, a.y))
		"R":
			a.dir = posmod(int(a.dir) + 1, 4)
			_ev("turn", k, Vector2i(a.x, a.y))
		"U":
			a.dir = posmod(int(a.dir) + 2, 4)
			_ev("turn", k, Vector2i(a.x, a.y))
		"S":
			_scan(k)
		"W":
			_ev("wait", k, Vector2i(a.x, a.y))
	if ins != "X":
		a.last = ins


# --- board phases ----------------------------------------------------------

func _belt_target_free(c: Vector2i) -> bool:
	var t: int = L.tile(c)
	if not (t == Level.FLOOR or t == Level.BELT or t == Level.PLATE or t == Level.PAD):
		return false
	return piece_at(c, 0) < 0 and inspector_at(c) < 0


func _mechanisms() -> void:
	if has_belts:
		_belts()
	if has_spin:
		_spin()
	if has_magnets:
		_magnets()


## Where would a magnetic crate be pulled? The nearest magnet tile in a clear
## straight line from any of its cells wins; a tie between directions holds it
## still. Returns -1 when it rests on a magnet already or feels no pull.
func magnet_pull(i: int) -> int:
	var p = place[i]
	if p == null or int(p.layer) != 0:
		return -1
	var cells: Array[Vector2i] = L.cells_of(i, p)
	for c in cells:
		if L.tile(c) == Level.MAGNET:
			return -1
	var best := 1 << 20
	var best_d := -1
	for d in range(4):
		var near := 1 << 20
		for c in cells:
			var n: Vector2i = c + DIRS[d]
			var dist := 1
			while L.in_bounds(n) and L.tile(n) != Level.WALL and L.tile(n) != Level.DOOR:
				if L.tile(n) == Level.MAGNET:
					near = mini(near, dist)
					break
				var o := piece_at(n, 0)
				if o >= 0 and o != i:
					break
				n += DIRS[d]
				dist += 1
		if near < best:
			best = near
			best_d = d
		elif near == best and near < (1 << 20):
			best_d = -2
	return best_d if best_d >= 0 else -1


func _magnets() -> void:
	# 3b. magnet tiles pull magnetic crates one cell per turn, in piece order
	for i in range(place.size()):
		if L.pieces[i].kind != "magnet":
			continue
		var d := magnet_pull(i)
		if d < 0:
			continue
		var p: Dictionary = place[i]
		var ok := true
		for c in L.cells_of(i, p):
			var n: Vector2i = c + DIRS[d]
			var t: int = L.tile(n)
			if not (t == Level.FLOOR or t == Level.MAGNET or t == Level.PLATE or t == Level.PAD):
				ok = false
				break
			var o := piece_at(n, 0)
			if (o >= 0 and o != i) or inspector_at(n) >= 0 or piece_at(n, 1) >= 0:
				ok = false
				break
		for c in L.cells_of(i, p):
			if piece_at(c, 1) >= 0:
				ok = false  # cargo stacked on top pins it down
		var from := Vector2i(p.x, p.y)
		if not ok:
			_ev("magnet_strain", -1, from, {"piece": i, "dir": d})
			continue
		p.x = int(p.x) + DIRS[d].x
		p.y = int(p.y) + DIRS[d].y
		_rebuild_occ()
		_ev("pull", -1, Vector2i(p.x, p.y), {"piece": i, "from": [from.x, from.y], "dir": d})


func _belts() -> void:
	# 1. belts carry wheeled crates (repeated passes so queues advance together)
	var moved := {}
	var changed := true
	while changed:
		changed = false
		for i in range(place.size()):
			var p = place[i]
			if p == null or moved.has(i) or L.pieces[i].kind != "wheel" or int(p.layer) != 0:
				continue
			var c := Vector2i(p.x, p.y)
			if L.tile(c) != Level.BELT:
				continue
			var n: Vector2i = c + DIRS[L.param(c)]
			if _belt_target_free(n):
				# nothing may ride on top of a moving crate: it carries it
				p.x = n.x
				p.y = n.y
				moved[i] = true
				_rebuild_occ()
				_ev("roll", -1, n, {"piece": i, "from": [c.x, c.y]})
				changed = true
	# 2. belts carry inspectors standing on them
	for k in range(insp.size()):
		var a: Dictionary = insp[k]
		var c := Vector2i(a.x, a.y)
		if a.gone or L.tile(c) != Level.BELT or int(a.h) != 0:
			continue
		var n: Vector2i = c + DIRS[L.param(c)]
		if blocker(n, 0, k) == "" and support_height(n, 0) == 0 and L.tile(n) != Level.WALL:
			_ev("carried", k, n, {"from": [c.x, c.y]})
			_enter(k, n)


func _spin() -> void:
	# 3. turntables rotate inspectors and single-cell cargo on them
	for k in range(insp.size()):
		var a: Dictionary = insp[k]
		var c := Vector2i(a.x, a.y)
		if a.gone or int(a.h) != 0:
			continue
		var t: int = L.tile(c)
		if t == Level.SPIN_CW or t == Level.SPIN_CCW:
			a.dir = posmod(int(a.dir) + (1 if t == Level.SPIN_CW else -1), 4)
			_ev("spin", k, c)
	for i in range(place.size()):
		var p = place[i]
		if p == null or L.shapes[i][0].size() != 1:
			continue
		var c := Vector2i(p.x, p.y)
		var t: int = L.tile(c)
		if t == Level.SPIN_CW or t == Level.SPIN_CCW:
			p.rot = posmod(int(p.rot) + (1 if t == Level.SPIN_CW else -1), 4)
			_ev("spin_cargo", -1, c, {"piece": i})


func _update_gates() -> void:
	if not has_plates:
		return
	var pressed := []
	pressed.resize(L.groups.size())
	pressed.fill(false)
	for c in plates:
		var o := inspector_at(c)
		if (o >= 0 and int(insp[o].h) == 0) or solid_piece_at(c, 0) >= 0:
			pressed[L.param(c)] = true
	for g in range(L.groups.size()):
		var was: bool = gate_open[g] if gate_open[g] != null else false
		var now: bool = pressed[g]
		if was and not now:
			# a gate cannot shut on something standing in it
			for c in gates:
				if L.param(c) == g and inspector_at(c) >= 0:
					now = true
		if was != now and turn > 0:
			_ev("gate_open" if now else "gate_shut", -1, Vector2i(-1, -1), {"group": g})
		gate_open[g] = now


func _settle() -> void:
	if not has_layers:
		return
	# inspectors whose footing vanished drop to the next solid surface
	for k in range(insp.size()):
		var a: Dictionary = insp[k]
		if a.gone:
			continue
		var c := Vector2i(a.x, a.y)
		var s := support_height(c, int(a.h))
		if s < int(a.h):
			a.h = s
			_ev("drop", k, c)
			_enter(k, c)


# --- objectives ------------------------------------------------------------

func _on_exit(k: int) -> void:
	for a in insp:
		if not a.gone:
			return
	_resolve_all_gone()


func unmet_goals() -> Array[String]:
	var out: Array[String] = []
	var missing := 0
	for s in L.seals:
		if not stamped.has(s):
			missing += 1
	if missing > 0:
		out.append("%d seal%s left unstamped" % [missing, "" if missing == 1 else "s"])
	var unscanned := 0
	for i in range(L.pieces.size()):
		if L.pieces[i].kind == "parcel" and not L.pieces[i].proxy and not scanned.has(i):
			unscanned += 1
	if unscanned > 0:
		out.append("%d parcel%s never scanned" % [unscanned, "" if unscanned == 1 else "s"])
	for pad in L.pads:
		var i := piece_at(pad.at, 0)
		if i < 0 or int(L.pieces[i].deliver) != int(pad.id):
			out.append("delivery bay %d is not filled with its parcel" % int(pad.id))
	return out


func _resolve_all_gone() -> void:
	done = true
	var last_shift: bool = shift + 1 >= L.shifts.size()
	var unmet: Array[String] = unmet_goals() if last_shift else ([] as Array[String])
	if not unmet.is_empty():
		_fail("Turn %d: everyone signed off with %s." % [turn, ", ".join(unmet)])
		return
	var exact := int(L.goals.get("exact_turns", 0))
	if exact > 0 and turn != exact:
		_fail("Turn %d: the inspection had to finish on exactly turn %d." % [turn, exact])
		return
	if bool(L.goals.get("sync_exit", false)) and insp.size() > 1:
		var t0: int = insp[0].left
		for a in insp:
			if int(a.left) != t0:
				_fail("Turn %d: the inspectors must leave together (they left on turns %s)." % [turn, ", ".join(insp.map(func(x): return str(x.left)))])
				return
	if shift + 1 < L.shifts.size():
		pending_shift = true
		_ev("shift_done", -1, Vector2i(-1, -1), {"shift": shift})
		return
	won = true


# --- turn loop ---------------------------------------------------------------

func step_turn() -> void:
	if done:
		return
	turn += 1
	total_turns += 1
	events = []
	# 1-2. inspectors read and execute their instruction, in order A, B, C...
	for k in range(insp.size()):
		var a: Dictionary = insp[k]
		a.instr = ""
		if a.gone or done or aborted:
			continue
		var d: Dictionary = crew[k]
		if posmod(turn - 1 - int(d.offset), int(d.period)) != 0:
			a.instr = "-"
			continue
		var prog: Array = d.program
		var ins: String = prog[int(a.ip) % prog.size()]
		a.ip = int(a.ip) + 1
		if ins == "X":
			_execute(k, str(a.last))
			a.instr = "X"
		else:
			_execute(k, ins)
	if not done and not aborted:
		# 2b. sniffer dogs check the 3x3 around them
		_sniff()
	if not done and not aborted:
		# 3. board mechanisms (belts, turntables) unless the clock is stopped
		if frozen == 0:
			_mechanisms()
		# 4. linked objects: plates drive gates
		_update_gates()
		# 5. timed objects: the board clock drives phase crates
		if frozen > 0:
			frozen -= 1
			_ev("frozen", -1, Vector2i(-1, -1))
		else:
			clock += 1
		_settle()
	if aborted:
		done = true
		return
	# 6. objectives
	if not done and turn >= L.turns:
		var unmet: Array[String] = unmet_goals() if shift + 1 >= L.shifts.size() else ([] as Array[String])
		var why := "nobody reached the door" if unmet.is_empty() else ", ".join(unmet)
		_fail("Turn %d: the shift ended — %s." % [turn, why])
	if record:
		history.append(snapshot())
	if pending_shift:
		_begin_shift()
		if record:
			history.append(snapshot())


func run() -> Dictionary:
	while not done:
		step_turn()
	return result()


func result() -> Dictionary:
	return {"won": won, "fail": fail, "fail_turn": fail_turn, "fail_at": [fail_at.x, fail_at.y],
		"turns": total_turns, "touched": touched.keys(), "signature": signature()}


## Compact description of the inspection used to group equivalent solutions.
func signature() -> String:
	var parts := []
	for a in insp:
		parts.append("%d,%d,%d,%d" % [a.x, a.y, a.left, a.ip])
	parts.append(str(turn))
	parts.append(str(stamped.values()))
	parts.append(str(scanned.values()))
	return "/".join(shift_sigs + ["|".join(parts)])


func snapshot() -> Dictionary:
	var ins := []
	for a in insp:
		ins.append(a.duplicate())
	var pl := []
	for p in place:
		pl.append(p.duplicate() if p != null else null)
	var solid := []
	for i in range(L.pieces.size()):
		solid.append(is_solid(i))
	return {
		"turn": turn, "shift": shift, "clock": clock, "frozen": frozen, "insp": ins, "place": pl,
		"solid": solid, "gates": gate_open.duplicate(), "groups": group_solid.duplicate(),
		"stamped": stamped.keys().map(func(v): return [v.x, v.y]),
		"scanned": scanned.keys(), "events": events.duplicate(true),
		"fail": fail, "won": won, "done": done,
	}


## Convenience: full simulation of a placement list.
static func simulate(level, placements: Array, record_history := true):
	var s = load("res://src/sim/simulator.gd").new(level, placements, record_history)
	s.run()
	return s
