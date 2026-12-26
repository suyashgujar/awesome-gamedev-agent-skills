extends Usable
## The boiler. Three wheels, three linked gauges, all needles to green.

var turns := [0, 0, 0]

func setup() -> void:
	make_hit(Vector3(2.0, 1.3, 0.3), Vector3(0, 1.3, 0.12))

func restore() -> void:
	turns = Game.flag("valve_turns", [0, 0, 0]).map(func(v: float) -> int: return int(v))
	_show(0.0)

func on_change() -> void:
	part("wheel2").visible = Game.where("valve_wheel") == "used"

func _show(t := 0.4) -> void:
	on_change()
	var g := Rules.gauges(turns)
	for i in 3:
		part("mark%d" % i).rotation.z = _angle(int(Game.state.codes.valves[i]))
		var needle := part("needle%d" % i)
		if t == 0.0:
			needle.rotation.z = _angle(g[i])
		else:
			create_tween().tween_property(needle, "rotation:z", _angle(g[i]), t).set_trans(Tween.TRANS_BACK)

func _angle(v: int) -> float:
	return deg_to_rad(110.0 - v * 55.0)

func prompt() -> String:
	if Game.flag("steam_off"):
		return ""
	return "Boiler wheels" if Game.where("valve_wheel") == "used" else "Fit the wheel" if Game.has("valve_wheel") else "Look at the gauges"

func use(_p: Player) -> void:
	if Game.where("valve_wheel") != "used":
		if spend("valve_wheel", "One of the three wheels is gone. It won't work without it."):
			Sfx.at("fuse", global_position)
			on_change()
		return
	UI.puzzle("valves", self)

func turn(i: int) -> bool:
	turns[i] = (turns[i] + 1) % 5
	Game.set_flag("valve_turns", turns.duplicate())
	create_tween().tween_property(part("wheel%d" % i), "rotation:z", part("wheel%d" % i).rotation.z - 1.2, 0.5)
	_show()
	Sfx.at("valve", global_position)
	Game.noise(global_position, 6.0)
	var want: Array = Game.state.codes.valves.map(func(v: float) -> int: return int(v))
	if Rules.gauges(turns) == want:
		Game.set_flag("steam_off")
		Sfx.at("steam_stop", global_position)
		Game.say.emit("The hissing next door dies away.")
		return true
	return false
