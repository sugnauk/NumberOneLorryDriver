extends RefCounted
## Shared visual language: colours for cargo types, UI theme, fonts.

## Haulage paperwork: the interface is the depot's own stationery. Delivery
## notes and forms in cream paper, kraft-card tags, red rubber stamps and
## hazard tape, all laid on a dark warm desk.
const DESK := Color("#1b1611")          # behind menus
const PAPER := Color("#ece0c4")         # delivery notes, forms, panels
const PAPER_HI := Color("#f6eedb")      # paper tab buttons
const PAPER_RULE := Color("#cdbd9c")    # ruled lines and paper edges
const KRAFT := Color("#c9a06a")         # consignment tags, folders
const KRAFT_DARK := Color("#8a6436")
const STAMP := Color("#c8372d")         # rubber-stamp red: the one big action
const STAMP_LIP := Color("#7a1c15")
const TAPE := Color("#f2c12e")          # hazard tape and highlighter
const OK := Color("#2e7d43")            # ticked off, on paper
const ACCENT := Color("#a8481c")        # small headings on paper
const LIGHT := Color("#f3ead6")         # text straight over the yard or the desk

const BG := Color("#1b1611")
const PANEL := PAPER
const PANEL_2 := PAPER_HI
const LINE := PAPER_RULE
const BUTTON := PAPER_HI
const INK := Color("#2b2419")
const MUTED := Color("#6f5f48")
const AMBER := Color("#f2b84b")         # 3D highlights in the yard
const RED := Color("#c8372d")
const GREEN := Color("#3f9a5a")
const CYAN := Color("#2a7fa8")
## Glows and particles out in the 3D yard keep their bright colours.
const YARD_GREEN := Color("#64c08a")
const YARD_CYAN := Color("#5cc8d8")
const YARD_RED := Color("#e5584f")
## Cargo that carries an objective: its glow, tag and goal chip share a colour.
const OBJ_SCAN := Color("#3fc8ff")       # priority parcel: must be scanned
const OBJ_HIDE := Color("#ff4d5e")       # contraband: must never be scanned, bumped or sniffed
const OBJ_FRAGILE := Color("#c68cff")    # crystal lab: must never be bumped or scanned

const KIND_COLORS := {
	"crate": Color("#c9a26b"),
	"arrow": Color("#3f7fd0"),
	"phase": Color("#9b6fd6"),
	"toggle": Color("#e07a3f"),
	"wheel": Color("#56a874"),
	"parcel": Color("#bf9563"),
	"crystal": Color("#8ee8e0"),
	"clock": Color("#d9b54a"),
	"tall": Color("#a9825a"),
	"magnet": Color("#c23b35"),
	"contraband": Color("#5c4a6e"),
}
const GROUP_COLORS := [Color("#e07a3f"), Color("#4fb3c9"), Color("#d6c548"), Color("#c55fa8")]
const KIND_NAMES := {
	"crate": "Crate", "arrow": "Decoy sign", "phase": "Ghost crate", "toggle": "False bottom",
	"wheel": "Getaway case", "parcel": "Registered parcel", "crystal": "Home-brew lab",
	"clock": "Tea trolley", "tall": "Shrink-wrapped stack", "magnet": "Cash safe", "contraband": "Contraband",
}
const KIND_RULES := {
	"crate": "Solid. A bump wastes the inspector's instruction.",
	"arrow": "The crew's fake sign: when bumped, turns the inspector to face the arrow.",
	"phase": "Its cloaking gadget flickers: solid on even clock ticks, ghostly on odd ones (or the reverse).",
	"toggle": "When bumped, every false bottom of its colour flips between solid and ghost.",
	"wheel": "Rides conveyor belts one tile per turn.",
	"parcel": "Clean paperwork: it must be scanned before everyone signs off.",
	"crystal": "Never bump or scan it. One knock and the whole lab goes up.",
	"clock": "When bumped, the inspectors stop for tea: the board clock stops for two turns.",
	"tall": "Two layers tall: can't be climbed.",
	"contraband": "Keep it hidden. If an inspector bumps it or scans it, you're caught.",
	"magnet": "Heavy steel: each turn it slides one tile toward the nearest magnet plate in a clear straight line.",
}
const INSTR_NAMES := {
	"F": "Forward", "B": "Back", "L": "Turn left", "R": "Turn right", "U": "About turn",
	"W": "Wait", "D": "Dash (two steps)", "S": "Scan", "C": "Climb", "X": "Repeat last",
}
const INSTR_GLYPH := {
	"F": "↑", "B": "↓", "L": "↶", "R": "↷", "U": "⟲", "W": "·", "D": "⇈", "S": "◉", "C": "▲", "X": "↻",
}
const INSPECTOR_TITLES := {
	"rookie": "The Rookie", "jobsworth": "The Jobsworth", "perfectionist": "The Perfectionist",
	"veteran": "The Veteran", "manager": "The Department Manager", "chief": "The Chief Inspector",
	"algorithm": "The Algorithm", "dog": "Biscuit (sniffer dog)",
}
const INSPECTOR_COLORS := {
	"rookie": Color("#f2c230"), "jobsworth": Color("#f07a2a"), "perfectionist": Color("#9aa3b0"),
	"veteran": Color("#9c6b43"), "manager": Color("#3d5fa8"), "chief": Color("#e9e4d6"), "algorithm": Color("#5cc8d8"), "dog": Color("#d69a52"),
}

