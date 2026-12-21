extends Node3D
## Isometric diorama renderer for one level. Purely presentational: it reads
## Level data and Simulator snapshots and never changes game state.
## Cell (x, y) is centred at world (x, 0, y). Floor top is y = 0.

const Level = preload("res://src/sim/level.gd")
const Style = preload("res://src/game/style.gd")
const Rain = preload("res://src/game/rain.gd")
const Cargo = preload("res://src/game/cargo.gd")

const LAYER_H := 0.85
const M := "res://assets/models/"

var L
var static_root: Node3D
var depot_root: Node3D        # the yard: ground, buildings, props (never moves)
var lorry_root: Node3D        # the lorry and everything on it (drives in)
var driving := false
var leaving := false
var _drive_tween: Tween
var _smoke: CPUParticles3D
var cargo_root: Node3D
var insp_root: Node3D
var fx_root: Node3D
var trail_root: Node3D
var ghost_root: Node3D
var hover_mesh: MeshInstance3D
var focus_root: Node3D
var piece_nodes: Array = []      # per piece: Node3D
var objects: Array = []          # per piece: Cargo.assign() entry ({} = special look)
var insp_nodes: Array = []       # per inspector: Node3D
var seal_nodes := {}             # Vector2i -> Node3D
var gate_nodes := {}             # Vector2i -> Node3D (bars)
var plate_nodes := {}
var spin_nodes := {}
var belt_nodes := []
var wall_nodes := []             # [{node, side}] side: 0 E,1 S,2 W,3 N of interior
var models := {}
var _mat_cache := {}
var selected_piece := -1
var night := false
var reduce_motion := false
var _time := 0.0
# the dock: unplaced cargo waits on pallets beside the trailer and arcs in when loaded
const DOCK_Y := -1.24
var dock_enabled := false
## Cargo waiting on the dock is shown at this size, so the lorry can have
## more of the screen; it is full size once it goes into the trailer.
const DOCK_S := 0.7
const LANE_PAD := 0.3            # road either side of the lorry: it fills its lane
var dock_slots := {}             # piece index -> Transform3D on its pallet
var dock_rects := {}             # piece index -> Rect2 (x, z) around its pallet
var dock_cells := {}             # piece index -> [Vector2] cell centres of its pallet
var dock_end := 0.0              # far edge (z) of the dock rows
var dock_wide := 0.0
var dock_x0 := 0.0                # left edge (x of the first pallet's centre) of the dock rows
var bay_rect := Rect2()           # painted cargo bay on the near apron (x, z)
var held_piece := -1             # picked up off the trailer: hidden while held
var lifted_piece := -1           # picked up off the dock: raised on its pallet
var lifted_rot := 0              # ...and turned the way it will go in
var dock_rot := {}                # piece -> quarter turns it rests at on its pallet
var dock_pallets := {}            # piece -> its pallet node
var dock_cells0 := {}             # piece -> pallet cells before any turn
var _docked := {}                # piece index -> bool, on the dock as last shown
var _targets := {}               # piece index -> Transform3D it should rest at
var _anims := {}                 # piece index -> {from, t}
var _editing := false


func _cargo_model(name: String) -> Node3D:
	return _model("cargo/" + name)


func _model(name: String) -> Node3D:
	if not models.has(name):
		var path := M + name + ".glb"
		models[name] = load(path) if ResourceLoader.exists(path) else null
	var scene: PackedScene = models[name]
	if scene == null:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.8, 0.8, 0.8)
		mi.mesh = bm
		var n := Node3D.new()
		n.add_child(mi)
		return n
	return scene.instantiate()


func _mat(color: Color, alpha := 1.0, emit := 0.0, unshaded := false) -> StandardMaterial3D:
	var key := "%s|%.2f|%.2f|%s" % [color.to_html(), alpha, emit, unshaded]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(color, alpha)
	m.roughness = 0.6
	if alpha < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if emit > 0.0:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = emit
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat_cache[key] = m
	return m


static func _meshes(n: Node) -> Array:
	var out := []
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		out.append_array(_meshes(c))
	return out


## Recolour the "panel" material slot of a model.
func _tint(n: Node, color: Color, slot := "panel") -> void:
	for mi in _meshes(n):
		var mesh: Mesh = mi.mesh
		if mesh == null:
			continue
		for s in range(mesh.get_surface_count()):
			var m := mesh.surface_get_material(s)
			if m and m.resource_name.begins_with(slot):
				var nm: StandardMaterial3D = (m as StandardMaterial3D).duplicate() if m is StandardMaterial3D else StandardMaterial3D.new()
				nm.albedo_color = color
				mi.set_surface_override_material(s, nm)


func _override_all(n: Node, mat: Material) -> void:
	# Per-surface overrides (not material_override): mixing the two on the
	# Compatibility renderer logs "material is null" errors.
	for mi in _meshes(n):
		var mesh: Mesh = mi.mesh
		if mesh == null:
			continue
		if mat == null:
			if mi.has_meta("saved_mats"):
				var saved: Array = mi.get_meta("saved_mats")
				for s in range(mesh.get_surface_count()):
					mi.set_surface_override_material(s, saved[s])
				mi.material_override = mi.get_meta("saved_override")
				mi.remove_meta("saved_mats")
			continue
		if not mi.has_meta("saved_mats"):
			var saved := []
			for s in range(mesh.get_surface_count()):
				saved.append(mi.get_surface_override_material(s))
			mi.set_meta("saved_mats", saved)
			mi.set_meta("saved_override", mi.material_override)
		mi.material_override = null
		for s in range(mesh.get_surface_count()):
			mi.set_surface_override_material(s, mat)


func _shadows(n: Node, on: bool) -> void:
	for mi in _meshes(n):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func cell_pos(c: Vector2i, layer := 0, floor_h := 0) -> Vector3:
	return Vector3(c.x, (layer if layer > floor_h else floor_h) * LAYER_H, c.y)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

func build(level) -> void:
	L = level
	# a fresh pick of objects every time the lorry is loaded (fixed for the title diorama)
	objects = Cargo.assign(L, randi() if dock_enabled else -1)
	special_names.clear()
	_variety = randi() % 3 if dock_enabled else 0
	for c in get_children():
		c.queue_free()
	piece_nodes.clear()
	dock_slots.clear()
	dock_rects.clear()
	dock_pallets.clear()
	dock_cells.clear()
	_docked.clear()
	_targets.clear()
	_anims.clear()
	held_piece = -1
	lifted_piece = -1
	dock_end = 0.0
	insp_nodes.clear()
	seal_nodes.clear()
	gate_nodes.clear()
	plate_nodes.clear()
	spin_nodes.clear()
	belt_nodes.clear()
	wall_nodes.clear()
	driving = false
	leaving = false
	if _drive_tween:
		_drive_tween.kill()
	depot_root = Node3D.new()
	lorry_root = Node3D.new()
	lorry_root.name = "lorry"
	static_root = Node3D.new()
	cargo_root = Node3D.new()
	insp_root = Node3D.new()
	fx_root = Node3D.new()
	trail_root = Node3D.new()
	ghost_root = Node3D.new()
	add_child(depot_root)
	add_child(lorry_root)
	add_child(fx_root)
	for n in [static_root, trail_root, cargo_root, insp_root, ghost_root]:
		lorry_root.add_child(n)
	_build_trailer()
	_build_tiles()
	var trailer_static := static_root
	static_root = depot_root
	if dock_enabled:
		_build_dock()
	_build_depot()
	# the yard never moves: bake it into a few big meshes (the pallets turn, so they stay)
	MeshMerge.merge(depot_root, dock_pallets.values())
	static_root = trailer_static
	_build_pieces()
	_build_inspectors()
	hover_mesh = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(0.96, 0.96)
	hover_mesh.mesh = pm
	hover_mesh.material_override = _mat(Style.AMBER, 0.35, 0.6, true)
	hover_mesh.visible = false
	lorry_root.add_child(hover_mesh)
	focus_root = Node3D.new()
	lorry_root.add_child(focus_root)


## Middle of the trailer's load space (doors excluded, so an exit on one
## side does not pull the trailer off-centre).
func center() -> Vector3:
	var b := inner_box()
	return Vector3((b.position.x + b.end.x - 1) * 0.5, 0, (b.position.y + b.end.y - 1) * 0.5)


## Centre and size the camera should frame: the trailer, plus the dock when shown.
func view_center() -> Vector3:
	var c := center()
	if dock_end > 0.0:
		var b := inner_box()
		c.z = (b.position.y - 0.5 + dock_end) * 0.5
	return c


## The trailer's outer wall faces across the road (the level map's border
## rows are walls, not floor), and the front of the cab.
func trailer_z0() -> float:
	return inner_box().position.y - 0.58


func trailer_z1() -> float:
	return inner_box().end.y - 1 + 0.58


func cab_x0() -> float:
	return inner_box().position.x - 4.2


## First dock row (cell centres), just over the near kerb.
func _dock_z0() -> float:
	return trailer_z1() + LANE_PAD + 0.3 + 0.2 + 0.5 * DOCK_S


## What the camera should keep in shot: the cab, the trailer and the cargo dock.
func fit_box() -> AABB:
	var x0 := minf(cab_x0(), dock_x0 - 0.7)
	var x1 := maxf(float(L.w), dock_wide) - 0.2
	var z0 := trailer_z0() - 0.1
	var z1 := (dock_end + 0.1) if dock_end > 0.0 else trailer_z1() + 0.1
	return AABB(Vector3(x0, -1.36, z0), Vector3(x1 - x0, 2.9, z1 - z0))


## Just the lorry, cab and trailer: what the inspection camera closes in on.
func truck_box() -> AABB:
	var x0 := cab_x0()
	var x1 := float(L.w) - 0.2
	var z0 := trailer_z0() - 0.1
	var z1 := trailer_z1() + 0.1
	return AABB(Vector3(x0, -1.36, z0), Vector3(x1 - x0, 1.8, z1 - z0))


func view_size() -> Vector2i:
	if dock_end <= 0.0:
		return Vector2i(L.w, L.h)
	var b := inner_box()
	return Vector2i(ceili(maxf(L.w, dock_wide)), ceili(dock_end - (b.position.y - 0.5)))


func interior(c: Vector2i) -> bool:
	return L.tile(c) != Level.WALL


## Inside the load space proper: neither wall nor door.
func inner(c: Vector2i) -> bool:
	var t: int = L.tile(c)
	return t != Level.WALL and t != Level.DOOR


## Bounding box of the load space, in cells.
func inner_box() -> Rect2i:
	var minc := Vector2i(1 << 20, 1 << 20)
	var maxc := Vector2i(-1, -1)
	for y in range(L.h):
		for x in range(L.w):
			if inner(Vector2i(x, y)):
				minc = Vector2i(mini(minc.x, x), mini(minc.y, y))
				maxc = Vector2i(maxi(maxc.x, x), maxi(maxc.y, y))
	return Rect2i(minc, maxc - minc + Vector2i(1, 1))


