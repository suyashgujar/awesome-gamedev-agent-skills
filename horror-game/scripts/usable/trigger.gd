class_name Trigger extends Usable
## A one-off thing to use, placed by a scene.

signal used
var text := ""
var size := Vector3.ONE

func setup() -> void:
	hit = make_hit(size, Vector3.ZERO)

func prompt() -> String:
	return text

func use(_p: Player) -> void:
	used.emit()
