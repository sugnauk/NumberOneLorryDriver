extends Control
## The puzzle screen: loading cargo (edit mode) and watching the inspection
## (playback mode). Owns no rules: it asks the Simulator for outcomes.

const Level = preload("res://src/sim/level.gd")
const Simulator = preload("res://src/sim/simulator.gd")
const Style = preload("res://src/game/style.gd")
const Cargo = preload("res://src/game/cargo.gd")
const W = preload("res://src/ui/widgets.gd")
const Flavour = preload("res://src/game/flavour.gd")
const Rain = preload("res://src/game/rain.gd")

signal back_requested
signal next_requested
signal edit_level_requested(data: Dictionary)

const TURN_TIME := 0.6

var main            # Main node (camera, board, save)
var board
var rig
var level_data: Dictionary = {}
var L
var mov: Array[int] = []
var place: Array = []             # per movable piece: {x,y,rot,layer} or null
var hand_rot: Array = []          # per movable piece: rotation used when placing
var undo_stack: Array = []
var selected := -1                # movable index held in hand
var hover := Vector2i(-1, -1)
var kb_cursor := Vector2i(-1, -1)
var mode := "edit"
var history: Array = []
var sim_result := {}
var play_index := 0
var play_t := 0.0
var playing := false
var speed := 1.0
var edits := 0
var dragging := false
var drag_from_board := false
var press_pos := Vector2.ZERO
var press_cell := Vector2i(-1, -1)
var playtest := false             # launched from the editor
var pending_result := false
var test_mode := false            # no animations, used by automated tests

# UI nodes
var top_title: Label
var top_sub: Label
var goals_box: HFlowContainer
var insp_panel: VBoxContainer
var program_rows: Array = []      # per inspector: [InstrIcon]
var shown_shift := 0                # shift whose programmes are on show
var hold_grid: GridContainer
var hold_cards: Array = []
var info_label: RichTextLabel
var edit_bar: HFlowContainer
var play_bar: HFlowContainer
var back_btn: Button
var topview_btn: Button
var showcase_tween: Tween
var showcase := false     # opening 2.5D look at the cargo before the top view takes over
var title_box: Control
var consign_label: Label
var note_title: Label
var tape: Control
var top_spacers: Array = []
var turn_label: Label
var clock_label: Label
var message_label: Label
var bubble: PanelContainer
var bubble_label: Label
var result_panel: PanelContainer
var result_title: Label
var result_body: Label
var result_head: Label
var result_stamp: Control
var result_layer: Control
var result_buttons: HBoxContainer
var play_btn: Button
var speed_btn: Button
var hint_btn: Button
var hints_used := 0
var hinted := {}                    # movable index -> placement a hint fixed in place
var failed_runs := 0
# rain levels: load quickly and get it right first time
var rain_clock := false
var rain_secs := 0.0
var rain_done := false
var inspections := 0
var rain_label: Label
var run_btn: Button
var putback_btn: Button
var rotate_btn: Button
var hold_tools: HBoxContainer
var piece_bar: PanelContainer       # floating tools beside the piece just loaded
var back_edit_btn: Button
# layout pieces repositioned by _layout()
var top_bar: HBoxContainer
var top_box: VBoxContainer
var goals_row: HBoxContainer
var left_panel: PanelContainer
var left_scroll: ScrollContainer
var right_panel: PanelContainer
var hold_scroll: ScrollContainer
var bottom_box: VBoxContainer
var bar_panel: PanelContainer
var brief_goals: HBoxContainer      # goals slot inside the brief card on small screens
var program_flows: Array = []       # [name label, icon flow] per inspector row
var view_btn: Button
var zoom_btns: Array = []
var compact := false
var portrait := false
# touch
var touches := {}                   # index -> position
var pinching := false
var pinch_dist := 0.0
var pinch_mid := Vector2.ZERO
var touch_mode := false            # last pointer input came from a touchscreen
var finger_down := false           # a finger is on the screen right now
var focus_piece := -1              # loaded piece showing the floating Rotate / Put back bar
var press_toggle := false          # pressed the piece already held: a tap puts it down
var press_piece := -1              # loaded piece under a press that may become a drag
var clear_armed := false           # Clear all waits for a second press
var undo_btn: Button
var bar_name: Label
var clear_btn: Button
var _focus_key := ""
const DRAG_CLEAR := 64.0             # gap left between a touch-dragged piece and the fingertip


func setup(main_node, level_dict: Dictionary, from_editor := false) -> void:
	main = main_node
	board = main.board
	rig = main.rig
	playtest = from_editor
	level_data = level_dict
	L = Level.from_dict(level_dict)
	mov = L.movable_indices()
	place.clear()
	hand_rot.clear()
	for k in range(mov.size()):
		place.append(null)
		hand_rot.append(0)
	board.reduce_motion = bool(main.save.setting("reduce_motion", false))
	board.night = int(L.chapter) == 10
	board.dock_enabled = true
	board.build(L)
	rain_clock = board.raining() and not playtest
	if not playtest:
		board.drive_in()
	# show recognisable cargo by name in the hold and in messages
	for i in range(L.pieces.size()):
		if not board.objects[i].is_empty():
			L.pieces[i].label = board.objects[i].name
		elif board.special_names.has(i):
			L.pieces[i].label = board.special_names[i]
	# on a phone held upright the lorry runs up the screen, cab at the top,
	# so its length gets the tall side and the dock sits alongside
	var vpp := get_viewport_rect().size
	rig.yaw_index = PORTRAIT_YAW if vpp.x < vpp.y * 1.05 else 0
	rig.top_down = false
	var vs: Vector2i = board.view_size()
	rig.frame(board.view_center(), vs.x, vs.y, get_viewport_rect().size.x / maxf(1.0, get_viewport_rect().size.y))
	rig.frame_box(board.fit_box())
	speed = float(main.save.setting("speed", 1))
	# restore an unfinished arrangement
	var draft = main.save.level(L.id).get("draft", null) if not playtest else null
	if draft is Array and draft.size() == mov.size():
		for k in range(mov.size()):
			if draft[k] is Dictionary:
				place[k] = draft[k]
				hand_rot[k] = int(draft[k].get("rot", 0))
		if Simulator.validate(L, place, false) != "":
			for k in range(mov.size()):
				place[k] = null
	_build_ui()
	showcase = not playtest
	_enter_edit()
	if showcase:
		_start_showcase()
	if not playtest:
		_say(str(level_data.get("intro", Flavour.intro_for(L))))


# ---------------------------------------------------------------------------
# UI construction
# ---------------------------------------------------------------------------

func _panel(min_w := 0) -> PanelContainer:
	var p := PanelContainer.new()
	if min_w > 0:
		p.custom_minimum_size.x = min_w
	return p


