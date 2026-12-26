extends Usable
## Three missing fuses, six switches and a main fuse that only takes so much.

var on := [true, false, true, false, true, false]

func restore() -> void:
	on = Game.flag("switches", on).duplicate()

func fitted() -> int:
	return ["fuse_a", "fuse_b", "fuse_c"].filter(func(f: String) -> bool: return Game.where(f) == "used").size()

func prompt() -> String:
	return "Fuse board"

func use(_p: Player) -> void:
	for f: String in ["fuse_a", "fuse_b", "fuse_c"]:
		if Game.has(f):
			Game.use_up(f)
			Sfx.at("fuse", global_position)
			Game.toast.emit("Fuse fitted, %d of 3" % fitted())
	UI.puzzle("fusebox", self)

func flip(i: int) -> void:
	on[i] = not on[i]
	Game.set_flag("switches", on.duplicate())
	Sfx.at("switch", global_position)
	if Game.flag("power"):            # power only stays while the right circuits are on
		Game.set_flag("power", false)

## Returns what happened, for the screen to show.
func throw_main() -> String:
	if fitted() < 3:
		Sfx.at("switch", global_position)
		return "Nothing. %d of the 3 fuses are missing." % (3 - fitted())
	if Rules.fuse_load(on) > Rules.MAIN_LOAD:
		Sfx.at("trip", global_position, 4, 1.0, 40)
		Game.noise(global_position, 16.0)
		return "It trips with a bang. Too much at once."
	if not Rules.NEEDED.all(func(i: int) -> bool: return on[i]):
		Sfx.at("switch", global_position)
		return "It holds, but some things I need are still off."
	Sfx.at("power_on", global_position, 2)
	Game.set_flag("power")
	Game.noise(global_position, 7.0)
	return "It holds. Dumbwaiter, garage and attic have power."
