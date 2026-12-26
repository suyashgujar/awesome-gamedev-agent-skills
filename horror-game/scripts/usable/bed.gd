extends Usable
## The bed in Room 3. Only the first evening ends here.

func setup() -> void:
	hit = make_hit(Vector3(1.5, 0.3, 2.0), Vector3(0, 0, 0))

func restore() -> void:
	enable_hit(Game.flag("may_sleep"))

func on_change() -> void:
	restore()

func prompt() -> String:
	return "Go to sleep" if Game.flag("may_sleep") else ""

func use(_p: Player) -> void:
	Game.set_flag("may_sleep", false)
	Game.flag_changed.emit("slept")
