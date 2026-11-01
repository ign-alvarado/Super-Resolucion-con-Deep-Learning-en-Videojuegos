@tool
extends Node3D
class_name DomeGizmo

@export var radius: float = 6.0:
	set(value):
		radius = value
		_actualizar_visual()

@export var num_positions: int = 8:
	set(value):
		num_positions = value
		_actualizar_visual()

var _sphere_preview: MeshInstance3D
var _points_preview: MultiMeshInstance3D

func _ready() -> void:
	add_to_group("captura_domo")
	_crear_visuales()
	_actualizar_visual()

	if not Engine.is_editor_hint():
		visible = false

func _crear_visuales() -> void:
	_sphere_preview = get_node_or_null("SpherePreview")
	_points_preview = get_node_or_null("PointsPreview")

	if _sphere_preview and _points_preview:
		# Asegura que la malla no sea un recurso compartido con otra cúpula copiada
		if _sphere_preview.mesh:
			_sphere_preview.mesh = _sphere_preview.mesh.duplicate()
		if _points_preview.multimesh:
			_points_preview.multimesh = _points_preview.multimesh.duplicate()
			_points_preview.multimesh.mesh = _points_preview.multimesh.mesh.duplicate()
		return

	_sphere_preview = MeshInstance3D.new()
	_sphere_preview.name = "SpherePreview"
	var sphere := SphereMesh.new()
	_sphere_preview.mesh = sphere
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.3, 0.7, 1.0, 0.15)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_sphere_preview.material_override = mat
	add_child(_sphere_preview)
	_sphere_preview.set_meta("_edit_lock_", true)
	if Engine.is_editor_hint():
		_sphere_preview.owner = get_tree().edited_scene_root

	_points_preview = MultiMeshInstance3D.new()
	_points_preview.name = "PointsPreview"
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var point_mesh := SphereMesh.new()
	point_mesh.radius = 0.15
	point_mesh.height = 0.3
	mm.mesh = point_mesh
	_points_preview.multimesh = mm
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(1.0, 0.4, 0.1)
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_points_preview.material_override = pmat
	add_child(_points_preview)
	_points_preview.set_meta("_edit_lock_", true)
	if Engine.is_editor_hint():
		_points_preview.owner = get_tree().edited_scene_root

func _actualizar_visual() -> void:
	if not _sphere_preview:
		return
	if scale != Vector3.ONE:
		scale = Vector3.ONE
	_sphere_preview.mesh.radius = radius
	_sphere_preview.mesh.height = radius * 2.0
	_points_preview.multimesh.instance_count = num_positions
	for i in range(num_positions):
		var t := Transform3D()
		t.origin = local_dome_point(i, num_positions) * radius
		_points_preview.multimesh.set_instance_transform(i, t)

func fibonacci_dome_point(i: int, n: int) -> Vector3:
	var golden_angle := PI * (3.0 - sqrt(5.0))
	var y := (float(i) + 0.5) / float(n)
	var radius_at_y := sqrt(max(0.0, 1.0 - y * y))
	var theta := golden_angle * float(i)
	return Vector3(cos(theta) * radius_at_y, y, sin(theta) * radius_at_y)

func get_dome_position(i: int, n: int) -> Vector3:
	var local_point := local_dome_point(i, n) * radius
	return global_position + global_transform.basis * local_point
	
func local_dome_point(i: int, n: int) -> Vector3:
	if n == 1:
		return Vector3(0, 0, 1)  # posición fija normalizada: al frente del centro, sobre el ecuador
	return fibonacci_dome_point(i, n)
