extends RefCounted
## Title, shipment select and settings screens.

const Style = preload("res://src/game/style.gd")
const Flavour = preload("res://src/game/flavour.gd")
const Cargo = preload("res://src/game/cargo.gd")
const LedgerPack = preload("res://src/ui/ledger_pack.gd")
const W = preload("res://src/ui/widgets.gd")


static func _vbox(sep := 12) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v


static func _center(child: Control) -> CenterContainer:
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.add_child(child)
	return c


class Title extends Control:
	## The title is a Ministry form clipped to a board over the yard, with the
	## start button as a red rubber stamp.
	var main
	var card: PanelContainer
	var box: VBoxContainer
	var big: Array = []
	var wides: Array = []
	var grid: GridContainer
	var approved: Control
	var subtitle: Label

	func _init(m) -> void:
		main = m
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var shade := ColorRect.new()
		shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		shade.color = Color(0.06, 0.04, 0.02, 0.25)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(shade)
		card = PanelContainer.new()
		card.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 34))
		card.set_anchors_preset(Control.PRESET_CENTER_LEFT)
		card.grow_vertical = Control.GROW_DIRECTION_BOTH
		card.rotation_degrees = -1.2
		add_child(card)
		card.add_child(W.Ruled.new(30.0, 150.0, false))
		var v := VBoxContainer.new()
		box = v
		v.add_theme_constant_override("separation", 10)
		card.add_child(v)
		var form := Style.label("MINISTRY OF CONTAINERS  ·  FORM LD-1", 13, Style.MUTED)
		form.add_theme_font_override("font", Style.font_type)
		v.add_child(form)
		var t1 := Style.label("NUMBER ONE", 78, Style.INK, true, true)
		var name_box := VBoxContainer.new()
		name_box.add_theme_constant_override("separation", -22)
		name_box.add_child(t1)
		var t2 := Style.label("LORRY DRIVER", 78, Style.STAMP, true, true)
		name_box.add_child(t2)
		v.add_child(name_box)
		big = [t1, t2]
		var sub := Style.label("A packing puzzle about clockwork inspectors. Load the trailer: the gaps you leave are their only route.", 18, Style.MUTED)
		sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sub.custom_minimum_size.x = 470
		subtitle = sub
		v.add_child(sub)
		var driver := Style.label("Driver: ______________    Depot: 7", 15, Style.INK)
		driver.add_theme_font_override("font", Style.font_type)
		v.add_child(driver)
		var gap := Control.new()
		gap.custom_minimum_size.y = 8
		v.add_child(gap)
		var next: Dictionary = main.next_level_index()
		var cont := Style.button(("Continue: %s  ▶" % next.title) if next.index > 0 else "Start shift  ▶", func(): main.play_level(next.index))
		Style.stamp_button(cont, 26)
		cont.custom_minimum_size = Vector2(420, 62)
		cont.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		wides.append(cont)
		v.add_child(cont)
		grid = GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", 10)
		grid.add_theme_constant_override("v_separation", 10)
		v.add_child(grid)
		grid.add_child(Style.button("Shipments", func(): main.show_select(-1)))
		grid.add_child(Style.button("Transport ledger", func(): main.show_ledger()))
		grid.add_child(Style.button("Settings", func(): main.show_settings()))
		grid.add_child(Style.button("Credits", func(): main.show_credits()))
		if bool(main.save.setting("dev", false)):
			grid.add_child(Style.button("Level workshop", func(): main.show_editor({})))
		for b in grid.get_children():
			(b as Button).custom_minimum_size = Vector2(205, 48)
		var foot := Style.label("Progress saves automatically on this device.", 12, Style.MUTED)
		foot.add_theme_font_override("font", Style.font_type)
		v.add_child(foot)
		var layer := W.overlay(card)
		layer.add_child(W.Clip.new(34 * 0.6))
		approved = W.Stamp.new("APPROVED", Style.STAMP, 14.0, 30, "DEPOT 7")
		approved.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		approved.offset_left = -approved.size.x + 14
		approved.offset_right = 14
		approved.offset_top = -6
		approved.offset_bottom = -6 + approved.size.y
		approved.modulate.a = 0.8
		layer.add_child(approved)

	func _ready() -> void:
		get_viewport().size_changed.connect(_fit)
		_fit()
		_fit.call_deferred()   # labels report their new font size a frame later

	## Narrow (portrait) screens: the form fills the width, smaller title.
	func _fit() -> void:
		var vp := get_viewport_rect().size
		var narrow := vp.x < 760
		var cw := (vp.x - 24.0) if narrow else 540.0
		var pad := 18.0 if narrow else 34.0
		card.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, int(pad)))
		card.custom_minimum_size.x = cw
		card.offset_left = 12 if narrow else maxf(40.0, vp.x * 0.05)
		card.offset_right = card.offset_left + cw
		card.rotation_degrees = 0.0 if narrow else -1.2
		for t in big:
			t.add_theme_font_size_override("font_size", 50 if narrow else 78)
		var inner := cw - 2 * pad
		subtitle.custom_minimum_size.x = inner
		for b in wides:
			b.custom_minimum_size.x = minf(420, inner)
		for b in grid.get_children():
			(b as Button).custom_minimum_size.x = (inner - 10) * 0.5
		approved.visible = not narrow
		card.reset_size()
		card.offset_top = -card.get_combined_minimum_size().y * 0.5
		card.offset_bottom = card.get_combined_minimum_size().y * 0.5


