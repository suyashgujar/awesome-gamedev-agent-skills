extends Usable
## Pell's tray. He drinks from it every few minutes.

func prompt() -> String:
	return "Add the sleeping drops" if Game.has("sedative") else "Look at the tray"

func use(_p: Player) -> void:
	if Game.flag("tea_drugged"):
		Game.say.emit("Now I wait for him to have his tea.")
	elif Game.has("sedative"):
		Game.use_up("sedative")
		Game.set_flag("tea_drugged")
		Sfx.at("sip", global_position, -6)
		Game.say.emit("All of it. He takes his cup to the parlour.")
	else:
		Game.say.emit("One cup, still warm. He has it in the parlour, always.")
