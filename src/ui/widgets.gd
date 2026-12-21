extends RefCounted
## Small custom-drawn controls. Icons are vector-drawn so they look identical
## on every platform (no reliance on font glyph coverage).

const Style = preload("res://src/game/style.gd")
const Level = preload("res://src/sim/level.gd")
const Cargo = preload("res://src/game/cargo.gd")


class InstrIcon extends Control:
	var code := "F"
	var state := 0          # 0 normal, 1 current, 2 done, 3 upcoming highlight
	var color := Style.INK

	func _init(c := "F") -> void:
		code = c
		custom_minimum_size = Vector2(40, 40)
		tooltip_text = Style.INSTR_NAMES.get(code, code)
		mouse_filter = Control.MOUSE_FILTER_PASS

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size).grow(-2)
		# programme steps are boxes on the delivery note: the current one is
		# highlighted in marker yellow, finished ones fade into the paper
		var bg := Style.PAPER_HI
		var fg := Style.INK
		match state:
			1:
				bg = Style.TAPE
			2:
				bg = Style.PAPER
				fg = Color(Style.MUTED, 0.6)
			3:
				bg = Style.TAPE.lerp(Style.PAPER_HI, 0.6)
		var box := Style.flat(bg, 3, 2, Color(fg, 0.85) if state != 2 else Color(Style.MUTED, 0.4), 0)
		box.shadow_color = Color(0, 0, 0, 0.18 if state != 1 else 0.3)
		box.shadow_size = 1
		box.shadow_offset = Vector2(1, 2)
		draw_style_box(box, r)
		var c := r.get_center()
		var s := r.size.x * 0.28
		var w := maxf(2.5, r.size.x * 0.075)
		match code:
			"F":
				_arrow(c + Vector2(0, s), c - Vector2(0, s), fg, w)
			"B":
				_arrow(c - Vector2(0, s), c + Vector2(0, s), fg, w)
			"D":
				_arrow(c + Vector2(0, s), c - Vector2(0, s * 0.2), fg, w)
				_arrow(c + Vector2(0, s * 0.2), c - Vector2(0, s * 1.05), fg, w)
			"L", "R":
				var sign := -1.0 if code == "L" else 1.0
				var pts := PackedVector2Array()
				for i in range(13):
					var a := PI * (0.5 + 0.5 * float(i) / 12.0)
					pts.append(c + Vector2(-sign * cos(a) * s * 0.9 + sign * s * 0.1, s * 0.7 - sin(a) * s * 1.2) + Vector2(0, -s * 0.05))
				draw_polyline(pts, fg, w, true)
				var tip := pts[pts.size() - 1]
				_head(tip, Vector2(sign, 0), fg, s * 0.55)
			"U":
				var pts2 := PackedVector2Array()
				for i in range(17):
					var a := PI * float(i) / 16.0
					pts2.append(c + Vector2(cos(a) * s * 0.6, -sin(a) * s * 0.6) + Vector2(0, -s * 0.1))
				pts2.insert(0, pts2[0] + Vector2(0, s * 0.9))
				draw_polyline(pts2, fg, w, true)
				_head(pts2[pts2.size() - 1] + Vector2(0, s * 0.55), Vector2(0, 1), fg, s * 0.55)
				draw_line(pts2[pts2.size() - 1], pts2[pts2.size() - 1] + Vector2(0, s * 0.4), fg, w, true)
			"W":
				draw_rect(Rect2(c + Vector2(-s * 0.55, -s * 0.7), Vector2(s * 0.35, s * 1.4)), fg)
				draw_rect(Rect2(c + Vector2(s * 0.2, -s * 0.7), Vector2(s * 0.35, s * 1.4)), fg)
			"S":
				draw_arc(c + Vector2(-s * 0.35, 0), s * 0.38, 0, TAU, 20, fg, w, true)
				for i in range(3):
					var y := (i - 1) * s * 0.45
					draw_line(c + Vector2(s * 0.15, y * 0.4), c + Vector2(s * 1.05, y), Style.CYAN, w * 0.8, true)
			"C":
				var p := PackedVector2Array([c + Vector2(-s, s * 0.8), c + Vector2(-s * 0.2, s * 0.8), c + Vector2(-s * 0.2, 0), c + Vector2(s, 0)])
				draw_polyline(p, fg, w, true)
				_arrow(c + Vector2(s * 0.4, -s * 0.1), c + Vector2(s * 0.4, -s * 1.0), fg, w)
			"X":
				draw_arc(c, s * 0.75, -PI * 0.2, PI * 1.4, 24, fg, w, true)
				_head(c + Vector2(cos(-PI * 0.2), sin(-PI * 0.2)) * s * 0.75, Vector2(0.3, 1).normalized(), fg, s * 0.5)
			_:
				draw_string(Style.font_bold if Style.font_bold else ThemeDB.fallback_font, c + Vector2(-6, 6), code, HORIZONTAL_ALIGNMENT_CENTER, -1, 18, fg)

	func _arrow(from: Vector2, to: Vector2, col: Color, w: float) -> void:
		draw_line(from, to + (from - to).normalized() * w, col, w, true)
		_head(to, (to - from).normalized(), col, size.x * 0.2)

	func _head(tip: Vector2, dir: Vector2, col: Color, s: float) -> void:
		var n := Vector2(-dir.y, dir.x)
		draw_colored_polygon(PackedVector2Array([tip, tip - dir * s + n * s * 0.6, tip - dir * s - n * s * 0.6]), col)