func _build_trailer() -> void:
	# chassis under the floor covering the bounding box of the load space
	var box := inner_box()
	var minc := box.position
	var maxc := box.end - Vector2i(1, 1)
	# flush with the outer face of the walls (0.5 to the cell edge + half the 0.16 rail)
	var size := Vector3(maxc.x - minc.x + 1.16, 0.5, maxc.y - minc.y + 1.16)
	var mid := Vector3((minc.x + maxc.x) * 0.5, -0.33, (minc.y + maxc.y) * 0.5)
	var chassis := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	chassis.mesh = bm
	chassis.material_override = _mat(Color("#5f5b55"))
	chassis.position = mid
	static_root.add_child(chassis)
	var skirt := MeshInstance3D.new()
	var sm := BoxMesh.new()
	sm.size = Vector3(size.x - 0.3, 0.45, size.z - 0.3)
	skirt.mesh = sm
	skirt.material_override = _mat(Color("#2a2f35"))
	skirt.position = mid + Vector3(0, -0.45, 0)
	static_root.add_child(skirt)
	# red band along the chassis, very British haulage
	var band := MeshInstance3D.new()
	var bb := BoxMesh.new()
	bb.size = Vector3(size.x + 0.01, 0.1, size.z + 0.01)
	band.mesh = bb
	band.material_override = _mat(lorry_color())
	band.position = mid + Vector3(0, -0.12, 0)
	static_root.add_child(band)
	var wheels := _model("trailer_wheels")
	wheels.position = Vector3(maxc.x - 1.2, -0.95, (minc.y + maxc.y) * 0.5)
	wheels.rotation.y = 0
	static_root.add_child(wheels)
	var cab := _model("lorry_cab")
	cab.position = Vector3(minc.x - 2.6, -1.35, (minc.y + maxc.y) * 0.5)
	var paint := lorry_color()
	_tint(cab, paint, "cab_red")
	_tint(cab, paint.darkened(0.25), "cab_red_dark")
	static_root.add_child(cab)
	MeshMerge.merge(cab)
	MeshMerge.merge(wheels)
	# walls / rails around the interior, one node per side so the camera
	# side can be lowered and each side bakes into a few meshes
	var sides: Array[Node3D] = []
	for k in range(4):
		var side := Node3D.new()
		side.name = "walls_%d" % k
		static_root.add_child(side)
		sides.append(side)
		wall_nodes.append({"node": side, "side": k})
	for y in range(-1, L.h + 1):
		for x in range(-1, L.w + 1):
			var c := Vector2i(x, y)
			if inner(c):
				continue
			var inner_n := 0
			for d in range(4):
				if inner(c + Level.DIRS[d]):
					inner_n += 1
			if inner_n == 0:
				continue
			var inside_box := x > minc.x and x < maxc.x and y > minc.y and y < maxc.y
			if inside_box and inner_n >= 2:
				# internal bulkhead / wheel arch
				var blk := MeshInstance3D.new()
				var b := BoxMesh.new()
				b.size = Vector3(0.98, 0.7, 0.98)
				blk.mesh = b
				blk.material_override = _mat(Color("#59636d"))
				blk.position = Vector3(x, 0.35, y)
				static_root.add_child(blk)
				var cap := MeshInstance3D.new()
				var cb := BoxMesh.new()
				cb.size = Vector3(1.0, 0.06, 1.0)
				cap.mesh = cb
				cap.material_override = _mat(Style.AMBER)
				cap.position = Vector3(x, 0.72, y)
				static_root.add_child(cap)
				continue
			for d in range(4):
				var n: Vector2i = c + Level.DIRS[d]
				if not inner(n):
					continue
				if L.tile(c) == Level.DOOR:
					continue
				var seg := _model("wall_segment")
				var mid_pos := (Vector3(c.x, 0, c.y) + Vector3(n.x, 0, n.y)) * 0.5
				seg.position = mid_pos
				seg.rotation.y = 0.0 if d % 2 == 1 else PI / 2
				sides[(d + 2) % 4].add_child(seg)
	# floor-level ground and doors handled in tiles
	for side in sides:
		MeshMerge.merge(side)
	MeshMerge.merge(static_root, sides)


## Each shipment's lorry comes in its own colour.
const LORRY_COLORS := [Color("#d0281f"), Color("#1f5fb8"), Color("#1d6b43"), Color("#e2761b"),
	Color("#6a3a9a"), Color("#e8b81e"), Color("#1a8f8f"), Color("#d5d9dd"), Color("#a8243f")]


func lorry_color() -> Color:
	return LORRY_COLORS[(str(L.id) + "/lorry").sha256_text().substr(0, 7).hex_to_int() % LORRY_COLORS.size()]


func _build_depot() -> void:
	# A haulage yard. The lorry pulls along a kerbed road lane (x); the cargo
	# waits on a concrete apron on the near side; behind the far kerb a second
	# apron runs up to the warehouse's loading doors. Sodium lamps light it.
	var wet := raining()
	var y0 := -1.36
	var mid_z := float(L.h) * 0.5 - 0.5
	var lane0 := trailer_z0() - LANE_PAD        # far kerb face: the lorry fills its lane
	var lane1 := trailer_z1() + LANE_PAD        # near kerb face
	var near_end := maxf(dock_end, float(L.h) + 3.0) + 4.5
	var asphalt := Color("#2a2928") if not night else Color("#161617")
	var road_col := Color("#1f1f20") if not night else Color("#121213")
	var concrete := Color("#6f6a62") if not night else Color("#3e3b37")
	var kerb_col := Color("#a49c8f") if not night else Color("#5e5a53")
	var wet_k := 1.0 if not wet else 0.0
	if wet:
		concrete = concrete.darkened(0.3)
		kerb_col = kerb_col.darkened(0.25)
	# base asphalt everywhere, the road lane a shade darker
	_ground(Vector3(140, 0.02, 140), Vector3(L.w * 0.5, y0 - 0.02, mid_z), asphalt, 0.92 * wet_k + 0.35 * (1.0 - wet_k), 0.0, 0.2, 0.14)
	_ground(Vector3(140, 0.02, lane1 - lane0), Vector3(L.w * 0.5, y0 - 0.005, (lane0 + lane1) * 0.5), road_col,
		0.85 * wet_k + 0.25 * (1.0 - wet_k), 0.0 if not wet else 0.2, 0.22, 0.16)
	# concrete aprons either side of the lane, with slab joints
	_ground(Vector3(140, 0.02, near_end - lane1 - 0.3), Vector3(L.w * 0.5, y0 - 0.006, (lane1 + 0.3 + near_end) * 0.5), concrete, 0.95 if not wet else 0.35, 0.0, 0.12, 0.07)
	_ground(Vector3(140, 0.02, 13.0), Vector3(L.w * 0.5, y0 - 0.006, lane0 - 0.3 - 6.5), concrete, 0.95 if not wet else 0.35, 0.0, 0.12, 0.07)
	var joint := Color(concrete.darkened(0.25))
	for k in range(-20, 21):
		var x: float = L.w * 0.5 + k * 3.5
		_slab(Vector3(0.05, 0.005, near_end - lane1 - 0.3), Vector3(x, y0 + 0.006, (lane1 + 0.3 + near_end) * 0.5), joint, 1.0)
		_slab(Vector3(0.05, 0.005, 13.0), Vector3(x, y0 + 0.006, lane0 - 6.8), joint, 1.0)
	for z in [lane0 - 3.6, lane0 - 7.2, lane0 - 10.8]:
		_slab(Vector3(140, 0.005, 0.05), Vector3(L.w * 0.5, y0 + 0.006, z), joint, 1.0)
	# kerbs, with a drop kerb for the forklift on the near side
	_slab(Vector3(140, 0.16, 0.3), Vector3(L.w * 0.5, y0 + 0.06, lane0 - 0.15), kerb_col, 0.8)
	# near kerb, dropped (and hatched) where the forklift crosses from the cargo bay to the lorry
	var d0 := bay_rect.position.x - 0.6 if bay_rect.size.x > 0.0 else 0.0
	var d1 := bay_rect.end.x + 0.6 if bay_rect.size.x > 0.0 else 0.0
	var far_l: float = L.w * 0.5 - 70.0
	var far_r: float = L.w * 0.5 + 70.0
	_slab(Vector3(d0 - far_l, 0.16, 0.3), Vector3((far_l + d0) * 0.5, y0 + 0.06, lane1 + 0.15), kerb_col, 0.8)
	_slab(Vector3(far_r - d1, 0.16, 0.3), Vector3((far_r + d1) * 0.5, y0 + 0.06, lane1 + 0.15), kerb_col, 0.8)
	if d1 > d0:
		_slab(Vector3(d1 - d0, 0.03, 0.3), Vector3((d0 + d1) * 0.5, y0 + 0.0, lane1 + 0.15), kerb_col, 0.8)
		var k := 0
		var hx := d0 + 0.25
		while hx < d1 - 0.1:
			_slab(Vector3(0.22, 0.004, 0.26), Vector3(hx, y0 + 0.017, lane1 + 0.15),
				Color("#e2b43a") if k % 2 == 0 else Color("#1d1d1f"), 0.7)
			hx += 0.3
			k += 1
	# road paint: centre dashes before and after the lorry, a STOP line where it pulls up
	var paint := Color("#e8e2d2") if not night else Color("#9a968c")
	for k in range(-14, 15):
		var x: float = L.w * 0.5 + k * 3.0
		if x > -6.5 and x < L.w + 1.5:
			continue
		_slab(Vector3(1.5, 0.004, 0.14), Vector3(x, y0 + 0.002, mid_z), paint, 0.7)
	_slab(Vector3(0.22, 0.004, lane1 - lane0 - 0.5), Vector3(-5.8, y0 + 0.002, mid_z), paint, 0.7)
	var slow := Label3D.new()
	slow.text = "SLOW"
	slow.font_size = 160
	slow.pixel_size = 0.01
	slow.modulate = Color(paint, 0.85)
	slow.outline_size = 0
	slow.rotation = Vector3(-PI / 2, PI / 2, 0)
	slow.position = Vector3(zebra_x() + 4.2, y0 + 0.01, mid_z)
	slow.shaded = true
	static_root.add_child(slow)
	# warehouse squared up to the far apron, tea hut beside it
	var wh := _model("warehouse")
	wh.position = Vector3(L.w * 0.5 - 1.0, y0, lane0 - 2.9)
	static_root.add_child(wh)
	var hut := _model("tea_hut")
	hut.position = Vector3(L.w * 0.5 - 11.8, y0, lane0 - 2.4)
	hut.rotation.y = 0.0
	static_root.add_child(hut)
	if wet:
		_build_puddles()
		if not reduce_motion:
			_build_rain()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(L.id)
	# sodium street lamps along the far kerb, arms over the road, warm pools of light
	for x in [-9.0, L.w * 0.5 + 0.5, L.w + 10.0]:
		var lamp := _model("lamp_post")
		lamp.position = Vector3(x, y0, lane0 - 0.7)
		lamp.rotation.y = PI / 2
		static_root.add_child(lamp)
		var light := OmniLight3D.new()
		light.light_color = Color("#ffb062")
		light.light_energy = 5.0 if night else 1.6
		light.omni_range = 11.0
		light.omni_attenuation = 0.9
		light.position = lamp.position + Vector3(0, 3.6, 0.0) + lamp.basis.x * 0.8
		static_root.add_child(light)
	# yard dressing, close in round the bay and the warehouse doors
	var bx0 := bay_rect.position.x if bay_rect.size.x > 0.0 else -1.0
	var bx1 := bay_rect.end.x if bay_rect.size.x > 0.0 else float(L.w)
	var bz0 := bay_rect.position.y if bay_rect.size.x > 0.0 else float(L.h) + 1.0
	var bz1 := bay_rect.end.y if bay_rect.size.x > 0.0 else float(L.h) + 4.0
	var bzm := (bz0 + bz1) * 0.5
	var props := [
		# the forklift that brought the cargo out, parked beside the bay with the next load up
		["forklift", Vector3(bx0 - 2.75, y0, bzm), 0.0],
		["pallet", Vector3(bx0 - 1.6, y0, bz1 + 1.0), 0.1], ["pallet", Vector3(bx0 - 1.6, y0 + 0.15, bz1 + 1.0), 0.05],
		["pallet", Vector3(bx0 - 1.6, y0 + 0.3, bz1 + 1.0), 0.14], ["pallet", Vector3(bx0 - 1.6, y0 + 0.45, bz1 + 1.0), -0.02],
		["cargo/boxes_a", Vector3(bx1 + 1.3, y0, bz0 + 0.6), 0.2], ["cargo/boxes_b", Vector3(bx1 + 1.4, y0, bz0 + 2.0), -0.3],
		["crate_stack", Vector3(bx1 + 3.6, y0, bz0 + 0.2), 0.4],
		["traffic_cone", Vector3(bx0 - 0.6, y0, lane1 + 0.75), 0.0], ["traffic_cone", Vector3(bx1 + 0.6, y0, lane1 + 0.75), 0.6],
		["bollard", Vector3(-5.2, y0, lane1 + 0.75), 0.0], ["bollard", Vector3(bx1 + 3.4, y0, lane1 + 0.75), 0.0],
		# in front of the warehouse doors
		["crate_stack", Vector3(L.w * 0.5 + 2.2, y0, lane0 - 1.6), -0.2], ["cargo/boxes_c", Vector3(L.w * 0.5 - 3.6, y0, lane0 - 1.5), 0.1],
		["pallet", Vector3(L.w * 0.5 + 6.5, y0, lane0 - 1.4), 0.3], ["pallet", Vector3(L.w * 0.5 + 6.5, y0 + 0.15, lane0 - 1.4), 0.2],
		["traffic_cone", Vector3(L.w * 0.5 - 7.4, y0, lane0 - 0.9), 0.0], ["bollard", Vector3(L.w * 0.5 - 9.0, y0, lane0 - 0.7), 0.0],
		# containers stacked past the warehouse, the tea break corner, bins and grit
		["yard_container_blue", Vector3(L.w * 0.5 + 12.2, y0, lane0 - 4.1), 0.0],
		["yard_container_rust", Vector3(L.w * 0.5 + 12.3, y0 + 2.57, lane0 - 4.15), 0.03],
		["yard_container_green", Vector3(L.w * 0.5 + 12.0, y0, lane0 - 6.8), 0.0],
		["yard_bins", Vector3(L.w * 0.5 - 10.15, y0, lane0 - 3.3), 0.0],
		["yard_bench", Vector3(L.w * 0.5 - 14.6, y0, lane0 - 2.6), 0.1],
		["yard_planter", Vector3(L.w * 0.5 - 13.8, y0, lane0 - 0.75), 0.0],
		["yard_grit_bin", Vector3(zebra_x() - 1.7, y0, lane0 - 0.75), 0.0],
		["yard_skip", Vector3(bx0 - 7.8, y0, lane1 + 2.6), 0.08],
		["yard_drums", Vector3(bx1 + 6.0, y0, lane1 + 3.2), 0.4],
		["yard_planter", Vector3(zebra_x() + 3.2, y0, lane1 + 0.75), 0.0],
	]
	for p in props:
		var n := _model(p[0])
		n.position = p[1]
		n.rotation.y = p[2]
		static_root.add_child(n)
	_build_markings(y0, lane0, lane1, mid_z, paint)
	_build_ground_detail(y0, lane0, lane1, near_end, wet)


