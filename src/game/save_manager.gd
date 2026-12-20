extends Node
## Local persistent progression and settings (autoload "Save").
## Stored as JSON in user:// (IndexedDB on the web). Written atomically via a
## temp file so an interrupted write never corrupts progress.

const PATH := "user://save.json"
const VERSION := 1

var path := PATH   # tests point this elsewhere

var data := {
	"version": VERSION,
	"levels": {},          # id -> {done:bool, best_turns:int, clockwork:bool, attempts:int, placements:[...]}
	"settings": {
		"music": 0.55, "sfx": 0.8, "ambience": 0.6,
		"speed": 1, "trails": true, "reduce_motion": false, "dev": false,
		"ui_scale": 1.0,
	},
	"seen_intro": {},
	"ledger": {},          # cargo object id -> times transported (shipments signed off with it aboard)
}

signal changed


func _ready() -> void:
	load_data()


func load_data() -> void:
	if not FileAccess.file_exists(path):
		return
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		for k in parsed:
			if data.has(k) and data[k] is Dictionary and parsed[k] is Dictionary:
				data[k].merge(parsed[k], true)
			else:
				data[k] = parsed[k]


func save_data() -> void:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_warning("Could not write save file")
		return
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp), ProjectSettings.globalize_path(path))
	changed.emit()


func setting(key: String, default = null):
	return data.settings.get(key, default)


func set_setting(key: String, value) -> void:
	data.settings[key] = value
	save_data()


func level(id: String) -> Dictionary:
	return data.levels.get(id, {})


func is_done(id: String) -> bool:
	return bool(level(id).get("done", false))


func record_attempt(id: String) -> void:
	var l: Dictionary = data.levels.get(id, {})
	l["attempts"] = int(l.get("attempts", 0)) + 1
	data.levels[id] = l
	save_data()


func record_win(id: String, turns: int, clockwork: bool, placements: Array, edits: int) -> bool:
	var l: Dictionary = data.levels.get(id, {})
	var first := not bool(l.get("done", false))
	l["done"] = true
	if int(l.get("best_turns", 0)) == 0 or turns < int(l.best_turns):
		l["best_turns"] = turns
	if int(l.get("fewest_edits", 0)) == 0 or edits < int(l.fewest_edits):
		l["fewest_edits"] = edits
	l["clockwork"] = bool(l.get("clockwork", false)) or clockwork
	l["solution"] = placements
	var sols: Array = l.get("solutions", [])
	var sig := JSON.stringify(placements)
	if not sols.has(sig) and sols.size() < 8:
		sols.append(sig)
	l["solutions"] = sols
	data.levels[id] = l
	save_data()
	return first


func store_draft(id: String, placements: Array) -> void:
	var l: Dictionary = data.levels.get(id, {})
	l["draft"] = placements
	data.levels[id] = l
	save_data()


## Keep the best rain score for a level; returns the best after this one.
func record_rain(id: String, score: int) -> int:
	var l: Dictionary = data.levels.get(id, {})
	l["rain_best"] = maxi(int(l.get("rain_best", 0)), score)
	data.levels[id] = l
	save_data()
	return int(l.rain_best)


func completed_count(ids: Array) -> int:
	var n := 0
	for id in ids:
		if is_done(str(id)):
			n += 1
	return n


## Transport ledger: count each recognisable object that left the depot in a signed-off lorry.
func record_transport(ids: Array) -> void:
	if ids.is_empty():
		return
	var lg: Dictionary = data.get("ledger", {})
	for id in ids:
		lg[str(id)] = int(lg.get(str(id), 0)) + 1
	data["ledger"] = lg
	save_data()


func transported(id: String) -> int:
	return int(data.get("ledger", {}).get(id, 0))


func reset_progress() -> void:
	data.levels = {}
	data.seen_intro = {}
	data.ledger = {}
	save_data()
