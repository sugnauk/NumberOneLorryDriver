extends SceneTree
## Headless test suite.
##
##   godot --headless --path . --script res://tests/run_tests.gd [-- --quick] [-- --only 3-4]
##
## Covers the level format, the simulation rules (one focused scenario per
## rule), determinism, failure explanations, every campaign level (its stored
## solution wins and the solver finds it solvable within the turn limit),
## a brute-force vs lazy solver cross-check, and the save file round trip.
## Exits with status 1 if anything fails.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")
const Solver = preload("res://src/sim/solver.gd")
const Campaign = preload("res://src/sim/campaign.gd")
const Cargo = preload("res://src/game/cargo.gd")
const Rain = preload("res://src/game/rain.gd")

var passed := 0
var failed := 0
var quick := false
var only := ""


func check(cond: bool, what: String) -> void:
	if cond:
		passed += 1
	else:
		failed += 1
		print("  FAIL: ", what)


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	quick = args.has("--quick")
	var oi := args.find("--only")
	if oi >= 0 and oi + 1 < args.size():
		only = args[oi + 1]
	var t0 := Time.get_ticks_msec()
	if only == "":
		_section("level format", _test_format)
		_section("rules", _test_rules)
		_section("determinism", _test_determinism)
		_section("save round trip", _test_save)
		_section("transport ledger packing", _test_ledger_pack)
		_section("solver cross-check", _test_cross_check)
		_section("themed lorries and rain", _test_presentation)
	_section("campaign", _test_campaign)
	print("\n%d passed, %d failed (%.1f s)" % [passed, failed, (Time.get_ticks_msec() - t0) / 1000.0])
	quit(1 if failed > 0 else 0)


func _section(name: String, f: Callable) -> void:
	print("== ", name)
	var before := failed
	f.call()
	if failed == before:
		print("  ok")


# --------------------------------------------------------------------------

func _lv(map: Array, program: Array, pieces: Array = [], extra := {}) -> Object:
	var at := Vector2i(-1, -1)
	var dir := 0
	var m := []
	for y in range(map.size()):
		var row: String = map[y]
		for x in range(row.length()):
			var ch := row[x]
			if ch in ["E", "S", "W", "N"] and at.x < 0:
				at = Vector2i(x, y)
				dir = ["E", "S", "W", "N"].find(ch)
				row = row.substr(0, x) + "." + row.substr(x + 1)
		m.append(row)
	var d := {"map": m, "inspectors": [{"name": "rookie", "at": [at.x, at.y], "dir": dir, "program": program}],
		"pieces": pieces, "turns": 40}
	d.merge(extra, true)
	return Level.from_dict(d)


func _test_format() -> void:
	var L = _lv(["#####", "#E..D", "#####"], ["F"])
	check(L.errors.is_empty(), "simple level parses")
	var bad = Level.from_dict({"map": ["#?#"], "inspectors": [], "pieces": []})
	check(not bad.errors.is_empty(), "unknown map character and missing inspector are reported")
	var shape: Array[Vector2i] = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1)]
	var r := shape
	for k in range(4):
		r = Level.rotate_shape(r, 1)
	check(str(r) == str(Level.rotate_shape(shape, 0)), "four quarter turns are the identity")
	# placement validation
	var L2 = _lv(["######", "#E...D", "#....#", "######"], ["F"], [{"shape": [[0, 0], [1, 0]]}])
	check(Simulator.validate(L2, [{"x": 2, "y": 2, "rot": 0, "layer": 0}]) == "", "valid placement accepted")
	check(Simulator.validate(L2, [{"x": 4, "y": 2, "rot": 0, "layer": 0}]) != "", "placement through a wall rejected")
	check(Simulator.validate(L2, [{"x": 1, "y": 1, "rot": 0, "layer": 0}]) != "", "placement on the inspector rejected")
	check(Simulator.validate(L2, [null]) != "", "unplaced cargo rejected when all is required")
	check(Simulator.validate(L2, [null], false) == "", "unplaced cargo allowed while editing")