## Road paint beyond the centre dashes: direction arrows, STOP, a zebra
## crossing with Belisha beacons by the warehouse, KEEP CLEAR at the doors and
## a bay number stencilled at the cargo bay.
func _build_markings(y0: float, lane0: float, lane1: float, mid_z: float, paint: Color) -> void:
	var py := y0 + 0.003
	# arrows pointing the way the lorries run (towards -x), both lanes
	for ax in [float(L.w) + 2.4, -9.6, zebra_x() + 8.5, -17.0]:
		for lz in [(lane0 + mid_z) * 0.5, (lane1 + mid_z) * 0.5]:
			_arrow(Vector3(ax, py, lz), paint)
	_text("STOP", Vector3(-7.4, py, mid_z), 120, paint, PI / 2)
	# zebra crossing ahead of the trailer's tail, beacons either side
	var zx := zebra_x()
	var zz := lane0 + 0.25
	while zz < lane1 - 0.3:
		_slab(Vector3(1.4, 0.004, 0.38), Vector3(zx, py, zz + 0.19), paint, 0.7)
		zz += 0.76
	for bz in [lane0 - 0.55, lane1 + 0.55]:
		_beacon(Vector3(zx + 1.05, y0, bz))
	# keep the warehouse doors clear
	_text("KEEP  CLEAR", Vector3(float(L.w) * 0.5 - 1.0, py, lane0 - 1.05), 80, Color("#e2b43a") if not night else Color("#8f7330"), 0.0)
	# bay number by the cargo bay, and a give-way triangle where the forklift crosses
	if bay_rect.size.x > 0.0:
		_text("BAY 7", Vector3(bay_rect.position.x - 1.2, py, bay_rect.end.y - 0.6), 70, paint, 0.0)
		_arrow(Vector3(bay_rect.position.x - 1.3, py, bay_rect.position.y + 0.9), paint, -PI / 2, 0.7)


func _text(t: String, pos: Vector3, size: int, color: Color, yaw: float) -> void:
	var l := Label3D.new()
	l.text = t
	l.font_size = size
	l.pixel_size = 0.01
	l.modulate = Color(color, 0.85)
	l.outline_size = 0
	l.shaded = true
	l.rotation = Vector3(-PI / 2, yaw, 0)
	l.position = pos
	static_root.add_child(l)


func zebra_x() -> float:
	var bx1 := bay_rect.end.x if bay_rect.size.x > 0.0 else float(L.w)
	return maxf(float(L.w) + 4.0, bx1 + 6.6)


## A painted arrow lying on the ground, pointing along -x rotated by yaw.
func _arrow(pos: Vector3, color: Color, yaw := 0.0, scale := 1.0) -> void:
	var pts := PackedVector2Array([Vector2(-1.1, 0), Vector2(-0.45, -0.38), Vector2(-0.45, -0.13), Vector2(0.9, -0.13),
		Vector2(0.9, 0.13), Vector2(-0.45, 0.13), Vector2(-0.45, 0.38)])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var tris := Geometry2D.triangulate_polygon(pts)
	for i in tris:
		st.add_vertex(Vector3(pts[i].x * scale, 0, pts[i].y * scale))
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = 0.7
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	mi.position = pos
	mi.rotation.y = yaw
	static_root.add_child(mi)


## A Belisha beacon: black and white pole, amber globe that glows at night.
func _beacon(pos: Vector3) -> void:
	var root := Node3D.new()
	root.position = pos
	var cm := CylinderMesh.new()
	cm.top_radius = 0.045
	cm.bottom_radius = 0.045
	cm.height = 0.28
	for k in range(8):
		var band := MeshInstance3D.new()
		band.mesh = cm
		band.material_override = _mat(Color("#f2efe6") if k % 2 == 0 else Color("#151515"))
		band.position.y = 0.14 + k * 0.28
		root.add_child(band)
	var globe := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.17
	sm.height = 0.34
	globe.mesh = sm
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color("#ffa21c")
	gm.emission_enabled = true
	gm.emission = Color("#ff8a00")
	gm.emission_energy_multiplier = 1.6 if night else 0.5
	gm.roughness = 0.3
	globe.material_override = gm
	globe.position.y = 2.4
	root.add_child(globe)
	static_root.add_child(root)
	if night:
		var l := OmniLight3D.new()
		l.light_color = Color("#ff9a2a")
		l.light_energy = 1.2
		l.omni_range = 3.0
		l.position = pos + Vector3(0, 2.4, 0)
		static_root.add_child(l)


## Wear on the ground: oil stains where lorries stand, tyre marks, patched
## asphalt, drain grates along the kerbs, manhole covers and weeds in the cracks.
func _build_ground_detail(y0: float, lane0: float, lane1: float, near_end: float, wet: bool) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(L.id) + 7
	var stain_tex := GradientTexture2D.new()
	stain_tex.fill = GradientTexture2D.FILL_RADIAL
	stain_tex.fill_from = Vector2(0.5, 0.5)
	stain_tex.fill_to = Vector2(1.0, 0.5)
	var g := Gradient.new()
	g.set_color(0, Color(0.04, 0.035, 0.03, 0.55))
	g.set_color(1, Color(0.04, 0.035, 0.03, 0.0))
	g.add_point(0.55, Color(0.05, 0.045, 0.04, 0.32))
	stain_tex.gradient = g
	var stain_m := StandardMaterial3D.new()
	stain_m.albedo_texture = stain_tex
	stain_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	stain_m.roughness = 0.4 if not wet else 0.15
	stain_m.metallic = 0.2
	var stain_mesh := PlaneMesh.new()
	stain_mesh.size = Vector2(1, 1)
	var bay := bay_rect if bay_rect.size.x > 0.0 else Rect2(0, L.h + 1.0, L.w, 3.0)
	var keep_out := [Rect2(-4.6, -0.8, L.w + 4.2, L.h + 0.6), bay.grow(0.3)]
	var placed := 0
	var tries := 0
	while placed < 16 and tries < 200:
		tries += 1
		var p := Vector2(rng.randf_range(-16.0, L.w + 16.0), rng.randf_range(lane0 - 9.0, near_end - 0.5))
		var bad := false
		for r in keep_out:
			if r.has_point(p):
				bad = true
		if bad:
			continue
		var st := MeshInstance3D.new()
		st.mesh = stain_mesh
		st.material_override = stain_m
		var sc := rng.randf_range(0.6, 1.8)
		st.scale = Vector3(sc * rng.randf_range(1.0, 1.7), 1, sc)
		st.rotation.y = rng.randf() * TAU
		st.position = Vector3(p.x, y0 + 0.008 + placed * 0.0003, p.y)
		static_root.add_child(st)
		placed += 1
	# tyre marks curving in off the road towards the bay and doors
	var tyre := Color(0.05, 0.05, 0.05, 0.28)
	var tm := StandardMaterial3D.new()
	tm.albedo_color = tyre
	tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tm.roughness = 0.6
	for base in [Vector2(L.w + 9.0, lane0 + 0.7), Vector2(L.w + 9.0, lane1 - 0.7), Vector2(-12.0, lane0 + 0.7), Vector2(-12.0, lane1 - 0.7)]:
		for off in [-0.42, 0.42]:
			var mi := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(rng.randf_range(3.0, 6.0), 0.002, 0.16)
			mi.mesh = bm
			mi.material_override = tm
			mi.position = Vector3(base.x, y0 + 0.004, base.y + off)
			mi.rotation.y = rng.randf_range(-0.05, 0.05)
			static_root.add_child(mi)
	# patched asphalt on the lane
	var patch := Color("#262627") if not night else Color("#151516")
	for k in range(3):
		var px: float = [float(L.w) + 6.0, -11.0, float(L.w) + 12.5][k]
		_ground(Vector3(rng.randf_range(1.2, 2.4), 0.01, rng.randf_range(0.8, 1.6)),
			Vector3(px, y0 + 0.001, rng.randf_range(lane0 + 1.0, lane1 - 1.0)), patch, 0.8 if not wet else 0.2, 0.0, 0.25, 0.2)
	# drain grates in the gutters
	var grate := _mat(Color("#2b2b2c"))
	var slot := _mat(Color("#0c0c0c"))
	for gx in [-13.0, -4.0, float(L.w) + 5.0, float(L.w) + 14.0]:
		for gz in [lane0 + 0.25, lane1 - 0.25]:
			var gm := MeshInstance3D.new()
			var gb := BoxMesh.new()
			gb.size = Vector3(0.7, 0.01, 0.36)
			gm.mesh = gb
			gm.material_override = grate
			gm.position = Vector3(gx, y0 + 0.003, gz)
			static_root.add_child(gm)
			for k in range(5):
				var sl := MeshInstance3D.new()
				var sb := BoxMesh.new()
				sb.size = Vector3(0.06, 0.004, 0.26)
				sl.mesh = sb
				sl.material_override = slot
				sl.position = Vector3(gx - 0.24 + k * 0.12, y0 + 0.009, gz)
				static_root.add_child(sl)
	# manhole covers
	var cover := _mat(Color("#3a3936") if not night else Color("#222120"))
	var cover_rim := _mat(Color("#55524c") if not night else Color("#2d2c2a"))
	for mp in [Vector2(float(L.w) + 8.5, (lane0 + lane1) * 0.5 + 0.9), Vector2(-14.0, lane0 - 3.0), Vector2(bay.end.x + 5.5, bay.end.y - 0.3)]:
		var rim := MeshInstance3D.new()
		var rc := CylinderMesh.new()
		rc.top_radius = 0.42
		rc.bottom_radius = 0.42
		rc.height = 0.012
		rc.radial_segments = 24
		rim.mesh = rc
		rim.material_override = cover_rim
		rim.position = Vector3(mp.x, y0 + 0.004, mp.y)
		static_root.add_child(rim)
		var lid := MeshInstance3D.new()
		var lc := CylinderMesh.new()
		lc.top_radius = 0.34
		lc.bottom_radius = 0.34
		lc.height = 0.014
		lc.radial_segments = 24
		lid.mesh = lc
		lid.material_override = cover
		lid.position = Vector3(mp.x, y0 + 0.007, mp.y)
		static_root.add_child(lid)
		for k in range(4):
			var rib := MeshInstance3D.new()
			var rb := BoxMesh.new()
			rb.size = Vector3(0.5, 0.004, 0.035)
			rib.mesh = rb
			rib.material_override = cover_rim
			rib.position = Vector3(mp.x, y0 + 0.016, mp.y - 0.18 + k * 0.12)
			static_root.add_child(rib)
	# weeds poking out along the kerb lines
	var weed_m := _mat(Color("#5d7a37") if not night else Color("#2e3d1c"))
	var weed_d := _mat(Color("#46612a") if not night else Color("#223015"))
	var blade := PrismMesh.new()
	blade.size = Vector3(0.05, 0.16, 0.02)
	for k in range(22):
		var wx := rng.randf_range(-16.0, L.w + 16.0)
		var wz := lane0 - 0.32 if k % 2 == 0 else lane1 + 0.32
		if k % 2 == 1 and bay.grow(0.8).has_point(Vector2(wx, bay.position.y + 0.1)):
			continue
		for b in range(rng.randi_range(3, 6)):
			var w := MeshInstance3D.new()
			w.mesh = blade
			w.material_override = weed_m if b % 2 == 0 else weed_d
			var sc := rng.randf_range(0.7, 1.6)
			w.scale = Vector3(sc, sc, sc)
			w.position = Vector3(wx + rng.randf_range(-0.09, 0.09), y0 + 0.07 * sc, wz + rng.randf_range(-0.05, 0.05))
			w.rotation = Vector3(rng.randf_range(-0.4, 0.4), rng.randf() * TAU, rng.randf_range(-0.4, 0.4))
			static_root.add_child(w)


