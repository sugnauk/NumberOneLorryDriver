extends Node2D
const Rules = preload("res://scripts/rules.gd")
const ORIGIN = Vector2(475, 181)
const DX = 57.0
const DY = 29.0
const BG = Color("#101921")
const PANEL = Color("#1c2b35")
const INK = Color("#e5eee9")
const MUTED = Color("#9aadb4")
const AMBER = Color("#efbd6b")
const CYAN = Color("#6cd5ce")
const RED = Color("#e67a73")
const COLORS = {"L":Color("#668eca"),"R":Color("#d8a558"),"U":Color("#b78bd4"),"P":Color("#63b6a4")}
const LABELS = {"L":"LEFT","R":"RIGHT","U":"REVERSE","P":"PHASE"}
var levels = []
var level = {}
var index = 0
var unlocked = 0
var placements = []
var history = []
var selected = 0
var cargo_rotation = 0
var result = {}
var beat = 0
var playing = false
var elapsed = 0.0
var message = ""
var font: Font
var buttons = {}
var hover_cell = -1

func _ready():
	font = ThemeDB.fallback_font
	var parsed = Rules.load_levels()
	if parsed.is_empty():
		push_error("Missing level data")
		return
	levels = parsed
	var save = ConfigFile.new()
	if save.load("user://progress.cfg") == OK:
		unlocked = clampi(int(save.get_value("game","unlocked",0)),0,levels.size()-1)
	_load_level(unlocked)

func _load_level(n: int):
	index = clampi(n,0,levels.size()-1)
	level = levels[index]
	placements = []
	for piece in level.pieces:
		placements.append({"at":-1,"rot":0})
	history.clear()
	selected = 0
	cargo_rotation = 0
	result = {}
	beat = 0
	playing = false
	message = "Select a crate, then click a marked socket."
	queue_redraw()

func _process(delta):
	if level.is_empty():
		return
	var next_hover = _cell_at(get_local_mouse_position())
	if next_hover != hover_cell:
		hover_cell = next_hover
		queue_redraw()
	if playing:
		elapsed += delta
		if elapsed >= 0.45:
			elapsed = 0
			_step()

func _iso(cell: int) -> Vector2:
	var x = cell % 6
	var y = int(cell / 6)
	return ORIGIN + Vector2((x-y)*DX,(x+y)*DY)

func _cell_at(p: Vector2) -> int:
	var q = p-ORIGIN
	var x = roundi((q.x/DX+q.y/DY)*0.5)
	var y = roundi((q.y/DY-q.x/DX)*0.5)
	if x < 0 or x >= 6 or y < 0 or y >= 6:
		return -1
	return y*6+x

func _poly(points: Array, color: Color):
	draw_colored_polygon(PackedVector2Array(points),color)

func _diamond(p: Vector2, col: Color, edge: Color, scale_factor: float = 1.0):
	var a = [p+Vector2(0,-DY*scale_factor),p+Vector2(DX*scale_factor,0),p+Vector2(0,DY*scale_factor),p+Vector2(-DX*scale_factor,0)]
	_poly(a,col)
	a.append(a[0])
	draw_polyline(PackedVector2Array(a),edge,1.5,true)

func _block(p: Vector2, col: Color, height: float, scale_factor: float = 0.81):
	var a = p+Vector2(0,-height)
	var e = Vector2(DX*scale_factor,0)
	var s = Vector2(0,DY*scale_factor)
	_poly([a-e,a+s,p+s,p-e],col.darkened(0.28))
	_poly([a+s,a+e,p+e,p+s],col.darkened(0.42))
	_diamond(a,col,col.lightened(0.25),scale_factor)

func _text(p: Vector2, value: String, size: int = 18, color: Color = INK):
	draw_string(font,p,value,HORIZONTAL_ALIGNMENT_LEFT,-1,size,color)

func _center(p: Vector2, value: String, size: int = 16, color: Color = INK):
	var w = font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
	_text(p-Vector2(w/2,0),value,size,color)

func _panel(r: Rect2, color: Color):
	draw_rect(r,color)
	draw_rect(r,Color("#344751"),false,1)

