extends SceneTree
## Renders a straight-down picture of every cargo model onto its canonical footprint,
## for the hold cards. Run with a display:
##   xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/render_cargo_icons.gd [-- ids...]

const Cargo = preload("res://src/game/cargo.gd")
const PX := 96  # pixels per grid cell
const OUT := "res://assets/ui/cargo/"

var jobs := []
var vp: SubViewport
var frame := 0
var current := ""

func _init() -> void:
	var only := OS.get_cmdline_user_args()
	for id in Cargo.OBJECTS:
		if only.is_empty() or id in only:
			jobs.append([id, Cargo.FOOTPRINTS[Cargo.OBJECTS[id][2]]])
	for id in Cargo.BOXES:
		if only.is_empty() or id in only:
			jobs.append([id, [Vector2i(0, 0)]])
	vp = SubViewport.new()
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))

func _setup(job: Array) -> void:
	for c in vp.get_children():
		c.free()
	var cells: Array = job[1]
	var w := 1
	var h := 1
	for c in cells:
		w = maxi(w, c.x + 1)
		h = maxi(h, c.y + 1)
	vp.size = Vector2i(w * PX, h * PX)
	var m: Node3D = load(Cargo.MODELS + job[0] + ".glb").instantiate()
	vp.add_child(m)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = h
	cam.near = 0.1
	cam.far = 30.0
	vp.add_child(cam)
	var c := Vector3(w * 0.5 - 0.5, 0, h * 0.5 - 0.5)
	cam.look_at_from_position(c + Vector3(0, 10, 0), c, Vector3(0, 0, -1))
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-1.1, 0.6, 0)
	sun.light_energy = 1.1
	vp.add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_CLEAR_COLOR
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.75, 0.8)
	env.environment.ambient_light_energy = 0.9
	vp.add_child(env)
	current = job[0]

func _process(_d: float) -> bool:
	if current == "":
		if jobs.is_empty():
			quit()
			return true
		_setup(jobs.pop_front())
		frame = 0
		return false
	frame += 1
	if frame == 4:
		vp.get_texture().get_image().save_png(OUT + current + ".png")
		print("icon ", current)
		current = ""
	return false
