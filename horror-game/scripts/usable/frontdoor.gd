extends Usable
## Everything he has put on the front door: a lock, a chain and nailed boards.

var _boards: Array[Node3D] = []
var _chain: Node3D
var _lock: Node3D
var _snd := -1

func setup() -> void:
	for i in 2:
		var b := Models.make("board")
		add_child(b)
		b.position = Vector3(0, 0.6 + i * 1.05, 0.02)
		b.rotation_degrees.z = 8 - i * 15
		_boards.append(b)
	_chain = Models.make("chain")
	add_child(_chain)
	_chain.position = Vector3(0, 1.2, 0.03)
	_lock = Models.make("padlock")
	add_child(_lock)
	_lock.position = Vector3(0.0, 0.98, 0.05)
	hit = make_hit(Vector3(1.1, 2.0, 0.12), Vector3(0, 1.0, 0.0))

func restore() -> void:
	_refresh()

func on_change() -> void:
	_refresh()

func _refresh() -> void:
	var sealed: bool = Game.flag("sealed")          # the prologue shows an ordinary door
	for b: Node3D in _boards:
		b.visible = sealed and not Game.flag("fd_boards")
	_chain.visible = sealed and not Game.flag("fd_chain")
	_lock.visible = _chain.visible
	enable_hit(sealed)
	hold = 3.0 if Game.in_hand() == "crowbar" and not Game.flag("fd_boards") else 0.0
	if is_open() and not Game.flag("frontdoor_open"):
		Game.set_flag.call_deferred("frontdoor_open")

func is_open() -> bool:
	return Game.flag("fd_key") and Game.flag("fd_chain") and Game.flag("fd_boards")

func prompt() -> String:
	if is_open():
		return "Leave Pell House"
	if hold > 0.0:
		return "Pry off the boards (hold)"
	if Game.in_hand() == "bolt_cutters" and not Game.flag("fd_chain"):
		return "Cut the chain"
	if Game.has("front_key") and not Game.flag("fd_key"):
		return "Unlock"
	return "Front door"

func hold_step(_p: Player, t: float) -> void:
	if int(t * 2) != _snd:
		_snd = int(t * 2)
		Sfx.at("pry", global_position, 0, 1.0, 35)
		Game.noise(global_position, 11.0)

func use(_p: Player) -> void:
	if is_open():
		get_tree().get_first_node_in_group("director").ending("front")
	elif hold > 0.0:
		Game.set_flag("fd_boards")
		_snd = -1
		Sfx.at("thud", global_position, 3)
	elif Game.in_hand() == "bolt_cutters" and not Game.flag("fd_chain"):
		Sfx.at("snip", global_position, 3)
		Game.noise(global_position, 10.0)
		Game.set_flag("fd_chain")
	elif Game.has("front_key") and not Game.flag("fd_key"):
		Game.use_up("front_key")
		Sfx.at("unlock", global_position)
		Game.set_flag("fd_key")
	else:
		var left := []
		if not Game.flag("fd_key"): left.append("the lock")
		if not Game.flag("fd_chain"): left.append("the chain")
		if not Game.flag("fd_boards"): left.append("the boards")
		Game.say.emit("Still to go: %s." % ", ".join(left))
		Sfx.at("door_locked", global_position, -8)
