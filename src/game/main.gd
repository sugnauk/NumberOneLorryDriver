extends Node
## Root of the game. Owns the 3D world (lighting, camera, board) and switches
## between screens drawn on a CanvasLayer above it.

const Campaign = preload("res://src/sim/campaign.gd")
const Level = preload("res://src/sim/level.gd")
const Style = preload("res://src/game/style.gd")
const BoardView = preload("res://src/game/board_view.gd")
const CameraRig = preload("res://src/game/camera_rig.gd")
const PlayScreen = preload("res://src/game/play_screen.gd")
const Menus = preload("res://src/ui/menus.gd")
const Cargo = preload("res://src/game/cargo.gd")

var save
var audio
var campaign := {}
var world: Node3D
var board
var rig
var env: Environment
var sun: DirectionalLight3D
var ui: CanvasLayer
var fader: ColorRect           # dips to black between one lorry leaving and the next arriving
var _fade_tween: Tween
var screen: Control
var current_index := -1
var orbit := false
var _orbit_t := 0.0


func _ready() -> void:
	save = get_node("/root/Save")
	audio = get_node("/root/Sfx")
	campaign = Campaign.load_campaign()
	_build_world()
	ui = CanvasLayer.new()
	add_child(ui)
	var fl := CanvasLayer.new()
	fl.layer = 20
	add_child(fl)
	fader = ColorRect.new()
	fader.color = Color(0.06, 0.07, 0.08, 0.0)
	fader.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fader.set_anchors_preset(Control.PRESET_FULL_RECT)
	fl.add_child(fader)
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	get_tree().root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	apply_ui_scale()
	get_tree().root.size_changed.connect(apply_ui_scale)
	var args := OS.get_cmdline_user_args()
	if "--play" in args:
		play_level(int(args[args.find("--play") + 1]))
	elif "--editor" in args:
		var ei := args.find("--editor")
		var lvl: Dictionary = {}
		if ei + 1 < args.size() and args[ei + 1].is_valid_int():
			lvl = campaign.levels[int(args[ei + 1])]
		show_editor(lvl)
		if "--autosolve" in args:
			screen._solve()
			await get_tree().create_timer(0.5).timeout
			screen._simulate()
			screen.play = false
			if "--step" in args:
				screen._seek(int(args[args.find("--step") + 1]))
	elif "--settings" in args:
		show_settings()
	elif "--credits" in args:
		show_credits()
	elif "--ledger" in args:
		if "--demo" in args:   # screenshot data, kept in memory only
			var k := 0
			for id in Cargo.OBJECTS:
				if k % 3 != 1:
					save.data.ledger[id] = 1 + (k * 7) % 5
				k += 1
		show_ledger()
		if "--open" in args:
			var oid := args[args.find("--open") + 1]
			get_tree().create_timer(1.0).timeout.connect(func(): screen.open_id(oid))
	elif "--select" in args:
		show_select(int(args[args.find("--select") + 1]))
	else:
		show_title()
	_automation(args)


## Command-line hooks used by screenshots and smoke tests:
##   --autosolve        load the level's stored solution and start the inspection
##   --step N           jump playback to snapshot N
##   --leave S          wave the lorry off to the next shipment after S seconds
##   --shot FILE        save a screenshot after --after seconds, then quit
##   --smoke [N]        play the stored solution of every Nth level through the
##                      real UI at high speed, visit every screen, exit 1 on failure
func _automation(args: PackedStringArray) -> void:
	if "--smoke" in args:
		_smoke(args)
		return
	if "--autosolve" in args and screen and screen.has_method("start_inspection"):
		var lv: Dictionary = campaign.levels[current_index]
		for k in range(lv.solution.size()):
			screen.place[k] = lv.solution[k]
			screen.hand_rot[k] = int(lv.solution[k].get("rot", 0))
		screen._show_edit_board()
		screen._refresh_hold()
		if "--edit" not in args:
			screen.start_inspection()
			if "--step" in args:
				screen.playing = false
				screen.seek(int(args[args.find("--step") + 1]))
	if "--select-piece" in args and screen and screen.has_method("select_piece"):
		screen.select_piece(int(args[args.find("--select-piece") + 1]))
		screen.hover = Vector2i(2, 2)
		screen._update_ghost()
	if "--leave" in args and screen and screen.has_method("_drive_off"):
		var s := screen
		get_tree().create_timer(float(args[args.find("--leave") + 1])).timeout.connect(func():
			if is_instance_valid(s):
				s._drive_off())
	if "--topdown" in args:
		rig.toggle_top_down()
	if "--shot" in args:
		var path := args[args.find("--shot") + 1]
		var after := float(args[args.find("--after") + 1]) if "--after" in args else 2.0
		await get_tree().create_timer(after).timeout
		if "--noui" in args:
			# concept art: the 3D scene alone
			for n in get_tree().root.find_children("*", "CanvasLayer", true, false):
				n.visible = false
			for n in get_tree().root.find_children("*", "Control", true, false):
				if n.get_parent() is Node3D or n.get_parent() == get_tree().root or not (n.get_parent() is Control):
					n.visible = false
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(path)
		print("screenshot saved ", path)
		get_tree().quit()


