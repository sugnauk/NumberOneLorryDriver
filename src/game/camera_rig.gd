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
var _yaw := deg_to_rad(45.0)
var _pitch := deg_to_rad(-35.0)
var _size := 10.0

signal view_changed


func _ready() -> void:
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.1
	cam.far = 200.0
	add_child(cam)
	_apply(1.0)


func frame(center: Vector3, w: int, h: int, viewport_aspect: float) -> void:
	target = center
	pan = Vector3.ZERO
	# fit the board diagonal; ortho size is the vertical extent
	var diag := sqrt(float(w * w + h * h))
	base_size = maxf(diag * 0.78, (diag * 1.25) / maxf(viewport_aspect, 0.6)) + 1.0
	zoom = 1.0
	_apply(1.0)


func want_yaw() -> float:
	return deg_to_rad(45.0 + 90.0 * yaw_index) if not top_down else deg_to_rad(90.0 * yaw_index)


func want_pitch() -> float:
	return deg_to_rad(-89.0) if top_down else deg_to_rad(-35.0)


func rotate_view(step: int) -> void:
	yaw_index = posmod(yaw_index + step, 4)
	view_changed.emit()


func toggle_top_down() -> void:
	top_down = not top_down
	view_changed.emit()


func zoom_by(f: float) -> void:
	zoom = clampf(zoom * f, 0.45, 1.8)


func _process(delta: float) -> void:
	_apply(1.0 - exp(-delta * 9.0))


func _apply(k: float) -> void:
	if cam == null:
		return
	var wy := want_yaw()
	_yaw += wrapf(wy - _yaw, -PI, PI) * k
	_pitch = lerpf(_pitch, want_pitch(), k)
	_size = lerpf(_size, base_size * zoom, k)
	cam.size = _size
	var dir := Vector3(sin(_yaw) * cos(_pitch), -sin(_pitch), cos(_yaw) * cos(_pitch))
	var focus := target + pan
	cam.position = focus + dir * 40.0
	cam.look_at(focus, Vector3.UP if not top_down or absf(_pitch) < deg_to_rad(88.5) else Vector3(-sin(_yaw), 0, -cos(_yaw)))


## Which board side faces the viewer (for lowering near walls): 0 E,1 S,2 W,3 N
func near_sides() -> Array:
	match yaw_index:
		0: return [0, 1]
		1: return [0, 3]
		2: return [2, 3]
		_: return [1, 2]
