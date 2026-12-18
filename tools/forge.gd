extends SceneTree
## Level design assistant ("forge").
##
## The designer writes the concept: map, inspectors, goals and a "plan" - a
## copy of the map where 'x' marks cells that should hold cargo in the
## intended solution (lowercase kind codes mark special cargo cells, see
## SPECIAL). The forge partitions the cargo cells into random polyomino
## piece sets, solves each candidate and keeps those where the intended idea
## is the only way to win (one solution class) and no shortcut exists.
##
##   godot --headless --path . --script tools/forge.gd -- plan.json [--tries N] [--seed S] [--min 2] [--max 4]
##
## Output: the best candidates as ready-to-paste "pieces" + "solution" JSON.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")
const Solver = preload("res://src/sim/solver.gd")

# plan characters for single-cell special cargo (shape [[0,0]]); chosen so
# they never clash with map tiles (plates a-h, gates A-H, belts, pads 1-9)
const SPECIAL = {
	"p": {"kind": "parcel"}, "k": {"kind": "crystal"}, "z": {"kind": "clock"},
	"m": {"kind": "arrow", "dir": 0}, "n": {"kind": "arrow", "dir": 1},
	"o": {"kind": "arrow", "dir": 2}, "q": {"kind": "arrow", "dir": 3},
	"y": {"kind": "phase", "phase": 0}, "j": {"kind": "phase", "phase": 1},
	"t": {"kind": "toggle", "group": "a"}, "u": {"kind": "toggle", "group": "b"},
	"w": {"kind": "wheel"},
	"r": {"kind": "parcel", "deliver": 1}, "l": {"kind": "parcel", "deliver": 2},
}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var path := args[0]
	var tries := 200
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var min_size := 2
	var max_size := 4
	var budget_ms := 1 << 40
	var node_limit := 400000
	var dump_path := ""
	var solve_ms := 12000
	var t_start := Time.get_ticks_msec()
	var i := 1
	while i < args.size():
		match args[i]:
			"--tries": tries = int(args[i + 1])
			"--seed": rng.seed = int(args[i + 1])
			"--min": min_size = int(args[i + 1])
			"--max": max_size = int(args[i + 1])
			"--budget": budget_ms = int(args[i + 1]) * 1000
			"--nodes": node_limit = int(args[i + 1])
			"--dump": dump_path = args[i + 1]
			"--solve-ms": solve_ms = int(args[i + 1])
		i += 2
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		printerr("cannot read concept file ", path)
		quit(2)
		return
	var d: Dictionary = parsed
	var plan: Array = d.plan
	if d.has("base_map"):
		# keep the concept's tiles (plates, belts, decks...), take the door from the plan
		var m := []
		for y in range(plan.size()):
			var r := ""
			var base: String = d.base_map[y]
			for x in range(str(plan[y]).length()):
				r += "D" if str(plan[y])[x] == "D" else base[x]
			m.append(r)
		d["map"] = m
		d.erase("base_map")
	elif not d.has("map"):
		var m := []
		for row in plan:
			var r := ""
			for ch in str(row):
				r += "." if (ch == "x" or SPECIAL.has(ch)) else ch
			m.append(r)
		d["map"] = m
	var route: Array[Vector2i] = []
	var starts := {}
	for ins in d.inspectors:
		starts[Vector2i(int(ins.at[0]), int(ins.at[1]))] = true
	for y in range(plan.size()):
		for x in range(str(plan[y]).length()):
			if str(plan[y])[x] == "." and str(d.map[y])[x] == "." and not starts.has(Vector2i(x, y)):
				route.append(Vector2i(x, y))
	var max_seals := int(d.get("seals_max", 0))
	var min_seals := mini(int(d.get("seals_min", 0)), max_seals)
	var fixed_pieces: Array = d.get("pieces", [])
	var cells: Array[Vector2i] = []
	var specials: Array = []
	for y in range(plan.size()):
		var row: String = plan[y]
		for x in range(row.length()):
			var ch := row[x]
			if ch == "x":
				cells.append(Vector2i(x, y))
			elif SPECIAL.has(ch):
				var sp: Dictionary = SPECIAL[ch].duplicate()
				sp["shape"] = [[0, 0]]
				sp["_at"] = Vector2i(x, y)
				specials.append(sp)
	var results := []
	var seen := {}
	for t in range(tries):
		if Time.get_ticks_msec() - t_start > budget_ms:
			print("  (time budget reached after %d tries)" % t)
			break
		var parts := _partition(cells, rng, min_size, max_size)
		if parts.is_empty():
			print("  (no partition)")
			continue
		# lots of tiny pieces make the packing check explode and the puzzle mushy
		var tiny := 0
		for part in parts:
			if part.size() == 1:
				tiny += 1
		if tiny > 2:
			continue
		var pieces := fixed_pieces.duplicate(true)
		var solution := []
		for part in parts:
			var shape := []
			var mn := Vector2i(1 << 20, 1 << 20)
			for c in part:
				mn = Vector2i(mini(mn.x, c.x), mini(mn.y, c.y))
			for c in part:
				shape.append([c.x - mn.x, c.y - mn.y])
			pieces.append({"shape": shape})
			solution.append({"x": mn.x, "y": mn.y, "rot": 0, "layer": 0})
		for sp in specials:
			var p: Dictionary = sp.duplicate()
			var at: Vector2i = p["_at"]
			p.erase("_at")
			pieces.append(p)
			solution.append({"x": at.x, "y": at.y, "rot": 0, "layer": 0})
		# canonical order: sort pieces by (kind, size) keeping solution aligned
		var order := range(pieces.size())
		var key := func(k): return str(pieces[k].get("kind", "crate")) + str(10 - pieces[k].shape.size())
		var movable := []
		for k in order:
			if not pieces[k].get("fixed", false):
				movable.append(k)
		var sig := []
		for k in movable:
			sig.append(str(_canon(pieces[k].shape)) + str(pieces[k].get("kind", "crate")))
		sig.sort()
		if seen.has(str(sig)) and max_seals == 0:
			continue
		seen[str(sig)] = true
		var lv := d.duplicate(true)
		lv.erase("plan")
		lv.erase("seals_max")
		lv.erase("seals_min")
		var nseals := rng.randi_range(min_seals, max_seals)
		if nseals > 0:
			var m: Array = lv.map.duplicate()
			var pool := route.duplicate()
			pool.shuffle()
			for c in pool.slice(0, nseals):
				var row: String = m[c.y]
				m[c.y] = row.substr(0, c.x) + "*" + row.substr(c.x + 1)
			lv["map"] = m
		lv["pieces"] = pieces
		lv["solution"] = solution
		var L = Level.from_dict(lv)
		var sim = Simulator.simulate(L, solution, false)
		if not sim.won:
			print("plan itself does not win: ", sim.fail)
			quit(1)
			return
		if int(lv.get("goals", {}).get("exact_turns", 0)) < 0:
			lv.goals.exact_turns = sim.turn
			L = Level.from_dict(lv)
		var solver = Solver.new(L)
		solver.node_limit = node_limit
		solver.give_up_classes = 3   # looser candidates are discarded anyway
		solver.time_limit_ms = maxi(5000, mini(solve_ms, budget_ms - (Time.get_ticks_msec() - t_start)))
		var r: Dictionary = solver.solve()
		if r.too_many:
			print("  (more than 3 solution classes, discarded)")
			continue
		if not r.complete:
			print("  (incomplete search, %d nodes)" % r.nodes)
			if dump_path != "":
				var df := FileAccess.open(dump_path, FileAccess.WRITE)
				df.store_string(JSON.stringify(lv))
				df.close()
			continue
		var score := float(r.classes) * 100.0 + float(r.wins) + parts.size() * 0.5 + nseals * 1.5
		results.append({"score": score, "r": r, "lv": lv, "n": parts.size()})
	results.sort_custom(func(a, b): return a.score < b.score)
	for res in results.slice(0, 4):
		var r: Dictionary = res.r
		print("RESULT %08.1f classes=%d wins=%d arr=%d pieces=%d diff=%s %s" % [res.score, r.classes, r.wins, r.arrangements, res.n, str(r.difficulty),
			JSON.stringify({"map": res.lv.map, "pieces": res.lv.pieces, "solution": res.lv.solution})])
	quit(0)