const GROUND_SHADER := preload("res://src/game/ground.gdshader")

## A yard surface slab with the weathered-ground shader.
func _ground(size: Vector3, pos: Vector3, color: Color, rough: float, metal: float, blotch: float, grain: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var m := ShaderMaterial.new()
	m.shader = GROUND_SHADER
	m.set_shader_parameter("albedo", color)
	m.set_shader_parameter("roughness", rough)
	m.set_shader_parameter("metallic", metal)
	m.set_shader_parameter("blotch", blotch)
	m.set_shader_parameter("grain", grain)
	m.set_shader_parameter("seed", float(absi(hash(L.id)) % 97) * 0.013)
	mi.material_override = m
	mi.position = pos
	static_root.add_child(mi)
	return mi


func _slab(size: Vector3, pos: Vector3, color: Color, rough := 0.9, metal := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var key := "slab|%s|%.2f|%.2f" % [color.to_html(), rough, metal]
	var m: StandardMaterial3D = _mat_cache.get(key)
	if m == null:
		m = StandardMaterial3D.new()
		m.albedo_color = color
		m.roughness = rough
		m.metallic = metal
		_mat_cache[key] = m
	mi.material_override = m
	mi.position = pos
	static_root.add_child(mi)
	return mi


## Rain on about one shipment in three after the first chapter (see rain.gd).
func raining() -> bool:
	return Rain.is_rain_level(L)


func _build_puddles() -> void:
	var pm := StandardMaterial3D.new()
	pm.albedo_color = Color(Color("#2a3038") if not night else Color("#141a22"), 0.55)
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm.roughness = 0.03
	pm.metallic = 0.5
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(str(L.id) + "puddles")
	var made := 0
	var tries := 0
	while made < 9 and tries < 80:
		tries += 1
		var p := Vector3(rng.randf_range(-7.0, L.w + 9.0), -1.347, rng.randf_range(-3.2, L.h + 6.0))
		# keep puddles off the trailer and its shadow so the puzzle stays clean
		if p.x > -2.0 and p.x < L.w + 1.5 and p.z > -2.3 and p.z < L.h + 1.5:
			continue
		if dock_end > 0.0 and p.x > dock_x0 - 2.0 and p.x < dock_wide + 1.5 and p.z < dock_end + 1.2:
			continue
		var d := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 1.0
		cm.bottom_radius = 1.0
		cm.height = 0.004
		cm.radial_segments = 24
		d.mesh = cm
		d.material_override = pm
		d.position = p
		d.scale = Vector3(rng.randf_range(0.5, 1.4), 1, rng.randf_range(0.35, 0.9))
		d.rotation.y = rng.randf_range(0, PI)
		static_root.add_child(d)
		made += 1


func _build_rain() -> void:
	# keep the drops and splashes off the trailer so the puzzle stays readable
	var keep_out := Rect2(-2.0, -1.6, L.w + 3.4, L.h + 3.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var tops := PackedVector3Array()
	var floor_pts := PackedVector3Array()
	while tops.size() < 260:
		var p := Vector2(rng.randf_range(-12.0, L.w + 12.0), rng.randf_range(-10.0, L.h + 10.0))
		if keep_out.has_point(p):
			continue
		tops.append(Vector3(p.x - 2.2, 6.0, p.y - 0.9))   # start up-wind so the drop lands on p
		floor_pts.append(Vector3(p.x, -1.33, p.y))
	var wind := Vector3(0.34, -1.0, 0.14).normalized()
	var speed := 16.0
	var rain := CPUParticles3D.new()
	rain.name = "rain"
	rain.amount = 260
	rain.lifetime = 7.36 / (speed * -wind.y)            # from the top to the ground, then gone
	rain.preprocess = 1.0
	rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	rain.emission_points = tops
	rain.direction = wind
	rain.spread = 0.0
	rain.gravity = Vector3.ZERO
	rain.initial_velocity_min = speed
	rain.initial_velocity_max = speed
	rain.particle_flag_align_y = true                   # streaks point along the fall
	rain.local_coords = false
	var drop := BoxMesh.new()
	drop.size = Vector3(0.018, 0.55, 0.018)
	var dm := StandardMaterial3D.new()
	dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dm.albedo_color = Color(0.78, 0.86, 0.95, 0.22)
	dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	drop.material = dm
	rain.mesh = drop
	fx_root.add_child(rain)
	# little rings where the drops hit the ground
	var splash := CPUParticles3D.new()
	splash.name = "splashes"
	splash.amount = 120
	splash.lifetime = 0.45
	splash.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	splash.emission_points = floor_pts
	splash.gravity = Vector3.ZERO
	splash.initial_velocity_min = 0.0
	splash.initial_velocity_max = 0.0
	splash.local_coords = false
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0.2))
	curve.add_point(Vector2(1, 1.0))
	splash.scale_amount_curve = curve
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.5))
	fade.set_color(1, Color(1, 1, 1, 0.0))
	splash.color_ramp = fade
	var ring := TorusMesh.new()
	ring.inner_radius = 0.1
	ring.outer_radius = 0.13
	ring.rings = 12
	ring.ring_segments = 4
	var rm := StandardMaterial3D.new()
	rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rm.vertex_color_use_as_albedo = true
	rm.albedo_color = Color(0.8, 0.88, 0.95, 1.0)
	rm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring.material = rm
	splash.mesh = ring
	fx_root.add_child(splash)

func _build_tiles() -> void:
	for y in range(L.h):
		for x in range(L.w):
			var c := Vector2i(x, y)
			var t: int = L.tile(c)
			if t == Level.WALL:
				continue
			var p := Vector3(x, 0, y)
			match t:
				Level.DECK:
					var d := _model("deck")
					d.position = p + Vector3(0, -0.02, 0)
					static_root.add_child(d)
					continue
				Level.BELT:
					var b := _model("conveyor")
					b.position = p
					b.rotation.y = -L.param(c) * PI / 2
					static_root.add_child(b)
					belt_nodes.append(b)
					continue
				Level.SPIN_CW, Level.SPIN_CCW:
					_floor(p)
					var s := _model("turntable")
					s.position = p + Vector3(0, 0.01, 0)
					if t == Level.SPIN_CCW:
						s.scale = Vector3(1, 1, -1)
					static_root.add_child(s)
					spin_nodes[c] = s
					continue
			if t != Level.DOOR:
				_floor(p)
			match t:
				Level.SEAL:
					var s := _model("seal_pad")
					s.position = p + Vector3(0, 0.005, 0)
					static_root.add_child(s)
					seal_nodes[c] = s
				Level.PLATE:
					var pl := _model("pressure_plate")
					pl.position = p + Vector3(0, 0.02, 0)
					_tint(pl, Style.GROUP_COLORS[L.param(c) % 4], "yellow_paint")
					static_root.add_child(pl)
					plate_nodes[c] = pl
				Level.GATE:
					var fr := _model("gate_frame")
					fr.position = p + Vector3(0, 0.02, 0)
					static_root.add_child(fr)
					var bars := _model("gate_bars")
					bars.position = p
					var horizontal := interior(c + Vector2i(1, 0)) or interior(c + Vector2i(-1, 0))
					bars.rotation.y = 0.0 if horizontal else PI / 2
					_tint(bars, Style.GROUP_COLORS[L.param(c) % 4], "hivis")
					static_root.add_child(bars)
					gate_nodes[c] = bars
				Level.MAGNET:
					static_root.add_child(_magnet_plate(p))
				Level.PAD:
					var pad := _model("delivery_pad")
					pad.position = p + Vector3(0, 0.01, 0)
					static_root.add_child(pad)
					var lbl := Label3D.new()
					lbl.text = str(L.param(c))
					lbl.font_size = 96
					lbl.pixel_size = 0.004
					lbl.rotation.x = -PI / 2
					lbl.position = p + Vector3(0, 0.04, 0)
					lbl.modulate = Style.AMBER
					lbl.outline_size = 0
					static_root.add_child(lbl)
				Level.DOOR:
					static_root.add_child(_exit_strip(c))


## The exit: a flat green threshold set into the gap in the wall, level
## with the floor, with EXIT painted on it and chevrons pointing out.
func _exit_strip(c: Vector2i) -> Node3D:
	var out_dir := 0
	for d in range(4):
		if inner(c - Level.DIRS[d]):
			out_dir = d  # the load space lies behind; the exit points this way
	var dv: Vector2i = Level.DIRS[out_dir]
	var root := Node3D.new()
	# sit on the wall line, between the last floor tile and the door tile
	root.position = Vector3(c.x - dv.x * 0.5, 0.0, c.y - dv.y * 0.5)
	root.rotation.y = -out_dir * PI / 2  # local +x now points out of the trailer
	var strip := MeshInstance3D.new()
	var sm := BoxMesh.new()
	sm.size = Vector3(0.34, 0.05, 0.96)
	strip.mesh = sm
	strip.material_override = _mat(Style.YARD_GREEN.darkened(0.15))
	strip.position = Vector3(0, -0.005, 0)
	root.add_child(strip)
	for side in [-1, 1]:
		var edge := MeshInstance3D.new()
		var em := BoxMesh.new()
		em.size = Vector3(0.34, 0.052, 0.05)
		edge.mesh = em
		edge.material_override = _mat(Color("#e8e4da"))
		edge.position = Vector3(0, -0.004, side * 0.47)
		root.add_child(edge)
	var lbl := Label3D.new()
	lbl.text = "EXIT"
	lbl.font_size = 80
	lbl.pixel_size = 0.0032
	lbl.outline_size = 0
	lbl.modulate = Color("#f4f1e8")
	# flat, reading along the strip; exits on the far sides are turned round
	# so the word reads upright from the default camera
	lbl.rotation = Vector3(-PI / 2, PI / 2 + (PI if out_dir >= 2 else 0.0), 0)
	lbl.position = Vector3(0, 0.025, 0)
	root.add_child(lbl)
	return root


