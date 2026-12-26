extends Usable
## His car, laid up for the winter. Battery, petrol, key, and power for the garage door.

func prompt() -> String:
	if Game.has("battery"): return "Fit the battery"
	if Game.has("petrol"): return "Fill the tank"
	return "Start the car" if ready_to_go() else "Look at the car"

func ready_to_go() -> bool:
	return Game.flag("car_battery") and Game.flag("car_petrol") and Game.has("car_key") and Game.flag("power")

func use(_p: Player) -> void:
	if Game.has("battery"):
		Game.use_up("battery")
		Game.set_flag("car_battery")
		Sfx.at("fuse", global_position)
	elif Game.has("petrol"):
		Game.use_up("petrol")
		Game.set_flag("car_petrol")
		Sfx.at("pour", global_position)
		Game.noise(global_position, 5.0)
	elif ready_to_go():
		get_tree().get_first_node_in_group("director").ending("car")
		return
	else:
		var need := []
		if not Game.flag("car_battery"): need.append("a battery")
		if not Game.flag("car_petrol"): need.append("petrol")
		if not Game.has("car_key"): need.append("the key")
		if not Game.flag("power"): need.append("power for the garage door")
		Game.set_flag("read_car_note")
		Game.say.emit("It needs %s." % ", ".join(need))
	if ready_to_go():
		Game.set_flag("car_ready")
		Game.say.emit("That's everything. He will hear the engine. I only get one go.")
