extends Usable
## This house in miniature. The front opens.

func setup() -> void:
	hold = 1.6
	Pickup.inside(self, "back_key", Vector3(0.08, 0.1, 0.12), "dollhouse_open", Vector3(0, 30, 0))
	hit_open()

func hit_open() -> void:
	enable_hit(not Game.flag("dollhouse_open"))

func restore() -> void:
	part("front").rotation.y = -1.9 if Game.flag("dollhouse_open") else 0.0
	hit_open()

func prompt() -> String:
	return "" if Game.flag("dollhouse_open") else "Open the dolls' house (hold)"

func use(_p: Player) -> void:
	Game.set_flag("dollhouse_open")
	create_tween().tween_property(part("front"), "rotation:y", -1.9, 1.2)
	Sfx.at("creak", global_position)
	hit_open()
	Game.say.emit("Four dolls at the table. One of them is new, and it is wearing my coat.")