## A fictional electromagnet plate: a dark steel disc with a red rim.
func _magnet_plate(p: Vector3) -> Node3D:
	var root := Node3D.new()
	root.position = p + Vector3(0, 0.012, 0)
	var rim := MeshInstance3D.new()
	var rm := CylinderMesh.new()
	rm.top_radius = 0.4
	rm.bottom_radius = 0.4
	rm.height = 0.03
	rim.mesh = rm
	rim.material_override = _mat(Style.KIND_COLORS["magnet"])
	root.add_child(rim)
	var core := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 0.3
	cm.bottom_radius = 0.3
	cm.height = 0.04
	core.mesh = cm
	core.material_override = _mat(Color("#5d6670"))
	root.add_child(core)
	for k in range(4):
		var bar := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.05, 0.045, 0.2)
		bar.mesh = bm
		bar.material_override = _mat(Color("#c9ced4"))
		bar.rotation.y = k * PI / 4
		root.add_child(bar)
	return root


## A horseshoe magnet sitting on top of a magnetic crate.
func _horseshoe(at: Vector3) -> Node3D:
	var root := Node3D.new()
	root.position = at
	var red := _mat(Style.KIND_COLORS["magnet"])
	var steel := _mat(Color("#d7dbe0"))
	for side in [-1, 1]:
		var leg := MeshInstance3D.new()
		var lm := BoxMesh.new()
		lm.size = Vector3(0.1, 0.2, 0.1)
		leg.mesh = lm
		leg.material_override = red
		leg.position = Vector3(side * 0.13, 0.12, 0)
		root.add_child(leg)
		var tip := MeshInstance3D.new()
		var tm := BoxMesh.new()
		tm.size = Vector3(0.1, 0.06, 0.1)
		tip.mesh = tm
		tip.material_override = steel
		tip.position = Vector3(side * 0.13, 0.03, 0)
		root.add_child(tip)
	var top := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.36, 0.09, 0.1)
	top.mesh = bm
	top.material_override = red
	top.position = Vector3(0, 0.25, 0)
	root.add_child(top)
	return root


func _floor(p: Vector3) -> void:
	var f := _model("floor_tile")
	f.position = p
	_shadows(f, false)
	static_root.add_child(f)


func _build_pieces() -> void:
	for i in range(L.pieces.size()):
		var n := _make_piece(i)
		var body: Node3D = n.get_node("body")
		MeshMerge.merge(body, [body.get_node_or_null("holo")])
		cargo_root.add_child(n)
		piece_nodes.append(n)
		n.visible = false

## Lay the pallets out in rows on the pavement below the trailer. Rows may
## run under the cab and out past the trailer: the arrangement is chosen to
## suit the screen's shape, so the camera can frame lorry and dock as large
## as possible (wide screens get long shallow rows, phones stay as narrow
## as the lorry). Everything stays at the same scale.
func _dock_layout(xs: float, maxw: float) -> Dictionary:
	# Pieces interlock like a game of Tetris, half a cell apart, so the dock
	# takes as little room as it can and the camera can sit closer.
	var z0 := _dock_z0()
	var gw := int(round((maxw - xs) * 2.0))        # half-cell grid width
	var gh := 160
	var grid := PackedByteArray()
	grid.resize(gw * gh)
	var order := []
	for i in range(L.pieces.size()):
		if not L.pieces[i].fixed:
			order.append(i)
	# biggest first packs tightest
	order.sort_custom(func(p, q): return L.shapes[p][0].size() > L.shapes[q][0].size() \
			or (L.shapes[p][0].size() == L.shapes[q][0].size() and p < q))
	var right := xs
	var end := z0
	var out := {}
	for i in order:
		var mn := Vector2i(1 << 20, 1 << 20)
		var mx := Vector2i(-(1 << 20), -(1 << 20))
		for c in L.shapes[i][0]:
			mn = Vector2i(mini(mn.x, c.x), mini(mn.y, c.y))
			mx = Vector2i(maxi(mx.x, c.x), maxi(mx.y, c.y))
		var bw := mx.x - mn.x + 1
		var bd := mx.y - mn.y + 1
		var blocks := []
		for c in L.shapes[i][0]:
			var o: Vector2i = (c - mn) * 2
			blocks.append_array([o, o + Vector2i(1, 0), o + Vector2i(0, 1), o + Vector2i(1, 1)])
		if bw * 2 > gw:
			return {}
		var at := Vector2i(-1, -1)
		for oz in range(gh - bd * 2):
			for ox in range(gw - bw * 2 + 1):
				var ok := true
				for bl in blocks:
					if grid[(oz + bl.y) * gw + ox + bl.x] != 0:
						ok = false
						break
				if ok:
					at = Vector2i(ox, oz)
					break
			if at.x >= 0:
				break
		if at.x < 0:
			return {}
		# mark the piece and a half-cell gap round it
		for bl in blocks:
			for dz in range(-1, 2):
				for dx in range(-1, 2):
					var gx: int = at.x + bl.x + dx
					var gz: int = at.y + bl.y + dz
					if gx >= 0 and gx < gw and gz >= 0 and gz < gh:
						grid[gz * gw + gx] = 1
		# laid out at full size from the dock's top-left edge, then shrunk to DOCK_S
		var ox := xs - 0.5
		var oz := z0 - 0.5
		var x := ox + (at.x * 0.5 + 0.5) * DOCK_S
		var z := oz + (at.y * 0.5 + 0.5) * DOCK_S
		out[i] = [x, z, mn, bw, bd]
		right = maxf(right, x + (bw - 0.5) * DOCK_S + 0.5)
		end = maxf(end, z + (bd - 0.5) * DOCK_S + 0.5)
	return {"slots": out, "right": right, "end": end - 0.5 + 0.3}


func _best_dock_layout() -> Dictionary:
	var vp := get_viewport().get_visible_rect().size if is_inside_tree() else Vector2(16, 9)
	var ra := vp.x / maxf(vp.y, 1.0)
	# portrait: the note and the action bar take a third, and the view is
	# turned a quarter so the lorry runs up the screen (x is screen height)
	var upright := vp.x < vp.y * 1.05
	if upright:
		ra = vp.x / maxf(vp.y * 0.68, 1.0)
	var best := {}
	var best_need := INF
	var ib := inner_box()
	for xs in [float(ib.position.x) - 0.5, cab_x0() + 0.6]:
		for w in range(4, 34):
			var lay := _dock_layout(xs, xs + w)
			if lay.is_empty():
				continue
			var x0 := minf(cab_x0(), xs - 0.7)
			var x1: float = maxf(float(L.w), lay.right) - 0.2
			var bw: float = x1 - x0
			var bd: float = lay.end + 0.1 - trailer_z0() + 0.1
			var need: float = maxf(bw, bd / maxf(ra, 0.2)) if upright else maxf(bd, bw / maxf(ra, 0.2))
			if need < best_need - 0.05:
				best_need = need
				best = lay
				best["xs"] = xs
	return best


func _build_dock() -> void:
	var z0 := _dock_z0()
	var wood := _mat(Color("#9b7449"))
	var slat := _mat(Color("#7a5634"))
	var lay := _best_dock_layout()
	if lay.is_empty():
		return
	dock_x0 = lay.xs
	dock_wide = lay.right
	for i in lay.slots:
		var sl: Array = lay.slots[i]
		var x: float = sl[0]
		var zz: float = sl[1]
		var mn: Vector2i = sl[2]
		var bw: int = sl[3]
		var bd: int = sl[4]
		dock_slots[i] = Transform3D(Basis().scaled(Vector3.ONE * DOCK_S), Vector3(x - mn.x * DOCK_S, DOCK_Y, zz - mn.y * DOCK_S))
		dock_rects[i] = Rect2(x - 0.5 * DOCK_S, zz - 0.5 * DOCK_S, bw * DOCK_S, bd * DOCK_S)
		# a pallet cut to the piece's own footprint: a deck square and runner
		# blocks under every cell it covers
		var cells := []
		for c in L.shapes[i][0]:
			cells.append(Vector2(x + (c.x - mn.x) * DOCK_S, zz + (c.y - mn.y) * DOCK_S))
		dock_cells[i] = cells
		dock_cells0[i] = cells.duplicate()
		var pal := Node3D.new()
		dock_pallets[i] = pal
		pal.position.y = -1.36
		var deck_m := BoxMesh.new()
		var ds := DOCK_S
		deck_m.size = Vector3(1.0 * ds, 0.04, 1.0 * ds)
		var block_m := BoxMesh.new()
		block_m.size = Vector3(0.16 * ds, 0.08 * ds, 0.16 * ds)
		for cv in cells:
			var deck := MeshInstance3D.new()
			deck.mesh = deck_m
			deck.material_override = wood
			deck.position = Vector3(cv.x, 0.04 + 0.06 * ds, cv.y)
			pal.add_child(deck)
			for k in range(3):                       # three boards' worth of seams
				var seam := MeshInstance3D.new()
				var sm := BoxMesh.new()
				sm.size = Vector3(1.0 * ds, 0.002, 0.02)
				seam.mesh = sm
				seam.material_override = slat
				seam.position = Vector3(cv.x, 0.061 + 0.06 * ds, cv.y + (-0.33 + k * 0.33 + 0.165) * ds)
				pal.add_child(seam)
			for bx in [-0.38, 0.38]:
				for bz in [-0.38, 0.38]:
					var blk := MeshInstance3D.new()
					blk.mesh = block_m
					blk.material_override = slat
					blk.position = Vector3(cv.x + bx * ds, 0.04 * ds, cv.y + bz * ds)
					pal.add_child(blk)
		MeshMerge.merge(pal)
		static_root.add_child(pal)
	if dock_slots.is_empty():
		return
	dock_end = lay.end
	# painted loading bay under the pallets
	var bay := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(dock_wide - dock_x0 + 0.8, dock_end - z0 + 0.9)
	bay.mesh = pm
	bay.material_override = _mat(Color("#4a4742") if not night else Color("#2c2a27"))
	bay.position = Vector3((dock_x0 + dock_wide) * 0.5 - 0.5, -1.351, (z0 - 0.75 + dock_end) * 0.5)
	static_root.add_child(bay)
	bay_rect = Rect2(bay.position.x - pm.size.x * 0.5, bay.position.z - pm.size.y * 0.5, pm.size.x, pm.size.y)
	# a white box painted round the bay
	var paint := _mat(Color("#e8e2d2") if not night else Color("#9a968c"))
	for e in [[Vector2(pm.size.x + 0.1, 0.1), Vector3(0, 0, -pm.size.y * 0.5)], [Vector2(pm.size.x + 0.1, 0.1), Vector3(0, 0, pm.size.y * 0.5)],
			[Vector2(0.1, pm.size.y), Vector3(-pm.size.x * 0.5, 0, 0)], [Vector2(0.1, pm.size.y), Vector3(pm.size.x * 0.5, 0, 0)]]:
		var line := MeshInstance3D.new()
		var lm := PlaneMesh.new()
		lm.size = e[0]
		line.mesh = lm
		line.material_override = paint
		line.position = bay.position + e[1] + Vector3(0, 0.002, 0)
		static_root.add_child(line)


## Quarter turns about the centre of a piece's dock slot.
func _dock_turn(i: int, rot: int) -> Transform3D:
	var r: Rect2 = dock_rects[i]
	var ctr := Vector3(r.get_center().x, 0, r.get_center().y)
	return Transform3D(Basis(), ctr) * Transform3D(Basis(Vector3.UP, -rot * PI / 2), Vector3.ZERO) * Transform3D(Basis(), -ctr)


