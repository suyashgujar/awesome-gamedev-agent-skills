extends Usable
## Something hangs at the bottom of the rope.

func setup() -> void:
	hit = make_hit(Vector3(1.9, 1.6, 1.9), Vector3(0, 0.8, 0))
	Pickup.inside(self, "cell_key", Vector3(0, 1.02, 0.78), "well_done", Vector3(0, 90, 0))
	_update()

func _update() -> void:
	part("handle").visible = Game.where("winch_handle") == "used"
	hold = 4.0 if Game.where("winch_handle") == "used" else 0.0
	enable_hit(not Game.flag("well_done"))

func restore() -> void:
	_update()

func on_change() -> void:
	_update()

func prompt() -> String:
	if Game.flag("well_done"):
		return ""
	return "Wind the rope up (hold)" if Game.where("winch_handle") == "used" else "Fit the handle" if Game.has("winch_handle") else "Look down the well"

func hold_step(_p: Player, t: float) -> void:
	part("handle").rotation.x = t * 14.0
	part("drum").rotation.x = t * 14.0
	if int(t * 2.0) != get_meta("half", -1):
		set_meta("half", int(t * 2.0))
		Sfx.at("winch", global_position, 2, 1.0, 35)
		Game.noise(global_position, 13.0)

func use(_p: Player) -> void:
	if Game.where("winch_handle") != "used":
		if spend("winch_handle", "The rope is tied to something down there. The winch has no handle."):
			Sfx.at("fuse", global_position)
		return
	Game.set_flag("well_done")
	Sfx.at("splash", global_position)
	Game.say.emit("A bucket, and in the bucket, a rusted key.")
