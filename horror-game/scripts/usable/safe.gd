extends Usable
## Three numbers, oldest first.

func setup() -> void:
	Pickup.inside(self, "front_key", Vector3(0, 0.33, 0.1), "safe_done", Vector3(0, 25, 0))

func restore() -> void:
	part("door").rotation.y = -1.9 if Game.flag("safe_done") else 0.0
	enable_hit(not Game.flag("safe_done"))

func prompt() -> String:
	return "" if Game.flag("safe_done") else "Try the safe"

func use(_p: Player) -> void:
	UI.puzzle("safe", self)

func enter(n: Array) -> bool:
	if n == Game.state.codes.ages.map(func(v: float) -> int: return int(v)):
		Game.set_flag("safe_done")
		enable_hit(false)
		create_tween().tween_property(part("door"), "rotation:y", -1.9, 1.4)
		Sfx.at("safe_open", global_position)
		Game.noise(global_position, 6.0)
		return true
	Sfx.at("door_locked", global_position, -6)
	Game.noise(global_position, 4.0)
	return false