## Touch controls: a tap previews the held piece, a second tap on the outline
## loads it, and a two-finger spread zooms in.
func _smoke_touch() -> bool:
	play_level(0)
	await get_tree().process_frame
	await get_tree().process_frame
	var ps = screen
	for k in range(ps.place.size()):
		ps.place[k] = null
	ps._show_edit_board()
	ps.select_piece(0)
	var target := Vector2i(-1, -1)
	var at := Vector2.ZERO
	for y in range(ps.L.h):
		for x in range(ps.L.w):
			var c := Vector2i(x, y)
			if ps.can_place(0, ps._place_for(0, c)) != "":
				continue
			var p: Vector2 = rig.cam.unproject_position(board.to_global(board.cell_pos(c)))
			if board.pick(rig.cam, p, ps._full_place()) == c:
				target = c
				at = p
				break
		if target.x >= 0:
			break
	var ok := target.x >= 0
	var send := func(kind: String, pos: Vector2):
		var e: InputEvent
		if kind == "move":
			e = InputEventMouseMotion.new()
			e.button_mask = MOUSE_BUTTON_MASK_LEFT
		else:
			e = InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = kind == "down"
		e.device = InputEvent.DEVICE_ID_EMULATION
		e.position = pos
		ps._input(e)
		ps._unhandled_input(e)
	if ok:
		ps.selected = -1
		ps.touch_mode = true
		# a piece still in the hold turns from its card's corner button
		var r0: int = ps.hand_rot[0]
		ps.rotate_card(0)
		var card_turns: bool = ps.hand_rot[0] == posmod(r0 + 1, 4) and ps.place[0] == null
		for t in range(3):
			ps.rotate_card(0)
		ok = card_turns and ps.hand_rot[0] == r0 and ps.hold_cards[0].has_meta("rot_btn")
		# drag a card out onto the trailer: it lands where the finger lets go
		# (the piece rides a little above the finger so it stays visible)
		ps._on_card_down(0)
		ps.press_pos = Vector2(-400, -400)
		send.call("move", at - ps._drag_lift())
		send.call("up", at - ps._drag_lift())
		ok = ps.place[0] != null and ps.focus_piece == 0 and ps.selected == -1
		ps._update_piece_bar()
		var vr := Rect2(Vector2.ZERO, ps.get_viewport_rect().size)
		ok = ok and ps.piece_bar.visible and vr.encloses(ps.piece_bar.get_rect())
		print("SMOKE touch drag-out %s, bar at %s" % [str(ps.place[0]), str(ps.piece_bar.get_rect())])
		# the floating Rotate turns it in place (or explains why it can't)
		ps.rotate_placed(0)
		ok = ok and ps.place[0] != null
		# tapping a loaded piece shows its bar; dragging it off the trailer leaves it be
		var here: Vector2 = rig.cam.unproject_position(board.to_global(board.cell_pos(ps.L.cells_of(ps.mov[0], ps.place[0])[0])))
		ps.focus_piece = -1
		send.call("down", here)
		send.call("up", here)
		ok = ok and ps.focus_piece == 0
		var before: Dictionary = ps.place[0].duplicate()
		send.call("down", here)
		send.call("move", here + Vector2(0, 40))
		send.call("up", Vector2(4, 4))
		ok = ok and ps.place[0] == before and ps.selected == -1
		# Clear all asks twice; Undo brings everything back
		ps._clear_pressed()
		ok = ok and ps.place[0] != null and ps.clear_armed
		ps._clear_pressed()
		ok = ok and ps.place[0] == null
		ps.undo()
		ok = ok and ps.place[0] != null
		print("SMOKE touch checks so far: %s" % ok)
		# cargo waiting on the dock: press it there and drag it onto the trailer
		ps.return_to_hold(0)
		ps.hand_rot[0] = r0  # the turn it had when the target cell was chosen
		var rect: Rect2 = board.dock_rects.get(ps.mov[0], Rect2())
		var dock_at: Vector2 = rig.cam.unproject_position(board.to_global(
			Vector3(rect.get_center().x, board.DOCK_Y + 0.3, rect.get_center().y)))
		var found: int = board.pick_dock(rig.cam, dock_at)
		send.call("down", dock_at)
		send.call("move", at - ps._drag_lift())
		send.call("up", at - ps._drag_lift())
		print("SMOKE dock pick %d, placed %s" % [found, str(ps.place[0])])
		ok = ok and found == ps.mov[0] and ps.place[0] != null
		# hints must work around the player's own (possibly wrong) placement
		var n := 0
		while n < 20 and ps.reveal_piece():
			n += 1
		ok = ok and not ps.place.has(null) and ps._hint_target().is_empty()
		# hinted pieces survive Unload all, undo, and attempts to pick them up
		ps.reset_all()
		ps.undo()
		ps.undo()
		for j in ps.hinted:
			ps.return_to_hold(j)
			ps.select_piece(j)
			ok = ok and ps.place[j] != null and ps.selected != j
		ok = ok and not ps.hinted.is_empty()
	var z0: float = rig.zoom
	var pts := [Vector2(500, 400), Vector2(600, 400)]
	for k in range(2):
		var t := InputEventScreenTouch.new()
		t.index = k
		t.pressed = true
		t.position = pts[k]
		ps._input(t)
	var d := InputEventScreenDrag.new()
	d.index = 1
	d.position = Vector2(700, 400)
	ps._input(d)
	ok = ok and rig.zoom < z0 and ps.pinching
	for k in range(2):
		var t := InputEventScreenTouch.new()
		t.index = k
		t.pressed = false
		ps._input(t)
	ok = ok and not ps.pinching
	print("SMOKE touch %s" % ("ok" if ok else "FAILED (cell %s)" % str(target)))
	return ok


