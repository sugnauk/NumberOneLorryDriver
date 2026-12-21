extends Control
## Level editor ("Workshop", dev menu).
##
## Top-down grid editor for the level format in docs/LEVEL_FORMAT.md. The
## cargo you draw *is* the reference solution: every piece is stored with the
## position it has in the editor. Tools: paint tiles, draw cargo, place and
## programme inspectors, set goals. Actions: run and step the simulation,
## run the solver (solvability, solution classes, minimum turns, shortcuts,
## difficulty), playtest in 3D, save/load to user://, export/import JSON.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")
const Solver = preload("res://src/sim/solver.gd")
const Style = preload("res://src/game/style.gd")

const SAVE_DIR := "user://levels"
const NAMES := ["rookie", "jobsworth", "perfectionist", "veteran", "manager", "chief", "algorithm", "dog"]
const KINDS := ["crate", "arrow", "phase", "toggle", "wheel", "parcel", "crystal", "clock", "tall", "magnet", "contraband"]
const TILE_TOOLS := [
	[".", "Floor"], ["#", "Wall"], ["D", "Door"], ["*", "Seal"], [">", "Belt →"], ["v", "Belt ↓"],
	["<", "Belt ←"], ["^", "Belt ↑"], ["@", "Turn ↻"], ["&", "Turn ↺"], ["=", "Deck"], ["%", "Magnet"],
	["a", "Plate a"], ["A", "Gate A"], ["b", "Plate b"], ["B", "Gate B"], ["1", "Bay 1"], ["2", "Bay 2"],
]

var main
var w := 7
var h := 5
var grid: Array = []          # rows of single-character strings
var pieces: Array = []        # [{cells:[Vector2i], kind, dir, group, phase, deliver, fixed, layer, label}]
var inspectors: Array = []    # [{name, at:Vector2i, dir, program:String, period, offset}]
var meta := {"title": "Untitled shipment", "turns": 40, "intro": "", "outro": "", "hint": ""}
var goals := {"exact_turns": 0, "sync_exit": false, "stacking": false}
var shifts: Array = []  # extra inspection rounds (JSON as in the level format)

var tool := "."
var draft := {}               # Vector2i -> true, cells being drawn as a new piece
var sel_piece := -1
var sel_insp := -1
var painting := false

# simulation preview
var history: Array = []
var step := -1
var sim_result := {}
var play := false
var play_t := 0.0

var view: Control
var status: Label
var side: VBoxContainer
var piece_box: VBoxContainer
var insp_box: VBoxContainer
var report: RichTextLabel
var step_slider: HSlider
var step_label: Label
var tool_buttons := {}
var kind_opt: OptionButton
var title_edit: LineEdit
var w_spin: SpinBox
var h_spin: SpinBox
var turns_spin: SpinBox
var exact_spin: SpinBox
var sync_check: CheckBox
var stack_check: CheckBox
var intro_edit: LineEdit
var hint_edit: LineEdit
var load_opt: OptionButton
var _building := false


func setup(m, data: Dictionary) -> void:
	main = m
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = Style.theme()
	if data.is_empty():
		_new_level()
	else:
		import_dict(data)
	_build_ui()
	_sync_fields()
	_refresh()


# ---------------------------------------------------------------- model ----

func _new_level() -> void:
	w = 8
	h = 6
	grid = []
	for y in range(h):
		var row := []
		for x in range(w):
			row.append("#" if x == 0 or y == 0 or x == w - 1 or y == h - 1 else ".")
		grid.append(row)
	grid[2][w - 1] = "D"
	pieces = []
	inspectors = [{"name": "rookie", "at": Vector2i(1, 1), "dir": 0, "program": "F F R", "period": 1, "offset": 0}]
	meta = {"title": "Untitled shipment", "turns": 40, "intro": "", "outro": "", "hint": ""}
	goals = {"exact_turns": 0, "sync_exit": false, "stacking": false}
	shifts = []


