extends Usable

func setup() -> void:
	hit.queue_free()               # only the cupboard doors, so things on the shelf can be picked up
	hit = make_hit(Vector3(hit_size.x, 0.88, hit_size.z), Vector3(0, 0.44, hit_at.z))
	Pickup.inside(self, "office_key", Vector3(0.25, 0.97, 0.12), "sideboard_open", Vector3(0, 70, 0))

func restore() -> void:
	enable_hit(not Game.flag("sideboard_open"))

func prompt() -> String:
	return "" if Game.flag("sideboard_open") else "Open the sideboard"

func use(_p: Player) -> void:
	if not Game.flag("seating_done"):
		Sfx.at("door_locked", global_position, -8)
		Game.say.emit("Locked, no keyhole. Carved along the top: A FAMILY SITS TOGETHER, EACH IN THEIR PLACE.")
		return
	Sfx.at("drawer", global_position)
	Game.set_flag("sideboard_open")
	enable_hit(false)