func _smoke(args: PackedStringArray) -> void:
	var stride := 1
	var at := args.find("--smoke")
	if at + 1 < args.size() and args[at + 1].is_valid_int():
		stride = maxi(1, int(args[at + 1]))
	var bad := 0
	for screen_name in ["title", "select", "settings", "credits", "ledger", "editor"]:
		match screen_name:
			"title": show_title()
			"select": show_select(0)
			"settings": show_settings()
			"credits": show_credits()
			"ledger": show_ledger()
			"editor": show_editor({})
		await get_tree().process_frame
		await get_tree().process_frame
		print("SMOKE screen ", screen_name, " ok")
	if not await _smoke_touch():
		bad += 1
	var i := 0
	while i < campaign.levels.size():
		var lv: Dictionary = campaign.levels[i]
		play_level(i)
		await get_tree().process_frame
		# load the trailer purely by asking for hints, from empty
		for k in range(screen.place.size()):
			screen.place[k] = null
		var reveals := 0
		while reveals < 3 * lv.solution.size() and screen.reveal_piece():
			reveals += 1
		if screen.place.has(null):
			print("SMOKE level %s hint loading incomplete" % lv.id)
			bad += 1
		screen._show_edit_board()
		screen._refresh_hold()
		screen.start_inspection()
		screen.speed = 60.0
		var frames := 0
		while screen.mode == "play" and screen.play_index < screen.history.size() - 1 and frames < 3000:
			await get_tree().process_frame
			frames += 1
		var won: bool = screen.sim_result.get("won", false)
		print("SMOKE level %s %s (%d frames)" % [lv.id, "won" if won else "FAILED " + str(screen.sim_result.get("fail", "")), frames])
		if not won:
			bad += 1
		i += stride
	print("SMOKE %s" % ("OK" if bad == 0 else "FAILED"))
	get_tree().quit(1 if bad > 0 else 0)


