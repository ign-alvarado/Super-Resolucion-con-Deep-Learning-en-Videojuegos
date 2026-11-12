extends Camera3D

@export var capture_manager: CaptureManager
@export var cam_taa: Camera3D
@export var cam_gt: Camera3D
@export var monitor: TextureRect
@export var es_escena_evaluacion: bool = false
@export var frames_calentamiento_taa: int = 24
@export var panel_escena: Control
@export var input_escena: LineEdit
@export var boton_confirmar: Button

func halton(index: int, base: int) -> float:
	var result := 0.0
	var f := 1.0
	var i := index
	while i > 0:
		f /= float(base)
		result += f * (i % base)
		i = int(i / base)
	return result

var num_phases := 4
var frame_index := 1
var dome_index := 0
var posicion_global := 1
var world_units_per_pixel := 0.0
var base_dir := ""
var numero_escena := 1

func _ready() -> void:
	monitor.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	current = true
	var viewport_height := get_viewport().get_visible_rect().size.y
	world_units_per_pixel = size / viewport_height
	var subcarpeta := "Evaluacion" if es_escena_evaluacion else "Entrenamiento"
	base_dir = "C:/Capturas Godot/%s" % subcarpeta
	boton_confirmar.pressed.connect(_on_confirmar_escena)

func _on_confirmar_escena() -> void:
	numero_escena = int(input_escena.text)
	panel_escena.visible = false
	await get_tree().process_frame
	get_tree().paused = true
	Engine.time_scale = 0.0001
	_ejecutar_captura_completa()

func _ejecutar_captura_completa() -> void:
	await _move_to_dome_position(dome_index)
	while true:
		frame_index = 1
		while frame_index <= num_phases:
			_apply_jitter()
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			_capture()
			frame_index += 1

		dome_index += 1
		posicion_global += 1
		if dome_index >= capture_manager.get_dome_actual().num_positions:
			dome_index = 0
			if not capture_manager.avanzar_dome():
				print("Captura completa: todas las cúpulas procesadas.")
				get_tree().paused = false
				Engine.time_scale = 1.0
				get_tree().quit()
				return
		await _move_to_dome_position(dome_index)

func _move_to_dome_position(idx: int) -> void:
	var dome_actual := capture_manager.get_dome_actual()
	global_position = dome_actual.get_dome_position(idx, dome_actual.num_positions)
	look_at(dome_actual.global_position, Vector3.UP)

	_sincronizar_camara(cam_taa)
	_sincronizar_camara(cam_gt)

	print("Cúpula ", capture_manager.dome_index, " | posición global ", posicion_global, " | cámara: ", global_position)
	if es_escena_evaluacion:
		await _capturar_taa_y_gt()
	else:
		await _capturar_gt_entrenamiento()

func _sincronizar_camara(cam: Camera3D) -> void:
	cam.global_transform = global_transform
	cam.projection = Camera3D.PROJECTION_FRUSTUM
	cam.size = size
	cam.near = near
	cam.far = far
	cam.frustum_offset = Vector2.ZERO

func _carpeta_dome() -> String:
	var dome_actual := capture_manager.get_dome_actual()
	var carpeta := "%s/%02d/%s" % [base_dir, numero_escena, dome_actual.name]
	DirAccess.make_dir_recursive_absolute(carpeta)
	return carpeta

func _prefijo_archivo() -> String:
	if es_escena_evaluacion:
		return "eval_escena%d_posicion_%d" % [numero_escena, posicion_global]
	else:
		return "train_escena%02d_posicion%02d" % [numero_escena, posicion_global]

func _capturar_gt_entrenamiento() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var img_gt := cam_gt.get_viewport().get_texture().get_image()
	var carpeta := _carpeta_dome()
	img_gt.save_png("%s/%s_gt.png" % [carpeta, _prefijo_archivo()])
	print("Guardado GT entrenamiento: ", _prefijo_archivo())

func _capturar_taa_y_gt() -> void:
	var carpeta := _carpeta_dome()
	var prefijo := _prefijo_archivo()

	_mostrar_en_pantalla(cam_taa.get_viewport())
	for i in range(frames_calentamiento_taa):
		await get_tree().process_frame
	var img_taa := cam_taa.get_viewport().get_texture().get_image()
	img_taa.save_png("%s/%s_taa540p.png" % [carpeta, prefijo])

	_mostrar_en_pantalla(cam_gt.get_viewport())
	await get_tree().process_frame
	await get_tree().process_frame
	var img_gt := cam_gt.get_viewport().get_texture().get_image()
	img_gt.save_png("%s/%s_gt.png" % [carpeta, prefijo])

	print("Guardado baseline TAA + GT para: ", prefijo)
	_mostrar_en_pantalla(get_viewport())

func _apply_jitter() -> void:
	var hx := halton(frame_index, 2)
	var hy := halton(frame_index, 3)
	var offset_px := Vector2(hx - 0.5, hy - 0.5)
	frustum_offset = Vector2(offset_px.x * -1.0, offset_px.y * 1.0) * world_units_per_pixel

func _capture() -> void:
	var img := get_viewport().get_texture().get_image()
	var carpeta := _carpeta_dome()
	var prefijo := _prefijo_archivo()
	img.save_png("%s/%s_frame%d.png" % [carpeta, prefijo, frame_index])
	print("Guardado: ", prefijo, "_frame", frame_index)
	_mostrar_en_pantalla(get_viewport())

func _mostrar_en_pantalla(vp: Viewport) -> void:
	monitor.texture = vp.get_texture()
