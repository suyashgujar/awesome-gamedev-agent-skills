extends Usable
## Plays the five notes. The dancer points at a letter for each one.

var playing := false

func restore() -> void:
	part("crank").visible = Game.where("crank") == "used"
	part("lid").rotation.x = -1.8 if Game.where("crank") == "used" else 0.0

func on_change() -> void:
	restore()

func prompt() -> String:
	return "" if playing else "Turn the crank" if Game.where("crank") == "used" else "Fit the crank" if Game.has("crank") else "Open the music box"

func use(_p: Player) -> void:
	if Game.where("crank") != "used":
		if spend("crank", "Clara's name on the lid. There is a square hole where a crank should go."):
			Sfx.at("fuse", global_position)
		return
	playing = true
	Game.noise(global_position, 8.0)
	var names := []
	for n: float in Game.state.codes.melody:
		if not is_inside_tree():
			return
		names.append(Rules.NOTES[int(n)])
		Sfx.at("musicbox", global_position, 0, pow(2.0, [0, 2, 4, 5, 7, 9, 11][int(n)] / 12.0))
		create_tween().tween_property(part("dancer"), "rotation:y", TAU * int(n) / 7.0, 0.3)
		create_tween().tween_property(part("crank"), "rotation:x", part("crank").rotation.x + 2.0, 0.6)
		Game.say.emit("The dancer points to:   " + "   ".join(names))
		await get_tree().create_timer(0.95).timeout
	Game.set_flag("melody_known")
	playing = false