func import_dict(d: Dictionary) -> void:
	var map: Array = d.get("map", ["#"])
	h = map.size()
	w = 0
	for r in map:
		w = maxi(w, str(r).length())
	grid = []
	for y in range(h):
		var row := []
		var s: String = map[y]
		for x in range(w):
			row.append(s[x] if x < s.length() else "#")
		grid.append(row)
	meta = {"title": str(d.get("title", "Untitled shipment")), "turns": int(d.get("turns", 40)),
		"intro": str(d.get("intro", "")), "outro": str(d.get("outro", "")), "hint": str(d.get("hint", ""))}
	shifts = d.get("shifts", []).duplicate(true)
	var g: Dictionary = d.get("goals", {})
	goals = {"exact_turns": int(g.get("exact_turns", 0)), "sync_exit": bool(g.get("sync_exit", false)),
		"stacking": bool(g.get("stacking", false))}
	inspectors = []
	for ins in d.get("inspectors", []):
		inspectors.append({"name": str(ins.get("name", "rookie")), "at": Vector2i(int(ins.at[0]), int(ins.at[1])),
			"dir": int(ins.get("dir", 0)), "program": " ".join(ins.get("program", ["F"])),
			"period": int(ins.get("period", 1)), "offset": int(ins.get("offset", 0))})
	pieces = []
	var sol: Array = d.get("solution", [])
	var k := 0
	for p in d.get("pieces", []):
		var shape: Array[Vector2i] = []
		for c in p.get("shape", [[0, 0]]):
			shape.append(Vector2i(int(c[0]), int(c[1])))
		var pl = null
		if p.get("fixed", false):
			pl = {"x": int(p.at[0]), "y": int(p.at[1]), "rot": int(p.get("rot", 0)), "layer": int(p.get("layer", 0))}
		else:
			pl = sol[k] if k < sol.size() else null
			k += 1
		var cells: Array = []
		var layer := 0
		if pl != null:
			layer = int(pl.get("layer", 0))
			for c in Level.rotate_shape(shape, int(pl.get("rot", 0))):
				cells.append(c + Vector2i(int(pl.x), int(pl.y)))
		pieces.append({"cells": cells, "kind": str(p.get("kind", "crate")), "dir": int(p.get("dir", 0)) + (int(pl.get("rot", 0)) if pl != null else 0),
			"group": str(p.get("group", "a")), "phase": int(p.get("phase", 0)), "deliver": int(p.get("deliver", 0)),
			"fixed": bool(p.get("fixed", false)), "layer": layer, "label": str(p.get("label", ""))})
	for p in pieces:
		p.dir = posmod(int(p.dir), 4)


func export_dict() -> Dictionary:
	var map := []
	for row in grid:
		map.append("".join(row))
	var out_p := []
	var sol := []
	for p in pieces:
		if p.cells.is_empty():
			continue
		var mn := Vector2i(1 << 20, 1 << 20)
		for c in p.cells:
			mn = Vector2i(mini(mn.x, c.x), mini(mn.y, c.y))
		var shape := []
		for c in p.cells:
			shape.append([c.x - mn.x, c.y - mn.y])
		var e := {"shape": shape}
		if p.kind != "crate":
			e["kind"] = p.kind
		match p.kind:
			"arrow": e["dir"] = int(p.dir)
			"toggle": e["group"] = str(p.group)
			"phase": e["phase"] = int(p.phase)
			"parcel":
				if int(p.deliver) > 0:
					e["deliver"] = int(p.deliver)
		if str(p.label) != "":
			e["label"] = p.label
		var place := {"x": mn.x, "y": mn.y, "rot": 0, "layer": int(p.layer)}
		if p.fixed:
			e["fixed"] = true
			e["at"] = [mn.x, mn.y]
			if int(p.layer) > 0:
				e["layer"] = int(p.layer)
		else:
			sol.append(place)
		out_p.append(e)
	# movable pieces first keeps the solution list aligned with movable order
	var ins := []
	for a in inspectors:
		var e := {"name": a.name, "at": [a.at.x, a.at.y], "dir": int(a.dir), "program": _program(a.program)}
		if int(a.period) > 1:
			e["period"] = int(a.period)
		if int(a.offset) != 0:
			e["offset"] = int(a.offset)
		ins.append(e)
	var d := {"title": meta.title, "map": map, "inspectors": ins, "pieces": out_p, "solution": sol,
		"turns": int(meta.turns)}
	var g := {}
	if int(goals.exact_turns) > 0:
		g["exact_turns"] = int(goals.exact_turns)
	if goals.sync_exit:
		g["sync_exit"] = true
	if goals.stacking:
		g["stacking"] = true
	if not g.is_empty():
		d["goals"] = g
	if not shifts.is_empty():
		d["shifts"] = shifts.duplicate(true)  # later inspection rounds, kept as authored in JSON
	for key in ["intro", "outro", "hint"]:
		if str(meta[key]) != "":
			d[key] = meta[key]
	return d


static func _program(text: String) -> Array:
	var out := []
	for t in text.to_upper().replace(",", " ").split(" ", false):
		out.append(t)
	return out


func _level():
	return Level.from_dict(export_dict())


# ------------------------------------------------------------------- UI ----