func _build_ui() -> void:
	for c in get_children():
		c.queue_free()
	top_spacers.clear()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = Style.theme()
	var vp0 := get_viewport_rect().size
	portrait = vp0.x < vp0.y * 1.05
	compact = portrait or vp0.x < 1400 or vp0.y < 760
	# --- top bar
	top_box = VBoxContainer.new()
	top_box.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top_box.offset_left = 16
	top_box.offset_right = -16
	top_box.offset_top = 12
	top_box.add_theme_constant_override("separation", 8)
	top_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top_box)
	var top := HBoxContainer.new()
	top_bar = top
	top.add_theme_constant_override("separation", 12)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_box.add_child(top)
	goals_row = HBoxContainer.new()
	goals_row.alignment = BoxContainer.ALIGNMENT_CENTER
	goals_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_box.add_child(goals_row)
	back_btn = Style.button("◀ Depot", func(): _leave(), "Back to the depot (Esc)")
	top.add_child(back_btn)
	# the shipment's name on a kraft consignment tag
	var tag := PanelContainer.new()
	tag.add_theme_stylebox_override("panel", Style.kraft(12))
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tbox := VBoxContainer.new()
	tbox.add_theme_constant_override("separation", -4)
	top_sub = Style.label(_subtitle(), 14, Style.KRAFT_DARK.darkened(0.45), true, true)
	top_title = Style.label(L.title.to_upper(), 30, Style.INK, true, true)
	consign_label = Style.label(_consignment(), 12, Style.KRAFT_DARK.darkened(0.5))
	consign_label.add_theme_font_override("font", Style.font_type)
	tbox.add_child(top_sub)
	tbox.add_child(top_title)
	tbox.add_child(consign_label)
	tag.add_child(tbox)
	top.add_child(tag)
	title_box = tag
	top_title.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	top_sub.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var sp := Control.new()
	top_spacers.append(sp)
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(sp)
	goals_box = HFlowContainer.new()
	goals_box.alignment = FlowContainer.ALIGNMENT_CENTER
	goals_box.add_theme_constant_override("h_separation", 8)
	goals_box.add_theme_constant_override("v_separation", 6)
	top.add_child(goals_box)
	var sp2 := Control.new()
	top_spacers.append(sp2)
	sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp2.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(sp2)
	hint_btn = Style.button("Hint", func(): _show_hint(), "Stuck? Get a clue, or have a piece put in place (H)")
	top.add_child(hint_btn)
	topview_btn = Style.button("Top view", func(): _toggle_view(), "Toggle top-down camera (T)")
	top.add_child(topview_btn)
	view_btn = Style.button("⟳", func(): rig.rotate_view(1); _sync_walls(), "Rotate view (V)")
	top.add_child(view_btn)
	zoom_btns = [Style.button("+", func(): rig.zoom_by(0.85), "Zoom in (or pinch)"),
		Style.button("−", func(): rig.zoom_by(1.18), "Zoom out (or pinch)")]
	for b in zoom_btns:
		top.add_child(b)
	for c in top.get_children():
		if c is Button:
			(c as Button).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	# --- left: inspectors and programmes
	# one slim brief card: the goals (on small screens) and each inspector's
	# programme on a single line; everything else lives on the board itself
	# the delivery note: clipped paper with the goals to tick off and each
	# inspector's programme typed underneath
	left_panel = _panel(320)
	left_panel.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 12))
	left_panel.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(left_panel)
	left_panel.add_child(W.Ruled.new(26.0, 44.0, false))
	left_scroll = ScrollContainer.new()
	left_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left_panel.add_child(left_scroll)
	var brief := VBoxContainer.new()
	brief.add_theme_constant_override("separation", 6)
	brief.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_scroll.add_child(brief)
	note_title = Style.label("DELIVERY NOTE", 24, Style.INK, true, true)
	brief.add_child(note_title)
	var rule := ColorRect.new()
	rule.color = Style.INK
	rule.custom_minimum_size.y = 2
	rule.mouse_filter = Control.MOUSE_FILTER_IGNORE
	brief.add_child(rule)
	brief_goals = HBoxContainer.new()
	brief.add_child(brief_goals)
	insp_panel = VBoxContainer.new()
	insp_panel.add_theme_constant_override("separation", 6)
	insp_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	brief.add_child(insp_panel)
	_build_programs()
	W.overlay(left_panel).add_child(W.Clip.new(12 * 0.6))
	# --- right: the cargo hold
	# the cargo hold is kept (keyboard and tests use it) but hidden: the dock
	# beside the lorry is where cargo waits, and its tools float over the piece
	right_panel = _panel(292)
	right_panel.visible = false
	add_child(right_panel)
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 8)
	right_panel.add_child(rv)
	rv.add_child(Style.label("CARGO HOLD", 16, Style.MUTED, true, true))
	hold_scroll = ScrollContainer.new()
	hold_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	rv.add_child(hold_scroll)
	hold_grid = GridContainer.new()
	hold_grid.columns = 3
	hold_grid.add_theme_constant_override("h_separation", 8)
	hold_grid.add_theme_constant_override("v_separation", 8)
	hold_scroll.add_child(hold_grid)
	# piece tools sit right under the crates, not across the screen
	hold_tools = HBoxContainer.new()
	hold_tools.add_theme_constant_override("separation", 6)
	rotate_btn = Style.button("⟳ Rotate", func(): rotate_any(), "Rotate the held or last loaded piece (R, or right-click on the trailer)")
	undo_btn = Style.button("↶", func(): undo(), "Undo the last change (Z)", 56)
	undo_btn.add_theme_font_size_override("font_size", 24)
	clear_btn = Style.button("Clear all", func(): _clear_pressed(), "Send every piece back to the hold (press twice)")
	hold_tools.add_child(rotate_btn)
	rv.add_child(hold_tools)
	info_label = RichTextLabel.new()
	info_label.bbcode_enabled = true
	info_label.fit_content = true
	info_label.custom_minimum_size = Vector2(260, 60)
	info_label.add_theme_font_size_override("normal_font_size", 15)
	info_label.add_theme_color_override("default_color", Style.MUTED)
	info_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	info_label.custom_minimum_size = Vector2(0, 0)
	info_label.scroll_active = false
	info_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	info_label.add_theme_constant_override("outline_size", 6)
	info_label.add_theme_color_override("default_color", Style.LIGHT)
	_build_hold()
	# --- bottom: action bars
	var bottom := VBoxContainer.new()
	bottom_box = bottom
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.alignment = BoxContainer.ALIGNMENT_END
	bottom.add_theme_constant_override("separation", 6)
	add_child(bottom)
	message_label = Style.label("", 17, Style.INK, true)
	message_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	message_label.add_theme_stylebox_override("normal", Style.paper(Style.PAPER_HI, 10))
	message_label.visible = false
	bottom.add_child(message_label)
	bottom.add_child(info_label)
	bar_panel = _panel()
	bar_panel.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	bottom.add_child(bar_panel)
	var bars := HBoxContainer.new()
	bars.alignment = BoxContainer.ALIGNMENT_CENTER
	bar_panel.add_child(bars)
	edit_bar = HFlowContainer.new()
	edit_bar.alignment = FlowContainer.ALIGNMENT_CENTER
	edit_bar.add_theme_constant_override("h_separation", 8)
	edit_bar.add_theme_constant_override("v_separation", 6)
	bars.add_child(edit_bar)
	run_btn = Style.button("  Begin inspection  ▶", func(): start_inspection(), "Run the inspection (Space)")
	Style.stamp_button(run_btn, 24)
	edit_bar.add_child(undo_btn)
	edit_bar.add_child(clear_btn)
	edit_bar.add_child(run_btn)
	play_bar = HFlowContainer.new()
	play_bar.alignment = FlowContainer.ALIGNMENT_CENTER
	play_bar.add_theme_constant_override("h_separation", 8)
	play_bar.add_theme_constant_override("v_separation", 6)
	bars.add_child(play_bar)
	play_bar.add_child(Style.button("◀◀", func(): seek(0), "Restart playback (Home)"))
	play_bar.add_child(Style.button("◀", func(): step_back(), "Step back one turn (←)"))
	play_btn = Style.button("Pause", func(): toggle_play(), "Play / pause (Space)", 96)
	play_bar.add_child(play_btn)
	play_bar.add_child(Style.button("▶", func(): step_forward(), "Step forward one turn (→)"))
	speed_btn = Style.button("1×", func(): cycle_speed(), "Playback speed (S)", 60)
	play_bar.add_child(speed_btn)
	turn_label = Style.label("Turn 0", 20, Style.INK, true, true)
	turn_label.add_theme_stylebox_override("normal", Style.paper(Style.PAPER_HI, 8))
	turn_label.custom_minimum_size.x = 110
	turn_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	play_bar.add_child(turn_label)
	clock_label = Style.label("", 16, Style.LIGHT)
	clock_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	clock_label.add_theme_constant_override("outline_size", 5)
	play_bar.add_child(clock_label)
	back_edit_btn = Style.button("Back to loading", func(): _enter_edit(), "Return to editing (Esc)")
	play_bar.add_child(back_edit_btn)
	# --- speech bubble
	bubble = _panel(380)
	bubble.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	bubble.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bubble.offset_left = 16
	bubble.offset_bottom = -110
	bubble.offset_top = -200
	bubble.add_theme_stylebox_override("panel", Style.paper(Style.PAPER_HI, 16))
	bubble_label = Style.label("", 17, Style.INK)
	bubble_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	bubble_label.custom_minimum_size.x = 340
	bubble.add_child(bubble_label)
	bubble.visible = false
	bubble.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: bubble.visible = false)
	add_child(bubble)
	# --- result panel
	result_panel = _panel(520)
	result_panel.set_anchors_preset(Control.PRESET_CENTER)
	result_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	result_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	var rvb := VBoxContainer.new()
	rvb.add_theme_constant_override("separation", 12)
	result_panel.add_child(W.Ruled.new(28.0, 70.0, false))
	result_panel.add_child(rvb)
	result_head = Style.label("", 13, Style.MUTED)
	result_head.add_theme_font_override("font", Style.font_type)
	rvb.add_child(result_head)
	result_title = Style.label("", 40, Style.INK, true, true)
	rvb.add_child(result_title)
	result_body = Style.label("", 18, Style.INK)
	result_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result_body.custom_minimum_size = Vector2(480, 0)
	rvb.add_child(result_body)
	result_buttons = HBoxContainer.new()
	result_buttons.alignment = BoxContainer.ALIGNMENT_BEGIN
	result_buttons.add_theme_constant_override("separation", 10)
	rvb.add_child(result_buttons)
	result_panel.visible = false
	add_child(result_panel)
	result_layer = W.overlay(result_panel)
	result_layer.add_child(W.Clip.new(26 * 0.6))
	piece_bar = PanelContainer.new()
	piece_bar.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 8, Style.KRAFT_DARK))
	var pb := HBoxContainer.new()
	pb.add_theme_constant_override("separation", 6)
	piece_bar.add_child(pb)
	bar_name = Style.label("", 15, Style.INK, true)
	bar_name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pb.add_child(bar_name)
	var rot_b := Style.button("⟳ Rotate", func(): _bar_rotate(), "Turn this piece (R)")
	Style.chunky(rot_b, Style.KRAFT, Style.INK, 4, 4)
	pb.add_child(rot_b)
	putback_btn = Style.button("✕ Put back", func(): _bar_putback(), "Send this piece back to the dock (Delete)")
	pb.add_child(putback_btn)
	piece_bar.visible = false
	add_child(piece_bar)
	# hazard tape along the foot of the screen, under the action bar
	tape = W.HazardTape.new()
	tape.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	tape.offset_top = -12
	tape.offset_bottom = 0
	add_child(tape)
	move_child(tape, 0)
	_refresh_goals(null)
	if not get_viewport().size_changed.is_connected(_layout):
		get_viewport().size_changed.connect(_layout)
	_layout.call_deferred()


## Place the panels for the current viewport: the desktop arrangement on wide
## screens, a compact one on phones in landscape, and a stacked one in portrait
## (programmes on top, hold along the bottom).
var _relayout_queued := false

func _layout() -> void:
	if not is_inside_tree() or left_panel == null:
		return
	_do_layout()
	# flow containers settle their wrapped height a frame later; lay out again
	if not _relayout_queued:
		_relayout_queued = true
		await get_tree().process_frame
		_relayout_queued = false
		if is_inside_tree():
			_do_layout()