class PieceThumb extends Control:
	## Draws a cargo piece's footprint, coloured by kind.
	var level
	var index := -1
	var rot := 0
	var placed := false
	var selected := false
	var cell := 16.0
	var tint = null      # Color to draw with, or null for the kind's colour
	var icon: Texture2D = null   # top-down picture of the cargo, drawn over its footprint
	var icon_per_cell := false   # true: draw the icon once in every cell (boxed goods)

	func _init(lv, i: int) -> void:
		level = lv
		index = i
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var shape: Array = level.shapes[i][0]
		var mx := 0
		var my := 0
		for v in shape:
			mx = maxi(mx, v.x)
			my = maxi(my, v.y)
		var n := maxi(mx, my) + 1
		cell = clampf(64.0 / n, 10.0, 22.0)
		custom_minimum_size = Vector2(68, 68)

	func _draw() -> void:
		var piece: Dictionary = level.pieces[index]
		var shape: Array = level.shapes[index][posmod(rot, 4)]
		var mx := 0
		var my := 0
		for v in shape:
			mx = maxi(mx, v.x)
			my = maxi(my, v.y)
		if icon != null:
			# bigger cells when there's a picture to see; same scale for every turn of the piece
			var n := maxi(mx, my) + 1
			cell = minf(size.x, size.y) * 0.94 / maxf(n, 1.5)
		var origin := (size - Vector2(mx + 1, my + 1) * cell) * 0.5
		var col: Color = (tint if tint != null else Style.piece_color(piece, index)).lightened(0.3)  # match the sunlit tops on the board
		if placed:
			col = col.darkened(0.55)
		if icon != null:
			_draw_icon(shape, origin, col)
			return
		for v in shape:
			var r := Rect2(origin + Vector2(v.x, v.y) * cell, Vector2(cell, cell)).grow(-1.5)
			draw_rect(r, col)
			draw_rect(r, col.darkened(0.35), false, 1.5)
			_glyph(piece, r)

	func _draw_icon(shape: Array, origin: Vector2, col: Color) -> void:
		# the grid cells first, as a faint tinted base, so the footprint always reads
		var base := Color(col, 0.38 if not placed else 0.18)
		for v in shape:
			var r := Rect2(origin + Vector2(v.x, v.y) * cell, Vector2(cell, cell)).grow(-1.0)
			draw_rect(r, base)
		var shade := Color(1, 1, 1, 1) if not placed else Color(0.45, 0.45, 0.45, 0.6)
		if icon_per_cell:
			for v in shape:
				draw_texture_rect(icon, Rect2(origin + Vector2(v.x, v.y) * cell, Vector2(cell, cell)), false, shade)
		else:
			var f: Dictionary = Cargo.fit(shape)
			if not f.is_empty():
				var fp: Array = Cargo.FOOTPRINTS[f.fam]
				var w := 1
				var h := 1
				for c in fp:
					w = maxi(w, c.x + 1)
					h = maxi(h, c.y + 1)
				var s: Array = f.sym
				var off := Vector2(f.offset.x, f.offset.y)
				# canonical cell (x, y) lands on (s0 x + s1 y, s2 x + s3 y) + offset
				draw_set_transform_matrix(Transform2D(Vector2(s[0], s[2]) * cell, Vector2(s[1], s[3]) * cell,
					origin + (off + Vector2(0.5, 0.5)) * cell))
				draw_texture_rect(icon, Rect2(-0.5, -0.5, w, h), false, shade)
				draw_set_transform_matrix(Transform2D.IDENTITY)
		# faint cell grid over the picture, so the squares it fills can be counted
		var grid := Color(1, 1, 1, 0.22 if not placed else 0.1)
		for v in shape:
			draw_rect(Rect2(origin + Vector2(v.x, v.y) * cell, Vector2(cell, cell)), grid, false, 1.0)
		# crisp outline round the whole footprint, on edges no other cell of the piece shares
		var set_ := {}
		for v in shape:
			set_[v] = true
		var edge := Color(col.lightened(0.35), 0.95 if not placed else 0.4)
		for v in shape:
			var p := origin + Vector2(v.x, v.y) * cell
			if not set_.has(v + Vector2i(0, -1)):
				draw_line(p, p + Vector2(cell, 0), edge, 1.5)
			if not set_.has(v + Vector2i(0, 1)):
				draw_line(p + Vector2(0, cell), p + Vector2(cell, cell), edge, 1.5)
			if not set_.has(v + Vector2i(-1, 0)):
				draw_line(p, p + Vector2(0, cell), edge, 1.5)
			if not set_.has(v + Vector2i(1, 0)):
				draw_line(p + Vector2(cell, 0), p + Vector2(cell, cell), edge, 1.5)

	func _glyph(piece: Dictionary, r: Rect2) -> void:
		var c := r.get_center()
		var s := r.size.x * 0.32
		var ink := Color(1, 1, 1, 0.92) if not placed else Color(1, 1, 1, 0.35)
		match piece.kind:
			"arrow":
				var d := Level.DIRS[Level.arrow_dir(piece, rot)]
				var v := Vector2(d.x, d.y)
				var n := Vector2(-v.y, v.x)
				draw_colored_polygon(PackedVector2Array([c + v * s, c - v * s * 0.7 + n * s * 0.7, c - v * s * 0.7 - n * s * 0.7]), ink)
			"parcel":
				draw_line(c - Vector2(s, 0), c + Vector2(s, 0), Color("#f3e4bf"), 2)
				draw_line(c - Vector2(0, s), c + Vector2(0, s), Color("#f3e4bf"), 2)
				if int(piece.get("deliver", 0)) > 0:
					var f := get_theme_default_font()
					draw_string(f, r.position + Vector2(0, r.size.y * 0.8), str(int(piece.deliver)), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(r.size.y * 0.75), Style.AMBER)
			"contraband":
				var f2 := get_theme_default_font()
				draw_string(f2, r.position + Vector2(0, r.size.y * 0.72), "?", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(r.size.y * 0.6), Style.AMBER)
			"crystal":
				draw_colored_polygon(PackedVector2Array([c + Vector2(0, -s * 1.2), c + Vector2(s * 0.7, 0), c + Vector2(0, s * 1.2), c + Vector2(-s * 0.7, 0)]), Color("#e8fffd"))
			"phase":
				draw_arc(c, s * 0.9, 0, TAU, 16, ink, 2)
				draw_circle(c, s * 0.5, ink if int(piece.phase) == 0 else Color(0, 0, 0, 0.3))
			"toggle":
				draw_line(c - Vector2(s, s * 0.4), c + Vector2(s, s * 0.4), ink, 2)
				draw_line(c - Vector2(s, -s * 0.4), c + Vector2(s, -s * 0.4), ink, 2)
			"clock":
				draw_arc(c, s * 0.9, 0, TAU, 16, ink, 2)
				draw_line(c, c + Vector2(0, -s * 0.7), ink, 2)
				draw_line(c, c + Vector2(s * 0.5, 0), ink, 2)
			"wheel":
				draw_circle(c + Vector2(-s * 0.5, s * 0.5), s * 0.3, ink)
				draw_circle(c + Vector2(s * 0.5, s * 0.5), s * 0.3, ink)
			"magnet":
				draw_arc(c + Vector2(0, -s * 0.1), s * 0.6, PI, TAU, 12, ink, 3)
				draw_line(c + Vector2(-s * 0.6, -s * 0.1), c + Vector2(-s * 0.6, s * 0.6), ink, 3)
				draw_line(c + Vector2(s * 0.6, -s * 0.1), c + Vector2(s * 0.6, s * 0.6), ink, 3)
			"tall":
				draw_line(c - Vector2(s, 0), c + Vector2(s, 0), ink, 2)
				draw_line(c - Vector2(s, s * 0.6), c + Vector2(s, s * 0.6), ink, 2)


