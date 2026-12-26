extends Usable
## Five notes from the music box open the panel. Every note carries through the house.

var _last: Array[int] = []

func setup() -> void:
	Pickup.inside(self, "attic_key", Vector3(0.45, 1.24, 0.0), "piano_done", Vector3(0, 40, 0))

func restore() -> void:
	part("panel").rotation.x = 1.4 if Game.flag("piano_done") else 0.0

func prompt() -> String:
	return "Play the piano"

func use(_p: Player) -> void:
	UI.puzzle("piano", self)

func play(n: int) -> bool:
	Sfx.at("piano", global_position + Vector3.UP, 4, pow(2.0, [0, 2, 4, 5, 7, 9, 11][n] / 12.0), 45)
	Game.noise(global_position, 13.0)
	_last.append(n)
	if _last.size() > 5:
		_last.pop_front()
	var want: Array = Game.state.codes.melody.map(func(v: float) -> int: return int(v))
	if not Game.flag("piano_done") and _last == Array(want, TYPE_INT, "", null):
		Game.set_flag("piano_done")
		create_tween().tween_property(part("panel"), "rotation:x", 1.4, 0.8)
		Sfx.at("drawer", global_position)
		Game.say.emit("A panel fell open on top of the piano.")
		return true
	return false