func _do_layout() -> void:
	var vp := get_viewport_rect().size
	portrait = vp.x < vp.y * 1.05
	compact = portrait or vp.x < 1400 or vp.y < 760
	var m := 10.0 if compact else 16.0
	top_box.offset_left = m
	top_box.offset_right = -m
	top_box.offset_top = 8 if compact else 12
	top_title.add_theme_font_size_override("font_size", 20 if compact else 30)
	back_btn.text = "◀" if portrait else "◀ Depot"
	back_btn.custom_minimum_size.x = 48 if portrait else 0
	_label_view()
	# the tag hugs its text; only portrait lets it take the spare width (and trim)
	title_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL if portrait else Control.SIZE_FILL
	title_box.size_flags_stretch_ratio = 6.0
	# titles trim with an ellipsis, so they need a width of their own on wide screens
	var tw := Style.font_display_bold.get_string_size(top_title.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 20 if compact else 30).x
	tw = maxf(tw, Style.font_display_bold.get_string_size(top_sub.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x)
	title_box.custom_minimum_size.x = 0.0 if portrait else minf(tw + 30.0, vp.x * (0.34 if compact else 0.4))
	top_bar.add_theme_constant_override("separation", 6 if portrait else 12)
	for sp in top_spacers:
		sp.visible = not portrait
	for b in zoom_btns:
		b.visible = not compact
	# goals share the top row on wide screens, get their own row otherwise
	# goals are ticked off on the delivery note, whatever the screen size
	if goals_box.get_parent() != brief_goals:
		goals_box.get_parent().remove_child(goals_box)
		brief_goals.add_child(goals_box)
	goals_row.visible = false
	brief_goals.visible = true
	consign_label.visible = not compact
	note_title.add_theme_font_size_override("font_size", 18 if portrait else 24)
	hint_btn.text = "?" if portrait else "Hint"
	for b in [back_btn, hint_btn, topview_btn, view_btn]:
		b.custom_minimum_size = Vector2(44, 44) if portrait else Vector2(b.custom_minimum_size.x, 0)
		b.add_theme_font_size_override("font_size", 20 if portrait else 18)
	_fit_goals()
	run_btn.text = "  Inspect ▶  " if compact else "  Begin inspection  ▶"
	back_edit_btn.text = "Edit" if compact else "Back to loading"
	play_btn.custom_minimum_size.x = 76 if compact else 96
	# action bars wrap onto two rows when the screen is too narrow for one
	var bar_max := vp.x - 2 * m - 28
	for bar in [edit_bar, play_bar]:
		bar.add_theme_constant_override("h_separation", 6 if portrait else 8)
		bar.custom_minimum_size.x = minf(_one_line(bar, 6 if portrait else 8), bar_max)
	message_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	message_label.custom_minimum_size.x = minf(560.0 if not compact else 360.0, bar_max)
	turn_label.custom_minimum_size.x = 80 if compact else 110
	clock_label.visible = not portrait
	var top_h := top_box.get_combined_minimum_size().y + top_box.offset_top + m
	# bottom bar
	var bmin := bottom_box.get_combined_minimum_size()
	bottom_box.anchor_left = 0.5
	bottom_box.anchor_right = 0.5
	bottom_box.anchor_top = 1.0
	bottom_box.anchor_bottom = 1.0
	bottom_box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	bottom_box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bottom_box.offset_left = -bmin.x * 0.5
	bottom_box.offset_right = bmin.x * 0.5
	bottom_box.offset_bottom = -m - 12
	bottom_box.offset_top = -m - 12 - bmin.y
	var bottom_h := bottom_box.get_combined_minimum_size().y + m + 12
	var card := 76 if portrait else (72 if compact else 84)
	var card_step := card + 8
	var free := Rect2()
	var bubble_bottom := -bottom_h - 8
	if portrait:
		# the brief card hugs its content in the top-left corner
		var avail_w := vp.x - 2 * m - 16
		for pf in program_flows:
			var head: Control = pf[0]
			var flow: HFlowContainer = pf[1]
			flow.custom_minimum_size.x = minf(_one_line(flow, 3), avail_w - head.get_combined_minimum_size().x - 13)
		brief_goals.get_parent().custom_minimum_size.x = 0
		var content := (brief_goals.get_parent() as Control).get_combined_minimum_size()
		var prog_h := minf(content.y, vp.y * 0.22)
		left_scroll.custom_minimum_size = Vector2(minf(content.x, avail_w), prog_h)
		left_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
		left_panel.custom_minimum_size.x = 0
		left_panel.position = Vector2(m, top_h + 10)
		left_panel.size = Vector2.ZERO
		right_panel.custom_minimum_size.x = 0
		right_panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		right_panel.offset_left = m
		right_panel.offset_right = -m
		# every card on show: one row if they fit at a decent size, else two
		var fit := _fit_cards(hold_cards.size(), vp.x - 2 * m - 28, 2.0 * card_step, card)
		hold_grid.columns = fit[1]
		_size_cards(fit[0])
		hold_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		var hold_h: float = ceili(float(hold_cards.size()) / fit[1]) * (fit[0] + 8)
		hold_scroll.custom_minimum_size = Vector2(0, hold_h)
		info_label.visible = false
		var panel_h := 0.0  # the hold is hidden: cargo waits on the dock
		right_panel.offset_bottom = -bottom_h
		right_panel.offset_top = -bottom_h - panel_h
		free = Rect2(0, top_h + prog_h + 30, vp.x, vp.y - bottom_h - panel_h - (top_h + prog_h + 30))
		bubble_bottom = -bottom_h - panel_h - 8
	else:
		var lw := 320.0
		for pf in program_flows:
			(pf[1] as HFlowContainer).custom_minimum_size.x = 0
		var avail0 := vp.y - top_h - bottom_h - 8
		var info_h := 60.0 if not compact else 0.0
		info_label.visible = not compact and mode == "edit"
		var fit := _fit_cards(hold_cards.size(), (vp.x * 0.4 - 44) if compact else 3.0 * card_step,
			avail0 - 40 - info_h - 30 - 52, card)
		var rw := maxf(fit[1] * (fit[0] + 8) + 44.0, 3 * 52 + 44.0)
		left_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
		left_panel.custom_minimum_size.x = lw
		left_panel.position = Vector2(m, top_h + 10)
		var avail := vp.y - top_h - bottom_h - 8
		var prog_h := minf((insp_panel.get_parent() as Control).get_combined_minimum_size().y, avail - 24)
		left_scroll.custom_minimum_size = Vector2(lw - 24, prog_h)
		left_panel.size = Vector2(lw, 0)
		right_panel.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		right_panel.custom_minimum_size.x = rw
		right_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		right_panel.offset_left = -m - rw
		right_panel.offset_right = -m
		right_panel.offset_top = top_h
		right_panel.offset_bottom = top_h
		hold_grid.columns = fit[1]
		_size_cards(fit[0])
		hold_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		info_label.custom_minimum_size = Vector2(minf(620.0, vp.x - 2 * m), 0)
		var rows := ceili(float(hold_cards.size()) / fit[1])
		hold_scroll.custom_minimum_size = Vector2(0, rows * (fit[0] + 8))
		if compact:
			free = Rect2(lw + m, top_h, vp.x - lw - 2 * m, vp.y - top_h - bottom_h)
		else:
			# the yard runs under the slim top bar, but keep the dock clear of the action bar
			var bar_h := bar_panel.get_combined_minimum_size().y + m + 12.0
			free = Rect2(0, top_h * 0.35, vp.x, vp.y - bar_h - top_h * 0.35)
	bubble.offset_left = m
	bubble.offset_bottom = bubble_bottom
	bubble.offset_top = bubble_bottom - 90
	bubble_label.custom_minimum_size.x = minf(300 if compact else 340, vp.x - 2 * m - 40)
	bubble_label.add_theme_font_size_override("font_size", 14 if compact else 17)
	bubble.custom_minimum_size.x = bubble_label.custom_minimum_size.x + 40
	result_body.custom_minimum_size.x = minf(480, vp.x - 80)
	result_panel.custom_minimum_size.x = result_body.custom_minimum_size.x + 40
	if free.size.x > 10 and free.size.y > 10:
		rig.view_rect = Rect2(free.position / vp, free.size / vp)
	else:
		rig.view_rect = Rect2(0, 0, 1, 1)
	var fr: Vector2 = rig.view_rect.size * vp
	rig.base_size = _fit_size(fr.x / maxf(fr.y, 1.0))


func _fit_goals() -> void:
	if not portrait:
		goals_box.custom_minimum_size.x = 0
		return
	var w := _one_line(goals_box, 8)
	if compact:
		w = minf(w, get_viewport_rect().size.x - 44)
	goals_box.custom_minimum_size.x = w


## Biggest card size (up to `max_card`) and column count that shows all `n`
## cards inside `w` x `h` without scrolling. Cards never go below 52 px;
## if even that doesn't fit, the height is allowed to grow instead.
func _fit_cards(n: int, w: float, h: float, max_card: int) -> Array:
	n = maxi(n, 1)
	var best := [52, maxi(1, mini(n, int((w + 8) / 60.0)))]
	var best_size := 0.0
	for cols in range(n, 0, -1):     # widest first, so ties keep more columns
		var rows := ceili(float(n) / cols)
		var size := minf(max_card, minf((w + 8) / cols - 8, (h + 8) / rows - 8))
		if size > best_size + 0.5:
			best_size = size
			best = [int(size), cols]
	if best_size < 52:
		var cols := maxi(1, int((w + 8) / 60.0))
		return [52, mini(cols, n)]
	return best


func _size_cards(card: int) -> void:
	var r := clampf(card * 0.42, 28.0, 40.0)
	for c in hold_cards:
		c.custom_minimum_size = Vector2(card, card)
		if c.has_meta("name_lbl"):
			(c.get_meta("name_lbl") as Label).visible = card >= 64
		if c.has_meta("rot_btn"):
			var rb: Button = c.get_meta("rot_btn")
			rb.offset_left = -r - 2
			rb.offset_right = -2
			rb.offset_top = 2
			rb.offset_bottom = r + 2


## Width of a flow container's children laid out on one line.
func _one_line(box: Container, sep: float) -> float:
	var w := 0.0
	var n := 0
	for c in box.get_children():
		if (c as Control).visible and not c.is_queued_for_deletion():
			w += (c as Control).get_combined_minimum_size().x
			n += 1
	return w + maxf(0, n - 1) * sep


func _fit_size(aspect: float) -> float:
	# isometric footprint at 45° yaw / 35° pitch: width ~ (w + h)·0.71 across,
	# height ~ that ·0.57 plus the walls, cab and inspectors standing up
	var vs: Vector2i = board.view_size()
	var span := (vs.x + 2.0 + vs.y) * 0.707
	var need_h := span * 0.574 + 2.6
	var need_w := span + 1.2
	return maxf(need_h, need_w / maxf(aspect, 0.3))


func _consignment() -> String:
	if playtest:
		return "CONSIGNMENT No. TEST / WORKSHOP"
	return "CONSIGNMENT No. %02d-%02d / DEPOT 7" % [int(L.chapter), int(level_data.get("index_in_chapter", 1))]


func _subtitle() -> String:
	if playtest:
		return "WORKSHOP PLAYTEST"
	return "CHAPTER %d · SHIPMENT %d" % [int(L.chapter), int(level_data.get("index_in_chapter", 1))] + (" · RAIN: BEAT THE CLOCK" if Rain.is_rain_level(L) else "")


func _build_programs(shift := 0) -> void:
	shown_shift = shift
	for c in insp_panel.get_children():
		c.queue_free()
	program_rows.clear()
	program_flows.clear()
	var crew: Array = L.shifts[shift]
	if L.shifts.size() > 1:
		insp_panel.add_child(Style.label("SHIFT %d OF %d" % [shift + 1, L.shifts.size()], 13, Style.ACCENT, true))
	for k in range(crew.size()):
		var d: Dictionary = crew[k]
		# one line per inspector: colour tab, name, then the programme
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var swatch := ColorRect.new()
		swatch.color = Style.INSPECTOR_COLORS.get(str(d.name), Style.AMBER)
		swatch.custom_minimum_size = Vector2(5, 0)
		row.add_child(swatch)
		var who := str(Style.INSPECTOR_TITLES.get(str(d.name), str(d.name).capitalize()))
		if L.inspectors.size() > 1:
			who = "ABCDEF"[k] + " · " + who
		var note := "Loops this programme" if int(d.period) == 1 else "Acts every %d turns (from turn %d)" % [int(d.period), int(d.offset) + 1]
		if str(d.name) == "dog":
			note += ". Sniffs the 3×3 around it every turn"
		var head := VBoxContainer.new()
		head.add_theme_constant_override("separation", -2)
		head.alignment = BoxContainer.ALIGNMENT_CENTER
		var name_lbl := Style.label(who.to_upper(), 12 if compact else 13, Style.INK)
		name_lbl.add_theme_font_override("font", Style.font_type)
		head.add_child(name_lbl)
		if int(d.period) != 1:
			head.add_child(Style.label("every %d turns" % int(d.period), 12, Style.ACCENT))
		head.tooltip_text = note
		head.mouse_filter = Control.MOUSE_FILTER_PASS
		row.add_child(head)
		var flow := HFlowContainer.new()
		flow.add_theme_constant_override("h_separation", 3)
		flow.add_theme_constant_override("v_separation", 3)
		flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var icons := []
		for code in d.program:
			var ic := W.InstrIcon.new(str(code))
			ic.custom_minimum_size = Vector2(32, 32)
			flow.add_child(ic)
			icons.append(ic)
		row.add_child(flow)
		insp_panel.add_child(row)
		program_rows.append(icons)
		program_flows.append([head, flow])
	if L.inspectors.size() > 1:
		insp_panel.add_child(Style.label("A moves first, then B.", 12, Style.MUTED))
	if is_inside_tree():
		_layout.call_deferred()


func _build_hold() -> void:
	for c in hold_grid.get_children():
		c.queue_free()
	hold_cards.clear()
	for k in range(mov.size()):
		var i: int = mov[k]
		var card := Button.new()
		card.custom_minimum_size = Vector2(84, 84)
		card.toggle_mode = false
		card.focus_mode = Control.FOCUS_NONE
		card.tooltip_text = "%s%s\n%s" % [Style.KIND_NAMES.get(L.pieces[i].kind, "Cargo"),
			(": " + L.pieces[i].label) if L.pieces[i].label != "" else "", Style.KIND_RULES.get(L.pieces[i].kind, "")]
		var thumb := W.PieceThumb.new(L, i)
		thumb.set_anchors_preset(Control.PRESET_FULL_RECT)
		thumb.tint = board.piece_col(i)
		var ob: Dictionary = board.objects[i]
		if ob.has("id"):
			thumb.icon = load("res://assets/ui/cargo/%s.png" % ob.id)
		elif ob.has("boxes"):
			thumb.icon = load("res://assets/ui/cargo/%s.png" % Cargo.BOXES[0])
			thumb.icon_per_cell = true
		card.add_child(thumb)
		if not board.objects[i].is_empty():
			var nm := Style.label(board.objects[i].name, 11, Style.INK)
			nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			nm.clip_text = true
			nm.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			nm.mouse_filter = Control.MOUSE_FILTER_IGNORE
			nm.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
			nm.offset_top = -16
			nm.offset_left = 3
			nm.offset_right = -3
			nm.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
			nm.add_theme_constant_override("outline_size", 4)
			card.add_child(nm)
			card.set_meta("name_lbl", nm)
			thumb.offset_bottom = -10
		var num := Style.label(str(k + 1), 13, Style.MUTED)
		num.position = Vector2(6, 2)
		card.add_child(num)
		card.button_down.connect(_on_card_down.bind(k))
		# turn a piece while it's still in the hold, before dragging it out
		if _rotation_matters(i):
			var rb := Button.new()
			rb.text = "⟳"
			rb.focus_mode = Control.FOCUS_NONE
			rb.tooltip_text = "Turn this piece before loading it (R while held)"
			rb.add_theme_font_size_override("font_size", 18)
			Style.chunky(rb, Style.AMBER, Style.BG, 8, 3, 2)
			rb.set_anchors_preset(Control.PRESET_TOP_RIGHT)
			rb.pressed.connect(rotate_card.bind(k))
			card.add_child(rb)
			card.set_meta("rot_btn", rb)
		hold_grid.add_child(card)
		hold_cards.append(card)
	_refresh_hold()


func _refresh_hold() -> void:
	_refresh_tools()
	for k in range(hold_cards.size()):
		var card: Button = hold_cards[k]
		var thumb = card.get_child(0)
		thumb.placed = place[k] != null and selected != k
		thumb.rot = hand_rot[k]
		thumb.queue_redraw()
		if card.has_meta("rot_btn"):
			(card.get_meta("rot_btn") as Button).visible = place[k] == null or selected == k
		var sel := selected == k
		var face := Style.PANEL_2.lightened(0.04) if not sel else Style.AMBER.darkened(0.5)
		var edge := Style.AMBER if sel else Color(0, 0, 0, 0)
		card.add_theme_stylebox_override("normal", Style.block(face, 12, 5, 4, sel, edge))
		card.add_theme_stylebox_override("hover", Style.block(face.lightened(0.08), 12, 5, 4, sel, edge))
		card.add_theme_stylebox_override("pressed", Style.block(face, 12, 5, 4, true, edge))
	var waiting := 0
	for p in place:
		if p == null:
			waiting += 1
	if selected >= 0:
		var piece: Dictionary = L.pieces[mov[selected]]
		var goal: Dictionary = board.objective_of(mov[selected])
		var lead := "[b][color=#eef1ea]%s[/color][/b] · %s" % [Style.KIND_NAMES.get(piece.kind, "Cargo"), Style.KIND_RULES.get(piece.kind, "")]
		if not goal.is_empty():
			lead = "[b][color=#%s]%s · %s[/color][/b]  %s" % [goal.color.to_html(false), goal.verb,
				Style.KIND_NAMES.get(piece.kind, "Cargo"), goal.hint]
		info_label.text = "%s\n[color=#6f7c86]%s[/color]" % [lead,
			"Tap the trailer to load it" if touch_mode else "Click the trailer to load it · R or right-click turns it · Esc puts it down"]
	elif waiting > 0:
		info_label.text = "%d piece%s still on the dock. %s" % [
			waiting, "" if waiting == 1 else "s", "Tap one to pick it up, or drag it onto the trailer." if touch_mode else "Drag one onto the trailer, or click it then a floor tile."]
	else:
		info_label.text = "[color=#64c08a]All cargo loaded.[/color] Begin the inspection when ready."
	if run_btn:
		run_btn.disabled = waiting > 0


func _refresh_goals(snap) -> void:
	for c in goals_box.get_children():
		c.queue_free()
	var chips := []
	var stamped := 0
	if snap != null:
		stamped = snap.stamped.size()
	if L.seals.size() > 0:
		chips.append(["Seals %d/%d" % [stamped, L.seals.size()], stamped == L.seals.size(), "Every red seal must be stepped on."])
	var parcels := 0
	for p in L.pieces:
		if p.kind == "parcel":
			parcels += 1
	if parcels > 0:
		var sc: int = snap.scanned.size() if snap != null else 0
		chips.append(["Parcels scanned %d/%d" % [sc, parcels], sc == parcels, "Each priority parcel (blue SCAN ME tag) must be scanned by an inspector.", Style.OBJ_SCAN])
	if L.pads.size() > 0:
		# count bays holding the parcel addressed to them (placements while editing, snapshot in playback)
		var pl: Array = snap.place if snap != null else _full_place()
		var ok := 0
		for pad in L.pads:
			for i in range(L.pieces.size()):
				var pp = pl[i] if i < pl.size() else null
				if pp != null and int(L.pieces[i].deliver) == int(pad.id) and int(pp.get("layer", 0)) == 0 and L.cells_of(i, pp).has(pad.at):
					ok += 1
					break
		chips.append(["Bays filled %d/%d" % [ok, L.pads.size()], ok == L.pads.size(), "A parcel marked with a bay number must finish on that bay.", Style.OBJ_SCAN])
	var has_contraband := false
	for p in L.pieces:
		has_contraband = has_contraband or p.kind == "contraband"
	if has_contraband:
		chips.append(["Contraband unseen", snap != null and snap.fail.find("Caught") < 0, "Never let an inspector bump or scan the contraband (red HIDE IT tag).", Style.OBJ_HIDE])
	var has_crystal := false
	for p in L.pieces:
		has_crystal = has_crystal or p.kind == "crystal"
	if has_crystal:
		chips.append(["Lab untouched", snap != null and snap.fail.find("crystal") < 0, "Never bump or scan the home-brew lab (purple FRAGILE tag).", Style.OBJ_FRAGILE])
	var exact := int(L.goals.get("exact_turns", 0))
	if exact > 0:
		chips.append(["Finish on turn %d exactly" % exact, false, "The last inspector must leave on exactly this turn."])
	if bool(L.goals.get("sync_exit", false)):
		chips.append(["Leave together", false, "All inspectors must exit on the same turn."])
	if L.shifts.size() > 1:
		chips.append(["Pass all %d shifts" % L.shifts.size(), snap != null and bool(snap.won), "The same load must pass every inspection round in turn. Each shift starts again from your arrangement."])
	chips.append([("Out by turn %d" if compact else "Everyone out by turn %d") % L.turns, false, "All inspectors must leave through an EXIT door."])
	if rain_clock:
		chips.append(["", rain_done, "It's chucking it down. Load fast and pass first time: the clock runs while you load, and each inspection counts."])
	# each goal is a line on the delivery note with a tickbox; objective lines
	# outline their box in the colour of the tags on their cargo
	for ch in chips:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8 if compact else 10)
		row.tooltip_text = ch[2]
		row.mouse_filter = Control.MOUSE_FILTER_PASS
		row.custom_minimum_size.x = 0.0 if portrait else 276.0
		var box_col: Color = ch[3] if ch.size() > 3 else Style.INK
		row.add_child(W.TickBox.new(ch[1], box_col, 16 if compact else 20))
		var lab := Style.label(ch[0], 15 if compact else 20, Style.OK if ch[1] else Style.INK, false, true)
		lab.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(lab)
		if ch[0] == "":
			rain_label = lab
			_update_clock()
		goals_box.add_child(row)
	_fit_goals()


