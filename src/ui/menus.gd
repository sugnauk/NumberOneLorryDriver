extends RefCounted
## Title, shipment select and settings screens.

const Style = preload("res://src/game/style.gd")
const Flavour = preload("res://src/game/flavour.gd")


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
	var main
	var shade: ColorRect
	var box: VBoxContainer
	var big: Array = []
	var wides: Array = []

	func _init(m) -> void:
		main = m
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		shade = ColorRect.new()
		shade.set_anchors_preset(Control.PRESET_LEFT_WIDE)
		shade.custom_minimum_size.x = 620
		shade.offset_right = 620
		shade.color = Color(0.05, 0.07, 0.09, 0.72)
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(shade)
		var v := VBoxContainer.new()
		box = v
		v.add_theme_constant_override("separation", 14)
		v.set_anchors_preset(Control.PRESET_LEFT_WIDE)
		v.offset_left = 70
		v.offset_right = 600
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		add_child(v)
		v.add_child(Style.label("THE MINISTRY OF CONTAINERS PRESENTS", 16, Style.AMBER, true, true))
		var t1 := Style.label("NUMBER ONE", 86, Style.INK, true, true)
		t1.add_theme_constant_override("line_spacing", -20)
		v.add_child(t1)
		var t2 := Style.label("LORRY DRIVER", 86, Style.AMBER, true, true)
		v.add_child(t2)
		big = [t1, t2]
		var sub := Style.label("A packing puzzle about clockwork inspectors.\nLoad the trailer. The gaps you leave are their only route.", 19, Style.MUTED)
		sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(sub)
		var gap := Control.new()
		gap.custom_minimum_size.y = 18
		v.add_child(gap)
		var next: Dictionary = main.next_level_index()
		var cont := Style.button("  Continue: %s  ›" % next.title if next.index > 0 else "  Start the first shift  ›", func(): main.play_level(next.index))
		Style.chunky(cont, Style.AMBER, Style.BG, 12, 6, 16)
		cont.add_theme_font_size_override("font_size", 22)
		cont.custom_minimum_size.y = 56
		cont.custom_minimum_size = Vector2(380, 56)
		wides.append(cont)
		cont.add_theme_font_size_override("font_size", 22)
		v.add_child(cont)
		v.add_child(_wide(Style.button("Choose a shipment", func(): main.show_select(-1))))
		v.add_child(_wide(Style.button("Settings", func(): main.show_settings())))
		if bool(main.save.setting("dev", false)):
			v.add_child(_wide(Style.button("Level workshop (developer)", func(): main.show_editor({}))))
		v.add_child(_wide(Style.button("Credits", func(): main.show_credits())))
		var foot := Style.label("Progress saves automatically on this device.", 14, Style.MUTED)
		v.add_child(foot)

	func _wide(b: Button) -> Button:
		b.custom_minimum_size = Vector2(380, 48)
		wides.append(b)
		return b

	func _ready() -> void:
		get_viewport().size_changed.connect(_fit)
		_fit()

	## Narrow (portrait) screens: full-width shade, smaller title.
	func _fit() -> void:
		var w := get_viewport_rect().size.x
		var narrow := w < 760
		var sw := w if narrow else 620.0
		shade.custom_minimum_size.x = sw
		shade.offset_right = sw
		box.offset_left = 28 if narrow else 70
		box.offset_right = (sw - 28) if narrow else 600
		for t in big:
			t.add_theme_font_size_override("font_size", 58 if narrow else 86)
		for b in wides:
			b.custom_minimum_size.x = minf(380, sw - 56)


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
		bg.color = Color(0.05, 0.07, 0.09, 0.8)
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
		head.add_child(Style.button("‹ Back", func(): main.show_title()))
		left.add_child(head)
		left.add_child(Style.label("SHIPPING SCHEDULE", 34, Style.INK, true, true))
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
			var count := Style.label("%d/%d" % [done, ids.size()], 16, Style.GREEN if done == ids.size() else Style.MUTED, true)
			count.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 14)
			count.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(count)
			list.add_child(b)
			chapter_buttons.append(b)
		var rscroll := ScrollContainer.new()
		rscroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		rscroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
		rscroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		root.add_child(rscroll)
		var right := VBoxContainer.new()
		right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		right.add_theme_constant_override("separation", 12)
		rscroll.add_child(right)
		chapter_title = Style.label("", 44, Style.AMBER, true, true)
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
		var w := (vp.x - 32 - 12 - 12) / float(levels_box.columns) if narrow else 250.0
		for b in levels_box.get_children():
			(b as Control).custom_minimum_size.x = w

	func _show_chapter(ci: int) -> void:
		chapter = ci
		var c: Dictionary = main.campaign.chapters[ci]
		chapter_title.text = "Chapter %d — %s" % [int(c.number), c.title]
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
			v.add_child(Style.label("%d-%d" % [int(c.number), li + 1], 15, Style.AMBER, true, true))
			v.add_child(Style.label(str(lv.title) if open else "Locked", 22, Style.INK if open else Style.MUTED, true, true))
			var status := ""
			if rec.get("done", false):
				status = "✓ Cleared"
				if rec.get("clockwork", false):
					status += "   ⚙ Clockwork"
			v.add_child(Style.label(status, 14, Style.GREEN))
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
		bg.color = Color(0.05, 0.07, 0.09, 0.82)
		add_child(bg)
		var panel := PanelContainer.new()
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 14)
		v.custom_minimum_size = Vector2(520, 0)
		box = v
		panel.add_child(v)
		Style.scroll_center(self, panel)
		v.add_child(Style.label("SETTINGS", 34, Style.INK, true, true))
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
		v.add_child(Style.button("Done", func(): main.show_title()))

	func _ready() -> void:
		var w := minf(520.0, get_viewport_rect().size.x - 64)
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
			Style.wrap_labels(box, vw - 64)

	func _init(m) -> void:
		theme = Style.theme()
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg.color = Color(0.05, 0.07, 0.09, 0.85)
		add_child(bg)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 12)
		box = v
		Style.scroll_center(self, v)
		v.add_child(Style.label("NUMBER ONE LORRY DRIVER", 40, Style.AMBER, true, true))
		for line in ["Design, code, models and sound generated for this project.",
			"Models: procedural, built with Blender (tools/blender/build_assets.py).",
			"Audio: procedurally synthesised (tools/audio/build_audio.py).",
			"Fonts: Barlow & Barlow Condensed, SIL Open Font License.",
			"Engine: Godot Engine (MIT licence).",
			"All companies, places of business and crystals are fictional.",
			"No real inspection procedures were harmed or depicted."]:
			v.add_child(Style.label(line, 18, Style.INK))
		v.add_child(Style.button("Back", func(): m.show_title()))
