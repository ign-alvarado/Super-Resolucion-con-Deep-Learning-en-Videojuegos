extends Node
class_name CaptureManager

signal listo

var domos: Array = []
var dome_index := 0

func _ready() -> void:
	domos = get_tree().get_nodes_in_group("captura_domo")
	print("Cúpulas encontradas: ", domos.size())
	listo.emit()

func get_dome_actual() -> DomeGizmo:
	return domos[dome_index]

func avanzar_dome() -> bool:
	dome_index += 1
	if dome_index >= domos.size():
		return false
	return true