func _refresh_program(snap) -> void:
	for k in range(program_rows.size()):
		var row: Array = program_rows[k]
		var a = snap.insp[k] if snap != null else null
		var cur := -1
		if a != null and str(a.instr) != "" and str(a.instr) != "-" and int(a.ip) > 0:
			cur = (int(a.ip) - 1) % row.size()
		var nxt := (int(a.ip) % row.size()) if a != null else 0
		for j in range(row.size()):
			var ic = row[j]
			ic.state = 1 if j == cur else (3 if (j == nxt and mode == "play") else 0)
			if a != null and a.gone:
				ic.state = 2
			ic.queue_redraw()


func _say(text: String, secs := 6.0) -> void:
	if text == "" or test_mode:
		return
	var d: Dictionary = L.inspectors[0]
	bubble_label.text = "%s:  “%s”" % [Style.INSPECTOR_TITLES.get(str(d.name), "Inspector"), text]
	bubble.visible = true
	var my := bubble_label.text
	get_tree().create_timer(secs).timeout.connect(func(): if bubble_label.text == my: bubble.visible = false)


func _msg(text: String, color := Style.INK) -> void:
	message_label.text = text
	message_label.visible = text != ""
	message_label.add_theme_color_override("font_color", color)


func _show_hint() -> void:
	var hint := str(level_data.get("hint", ""))
	var lines := []
	if hint != "":
		lines.append(hint)
	lines.append("Bumping into anything solid wastes that instruction: the inspector stays put.")
	lines.append("Programmes loop forever. Inspectors stop only when they walk out of an EXIT.")
	var buttons := [["Got it", func(): result_panel.visible = false]]
	if mode == "edit" and _hint_target().size() > 0:
		lines.append("Still stuck? I can load one piece where it belongs.")
		buttons.push_front(["Show me a piece", func(): result_panel.visible = false; reveal_piece()])
	elif mode == "edit" and _solution().size() > 0:
		lines.append("Everything you have loaded matches a known answer. Try the inspection!")
	_show_result("Clipboard notes", "\n\n".join(lines), buttons, Style.CYAN)


