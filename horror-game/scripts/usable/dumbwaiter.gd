extends Usable
## A small lift between the kitchen and the nursery. One person, folded up.

func prompt() -> String:
	return "Climb in" if Game.flag("power") else "Try the hatch"

func use(p: Player) -> void:
	if not Game.flag("power"):
		Sfx.at("switch", aim_point())
		Game.say.emit("No power. It is big enough for a person, if they fold up.")
		return
	if Game.in_hand() in ["battery", "petrol"]:
		Game.say.emit("Not with this in my arms.")
		return
	p.frozen = true
	p.away = true
	create_tween().tween_property(part("hatch"), "position:y", part("hatch").position.y + 0.55, 0.5)
	await UI.fade(1.0, 0.6)
	Sfx.at("lift", global_position, 2)
	Game.noise(global_position, 7.0)
	await get_tree().create_timer(4.2 if not Game.has_meta("fast") else 0.1).timeout
	part("hatch").position.y -= 0.55
	var other: Usable = get_parent().get_node("lift_u" if cfg.dest == "U" else "lift_g")
	p.place(other.to_global(Vector3(0, 0.05, 1.15)), other.rotation_degrees.y + 180)
	if cfg.dest == "U" and not Game.flag("nursery_seen"):
		Game.set_flag("nursery_seen")
		Game.say.emit("Two small beds, still made. The door is bolted on this side.")
	await UI.fade(0.0, 0.6)
	p.frozen = false
	p.away = false
