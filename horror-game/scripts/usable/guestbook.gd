extends Usable

func prompt() -> String:
	return "Sign the guest book" if Game.flag("may_sign") and not Game.flag("signed") else "Read the guest book"

func use(_p: Player) -> void:
	Sfx.ui("paper", -8)
	if Game.flag("may_sign") and not Game.flag("signed"):
		Game.set_flag("signed")
		Sfx.ui("type", -4)
		return
	if not Game.flag("sealed") and not Game.flag("night_walk"):
		Game.say.emit("Names, dates. Nobody seems to have stayed longer than a night.")
		return
	Game.read_note("guestbook")
	UI.read("guestbook")