func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = Style.BG
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var root := HBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 0)
	add_child(root)

	# left: tools
	var left := _panel_column(250)
	root.add_child(left.get_parent().get_parent())
	left.add_child(Style.label("WORKSHOP", 14, Style.ACCENT, true, true))
	left.add_child(Style.label("Tiles", 14, Style.MUTED))
	var tg := GridContainer.new()
	tg.columns = 3
	left.add_child(tg)
	for t in TILE_TOOLS:
		var b := _tool_button(str(t[1]), str(t[0]))
		tg.add_child(b)
	left.add_child(Style.label("Cargo & inspectors", 14, Style.MUTED))
	var cg := GridContainer.new()
	cg.columns = 2
	left.add_child(cg)
	cg.add_child(_tool_button("Draw cargo", "cargo"))
	cg.add_child(_tool_button("Select", "select"))
	cg.add_child(_tool_button("Inspector", "insp"))
	cg.add_child(_tool_button("Erase cargo", "erase"))
	var row := HBoxContainer.new()
	left.add_child(row)
	kind_opt = OptionButton.new()
	for k in KINDS:
		kind_opt.add_item(k)
	kind_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(kind_opt)
	row.add_child(Style.button("Make", func(): _make_piece(), "Turn the drawn cells into one piece of cargo (Enter)"))
	left.add_child(Style.label("Draw cells with 'Draw cargo', pick a kind, then Make. The cargo as drawn is the reference solution.", 13, Style.MUTED))
	left.get_child(left.get_child_count() - 1).autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	piece_box = VBoxContainer.new()
	left.add_child(piece_box)
	insp_box = VBoxContainer.new()
	left.add_child(insp_box)

	# centre: grid + bars
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(mid)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 6)
	mid.add_child(top)
	top.add_child(Style.button("‹ Back", func(): main.show_title()))
	top.add_child(Style.button("New", func(): _new_level(); _sync_fields(); _changed()))
	load_opt = OptionButton.new()
	load_opt.custom_minimum_size.x = 220
	load_opt.item_selected.connect(_on_load_selected)
	top.add_child(load_opt)
	top.add_child(Style.button("Save", func(): _save(), "Save to this device (user://levels)"))
	top.add_child(Style.button("Export JSON", func(): _export(), "Download / copy the level as JSON"))
	top.add_child(Style.button("Import", func(): _import_clipboard(), "Import level JSON from the clipboard"))
	view = GridView.new()
	view.editor = self
	view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	mid.add_child(view)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 6)
	mid.add_child(bar)
	bar.add_child(Style.button("▶ Simulate", func(): _simulate(), "Run the inspection on the cargo as placed (Space)"))
	bar.add_child(Style.button("◀", func(): _seek(step - 1), "Step back"))
	bar.add_child(Style.button("▶ ‖", func(): play = not play, "Play / pause"))
	bar.add_child(Style.button("▶", func(): _seek(step + 1), "Step forward"))
	step_slider = HSlider.new()
	step_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	step_slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	step_slider.value_changed.connect(func(v): if not _building: _seek(int(v)))
	bar.add_child(step_slider)
	step_label = Style.label("—", 16, Style.MUTED)
	step_label.custom_minimum_size.x = 110
	bar.add_child(step_label)
	bar.add_child(Style.button("Edit", func(): _stop_sim(), "Return to editing (Esc)"))
	bar.add_child(Style.button("Solve", func(): _solve(), "Run the solver"))
	bar.add_child(Style.button("Playtest 3D", func(): _playtest()))
	status = Style.label("", 15, Style.MUTED)
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mid.add_child(status)

	# right: level settings + report
	var right := _panel_column(320)
	root.add_child(right.get_parent().get_parent())
	right.add_child(Style.label("SHIPMENT", 14, Style.ACCENT, true, true))
	title_edit = _line(right, "Title", func(t): meta.title = t)
	var sz := HBoxContainer.new()
	right.add_child(sz)
	sz.add_child(Style.label("Size", 15, Style.MUTED))
	w_spin = _spin(sz, 4, 14, func(v): _resize(int(v), h))
	h_spin = _spin(sz, 4, 12, func(v): _resize(w, int(v)))
	var tr := HBoxContainer.new()
	right.add_child(tr)
	tr.add_child(Style.label("Turn limit", 15, Style.MUTED))
	turns_spin = _spin(tr, 5, 200, func(v): meta.turns = int(v); _changed())
	var er := HBoxContainer.new()
	right.add_child(er)
	er.add_child(Style.label("Exact turns (0 = off)", 15, Style.MUTED))
	exact_spin = _spin(er, 0, 200, func(v): goals.exact_turns = int(v); _changed())
	sync_check = CheckBox.new()
	sync_check.text = "Inspectors leave together"
	sync_check.toggled.connect(func(on): goals.sync_exit = on; _changed())
	right.add_child(sync_check)
	stack_check = CheckBox.new()
	stack_check.text = "Allow stacking cargo"
	stack_check.toggled.connect(func(on): goals.stacking = on; _changed())
	right.add_child(stack_check)
	intro_edit = _line(right, "Inspector line", func(t): meta.intro = t)
	hint_edit = _line(right, "Hint", func(t): meta.hint = t)
	right.add_child(Style.label("REPORT", 14, Style.ACCENT, true, true))
	report = RichTextLabel.new()
	report.bbcode_enabled = true
	report.fit_content = true
	report.custom_minimum_size = Vector2(290, 200)
	report.add_theme_font_size_override("normal_font_size", 15)
	report.add_theme_font_size_override("bold_font_size", 15)
	right.add_child(report)
	_fill_load_list()


func _panel_column(width: int) -> VBoxContainer:
	var pc := PanelContainer.new()
	pc.add_theme_stylebox_override("panel", Style.flat(Style.PANEL, 0, 0, Style.LINE, 12))
	pc.custom_minimum_size.x = width
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	pc.add_child(sc)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 8)
	sc.add_child(v)
	return v


func _tool_button(text: String, id: String) -> Button:
	var b := Button.new()
	b.text = text
	b.toggle_mode = true
	b.custom_minimum_size = Vector2(70, 34)
	b.add_theme_font_size_override("font_size", 13)
	b.pressed.connect(func(): _set_tool(id))
	tool_buttons[id] = b
	return b


func _line(parent: Control, label: String, cb: Callable) -> LineEdit:
	parent.add_child(Style.label(label, 14, Style.MUTED))
	var e := LineEdit.new()
	e.text_changed.connect(func(t): cb.call(t))
	parent.add_child(e)
	return e


