class_name PellKey extends Usable
## The car key in Pell's cardigan pocket. Only while he sleeps.

var pell: Pell

func setup() -> void:
	hold = 2.2
	hit = make_hit(Vector3(0.9, 1.5, 0.9), Vector3(0, 0.75, 0.1))
	hit.collision_layer = 0

func _process(_dt: float) -> void:
	enable_hit(pell.state == Pell.ASLEEP and Game.where("car_key") == "")

func prompt() -> String:
	return "Take the key from his pocket (hold)" if pell.state == Pell.ASLEEP and Game.where("car_key") == "" else ""

func use(_p: Player) -> void:
	Game.put("car_key", "pocket")
	Game.set_flag("car_key_taken")
	Game.toast.emit("Car key")
	Sfx.at("key", global_position, -10)
	Game.say.emit("He is still humming, very quietly, in his sleep.")