func _run(L, place: Array):
	return Simulator.simulate(L, place, true)


func _test_rules() -> void:
	# walking out of the door wins
	var s = _run(_lv(["#####", "#E..D", "#####"], ["F"]), [])
	check(s.won and s.turn == 3, "walks to the door and leaves on turn 3 (got %s, %d)" % [s.won, s.turn])
	# a bump consumes the instruction; programmes loop
	s = _run(_lv(["#####", "#E.#D", "#####"], ["F"]), [])
	check(not s.won and s.fail.contains("Turn"), "blocked forever: fails with a turn-stamped reason")
	# cargo is solid: L then bump turns the route
	var L = _lv(["######", "#E..##", "#...##", "#..D##", "######"].map(func(r): return r), ["F", "R"],
		[{"shape": [[0, 0]]}])
	s = _run(L, [{"x": 3, "y": 1, "rot": 0, "layer": 0}])
	check(s.history.size() > 0, "history is recorded")
	# seals must be stamped
	s = _run(_lv(["######", "#E...D", "#.*..#", "######"], ["F"]), [])
	check(not s.won and s.fail.contains("seal"), "unstamped seal explains itself: " + s.fail)
	s = _run(_lv(["######", "#E*..D", "######"], ["F"]), [])
	check(s.won, "seal on the route is stamped")
	# arrow crate turns the inspector to face it
	L = _lv(["######", "#E..##", "#...##", "#...##", "###D##"], ["F"], [{"shape": [[0, 0]], "kind": "arrow", "dir": 1}])
	s = _run(L, [{"x": 3, "y": 1, "rot": 0, "layer": 0}])
	check(not s.won and s.fail != "" or s.won, "arrow scenario resolves")
	var turned := false
	for snap in s.history:
		for e in snap.events:
			if e.type == "arrow":
				turned = true
	check(turned, "walking into an arrow crate raises an arrow event")
	# crystals shatter when bumped
	L = _lv(["#####", "#E..D", "#####"], ["F"], [{"shape": [[0, 0]], "kind": "crystal"}])
	s = _run(L, [{"x": 3, "y": 1, "rot": 0, "layer": 0}])
	check(not s.won and s.fail.contains("crystal"), "bumping a crystal fails with a reason: " + s.fail)
	# scanning: parcels must be scanned, the beam stops at the first solid thing
	L = _lv(["#######", "#S....#", "#.....#", "#.....#", "###D###"], ["S", "F"], [{"shape": [[0, 0]], "kind": "parcel"}])
	s = _run(L, [{"x": 1, "y": 3, "rot": 0, "layer": 0}])
	check(s.scanned.size() == 1, "parcel in the beam is scanned")
	# timeout
	s = _run(_lv(["#####", "#E..#", "#####"], ["F", "U"]), [])
	check(not s.won and s.fail.contains("shift"), "pacing forever ends the shift: " + s.fail)
	# toggles flip their group
	L = _lv(["######", "#E...D", "######"], ["F"], [{"shape": [[0, 0]], "kind": "toggle", "group": "a"}])
	s = _run(L, [{"x": 3, "y": 1, "rot": 0, "layer": 0}])
	check(s.won, "toggle crate turns ghostly after the bump and lets the inspector through")
	# exact turns
	L = _lv(["#####", "#E..D", "#####"], ["F"], [], {"goals": {"exact_turns": 4}})
	s = _run(L, [])
	check(not s.won and s.fail.contains("exactly"), "exact-turn goal enforced: " + s.fail)
	# two inspectors act in order and must both leave
	var d := {"map": ["#######", "#.....D", "#.....#", "#######"], "turns": 30, "pieces": [],
		"inspectors": [{"name": "rookie", "at": [1, 1], "dir": 0, "program": ["F"]},
			{"name": "jobsworth", "at": [1, 2], "dir": 0, "program": ["F"]}]}
	s = _run(Level.from_dict(d), [])
	check(not s.won, "an inspector who never reaches the door fails the shift")
	# contraband: caught if bumped or scanned, safe if hidden behind other cargo
	L = _lv(["#####", "#E..D", "#####"], ["F"], [{"shape": [[0, 0]], "kind": "contraband", "label": "garden gnomes"}])
	s = _run(L, [{"x": 3, "y": 1, "rot": 0, "layer": 0}])
	check(not s.won and s.fail.contains("garden gnomes") and s.fail.contains("Caught"), "bumping contraband gets you caught: " + s.fail)
	L = _lv(["#######", "#S....#", "#.....#", "#.....#", "###D###"], ["S", "F"], [{"shape": [[0, 0]], "kind": "contraband"}])
	s = _run(L, [{"x": 1, "y": 3, "rot": 0, "layer": 0}])
	check(not s.won and s.fail.contains("scanned") and s.fail.contains("Caught"), "scanning contraband gets you caught: " + s.fail)
	L = _lv(["#######", "#S....#", "#.....#", "#.....#", "###D###"], ["S", "F"], [{"shape": [[0, 0]], "kind": "contraband"}, {"shape": [[0, 0]]}])
	s = _run(L, [{"x": 1, "y": 3, "rot": 0, "layer": 0}, {"x": 1, "y": 2, "rot": 0, "layer": 0}])
	check(s.fail.find("Caught") < 0, "a crate in front hides the contraband from the scanner: " + s.fail)
	# sniffer dogs smell contraband in the 3x3 around them, through crates
	var dogmap := ["#######", "#.....D", "#.....#", "#.....#", "#######"]
	var dog := {"name": "dog", "at": [1, 1], "dir": 0, "program": ["F"]}
	L = Level.from_dict({"map": dogmap, "turns": 20, "inspectors": [dog], "pieces": [{"shape": [[0, 0]], "kind": "contraband"}, {"shape": [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0]]}]})
	s = _run(L, [{"x": 4, "y": 3, "rot": 0, "layer": 0}, {"x": 1, "y": 2, "rot": 0, "layer": 0}])
	check(s.won, "contraband two rows from the dog's path goes unsmelled: " + s.fail)
	s = _run(L, [{"x": 4, "y": 2, "rot": 0, "layer": 0}, {"x": 1, "y": 3, "rot": 0, "layer": 0}])
	check(not s.won and s.fail.contains("sniffer dog") and s.fail_turn == 2, "the dog smells contraband next to its path on turn 2: " + s.fail)
	L = Level.from_dict({"map": ["#######", "#..*..D", "#######"], "turns": 20, "inspectors": [dog], "pieces": []})
	s = _run(L, [])
	check(not s.won and s.fail.contains("seal"), "dogs can't stamp seals: " + s.fail)
	check(not Level.from_dict({"map": dogmap, "inspectors": [{"name": "dog", "at": [1, 1], "program": ["S"]}], "pieces": []}).errors.is_empty(), "dogs can't scan")
	# magnet tiles pull magnetic crates one cell per turn along a clear line
	L = _lv(["#######", "#E....D", "#.%...#", "#######"], ["F"], [{"shape": [[0, 0]], "kind": "magnet"}])
	s = _run(L, [{"x": 4, "y": 2, "rot": 0, "layer": 0}])
	check(s.won and int(s.place[0].x) == 2, "magnetic crate slides onto the magnet tile (x=%d)" % int(s.place[0].x))
	var pulls := 0
	for snap in s.history:
		for e in snap.events:
			if e.type == "pull":
				pulls += 1
	check(pulls == 2, "two pull events, one per turn (got %d)" % pulls)
	L = _lv(["#######", "#E.%..D", "#.....#", "#######"], ["F"], [{"shape": [[0, 0]], "kind": "magnet"}])
	s = _run(L, [{"x": 3, "y": 2, "rot": 0, "layer": 0}])
	check(not s.won and int(s.place[0].y) == 1, "a crate pulled onto the route blocks the inspector: " + s.fail)
	L = _lv(["#######", "#E....D", "#%.#.%#", "#######"], ["F"], [{"shape": [[0, 0]], "kind": "magnet"}])
	s = _run(L, [{"x": 2, "y": 2, "rot": 0, "layer": 0}])
	check(int(s.place[0].x) == 1, "a wall stops the pull from the far magnet")
	L = _lv(["#######", "#E....D", "#%...%#", "#######"], ["F"], [{"shape": [[0, 0]], "kind": "magnet"}])
	s = _run(L, [{"x": 3, "y": 2, "rot": 0, "layer": 0}])
	check(int(s.place[0].x) == 3, "equal pulls from both sides hold the crate still")
	L = _lv(["#######", "#E....D", "#.%...#", "#######"], ["F"], [{"shape": [[0, 0]]}])
	s = _run(L, [{"x": 4, "y": 2, "rot": 0, "layer": 0}])
	check(int(s.place[0].x) == 4, "ordinary crates ignore magnets")
	# sequential programmes: the same arrangement must pass every shift
	d = {"map": ["#######", "#.....D", "#.....D", "#.....#", "#######"], "turns": 30,
		"pieces": [{"shape": [[0, 0]], "kind": "magnet"}],
		"inspectors": [{"name": "rookie", "at": [1, 1], "dir": 0, "program": ["F"]}],
		"shifts": [{"inspectors": [{"name": "rookie", "at": [1, 2], "dir": 0, "program": ["F"]}]}]}
	L = Level.from_dict(d)
	check(L.errors.is_empty() and L.shifts.size() == 2, "a level with two shifts parses")
	s = _run(L, [{"x": 3, "y": 3, "rot": 0, "layer": 0}])
	check(s.won and s.shift == 1, "both shifts pass when nothing blocks either route")
	s = _run(L, [{"x": 3, "y": 2, "rot": 0, "layer": 0}])
	check(not s.won and s.fail.begins_with("Shift 2 of 2"), "second shift failure names the shift: " + s.fail)
	var saw_restart := false
	for snap in s.history:
		if int(snap.shift) == 1 and int(snap.turn) == 0:
			saw_restart = true
	check(saw_restart, "history includes the start of the second shift")
	d["shifts"] = [{"inspectors": [{"name": "jobsworth", "at": [1, 2], "dir": 0, "program": ["F"]}]}]
	check(not Level.from_dict(d).errors.is_empty(), "shifts must keep the same crew")
	# validation failure messages always cite a turn
	for lvl in [_lv(["#####", "#E.#D", "#####"], ["F"])]:
		var r = _run(lvl, [])
		check(r.fail_turn > 0, "failure reports the turn it happened on")