class Select extends Control:
	var main
	var chapter := 0
	var levels_box: GridContainer
	var chapter_title: Label
	var chapter_blurb: Label
	var root: BoxContainer
	var left: VBoxContainer
	var scroll: ScrollContainer
	var chapter_buttons: Array = []
	var narrow := false

	func _init(m, ch: int) -> void:
		main = m
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.color = Color(Style.DESK, 0.88)
		add_child(bg)
		root = BoxContainer.new()
		root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		root.offset_left = 40
		root.offset_top = 30
		root.offset_right = -40
		root.offset_bottom = -30
		root.add_theme_constant_override("separation", 28)
		add_child(root)
		left = VBoxContainer.new()
		left.add_theme_constant_override("separation", 6)
		left.custom_minimum_size.x = 380
		root.add_child(left)
		var head := HBoxContainer.new()
		head.add_child(Style.button("◀ Depot", func(): main.show_title()))
		left.add_child(head)
		left.add_child(Style.label("SHIPPING SCHEDULE", 34, Style.LIGHT, true, true))
		scroll = ScrollContainer.new()
		scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
		scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		left.add_child(scroll)
		var list := VBoxContainer.new()
		list.add_theme_constant_override("separation", 6)
		list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		scroll.add_child(list)
		var chapters: Array = main.campaign.chapters
		for ci in range(chapters.size()):
			var c: Dictionary = chapters[ci]
			var ids: Array = c.levels.map(func(l): return str(l.id))
			var done: int = main.save.completed_count(ids)
			var open: bool = main.chapter_unlocked(ci)
			var b := Style.button("", func(): _show_chapter(ci))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.text = "%2d  %s%s" % [int(c.number), c.title, "" if open else "   (locked)"]
			b.disabled = not open
			b.custom_minimum_size = Vector2(360, 50)
			var count := Style.label("%d/%d" % [done, ids.size()], 15, Style.OK if done == ids.size() else Style.MUTED, true)
			count.add_theme_font_override("font", Style.font_type)
			count.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 14)
			count.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(count)
			list.add_child(b)
			chapter_buttons.append(b)
		# the chapter's shipments are dockets on a clipped sheet
		var sheet := PanelContainer.new()
		sheet.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 28))
		sheet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
		root.add_child(sheet)
		var rscroll := ScrollContainer.new()
		rscroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rscroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rscroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		sheet.add_child(rscroll)
		W.overlay(sheet).add_child(W.Clip.new(28 * 0.6))
		var right := VBoxContainer.new()
		right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		right.add_theme_constant_override("separation", 12)
		rscroll.add_child(right)
		var form := Style.label("MINISTRY OF CONTAINERS  ·  SHIPPING SCHEDULE", 12, Style.MUTED)
		form.add_theme_font_override("font", Style.font_type)
		right.add_child(form)
		chapter_title = Style.label("", 44, Style.INK, true, true)
		right.add_child(chapter_title)
		chapter_blurb = Style.label("", 18, Style.MUTED)
		chapter_blurb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		right.add_child(chapter_blurb)
		levels_box = GridContainer.new()
		levels_box.columns = 3
		levels_box.add_theme_constant_override("h_separation", 12)
		levels_box.add_theme_constant_override("v_separation", 12)
		right.add_child(levels_box)
		if ch < 0:
			ch = main.chapter_of(main.next_level_index().index)
		_show_chapter(ch)

	func _ready() -> void:
		get_viewport().size_changed.connect(_fit)
		_fit()

	## Portrait screens stack the chapter list above the shipments.
	func _fit() -> void:
		var vp := get_viewport_rect().size
		narrow = vp.x < 1000
		root.vertical = narrow
		var mx := 16.0 if narrow else 40.0
		root.offset_left = mx
		root.offset_right = -mx
		root.offset_top = 16 if narrow else 30
		root.offset_bottom = -(16 if narrow else 30)
		root.add_theme_constant_override("separation", 12 if narrow else 28)
		left.custom_minimum_size.x = 0 if narrow else 380
		scroll.custom_minimum_size.y = vp.y * 0.28 if narrow else 0
		scroll.size_flags_vertical = Control.SIZE_FILL if narrow else Control.SIZE_EXPAND_FILL
		for b in chapter_buttons:
			b.custom_minimum_size.x = 0 if narrow else 360
		chapter_title.add_theme_font_size_override("font_size", 30 if narrow else 44)
		levels_box.columns = (1 if vp.x < 560 else 2) if narrow else 3
		_size_cards()

	func _size_cards() -> void:
		var vp := get_viewport_rect().size
		var w := (vp.x - 32 - 12 - 12 - 34) / float(levels_box.columns) if narrow else 250.0
		for b in levels_box.get_children():
			(b as Control).custom_minimum_size.x = w

	func _show_chapter(ci: int) -> void:
		chapter = ci
		var c: Dictionary = main.campaign.chapters[ci]
		chapter_title.text = "Chapter %d — %s" % [int(c.number), c.title]
		for i in range(chapter_buttons.size()):
			var cb: Button = chapter_buttons[i]
			if i == ci:
				Style.chunky(cb, Style.KRAFT, Style.INK, 4, 4)
			else:
				for k in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
					cb.remove_theme_stylebox_override(k)
		var who: String = Style.INSPECTOR_TITLES.get(c.inspector, "")
		chapter_blurb.text = "%s\n\nOn duty: %s. %s" % [c.blurb, who, Flavour.INSPECTOR_BIOS.get(c.inspector, "")]
		for n in levels_box.get_children():
			n.queue_free()
		for li in range(c.levels.size()):
			var lv: Dictionary = c.levels[li]
			var gi: int = main.global_index(str(lv.id))
			var rec: Dictionary = main.save.level(str(lv.id))
			var open: bool = main.level_unlocked(gi)
			var b := Button.new()
			b.custom_minimum_size = Vector2(250, 92)
			b.disabled = not open
			b.focus_mode = Control.FOCUS_ALL
			b.pressed.connect(func(): main.play_level(gi))
			var v := VBoxContainer.new()
			v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			v.offset_left = 14
			v.offset_top = 10
			v.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var no := Style.label("No. %d-%d" % [int(c.number), li + 1], 13, Style.ACCENT)
			no.add_theme_font_override("font", Style.font_type)
			v.add_child(no)
			v.add_child(Style.label(str(lv.title) if open else "Locked", 22, Style.INK if open else Style.MUTED, true, true))
			var status := ""
			if rec.get("done", false):
				status = "✓ Cleared"
				if rec.get("clockwork", false):
					status += "   ⚙ Clockwork"
			v.add_child(Style.label(status, 14, Style.OK, true))
			b.add_child(v)
			levels_box.add_child(b)
		if is_inside_tree():
			_size_cards()