func _spin(parent: Control, lo: int, hi: int, cb: Callable) -> SpinBox:
	var s := SpinBox.new()
	s.min_value = lo
	s.max_value = hi
	s.value_changed.connect(func(v): if not _building: cb.call(v))
	parent.add_child(s)
	return s


func _sync_fields() -> void:
	if title_edit == null:
		return
	_building = true
	title_edit.text = meta.title
	w_spin.value = w
	h_spin.value = h
	turns_spin.value = int(meta.turns)
	exact_spin.value = int(goals.exact_turns)
	sync_check.button_pressed = goals.sync_exit
	stack_check.button_pressed = goals.stacking
	intro_edit.text = meta.intro
	hint_edit.text = meta.hint
	_building = false
	_set_tool(tool)


func _set_tool(id: String) -> void:
	tool = id
	for k in tool_buttons:
		tool_buttons[k].button_pressed = (k == id)
	if id != "cargo":
		draft.clear()
	_refresh()


func _resize(nw: int, nh: int) -> void:
	var ng := []
	for y in range(nh):
		var row := []
		for x in range(nw):
			var border := x == 0 or y == 0 or x == nw - 1 or y == nh - 1
			var old := "#"
			if y < h and x < w and not (border and grid[y][x] == "."):
				old = grid[y][x]
			if not border and old == "#" and (x >= w - 1 or y >= h - 1):
				old = "."
			row.append(old)
		ng.append(row)
	w = nw
	h = nh
	grid = ng
	for p in pieces:
		p.cells = p.cells.filter(func(c): return c.x > 0 and c.y > 0 and c.x < w - 1 and c.y < h - 1)
	pieces = pieces.filter(func(p): return not p.cells.is_empty())
	inspectors = inspectors.filter(func(a): return a.at.x < w - 1 and a.at.y < h - 1)
	_changed()


# --------------------------------------------------------------- editing ----

func cell_input(c: Vector2i, button: int, pressed: bool, dragging: bool) -> void:
	if c.x < 0 or c.y < 0 or c.x >= w or c.y >= h:
		return
	if not history.is_empty():
		_stop_sim()
	if button == MOUSE_BUTTON_RIGHT and pressed and not dragging:
		_erase_at(c)
		return
	if button != MOUSE_BUTTON_LEFT:
		return
	match tool:
		"cargo":
			if dragging:
				draft[c] = true
			elif draft.has(c):
				draft.erase(c)
			else:
				draft[c] = true
			_refresh()
		"select":
			if dragging:
				return
			sel_piece = _piece_at(c)
			sel_insp = _insp_at(c)
			_refresh()
		"erase":
			_erase_at(c)
		"insp":
			if dragging:
				return
			var k := _insp_at(c)
			if k >= 0:
				sel_insp = k
				inspectors[k].dir = posmod(int(inspectors[k].dir) + 1, 4) if k == sel_insp else inspectors[k].dir
			elif inspectors.size() < 4:
				inspectors.append({"name": NAMES[inspectors.size() % NAMES.size()], "at": c, "dir": 0, "program": "F",
					"period": 1, "offset": 0})
				sel_insp = inspectors.size() - 1
			_changed()
		_:
			var ch := tool
			if grid[c.y][c.x] != ch:
				grid[c.y][c.x] = ch
				_changed()


func _erase_at(c: Vector2i) -> void:
	var i := _piece_at(c)
	if i >= 0:
		pieces.remove_at(i)
		sel_piece = -1
	var k := _insp_at(c)
	if k >= 0 and i < 0:
		inspectors.remove_at(k)
		sel_insp = -1
	draft.erase(c)
	_changed()


func _piece_at(c: Vector2i) -> int:
	for i in range(pieces.size() - 1, -1, -1):
		if pieces[i].cells.has(c):
			return i
	return -1


func _insp_at(c: Vector2i) -> int:
	for k in range(inspectors.size()):
		if inspectors[k].at == c:
			return k
	return -1


func _make_piece() -> void:
	if draft.is_empty():
		status.text = "Draw some cells first (choose 'Draw cargo' and click or drag on the grid)."
		return
	var cells: Array = draft.keys()
	# keep one piece per connected group of cells
	for c in cells:
		var other := _piece_at(c)
		if other >= 0:
			pieces[other].cells.erase(c)
	pieces = pieces.filter(func(p): return not p.cells.is_empty())
	var kind: String = KINDS[kind_opt.selected]
	pieces.append({"cells": cells, "kind": kind, "dir": 0, "group": "a", "phase": 0, "deliver": 0,
		"fixed": false, "layer": 0, "label": ""})
	sel_piece = pieces.size() - 1
	draft.clear()
	_changed()


func _changed() -> void:
	history = []
	step = -1
	_refresh()


func _refresh() -> void:
	if view == null:
		return
	_build_piece_panel()
	_build_insp_panel()
	_update_report()
	view.queue_redraw()