func _solution() -> Array:
	var sol = level_data.get("solution", [])
	return sol if sol is Array and sol.size() == mov.size() else []


func _matches(j: int, k: int, sol: Array) -> bool:
	# piece j sits where the known answer puts piece k (identical pieces swap freely)
	if place[j] == null:
		return false
	var a = L.pieces[mov[j]]
	var b = L.pieces[mov[k]]
	if a.kind != b.kind or L.shapes[mov[j]] != L.shapes[mov[k]]:
		return false
	if int(place[j].layer) != int(sol[k].get("layer", 0)):
		return false
	if a.kind != "crate" and posmod(int(place[j].rot), 4) != posmod(int(sol[k].get("rot", 0)), 4):
		return false
	var ca: Array = L.cells_of(mov[j], place[j])
	var cb: Array = L.cells_of(mov[k], sol[k])
	ca.sort()
	cb.sort()
	return ca == cb


## The next spot from the known answer that the player hasn't filled yet:
## [solution index, piece to use], lowest layer first. Empty when done.
func _hint_target() -> Array:
	var sol := _solution()
	if sol.is_empty():
		return []
	var used := {}
	var todo := []
	for k in range(sol.size()):
		var hit := -1
		for j in range(place.size()):
			if not used.has(j) and _matches(j, k, sol):
				hit = j
				break
		if hit >= 0:
			used[hit] = true
		else:
			todo.append(k)
	if todo.is_empty():
		return []
	todo.sort_custom(func(x, y): return int(sol[x].get("layer", 0)) < int(sol[y].get("layer", 0)))
	var k: int = todo[0]
	# prefer an identical piece that is still in the hold, then any misplaced one
	var pick := -1
	for pass_i in range(2):
		for j in range(place.size()):
			if used.has(j) or (pass_i == 0 and place[j] != null):
				continue
			if L.pieces[mov[j]].kind == L.pieces[mov[k]].kind and L.shapes[mov[j]] == L.shapes[mov[k]]:
				pick = j
				break
		if pick >= 0:
			break
	return [k, pick if pick >= 0 else k]


## Put every hinted piece back where its hint put it, unloading anything in
## the way. Hints are for keeps: undo and Unload all leave them alone.
func _apply_hints() -> void:
	for j in hinted:
		var want: Dictionary = hinted[j]
		var cells: Array = L.cells_of(mov[j], want)
		for o in range(place.size()):
			if o == j or hinted.has(o) or place[o] == null or int(place[o].layer) != int(want.get("layer", 0)):
				continue
			for c in L.cells_of(mov[o], place[o]):
				if cells.has(c):
					place[o] = null
					break
		place[j] = want.duplicate()
		hand_rot[j] = int(want.get("rot", 0))


func _locked(k: int) -> bool:
	if k >= 0 and hinted.has(k):
		_msg("That piece was placed by a hint, so it stays put.", Style.CYAN)
		main.sfx("bump", 1.4, -8)
		return true
	return false


## Load one piece where the known answer puts it, unloading anything in its way.
func reveal_piece() -> bool:
	if mode != "edit":
		return false
	var t := _hint_target()
	if t.is_empty():
		_msg("Nothing to show: everything loaded matches a known answer.", Style.CYAN)
		return false
	var sol := _solution()
	var k: int = t[0]
	var j: int = t[1]
	var want: Dictionary = sol[k].duplicate()
	hinted[j] = want
	_apply_hints()
	selected = -1
	hints_used += 1
	edits += 1
	main.sfx("place_wood")
	_after_change()
	var name: String = L.pieces[mov[j]].label if L.pieces[mov[j]].label != "" else Style.KIND_NAMES.get(L.pieces[mov[j]].kind, "Cargo")
	_msg("Hint: %s (card %d) goes there." % [name, j + 1], Style.CYAN)
	return true


## Solving happens from above; the inspection plays out in 2.5D.
func _set_view(top: bool, glide := false) -> void:
	if showcase_tween:
		showcase_tween.kill()
	rig.steer = false
	rig.spin_yaw = 0.0
	if glide:
		rig.ease_rate = 2.6
		get_tree().create_timer(1.6).timeout.connect(func(): if is_instance_valid(rig): rig.ease_rate = 9.0)
	else:
		rig.ease_rate = 9.0
	rig.top_down = top
	_sync_walls()
	_label_view()


func _toggle_view() -> void:
	showcase = false
	_set_view(not rig.top_down)


func _label_view() -> void:
	if topview_btn:
		topview_btn.text = ("3D" if compact else "3D view") if rig.top_down else ("Top" if compact else "Top view")


## Level opening: one continuous camera move. The lorry arrives in 2.5D, the
## camera sweeps once across the cargo laid out on the dock and, without
## stopping or turning back, tilts up into the top view to solve.
const SHOWCASE_SECS := 4.8
const SHOWCASE_YAW0 := 80.0     # degrees; the iso view is 45, the top view 0
const PORTRAIT_YAW := 1         # quarter turns of the view in portrait

func _start_showcase() -> void:
	rig.top_down = false
	_sync_walls()
	_label_view()
	if board.reduce_motion:
		get_tree().create_timer(1.6).timeout.connect(func():
			if is_instance_valid(self) and showcase and mode == "edit":
				_end_showcase())
		return
	rig.steer = true
	_showcase_at(0.0)
	showcase_tween = create_tween()
	showcase_tween.tween_method(_showcase_at, 0.0, 1.0, SHOWCASE_SECS)
	showcase_tween.finished.connect(func():
		if is_instance_valid(self) and showcase and mode == "edit":
			showcase = false
			rig.steer = false
			rig.top_down = true
			_sync_walls()
			_label_view())


## One point on the opening move, t from 0 to 1: the turn runs the whole way
## (easing in and out), the tilt up to the top view takes the second half.
func _showcase_at(t: float) -> void:
	var turn := 0.5 - 0.5 * cos(PI * t)
	var u := clampf((t - 0.38) / 0.62, 0.0, 1.0)
	var tilt := u * u * (3.0 - 2.0 * u)
	rig.steer_yaw = deg_to_rad(lerpf(SHOWCASE_YAW0, 0.0, turn) + 90.0 * rig.yaw_index)
	rig.steer_pitch = deg_to_rad(lerpf(rig.ISO_PITCH, rig.TOP_PITCH, tilt))
	# lower the near walls once the view is mostly overhead
	if tilt > 0.5 and not rig.top_down:
		rig.top_down = true
		_sync_walls()
		_label_view()


func _end_showcase() -> void:
	showcase = false
	_set_view(true, true)


func _sync_walls() -> void:
	# lower walls on the camera side so cargo stays visible
	var near: Array = rig.near_sides()
	for w in board.wall_nodes:
		var low: bool = near.has(int(w.side)) or rig.top_down
		w.node.scale.y = 0.35 if low else 1.0


# ---------------------------------------------------------------------------
# Edit mode
# ---------------------------------------------------------------------------

func _enter_edit() -> void:
	mode = "edit"
	playing = false
	pending_result = false
	result_panel.visible = false
	edit_bar.visible = true
	play_bar.visible = false
	history.clear()
	board.show_trail([], 0, false)
	_show_edit_board()
	_refresh_hold()
	_refresh_goals(null)
	_refresh_program(null)
	if not showcase:
		_set_view(true)
		rig.focus_box(board.fit_box())
	_sync_walls()
	_msg("")
	_layout.call_deferred()


func _full_place() -> Array:
	var full: Array = []
	full.resize(L.pieces.size())
	for i in range(L.pieces.size()):
		if L.pieces[i].fixed:
			full[i] = L.pieces[i].place
	for k in range(mov.size()):
		if place[k] != null and k != selected:
			full[mov[k]] = place[k]
	return full


func _show_edit_board() -> void:
	var solid := []
	for i in range(L.pieces.size()):
		var p: Dictionary = L.pieces[i]
		solid.append(not ((p.kind == "phase" and int(p.phase) != 0) or (p.kind == "toggle" and not p.solid_start)))
	board.set_selected(-1)
	board.held_piece = mov[selected] if selected >= 0 and place[selected] != null else -1
	board.lifted_piece = mov[selected] if selected >= 0 and place[selected] == null else -1
	board.lifted_rot = hand_rot[selected] if selected >= 0 else 0
	# unloaded cargo keeps the last turn it was given
	for k in range(mov.size()):
		board.set_dock_rot(mov[k], hand_rot[k])
	board.show_edit(_full_place(), solid)
	_update_ghost()


func _anchor_offset(k: int, rot: int) -> Vector2i:
	var shape: Array = L.shapes[mov[k]][posmod(rot, 4)]
	var sum := Vector2.ZERO
	for v in shape:
		sum += Vector2(v)
	sum /= shape.size()
	var best: Vector2i = shape[0]
	for v in shape:
		if Vector2(v).distance_to(sum) < Vector2(best).distance_to(sum) - 0.01:
			best = v
	return best