func _build_world() -> void:
	world = Node3D.new()
	add_child(world)
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#2b2420")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#b8a48e")
	env.ambient_light_energy = 0.42
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.0
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.glow_bloom = 0.05
	we.environment = env
	world.add_child(we)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -58, 0)    # low, late-afternoon sun: long warm shadows
	sun.light_energy = 1.0
	sun.light_color = Color("#ffd3a0")
	sun.shadow_enabled = true
	sun.shadow_blur = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 60.0
	sun.shadow_bias = 0.03
	world.add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-30, 140, 0)
	fill.light_energy = 0.3
	fill.light_color = Color("#8fa2d8")
	world.add_child(fill)
	rig = CameraRig.new()
	world.add_child(rig)
	board = BoardView.new()
	world.add_child(board)


func set_mood(night: bool) -> void:
	env.background_color = Color("#0e1016") if night else Color("#2b2420")
	env.ambient_light_color = Color("#6a6f99") if night else Color("#b8a48e")
	env.ambient_light_energy = 0.4 if night else 0.42
	sun.light_energy = 0.5 if night else 1.0
	sun.light_color = Color("#b9c9ff") if night else Color("#ffd3a0")


func sfx(name: String, pitch := 1.0, db := 0.0) -> void:
	audio.play(name, pitch, db)


func apply_ui_scale() -> void:
	var root := get_tree().root
	root.content_scale_factor = clampf(float(save.setting("ui_scale", 1.0)), 0.8, 1.5)
	# Small screens (phones) get a smaller design size so text stays legible;
	# portrait screens get a portrait design size.
	root.content_scale_size = design_size(Vector2(root.size), DisplayServer.screen_get_scale())


## The design resolution for a window of `win` pixels at `dpr` pixels per CSS
## pixel: 1600x900 on desktops, scaled down on phones so that one design pixel
## is at least ~0.7 CSS pixels (a full CSS pixel on phones).
static func design_size(win: Vector2, dpr: float) -> Vector2i:
	if win.x < 2 or win.y < 2:
		return Vector2i(1600, 900)
	var css := win / maxf(dpr, 1.0)
	# phones (short side under 600 CSS px) draw the UI at full size: one
	# design pixel per CSS pixel, so buttons are real thumb-sized targets
	var k := 1.0 if minf(css.x, css.y) < 600.0 else 0.72
	if css.x >= css.y:
		var h := clampf(css.y / k, 360.0, 900.0)
		return Vector2i(int(h * 16.0 / 9.0), int(h))
	var w := clampf(css.x / k, 340.0, 900.0)
	return Vector2i(int(w), int(w * 16.0 / 9.0))


func _set_screen(s: Control) -> void:
	if screen:
		screen.queue_free()
	screen = s
	ui.add_child(s)
	audio.start_background()
	if fader.color.a > 0.0:
		_fade(0.0, 0.45)


func fade_out(secs: float) -> void:
	_fade(1.0, secs)


func _fade(to: float, secs: float) -> void:
	if _fade_tween:
		_fade_tween.kill()
	fader.mouse_filter = Control.MOUSE_FILTER_STOP if to > 0.0 else Control.MOUSE_FILTER_IGNORE
	_fade_tween = create_tween()
	_fade_tween.tween_property(fader, "color:a", to, secs)


# --- campaign navigation -------------------------------------------------------

func global_index(id: String) -> int:
	for i in range(campaign.levels.size()):
		if str(campaign.levels[i].id) == id:
			return i
	return -1


func chapter_of(index: int) -> int:
	if index < 0 or index >= campaign.levels.size():
		return 0
	var n := int(campaign.levels[index].chapter)
	for ci in range(campaign.chapters.size()):
		if int(campaign.chapters[ci].number) == n:
			return ci
	return 0


