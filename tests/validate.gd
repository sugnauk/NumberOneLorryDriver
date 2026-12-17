extends SceneTree
const Rules = preload("res://scripts/rules.gd")
func _initialize():
	var levels = JSON.parse_string(FileAccess.get_file_as_string("res://data/levels.json"))
	var errors = 0
	for level in levels:
		var placed = []
		for piece in level.pieces:
			placed.append({"at":-1,"rot":0})
		for j in range(level.witness.size()):
			var p = level.witness[j]
			if not Rules.legal(level,placed,j,int(p.at),int(p.rot)):
				printerr(level.title,": illegal witness")
				errors += 1
			placed[j] = p
		if not Rules.evaluate(level,placed).win:
			printerr(level.title,": witness failed")
			errors += 1
		var solutions = Rules.solve(level,100)
		if solutions.size() != int(level.solutions):
			printerr(level.title,": solver count ",solutions.size()," expected ",level.solutions)
			errors += 1
		print(level.title,": ",solutions.size()," solutions")
	print("Levels: ",levels.size()," / errors: ",errors)
	quit(1 if errors>0 else 0)
