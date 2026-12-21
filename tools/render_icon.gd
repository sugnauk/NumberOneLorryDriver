extends SceneTree
## Renders the lorry cab on a transparent background for the app icon and
## the loading screen. Needs a display (xvfb-run) and the opengl3 driver:
##   xvfb-run -a godot --path . --rendering-driver opengl3 --resolution 1024x1024 \
##     --script res://tools/render_icon.gd -- OUT.png [yaw_deg] [pitch_deg] [road]
## With "road" the cab sits on a road that runs towards the viewer, seen
## through a perspective camera, so the lorry drives out of the picture.

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://cab.png"
	var yaw := deg_to_rad(float(args[1])) if args.size() > 1 else deg_to_rad(-38.0)
	var pitch := deg_to_rad(float(args[2])) if args.size() > 2 else deg_to_rad(-22.0)
	root.transparent_bg = true
	var world := Node3D.new()
	root.add_child(world)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#d8c8b4")
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	world.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -150, 0)
	sun.light_color = Color("#ffe2bc")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	world.add_child(sun)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-20, 40, 0)
	rim.light_color = Color("#9fb4ff")
	rim.light_energy = 0.5
	world.add_child(rim)
	var cab: Node3D = load("res://assets/models/lorry_cab.glb").instantiate()
	world.add_child(cab)
	# centre the model from its mesh bounds
	var box := AABB()
	var first := true
	for mi in cab.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var b := m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	var c := box.get_center()
	var cam := Camera3D.new()
	var dir := Basis.from_euler(Vector3(pitch, yaw, 0)) * Vector3(0, 0, 1)
	world.add_child(cam)
	if args.size() > 3 and args[3] == "road":
		_build_road(world, box.position.y)
		cam.fov = 34.0
		var dist := box.size.length() * 2.05
		cam.look_at_from_position(c + dir * dist, c + Vector3(-0.2, 0.55, -0.35), Vector3.UP)
	else:
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = box.size.length() * 0.86
		cam.look_at_from_position(c + dir * 20.0, c, Vector3.UP)
	for i in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out)
	print("icon render saved ", out)
	quit()


## The cab faces -x: a road along x with kerbs; the rest stays transparent
## so the icon's own background shows through as the verge.
func _build_road(world: Node3D, gy: float) -> void:
	var parts := [
		[Vector3(400, 0.02, 4.2), Vector3(0, gy - 0.012, 0), Color("#2b2826")],      # tarmac
		[Vector3(400, 0.12, 0.22), Vector3(0, gy + 0.02, 2.2), Color("#b7ada0")],    # kerbs
		[Vector3(400, 0.12, 0.22), Vector3(0, gy + 0.02, -2.2), Color("#b7ada0")],
		[Vector3(400, 0.01, 0.1), Vector3(0, gy, 1.85), Color("#ece4d0")],           # edge lines
		[Vector3(400, 0.01, 0.1), Vector3(0, gy, -1.85), Color("#ece4d0")],
	]
	for k in range(-60, 30):
		parts.append([Vector3(1.6, 0.01, 0.12), Vector3(k * 3.6, gy - 0.004, 0), Color("#ece4d0")])
	for p in parts:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = p[0]
		mi.mesh = bm
		var m := StandardMaterial3D.new()
		m.albedo_color = p[2]
		m.roughness = 0.9
		mi.material_override = m
		mi.position = p[1]
		world.add_child(mi)