class Settings extends Control:
	var main
	var box: VBoxContainer
	var sliders: Array = []

	func _init(m) -> void:
		main = m
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.color = Color(Style.DESK, 0.88)
		add_child(bg)
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 30))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 14)
		v.custom_minimum_size = Vector2(520, 0)
		box = v
		panel.add_child(v)
		Style.scroll_center(self, panel)
		W.overlay(panel).add_child(W.Clip.new(30 * 0.6))
		var form := Style.label("FORM S-7  ·  DRIVER PREFERENCES", 12, Style.MUTED)
		form.add_theme_font_override("font", Style.font_type)
		v.add_child(form)
		v.add_child(Style.label("SETTINGS", 40, Style.INK, true, true))
		for item in [["music", "Music"], ["sfx", "Effects"], ["ambience", "Ambience"]]:
			v.add_child(_slider(item[0], item[1]))
		v.add_child(_toggle("trails", "Show inspector trails during playback"))
		v.add_child(_toggle("reduce_motion", "Reduce motion (no bobbing, fewer particles)"))
		v.add_child(_toggle("dev", "Developer mode (level workshop, all shipments unlocked)"))
		var scale_btn := Style.button("", func(): pass)
		var _label_scale := func():
			scale_btn.text = "Interface size: %d%%" % int(round(float(main.save.setting("ui_scale", 1.0)) * 100))
		_label_scale.call()
		scale_btn.pressed.connect(func():
			var cur := float(main.save.setting("ui_scale", 1.0))
			var steps := [0.9, 1.0, 1.15, 1.3]
			var at := 0
			for i in range(steps.size()):
				if absf(steps[i] - cur) < absf(steps[at] - cur):
					at = i
			var nxt: float = steps[(at + 1) % steps.size()]
			main.save.set_setting("ui_scale", nxt)
			main.apply_ui_scale()
			_label_scale.call())
		v.add_child(scale_btn)
		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 10)
		row.add_theme_constant_override("v_separation", 10)
		row.add_child(Style.button("Toggle fullscreen", func():
			var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)))
		var reset := Style.button("Reset progress…", func(): pass)
		reset.pressed.connect(func():
			if reset.text == "Really reset? Click again":
				main.save.reset_progress()
				reset.text = "Progress reset"
			else:
				reset.text = "Really reset? Click again")
		row.add_child(reset)
		v.add_child(row)
		var done := Style.button("Done", func(): main.show_title())
		Style.stamp_button(done, 22)
		v.add_child(done)

	func _ready() -> void:
		var w := minf(520.0, get_viewport_rect().size.x - 100)
		box.custom_minimum_size.x = w
		for s in sliders:
			s.custom_minimum_size.x = w - 150
		Style.wrap_labels(box, w)

	func _slider(key: String, text: String) -> Control:
		var h := HBoxContainer.new()
		var l := Style.label(text, 18)
		l.custom_minimum_size.x = 140
		h.add_child(l)
		var s := HSlider.new()
		s.min_value = 0
		s.max_value = 1
		s.step = 0.05
		s.value = float(main.save.setting(key, 0.7))
		s.custom_minimum_size = Vector2(320, 32)
		sliders.append(s)
		s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		s.value_changed.connect(func(v):
			main.save.set_setting(key, v)
			main.audio.apply_volumes()
			if key == "sfx": main.sfx("ui_click"))
		h.add_child(s)
		return h

	func _toggle(key: String, text: String) -> Control:
		var cb := CheckButton.new()
		cb.text = text
		cb.button_pressed = bool(main.save.setting(key, false))
		cb.toggled.connect(func(on): main.save.set_setting(key, on))
		return cb