func _button(id: String, rect: Rect2, label: String, enabled: bool = true, primary: bool = false):
	buttons[id] = {"rect":rect,"enabled":enabled}
	var fill = Color("#315d5e") if primary else Color("#273943")
	if not enabled:
		fill = Color("#17242d")
	elif rect.has_point(get_local_mouse_position()):
		fill = fill.lightened(0.12)
	_panel(rect,fill)
	_center(rect.position+Vector2(rect.size.x/2,rect.size.y/2+6),label,16,INK if enabled else Color("#5d727a"))

func _draw():
	if level.is_empty():
		return
	buttons.clear()
	draw_rect(Rect2(0,0,1280,800),BG)
	draw_rect(Rect2(0,0,1280,100),Color("#17262f"))
	_text(Vector2(32,39),"NUMBER ONE  /  LORRY DRIVER",27)
	_text(Vector2(34,69),"CLOCKWORK CARGO   •   PUZZLE LAB",15,MUTED)
	_text(Vector2(866,39),"LEVEL %02d / %02d" % [index+1,levels.size()],22,CYAN)
	_text(Vector2(866,68),str(level.title),19)
	_panel(Rect2(854,120,398,535),PANEL)
	_text(Vector2(877,151),"COMMAND CARGO",18,AMBER)
	_text(Vector2(877,175),"Select a crate. Click a socket to place it.",15,MUTED)
	var state = {"at":int(level.start),"dir":int(level.dir),"hits":[],"command":"READY","event":""}
	if not result.is_empty():
		state = result.trace[beat]
	var occupied = {}
	for j in range(placements.size()):
		var placement = placements[j]
		if int(placement.at) >= 0:
			for cell in Rules.footprint(level.pieces[j],int(placement.at),int(placement.rot)):
				occupied[cell] = j
	for z in range(11):
		for x in range(6):
			var y = z-x
			if y < 0 or y >= 6:
				continue
			var cell = y*6+x
			var p = _iso(cell)
			var base = Color("#354750") if (x+y)%2 == 0 else Color("#2e3d47")
			_block(p+Vector2(0,8),base,8,0.97)
			if level.sockets.has(cell):
				_diamond(p,Color("#4a6269"),Color("#a8c1c5"),0.86)
				draw_circle(p,4,MUTED)
			if cell == int(level.exit):
				_diamond(p,Color("#267968"),CYAN,0.86)
				_center(p+Vector2(0,5),"EXIT",15)
			if level.seals.has(cell):
				_diamond(p,Color("#26625e") if state.hits.has(cell) else Color("#30526b"),CYAN,0.82)
				_center(p+Vector2(0,5),"SEAL",13,CYAN)
			if level.hazards.has(cell):
				_block(p,Color("#843e49"),13,0.58)
				_center(p+Vector2(0,-8),"!",21,RED)
			if occupied.has(cell):
				var j = int(occupied[cell])
				var col = COLORS[str(level.pieces[j].kind)]
				_block(p,col,22)
				if cell == int(placements[j].at):
					_center(p+Vector2(0,-18),LABELS[str(level.pieces[j].kind)],13,Color("#152029"))
				else:
					_center(p+Vector2(0,-18),"—",15,Color("#152029"))
				if j == selected and result.is_empty():
					_diamond(p+Vector2(0,-23),Color(1,1,1,0),AMBER,0.86)
			if not result.is_empty():
				for t in range(beat):
					if int(result.trace[t].at) == cell:
						draw_circle(p+Vector2(0,10),3,CYAN)
						break
			if cell == int(state.at):
				var h = 35 if occupied.has(cell) else 14
				var rp = p+Vector2(0,-h)
				_block(rp,Color("#e4dfc4"),21,0.34)
				var dir = Rules.DIRS[int(state.dir)]
				var v = Vector2((dir.x-dir.y)*DX,(dir.x+dir.y)*DY).normalized()
				draw_line(rp-Vector2(0,21),rp-Vector2(0,21)+v*20,Color("#13212a"),4,true)
				draw_circle(rp-Vector2(0,21)+v*20,4,Color("#13212a"))
	if hover_cell >= 0 and result.is_empty():
		var ok = Rules.legal(level,placements,selected,hover_cell,cargo_rotation)
		for cell in Rules.footprint(level.pieces[selected],hover_cell,cargo_rotation):
			if cell >= 0:
				var p = _iso(cell)
				_diamond(p,Color(0.4,0.8,0.8,0.12) if ok else Color(0.9,0.3,0.3,0.12),CYAN if ok else RED,0.97)
	_text(Vector2(34,130),"INSPECTION DECK  /  6 × 6",17,MUTED)
	_text(Vector2(36,565),"MOVEMENT LOOP",16,AMBER)
	for j in range(level.program.size()):
		var r = Rect2(36+j*94,579,86,39)
		var active = not result.is_empty() and beat>0 and (beat-1)%level.program.size()==j
		_panel(r,Color("#315d5e") if active else PANEL)
		_center(r.position+Vector2(43,25),{"F":"FORWARD","L":"LEFT","R":"RIGHT"}[str(level.program[j])],13)
	_text(Vector2(527,603),"BEAT %02d / %02d" % [beat,int(level.beats)],19,CYAN)
	_text(Vector2(36,644),"Finish at EXIT on the final beat. Activate every seal. Avoid unstable crystals.",17,MUTED)
	for j in range(level.pieces.size()):
		var piece = level.pieces[j]
		var r = Rect2(877,192+j*66,350,58)
		buttons["crate"+str(j)] = {"rect":r,"enabled":result.is_empty()}
		_panel(r,Color("#3c4d51") if selected==j else Color("#243640"))
		draw_rect(Rect2(r.position+Vector2(9,10),Vector2(35,38)),COLORS[str(piece.kind)])
		_center(r.position+Vector2(27,34),str(piece.kind),18,Color("#13212a"))
		_text(r.position+Vector2(58,23),LABELS[str(piece.kind)]+"  /  "+str(int(piece.size))+" TILE"+("S" if int(piece.size)>1 else ""),17)
		_text(r.position+Vector2(58,43),"PLACED" if int(placements[j].at)>=0 else "UNPLACED",13,CYAN if int(placements[j].at)>=0 else MUTED)
	_button("rotate",Rect2(877,397,168,40),"Rotate [R]",result.is_empty())
	_button("remove",Rect2(1057,397,170,40),"Remove [Del]",result.is_empty())
	_text(Vector2(878,463),"ORIENTATION: "+["EAST","SOUTH","WEST","NORTH"][cargo_rotation],15,MUTED)
	_text(Vector2(878,492),"FIELD NOTES",16,AMBER)
	_wrap(str(level.hint),Vector2(878,516),342,15,MUTED)
	_text(Vector2(878,611),"STATE  /  "+str(state.command),16,CYAN)
	_wrap(str(state.event),Vector2(878,634),342,13,MUTED)
	_panel(Rect2(28,669,1224,106),Color("#17262f"))
	_wrap(message,Vector2(46,695),1175,16,INK)
	_button("previous",Rect2(46,717,103,40),"Previous",index>0)
	_button("reset",Rect2(159,717,105,40),"Reset",true)
	_button("undo",Rect2(274,717,98,40),"Undo",not history.is_empty() and result.is_empty())
	_button("run",Rect2(382,717,200,40),"Begin inspection",result.is_empty(),true)
	_button("back",Rect2(592,717,95,40),"Step -",not result.is_empty() and beat>0)
	_button("step",Rect2(697,717,95,40),"Step +",not result.is_empty() and beat<result.trace.size()-1)
	_button("pause",Rect2(802,717,108,40),"Pause" if playing else "Play",not result.is_empty() and beat<result.trace.size()-1)
	_button("edit",Rect2(920,717,108,40),"Edit",not result.is_empty())
	_button("next",Rect2(1038,717,190,40),"Next puzzle",index<unlocked,true)