static func _canon(shape: Array) -> Array:
	var best := []
	for r in range(4):
		var vs: Array[Vector2i] = []
		for c in shape:
			vs.append(Vector2i(int(c[0]), int(c[1])))
		var rs := Level.rotate_shape(vs, r)
		var s := str(rs)
		if best.is_empty() or s < str(best):
			best = rs
	return best


## Random partition of cells into connected pieces sized min..max.
static func _partition(cells: Array[Vector2i], rng: RandomNumberGenerator, mn: int, mx: int) -> Array:
	for attempt in range(40):
		var left := {}
		for c in cells:
			left[c] = true
		var parts := []
		var ok := true
		while not left.is_empty():
			var keys := left.keys()
			# start from the most constrained cell (fewest free neighbours)
			keys.shuffle()
			var start: Vector2i = keys[0]
			var best_n := 9
			for c in keys:
				var n := 0
				for dv in Level.DIRS:
					if left.has(c + dv):
						n += 1
				if n < best_n:
					best_n = n
					start = c
			var target := rng.randi_range(mn, mx)
			var part: Array[Vector2i] = [start]
			left.erase(start)
			var stuck := false
			while part.size() < target:
				var front := []
				for c in part:
					for dv in Level.DIRS:
						if left.has(c + dv) and not front.has(c + dv):
							front.append(c + dv)
				if front.is_empty():
					stuck = true
					break
				var nxt: Vector2i = front[rng.randi() % front.size()]
				part.append(nxt)
				left.erase(nxt)
			if part.size() < mn and mn > 1 and not stuck:
				ok = false
				break
			parts.append(part)
		if ok:
			return parts
	return []
