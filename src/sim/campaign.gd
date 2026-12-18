extends RefCounted
## Loads the campaign: levels/campaign.json lists chapters, each chapter file
## lists its levels in order.

const Level = preload("res://src/sim/level.gd")

const INDEX := "res://levels/campaign.json"


static func read_json(path: String):
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("Cannot open " + path)
		return null
	return JSON.parse_string(f.get_as_text())


## Returns {"chapters": [{id, title, blurb, levels:[dict...]}], "levels": [dict...]}
static func load_campaign() -> Dictionary:
	var index = read_json(INDEX)
	var out := {"chapters": [], "levels": []}
	if index == null:
		return out
	for ch in index.get("chapters", []):
		var data = read_json("res://levels/" + str(ch.file))
		var levels: Array = data.get("levels", []) if data is Dictionary else []
		var n := 0
		for lv in levels:
			n += 1
			lv["chapter"] = int(ch.number)
			lv["index_in_chapter"] = n
			if not lv.has("id"):
				lv["id"] = "%d-%d" % [int(ch.number), n]
			out.levels.append(lv)
		out.chapters.append({"number": int(ch.number), "title": str(ch.title), "blurb": str(ch.get("blurb", "")),
			"inspector": str(ch.get("inspector", "rookie")), "levels": levels})
	return out
