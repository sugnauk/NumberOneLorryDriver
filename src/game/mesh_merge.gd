class_name MeshMerge
## Bakes the static meshes under a node into one mesh per material, so a
## yard full of little props costs a handful of draw calls instead of
## hundreds. Phones and browsers are limited far more by draw calls than by
## triangles, so this is most of the frame rate on the web build.


## Merges every visible MeshInstance3D under `root` (except those under a
## node in `skip`) into new MeshInstance3Ds parented to `root`. The originals
## keep their nodes but lose their meshes. Returns how many surfaces merged.
static func merge(root: Node3D, skip: Array = []) -> int:
	var groups := {}   # key -> {mat, shadow, v, n, uv, c, idx}
	var merged := 0
	var skipped := {}
	for s in skip:
		if is_instance_valid(s) and s is Node:
			skipped[s] = true
	var found: Array = []
	_collect(root, Transform3D.IDENTITY, skipped, found, true)
	for entry in found:
		var mi: MeshInstance3D = entry[0]
		var xf: Transform3D = entry[1]
		var mesh: Mesh = mi.mesh
		var nb := xf.basis.inverse().transposed()
		for si in range(mesh.get_surface_count()):
			var mat := _mat_of(mi, si)
			var arr: Array = mesh.surface_get_arrays(si)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			if verts.is_empty():
				continue
			# plain coloured materials share one group: their colour goes into the vertices
			var tint := Color.WHITE
			var vc_used := true
			var vc_srgb := true
			var key: String
			if mat == null:
				key = "none"
			elif _plain(mat):
				var bm: BaseMaterial3D = mat
				tint = bm.albedo_color
				vc_used = bm.vertex_color_use_as_albedo
				vc_srgb = bm.vertex_color_is_srgb
				key = _signature(bm)
			else:
				key = "m%d" % mat.get_instance_id()
				vc_used = false
			key += "|%d" % mi.cast_shadow
			if not groups.has(key):
				groups[key] = {"mat": _shared(mat) if mat != null and _plain(mat) else mat, "shadow": mi.cast_shadow, "v": PackedVector3Array(), "n": PackedVector3Array(),
						"uv": PackedVector2Array(), "c": PackedColorArray(), "idx": PackedInt32Array()}
			var g: Dictionary = groups[key]
			var base: int = (g.v as PackedVector3Array).size()
			var norms = arr[Mesh.ARRAY_NORMAL]
			var uvs = arr[Mesh.ARRAY_TEX_UV]
			var cols = arr[Mesh.ARRAY_COLOR]
			var v: PackedVector3Array = g.v
			var n: PackedVector3Array = g.n
			var uv: PackedVector2Array = g.uv
			var c: PackedColorArray = g.c
			for k in range(verts.size()):
				v.append(xf * verts[k])
				n.append((nb * (norms[k] as Vector3)).normalized() if norms != null and k < norms.size() else Vector3.UP)
				uv.append(uvs[k] if uvs != null and k < uvs.size() else Vector2.ZERO)
				var col: Color = cols[k] if vc_used and cols != null and k < cols.size() else Color.WHITE
				if vc_used and not vc_srgb:
					col = col.linear_to_srgb()
				c.append(col * tint)
			var idx: PackedInt32Array = g.idx
			var ind = arr[Mesh.ARRAY_INDEX]
			var flip := xf.basis.determinant() < 0.0
			if ind != null and ind.size() > 0:
				for k in range(0, ind.size() - 2, 3):
					if flip:
						idx.append_array([base + ind[k], base + ind[k + 2], base + ind[k + 1]])
					else:
						idx.append_array([base + ind[k], base + ind[k + 1], base + ind[k + 2]])
			else:
				for k in range(0, verts.size() - 2, 3):
					if flip:
						idx.append_array([base + k, base + k + 2, base + k + 1])
					else:
						idx.append_array([base + k, base + k + 1, base + k + 2])
			g.v = v
			g.n = n
			g.uv = uv
			g.c = c
			g.idx = idx
			merged += 1
	for entry in found:
		(entry[0] as MeshInstance3D).mesh = null
		(entry[0] as MeshInstance3D).material_override = null
	for key in groups:
		var g: Dictionary = groups[key]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = g.v
		arrays[Mesh.ARRAY_NORMAL] = g.n
		arrays[Mesh.ARRAY_TEX_UV] = g.uv
		arrays[Mesh.ARRAY_COLOR] = g.c
		arrays[Mesh.ARRAY_INDEX] = g.idx
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		if g.mat:
			am.surface_set_material(0, g.mat)
		var out := MeshInstance3D.new()
		out.name = "merged"
		out.mesh = am
		out.cast_shadow = g.shadow
		root.add_child(out)
	return merged