## A free layer over a container's content (containers resize their children,
## so pinned decorations like clips and stamps go in here instead).
static func overlay(panel: Container) -> Control:
	var o := Control.new()
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(o)
	return o


## A steel bulldog clip holding a sheet: put it in the sheet's overlay and it
## sits across the top edge, centred. `lift` is the sheet's top padding.
class Clip extends Control:
	func _init(lift := 14.0) -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_CENTER_TOP)
		offset_left = -42
		offset_right = 42
		offset_top = -lift - 15
		offset_bottom = -lift + 11

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var sh := Style.flat(Color(0, 0, 0, 0.35), 7, 0, Style.LINE, 0)
		draw_style_box(sh, Rect2(r.position + Vector2(1, 3), r.size))
		var body := Style.flat(Color("#aeb4bb"), 7, 0, Style.LINE, 0)
		body.corner_radius_bottom_left = 3
		body.corner_radius_bottom_right = 3
		draw_style_box(body, r)
		draw_rect(Rect2(4, 3, r.size.x - 8, 5), Color("#dfe3e7"))
		draw_rect(Rect2(4, r.size.y - 6, r.size.x - 8, 2), Color("#7d848c"))
		for x in [r.size.x * 0.3, r.size.x * 0.7]:
			draw_circle(Vector2(x, r.size.y * 0.55), 2.2, Color("#6b727a"))