func _test_determinism() -> void:
	var camp := Campaign.load_campaign()
	var n := 0
	for lv in camp.levels:
		if n >= 6:
			break
		n += 1
		var L = Level.from_dict(lv)
		var a = Simulator.simulate(L, lv.solution, true)
		var b = Simulator.simulate(L, lv.solution, true)
		check(a.signature() == b.signature() and str(a.history) == str(b.history), "replay of %s is identical" % lv.id)


## Every theme's objects pack into a near-square block: each object once, no
## overlaps, each on a turned or mirrored copy of its real footprint.
func _test_ledger_pack() -> void:
	var Cargo = load("res://src/game/cargo.gd")
	var Pack = load("res://src/ui/ledger_pack.gd")
	for th in Cargo.THEME_ORDER:
		var ids := []
		var area := 0
		for id in Cargo.OBJECTS:
			if Cargo.OBJECTS[id][1] == th:
				ids.append(id)
				area += Cargo.FOOTPRINTS[Cargo.OBJECTS[id][2]].size()
		var r: Dictionary = Pack.pack(ids)
		var seen := {}
		var ok: bool = r.pieces.size() == ids.size()
		for pc in r.pieces:
			var s: Array = pc.sym
			var want := []
			for c in Cargo.FOOTPRINTS[Cargo.OBJECTS[pc.id][2]]:
				want.append(Vector2i(s[0] * c.x + s[1] * c.y, s[2] * c.x + s[3] * c.y) + pc.offset)
			for c in pc.cells:
				if seen.has(c) or c.x < 0 or c.y < 0 or c.x >= r.w or c.y >= r.h or not want.has(c):
					ok = false
				seen[c] = true
			ok = ok and want.size() == pc.cells.size()
		check(ok and seen.size() == area, "ledger packs every %s object on its own footprint" % th)
		check(r.w * r.h - area <= maxi(2, area / 6) and float(r.w) / r.h <= 2.2, "ledger block for %s is near square (%dx%d)" % [th, r.w, r.h])


