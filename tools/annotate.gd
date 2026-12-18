extends SceneTree
## Re-solves every campaign level and prints, per level, the solver's
## findings as "ANNOTATE <id> <par> <classes>": par is the fewest turns any
## solution needs (used for the optional Clockwork rating) and classes is the
## number of distinct solution classes. tools/annotate.py writes them into the
## chapter files (as "par" and "max_classes", which the tests then enforce).
## An "exact_turns" goal of -1 is a placeholder meaning "the turn the
## reference solution finishes on"; it is reported as "EXACT <id> <turn>".
##
##   godot --headless --path . --script res://tools/annotate.gd [-- 3-4 ...]

const Level = preload("res://src/sim/level.gd")
const Solver = preload("res://src/sim/solver.gd")
const Simulator = preload("res://src/sim/simulator.gd")


func _initialize() -> void:
	var only := OS.get_cmdline_user_args()
	var index = JSON.parse_string(FileAccess.get_file_as_string("res://levels/campaign.json"))
	for ch in index.chapters:
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://levels/" + str(ch.file)))
		var n := 0
		for lv in data.levels:
			n += 1
			var id := "%d-%d" % [int(ch.number), n]
			if not only.is_empty() and not only.has(id):
				continue
			if int(lv.get("goals", {}).get("exact_turns", 0)) < 0:
				# placeholder: the goal is the turn the reference solution finishes on
				var probe = Level.from_dict(lv)
				var ref = Simulator.simulate(probe, lv.solution, false)
				lv.goals.exact_turns = ref.turn
				print("EXACT %s %d" % [id, ref.turn])
			var solver = Solver.new(Level.from_dict(lv))
			solver.node_limit = 3000000
			solver.time_limit_ms = 180000  # a level the solver cannot finish keeps no par
			var r: Dictionary = solver.solve()
			if not r.complete or r.wins == 0:
				print("ANNOTATE %s - - (incomplete or unsolved, wins=%d)" % [id, r.wins])
				continue
			print("ANNOTATE %s %d %d (%s, %d wins, %d ms)" % [id, r.min_turns, r.classes, lv.title, r.wins, r.ms])
	quit(0)
