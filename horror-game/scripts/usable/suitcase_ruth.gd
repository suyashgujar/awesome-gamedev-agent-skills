extends Usable
## The case R. Harrow hid in 1998.

func setup() -> void:
	hold = 1.6
	Pickup.inside(self, "room2_key", Vector3(0.12, hit_size.y + 0.01, 0.05), "ruth_done", Vector3(0, 60, 0))

func prompt() -> String:
	return "Read the letter" if Game.flag("ruth_done") else "Open the suitcase (hold)"

func on_change() -> void:
	hold = 0.0 if Game.flag("ruth_done") else 1.6

func restore() -> void:
	on_change()

func use(_p: Player) -> void:
	if not Game.flag("ruth_done"):
		Sfx.at("drawer", global_position)
	Game.set_flag("ruth_done")
	Game.read_note("ruth_letter")
	UI.read("ruth_letter")
