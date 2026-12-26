extends Usable
## The dining table: Clara's diary says who sits where.

const RIGHT := ["pell", "card_clara", "card_thomas", "card_edith"]      # by seat number
const AT := [Vector3(0.95, 0, 0), Vector3(0, 0, -0.38), Vector3(0, 0, 0.38), Vector3(-0.95, 0, 0)]
var _cards: Array[Node3D] = []

func setup() -> void:
	hit = make_hit(Vector3(2.2, 0.16, 1.0), Vector3(0, 0.05, 0))
	for i in 4:
		var s := Models.make("place_setting")
		add_child(s)
		s.position = AT[i]
		s.rotation.y = atan2(AT[i].x, AT[i].z)
		var c := Models.make("place_card")
		add_child(c)
		c.position = AT[i] * 0.72
		c.rotation.y = atan2(AT[i].x, AT[i].z)
		_cards.append(c)

func seats() -> Array:
	return Game.flag("seats", ["pell", "", "", ""]).duplicate()

func restore() -> void:
	on_change()

func on_change() -> void:
	var s := seats()
	for i in 4:
		_cards[i].visible = s[i] != ""

func prompt() -> String:
	return "" if Game.flag("seating_done") else "Look at the table"

func use(_p: Player) -> void:
	UI.puzzle("seating", self)

## Lays the next card you hold at this seat, or picks up the one lying there.
func swap(i: int) -> bool:
	if i == 0:
		return false
	var s := seats()
	var held: Array = Game.pockets().filter(func(c: String) -> bool: return c.begins_with("card_"))
	held.sort()
	var order := [""] + ["card_clara", "card_edith", "card_thomas"].filter(func(c: String) -> bool: return c in held or c == s[i])
	var next: String = order[(order.find(s[i]) + 1) % order.size()]
	if s[i] != "":
		Game.put(s[i], "pocket")
	if next != "":
		Game.put(next, "used")
	s[i] = next
	Game.set_flag("seats", s)
	Sfx.at("cutlery", global_position, -8)
	if s == RIGHT:
		Game.set_flag("seating_done")
		Sfx.at("unlock", global_position + Vector3(0, 0, -2.4))
		Game.noise(global_position, 5.0)
		Game.say.emit("Something clicked in the sideboard.")
		return true
	return false