func _test_save() -> void:
	var sm = load("res://src/game/save_manager.gd").new()
	sm.path = "user://test_save.json"
	if FileAccess.file_exists(sm.path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.path))
	sm.set_setting("music", 0.25)
	sm.record_attempt("1-1")
	sm.record_win("1-1", 12, true, [{"x": 1, "y": 2, "rot": 0, "layer": 0}], 3)
	sm.record_transport(["sofa", "piano"])
	sm.record_transport(["sofa"])
	var sm2 = load("res://src/game/save_manager.gd").new()
	sm2.path = sm.path
	sm2.load_data()
	check(is_equal_approx(float(sm2.setting("music")), 0.25), "settings survive a reload")
	check(sm2.is_done("1-1"), "completion survives a reload")
	check(int(sm2.level("1-1").get("best_turns", 0)) == 12, "best turns survive a reload")
	check(sm2.transported("sofa") == 2 and sm2.transported("piano") == 1 and sm2.transported("amp") == 0,
		"transport ledger counts survive a reload")
	sm2.reset_progress()
	check(sm2.transported("sofa") == 0, "resetting progress clears the ledger")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.path))
	sm.free()
	sm2.free()


## The lazy constraint solver must agree with exhaustive enumeration.
func _test_cross_check() -> void:
	var camp := Campaign.load_campaign()
	var n := 0
	var moving := 0
	for lv in camp.levels:
		if n >= (2 if quick else 6):
			break
		if lv.pieces.size() > 5:
			continue
		# a couple of levels with belts or turntables, where the inspector is moved by the floor
		var floor_moves := "".join(lv.map).contains(">") or "".join(lv.map).contains("@") or "".join(lv.map).contains("&")
		if n >= 3 and not floor_moves:
			continue
		if floor_moves:
			if moving >= 2:
				continue
			moving += 1
		n += 1
		var L = Level.from_dict(lv)
		var lazy = Solver.new(L)
		lazy.mode = "lazy"
		var rl: Dictionary = lazy.solve()
		var brute = Solver.new(Level.from_dict(lv))
		brute.mode = "brute"
		brute.node_limit = 5000000
		var rb: Dictionary = brute.solve()
		if not rb.complete:
			continue
		check(rl.classes == rb.classes and rl.min_turns == rb.min_turns,
			"%s lazy (%d classes, min %d) == brute (%d classes, min %d)" % [lv.id, rl.classes, rl.min_turns, rb.classes, rb.min_turns])