func _build_piece_panel() -> void:
	for c in piece_box.get_children():
		c.queue_free()
	if sel_piece < 0 or sel_piece >= pieces.size():
		return
	var p: Dictionary = pieces[sel_piece]
	piece_box.add_child(Style.label("Cargo #%d — %s, %d cells" % [sel_piece + 1, p.kind, p.cells.size()], 15, Style.ACCENT, true))
	var ko := OptionButton.new()
	for k in KINDS:
		ko.add_item(k)
	ko.selected = KINDS.find(p.kind)
	ko.item_selected.connect(func(i): p.kind = KINDS[i]; _changed())
	piece_box.add_child(ko)
	var row := HBoxContainer.new()
	piece_box.add_child(row)
	match p.kind:
		"arrow":
			row.add_child(Style.button("Arrow %s" % ["→", "↓", "←", "↑"][int(p.dir)], func(): p.dir = (int(p.dir) + 1) % 4; _changed()))
		"toggle":
			row.add_child(Style.button("Group %s" % p.group, func(): p.group = "b" if p.group == "a" else "a"; _changed()))
		"phase":
			row.add_child(Style.button("Solid on %s ticks" % ["even", "odd"][int(p.phase)], func(): p.phase = 1 - int(p.phase); _changed()))
		"parcel":
			row.add_child(Style.button("Deliver to bay %s" % (str(p.deliver) if int(p.deliver) > 0 else "—"), func(): p.deliver = (int(p.deliver) + 1) % 4; _changed()))
	var fx := CheckBox.new()
	fx.text = "Fixed (part of the trailer)"
	fx.button_pressed = p.fixed
	fx.toggled.connect(func(on): p.fixed = on; _changed())
	piece_box.add_child(fx)
	var lr := HBoxContainer.new()
	piece_box.add_child(lr)
	lr.add_child(Style.label("Layer", 14, Style.MUTED))
	var ls := SpinBox.new()
	ls.min_value = 0
	ls.max_value = 1
	ls.value = int(p.layer)
	ls.value_changed.connect(func(v): p.layer = int(v); _changed())
	lr.add_child(ls)
	piece_box.add_child(Style.button("Delete cargo", func(): pieces.remove_at(sel_piece); sel_piece = -1; _changed()))


func _build_insp_panel() -> void:
	for c in insp_box.get_children():
		c.queue_free()
	if sel_insp < 0 or sel_insp >= inspectors.size():
		return
	var a: Dictionary = inspectors[sel_insp]
	insp_box.add_child(Style.label("Inspector %s" % char(65 + sel_insp), 15, Style.ACCENT, true))
	var no := OptionButton.new()
	for n in NAMES:
		no.add_item(Style.INSPECTOR_TITLES.get(n, n))
	no.selected = maxi(0, NAMES.find(a.name))
	no.item_selected.connect(func(i): a.name = NAMES[i]; _changed())
	insp_box.add_child(no)
	insp_box.add_child(Style.button("Facing %s" % ["east →", "south ↓", "west ←", "north ↑"][int(a.dir)], func(): a.dir = (int(a.dir) + 1) % 4; _changed()))
	insp_box.add_child(Style.label("Programme (F B L R U W D S C X)", 14, Style.MUTED))
	var pe := LineEdit.new()
	pe.text = a.program
	pe.text_submitted.connect(func(t): a.program = t; _changed())
	pe.focus_exited.connect(func(): if pe.text != a.program: a.program = pe.text; _changed())
	insp_box.add_child(pe)
	var r := HBoxContainer.new()
	insp_box.add_child(r)
	r.add_child(Style.label("Rhythm", 14, Style.MUTED))
	var ps := SpinBox.new()
	ps.min_value = 1
	ps.max_value = 4
	ps.value = int(a.period)
	ps.value_changed.connect(func(v): a.period = int(v); _changed())
	r.add_child(ps)
	r.add_child(Style.label("Offset", 14, Style.MUTED))
	var os := SpinBox.new()
	os.min_value = 0
	os.max_value = 3
	os.value = int(a.offset)
	os.value_changed.connect(func(v): a.offset = int(v); _changed())
	r.add_child(os)
	insp_box.add_child(Style.button("Remove inspector", func(): inspectors.remove_at(sel_insp); sel_insp = -1; _changed()))


func _update_report() -> void:
	var L = _level()
	var lines := []
	if not L.errors.is_empty():
		lines.append("[color=#e5584f]Level errors:[/color] " + "; ".join(L.errors))
	else:
		var d := export_dict()
		var why := Simulator.validate(L, d.solution)
		if why != "":
			lines.append("[color=#e5584f]Cargo:[/color] " + why)
		lines.append("%d × %d trailer, %d cargo, %d inspector%s" % [w, h, pieces.size(), inspectors.size(), "" if inspectors.size() == 1 else "s"])
	if not sim_result.is_empty() and not history.is_empty():
		if sim_result.won:
			lines.append("[color=#64c08a]Simulation: signed off on turn %d.[/color]" % int(sim_result.turns))
		else:
			lines.append("[color=#e5584f]Simulation failed:[/color] %s" % sim_result.fail)
	report.text = "\n".join(lines) + ("\n\n" + _solver_text if _solver_text != "" else "")


# ------------------------------------------------------------ simulation ----