## A rubber stamp: inked text in a double border, turned a little off square.
class Stamp extends Control:
	var text := "PASSED"
	var sub := ""
	var color := Style.STAMP
	var angle := -9.0
	var font_size := 34

	func _init(t := "PASSED", c := Style.STAMP, ang := -9.0, fs := 34, s2 := "") -> void:
		text = t
		color = c
		angle = ang
		font_size = fs
		sub = s2
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		Style.fonts()
		var f: Font = Style.font_display_bold
		var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + font_size * 0.9
		var h := font_size * (1.35 if sub == "" else 1.95)
		custom_minimum_size = Vector2(w, h)
		size = custom_minimum_size
		pivot_offset = size * 0.5
		rotation_degrees = angle

	func _draw() -> void:
		var f: Font = Style.font_display_bold
		var ink := Color(color, 0.85)
		var r := Rect2(Vector2.ZERO, size).grow(-3)
		draw_rect(r, ink, false, 3.0)
		draw_rect(r.grow(-5), Color(ink, 0.6), false, 1.5)
		var y := r.position.y + font_size * 1.02 + (0.0 if sub == "" else 2.0)
		draw_string(f, Vector2(r.position.x, y), text, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, font_size, ink)
		if sub != "":
			draw_string(Style.font_type, Vector2(r.position.x, y + font_size * 0.6), sub, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(font_size * 0.38), ink)
		# worn ink: a few paper-coloured flecks so it reads as stamped, not printed
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(text)
		for i in range(26):
			var p := Vector2(rng.randf_range(r.position.x, r.end.x), rng.randf_range(r.position.y, r.end.y))
			draw_circle(p, rng.randf_range(0.8, 2.2), Color(Style.PAPER, 0.55))


## Yellow and black hazard tape.
class HazardTape extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("#1d1a17"))
		var h := size.y
		var step := h * 2.2
		var x := -h
		while x < size.x + h:
			draw_colored_polygon(PackedVector2Array([Vector2(x, h), Vector2(x + step * 0.5, h),
				Vector2(x + step * 0.5 + h, 0), Vector2(x + h, 0)]), Style.TAPE)
			x += step
		draw_rect(Rect2(0, 0, size.x, 1.5), Color(1, 1, 1, 0.18))


## Feint ruled lines and a red margin, drawn behind a sheet's contents.
class Ruled extends Control:
	var gap := 28.0
	var top := 52.0
	var margin := true

	func _init(g := 28.0, t := 52.0, m := true) -> void:
		gap = g
		top = t
		margin = m
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var y := top
		while y < size.y - 4:
			draw_line(Vector2(4, y), Vector2(size.x - 4, y), Color(Style.PAPER_RULE, 0.55), 1.0)
			y += gap
		if margin:
			draw_line(Vector2(-6, 0), Vector2(-6, size.y), Color(Style.STAMP, 0.25), 1.0)


## A tickbox drawn in ink, its border in an objective's colour.
class TickBox extends Control:
	var on := false
	var color := Style.INK

	func _init(is_on := false, c := Style.INK, px := 20) -> void:
		on = is_on
		color = c
		custom_minimum_size = Vector2(px, px)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size).grow(-1.5)
		draw_rect(r, Style.PAPER_HI)
		draw_rect(r, color, false, 2.5)
		if on:
			var s := r.size
			draw_polyline(PackedVector2Array([r.position + Vector2(s.x * 0.18, s.y * 0.5),
				r.position + Vector2(s.x * 0.42, s.y * 0.78), r.position + Vector2(s.x * 1.05, s.y * -0.1)]),
				Style.OK, maxf(2.5, s.x * 0.16), true)