## Rest a docked piece (and its pallet) at `rot` quarter turns.
func set_dock_rot(i: int, rot: int) -> void:
	rot = posmod(rot, 4)
	if not dock_pallets.has(i) or int(dock_rot.get(i, 0)) == rot:
		return
	dock_rot[i] = rot
	var t := _dock_turn(i, rot)
	(dock_pallets[i] as Node3D).transform = Transform3D(Basis(), Vector3(0, -1.36, 0)) * t
	var cells := []
	for cv in dock_cells0[i]:
		var q: Vector3 = t * Vector3(cv.x, 0, cv.y)
		cells.append(Vector2(q.x, q.z))
	dock_cells[i] = cells


## The movable piece whose pallet is under the pointer, or -1.
func pick_dock(camera: Camera3D, screen: Vector2) -> int:
	if dock_slots.is_empty() or driving:
		return -1
	var from := camera.project_ray_origin(screen)
	var dir := camera.project_ray_normal(screen)
	if absf(dir.y) < 1e-4:
		return -1
	for y in [DOCK_Y + 0.6 * DOCK_S, DOCK_Y + 0.25 * DOCK_S, DOCK_Y]:
		var t: float = (y - from.y) / dir.y
		if t < 0:
			continue
		var hit: Vector3 = from + dir * t
		for i in dock_rects:
			if not (_docked.get(i, false) and piece_nodes[i].visible):
				continue
			for cv in dock_cells[i]:
				if absf(hit.x - cv.x) < 0.5 * DOCK_S + 0.1 and absf(hit.z - cv.y) < 0.5 * DOCK_S + 0.1:
					return i
	return -1


func _set_target(i: int, tf: Transform3D, on_dock: bool) -> void:
	var n: Node3D = piece_nodes[i]
	var was = _docked.get(i, null)
	_docked[i] = on_dock
	_targets[i] = tf
	if _editing and was != null and was != on_dock and not reduce_motion:
		_anims[i] = {"from": n.transform, "t": 0.0}
	if not _anims.has(i):
		n.transform = tf
		if on_dock and driving:
			n.transform = lorry_root.transform.affine_inverse() * tf


func _animate_dock(delta: float) -> void:
	for i in _anims.keys():
		var a: Dictionary = _anims[i]
		a.t = minf(1.0, float(a.t) + delta / 0.55)
		var e: float = a.t * a.t * (3.0 - 2.0 * a.t)
		var to: Transform3D = _targets[i]
		var tf: Transform3D = (a.from as Transform3D).interpolate_with(to, e)
		# lift it over the trailer wall on the way
		tf.origin.y += sin(e * PI) * 1.5
		piece_nodes[i].transform = tf
		if a.t >= 1.0:
			piece_nodes[i].transform = to
			_anims.erase(i)
	if driving:
		var inv := lorry_root.transform.affine_inverse()
		for i in _docked:
			if _docked[i] and not _anims.has(i):
				piece_nodes[i].transform = inv * (_targets[i] as Transform3D)


## Colour of a piece: its object's colour, else the usual crate tint.
func piece_col(i: int) -> Color:
	if i < objects.size() and not objects[i].is_empty():
		return objects[i].color
	return Style.piece_color(L.pieces[i], i)


## The piece's grid footprint as a glowing, see-through tile on the floor, with a bright
## edge round the outside, so an odd-shaped object still shows exactly which cells it fills.
func _holo(cells: Array, color: Color) -> Node3D:
	var n := Node3D.new()
	n.name = "holo"
	var glow := color.lightened(0.45)
	var fill := _mat(glow, 0.34, 0.6, true)
	var edge := _mat(glow, 0.95, 1.4, true)
	var wall := _mat(glow, 0.22, 0.8, true)
	var cellset := {}
	for c in cells:
		cellset[c] = true
	var plane := PlaneMesh.new()
	plane.size = Vector2(1.0, 1.0)
	for c in cells:
		var t := MeshInstance3D.new()
		t.mesh = plane
		t.material_override = fill
		t.position = Vector3(c.x, 0.025, c.y)
		n.add_child(t)
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if cellset.has(c + d):
				continue
			var e := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(0.08 if d.x != 0 else 1.04, 0.03, 1.04 if d.x != 0 else 0.08)
			e.mesh = bm
			e.material_override = edge
			e.position = Vector3(c.x + d.x * 0.48, 0.03, c.y + d.y * 0.48)
			n.add_child(e)
			# a low see-through glowing wall standing on that edge: the holographic outline
			var wl := MeshInstance3D.new()
			var wm := BoxMesh.new()
			wm.size = Vector3(0.015 if d.x != 0 else 1.0, 0.26, 1.0 if d.x != 0 else 0.015)
			wl.mesh = wm
			wl.material_override = wall
			wl.position = Vector3(c.x + d.x * 0.5, 0.16, c.y + d.y * 0.5)
			n.add_child(wl)
	_shadows(n, false)
	return n


const SPECIAL_UNITS := {
	"crate": "sp_tall", "tall": "sp_tall", "arrow": "sp_arrow", "phase": "sp_phase", "toggle": "sp_toggle",
	"wheel": "sp_wheel", "parcel": "sp_parcel", "crystal": "sp_crystal", "clock": "sp_clock",
	"magnet": "sp_magnet", "contraband": "sp_contraband",
}


const CONTRABAND := [["sp_contraband", "White powder"], ["sp_contraband_weed", "Weed"],
	["sp_contraband_pills", "Party pills"]]
var special_names := {}          # piece index -> display name (which stash a contraband piece is)
var _variety := 0                # per-load shuffle of contraband kinds



## The objective a special piece carries, {} for plain cargo:
## {color, verb, done_verb, hint}.
func objective_of(i: int) -> Dictionary:
	var piece: Dictionary = L.pieces[i]
	match piece.kind:
		"parcel":
			var bay := int(piece.deliver)
			return {"color": Style.OBJ_SCAN, "verb": "SCAN ME" + (" · BAY %d" % bay if bay > 0 else ""),
				"done_verb": "SCANNED" + (" · BAY %d" % bay if bay > 0 else ""),
				"hint": "Objective: an inspector must scan this parcel" + (" and it must finish on bay %d" % bay if bay > 0 else "") + "."}
		"contraband":
			return {"color": Style.OBJ_HIDE, "verb": "HIDE IT", "done_verb": "HIDE IT",
				"hint": "Objective: keep this out of every scanner, inspector and sniffer dog."}
		"crystal":
			return {"color": Style.OBJ_FRAGILE, "verb": "FRAGILE", "done_verb": "FRAGILE",
				"hint": "Objective: no inspector may bump or scan this lab."}
	return {}


## A floating tag over a piece with an objective: a coloured pill with the job
## to do, and a pulsing ring round its footprint so it stands out from plain cargo.
func _objective_marker(i: int, cells: Array, top: float, goal: Dictionary) -> Node3D:
	var n := Node3D.new()
	n.name = "objective"
	var ctr := Vector2.ZERO
	for c in cells:
		ctr += Vector2(c.x, c.y)
	ctr /= cells.size()
	# pick the cell nearest the middle so the tag sits on the piece itself
	var best: Vector2i = cells[0]
	for c in cells:
		if Vector2(c.x, c.y).distance_to(ctr) < Vector2(best.x, best.y).distance_to(ctr):
			best = c
	var tag := Node3D.new()
	tag.name = "tag"
	tag.position = Vector3(best.x, top + 0.75, best.y - 0.42)
	tag.scale = Vector3.ONE * 1.35
	n.add_child(tag)
	var text: String = goal.verb
	var pill := MeshInstance3D.new()
	pill.name = "pill"
	var q := QuadMesh.new()
	q.size = Vector2(0.085 * text.length() + 0.26, 0.34)
	pill.mesh = q
	var pm := StandardMaterial3D.new()
	pm.albedo_color = goal.color
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	pm.no_depth_test = true
	pm.render_priority = 10
	pill.material_override = pm
	pill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tag.add_child(pill)
	var lab := Label3D.new()
	lab.name = "label"
	lab.text = text
	Style.fonts()
	lab.font = Style.font_display_bold
	lab.font_size = 64
	lab.pixel_size = 0.0045
	lab.outline_size = 0
	lab.modulate = Color("#10141a")
	lab.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lab.no_depth_test = true
	lab.render_priority = 11
	tag.add_child(lab)
	# a small pointer under the pill, down to the piece
	var stem := MeshInstance3D.new()
	var sq := QuadMesh.new()
	sq.size = Vector2(0.05, 0.35)
	stem.mesh = sq
	stem.material_override = pm
	stem.position = Vector3(0, -0.34, 0)
	tag.add_child(stem)
	# pulsing outline ring a little proud of the footprint
	var ring := Node3D.new()
	ring.name = "ring"
	var rm := _mat(goal.color, 0.9, 2.0, true)
	var cellset := {}
	for c in cells:
		cellset[c] = true
	for c in cells:
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if cellset.has(c + d):
				continue
			var e := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(0.07 if d.x != 0 else 1.14, 0.04, 1.14 if d.x != 0 else 0.07)
			e.mesh = bm
			e.material_override = rm
			e.position = Vector3(c.x + d.x * 0.55, 0.04, c.y + d.y * 0.55)
			ring.add_child(e)
	n.add_child(ring)
	_shadows(n, false)
	n.set_meta("goal", goal)
	return n


## Keep objective tags current: a parcel's tag turns green once it is scanned.
func _update_objectives(s: Dictionary) -> void:
	var scanned: Array = s.get("scanned", [])
	for i in range(piece_nodes.size()):
		var m: Node3D = piece_nodes[i].get_node_or_null("objective")
		if m == null:
			continue
		var goal: Dictionary = m.get_meta("goal")
		var done: bool = L.pieces[i].kind == "parcel" and scanned.has(i)
		var lab: Label3D = m.get_node("tag/label")
		var pill: MeshInstance3D = m.get_node("tag/pill")
		lab.text = goal.done_verb if done else goal.verb
		(pill.material_override as StandardMaterial3D).albedo_color = Style.YARD_GREEN if done else goal.color
		(pill.mesh as QuadMesh).size.x = 0.085 * lab.text.length() + 0.26
		m.get_node("ring").visible = not done


func _animate_objectives() -> void:
	var pulse := 0.5 + 0.5 * sin(_time * 4.0)
	for i in range(piece_nodes.size()):
		var m: Node3D = piece_nodes[i].get_node_or_null("objective")
		if m == null or not piece_nodes[i].visible:
			continue
		var tag: Node3D = m.get_node("tag")
		tag.position.y = tag.get_meta("y0", tag.position.y)
		if not tag.has_meta("y0"):
			tag.set_meta("y0", tag.position.y)
		tag.position.y += sin(_time * 2.6 + i) * 0.06
		var ring: Node3D = m.get_node("ring")
		ring.scale = Vector3.ONE * (1.0 + 0.025 * pulse)

