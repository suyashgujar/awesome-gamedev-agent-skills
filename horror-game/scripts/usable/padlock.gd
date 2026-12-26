extends Usable
## Four number wheels on the shed.

func restore() -> void:
	visible = not Game.flag("shed_open")
	enable_hit(visible)

func prompt() -> String:
	return "" if Game.flag("shed_open") else "Set the numbers"

func use(_p: Player) -> void:
	UI.puzzle("padlock", self)

func enter(n: Array) -> bool:
	Sfx.at("dial", global_position)
	if n != Game.state.codes.shed.map(func(v: float) -> int: return int(v)):
		return false
	Game.set_flag("open_shed")
	Game.set_flag("shed_open")
	Sfx.at("unlock", global_position)
	restore()
	return true