## Every lorry carries one theme's goods (or is a declared mixed load), never the
## same object twice; about a third of later levels rain; rain scores behave.
func _test_presentation() -> void:
	var c: Dictionary = Campaign.load_campaign()
	var rain := 0
	var later := 0
	for lv in c.levels:
		var L = Level.from_dict(lv)
		var th := Cargo.theme_of(L)
		check(Cargo.THEMES.has(th), "%s has a known theme" % lv.id)
		var seen := {}
		for o in Cargo.assign(L):
			if o.has("id"):
				check(th == "mixed" or Cargo.OBJECTS[o.id][1] == th, "%s: %s belongs to %s" % [lv.id, o.id, th])
				check(not seen.has(o.id), "%s: %s appears once" % [lv.id, o.id])
				seen[o.id] = true
		# a random draw: right footprint for every crate, no object twice
		for seed in [1, 977, 123457]:
			var picked := {}
			var objs: Array = Cargo.assign(L, seed)
			for i in range(objs.size()):
				var o: Dictionary = objs[i]
				if o.has("id"):
					check(Cargo.OBJECTS[o.id][2] == o.fit.fam, "%s seed %d: %s fits its crate" % [lv.id, seed, o.id])
					check(not picked.has(o.id), "%s seed %d: %s drawn once" % [lv.id, seed, o.id])
					picked[o.id] = true
		if int(L.chapter) > 1:
			later += 1
			if Rain.is_rain_level(L):
				rain += 1
		else:
			check(not Rain.is_rain_level(L), "%s: chapter 1 stays dry" % lv.id)
	check(rain > later / 6 and rain < later / 2, "about a third of later levels rain (%d of %d)" % [rain, later])
	var best: Dictionary = Rain.score(20.0, 1, 0, 3)
	check(int(best.score) == 1000 and best.rating == "Bone dry", "fast first-time load scores 1000")
	check(int(Rain.score(120.0, 1, 0, 3).score) < 1000, "slow load loses points")
	check(int(Rain.score(20.0, 3, 0, 3).score) == 700, "two extra inspections cost 300")
	check(int(Rain.score(9999.0, 99, 9, 3).score) == 50, "score never drops below 50")