func _simulate() -> void:
	var L = _level()
	if not L.errors.is_empty():
		status.text = "Fix the level errors first: " + "; ".join(L.errors)
		return
	var d := export_dict()
	var why := Simulator.validate(L, d.solution)
	if why != "":
		status.text = why
		return
	var s = Simulator.simulate(L, d.solution, true)
	history = s.history
	sim_result = s.result()
	_building = true
	step_slider.max_value = history.size() - 1
	_building = false
	play = true
	play_t = 0.0
	_seek(0)
	status.text = ("Won on turn %d." % s.turn) if s.won else s.fail
	_update_report()


func _seek(i: int) -> void:
	if history.is_empty():
		return
	step = clampi(i, 0, history.size() - 1)
	_building = true
	step_slider.value = step
	_building = false
	step_label.text = "Turn %d / %d" % [int(history[step].turn), int(history[history.size() - 1].turn)]
	view.queue_redraw()


func _stop_sim() -> void:
	history = []
	step = -1
	play = false
	step_label.text = "—"
	view.queue_redraw()


func _process(delta: float) -> void:
	if play and not history.is_empty():
		play_t += delta
		if play_t > 0.35:
			play_t = 0.0
			if step < history.size() - 1:
				_seek(step + 1)
			else:
				play = false


func _unhandled_key_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed):
		return
	if get_viewport().gui_get_focus_owner() is LineEdit:
		return
	match event.keycode:
		KEY_SPACE: _simulate()
		KEY_ESCAPE: _stop_sim()
		KEY_ENTER, KEY_KP_ENTER: _make_piece()
		KEY_RIGHT: _seek(step + 1)
		KEY_LEFT: _seek(step - 1)
		_: return
	get_viewport().set_input_as_handled()


# ---------------------------------------------------------------- solver ----

var _solver_text := ""


func _solve() -> void:
	var L = _level()
	if not L.errors.is_empty():
		status.text = "Fix the level errors first."
		return
	status.text = "Solving…"
	await get_tree().process_frame
	await get_tree().process_frame
	var solver = Solver.new(L)
	solver.node_limit = 600000
	var r: Dictionary = solver.solve()
	var d := export_dict()
	var ref = Simulator.simulate(L, d.solution, false)
	var t := []
	t.append("[b]Solver[/b] (%s, %d nodes, %d ms)%s" % [r.mode, r.nodes, r.ms, "" if r.complete else " — [color=#f2b84b]search cut short; counts are lower bounds[/color]"])
	if r.wins == 0:
		t.append("[color=#e5584f]No solution found.[/color]")
	else:
		t.append("Winning packings: %d   Distinct solution classes: %d" % [r.wins, r.classes])
		t.append("Fewest turns: %d   Difficulty estimate: %s / 10" % [r.min_turns, str(r.difficulty)])
		if r.classes > 1:
			t.append("[color=#f2b84b]More than one kind of solution: the puzzle may have an unintended route.[/color]")
		if ref.won and r.min_turns < ref.turn:
			t.append("[color=#f2b84b]Shortcut: a solution finishes in %d turns, your reference takes %d.[/color]" % [r.min_turns, ref.turn])
		if not ref.won:
			t.append("[color=#e5584f]Your reference packing does not win: %s[/color]" % ref.fail)
	if not r.fail_reasons.is_empty():
		var keys: Array = r.fail_reasons.keys()
		keys.sort_custom(func(a, b): return r.fail_reasons[a] > r.fail_reasons[b])
		t.append("Most common ways to fail:")
		for k in keys.slice(0, 4):
			t.append("  %d × %s" % [r.fail_reasons[k], k])
	_solver_samples = r.samples
	_solver_text = "\n".join(t)
	status.text = "Solver finished." + (" Use 'Load sample' to view a solver solution." if not r.samples.is_empty() else "")
	if not r.samples.is_empty() and _sample_btn == null:
		_sample_btn = Style.button("Load solver sample", func(): _load_sample())
		report.get_parent().add_child(_sample_btn)
	_update_report()


var _solver_samples: Array = []
var _sample_btn: Button
var _sample_i := 0


func _load_sample() -> void:
	if _solver_samples.is_empty():
		return
	var smp: Dictionary = _solver_samples[_sample_i % _solver_samples.size()]
	_sample_i += 1
	var L = _level()
	var mov: Array = L.movable_indices()
	var pl: Array = smp.placements
	var movable_pieces := pieces.filter(func(p): return not p.fixed)
	for k in range(mini(mov.size(), pl.size())):
		if pl[k] == null:
			continue
		var cells: Array = []
		for c in L.cells_of(mov[k], pl[k]):
			cells.append(c)
		movable_pieces[k].cells = cells
		movable_pieces[k].layer = int(pl[k].get("layer", 0))
		if movable_pieces[k].kind == "arrow":
			movable_pieces[k].dir = Level.arrow_dir(L.pieces[mov[k]], int(pl[k].get("rot", 0)))
	status.text = "Loaded solver sample (%d turns)." % int(smp.turns)
	_changed()


# --------------------------------------------------------- files & play ----

func _playtest() -> void:
	var d := export_dict()
	var L = Level.from_dict(d)
	if not L.errors.is_empty():
		status.text = "Fix the level errors first."
		return
	d["id"] = "workshop"
	main.playtest(d, func(): main.show_editor(d))