static var _theme: Theme
static var font_body: Font
static var font_bold: Font
static var font_display: Font
static var font_display_bold: Font
static var font_type: Font


static func fonts() -> void:
	if font_body:
		return
	font_body = _load_font("res://assets/fonts/Barlow-Regular.ttf")
	font_bold = _load_font("res://assets/fonts/Barlow-SemiBold.ttf")
	font_display = _load_font("res://assets/fonts/BarlowCondensed-Medium.ttf")
	font_display_bold = _load_font("res://assets/fonts/BarlowCondensed-Bold.ttf")
	font_type = _load_font("res://assets/fonts/DejaVuSansMono-Bold.ttf")


static func _load_font(path: String) -> Font:
	if ResourceLoader.exists(path):
		var f: Font = load(path)
		# Barlow has no arrows or symbols, and browsers offer no system fallback,
		# so anything it lacks is drawn from DejaVu Sans instead of a hex box
		var sym := "res://assets/fonts/DejaVuSans-Bold.ttf"
		if ResourceLoader.exists(sym) and f.fallbacks.is_empty():
			f.fallbacks = [load(sym)]
		return f
	return ThemeDB.fallback_font


static func flat(color: Color, radius := 8, border := 0, border_color := LINE, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(radius)
	s.set_border_width_all(border)
	s.border_color = border_color
	s.content_margin_left = pad
	s.content_margin_right = pad
	s.content_margin_top = pad * 0.6
	s.content_margin_bottom = pad * 0.6
	s.anti_aliasing = true
	return s


## A chunky, physical-looking block: a face sitting on a darker lip, with a
## soft drop shadow. `down` is the pressed look: the face sinks onto the lip.
static func block(face: Color, radius := 10, lip := 5, pad := 12, down := false, outline := Color(0, 0, 0, 0)) -> StyleBoxFlat:
	var s := flat(face, radius, 0, face.darkened(0.55), pad)
	var l := 1 if down else lip
	s.border_width_bottom = l
	s.border_color = face.darkened(0.55)
	if outline.a > 0.0:
		s.border_width_left = 2
		s.border_width_right = 2
		s.border_width_top = 2
		s.border_color = outline
	s.content_margin_bottom = pad * 0.6 + l
	if down:
		s.expand_margin_top = -float(lip - 1)
		s.content_margin_top = pad * 0.6 + (lip - 1) * 0.5
	s.shadow_color = Color(0, 0, 0, 0.35 if not down else 0.2)
	s.shadow_size = 3 if not down else 1
	s.shadow_offset = Vector2(0, 3 if not down else 1)
	return s


## Give a button the chunky press-down look in a face colour.
static func chunky(b: Button, face: Color, ink := INK, radius := 10, lip := 5, pad := 12) -> void:
	b.add_theme_stylebox_override("normal", block(face, radius, lip, pad))
	b.add_theme_stylebox_override("hover", block(face.lightened(0.1), radius, lip, pad))
	b.add_theme_stylebox_override("pressed", block(face.darkened(0.05), radius, lip, pad, true))
	b.add_theme_stylebox_override("hover_pressed", block(face.darkened(0.05), radius, lip, pad, true))
	b.add_theme_stylebox_override("disabled", block(face.darkened(0.45).lerp(PANEL, 0.6), radius, 2, pad))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(k, ink)
	b.add_theme_color_override("font_disabled_color", Color(ink, 0.4))


## Panel look: a sheet of paper (kept for older callers; the colour tints it).
static func slab(color: Color, radius := 14, edge := LINE, pad := 14) -> StyleBoxFlat:
	var s := paper(Color(PAPER, color.a) if color.get_luminance() < 0.4 else color, pad)
	if edge != LINE and edge.a > 0.0:
		s.set_border_width_all(2)
		s.border_color = edge
	return s


static func theme() -> Theme:
	if _theme:
		return _theme
	fonts()
	var t := Theme.new()
	t.default_font = font_body
	t.default_font_size = 18
	t.set_color("font_color", "Label", INK)
	t.set_color("font_color", "Button", INK)
	t.set_color("font_hover_color", "Button", INK)
	t.set_color("font_pressed_color", "Button", INK)
	t.set_color("font_focus_color", "Button", INK)
	t.set_color("font_disabled_color", "Button", Color(INK, 0.4))
	t.set_font("font", "Button", font_display_bold)
	t.set_font_size("font_size", "Button", 20)
	t.set_color("font_hover_pressed_color", "Button", INK)
	t.set_stylebox("normal", "Button", tab(PAPER_HI))
	t.set_stylebox("hover", "Button", tab(Color("#fff8e8")))
	t.set_stylebox("pressed", "Button", tab(KRAFT, true))
	t.set_stylebox("hover_pressed", "Button", tab(KRAFT, true))
	t.set_stylebox("disabled", "Button", tab(Color(PAPER.darkened(0.25), 0.75), false, 2))
	t.set_stylebox("focus", "Button", flat(Color(0, 0, 0, 0), 5, 2, STAMP, 14))
	t.set_stylebox("panel", "PanelContainer", paper())
	t.set_stylebox("panel", "Panel", paper())
	t.set_color("font_color", "CheckButton", INK)
	t.set_color("font_hover_color", "CheckButton", INK)
	t.set_color("font_pressed_color", "CheckButton", INK)
	t.set_color("font_hover_pressed_color", "CheckButton", INK)
	t.set_color("font_focus_color", "CheckButton", INK)
	t.set_font_size("font_size", "CheckButton", 18)
	for k in ["normal", "hover", "pressed", "hover_pressed"]:
		t.set_stylebox(k, "CheckButton", flat(Color(0, 0, 0, 0), 4, 0, LINE, 4))
	t.set_stylebox("focus", "CheckButton", StyleBoxEmpty.new())
	t.set_color("default_color", "RichTextLabel", INK)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		t.set_color(k, "CheckBox", INK)
	for k in ["normal", "hover", "pressed", "hover_pressed"]:
		t.set_stylebox(k, "CheckBox", flat(Color(0, 0, 0, 0), 4, 0, LINE, 4))
	t.set_stylebox("focus", "CheckBox", StyleBoxEmpty.new())
	t.set_icon("checked", "CheckBox", tick_icon(true))
	t.set_icon("unchecked", "CheckBox", tick_icon(false))
	t.set_icon("checked", "CheckButton", tick_icon(true))
	t.set_icon("unchecked", "CheckButton", tick_icon(false))
	t.set_icon("checked_mirrored", "CheckButton", tick_icon(true))
	t.set_icon("unchecked_mirrored", "CheckButton", tick_icon(false))
	t.set_stylebox("slider", "HSlider", flat(PAPER_RULE.darkened(0.2), 3, 0, LINE, 3))
	t.set_stylebox("grabber_area", "HSlider", flat(STAMP, 3, 0, LINE, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", flat(STAMP.lightened(0.15), 3, 0, LINE, 3))
	t.set_stylebox("normal", "LineEdit", flat(PAPER_HI, 3, 1, PAPER_RULE.darkened(0.3), 8))
	t.set_stylebox("focus", "LineEdit", flat(PAPER_HI, 3, 2, STAMP, 8))
	t.set_color("font_color", "LineEdit", INK)
	t.set_stylebox("normal", "TextEdit", flat(PAPER_HI, 3, 1, PAPER_RULE.darkened(0.3), 8))
	t.set_color("font_color", "TextEdit", INK)
	t.set_stylebox("panel", "PopupMenu", flat(PAPER, 3, 1, PAPER_RULE.darkened(0.3), 8))
	t.set_color("font_color", "PopupMenu", INK)
	t.set_color("font_hover_color", "PopupMenu", INK)
	t.set_stylebox("hover", "PopupMenu", flat(TAPE, 2, 0, LINE, 4))
	t.set_stylebox("normal", "OptionButton", tab(PAPER_HI))
	t.set_stylebox("hover", "OptionButton", tab(Color("#fff8e8")))
	t.set_stylebox("pressed", "OptionButton", tab(KRAFT, true))
	t.set_color("font_color", "OptionButton", INK)
	t.set_color("font_hover_color", "OptionButton", INK)
	t.set_color("font_pressed_color", "OptionButton", INK)
	t.set_stylebox("panel", "TooltipPanel", flat(PAPER_HI, 3, 1, KRAFT_DARK, 8))
	t.set_color("font_color", "TooltipLabel", INK)
	t.set_font_size("font_size", "TooltipLabel", 16)
	t.set_stylebox("scroll", "VScrollBar", flat(Color(0, 0, 0, 0.12), 3, 0, LINE, 2))
	t.set_stylebox("grabber", "VScrollBar", flat(KRAFT_DARK, 3, 0, LINE, 2))
	t.set_stylebox("grabber_highlight", "VScrollBar", flat(KRAFT, 3, 0, LINE, 2))
	t.set_stylebox("grabber_pressed", "VScrollBar", flat(KRAFT, 3, 0, LINE, 2))
	_theme = t
	return t


## A paper tab button: a card face with a crisp edge, sitting on a darker lip.
static func tab(face: Color, down := false, lip := 4, pad := 12) -> StyleBoxFlat:
	var s := flat(face, 4, 1, face.darkened(0.32), pad)
	var l := 1 if down else lip
	s.border_width_bottom = l + 1
	s.border_color = face.darkened(0.38)
	s.content_margin_bottom = pad * 0.6 + l
	if down:
		s.expand_margin_top = -float(lip - 1)
		s.content_margin_top = pad * 0.6 + (lip - 1) * 0.5
	s.shadow_color = Color(0, 0, 0, 0.32 if not down else 0.15)
	s.shadow_size = 2
	s.shadow_offset = Vector2(2, 3) if not down else Vector2(1, 1)
	return s


## A sheet of paper: square-ish corners, a faint edge and a hard drop shadow.
static func paper(color := PAPER, pad := 14, edge := Color(0, 0, 0, 0)) -> StyleBoxFlat:
	var s := flat(color, 3, 1, color.darkened(0.18) if edge.a == 0.0 else edge, pad)
	if edge.a > 0.0:
		s.set_border_width_all(2)
	s.shadow_color = Color(0, 0, 0, 0.38)
	s.shadow_size = 3
	s.shadow_offset = Vector2(3, 6)
	return s


## Kraft card: consignment tags and folders.
static func kraft(pad := 14) -> StyleBoxFlat:
	return paper(KRAFT, pad)


## The rubber-stamp look for the one big action on a screen.
static func stamp_button(b: Button, size := 22) -> void:
	for k in ["normal", "hover", "pressed", "hover_pressed"]:
		var face := STAMP.lightened(0.08) if k == "hover" else STAMP
		var s := block(face, 6, 5, 18, k.ends_with("pressed"), STAMP_LIP)
		s.border_color = STAMP_LIP
		b.add_theme_stylebox_override(k, s)
	var dis := block(STAMP.lerp(PAPER, 0.55), 6, 2, 18, false, STAMP_LIP.lerp(PAPER, 0.5))
	b.add_theme_stylebox_override("disabled", dis)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(k, Color("#fff3e4"))
	b.add_theme_color_override("font_disabled_color", Color("#fff3e4", 0.7))
	b.add_theme_font_override("font", font_display_bold)
	b.add_theme_font_size_override("font_size", size)
	b.add_theme_constant_override("outline_size", 0)


## A drawn tickbox for toggles: an inked square, ticked in red when on.
static func tick_icon(on: bool, px := 26) -> ImageTexture:
	var img := Image.create(px, px, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var b := 3
	var m := 2
	for y in range(m, px - m):
		for x in range(m, px - m):
			var edge := x < m + b or x >= px - m - b or y < m + b or y >= px - m - b
			img.set_pixel(x, y, INK if edge else PAPER_HI)
	if on:
		var pts := [Vector2(px * 0.22, px * 0.52), Vector2(px * 0.42, px * 0.74), Vector2(px * 0.86, px * 0.12)]
		for seg in range(2):
			var a: Vector2 = pts[seg]
			var c: Vector2 = pts[seg + 1]
			var n := int(a.distance_to(c) * 3)
			for i in range(n + 1):
				var p := a.lerp(c, float(i) / n)
				for dy in range(-2, 2):
					for dx in range(-2, 2):
						var q := Vector2i(int(p.x) + dx, int(p.y) + dy)
						if q.x >= 0 and q.y >= 0 and q.x < px and q.y < px:
							img.set_pixelv(q, STAMP)
	return ImageTexture.create_from_image(img)


static func label(text: String, size := 18, color := INK, bold := false, display := false) -> Label:
	fonts()
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if display:
		l.add_theme_font_override("font", font_display_bold if bold else font_display)
	elif bold:
		l.add_theme_font_override("font", font_bold)
	return l


static func button(text: String, cb: Callable, tooltip := "", min_w := 0) -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tooltip
	b.focus_mode = Control.FOCUS_ALL
	if min_w > 0:
		b.custom_minimum_size.x = min_w
	b.custom_minimum_size.y = 48
	b.pressed.connect(cb)
	b.pressed.connect(func():
		var s = b.get_node_or_null("/root/Sfx")
		if s: s.play("ui_click"))
	return b


const CRATE_TINTS := [Color("#b5653f"), Color("#c9a24a"), Color("#6f8f5a"), Color("#5f7896"), Color("#a5523f"), Color("#8f7a4a"), Color("#4f8580"), Color("#8a5f74")]


static func piece_color(piece: Dictionary, index := -1) -> Color:
	if piece.kind == "crate" and index >= 0:
		return CRATE_TINTS[index % CRATE_TINTS.size()]
	if piece.kind == "toggle":
		return GROUP_COLORS[int(piece.group) % GROUP_COLORS.size()]
	return KIND_COLORS.get(piece.kind, KIND_COLORS.crate)


## Centre `child` on screen, scrolling if it is taller than the screen.
static func scroll_center(parent: Control, child: Control) -> void:
	var sc := ScrollContainer.new()
	sc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	parent.add_child(sc)
	var c := CenterContainer.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.add_child(c)
	var pad := MarginContainer.new()
	for side in ["top", "bottom", "left", "right"]:
		pad.add_theme_constant_override("margin_" + side, 16)
	c.add_child(pad)
	pad.add_child(child)


## Make every label under `n` wrap inside `w` pixels.
static func wrap_labels(n: Node, w: float) -> void:
	for c in n.get_children():
		if c is Label:
			c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			c.custom_minimum_size.x = w
		elif c is CheckButton:
			c.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			c.custom_minimum_size.x = w
		elif not (c is HBoxContainer):
			wrap_labels(c, w)