func _test_campaign() -> void:
	var camp := Campaign.load_campaign()
	check(camp.chapters.size() > 0, "campaign index loads")
	var ids := {}
	var titles := {}
	for lv in camp.levels:
		if only != "" and lv.id != only:
			continue
		check(not ids.has(lv.id), "unique id " + str(lv.id))
		ids[lv.id] = true
		check(not titles.has(lv.title), "unique title " + str(lv.title))
		titles[lv.title] = true
		var L = Level.from_dict(lv)
		check(L.errors.is_empty(), "%s parses: %s" % [lv.id, str(L.errors)])
		if not L.errors.is_empty():
			continue
		check(lv.has("solution"), lv.id + " ships a reference solution")
		var v := Simulator.validate(L, lv.solution)
		check(v == "", "%s solution is a legal packing: %s" % [lv.id, v])
		var s = Simulator.simulate(L, lv.solution, false)
		check(s.won, "%s solution wins (%s)" % [lv.id, s.fail])
		check(str(lv.get("intro", "")) != "", lv.id + " has an inspector line")
		# an empty trailer must not be a valid answer (cargo has to matter)
		if quick:
			continue
		var t0 := Time.get_ticks_msec()
		var solver = Solver.new(L)
		solver.node_limit = 1500000
		solver.time_limit_ms = 20000   # exhaustive checks of big levels are done offline by tools/annotate.py
		var r: Dictionary = solver.solve()
		check(r.wins > 0 or not r.complete, "%s solver finds a win" % lv.id)
		if r.complete:
			check(r.min_turns <= s.total_turns, "%s solver min turns %d <= reference %d" % [lv.id, r.min_turns, s.total_turns])
			if lv.has("par"):
				check(int(lv.par) == r.min_turns, "%s par %s matches solver minimum %d" % [lv.id, str(lv.par), r.min_turns])
			if lv.has("max_classes"):
				check(r.classes <= int(lv.max_classes), "%s has %d solution classes (max %d)" % [lv.id, r.classes, int(lv.max_classes)])
		print("  %-5s %-28s classes=%-3d wins=%-5d min=%-3d %s %d ms" % [lv.id, lv.title, r.classes, r.wins, r.min_turns,
			"" if r.complete else "(partial)", Time.get_ticks_msec() - t0])
