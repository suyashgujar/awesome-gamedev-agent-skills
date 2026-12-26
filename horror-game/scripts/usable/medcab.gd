extends Usable

func setup() -> void:
	Pickup.inside(self, "sedative", Vector3(0.05, 0.31, 0.0), "medcab_open")

func restore() -> void:
	part("door").rotation.y = -1.8 if Game.flag("medcab_open") else 0.0
	enable_hit(not Game.flag("medcab_open"))

func prompt() -> String:
	return "" if Game.flag("medcab_open") else "Unlock" if Game.has("cabinet_key") else "Open the cabinet"

func use(_p: Player) -> void:
	if spend("cabinet_key", "Locked. A tiny keyhole. A dozen guests' toothbrushes in the glass beside it."):
		Game.set_flag("medcab_open")
		enable_hit(false)
		create_tween().tween_property(part("door"), "rotation:y", -1.8, 0.8)
		Sfx.at("unlock", global_position, -4)
		Game.noise(global_position, 3.0)