func _make_piece(i: int, ghost := false) -> Node3D:
	var piece: Dictionary = L.pieces[i]
	var root := Node3D.new()
	root.name = "piece_%d" % i
	var color := piece_col(i)
	var cells: Array = L.shapes[i][0]
	var body := Node3D.new()
	body.name = "body"
	root.add_child(body)
	var obj: Dictionary = objects[i] if i < objects.size() else {}
	if not obj.is_empty():
		if obj.has("id"):
			var m := _cargo_model(obj.id)
			m.transform = Cargo.model_transform(obj.fit)
			body.add_child(m)
		else:
			# odd shapes: cartons on a pallet in every cell
			for off in cells:
				var b := _cargo_model(Cargo.BOXES[absi(off.x * 7 + off.y * 3 + i) % Cargo.BOXES.size()])
				b.position = Vector3(off.x, 0, off.y)
				b.rotation.y = PI / 2 * ((off.x + off.y + i) % 4)
				body.add_child(b)
		if ghost:
			_override_all(root, _mat(color, 0.45, 0.4))
			_shadows(root, false)
		body.add_child(_holo(cells, color))
		return root
	# special cargo: one detailed unit per cell (and per layer for tall loads),
	# with the rule's tell on the lid; the glowing footprint ties the cells together
	var unit_name: String = SPECIAL_UNITS.get(piece.kind, "sp_tall")
	if piece.kind == "contraband":
		var v: int = posmod(i + _variety, CONTRABAND.size())
		unit_name = CONTRABAND[v][0]
		special_names[i] = CONTRABAND[v][1]
	var h := int(piece.height)
	var top := LAYER_H * h - 0.07
	for off in cells:
		for l in range(h):
			var unit := _cargo_model(unit_name if h == 1 or piece.kind != "crate" else "sp_tall")
			_tint(unit, color, "panel")
			unit.position = Vector3(off.x, l * LAYER_H, off.y)
			body.add_child(unit)
		match piece.kind:
			"arrow":
				var a := _cargo_model("sp_arrow_sign")
				a.name = "arrow"
				a.position = Vector3(off.x, top, off.y)
				a.rotation.y = -int(piece.dir) * PI / 2
				body.add_child(a)
			"phase":
				var d := _cargo_model("sp_phase_disc")
				d.position = Vector3(off.x, top, off.y)
				d.rotation.y = PI if int(piece.phase) != 0 else 0.0
				body.add_child(d)
			"parcel":
				if int(piece.deliver) > 0 and ghost:
					var tag := Label3D.new()
					tag.text = str(int(piece.deliver))
					tag.font_size = 110
					tag.pixel_size = 0.004
					tag.outline_size = 18
					tag.modulate = Style.AMBER
					tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
					tag.position = Vector3(off.x, top + 0.35, off.y)
					body.add_child(tag)
	var goal := objective_of(i)
	body.add_child(_holo(cells, goal.color if not goal.is_empty() else color))
	if not goal.is_empty() and not ghost:
		root.add_child(_objective_marker(i, cells, top, goal))
	if ghost:
		_override_all(root, _mat(color, 0.45, 0.4))
		_shadows(root, false)
	return root


func _build_inspectors() -> void:
	for k in range(L.inspectors.size()):
		var d: Dictionary = L.inspectors[k]
		var root := Node3D.new()
		var model := _model("inspector_" + str(d.name))
		model.name = "model"
		MeshMerge.merge(model)
		model.scale = Vector3.ONE * 1.25
		root.add_child(model)
		# facing marker: a small chevron on the floor in front
		var marker := MeshInstance3D.new()
		var pm := PrismMesh.new()
		pm.size = Vector3(0.28, 0.24, 0.04)
		marker.mesh = pm
		marker.rotation = Vector3(-PI / 2, 0, -PI / 2)
		marker.position = Vector3(0.42, 0.03, 0)
		marker.material_override = _mat(Style.INSPECTOR_COLORS.get(str(d.name), Style.AMBER), 1.0, 0.8, true)
		marker.name = "marker"
		root.add_child(marker)
		var tag := Label3D.new()
		tag.text = "ABCDEF"[k] if L.inspectors.size() > 1 else ""
		tag.font_size = 72
		tag.pixel_size = 0.004
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.position = Vector3(0, 1.9, 0)
		tag.outline_size = 14
		tag.modulate = Style.INSPECTOR_COLORS.get(str(d.name), Style.AMBER)
		root.add_child(tag)
		if str(d.name) == "dog":
			# the 3x3 the dog can smell, painted faintly on the floor around it
			var zone := MeshInstance3D.new()
			var zm := PlaneMesh.new()
			zm.size = Vector2(2.94, 2.94)
			zone.mesh = zm
			zone.material_override = _mat(Style.INSPECTOR_COLORS["dog"], 0.16, 0.3, true)
			zone.position = Vector3(0, 0.025, 0)
			zone.name = "sniff_zone"
			root.add_child(zone)
		insp_root.add_child(root)
		insp_nodes.append(root)


# --------------------------------------------------------------------------
# State display
# --------------------------------------------------------------------------

func _place_transform(i: int, p: Dictionary) -> Transform3D:
	# pieces are built from shape rotation 0; rotate around the origin cell then
	# offset so the normalised rotated shape lands at (x, y)
	var rot := posmod(int(p.rot), 4)
	var basis := Basis(Vector3.UP, -rot * PI / 2)
	var shape0: Array = L.shapes[i][0]
	# where does the rotated (unnormalised) shape put its min corner?
	var minx := 1 << 20
	var miny := 1 << 20
	for off in shape0:
		var v: Vector2i = off
		for _r in range(rot):
			v = Vector2i(-v.y, v.x)
		minx = mini(minx, v.x)
		miny = mini(miny, v.y)
	var origin := Vector3(int(p.x) - minx, 0, int(p.y) - miny)
	var c0 := Vector2i(int(p.x), int(p.y))
	var layer := int(p.get("layer", 0))
	var fh: int = L.fh(c0)
	origin.y = layer * LAYER_H if layer > 0 else 0.0
	if fh > 0 and layer == fh:
		origin.y = fh * LAYER_H
	return Transform3D(basis, origin)


## Show a snapshot exactly (no interpolation).
func show_snapshot(s: Dictionary) -> void:
	show_between(s, s, 1.0)


## Interpolate between two consecutive snapshots, t in 0..1.
func show_between(a: Dictionary, b: Dictionary, t: float) -> void:
	if int(a.get("shift", 0)) != int(b.get("shift", 0)):
		show_snapshot(b)  # a new shift starts afresh: no gliding back to the start
		return
	_update_objectives(b)
	var e := t * t * (3.0 - 2.0 * t)
	if not _editing:
		for i in _anims:
			piece_nodes[i].transform = _targets[i]
		_anims.clear()
	for i in range(L.pieces.size()):
		var n: Node3D = piece_nodes[i]
		var pb = b.place[i]
		if pb == null:
			if dock_slots.has(i) and i != held_piece:
				n.visible = true
				var dt: Transform3D = dock_slots[i]
				# cargo rests on the dock the way it was last turned; lifted, it
				# floats up and turns the way it will go in
				var rot: int = lifted_rot if i == lifted_piece else int(dock_rot.get(i, 0))
				if i == lifted_piece:
					dt.origin.y += 0.3
				if rot != 0:
					dt = _dock_turn(i, rot) * dt
				_set_target(i, dt, true)
				_set_ghostly(i, false)
			else:
				n.visible = false
				_docked.erase(i)
				_anims.erase(i)
			continue
		n.visible = true
		var pa = a.place[i] if a.place[i] != null else pb
		var ta := _place_transform(i, pa)
		var tb := _place_transform(i, pb)
		var tf := ta.interpolate_with(tb, e)
		if i == selected_piece:
			tf.origin.y += 0.08
		_set_target(i, tf, false)
		var solid: bool = b.solid[i] if e > 0.5 else a.solid[i]
		_set_ghostly(i, not solid)
	for k in range(insp_nodes.size()):
		var n: Node3D = insp_nodes[k]
		var ia: Dictionary = a.insp[k]
		var ib: Dictionary = b.insp[k]
		var gone: bool = ib.gone and (t >= 0.999 or ia.gone)
		n.visible = not gone
		var pa := Vector3(ia.x, int(ia.h) * LAYER_H, ia.y)
		var pb := Vector3(ib.x, int(ib.h) * LAYER_H, ib.y)
		var leaving: bool = ib.gone and not ia.gone
		if leaving:
			pb = pa.lerp(pb, 0.5)  # stop on the threshold, not past the trailer edge
		var pos := pa.lerp(pb, e)
		n.scale = Vector3.ONE * (lerpf(1.0, 0.05, smoothstep(0.55, 1.0, t)) if leaving and not reduce_motion else 1.0)
		if pa.distance_to(pb) > 0.01 and not reduce_motion:
			pos.y += sin(e * PI) * 0.18
		var ra := -int(ia.dir) * PI / 2
		var rb := -int(ib.dir) * PI / 2
		var dr := wrapf(rb - ra, -PI, PI)
		n.position = pos
		n.rotation.y = ra + dr * e
		var model: Node3D = n.get_node("model")
		model.position = Vector3.ZERO
		model.rotation = Vector3.ZERO
		# bump: lunge toward the blocked cell and back
		for ev in b.events:
			if int(ev.get("insp", -1)) == k and ev.type in ["bump", "arrow", "toggle", "clock", "crystal", "ledge"]:
				var to := Vector3(int(ev.at[0]), pb.y, int(ev.at[1])) - pb
				var amt := sin(t * PI) * (0.0 if reduce_motion else 0.28)
				model.position = n.basis.inverse() * (to.normalized() * amt) if to.length() > 0 else Vector3.ZERO
				model.rotation.z = -sin(t * PI * 2.0) * 0.15 if not reduce_motion else 0.0
			if int(ev.get("insp", -1)) == k and ev.type == "exit":
				model.scale = Vector3.ONE * 1.25 * (1.0 - 0.6 * e)
		if not ib.gone:
			model.scale = Vector3.ONE * 1.25
	# seals
	var stamped := {}
	for v in b.stamped:
		stamped[Vector2i(int(v[0]), int(v[1]))] = true
	for c in seal_nodes:
		var sn: Node3D = seal_nodes[c]
		var on := stamped.has(c)
		if not sn.has_meta("stamped") or sn.get_meta("stamped") != on:
			sn.set_meta("stamped", on)
			_tint(sn, Style.YARD_GREEN if on else Color("#c7262b"), "seal_red")
	# gates
	for c in gate_nodes:
		var g: Node3D = gate_nodes[c]
		var ga: bool = a.gates[L.param(c)]
		var gb: bool = b.gates[L.param(c)]
		var ya := -0.85 if ga else 0.0
		var yb := -0.85 if gb else 0.0
		g.position.y = lerpf(ya, yb, e)
		g.visible = g.position.y > -0.8
	# plates pressed
	for c in plate_nodes:
		var pressed := false
		for ib in b.insp:
			if not ib.gone and int(ib.x) == c.x and int(ib.y) == c.y:
				pressed = true
		for i in range(L.pieces.size()):
			var p = b.place[i]
			if p != null and b.solid[i] and L.cells_of(i, p).has(c) and int(p.get("layer", 0)) == 0:
				pressed = true
		plate_nodes[c].position.y = 0.0 if pressed else 0.02


func _set_ghostly(i: int, ghost: bool) -> void:
	var n: Node3D = piece_nodes[i]
	var body: Node3D = n.get_node("body")
	var want := "ghost" if ghost else "solid"
	if body.get_meta("look", "solid") == want:
		return
	body.set_meta("look", want)
	if ghost:
		_override_all(body, _mat(piece_col(i), 0.28, 0.3))
		_shadows(body, false)
	else:
		_override_all(body, null)
		_shadows(body, true)


## Editing view: placements per piece (null = in the hold), solid at clock 0.
func show_edit(place: Array, solid: Array) -> void:
	var insp := []
	for d in L.inspectors:
		insp.append({"x": d.at.x, "y": d.at.y, "h": L.fh(d.at), "dir": int(d.dir), "gone": false})
	var gates := []
	gates.resize(L.groups.size())
	gates.fill(false)
	var s := {"place": place, "solid": solid, "insp": insp, "events": [], "stamped": [], "gates": gates}
	_editing = true
	show_snapshot(s)
	_editing = false


# --------------------------------------------------------------------------
# Picking, ghost preview, highlights
# --------------------------------------------------------------------------

