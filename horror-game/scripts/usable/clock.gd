extends Usable
## The hall clock. It needs its long hand, then the time from the newspaper.

const PIVOT := Vector3(0, 1.74, 0.16)
var face: Node3D

func setup() -> void:
	face = Models.make("clock_face")
	add_child(face)
	face.position = PIVOT
	Pickup.inside(self, "cellar_key", Vector3(0, 0.95, hit_at.z + hit_size.z / 2 + 0.02), "clock_done", Vector3(90, 0, 0))

func restore() -> void:
	show_time(Game.flag("clock_time", [3, 0]))

func on_change() -> void:
	restore()

func show_time(t: Array) -> void:
	face.find_child("minute").visible = Game.where("minute_hand") == "used"
	face.find_child("minute").rotation.z = -TAU * t[1] / 60.0
	face.find_child("hour").rotation.z = -TAU * (fmod(t[0], 12) + t[1] / 60.0) / 12.0

func prompt() -> String:
	if Game.flag("clock_done"):
		return ""
	return "Set the clock" if Game.where("minute_hand") == "used" else "Fit the hand" if Game.has("minute_hand") else "Look at the clock"

func use(_p: Player) -> void:
	if Game.where("minute_hand") != "used":
		if spend("minute_hand", "The long hand is missing. He won't have it wound."):
			Sfx.at("fuse", global_position)
			show_time(Game.flag("clock_time", [3, 0]))
		return
	UI.puzzle("clock", self)

func set_time(h: int, m: int) -> bool:
	Game.set_flag("clock_time", [h, m])
	show_time([h, m])
	Sfx.at("dial", global_position, 4)
	if h % 12 == int(Game.state.codes.clock[0]) % 12 and m == int(Game.state.codes.clock[1]):
		Game.set_flag("clock_done")
		Sfx.at("chime", global_position, 6, 1.0, 40)
		Game.noise(global_position, 15.0)
		Game.say.emit("Something dropped inside the case.")
		return true
	return false