func _wrap(value: String, p: Vector2, width: float, size: int, color: Color):
	var line = ""
	for word in value.split(" "):
		var candidate = word if line=="" else line+" "+word
		if font.get_string_size(candidate,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x>width and line!="":
			_text(p,line,size,color)
			p.y += size+5
			line = word
		else:
			line = candidate
	if line!="":
		_text(p,line,size,color)

func _snapshot():
	history.append(placements.duplicate(true))

func _place(cell: int):
	if not result.is_empty() or cell<0:
		return
	if Rules.legal(level,placements,selected,cell,cargo_rotation):
		_snapshot()
		placements[selected] = {"at":cell,"rot":cargo_rotation}
		message = "Cargo placed. Arrange the remaining crates or begin inspection."
		for j in range(placements.size()):
			if int(placements[j].at)<0:
				selected=j
				cargo_rotation=0
				break
	else:
		message = "That footprint does not fit. Use an unoccupied marked socket."
	queue_redraw()

func _remove():
	if result.is_empty() and int(placements[selected].at)>=0:
		_snapshot()
		placements[selected]={"at":-1,"rot":0}
		message="Crate returned to inventory."

func _start():
	for placement in placements:
		if int(placement.at)<0:
			message="Place every command crate before beginning."
			queue_redraw()
			return
	result = Rules.evaluate(level,placements)
	beat=0
	elapsed=0
	playing=true
	message="Inspection running. Pause or step through the movement program."

func _step():
	if result.is_empty():
		return
	beat = mini(beat+1,result.trace.size()-1)
	if beat==result.trace.size()-1:
		playing=false
		if result.win:
			message="DELIVERY COMPLETE. All seals activated, exit reached."
			unlocked=maxi(unlocked,mini(index+1,levels.size()-1))
			var save=ConfigFile.new()
			save.set_value("game","unlocked",unlocked)
			save.save("user://progress.cfg")
			if index==levels.size()-1:
				message="ALL DELIVERIES COMPLETE. You are Number One Lorry Driver."
		else:
			message=str(result.reason)+" Edit your layout and try again."
	queue_redraw()

func _action(id: String):
	if id.begins_with("crate"):
		selected=int(id.substr(5))
		cargo_rotation=int(placements[selected].rot)
	else:
		match id:
			"rotate": cargo_rotation=posmod(cargo_rotation+1,4) if int(level.pieces[selected].size)==2 else 0
			"remove": _remove()
			"previous": _load_level(index-1)
			"next": _load_level(index+1)
			"reset": _load_level(index)
			"undo":
				if not history.is_empty() and result.is_empty():
					placements=history.pop_back()
					cargo_rotation=int(placements[selected].rot)
			"run": _start()
			"back":
				playing=false
				beat=maxi(0,beat-1)
				message="Reviewing inspection."
			"step":
				playing=false
				_step()
			"pause":
				playing=not playing
				elapsed=0
			"edit":
				playing=false
				result={}
				beat=0
				message="Edit the cargo and try again."
	queue_redraw()

func _unhandled_input(event):
	if level.is_empty():
		return
	if event is InputEventMouseButton and event.pressed:
		var p=get_local_mouse_position()
		if event.button_index==MOUSE_BUTTON_LEFT:
			for id in buttons:
				if buttons[id].rect.has_point(p):
					if buttons[id].enabled:
						_action(id)
					return
			_place(_cell_at(p))
		elif event.button_index==MOUSE_BUTTON_RIGHT and result.is_empty():
			var cell=_cell_at(p)
			for j in range(placements.size()):
				if Rules.footprint(level.pieces[j],int(placements[j].at),int(placements[j].rot)).has(cell) and cell>=0:
					selected=j
					_remove()
					queue_redraw()
					return
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_R and result.is_empty():
			_action("rotate")
		elif event.keycode==KEY_DELETE and result.is_empty():
			_action("remove")
		elif event.keycode==KEY_Z and result.is_empty():
			_action("undo")
		elif event.keycode==KEY_SPACE:
			if result.is_empty():
				_action("run")
			elif beat<result.trace.size()-1:
				_action("pause")
		elif event.keycode==KEY_ESCAPE and not result.is_empty():
			_action("edit")
