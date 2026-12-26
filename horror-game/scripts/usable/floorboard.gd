extends Usable
## The loose board under the window in Room 3.

func setup() -> void:
	hold = 1.5
	hit = make_hit(Vector3(1.0, 0.12, 0.35), Vector3(0, 0.05, 0))
	Pickup.inside(self, "room3_key", Vector3(0, 0.03, 0), "floorboard_up", Vector3(0, 80, 0))

func restore() -> void:
	part("board").rotation.z = 0.9 if Game.flag("floorboard_up") else 0.0
	enable_hit(not Game.flag("floorboard_up"))

func prompt() -> String:
	return "" if Game.flag("floorboard_up") else "Lift the loose board (hold)"

func use(_p: Player) -> void:
	Game.set_flag("floorboard_up")
	enable_hit(false)
	create_tween().tween_property(part("board"), "rotation:z", 0.9, 0.6)
	Sfx.at("creak", global_position)
	Game.noise(global_position, 3.0)
	Game.say.emit("A key, wrapped in a child's drawing. I put it here. When I was seven.")
