extends Usable
## The desk bell. Loud, and he always comes.

func prompt() -> String:
	return "Ring the bell"

func use(_p: Player) -> void:
	Sfx.at("bell", global_position, 2, 1.0, 40)
	Game.noise(global_position, 20.0, false)
	Game.flag_changed.emit("bell_rung")
