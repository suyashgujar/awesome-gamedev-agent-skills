extends Usable
## Furniture to search. Items hidden here have the place "in:<id>".

func setup() -> void:
	hold = 1.3
	if hit == null:            # a drawer that is part of something bigger
		hit = make_hit(Vector3(1.2, 0.75, 0.3), Vector3(0, 0.45, 0.25))

func found() -> Array:
	return Game.state.where.keys().filter(func(i: String) -> bool: return Game.state.where[i] == "in:" + id)

func prompt() -> String:
	return "" if Game.flag("searched_" + id) else cfg.get("label", "Search") + " (hold)"

func hold_step(p: Player, t: float) -> void:
	if t < 0.05 and not get_meta("rustling", false):
		set_meta("rustling", true)
		Sfx.at("drawer", aim_point(), -9)
		Sfx.at("search", aim_point(), -12)
		Game.noise(aim_point(), 2.0 if p.crouching else 3.5)
		get_tree().create_timer(1.6).timeout.connect(func() -> void: set_meta("rustling", false))

func use(_p: Player) -> void:
	var got := found()
	Game.set_flag("searched_" + id)
	for i: String in got:
		Game.put(i, "pocket")
		Game.toast.emit(Data.ITEMS[i][0])
		Sfx.ui("pickup", -4)
	if got.is_empty():
		Game.say.emit(Data.EMPTY_FINDS[hash(id) % Data.EMPTY_FINDS.size()])
