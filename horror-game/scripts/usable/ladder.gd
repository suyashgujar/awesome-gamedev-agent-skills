extends Usable
## Between the landing and the attic. The hatch has a small lock.

func setup() -> void:
	if hit == null or id == "ladder_down":
		make_hit(Vector3(0.9, 0.3, 0.9), Vector3(0, 0.1, 0))

func prompt() -> String:
	if id == "ladder_down":
		return "Climb down"
	return "Climb up" if Game.flag("attic_open") else "Unlock the hatch" if Game.has("attic_key") else "Try the hatch"

func use(p: Player) -> void:
	if id == "ladder_up" and not Game.flag("attic_open"):
		if not spend("attic_key", "The attic hatch is locked. A small brass lock, very clean."):
			Sfx.at("door_locked", global_position + Vector3.UP * 2, -6)
			return
		Sfx.at("unlock", global_position + Vector3.UP * 2)
		Game.set_flag("attic_open")
	if Game.in_hand() in ["battery", "petrol"]:
		Game.say.emit("I need both hands for the ladder.")
		return
	p.frozen = true
	p.away = true
	await UI.fade(1.0, 0.4)
	Sfx.at("creak", global_position, -6)
	Game.noise(global_position, 4.0)
	if id == "ladder_up":
		p.place(Vector3(9.3, 6.15, 7.4), 0)
	else:
		p.place(Vector3(8.4, 3.25, 11.2), 90)
	await UI.fade(0.0, 0.4)
	p.frozen = false
	p.away = false