func _slug() -> String:
	var s := str(meta.title).to_lower().strip_edges()
	var out := ""
	for ch in s:
		out += ch if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9") else "_"
	return out if out != "" else "level"


func _save() -> void:
	DirAccess.make_dir_recursive_absolute(SAVE_DIR)
	var path := "%s/%s.json" % [SAVE_DIR, _slug()]
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		status.text = "Could not save to " + path
		return
	f.store_string(JSON.stringify(export_dict(), "\t"))
	f.close()
	status.text = "Saved to %s" % ProjectSettings.globalize_path(path)
	_fill_load_list()


func _export() -> void:
	var text := JSON.stringify(export_dict(), "\t")
	DisplayServer.clipboard_set(text)
	if OS.has_feature("web"):
		JavaScriptBridge.download_buffer(text.to_utf8_buffer(), _slug() + ".json", "application/json")
		status.text = "Downloaded %s.json (also copied to the clipboard)." % _slug()
	else:
		DirAccess.make_dir_recursive_absolute("user://exports")
		var path := "user://exports/%s.json" % _slug()
		var f := FileAccess.open(path, FileAccess.WRITE)
		if f:
			f.store_string(text)
			f.close()
		status.text = "Exported to %s and copied to the clipboard." % ProjectSettings.globalize_path(path)


func _import_clipboard() -> void:
	var parsed = JSON.parse_string(DisplayServer.clipboard_get())
	if not parsed is Dictionary or not parsed.has("map"):
		status.text = "The clipboard does not hold level JSON."
		return
	import_dict(parsed)
	_sync_fields()
	_changed()
	status.text = "Imported from the clipboard."


var _load_entries: Array = []


func _fill_load_list() -> void:
	load_opt.clear()
	_load_entries = []
	load_opt.add_item("Open…")
	_load_entries.append(null)
	var dir := DirAccess.open(SAVE_DIR)
	if dir:
		for f in dir.get_files():
			if f.ends_with(".json"):
				load_opt.add_item("Saved: " + f.get_basename())
				_load_entries.append(SAVE_DIR + "/" + f)
	if main and main.campaign.has("levels"):
		for lv in main.campaign.levels:
			load_opt.add_item("Campaign %s %s" % [lv.id, lv.title])
			_load_entries.append(lv)


func _on_load_selected(i: int) -> void:
	var e = _load_entries[i]
	if e == null:
		return
	var d = e
	if e is String:
		d = JSON.parse_string(FileAccess.get_file_as_string(e))
	if d is Dictionary:
		import_dict(d)
		sel_piece = -1
		sel_insp = -1
		_solver_text = ""
		_sync_fields()
		_changed()
		status.text = "Opened %s." % str(d.get("title", ""))
	load_opt.select(0)


# ------------------------------------------------------------- grid view ----