class Credits extends Control:
	var box: VBoxContainer

	func _ready() -> void:
		var vw := get_viewport_rect().size.x
		if vw < 760:
			Style.wrap_labels(box, vw - 100)

	func _init(m) -> void:
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.color = Color(Style.DESK, 0.88)
		add_child(bg)
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 30))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 12)
		box = v
		panel.add_child(v)
		Style.scroll_center(self, panel)
		W.overlay(panel).add_child(W.Clip.new(30 * 0.6))
		var form := Style.label("MINISTRY OF CONTAINERS  ·  CREDITS", 12, Style.MUTED)
		form.add_theme_font_override("font", Style.font_type)
		v.add_child(form)
		v.add_child(Style.label("NUMBER ONE LORRY DRIVER", 40, Style.INK, true, true))
		for line in ["Design, code, models and sound generated for this project.",
			"Models: procedural, built with Blender (tools/blender/build_assets.py).",
			"Audio: procedurally synthesised (tools/audio/build_audio.py).",
			"Fonts: Barlow & Barlow Condensed, SIL Open Font License.",
			"Engine: Godot Engine (MIT licence).",
			"All companies, places of business and crystals are fictional.",
			"No real inspection procedures were harmed or depicted."]:
			v.add_child(Style.label(line, 18, Style.INK))
		v.add_child(Style.button("Back", func(): m.show_title()))


