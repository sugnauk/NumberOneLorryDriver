extends SceneTree
## Route discovery for level design.
##
## Given a trailer outline, inspector(s) and optional special cargo, samples
## connected sets of free cells (everything else packed with cargo), simulates
## the inspection and reports routes where a door placed on the outer wall
## would be reached after the inspector has walked every free cell.
## Designers pick a route they like and pass it to tools/forge.gd.
##
##   godot --headless --path . --script tools/routes.gd -- concept.json [--samples N] [--seed S]
##
## concept.json: {map, inspectors, turns, free:[min,max], specials:[{kind,...}],
##                bumps_min, goals}

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var samples := 3000
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var i := 1
	while i < args.size():
		match args[i]:
			"--samples": samples = int(args[i + 1])
			"--seed": rng.seed = int(args[i + 1])
		i += 2
	var base = Level.from_dict(d)
	var interior: Array[Vector2i] = []
	for y in range(base.h):
		for x in range(base.w):
			var t: int = base.tile(Vector2i(x, y))
			if t == Level.FLOOR:
				interior.append(Vector2i(x, y))
	var starts := {}
	for ins in base.inspectors:
		starts[ins.at] = true
	var fr: Array = d.get("free", [6, 12])
	var specials: Array = d.get("specials", [])
	var must_visit: Array = []
	for y in range(base.h):
		for x in range(base.w):
			var t: int = base.tile(Vector2i(x, y))
			if t == Level.SEAL or t == Level.PLATE or t == Level.BELT or t == Level.SPIN_CW or t == Level.SPIN_CCW:
				must_visit.append(Vector2i(x, y))
	var need_hits := 0
	for sp in specials:
		if str(sp.get("kind", "")) in ["arrow", "parcel", "toggle", "clock"]:
			need_hits += 1
	var found := {}
	var results := []
	var p_block := float(d.get("p_block", 0.3))
	var stride: int = base.w * base.h
	for s in range(samples):
		var decided := {}   # Vector2i -> "" free | "x" crate | special index
	
		var sp_left := specials.duplicate(true)
		var sp_cells := {}
		var lv: Dictionary
		var sim
		var door := Vector2i(-1, -1)
		for guard in range(80):
			var pieces := []
			var o := RouteOracle.new()
			o.empty.resize(stride * Level.MAX_LAYERS)
			o.empty.fill(1)
			o.virt.resize(stride * Level.MAX_LAYERS)
			o.virt.fill(-1)
			for c in interior:
				if not decided.has(c) and not starts.has(c):
					o.empty[c.y * base.w + c.x] = 0
			for c in decided:
				var v = decided[c]
				if v is Dictionary:
					var p: Dictionary = v.duplicate()
					p["shape"] = [[0, 0]]
					p["fixed"] = true
					p["at"] = [c.x, c.y]
					pieces.append(p)
				elif v == "x":
					pieces.append({"shape": [[0, 0]], "fixed": true, "at": [c.x, c.y]})
			lv = d.duplicate(true)
			lv["pieces"] = pieces
			var L = Level.from_dict(lv)
			sim = Simulator.new(L, [], true, o)
			door = Vector2i(-1, -1)
			var cargo_bumps := 0
			var special_hits := 0
			while not sim.done:
				sim.step_turn()
				if sim.aborted:
					break
				for e in sim.events:
					var at := Vector2i(int(e.at[0]), int(e.at[1]))
					if e.type == "bump" and e.has("piece"):
						cargo_bumps += 1
					elif e.type in ["arrow", "toggle", "clock", "parcel"]:
						special_hits += 1
					elif e.type == "bump" and _edge(L, at) and door.x < 0 and cargo_bumps >= int(d.get("bumps_min", 1)) and special_hits >= need_hits and rng.randf() < 0.7:
						door = at
				if door.x >= 0:
					break
			if door.x >= 0 or not sim.aborted:
				break
			# decide the cell the inspection asked about
			var key: int = o.pending
			var c := Vector2i(key % base.w, (key / base.w) % base.h)
			if rng.randf() < p_block:
				if not sp_left.is_empty() and rng.randf() < 0.6:
					var sp: Dictionary = sp_left.pop_back()
					sp["rot"] = rng.randi() % 4
					decided[c] = sp
				else:
					decided[c] = "x"
			else:
				decided[c] = ""
		if door.x < 0 or sim.fail != "":
			continue
		var free := {}
		for c in starts:
			free[c] = true
		for c in decided:
			if decided[c] is String and decided[c] == "":
				free[c] = true
		var visited := {}
		for snap in sim.history:
			for a in snap.insp:
				visited[Vector2i(a.x, a.y)] = true
		var ok := true
		for c in free:
			if not visited.has(c):
				ok = false
		if not ok or free.size() < int(fr[0]) or free.size() > int(fr[1]):
			continue
		var sp_at := []
		var sp_list := []
		for c in decided:
			if decided[c] is Dictionary:
				sp_at.append(c)
				sp_list.append(decided[c])
		if sp_list.size() < specials.size():
			continue
		var bumps := 0
		for snap in sim.history:
			for e in snap.events:
				if e.type == "bump" and e.has("piece"):
					bumps += 1
		var keyv := str(free.keys()) + str(door)
		if found.has(keyv):
			continue
		found[keyv] = true
		results.append({"free": free, "door": door, "bumps": bumps, "turn": sim.turn, "sp": sp_at, "spl": sp_list,
			"score": -absf(bumps - float(d.get("bumps_target", 3))) * 3 + sim.turn * 0.2 + free.size() * 0.5 + rng.randf()})
	results.sort_custom(func(a, b): return a.score > b.score)
	print("%d routes found" % results.size())
	for r in results.slice(0, int(d.get("show", 6))):
		print("bumps=%d turn=%d free=%d score=%.1f door=%s" % [r.bumps, r.turn, r.free.size(), r.score, r.door])
		var rows := []
		for y in range(base.h):
			var row := ""
			for x in range(base.w):
				var c := Vector2i(x, y)
				var t: int = base.tile(c)
				if c == r.door:
					row += "D"
				elif t != Level.FLOOR:
					row += {Level.WALL: "#", Level.SEAL: "*", Level.BELT: "=", Level.PLATE: "p", Level.GATE: "G", Level.DECK: "=", Level.SPIN_CW: "@", Level.SPIN_CCW: "&", Level.PAD: "%", Level.DOOR: "D"}[t]
				elif r.free.has(c):
					row += "."
				elif r.sp.has(c):
					var p: Dictionary = r.spl[r.sp.find(c)]
					if p.kind == "arrow":
						row += [">", "V", "<", "A"][posmod(int(p.get("dir", 0)) + int(p.rot), 4)]
					else:
						row += ("g" if p.kind == "phase" and int(p.get("phase", 0)) == 1 else {"parcel": "p", "crystal": "k", "clock": "c", "phase": "f", "toggle": "t", "wheel": "w"}.get(p.kind, "?"))
				else:
					row += "x"
			rows.append(row)
		print(JSON.stringify(rows))
	quit(0)


static func _edge(L, c: Vector2i) -> bool:
	if L.tile(c) != Level.WALL:
		return false
	var on_edge: bool = c.x == 0 or c.y == 0 or c.x == L.w - 1 or c.y == L.h - 1
	var corner: bool = (c.x == 0 or c.x == L.w - 1) and (c.y == 0 or c.y == L.h - 1)
	return on_edge and not corner


class RouteOracle:
	var empty := PackedByteArray()
	var virt := PackedInt32Array()
	var pending := -1
