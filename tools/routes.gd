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
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not parsed is Dictionary:
		printerr("cannot read concept file ", args[0])
		quit(2)
		return
	var d: Dictionary = parsed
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
			if t == Level.FLOOR or t == Level.PLATE:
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
	var toggles := 0
	for sp in specials:
		if str(sp.get("kind", "")) in ["arrow", "parcel", "clock"]:
			need_hits += 1
		elif str(sp.get("kind", "")) == "toggle":
			toggles += 1
	if toggles > 0:
		need_hits += 1   # one bump flips the whole group
	var found := {}
	var reject := {}
	var results := []
	var p_block := float(d.get("p_block", 0.3))
	var stride: int = base.w * base.h
	for s in range(samples):
		var decided := {}   # Vector2i -> "" free | "x" crate | special index
	
		var sp_left := []
		var sp_late := []   # crystals: never on the route, placed afterwards
		var decided_pads := {}
		for sp in specials:
			if str(sp.get("kind", "")) == "parcel" and int(sp.get("deliver", 0)) > 0:
				# addressed parcels sit on their delivery bay in the intended solution
				for pad in base.pads:
					if int(pad.id) == int(sp.deliver):
						var dp: Dictionary = sp.duplicate(true)
						dp["rot"] = 0
						decided_pads[pad.at] = dp
			elif str(sp.get("kind", "")) == "crystal":
				sp_late.append(sp.duplicate(true))
			else:
				sp_left.append(sp.duplicate(true))
		decided.merge(decided_pads)
		var sp_cells := {}
		var lv: Dictionary
		var sim
		var doors := {}   # inspector index -> door cell (each may find their own)
		for guard in range(120):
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
			var m: Array = lv.map.duplicate()
			for k in doors:
				var dc: Vector2i = doors[k]
				var row: String = m[dc.y]
				m[dc.y] = row.substr(0, dc.x) + "D" + row.substr(dc.x + 1)
			lv["map"] = m
			lv["pieces"] = pieces
			var L = Level.from_dict(lv)
			sim = Simulator.new(L, [], true, o)
			var cargo_bumps := 0
			var special_hits := 0
			var new_door := false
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
					elif e.type == "bump" and not new_door and _edge(L, at) and not doors.has(int(e.insp)) and cargo_bumps >= int(d.get("bumps_min", 1)) and special_hits >= need_hits and rng.randf() < 0.7:
						doors[int(e.insp)] = at
						new_door = true
				if new_door:
					break
			if new_door:
				continue
			if not sim.aborted:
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
		if sim == null or not sim.won or sim.aborted:
			var why: String = "aborted" if sim != null and sim.aborted else (sim.fail.substr(sim.fail.find(":") + 1) if sim != null and sim.fail != "" else "no win")
			why = why.substr(0, 60)
			reject[why] = reject.get(why, 0) + 1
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
			for e in snap.events:
				if e.type in ["move", "climb"]:
					visited[Vector2i(int(e.at[0]), int(e.at[1]))] = true
		var ok := true
		for c in free:
			if not visited.has(c):
				ok = false
		if not ok or free.size() < int(fr[0]) or free.size() > int(fr[1]):
			var why := "unvisited free cell" if not ok else "free=%d" % free.size()
			reject[why] = reject.get(why, 0) + 1
			continue
		var spare: Array[Vector2i] = []
		for c in interior:
			if not decided.has(c) and not starts.has(c):
				spare.append(c)
		spare.shuffle()
		for sp in sp_late:
			if spare.is_empty():
				break
			sp["rot"] = 0
			decided[spare.pop_back()] = sp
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
		var keyv := str(free.keys()) + str(doors.values())
		if found.has(keyv):
			continue
		found[keyv] = true
		results.append({"free": free, "doors": doors.values(), "bumps": bumps, "turn": sim.turn, "sp": sp_at, "spl": sp_list,
			"score": -absf(bumps - float(d.get("bumps_target", 3))) * 3 + sim.turn * 0.2 + free.size() * 0.5 + rng.randf()})
	results.sort_custom(func(a, b): return a.score > b.score)
	print("%d routes found" % results.size())
	if results.is_empty():
		print("rejections: ", reject)
	for r in results.slice(0, int(d.get("show", 6))):
		print("bumps=%d turn=%d free=%d score=%.1f doors=%s" % [r.bumps, r.turn, r.free.size(), r.score, r.doors])
		var rows := []
		for y in range(base.h):
			var row := ""
			for x in range(base.w):
				var c := Vector2i(x, y)
				var t: int = base.tile(c)
				if r.doors.has(c):
					row += "D"
				elif t != Level.FLOOR and t != Level.PLATE and not (t == Level.PAD and r.sp.has(c)):
					row += "#" if t == Level.WALL else str(d.map[y])[x]
				elif r.free.has(c):
					row += "."
				elif r.sp.has(c):
					var p: Dictionary = r.spl[r.sp.find(c)]
					if p.kind == "arrow":
						row += ["m", "n", "o", "q"][posmod(int(p.get("dir", 0)) + int(p.rot), 4)]
					elif p.kind == "toggle":
						row += "u" if str(p.get("group", "a")) == "b" else "t"
					else:
						row += ("j" if p.kind == "phase" and int(p.get("phase", 0)) == 1 else {"parcel": ["p", "r", "l"][clampi(int(p.get("deliver", 0)), 0, 2)], "crystal": "k", "clock": "z", "phase": "y", "wheel": "w"}.get(p.kind, "?"))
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