static func _mat_of(mi: MeshInstance3D, si: int) -> Material:
	var mat: Material = mi.material_override
	if mat == null:
		mat = mi.get_surface_override_material(si)
	if mat == null:
		mat = mi.mesh.surface_get_material(si)
	return mat


## Only meshes whose every surface can be baked are taken; the rest stay as they are.
static func _mergeable(mi: MeshInstance3D) -> bool:
	var mesh: Mesh = mi.mesh
	for si in range(mesh.get_surface_count()):
		if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(si) != Mesh.PRIMITIVE_TRIANGLES:
			return false
		var mat := _mat_of(mi, si)
		if mat == null:
			continue
		if not (mat is BaseMaterial3D):
			return false
		var bm: BaseMaterial3D = mat
		if bm.normal_enabled or bm.billboard_mode != BaseMaterial3D.BILLBOARD_DISABLED or bm.next_pass != null:
			return false
	return true


## An untextured material whose look is just its settings.
static func _plain(mat: Material) -> bool:
	if not (mat is StandardMaterial3D):
		return false
	var bm: StandardMaterial3D = mat
	return bm.albedo_texture == null and bm.emission_texture == null and bm.roughness_texture == null \
			and bm.metallic_texture == null and bm.next_pass == null and bm.detail_enabled == false
			


static func _signature(bm: BaseMaterial3D) -> String:
	var em := bm.emission * bm.emission_energy_multiplier if bm.emission_enabled else Color.BLACK
	return "p|%d|%d|%d|%d|%.2f|%.2f|%.2f|%s|%d|%d|%d" % [bm.transparency, int(bm.no_depth_test), bm.shading_mode, bm.cull_mode, snappedf(bm.roughness, 0.1),
			snappedf(bm.metallic, 0.25), 0.5, em.to_html(false),
			int(bm.rim_enabled), int(bm.clearcoat_enabled), bm.diffuse_mode]


static var _cache := {}


## One material per signature, coloured by the vertices.
static func _shared(mat: Material) -> Material:
	var key := _signature(mat as BaseMaterial3D)
	if _cache.has(key) and is_instance_valid(_cache[key]):
		return _cache[key]
	var m: StandardMaterial3D = (mat as StandardMaterial3D).duplicate()
	m.albedo_color = Color.WHITE
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	_cache[key] = m
	return m


static func _collect(node: Node, xf: Transform3D, skipped: Dictionary, out: Array, top: bool) -> void:
	for ch in node.get_children():
		if skipped.has(ch) or not (ch is Node3D) or not (ch as Node3D).visible:
			continue
		var cx: Transform3D = xf * (ch as Node3D).transform
		if ch is MeshInstance3D:
			var mi: MeshInstance3D = ch
			if mi.mesh != null and mi.skin == null:
				if mi.material_overlay == null and mi.visibility_range_end == 0.0 and mi.transparency == 0.0 and mi.get_script() == null and _mergeable(mi):
					out.append([mi, cx])
		_collect(ch, cx, skipped, out, false)
