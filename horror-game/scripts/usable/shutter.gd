extends Usable

func prompt() -> String:
	return "Garage door"

func use(_p: Player) -> void:
	if Game.flag("power"):
		Game.say.emit("The motor hums. It will open when I'm in the car. No sooner, he'll hear it.")
	else:
		Game.say.emit("Too heavy to lift. It has a motor, and the motor is dead.")