func pick(camera: Camera3D, screen: Vector2, edit_place: Array) -> Vector2i:
	var from := camera.project_ray_origin(screen)
	var dir := camera.project_ray_normal(screen)
	# test raised surfaces first so clicking the top of a stack picks it
	for layer in [2, 1, 0]:
		var y: float = float(layer) * LAYER_H
		if absf(dir.y) < 1e-4:
			continue
		var t: float = (y - from.y) / dir.y
		if t < 0:
			continue
		var hit: Vector3 = from + dir * t
		var c := Vector2i(roundi(hit.x), roundi(hit.z))
		if not L.in_bounds(c):
			continue
		if layer == 0:
			return c
		if surface_height(c, edit_place) >= layer:
			return c
	return Vector2i(-1, -1)


func surface_height(c: Vector2i, edit_place: Array) -> int:
	var hgt: int = L.fh(c)
	for i in range(edit_place.size()):
		var p = edit_place[i]
		if p == null:
			continue
		if L.cells_of(i, p).has(c):
			hgt = maxi(hgt, int(p.get("layer", 0)) + int(L.pieces[i].height))
	return hgt


func show_hover(c: Vector2i, layer := 0) -> void:
	if c.x < 0:
		hover_mesh.visible = false
		return
	hover_mesh.visible = true
	hover_mesh.position = Vector3(c.x, layer * LAYER_H + 0.03, c.y)


## Glowing tiles on top of the loaded piece whose tools are showing.
func show_focus(cells: Array, layer: int) -> void:
	for c in focus_root.get_children():
		c.queue_free()
	if cells.is_empty():
		return
	var pm := PlaneMesh.new()
	pm.size = Vector2(0.9, 0.9)
	var mat := _mat(Style.AMBER, 0.45, 0.6, true)
	for c in cells:
		var m := MeshInstance3D.new()
		m.mesh = pm
		m.material_override = mat
		m.position = Vector3(c.x, (layer + 1) * LAYER_H + 0.03, c.y)
		focus_root.add_child(m)


func clear_ghost() -> void:
	for c in ghost_root.get_children():
		c.queue_free()


func show_ghost(i: int, place: Dictionary, valid: bool) -> void:
	clear_ghost()
	var n := _make_piece(i, true)
	n.transform = _place_transform(i, place)
	n.position.y += 0.06
	if not valid:
		_override_all(n, _mat(Style.YARD_RED, 0.5, 0.6))
	ghost_root.add_child(n)


func set_selected(i: int) -> void:
	selected_piece = i


# --------------------------------------------------------------------------
# Effects
# --------------------------------------------------------------------------

func play_events(s: Dictionary) -> void:
	for ev in s.events:
		match ev.type:
			"scan":
				_scan_beam(ev)
			"stamp":
				_burst(Vector3(int(ev.at[0]), 0.1, int(ev.at[1])), Style.YARD_GREEN, 18)
			"crystal":
				_burst(Vector3(int(ev.at[0]), 0.5, int(ev.at[1])), Color("#8ee8e0"), 40)
			"caught", "sniffed":
				_burst(Vector3(int(ev.at[0]), 0.8, int(ev.at[1])), Color("#e0443a"), 36)
			"parcel":
				_burst(Vector3(int(ev.at[0]), 0.6, int(ev.at[1])), Style.AMBER, 16)
			"exit":
				_burst(Vector3(int(ev.at[0]), 0.4, int(ev.at[1])), Style.AMBER, 12)
			"toggle", "arrow", "clock":
				_burst(Vector3(int(ev.at[0]), 0.7, int(ev.at[1])), Color.WHITE, 8)


func _scan_beam(ev: Dictionary) -> void:
	var k := int(ev.insp)
	if k < 0 or k >= insp_nodes.size():
		return
	var start: Vector3 = insp_nodes[k].position + Vector3(0, 0.55, 0)
	var end := Vector3(int(ev.end[0]), start.y, int(ev.end[1]))
	var beam := MeshInstance3D.new()
	var bm := BoxMesh.new()
	var len := start.distance_to(end) - 0.4
	bm.size = Vector3(maxf(len, 0.1), 0.06, 0.06)
	beam.mesh = bm
	beam.material_override = _mat(Style.YARD_CYAN, 0.8, 3.0, true)
	beam.position = (start + end) * 0.5
	beam.look_at_from_position(beam.position, end, Vector3.UP)
	beam.rotate_object_local(Vector3.UP, PI / 2)
	fx_root.add_child(beam)
	var tw := create_tween()
	tw.tween_property(beam, "scale", Vector3(1, 0.1, 0.1), 0.45).set_delay(0.2)
	tw.tween_callback(beam.queue_free)


func _burst(at: Vector3, color: Color, amount: int) -> void:
	if reduce_motion:
		amount = maxi(4, amount / 4)
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.amount = amount
	p.lifetime = 0.7
	p.explosiveness = 0.95
	p.direction = Vector3.UP
	p.spread = 70.0
	p.initial_velocity_min = 1.5
	p.initial_velocity_max = 3.0
	p.gravity = Vector3(0, -7, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.0
	var m := BoxMesh.new()
	m.size = Vector3(0.07, 0.07, 0.07)
	p.mesh = m
	p.material_override = _mat(color, 1.0, 1.5)
	p.position = at
	fx_root.add_child(p)
	p.emitting = true
	get_tree().create_timer(1.2).timeout.connect(p.queue_free)


func celebrate() -> void:
	for i in range(5):
		var c: Color = [Style.AMBER, Style.YARD_GREEN, Style.YARD_CYAN, Style.YARD_RED, Color.WHITE][i]
		_burst(center() + Vector3(randf_range(-1.5, 1.5), 1.5, randf_range(-1.5, 1.5)), c, 30)


## Dotted trail of the cells each inspector visited up to snapshot index.
func show_trail(history: Array, upto: int, enabled: bool) -> void:
	for c in trail_root.get_children():
		c.queue_free()
	if not enabled:
		return
	for k in range(L.inspectors.size()):
		var col: Color = Style.INSPECTOR_COLORS.get(str(L.inspectors[k].name), Style.AMBER)
		var prev := Vector3.INF
		var cur_shift := int(history[mini(upto, history.size() - 1)].get("shift", 0))
		for s in range(0, mini(upto + 1, history.size())):
			if int(history[s].get("shift", 0)) != cur_shift:
				continue  # each shift draws only its own route
			var a: Dictionary = history[s].insp[k]
			var p := Vector3(a.x, int(a.h) * LAYER_H + 0.04, a.y)
			if prev != Vector3.INF and prev.distance_to(p) > 0.01:
				for f in [0.25, 0.5, 0.75]:
					var dot := MeshInstance3D.new()
					var cm := CylinderMesh.new()
					cm.top_radius = 0.045
					cm.bottom_radius = 0.045
					cm.height = 0.02
					dot.mesh = cm
					dot.material_override = _mat(col, 0.85, 0.5, true)
					dot.position = prev.lerp(p, f)
					trail_root.add_child(dot)
			prev = p


## The lorry drives into the yard and pulls up, nose dipping as it brakes.
## Where the lorry is on its way in or out. Tweens drive these; _process copies
## them onto the lorry and counter-moves the dock cargo in the same frame, so
## the cargo on the floor stays dead still while the lorry rolls past it.
var drive_offset := Vector3.ZERO
var drive_tilt := 0.0


func drive_in(duration := 2.4) -> void:
	if reduce_motion or lorry_root == null:
		return
	driving = true
	var start := Vector3(L.w + 26.0, 0, 0)
	drive_offset = start
	drive_tilt = 0.0
	_place_lorry()
	_start_smoke()
	if _drive_tween:
		_drive_tween.kill()
	_drive_tween = create_tween()
	_drive_tween.tween_property(self, "drive_offset", Vector3.ZERO, duration).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	# brake: pitch the whole lorry forward a touch, then settle
	_drive_tween.tween_property(self, "drive_tilt", 0.012, 0.12).set_ease(Tween.EASE_OUT)
	_drive_tween.tween_property(self, "drive_tilt", 0.0, 0.35).set_trans(Tween.TRANS_SINE)
	_drive_tween.tween_callback(_drive_done)


func _start_smoke() -> void:
	_smoke = CPUParticles3D.new()
	_smoke.amount = 40
	_smoke.lifetime = 1.4
	_smoke.local_coords = false
	_smoke.direction = Vector3(0.2, 1, 0)
	_smoke.spread = 25.0
	_smoke.gravity = Vector3(0, 0.6, 0)
	_smoke.initial_velocity_min = 0.6
	_smoke.initial_velocity_max = 1.1
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.4))
	sc.add_point(Vector2(1, 1.6))
	_smoke.scale_amount_curve = sc
	var g := Gradient.new()
	g.set_color(0, Color(0.55, 0.55, 0.58, 0.55))
	g.set_color(1, Color(0.6, 0.6, 0.62, 0.0))
	_smoke.color_ramp = g
	var puff := SphereMesh.new()
	puff.radius = 0.14
	puff.height = 0.28
	var pm := StandardMaterial3D.new()
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pm.vertex_color_use_as_albedo = true
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	puff.material = pm
	_smoke.mesh = puff
	var box := inner_box()
	# top of the exhaust stack on the new cab model
	_smoke.position = Vector3(box.position.x - 2.6 + 0.72, -1.35 + 2.85, (box.position.y + box.end.y - 1) * 0.5 - 0.95)
	lorry_root.add_child(_smoke)


## The cleared lorry pulls away, the way it faces, and off the yard; on_done runs
## once it is gone. The next shipment's lorry then rolls in from the other side.
func drive_out(on_done: Callable, duration := 2.2) -> void:
	finish_drive()
	if reduce_motion or lorry_root == null:
		on_done.call()
		return
	leaving = true
	_start_smoke()
	if _drive_tween:
		_drive_tween.kill()
	_drive_tween = create_tween()
	# take up the load: squat back a touch, then accelerate away
	drive_offset = Vector3.ZERO
	drive_tilt = 0.0
	_drive_tween.tween_property(self, "drive_tilt", -0.012, 0.25).set_trans(Tween.TRANS_SINE)
	_drive_tween.tween_property(self, "drive_offset", Vector3(-(L.w + 34.0), 0, 0), duration).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_drive_tween.parallel().tween_property(self, "drive_tilt", 0.0, 0.6).set_trans(Tween.TRANS_SINE)
	_drive_tween.tween_callback(func():
		leaving = false
		on_done.call())


func finish_drive() -> void:
	if not driving:
		return
	if _drive_tween:
		_drive_tween.kill()
	drive_offset = Vector3.ZERO
	drive_tilt = 0.0
	lorry_root.position = Vector3.ZERO
	lorry_root.rotation = Vector3.ZERO
	_drive_done()


## Put the lorry where the drive has got to, with a little engine rumble.
func _place_lorry() -> void:
	var t := absf(drive_offset.x) + (3.0 if leaving else 0.0)
	lorry_root.position = drive_offset + Vector3(0, absf(sin(_time * 22.0)) * 0.012 * clampf(t / 6.0, 0.0, 1.0), 0)
	lorry_root.rotation = Vector3(0, 0, drive_tilt)


func _drive_done() -> void:
	driving = false
	for i in _docked:
		if _docked[i] and not _anims.has(i):
			piece_nodes[i].transform = _targets[i]
	if _smoke and is_instance_valid(_smoke):
		_smoke.emitting = false
		var s := _smoke
		get_tree().create_timer(1.6).timeout.connect(func(): if is_instance_valid(s): s.queue_free())
	_smoke = null


func _process(delta: float) -> void:
	_time += delta
	if driving or leaving:
		_place_lorry()
	_animate_dock(delta)
	if reduce_motion:
		return
	_animate_objectives()
	for k in range(insp_nodes.size()):
		var marker: Node3D = insp_nodes[k].get_node_or_null("marker")
		if marker:
			marker.position.x = 0.42 + sin(_time * 4.0) * 0.03
	if hover_mesh and hover_mesh.visible:
		hover_mesh.material_override.albedo_color.a = 0.25 + 0.12 * sin(_time * 5.0)