func chapter_unlocked(ci: int) -> bool:
	if ci == 0 or bool(save.setting("dev", false)):
		return true
	var prev: Dictionary = campaign.chapters[ci - 1]
	var ids: Array = prev.levels.map(func(l): return str(l.id))
	var need := maxi(1, ceili(ids.size() * 0.6))
	return save.completed_count(ids) >= need and chapter_unlocked(ci - 1)


func level_unlocked(i: int) -> bool:
	if i < 0 or i >= campaign.levels.size():
		return false
	if bool(save.setting("dev", false)):
		return true
	if not chapter_unlocked(chapter_of(i)):
		return false
	var idx := int(campaign.levels[i].get("index_in_chapter", 1))
	if idx <= 2:
		return true
	# one shipment may be skipped at a time
	return save.is_done(str(campaign.levels[i - 1].id)) or save.is_done(str(campaign.levels[i - 2].id))


func next_level_index() -> Dictionary:
	for i in range(campaign.levels.size()):
		if not save.is_done(str(campaign.levels[i].id)) and level_unlocked(i):
			return {"index": i, "title": str(campaign.levels[i].title)}
	return {"index": 0, "title": str(campaign.levels[0].title) if not campaign.levels.is_empty() else ""}


# --- screens -------------------------------------------------------------------

func _showcase() -> void:
	if campaign.levels.is_empty():
		return
	var lv: Dictionary = campaign.levels[mini(2, campaign.levels.size() - 1)]
	var L = Level.from_dict(lv)
	board.dock_enabled = false
	board.build(L)
	set_mood(false)
	if lv.has("solution"):
		var mov: Array[int] = L.movable_indices()
		var full := []
		full.resize(L.pieces.size())
		for i in range(L.pieces.size()):
			if L.pieces[i].fixed:
				full[i] = L.pieces[i].place
		for k in range(mov.size()):
			full[mov[k]] = lv.solution[k]
		var solid := []
		for i in range(L.pieces.size()):
			solid.append(true)
		board.show_edit(full, solid)
	rig.view_rect = Rect2(0, 0, 1, 1)
	rig.frame(board.center(), L.w, L.h, 1.6)
	rig.zoom = 0.9
	rig.pan = Vector3(-1.5, 0, 1.5)
	orbit = true


func show_title() -> void:
	_showcase()
	_set_screen(Menus.Title.new(self))


func show_select(chapter: int) -> void:
	orbit = true
	_set_screen(Menus.Select.new(self, chapter))


func show_settings() -> void:
	_set_screen(Menus.Settings.new(self))


func show_ledger() -> void:
	_set_screen(Menus.Ledger.new(self))


func show_credits() -> void:
	_set_screen(Menus.Credits.new(self))


func play_level(i: int) -> void:
	if campaign.levels.is_empty():
		return
	i = clampi(i, 0, campaign.levels.size() - 1)
	current_index = i
	orbit = false
	var lv: Dictionary = campaign.levels[i]
	set_mood(int(lv.chapter) == 10)
	var ps = PlayScreen.new()
	_set_screen(ps)
	ps.setup(self, lv)
	ps.back_requested.connect(func(): show_select(chapter_of(i)))
	ps.next_requested.connect(func():
		if i + 1 < campaign.levels.size():
			play_level(i + 1)
		else:
			show_select(chapter_of(i)))


func playtest(data: Dictionary, on_back: Callable) -> void:
	orbit = false
	set_mood(false)
	var ps = PlayScreen.new()
	_set_screen(ps)
	ps.setup(self, data, true)
	ps.back_requested.connect(on_back)


func show_editor(data: Dictionary) -> void:
	orbit = false
	var Editor = load("res://src/editor/editor_screen.gd")
	var ed = Editor.new()
	_set_screen(ed)
	ed.setup(self, data)


func _process(delta: float) -> void:
	if orbit:
		_orbit_t += delta
		rig.pan = Vector3(-1.5 + sin(_orbit_t * 0.15) * 0.6, 0, 1.5 + cos(_orbit_t * 0.15) * 0.4)
