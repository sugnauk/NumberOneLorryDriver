extends Node3D
## Orthographic diorama camera: isometric by default, optional top-down view,
## 90-degree view rotation, zoom and pan. All moves are eased.

var cam: Camera3D
var target := Vector3.ZERO
var yaw_index := 0          # 0..3, quarter turns
var top_down := false
var zoom := 1.0
var base_size := 10.0
var pan := Vector3.ZERO
var spin_yaw := 0.0          # extra turn for showcase sweeps (radians)
var ease_rate := 9.0         # how quickly the camera follows; lower for slow glides
## The solving view looks down at 86 degrees, almost straight down, so
## the grid reads cleanly while cargo keeps a hint of its sides.
const TOP_PITCH := -86.0
const ISO_PITCH := -35.0
## While `steer` is on, the camera's angles follow steer_yaw / steer_pitch
## exactly (a scripted move such as the level-opening sweep).
var steer := false
var steer_yaw := 0.0
var steer_pitch := 0.0
var _yaw := deg_to_rad(45.0)
var _pitch := deg_to_rad(-35.0)
var _size := 10.0
## Fraction of the viewport the board should fill, and where (0..1 rect).
## Lets compact layouts frame the board in the space the panels leave free.
var view_rect := Rect2(0, 0, 1, 1)

signal view_changed


func _ready() -> void:
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.1
	cam.far = 200.0
	add_child(cam)
	_apply(1.0)


var _fw := 8
var _fh := 8
var fit := AABB()           # when set, the camera fits this box from whatever angle it looks


## Fit a box (the lorry and its dock) on screen; zoom 1.0 is "fitted".
func frame_box(box: AABB) -> void:
	fit = box
	target = box.get_center()
	target.y = -1.36 + 0.6
	pan = Vector3.ZERO
	zoom = 1.0
	_size = fit_size(_yaw, _pitch)
	_apply(1.0)


## Glide to frame a different box (pan reset, zoom `z`; below 1 crops the
## box's empty corners), easing from the
## current view rather than jumping.
func focus_box(box: AABB, z := 1.0) -> void:
	fit = box
	target = box.get_center()
	target.y = -1.36 + 0.6
	pan = Vector3.ZERO
	zoom = z


## Ortho height needed to show the whole fit box at this yaw and pitch in the free part of the screen.
func fit_size(yaw: float, pitch: float) -> float:
	var dir := Vector3(sin(yaw) * cos(pitch), -sin(pitch), cos(yaw) * cos(pitch))
	var up := Vector3.UP if absf(pitch) < deg_to_rad(88.5) else Vector3(-sin(yaw), 0, -cos(yaw))
	var right := up.cross(dir).normalized()
	var upv := dir.cross(right).normalized()
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for i in range(8):
		var p := fit.position + fit.size * Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1) - target
		var q := Vector2(p.dot(right), p.dot(upv))
		lo = Vector2(minf(lo.x, q.x), minf(lo.y, q.y))
		hi = Vector2(maxf(hi.x, q.x), maxf(hi.y, q.y))
	var ext := Vector2(maxf(absf(lo.x), absf(hi.x)), maxf(absf(lo.y), absf(hi.y))) * 2.0
	var vp := cam.get_viewport().get_visible_rect().size if cam and cam.is_inside_tree() else Vector2(16, 9)
	var ra := (vp.x * view_rect.size.x) / maxf(1.0, vp.y * view_rect.size.y)
	return maxf(ext.y, ext.x / maxf(ra, 0.2)) * 1.02 + 0.15


func frame(center: Vector3, w: int, h: int, viewport_aspect: float) -> void:
	fit = AABB()
	_fw = w
	_fh = h
	target = center
	pan = Vector3.ZERO
	# fit the board diagonal; ortho size is the vertical extent
	var diag := sqrt(float(w * w + h * h))
	base_size = maxf(diag * 0.78, (diag * 1.25) / maxf(viewport_aspect, 0.6)) + 1.0
	zoom = 1.0
	_apply(1.0)


func want_yaw() -> float:
	return (deg_to_rad(45.0 + 90.0 * yaw_index) if not top_down else deg_to_rad(90.0 * yaw_index)) + spin_yaw


## Seen from straight above, the framed area just fits the free part of the screen.
func top_size() -> float:
	var ww := float(_fw if yaw_index % 2 == 0 else _fh)
	var hh := float(_fh if yaw_index % 2 == 0 else _fw)
	var vp := cam.get_viewport().get_visible_rect().size if cam and cam.is_inside_tree() else Vector2(16, 9)
	var ra := (vp.x * view_rect.size.x) / maxf(1.0, vp.y * view_rect.size.y)
	return maxf(hh * 1.05 + 2.0, (ww + 5.0) / maxf(ra, 0.2))


func want_pitch() -> float:
	return deg_to_rad(TOP_PITCH) if top_down else deg_to_rad(ISO_PITCH)


func rotate_view(step: int) -> void:
	yaw_index = posmod(yaw_index + step, 4)
	view_changed.emit()


func toggle_top_down() -> void:
	top_down = not top_down
	view_changed.emit()


func zoom_by(f: float) -> void:
	zoom = clampf(zoom * f, 0.45, 1.8)


func _process(delta: float) -> void:
	_apply(1.0 - exp(-delta * ease_rate))


func _apply(k: float) -> void:
	if cam == null:
		return
	if steer:
		_yaw = steer_yaw
		_pitch = steer_pitch
	else:
		var wy := want_yaw()
		_yaw += wrapf(wy - _yaw, -PI, PI) * k
		_pitch = lerpf(_pitch, want_pitch(), k)
	var want := base_size
	if fit.size != Vector3.ZERO:
		want = fit_size(_yaw, _pitch)
	elif top_down:
		want = top_size()
	_size = lerpf(_size, want * zoom, k)
	cam.size = _size / maxf(view_rect.size.y, 0.2)
	var dir := Vector3(sin(_yaw) * cos(_pitch), -sin(_pitch), cos(_yaw) * cos(_pitch))
	var focus := target + pan
	cam.position = focus + dir * 40.0
	cam.look_at(focus, Vector3.UP if not top_down or absf(_pitch) < deg_to_rad(88.5) else Vector3(-sin(_yaw), 0, -cos(_yaw)))
	# shift the camera so the focus sits in the middle of view_rect
	var off := view_rect.get_center() - Vector2(0.5, 0.5)
	if off != Vector2.ZERO:
		var vp := cam.get_viewport().get_visible_rect().size if cam.is_inside_tree() else Vector2(16, 9)
		var aspect := vp.x / maxf(vp.y, 1.0)
		var b := cam.global_transform.basis
		cam.position += -b.x * off.x * cam.size * aspect + b.y * off.y * cam.size


## Pan by a screen-space drag of `delta` pixels in a viewport `vp_h` tall.
func pan_pixels(delta: Vector2, vp_h: float) -> void:
	if cam == null:
		return
	var wpp := cam.size / maxf(vp_h, 1.0)
	var b := cam.global_transform.basis
	pan += (-b.x * delta.x + b.y * delta.y) * wpp
	var lim := base_size
	if pan.length() > lim:
		pan = pan.normalized() * lim


## Which board side faces the viewer (for lowering near walls): 0 E,1 S,2 W,3 N
func near_sides() -> Array:
	match yaw_index:
		0: return [0, 1]
		1: return [0, 3]
		2: return [2, 3]
		_: return [1, 2]