func _place_for(k: int, cell: Vector2i) -> Dictionary:
	var rot: int = hand_rot[k]
	var a := _anchor_offset(k, rot)
	var at := cell - a
	var i: int = mov[k]
	# choose the lowest layer that rests on the floor or on cargo
	var layer := 0
	var full := _full_place()
	var stacking := bool(L.goals.get("stacking", false))
	var shape: Array = L.shapes[i][posmod(rot, 4)]
	for off in shape:
		var c: Vector2i = at + off
		if L.in_bounds(c):
			layer = maxi(layer, board.surface_height(c, full) if stacking else L.fh(c))
	if layer > 1:
		layer = 1
	return {"x": at.x, "y": at.y, "rot": rot, "layer": layer}


func can_place(k: int, p: Dictionary) -> String:
	var trial := place.duplicate()
	trial[k] = p
	for j in range(trial.size()):
		if j == selected and j != k:
			trial[j] = null
	return Simulator.validate(L, trial, false)


func _update_ghost() -> void:
	var cell := hover if hover.x >= 0 else kb_cursor
	if selected < 0 or cell.x < 0 or mode != "edit":
		board.clear_ghost()
		board.show_hover(hover if mode == "edit" else Vector2i(-1, -1))
		return
	var p := _place_for(selected, cell)
	var why := can_place(selected, p)
	board.show_ghost(mov[selected], p, why == "")
	board.show_hover(Vector2i(-1, -1))
	if why != "":
		_msg(why, Style.RED)
	else:
		_msg("")


func _push_undo() -> void:
	undo_stack.append({"place": place.duplicate(true), "rot": hand_rot.duplicate()})
	if undo_stack.size() > 200:
		undo_stack.pop_front()


func undo() -> void:
	if mode != "edit" or undo_stack.is_empty():
		return
	var u: Dictionary = undo_stack.pop_back()
	place = u.place
	hand_rot = u.rot
	_apply_hints()
	selected = -1
	focus_piece = -1
	main.sfx("pickup")
	_after_change()


func reset_all() -> void:
	if mode != "edit":
		return
	_push_undo()
	for k in range(place.size()):
		if not hinted.has(k):
			place[k] = null
	selected = -1
	main.sfx("pickup")
	_after_change()


func _after_change() -> void:
	_show_edit_board()
	_refresh_hold()
	if not playtest:
		main.save.store_draft(L.id, place)


func select_piece(k: int) -> void:
	if showcase:
		_end_showcase()
	if mode != "edit" or _locked(k):
		return
	focus_piece = -1
	if selected == k:
		selected = -1
	else:
		selected = k
		if place[k] != null:
			hand_rot[k] = int(place[k].rot)
		main.sfx("pickup")
	_show_edit_board()
	_refresh_hold()


func rotate_held(step: int) -> void:
	if selected < 0 or mode != "edit":
		return
	hand_rot[selected] = posmod(hand_rot[selected] + step, 4)
	main.sfx("rotate")
	_refresh_hold()
	_show_edit_board()


## Whether turning piece i changes anything (a 1x1 plain crate looks the same).
func _rotation_matters(i: int) -> bool:
	var shapes: Array = L.shapes[i]
	var same := true
	for r in range(1, shapes.size()):
		var a: Array = shapes[r].duplicate()
		var b: Array = shapes[0].duplicate()
		a.sort()
		b.sort()
		if a != b:
			same = false
	return not (same and L.pieces[i].kind in ["crate", "parcel", "crystal", "contraband", "clock", "tall", "magnet", "toggle", "phase"])


## Turn a piece that's still in the hold (or held): its card shows the new way.
func rotate_card(k: int) -> void:
	if mode != "edit" or k < 0:
		return
	if place[k] != null and selected != k:
		rotate_placed(k)
		return
	hand_rot[k] = posmod(hand_rot[k] + 1, 4)
	main.sfx("rotate")
	_refresh_hold()
	_show_edit_board()


## Rotate whatever the player is working with: the held piece, else the one
## last loaded.
func rotate_any() -> void:
	if selected >= 0:
		rotate_held(1)
	elif focus_piece >= 0:
		rotate_placed(focus_piece)


## Turn a loaded piece where it stands. If it doesn't fit, try nudging it one
## cell in each direction before giving up.
func rotate_placed(k: int) -> bool:
	if mode != "edit" or k < 0 or place[k] == null or _locked(k):
		return false
	var old: Dictionary = place[k]
	var old_rot := int(old.rot)
	var pivot := Vector2i(int(old.x), int(old.y)) + _anchor_offset(k, old_rot)
	var keep_hand: int = hand_rot[k]
	hand_rot[k] = posmod(old_rot + 1, 4)
	selected = k            # so the piece doesn't count as its own support
	var found = null
	for d in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1),
			Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
		var p := _place_for(k, pivot + d)
		if can_place(k, p) == "":
			found = p
			break
	selected = -1
	if found == null:
		hand_rot[k] = keep_hand
		_msg("No room to turn it here. Drag it somewhere roomier.", Style.RED)
		main.sfx("bump", 1.4, -8)
		return false
	_push_undo()
	place[k] = found
	focus_piece = k
	edits += 1
	main.sfx("rotate")
	_after_change()
	return true


func _clear_pressed() -> void:
	if not clear_armed:
		clear_armed = true
		_refresh_tools()
		get_tree().create_timer(3.0).timeout.connect(func():
			if clear_armed:
				clear_armed = false
				_refresh_tools())
		return
	clear_armed = false
	reset_all()
	_msg("Trailer cleared. Undo puts it all back.", Style.MUTED)


func _refresh_tools() -> void:
	if rotate_btn == null:
		return
	rotate_btn.disabled = selected < 0 and focus_piece < 0
	undo_btn.disabled = undo_stack.is_empty()
	var loose := false
	for k in range(place.size()):
		if place[k] != null and not hinted.has(k):
			loose = true
	clear_btn.disabled = not loose
	if not loose:
		clear_armed = false
	clear_btn.text = "Really?" if clear_armed else "Clear"
	if clear_armed:
		Style.chunky(clear_btn, Style.RED, Color("#fff3e4"), 4, 4)
	else:
		Style.chunky(clear_btn, Style.PAPER_HI, Style.INK, 4, 4)


func try_place(cell: Vector2i) -> bool:
	if selected < 0:
		return false
	var p := _place_for(selected, cell)
	var why := can_place(selected, p)
	if why != "":
		_msg(why, Style.RED)
		main.sfx("bump", 1.4, -8)
		return false
	_push_undo()
	place[selected] = p
	focus_piece = selected
	edits += 1
	var kind: String = L.pieces[mov[selected]].kind
	main.sfx("place_metal" if kind in ["crystal", "wheel", "clock"] else "place_wood", randf_range(0.92, 1.08))
	selected = -1     # keep the hand empty after placing; feels calmer
	_after_change()
	return true


func _next_unplaced() -> int:
	for k in range(place.size()):
		if place[k] == null:
			return k
	return -1


func piece_at_cell(c: Vector2i) -> int:
	# topmost movable piece covering the cell
	var best := -1
	var best_layer := -1
	for k in range(place.size()):
		var p = place[k]
		if p == null:
			continue
		if L.cells_of(mov[k], p).has(c) and int(p.layer) > best_layer:
			best = k
			best_layer = int(p.layer)
	return best


func return_to_hold(k: int) -> void:
	if _locked(k):
		return
	if k < 0 or place[k] == null:
		if k == selected:
			selected = -1
			_after_change()
		return
	_push_undo()
	place[k] = null
	if focus_piece == k:
		focus_piece = -1
	if selected == k:
		selected = -1
	main.sfx("pickup")
	_after_change()


func _on_card_down(k: int) -> void:
	if mode != "edit":
		return
	if selected != k:
		select_piece(k)
		if selected != k:
			return
		press_toggle = false
	else:
		# already held: a drag carries it on, a plain tap puts it back down
		press_toggle = true
	dragging = true
	drag_from_board = false
	press_pos = get_viewport().get_mouse_position()


# ---------------------------------------------------------------------------
# Inspection playback
# ---------------------------------------------------------------------------

func start_inspection() -> void:
	if mode != "edit":
		return
	board.finish_drive()
	for p in place:
		if p == null:
			_msg("Load every piece of cargo before the inspection.", Style.ACCENT)
			return
	var why := Simulator.validate(L, place)
	if why != "":
		_msg(why, Style.RED)
		return
	selected = -1
	board.clear_ghost()
	board.show_hover(Vector2i(-1, -1))
	inspections += 1
	var s = Simulator.simulate(L, place, true)
	history = s.history
	sim_result = s.result()
	if not playtest:
		main.save.record_attempt(L.id)
	mode = "play"
	showcase = false
	_set_view(false)
	# the inspection plays out close up on the lorry, at the 2.5D angle
	rig.focus_box(board.truck_box(), 0.82)
	edit_bar.visible = false
	play_bar.visible = true
	_layout.call_deferred()
	play_index = 0
	play_t = 0.0
	playing = true
	pending_result = true
	main.sfx("windup")
	_refresh_hold()
	_show_frame()
	_update_play_button()


func _show_frame() -> void:
	var a: Dictionary = history[play_index]
	if play_index + 1 < history.size() and play_t > 0.0:
		board.show_between(a, history[play_index + 1], play_t)
	else:
		board.show_snapshot(a)
	var shown := play_index + (1 if play_t >= 0.5 and play_index + 1 < history.size() else 0)
	var snap: Dictionary = history[shown]
	var sh := int(snap.get("shift", 0))
	if sh != shown_shift:
		_build_programs(sh)
	turn_label.text = ("Shift %d · Turn %d" % [sh + 1, int(snap.turn)]) if L.shifts.size() > 1 else "Turn %d" % int(snap.turn)
	var has_phase := false
	for p in L.pieces:
		has_phase = has_phase or p.kind in ["phase"]
	clock_label.text = ("Clock %s%s" % ["even" if int(snap.clock) % 2 == 0 else "odd", "  (stopped)" if int(snap.frozen) > 0 else ""]) if has_phase or int(snap.frozen) > 0 else ""
	_refresh_program(snap)
	_refresh_goals(snap)
	board.show_trail(history, shown, bool(main.save.setting("trails", true)))


func _advance_to(i: int) -> void:
	play_index = clampi(i, 0, history.size() - 1)
	play_t = 0.0
	var snap: Dictionary = history[play_index]
	board.play_events(snap)
	_sound_for(snap)
	for ev in snap.events:
		if str(ev.type) == "shift":
			_say("Shift %d of %d. Same load, fresh clipboard." % [int(ev.shift) + 1, L.shifts.size()], 4.0)
	_show_frame()
	if play_index == history.size() - 1:
		playing = false
		_update_play_button()
		if pending_result:
			pending_result = false
			_finish()


