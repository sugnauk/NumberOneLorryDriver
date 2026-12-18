extends SceneTree
## Solves one level file (a single level object, or {"levels": [...]}) and
## prints the solver's report: classes, wins, fewest turns and one sample
## placement per class. Handy while hand-designing a shipment.
##
##   godot --headless --path . --script res://tools/solve.gd -- /abs/path/level.json

const Level = preload("res://src/sim/level.gd")
const Solver = preload("res://src/sim/solver.gd")
const Simulator = preload("res://src/sim/simulator.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not FileAccess.file_exists(args[0]):
		printerr("usage: solve.gd -- /absolute/path/level.json")
		quit(2)
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var levels: Array = data.levels if data is Dictionary and data.has("levels") else [data]
	for lv in levels:
		var L = Level.from_dict(lv)
		if not L.errors.is_empty():
			print("%s: errors %s" % [lv.get("title", "?"), L.errors])
			continue
		var solver = Solver.new(L)
		solver.node_limit = 3000000
		var r: Dictionary = solver.solve()
		print("%s: mode=%s complete=%s classes=%d wins=%d min_turns=%d arrangements=%d %d ms" % [
			lv.get("title", "?"), r.mode, r.complete, r.classes, r.wins, r.min_turns, r.arrangements, r.ms])
		for c in r.samples:
			print("   turns=%d  %s" % [int(c.turns), JSON.stringify(c.placements)])
		if lv.has("solution"):
			var s = Simulator.simulate(L, lv.solution, false)
			print("   reference: won=%s turn=%d %s" % [s.won, s.turn, s.fail])
		var reasons: Dictionary = r.fail_reasons
		var keys := reasons.keys()
		keys.sort_custom(func(a, b): return reasons[a] > reasons[b])
		for k in keys.slice(0, 4):
			print("   fail x%d: %s" % [reasons[k], k])
	quit(0)