## Transport ledger: every recognisable cargo object, one near-square grid per
## theme. Untransported objects are greyed out; transported ones open a card
## with the object, its footprint and how many times it has left the depot.
class Ledger extends Control:
	const GREY := """shader_type canvas_item;
uniform float dim = 0.5;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float g = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	COLOR = vec4(vec3(g * dim + 0.06), c.a * 0.55);
}"""
	var main
	var flow: HFlowContainer
	var card_layer: Control
	var tile := 76
	var grey_mat: ShaderMaterial
	var piece_of := {}      # id -> LedgerPiece on the page

	static func _vbox(sep := 12) -> VBoxContainer:
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", sep)
		return v

	func _init(m) -> void:
		main = m
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.color = Color(Style.DESK, 0.92)
		add_child(bg)
		var sh := Shader.new()
		sh.code = GREY
		grey_mat = ShaderMaterial.new()
		grey_mat.shader = sh

	func _ready() -> void:
		var vw := get_viewport_rect().size.x
		var narrow := vw < 760
		tile = clampi(int((vw - 72) / 8.0), 30, 40) if narrow else 46
		var sc := ScrollContainer.new()
		sc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		add_child(sc)
		var pad := MarginContainer.new()
		pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for side in ["top", "bottom", "left", "right"]:
			pad.add_theme_constant_override("margin_" + side, 14 if narrow else 28)
		sc.add_child(pad)
		var v := _vbox(16)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pad.add_child(v)
		# header
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 14)
		head.add_child(Style.button("◀ Depot", func(): main.show_title()))
		var tv := _vbox(0)
		tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tv.add_child(Style.label("TRANSPORT LEDGER", 26 if narrow else 36, Style.LIGHT, true, true))
		var total := 0
		var seen := 0
		var moves := 0
		for id in Cargo.OBJECTS:
			total += 1
			var n: int = main.save.transported(id)
			if n > 0:
				seen += 1
				moves += n
		tv.add_child(Style.label("%d of %d items moved  ·  %d deliveries" % [seen, total, moves], 15 if narrow else 18, Style.TAPE))
		head.add_child(tv)
		v.add_child(head)
		var help := Style.label("Everything that has left the depot in a signed-off lorry. Tap an item to see its record.", 14, Style.LIGHT.darkened(0.25))
		help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		help.custom_minimum_size.x = minf(vw - 40, 700)
		v.add_child(help)
		flow = HFlowContainer.new()
		flow.add_theme_constant_override("h_separation", 14)
		flow.add_theme_constant_override("v_separation", 14)
		flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_child(flow)
		for th in Cargo.THEME_ORDER:
			flow.add_child(_section(th))
		card_layer = Control.new()
		card_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		card_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(card_layer)

	func _items(th: String) -> Array:
		var ids := []
		for id in Cargo.OBJECTS:
			if Cargo.OBJECTS[id][1] == th:
				ids.append(id)
		ids.sort_custom(func(a, b):
			var na: int = Cargo.FOOTPRINTS[Cargo.OBJECTS[a][2]].size()
			var nb: int = Cargo.FOOTPRINTS[Cargo.OBJECTS[b][2]].size()
			return na < nb or (na == nb and str(Cargo.OBJECTS[a][0]) < str(Cargo.OBJECTS[b][0])))
		return ids

	func _section(th: String) -> Control:
		var ids := _items(th)
		var got := 0
		for id in ids:
			if main.save.transported(id) > 0:
				got += 1
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", Style.slab(Color(Style.PANEL, 0.92), 12, Style.LINE, 12))
		panel.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		var v := _vbox(8)
		panel.add_child(v)
		var h := HBoxContainer.new()
		var name := Style.label(str(Cargo.THEMES[th]).to_upper(), 16, Style.INK, true, true)
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(name)
		h.add_child(Style.label("%d/%d" % [got, ids.size()], 15, Style.OK if got == ids.size() else Style.MUTED, true))
		v.add_child(h)
		var pk: Dictionary = LedgerPack.pack(ids)
		var board := Control.new()
		board.custom_minimum_size = Vector2(pk.w * tile, pk.h * tile)
		var holes := EmptyCells.new()
		holes.w = pk.w
		holes.h = pk.h
		holes.c = tile
		holes.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		holes.mouse_filter = Control.MOUSE_FILTER_IGNORE
		board.add_child(holes)
		for pc in pk.pieces:
			board.add_child(_piece(pc))
		v.add_child(board)
		return panel

	func _piece(pc: Dictionary) -> Control:
		var id: String = pc.id
		var n: int = main.save.transported(id)
		var lo := Vector2i(999, 999)
		var hi := Vector2i(-999, -999)
		for c in pc.cells:
			lo = Vector2i(mini(lo.x, c.x), mini(lo.y, c.y))
			hi = Vector2i(maxi(hi.x, c.x), maxi(hi.y, c.y))
		var pv := LedgerPiece.new()
		pv.c = tile
		pv.count = n
		pv.color = Cargo.OBJECTS[id][3]
		pv.sym = pc.sym
		pv.offset = pc.offset - lo
		for c in pc.cells:
			pv.cells.append(c - lo)
		var path := "res://assets/ui/cargo/%s.png" % id
		if ResourceLoader.exists(path):
			pv.tex = load(path)
		piece_of[id] = pv
		pv.position = Vector2(lo) * tile
		pv.size = Vector2(hi - lo + Vector2i.ONE) * tile
		if n > 0:
			pv.tooltip_text = "%s  ·  moved %d×" % [Cargo.OBJECTS[id][0], n]
			pv.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
			pv.clicked.connect(func(): _open(id, pv))
		else:
			pv.material = grey_mat
			pv.tooltip_text = "Not transported yet"
		return pv

	## Tap on a moved item: the screen darkens, the piece itself zooms up from the
	## ledger to the middle and turns into its 3D model, stats underneath.
	func _open(id: String, from: Control = null) -> void:
		for c in card_layer.get_children():
			c.queue_free()
		card_layer.mouse_filter = Control.MOUSE_FILTER_STOP
		var vp := get_viewport_rect().size
		var narrow := vp.x < 560
		var dim := ColorRect.new()
		dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		dim.color = Color(0, 0, 0, 0.0)
		dim.gui_input.connect(func(e):
			if (e is InputEventMouseButton or e is InputEventScreenTouch) and e.pressed:
				_close())
		card_layer.add_child(dim)
		var o: Array = Cargo.OBJECTS[id]
		var col: Color = o[3]
		var w := minf(560.0, vp.x - 24.0)
		var v := _vbox(8)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.custom_minimum_size.x = w
		var view := ModelView.new()
		view.model_path = Cargo.MODELS + id + ".glb"
		view.tint = col
		view.custom_minimum_size = Vector2(w, clampf(vp.y * 0.46, 220.0, 420.0))
		view.modulate.a = 0.0
		v.add_child(view)
		var info := _vbox(8)
		info.modulate.a = 0.0
		info.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(info)
		var th := Style.label(str(Cargo.THEMES[o[1]]).to_upper(), 14, Style.TAPE, true, true)
		th.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		info.add_child(th)
		var nm := Style.label(str(o[0]), 30 if narrow else 36, Style.LIGHT, true, true)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		nm.custom_minimum_size.x = w
		info.add_child(nm)
		var stats := GridContainer.new()
		stats.columns = 2 if narrow else 4
		stats.add_theme_constant_override("h_separation", 10)
		stats.add_theme_constant_override("v_separation", 12)
		for st in _stats(id):
			stats.add_child(_stat(st[0], st[1], (w - 10.0 * (stats.columns - 1)) / stats.columns))
		info.add_child(stats)
		var hint := Style.label("Drag to turn  ·  tap outside to close", 13, Style.LIGHT.darkened(0.3))
		hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		info.add_child(hint)
		var c := CenterContainer.new()
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.add_child(v)
		card_layer.add_child(c)
		main.sfx("ui_click")
		await get_tree().process_frame
		if not is_instance_valid(view):
			return
		# the flying copy of the piece, from where it sits on the ledger to the model's spot
		var tw := create_tween().set_parallel(true)
		tw.tween_property(dim, "color:a", 0.88, 0.25)
		var fly: Control = null
		if from is LedgerPiece:
			fly = (from as LedgerPiece).copy()
			card_layer.add_child(fly)
			fly.global_position = from.global_position
			var target := view.get_global_rect()
			var k := minf(target.size.x * 0.62 / fly.size.x, target.size.y * 0.62 / fly.size.y)
			fly.pivot_offset = Vector2.ZERO
			tw.tween_property(fly, "scale", Vector2(k, k), 0.38).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.tween_property(fly, "global_position", target.get_center() - fly.size * k * 0.5, 0.38) \
				.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.chain().tween_property(fly, "modulate:a", 0.0, 0.25)
			tw.parallel().tween_property(view, "modulate:a", 1.0, 0.25)
			tw.parallel().tween_property(info, "modulate:a", 1.0, 0.3)
			tw.chain().tween_callback(fly.queue_free)
		else:
			view.pivot_offset = view.size * 0.5
			view.scale = Vector2(0.6, 0.6)
			tw.tween_property(view, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_property(view, "modulate:a", 1.0, 0.25)
			tw.tween_property(info, "modulate:a", 1.0, 0.3)

	func open_id(id: String) -> void:
		_open(id, piece_of.get(id))

	## [value, caption] pairs for the card.
	func _stats(id: String) -> Array:
		var o: Array = Cargo.OBJECTS[id]
		var n: int = main.save.transported(id)
		var total := 0
		var better := 0
		var in_theme := 0
		for other in Cargo.OBJECTS:
			var k: int = main.save.transported(other)
			total += k
			if Cargo.OBJECTS[other][1] == o[1]:
				in_theme += 1
				if k > n:
					better += 1
		var cells: int = (Cargo.FOOTPRINTS[o[2]] as Array).size()
		var share := 100.0 * n / maxf(1.0, total)
		return [
			["×%d" % n, "time%s transported" % ("" if n == 1 else "s")],
			["#%d of %d" % [better + 1, in_theme], "most moved in %s" % str(Cargo.THEMES[o[1]]).to_lower()],
			["%d" % (n * cells), "trailer squares filled"],
			["%s%%" % (str(snappedf(share, 0.1)) if share < 10 else str(roundi(share))), "of all your deliveries"],
		]

	func _stat(value: String, caption: String, w: float) -> Control:
		var v := _vbox(0)
		v.custom_minimum_size.x = w
		var big := Style.label(value, 26, Style.YARD_GREEN, true, true)
		big.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(big)
		var cap := Style.label(caption, 13, Style.LIGHT.darkened(0.3))
		cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cap.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cap.custom_minimum_size.x = w
		v.add_child(cap)
		return v

	func _close() -> void:
		card_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var kids := card_layer.get_children()
		if kids.is_empty():
			return
		var tw := create_tween().set_parallel(true)
		for k in kids:
			tw.tween_property(k, "modulate:a", 0.0, 0.16)
		tw.chain().tween_callback(func():
			for k in kids:
				if is_instance_valid(k):
					k.queue_free())


## A crate footprint drawn as little squares.
class Footprint extends Control:
	var cells: Array = []
	var color := Color.WHITE
	const C := 22

	func _ready() -> void:
		var mx := Vector2i.ZERO
		for c in cells:
			mx = Vector2i(maxi(mx.x, c.x), maxi(mx.y, c.y))
		custom_minimum_size = Vector2((mx.x + 1) * C + 2, (mx.y + 1) * C + 2)
		queue_redraw()

	func _draw() -> void:
		for c in cells:
			var r := Rect2(Vector2(c.x * C + 1, c.y * C + 1), Vector2(C - 3, C - 3))
			draw_rect(r, color)
			draw_rect(r, color.darkened(0.45), false, 2.0)


## The faint grid behind a packed ledger section (shows any spare cells).
class EmptyCells extends Control:
	var w := 1
	var h := 1
	var c := 40

	func _draw() -> void:
		for y in range(h):
			for x in range(w):
				draw_rect(Rect2(x * c + 2, y * c + 2, c - 4, c - 4), Color(Style.PAPER_RULE, 0.35))


## One cargo object drawn on its real crate cells, turned as the packer placed it.
class LedgerPiece extends Control:
	signal clicked
	var c := 40
	var cells: Array = []
	var sym: Array = [1, 0, 0, 1]
	var offset := Vector2i.ZERO      # canonical cell k lands on S*k + offset (local cells)
	var tex: Texture2D
	var color := Color.WHITE
	var count := 0
	var hot := false

	func _ready() -> void:
		mouse_entered.connect(func():
			hot = true
			queue_redraw())
		mouse_exited.connect(func():
			hot = false
			queue_redraw())

	func _has(cell: Vector2i) -> bool:
		return cells.has(cell)

	## A look-alike for animations (no input).
	func copy() -> LedgerPiece:
		var p := LedgerPiece.new()
		p.c = c
		p.cells = cells
		p.sym = sym
		p.offset = offset
		p.tex = tex
		p.color = color
		p.count = count
		p.size = size
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return p

	func _has_point(p: Vector2) -> bool:
		return _has(Vector2i(floori(p.x / c), floori(p.y / c)))

	func _gui_input(e: InputEvent) -> void:
		if count <= 0:
			return
		if (e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed) \
				or (e is InputEventScreenTouch and not e.pressed):
			clicked.emit()
			accept_event()

	func _draw() -> void:
		var moved := count > 0
		var face := color.darkened(0.55) if moved else Color(0.09, 0.11, 0.13)
		var inset := 2.0
		for k in cells:
			draw_rect(Rect2(Vector2(k) * c, Vector2(c, c)).grow(-inset * 0.5), face)
		if tex:
			var s := sym
			var o := (Vector2(offset) + Vector2(0.5, 0.5) - Vector2(s[0] + s[1], s[2] + s[3]) * 0.5) * c
			draw_set_transform_matrix(Transform2D(Vector2(s[0], s[2]) * c, Vector2(s[1], s[3]) * c, o))
			var sz := tex.get_size() / 96.0
			draw_texture_rect(tex, Rect2(Vector2(0.04, 0.04), sz - Vector2(0.08, 0.08)), false,
				Color.WHITE if moved else Color(1, 1, 1, 0.8))
			draw_set_transform_matrix(Transform2D.IDENTITY)
		# outline round the piece's perimeter only, so it reads as one shape
		var edge := (Style.AMBER if hot else color.lightened(0.15)) if moved else Color(0.3, 0.35, 0.4)
		var lw := 3.0 if hot else 2.0
		for k in cells:
			var r := Rect2(Vector2(k) * c, Vector2(c, c)).grow(-1.0)
			if not _has(k + Vector2i(0, -1)):
				draw_line(r.position, Vector2(r.end.x, r.position.y), edge, lw)
			if not _has(k + Vector2i(0, 1)):
				draw_line(Vector2(r.position.x, r.end.y), r.end, edge, lw)
			if not _has(k + Vector2i(-1, 0)):
				draw_line(r.position, Vector2(r.position.x, r.end.y), edge, lw)
			if not _has(k + Vector2i(1, 0)):
				draw_line(Vector2(r.end.x, r.position.y), r.end, edge, lw)
		if moved:
			var last: Vector2i = cells[cells.size() - 1]
			var f := get_theme_default_font()
			var txt := "×%d" % count
			var pos := Vector2(last) * c + Vector2(c - 4 - f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x, c - 5)
			draw_string_outline(f, pos, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, 4, Color(0, 0, 0, 0.9))
			draw_string(f, pos, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Style.LIGHT)


## A cargo model on a turntable in its own little world: drag to turn it,
## left alone it spins slowly.
class ModelView extends SubViewportContainer:
	var model_path := ""
	var tint := Color.WHITE
	var vp: SubViewport
	var pivot: Node3D
	var cam: Camera3D
	var yaw := -0.6
	var pitch := 0.55
	var spin := 0.35
	var idle := 0.0
	var radius := 1.0

	func _ready() -> void:
		stretch = true
		mouse_filter = Control.MOUSE_FILTER_STOP
		vp = SubViewport.new()
		vp.own_world_3d = true
		vp.transparent_bg = true
		vp.msaa_3d = Viewport.MSAA_4X
		add_child(vp)
		var env := WorldEnvironment.new()
		env.environment = Environment.new()
		env.environment.background_mode = Environment.BG_CLEAR_COLOR
		env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.environment.ambient_light_color = Color(0.78, 0.8, 0.86)
		env.environment.ambient_light_energy = 0.75
		env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
		vp.add_child(env)
		var sun := DirectionalLight3D.new()
		sun.rotation = Vector3(-0.95, 0.7, 0)
		sun.light_energy = 1.25
		sun.shadow_enabled = true
		vp.add_child(sun)
		var rim := DirectionalLight3D.new()
		rim.rotation = Vector3(-0.4, PI + 0.5, 0)
		rim.light_energy = 0.45
		vp.add_child(rim)
		pivot = Node3D.new()
		vp.add_child(pivot)
		var holder := Node3D.new()
		pivot.add_child(holder)
		if ResourceLoader.exists(model_path):
			var m: Node3D = load(model_path).instantiate()
			holder.add_child(m)
			var box := _bounds(m, Transform3D.IDENTITY)
			holder.position = -box.get_center()
			radius = maxf(0.6, box.size.length() * 0.5)
			# a soft round plinth in the object's colour, just under it
			var disc := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = radius * 0.92
			cm.bottom_radius = radius * 0.96
			cm.height = 0.06
			cm.radial_segments = 48
			disc.mesh = cm
			var dm := StandardMaterial3D.new()
			dm.albedo_color = tint.darkened(0.68)
			dm.roughness = 0.9
			disc.material_override = dm
			disc.position.y = -box.size.y * 0.5 - 0.035
			pivot.add_child(disc)
		cam = Camera3D.new()
		cam.fov = 30.0
		vp.add_child(cam)
		_place_camera()

	static func _bounds(n: Node, xf: Transform3D) -> AABB:
		var out := AABB()
		var first := true
		var t := xf
		if n is Node3D:
			t = xf * (n as Node3D).transform
		if n is VisualInstance3D:
			var b: AABB = t * (n as VisualInstance3D).get_aabb()
			out = b
			first = false
		for c in n.get_children():
			var cb := _bounds(c, t)
			if cb.size != Vector3.ZERO:
				out = cb if first else out.merge(cb)
				first = false
		return out

	func _place_camera() -> void:
		var d := radius / tan(deg_to_rad(cam.fov * 0.5)) * 1.4
		var dir := Vector3(cos(pitch) * sin(yaw), sin(pitch), cos(pitch) * cos(yaw))
		cam.position = dir * d
		cam.look_at(Vector3.ZERO, Vector3.UP)

	func _process(delta: float) -> void:
		idle += delta
		if idle > 1.2:
			yaw += spin * delta
			_place_camera()

	func _gui_input(e: InputEvent) -> void:
		var rel := Vector2.ZERO
		if e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT):
			rel = e.relative
		elif e is InputEventScreenDrag:
			rel = e.relative
		if rel != Vector2.ZERO:
			yaw -= rel.x * 0.012
			pitch = clampf(pitch + rel.y * 0.008, 0.05, 1.45)
			spin = 0.35 * signf(-rel.x) if absf(rel.x) > 2.0 else spin
			idle = 0.0
			_place_camera()
			accept_event()
