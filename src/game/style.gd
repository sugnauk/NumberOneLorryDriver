extends RefCounted
## Shared visual language: colours for cargo types, UI theme, fonts.

const BG := Color("#14191f")
const PANEL := Color("#1d252d")
const PANEL_2 := Color("#26313b")
const LINE := Color("#3a4652")
const BUTTON := Color("#36434f")
const INK := Color("#eef1ea")
const MUTED := Color("#9aa7b1")
const AMBER := Color("#f2b84b")
const RED := Color("#e5584f")
const GREEN := Color("#64c08a")
const CYAN := Color("#5cc8d8")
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


static func fonts() -> void:
	if font_body:
		return
	font_body = _load_font("res://assets/fonts/Barlow-Regular.ttf")
	font_bold = _load_font("res://assets/fonts/Barlow-SemiBold.ttf")
	font_display = _load_font("res://assets/fonts/BarlowCondensed-Medium.ttf")
	font_display_bold = _load_font("res://assets/fonts/BarlowCondensed-Bold.ttf")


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


## Panel look: a rounded slab with a thick lower edge and a drop shadow.
static func slab(color: Color, radius := 14, edge := LINE, pad := 14) -> StyleBoxFlat:
	var s := flat(color, radius, 2 if edge != LINE else 0, edge, pad)
	if edge == LINE:
		s.border_color = Color(color.darkened(0.6), 1.0)
	s.border_width_bottom = 6
	s.content_margin_bottom = pad * 0.6 + 6
	s.shadow_color = Color(0, 0, 0, 0.35)
	s.shadow_size = 6
	s.shadow_offset = Vector2(0, 4)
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
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", BG)
	t.set_color("font_disabled_color", "Button", Color(MUTED, 0.5))
	t.set_font("font", "Button", font_display_bold)
	t.set_font_size("font_size", "Button", 20)
	t.set_color("font_hover_pressed_color", "Button", BG)
	t.set_stylebox("normal", "Button", block(BUTTON, 10, 6, 14))
	t.set_stylebox("hover", "Button", block(BUTTON.lightened(0.12), 10, 6, 14))
	t.set_stylebox("pressed", "Button", block(AMBER, 10, 6, 14, true))
	t.set_stylebox("hover_pressed", "Button", block(AMBER, 10, 6, 14, true))
	t.set_stylebox("disabled", "Button", block(PANEL.darkened(0.1), 10, 2, 14))
	t.set_stylebox("focus", "Button", flat(Color(0, 0, 0, 0), 10, 2, CYAN, 14))
	t.set_stylebox("panel", "PanelContainer", slab(Color(PANEL, 0.96)))
	t.set_stylebox("panel", "Panel", slab(Color(PANEL, 0.96)))
	t.set_color("font_color", "CheckButton", INK)
	t.set_font_size("font_size", "CheckButton", 18)
	t.set_stylebox("slider", "HSlider", flat(BG, 6, 0, LINE, 4))
	t.set_stylebox("grabber_area", "HSlider", flat(AMBER, 4, 0, LINE, 2))
	t.set_stylebox("grabber_area_highlight", "HSlider", flat(AMBER.lightened(0.2), 4, 0, LINE, 2))
	t.set_stylebox("normal", "LineEdit", flat(BG, 6, 1, LINE, 8))
	t.set_stylebox("focus", "LineEdit", flat(BG, 6, 1, CYAN, 8))
	t.set_stylebox("normal", "TextEdit", flat(BG, 6, 1, LINE, 8))
	t.set_stylebox("panel", "PopupMenu", flat(PANEL, 8, 1, LINE, 8))
	t.set_stylebox("normal", "OptionButton", block(PANEL_2, 10, 4, 10))
	t.set_stylebox("hover", "OptionButton", block(PANEL_2.lightened(0.1), 10, 4, 10))
	t.set_stylebox("pressed", "OptionButton", block(PANEL_2, 10, 4, 10, true))
	t.set_stylebox("panel", "TooltipPanel", flat(Color("#0e1216"), 6, 1, AMBER, 8))
	t.set_color("font_color", "TooltipLabel", INK)
	t.set_font_size("font_size", "TooltipLabel", 16)
	t.set_stylebox("scroll", "VScrollBar", flat(Color(0, 0, 0, 0.2), 4, 0, LINE, 2))
	t.set_stylebox("grabber", "VScrollBar", flat(LINE, 4, 0, LINE, 2))
	_theme = t
	return t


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
