extends RefCounted
## Integer-grid clockwork rules. No real-world inspection or concealment simulation.
const N = 6
const DIRS = [Vector2i(1,0), Vector2i(0,1), Vector2i(-1,0), Vector2i(0,-1)]

static func load_levels() -> Array:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	if not parsed is Array:
		return []
	for level in parsed:
		for field in ["sockets","seals","hazards"]:
			var cells = []
			for cell in level[field]:
				cells.append(int(cell))
			level[field] = cells
	return parsed

static func footprint(piece: Dictionary, at: int, rot: int) -> Array:
	if at < 0 or at >= N*N:
		return [-1]
	var result = [at]
	if int(piece.size) == 2:
		var p = Vector2i(at % N, at / N) + DIRS[posmod(rot,4)]
		result.append(p.y*N+p.x if p.x >= 0 and p.x < N and p.y >= 0 and p.y < N else -1)
	return result

static func legal(level: Dictionary, placements: Array, index: int, at: int, rot: int) -> bool:
	if not level.sockets.has(at):
		return false
	var cells = footprint(level.pieces[index], at, rot)
	for cell in cells:
		if cell < 0 or cell == int(level.start) or cell == int(level.exit) or level.seals.has(cell) or level.hazards.has(cell):
			return false
		for j in range(placements.size()):
			if j != index and int(placements[j].at) >= 0 and footprint(level.pieces[j], int(placements[j].at), int(placements[j].rot)).has(cell):
				return false
	return true

static func evaluate(level: Dictionary, placements: Array) -> Dictionary:
	var pos = int(level.start)
	var heading = int(level.dir)
	var hits = []
	var trace = [{"at":pos,"dir":heading,"hits":[],"command":"READY","event":""}]
	var reason = ""
	for i in range(int(level.beats)):
		var command = str(level.program[i % level.program.size()])
		var event = ""
		match command:
			"L": heading = posmod(heading-1,4)
			"R": heading = posmod(heading+1,4)
			"F":
				var p = Vector2i(pos % N, pos / N) + DIRS[heading]
				if p.x < 0 or p.x >= N or p.y < 0 or p.y >= N:
					reason = "The clockwork inspector left the board."
					trace.append({"at":pos,"dir":heading,"hits":hits.duplicate(),"command":command,"event":reason})
					break
				pos = p.y*N+p.x
				if level.hazards.has(pos):
					reason = "An unstable crystal was touched."
				for j in range(placements.size()):
					if int(placements[j].at) == pos:
						var kind = str(level.pieces[j].kind)
						if kind != "P" or (i+1)%2 == 0:
							heading = posmod(heading + int({"L":3,"R":1,"U":2,"P":1}[kind]),4)
							event = kind + " crate activated"
						else:
							event = "Phase crate dormant"
		if level.seals.has(pos) and not hits.has(pos):
			hits.append(pos)
			event = "Seal activated" if event == "" else event + " / seal activated"
		trace.append({"at":pos,"dir":heading,"hits":hits.duplicate(),"command":command,"event":event})
		if reason != "":
			break
	var win = reason == "" and pos == int(level.exit) and hits.size() == level.seals.size()
	if reason == "" and not win:
		reason = "Not all seals activated." if hits.size() != level.seals.size() else "The final beat must end at EXIT."
	return {"win":win,"reason":reason,"trace":trace}

static func solve(level: Dictionary, limit: int = 100) -> Array:
	var placements = []
	for piece in level.pieces:
		placements.append({"at":-1,"rot":0})
	var solutions = []
	_search(level, placements, 0, solutions, limit)
	return solutions

static func _search(level: Dictionary, placements: Array, index: int, solutions: Array, limit: int) -> void:
	if solutions.size() >= limit:
		return
	if index == placements.size():
		if evaluate(level, placements).win:
			solutions.append(placements.duplicate(true))
		return
	var turns = 4 if int(level.pieces[index].size) == 2 else 1
	for socket in level.sockets:
		for rotation in range(turns):
			if legal(level, placements, index, int(socket), rotation):
				placements[index] = {"at":int(socket),"rot":rotation}
				_search(level, placements, index+1, solutions, limit)
				placements[index] = {"at":-1,"rot":0}
				if solutions.size() >= limit:
					return