func _sound_for(snap: Dictionary) -> void:
	var played := {}
	for ev in snap.events:
		var name := ""
		match str(ev.type):
			"move", "carried": name = "step"
			"bump", "ledge": name = "bump"
			"turn": name = "turn"
			"stamp": name = "stamp"
			"scan": name = "scan"
			"parcel": name = "parcel_ok"
			"crystal", "caught", "sniffed": name = "crystal"
			"arrow": name = "arrow"
			"toggle": name = "toggle"
			"clock": name = "clock"
			"gate_open", "gate_shut": name = "gate"
			"roll", "pull": name = "belt"
			"spin", "spin_cargo": name = "spin"
			"exit": name = "exit"
			"climb", "drop": name = "step"
		if name != "" and not played.has(name):
			played[name] = true
			main.sfx(name, randf_range(0.95, 1.05))


## Keep the floating Rotate / Put back bar just above the piece last loaded.
func _update_piece_bar() -> void:
	if piece_bar == null:
		return
	var show := mode == "edit" and focus_piece >= 0 and focus_piece < place.size() \
		and place[focus_piece] != null and selected < 0 and not dragging \
		and not pinching and not result_panel.visible and not hinted.has(focus_piece)
	# a piece picked up off the dock gets the same bar, over its pallet
	var on_dock: bool = mode == "edit" and selected >= 0 and place[selected] == null and not pinching \
		and not result_panel.visible and board.dock_rects.has(mov[selected]) \
		and not (dragging and get_viewport().get_mouse_position().distance_to(press_pos) > 12.0)
	if on_dock:
		var r: Rect2 = board.dock_rects[mov[selected]]
		var lo := Vector2(INF, INF)
		var hi := Vector2(-INF, -INF)
		for corner in [r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)]:
			for y in [board.DOCK_Y, board.DOCK_Y + 1.2]:
				var p: Vector2 = rig.cam.unproject_position(board.to_global(Vector3(corner.x, y, corner.y)))
				lo = lo.min(p)
				hi = hi.max(p)
		bar_name.text = _piece_name(mov[selected])
		putback_btn.text = "✕"
		putback_btn.tooltip_text = "Put it down (Esc)"
		_place_bar(lo, hi)
		piece_bar.visible = true
	if show:
		var lo := Vector2(INF, INF)
		var hi := Vector2(-INF, -INF)
		for c in L.cells_of(mov[focus_piece], place[focus_piece]):
			var p: Vector2 = rig.cam.unproject_position(board.to_global(board.cell_pos(c, int(place[focus_piece].layer))))
			lo = lo.min(p)
			hi = hi.max(p)
		bar_name.text = _piece_name(mov[focus_piece])
		putback_btn.text = "✕ Put back"
		putback_btn.tooltip_text = "Send this piece back to the dock (Delete)"
		var sz := piece_bar.get_combined_minimum_size()
		var vp := get_viewport_rect().size
		var at := Vector2((lo.x + hi.x) * 0.5 - sz.x * 0.5, lo.y - sz.y - 40)
		if at.y < 8:
			at.y = hi.y + 34       # no room above: go below the piece
		at.x = clampf(at.x, 8, vp.x - sz.x - 8)
		at.y = clampf(at.y, 8, vp.y - sz.y - 8)
		piece_bar.position = at
		piece_bar.size = sz
	piece_bar.visible = show or on_dock
	var key := str(focus_piece, place[focus_piece]) if show else ""
	if key != _focus_key:
		_focus_key = key
		board.show_focus(L.cells_of(mov[focus_piece], place[focus_piece]) if show else [], int(place[focus_piece].layer) if show else 0)


func _piece_name(i: int) -> String:
	var lab := str(L.pieces[i].get("label", ""))
	return lab if lab != "" else Style.KIND_NAMES.get(L.pieces[i].kind, "Cargo")


func _place_bar(lo: Vector2, hi: Vector2) -> void:
	var sz := piece_bar.get_combined_minimum_size()
	var vp := get_viewport_rect().size
	var at := Vector2((lo.x + hi.x) * 0.5 - sz.x * 0.5, lo.y - sz.y - 12)
	if at.y < 8:
		at.y = hi.y + 12
	piece_bar.position = Vector2(clampf(at.x, 8, vp.x - sz.x - 8), clampf(at.y, 8, vp.y - sz.y - 8))
	piece_bar.size = sz


func _bar_rotate() -> void:
	if selected >= 0:
		rotate_held(1)
	else:
		rotate_placed(focus_piece)


func _bar_putback() -> void:
	if selected >= 0:
		select_piece(selected)  # put it down again
	else:
		return_to_hold(focus_piece)


func _update_clock() -> void:
	if rain_label == null or not is_instance_valid(rain_label):
		return
	var t := int(rain_secs)
	rain_label.text = "%sRain clock %d:%02d · go %d" % ["✓ " if rain_done else "", t / 60, t % 60, maxi(1, inspections + (0 if mode == "play" or rain_done else 1))]


func _process(delta: float) -> void:
	if rain_clock and not rain_done and mode == "edit" and not board.driving and not showcase:
		var before := int(rain_secs)
		rain_secs += delta
		if int(rain_secs) != before:
			_update_clock()
	_update_piece_bar()
	if mode != "play" or history.is_empty():
		return
	if playing:
		play_t += delta * speed / TURN_TIME
		if play_t >= 1.0:
			_advance_to(play_index + 1)
		else:
			_show_frame()


func toggle_play() -> void:
	if mode != "play":
		return
	if play_index >= history.size() - 1:
		seek(0)
		playing = true
	else:
		playing = not playing
	_update_play_button()


func _update_play_button() -> void:
	if play_btn:
		play_btn.text = "Pause" if playing else "Play"


func step_forward() -> void:
	if mode != "play":
		return
	playing = false
	_update_play_button()
	if play_index < history.size() - 1:
		_advance_to(play_index + 1)


func step_back() -> void:
	if mode != "play":
		return
	playing = false
	_update_play_button()
	play_index = maxi(0, play_index - (0 if play_t > 0.0 else 1))
	play_t = 0.0
	result_panel.visible = false
	_show_frame()


func seek(i: int) -> void:
	if mode != "play":
		return
	play_index = clampi(i, 0, history.size() - 1)
	play_t = 0.0
	result_panel.visible = false
	_show_frame()


func cycle_speed() -> void:
	speed = {1.0: 2.0, 2.0: 4.0, 4.0: 0.5, 0.5: 1.0}.get(speed, 1.0)
	speed_btn.text = ("%.1f×" % speed) if speed < 1.0 else ("%d×" % int(speed))
	main.save.set_setting("speed", speed)


func _finish() -> void:
	if sim_result.won:
		var par := int(level_data.get("par", 0))
		var clockwork: bool = par > 0 and int(sim_result.turns) <= par
		var first := false
		if not playtest:
			first = main.save.record_win(L.id, int(sim_result.turns), clockwork, place, edits)
			main.save.store_draft(L.id, place)
			var moved := []
			for o in board.objects:
				if o.has("id"):
					moved.append(o.id)
			main.save.record_transport(moved)
		main.sfx("win")
		board.celebrate()
		var body := "Signed off in %d turns." % int(sim_result.turns)
		if par > 0:
			body += "  Fastest known: %d.%s" % [par, "  ⚙ Clockwork rating!" if clockwork else ""]
		if hints_used > 0:
			body += "\n%d %s used." % [hints_used, "hint" if hints_used == 1 else "hints"]
		if rain_clock and not rain_done:
			rain_done = true
			var r := Rain.score(rain_secs, inspections, hints_used, mov.size())
			var best := 0
			if not playtest:
				best = main.save.record_rain(L.id, int(r.score))
			var t := int(rain_secs)
			body += "\n\nRAIN SCORE %d · %s\nLoaded in %d:%02d (par %d:%02d) · %d %s" % [r.score, r.rating,
				t / 60, t % 60, int(r.par) / 60, int(r.par) % 60, inspections, "inspection" if inspections == 1 else "inspections"]
			if best > int(r.score):
				body += " · best %d" % best
			elif best == int(r.score) and best > 0:
				body += " · new best!"
			_update_clock()
		var outro := str(level_data.get("outro", ""))
		if outro != "":
			body += "\n\n“%s”" % outro
		var buttons := [["Watch again", func(): seek(0); playing = true; _update_play_button()],
			["Back to loading", func(): _enter_edit()]]
		if playtest:
			buttons.append(["Back to workshop", func(): back_requested.emit()])
		else:
			buttons.append(["Next shipment ›", func(): _drive_off()])
		_show_result("SHIPMENT CLEARED", body, buttons, Style.GREEN)
	else:
		main.sfx("fail")
		failed_runs += 1
		if failed_runs >= 4 and hint_btn:
			Style.chunky(hint_btn, Style.TAPE, Style.INK, 4, 4)
		var ft := int(sim_result.fail_turn)
		_show_result("INSPECTION FAILED", str(sim_result.fail) + "\n\n" + Flavour.fail_quip(L, str(sim_result.fail)),
			[["Show turn %d" % ft, func(): seek(maxi(0, ft - 1)); result_panel.visible = false],
			["Back to loading", func(): _enter_edit()]], Style.RED)


## Waved off: the lorry drives away, the yard dips to black as it goes, and the
## next shipment's lorry pulls in when the new level opens.
func _drive_off() -> void:
	if board.leaving:
		return
	result_panel.visible = false
	mode = "leaving"
	main.sfx("windup")
	if board.reduce_motion:
		next_requested.emit()
		return
	get_tree().create_timer(1.75).timeout.connect(func(): main.fade_out(0.4))
	board.drive_out(func(): next_requested.emit())


func _show_result(title: String, body: String, buttons: Array, color: Color) -> void:
	# an inspection report on the clipboard, rubber-stamped with the verdict
	result_head.text = ("INSPECTION REPORT · " if color != Style.CYAN else "DEPOT NOTES · ") + _consignment().replace("CONSIGNMENT ", "")
	result_title.text = title
	result_title.add_theme_color_override("font_color", Style.INK)
	result_body.text = body
	for c in result_buttons.get_children():
		c.queue_free()
	for i in range(buttons.size()):
		var b: Array = buttons[i]
		var btn := Style.button(b[0], b[1])
		if i == buttons.size() - 1 and color != Style.CYAN:
			Style.stamp_button(btn, 20)
		result_buttons.add_child(btn)
	result_panel.add_theme_stylebox_override("panel", Style.paper(Style.PAPER, 26))
	if result_stamp:
		result_stamp.queue_free()
		result_stamp = null
	if color == Style.GREEN or color == Style.RED:
		result_stamp = W.Stamp.new("PASSED" if color == Style.GREEN else "FAILED", Style.OK if color == Style.GREEN else Style.STAMP, -11.0, 44, "DEPOT 7")
		result_layer.add_child(result_stamp)
		result_stamp.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		result_stamp.offset_left = -result_stamp.size.x + 6
		result_stamp.offset_right = 6
		result_stamp.offset_top = 0
		result_stamp.offset_bottom = result_stamp.size.y
	result_panel.visible = true


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------

