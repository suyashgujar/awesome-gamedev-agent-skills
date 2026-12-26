extends Usable

func prompt() -> String:
	return "" if Game.flag("torch") else "Open my suitcase"

func use(_p: Player) -> void:
	Game.set_flag("torch")
	Sfx.at("drawer", global_position, -6)
	Game.toast.emit("Torch")
	if Settings.at("tips"):
		Game.say.emit("My torch. Press F to use it.")