class GridView extends Control:
	var editor
	var _last := Vector2i(-1, -1)
	var _down := -1

	func _cell_size() -> float:
		return floorf(minf((size.x - 40.0) / editor.w, (size.y - 40.0) / editor.h))

	func _origin() -> Vector2:
		var cs := _cell_size()
		return (size - Vector2(editor.w, editor.h) * cs) * 0.5

	func to_cell(p: Vector2) -> Vector2i:
		var cs := _cell_size()
		var q := (p - _origin()) / cs
		return Vector2i(floori(q.x), floori(q.y))

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton:
			if event.pressed:
				_down = event.button_index
				_last = to_cell(event.position)
				editor.cell_input(_last, event.button_index, true, false)
			else:
				_down = -1
		elif event is InputEventMouseMotion and _down == MOUSE_BUTTON_LEFT:
			var c := to_cell(event.position)
			if c != _last:
				_last = c
				editor.cell_input(c, MOUSE_BUTTON_LEFT, true, true)

	func _draw() -> void:
		var e = editor
		var cs := _cell_size()
		var o := _origin()
		var font := get_theme_default_font()
		var tile_col := {"#": Color("#3a434c"), ".": Color("#cfc7b6"), "D": Color("#f2b84b"), "*": Color("#d9534a"),
			"=": Color("#a89f8c"), "@": Color("#7f8fa0"), "&": Color("#7f8fa0"), "%": Color("#c86a64")}
		for y in range(e.h):
			for x in range(e.w):
				var ch: String = e.grid[y][x]
				var r := Rect2(o + Vector2(x, y) * cs, Vector2(cs, cs))
				var col: Color = tile_col.get(ch, Color("#cfc7b6"))
				if ch in [">", "v", "<", "^"]:
					col = Color("#6d7680")
				elif ch >= "a" and ch <= "h":
					col = Color("#e3c34f")
				elif ch >= "A" and ch <= "H":
					col = Color("#e0703a")
				elif ch >= "1" and ch <= "9":
					col = Color("#78b0d8")
				draw_rect(r.grow(-1), col)
				if ch != "#" and ch != ".":
					var glyph: String = {">": "→", "v": "↓", "<": "←", "^": "↑", "@": "↻", "&": "↺", "*": "●", "D": "EXIT", "=": "▲", "%": "U"}.get(ch, ch)
					draw_string(font, r.position + Vector2(4, cs * 0.62), glyph, HORIZONTAL_ALIGNMENT_CENTER, cs - 8, int(cs * (0.22 if ch == "D" else 0.4)), Color(0, 0, 0, 0.65))
		# cargo
		var snap = e.history[e.step] if e.step >= 0 and e.step < e.history.size() else null
		for i in range(e.pieces.size()):
			var p: Dictionary = e.pieces[i]
			var col := Style.piece_color({"kind": p.kind, "group": 0 if p.group == "a" else 1}, i)
			if p.fixed:
				col = col.darkened(0.35)
			for c in p.cells:
				var r := Rect2(o + Vector2(c) * cs, Vector2(cs, cs)).grow(-cs * 0.08)
				draw_rect(r, col)
				# bridge to neighbouring cells of the same piece so it reads as one load
				if p.cells.has(c + Vector2i(1, 0)):
					draw_rect(Rect2(r.position + Vector2(r.size.x, 0), Vector2(cs * 0.16, r.size.y)), col)
				if p.cells.has(c + Vector2i(0, 1)):
					draw_rect(Rect2(r.position + Vector2(0, r.size.y), Vector2(r.size.x, cs * 0.16)), col)
				if i == e.sel_piece:
					draw_rect(r, Style.AMBER, false, 3.0)
				var glyph := ""
				match p.kind:
					"arrow": glyph = ["→", "↓", "←", "↑"][int(p.dir)]
					"parcel": glyph = "P" if int(p.deliver) == 0 else "P%d" % int(p.deliver)
					"crystal": glyph = "◆"
					"contraband": glyph = "?"
					"clock": glyph = "◷"
					"phase": glyph = ["◐", "◑"][int(p.phase)]
					"toggle": glyph = "⇄" + str(p.group)
					"wheel": glyph = "⊙"
					"tall": glyph = "▮"
					"magnet": glyph = "∩"
				if int(p.layer) > 0:
					glyph += "↑"
				if glyph != "":
					draw_string(font, r.position + Vector2(0, r.size.y * 0.65), glyph, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(cs * 0.38), Color(0.1, 0.1, 0.1))
			# borders between cells of different pieces
			for c in p.cells:
				for d in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
					if not p.cells.has(c + d):
						var a := o + (Vector2(c) + Vector2(0.5, 0.5) + Vector2(d) * 0.5) * cs
						var t := Vector2(-d.y, d.x) * cs * 0.5
						draw_line(a - t, a + t, Color(0, 0, 0, 0.55), 2.0)
		for c in e.draft:
			draw_rect(Rect2(o + Vector2(c) * cs, Vector2(cs, cs)).grow(-cs * 0.12), Color(Style.CYAN, 0.6))
		# simulation trail and inspectors
		if snap != null:
			for k in range(snap.insp.size()):
				var pts := PackedVector2Array()
				for j in range(e.step + 1):
					var a2: Dictionary = e.history[j].insp[k]
					pts.append(o + (Vector2(a2.x, a2.y) + Vector2(0.5, 0.5)) * cs)
				if pts.size() > 1:
					draw_polyline(pts, Color(Style.INSPECTOR_COLORS.get(e.inspectors[k].name, Style.AMBER), 0.7), 3.0)
			for ev in snap.events:
				if ev.type in ["crystal", "caught", "fail"]:
					draw_rect(Rect2(o + Vector2(int(ev.at[0]), int(ev.at[1])) * cs, Vector2(cs, cs)), Color(1, 0, 0, 0.5))
			if e.step == e.history.size() - 1 and not e.sim_result.won:
				var fa: Array = e.sim_result.get("fail_at", [-1, -1])
				if int(fa[0]) >= 0:
					draw_rect(Rect2(o + Vector2(int(fa[0]), int(fa[1])) * cs, Vector2(cs, cs)), Style.RED, false, 4.0)
		for k in range(e.inspectors.size()):
			var a: Dictionary = e.inspectors[k]
			var pos := Vector2(a.at)
			var dir := int(a.dir)
			var gone := false
			if snap != null and k < snap.insp.size():
				pos = Vector2(snap.insp[k].x, snap.insp[k].y)
				dir = int(snap.insp[k].dir)
				gone = snap.insp[k].gone
			if gone:
				continue
			var cpos := o + (pos + Vector2(0.5, 0.5)) * cs
			var col: Color = Style.INSPECTOR_COLORS.get(a.name, Style.AMBER)
			draw_circle(cpos, cs * 0.33, col)
			if k == e.sel_insp:
				draw_arc(cpos, cs * 0.4, 0, TAU, 32, Style.INK, 3.0)
			var dv := Vector2([1, 0, -1, 0][dir], [0, 1, 0, -1][dir])
			var tip := cpos + dv * cs * 0.45
			var side := Vector2(-dv.y, dv.x) * cs * 0.14
			draw_colored_polygon(PackedVector2Array([tip, cpos + dv * cs * 0.22 + side, cpos + dv * cs * 0.22 - side]), Style.INK)
			draw_string(font, cpos - Vector2(cs * 0.3, -cs * 0.12), char(65 + k), HORIZONTAL_ALIGNMENT_CENTER, cs * 0.6, int(cs * 0.32), Color(0.1, 0.1, 0.1))