func _leave() -> void:
	if not playtest:
		main.save.store_draft(L.id, place)
	back_requested.emit()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if pinching:
			return
		if event.device != InputEvent.DEVICE_ID_EMULATION:
			if finger_down:
				return  # browsers echo touches as mouse moves too
			touch_mode = false
		elif event.button_mask == 0:
			return
		_on_motion(event.position)
	elif event is InputEventMouseButton:
		if pinching:
			return
		touch_mode = event.device == InputEvent.DEVICE_ID_EMULATION
		_on_button(event)
	elif event is InputEventKey and event.pressed and not event.echo:
		_on_key(event)
	elif event is InputEventMagnifyGesture:
		rig.zoom_by(1.0 / event.factor)


## Two-finger gestures on touchscreens: pinch to zoom, drag to pan. A second
## finger cancels whatever the first one started.
func _touch(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		touch_mode = true
		finger_down = event.pressed or touches.size() > 1
		if event.pressed:
			touches[event.index] = event.position
		else:
			touches.erase(event.index)
		if touches.size() >= 2 and not pinching:
			pinching = true
			if dragging:
				dragging = false
				if drag_from_board:
					selected = -1
					_show_edit_board()
					_refresh_hold()
			var pts: Array = touches.values()
			pinch_dist = (pts[0] as Vector2).distance_to(pts[1])
			pinch_mid = ((pts[0] as Vector2) + (pts[1] as Vector2)) * 0.5
		elif touches.is_empty():
			pinching = false
	elif event is InputEventScreenDrag:
		if not touches.has(event.index):
			return
		touches[event.index] = event.position
		if pinching and touches.size() >= 2:
			var pts: Array = touches.values()
			var a: Vector2 = pts[0]
			var b: Vector2 = pts[1]
			var d := a.distance_to(b)
			var mid := (a + b) * 0.5
			if pinch_dist > 1.0 and d > 1.0:
				rig.zoom_by(pinch_dist / d)
			rig.pan_pixels(mid - pinch_mid, get_viewport_rect().size.y)
			pinch_dist = d
			pinch_mid = mid


func _input(event: InputEvent) -> void:
	# any press while the lorry is still pulling in just parks it
	if board.driving and ((event is InputEventMouseButton and event.pressed) or (event is InputEventKey and event.pressed)
			or (event is InputEventScreenTouch and event.pressed)):
		board.finish_drive()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventScreenTouch or event is InputEventScreenDrag:
		_touch(event)
		return
	if pinching and (event is InputEventMouseButton or event is InputEventMouseMotion):
		return
	var left_up: bool = event is InputEventMouseButton and not event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	# a press on a loaded piece becomes a drag once it moves
	if press_piece >= 0 and event is InputEventMouseMotion and event.position.distance_to(press_pos) > 12.0:
		var k := press_piece
		press_piece = -1
		select_piece(k)
		if selected == k:
			dragging = true
			drag_from_board = true
	if press_piece >= 0 and left_up:
		if hinted.has(press_piece):
			_locked(press_piece)
			focus_piece = -1
		else:
			focus_piece = press_piece
			_refresh_tools()
		press_piece = -1
		return
	# finish drags (from a hold card or the board) wherever they are released
	if dragging and left_up:
		var at: Vector2 = event.position + _drag_lift()
		var c: Vector2i = board.pick(rig.cam, at, _full_place())
		var moved: bool = event.position.distance_to(press_pos) > 12.0
		dragging = false
		if not moved and press_toggle and selected >= 0:
			press_toggle = false
			select_piece(selected)  # toggles off
			get_viewport().set_input_as_handled()
			return
		press_toggle = false
		if moved and selected >= 0 and mode == "edit":
			if c.x < 0 or not try_place(c):
				# dropped off the trailer or somewhere it can't go: nothing changes
				selected = -1
				_show_edit_board()
				_refresh_hold()
			get_viewport().set_input_as_handled()
	elif dragging and event is InputEventMouseMotion:
		_on_motion(event.position + _drag_lift())
		# handled here, lifted: the plain hover in _unhandled_input would undo it
		get_viewport().set_input_as_handled()


## Touch drags hold the piece above the finger, far enough that the whole
## piece (not just its middle) sits clear of the fingertip, so you can see
## where it is going. Mouse drags keep it under the pointer.
func _drag_lift() -> Vector2:
	if not (touch_mode or finger_down) or selected < 0:
		return Vector2.ZERO
	var cam: Camera3D = rig.cam
	var shape: Array = L.shapes[mov[selected]][posmod(hand_rot[selected], 4)]
	var a := _anchor_offset(selected, hand_rot[selected])
	var mid := Vector3(L.w * 0.5, 0.0, L.h * 0.5)
	var base := cam.unproject_position(mid)
	var below := 0.0
	for v in shape:
		# the lowest corner of every cell, measured from the anchor cell's centre
		for corner in [Vector2(-0.5, -0.5), Vector2(0.5, -0.5), Vector2(-0.5, 0.5), Vector2(0.5, 0.5)]:
			var o: Vector2 = Vector2(v - a) + corner
			var sp := cam.unproject_position(mid + Vector3(o.x, 0.0, o.y))
			below = maxf(below, sp.y - base.y)
	var lift := minf(below + DRAG_CLEAR, get_viewport_rect().size.y * 0.4)
	return Vector2(0, -maxf(lift, 96.0))


func _on_motion(pos: Vector2) -> void:
	if mode != "edit":
		return
	var c: Vector2i = board.pick(rig.cam, pos, _full_place())
	if c != hover:
		hover = c
		_update_ghost()


func _on_button(e: InputEventMouseButton) -> void:
	if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
		rig.zoom_by(0.92)
		return
	if e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
		rig.zoom_by(1.08)
		return
	if mode != "edit":
		return
	var c: Vector2i = board.pick(rig.cam, e.position, _full_place())
	if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
		if selected >= 0:
			rotate_held(1)
		else:
			return_to_hold(piece_at_cell(c))
		return
	if e.button_index != MOUSE_BUTTON_LEFT:
		return
	if e.pressed:
		press_pos = e.position
		press_cell = c
		# cargo waiting on the dock: pick it up (and drag it in) straight from there.
		# The dock gets first claim: it is nearer the camera than the trailer floor
		# that a press on it can also line up with.
		var di: int = board.pick_dock(rig.cam, e.position)
		if di >= 0 and mov.find(di) >= 0:
			_on_card_down(mov.find(di))
			press_pos = e.position
			return
		if selected >= 0:
			if c.x >= 0:
				try_place(c)
			return
		# a loaded piece: a tap shows its Rotate / Put back bar, a drag moves it
		press_piece = piece_at_cell(c)
		if press_piece < 0 and focus_piece >= 0:
			focus_piece = -1
			_refresh_tools()


func _on_key(e: InputEventKey) -> void:
	var k := e.keycode
	if mode == "edit":
		match k:
			KEY_R, KEY_E:
				if selected >= 0:
					rotate_held(-1 if e.shift_pressed else 1)
				else:
					rotate_placed(focus_piece)
			KEY_Q:
				rotate_held(-1)
			KEY_Z:
				undo()
			KEY_SPACE:
				if selected >= 0 and kb_cursor.x >= 0:
					try_place(kb_cursor)
				else:
					start_inspection()
			KEY_ENTER, KEY_KP_ENTER:
				if selected >= 0:
					try_place(kb_cursor if kb_cursor.x >= 0 else hover)
				else:
					start_inspection()
			KEY_DELETE, KEY_BACKSPACE:
				if selected >= 0:
					return_to_hold(selected)
				elif focus_piece >= 0:
					return_to_hold(focus_piece)
				elif hover.x >= 0:
					return_to_hold(piece_at_cell(hover))
			KEY_TAB:
				var n := place.size()
				if n > 0:
					select_piece(posmod(selected + (1 if not e.shift_pressed else -1), n))
			KEY_ESCAPE:
				if selected >= 0:
					selected = -1
					_after_change()
				else:
					_leave()
			KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_W, KEY_A, KEY_S, KEY_D:
				_move_cursor(k)
			KEY_EQUAL, KEY_PLUS, KEY_KP_ADD:
				rig.zoom_by(0.85)
			KEY_MINUS, KEY_KP_SUBTRACT:
				rig.zoom_by(1.0 / 0.85)
			KEY_T:
				_toggle_view()
			KEY_V:
				rig.rotate_view(1); _sync_walls()
			KEY_H:
				_show_hint()
			_:
				if k >= KEY_1 and k <= KEY_9:
					var idx := k - KEY_1
					if idx < place.size():
						select_piece(idx)
	else:
		match k:
			KEY_SPACE, KEY_P:
				toggle_play()
			KEY_RIGHT, KEY_PERIOD:
				step_forward()
			KEY_LEFT, KEY_COMMA:
				step_back()
			KEY_HOME:
				seek(0)
			KEY_S:
				cycle_speed()
			KEY_ESCAPE, KEY_E:
				_enter_edit()
			KEY_EQUAL, KEY_PLUS, KEY_KP_ADD:
				rig.zoom_by(0.85)
			KEY_MINUS, KEY_KP_SUBTRACT:
				rig.zoom_by(1.0 / 0.85)
			KEY_T:
				_toggle_view()
			KEY_V:
				rig.rotate_view(1); _sync_walls()


func _move_cursor(k: int) -> void:
	if kb_cursor.x < 0:
		kb_cursor = Vector2i(L.inspectors[0].at)
	var d := Vector2i.ZERO
	match k:
		KEY_UP, KEY_W: d = Vector2i(0, -1)
		KEY_DOWN, KEY_S: d = Vector2i(0, 1)
		KEY_LEFT, KEY_A: d = Vector2i(-1, 0)
		KEY_RIGHT, KEY_D: d = Vector2i(1, 0)
	# grid axes, turned with the camera so "up" stays roughly away from the viewer
	for _i in range(rig.yaw_index):
		d = Vector2i(-d.y, d.x)
	kb_cursor = Vector2i(clampi(kb_cursor.x + d.x, 0, L.w - 1), clampi(kb_cursor.y + d.y, 0, L.h - 1))
	hover = Vector2i(-1, -1)
	board.show_hover(kb_cursor)
	_update_ghost()
	if selected < 0:
		board.show_hover(kb_cursor)
