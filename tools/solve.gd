extends SceneTree
## Design tool. Usage:
##   godot --headless --path . --script tools/solve.gd -- [level-id|file.json] [--limit N] [--ms N] [--trace]
## With no argument every campaign level is solved and summarised.
## A .json argument may hold a single level or {"levels": [...]}.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")
const Solver = preload("res://src/sim/solver.gd")
const Campaign = preload("res://src/sim/campaign.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var limit := 3000000
	var want := ""
	var trace := false
	var mode := "auto"
	var ms := 0
	var i := 0
	while i < args.size():
		if args[i] == "--limit":
			limit = int(args[i + 1]); i += 1
		elif args[i] == "--mode":
			mode = args[i + 1]; i += 1
		elif args[i] == "--ms":
			ms = int(args[i + 1]); i += 1
		elif args[i] == "--trace":
			trace = true
		else:
			want = args[i]
		i += 1
	var levels: Array = []
	if want.ends_with(".json"):
		var data = JSON.parse_string(FileAccess.get_file_as_string(want))
		levels = data.levels if data is Dictionary and data.has("levels") else [data]
	else:
		for lv in Campaign.load_campaign().levels:
			if want == "" or str(lv.id) == want or str(lv.id).begins_with(want + "-"):
				levels.append(lv)
	for d in levels:
		var L = Level.from_dict(d)
		if not L.errors.is_empty():
			print(L.id, " ERRORS: ", L.errors)
			continue
		var solver = Solver.new(L)
		solver.node_limit = limit
		solver.mode = mode
		solver.time_limit_ms = ms
		var r: Dictionary = solver.solve()
		var line := "%-6s %-24s %s arr=%-8d wins=%-6d classes=%-3d min=%-3d diff=%-4s %s %dms" % [
			L.id, L.title.substr(0, 24), r.mode.substr(0,1), r.arrangements, r.wins, r.classes, r.min_turns,
			str(r.difficulty), "" if r.complete else "INCOMPLETE", r.ms]
		print(line)
		if d.has("solution"):
			var sim = Simulator.simulate(L, d.solution, false)
			if not sim.won:
				print("   intended solution FAILS: ", sim.fail, " ", Simulator.validate(L, d.solution))
		if trace or levels.size() == 1:
			var top: Array = r.fail_reasons.keys()
			top.sort_custom(func(a, b): return r.fail_reasons[a] > r.fail_reasons[b])
			for k in top.slice(0, 5):
				print("   fail x%d: %s" % [r.fail_reasons[k], k])
			for c in r.samples.slice(0, 6):
				print("   win in %d turns, uses %s: %s" % [c.turns, c.touched, JSON.stringify(c.placements)])
				print(ascii(L, c.placements))
	quit(0)


## Board picture: cargo as letters (lowercase = arrow etc.), route as digits of
## the visit order modulo 10, '+' where the inspector visited more than once.
static func ascii(L, placements: Array) -> String:
	var sim = Simulator.simulate(L, placements, true)
	var grid := []
	for y in range(L.h):
		var row := []
		for x in range(L.w):
			var t: int = L.tile(Vector2i(x, y))
			row.append({Level.WALL: "#", Level.FLOOR: ".", Level.DOOR: "D", Level.SEAL: "*", Level.BELT: "=",
				Level.SPIN_CW: "@", Level.SPIN_CCW: "&", Level.PLATE: "p", Level.GATE: "G", Level.DECK: "=", Level.PAD: "9", Level.MAGNET: "%"}[t])
		grid.append(row)
	var letters := "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
	var first: Dictionary = sim.history[0]
	for i in range(L.pieces.size()):
		var p = first.place[i]
		if p == null:
			continue
		var ch := letters[i]
		var kind: String = L.pieces[i].kind
		if kind == "arrow":
			ch = [">", "v", "<", "^"][Level.arrow_dir(L.pieces[i], int(p.rot))]
		elif kind != "crate":
			ch = ch.to_lower()
		for c in L.cells_of(i, p):
			grid[c.y][c.x] = ch
	var seen := {}
	for snap in sim.history:
		for a in snap.insp:
			var c := Vector2i(a.x, a.y)
			seen[c] = int(seen.get(c, 0)) + 1
	for c in seen:
		if grid[c.y][c.x] in [".", "*"]:
			grid[c.y][c.x] = "+" if seen[c] > 1 else "o"
	var out := ""
	for row in grid:
		out += "      " + "".join(row) + "\n"
	return out + "      result: " + ("WIN" if sim.won else sim.fail)
