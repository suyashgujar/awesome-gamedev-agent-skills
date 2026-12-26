class_name Door extends Usable
## A hinged door. Origin at the hinge, the leaf runs along local +X.

@export var lock := ""              # key item, or FRONT, SHED, INSIDE
@export var label := ""
@export var width := 0.95
var open := false
var locked := false
var boarded := false
var body: AnimatableBody3D
var link: NavigationLink3D
var _tween: Tween
var _close_at := 0.0
var _by_pell := false
var _solid_when_clear := false

func setup() -> void:
	body = $Leaf
	body.set_meta("usable", self)
	link = get_node_or_null("Link")

func restore() -> void:
	locked = lock != "" and not Game.flag("open_" + id)
	boarded = false
	open = false
	body.rotation.y = 0.0
	_by_pell = false
	if _tween:
		_tween.kill()
	body.collision_layer = 3
	_refresh()

func set_boarded(on: bool) -> void:
	boarded = on
	for i in 2:
		var n := get_node_or_null("Board%d" % i)
		if on and n == null:
			n = Models.make("board")
			n.name = "Board%d" % i
			add_child(n)
			n.position = Vector3(width / 2, 0.75 + i * 0.65, 0.12)
			n.rotation_degrees = Vector3(0, 180, 9 - i * 16)
		elif n and not on:
			n.queue_free()
	if on:
		swing(0.0, true)
	_refresh()

func _refresh() -> void:
	if link:
		link.enabled = not locked and not boarded and not (id == "passage" and not Game.flag("steam_off"))

func on_change() -> void:
	if locked and lock != "" and Game.flag("open_" + id):
		locked = false
	_refresh()

func prompt() -> String:
	if boarded:
		return "Pry off the boards" if Game.in_hand() == "crowbar" else "Nailed shut"
	if locked and (Game.has(lock) or lock == "INSIDE" and World.room_at(get_viewport().get_camera_3d().global_position) == "nursery"):
		return "Unlock"
	if lock == "FRONT" and locked:
		return ""                       # the lock, chain and boards are handled by frontdoor.gd
	return "Close" if open else "Open"

func use(p: Player) -> void:
	if boarded and Game.in_hand() == "crowbar":
		Sfx.at("pry", aim_point(), 0, 1.0, 35)
		Game.noise(aim_point(), 13.0)
		Game.set_flag("pried_" + id)
		set_boarded(false)
		return
	if boarded:
		Game.say.emit("Nailed shut. He did this in the night.")
		_rattle()
		return
	if locked:
		if lock == "INSIDE" and World.room_at(p.global_position) == "nursery":
			Sfx.at("unlock", aim_point())
			Game.set_flag("open_" + id)
			return
		if lock.ends_with("_key") and Game.has(lock):
			unlock()
		else:
			_rattle()
			Game.say.emit(_why())
		return
	if not open and get_tree().get_first_node_in_group("director") and not get_tree().get_first_node_in_group("director").may_open(self):
		_rattle()
		return
	_by_pell = false
	if open:
		swing(0.0)
	else:
		swing(_away_from(p.global_position))
	Game.noise(aim_point(), 3.0 if p.crouching else 6.0)

func _why() -> String:
	match lock:
		"INSIDE": return "Bolted from the other side. There must be another way in."
		"SHED": return "Held by a padlock with four number wheels."
	return "Locked." if label == "" else "Locked. The plate says \"%s\"." % label

func unlock() -> void:
	Game.use_up(lock)
	for other: Node in get_tree().get_nodes_in_group("door"):      # one key fits every door it was cut for
		if other.lock == lock:
			Game.set_flag("open_" + other.id)
	if id in ["room3", "cellar", "attic", "office", "room2", "room4"]:
		Game.set_flag(id + "_open")
	if id == "back":
		Game.set_flag("yard_open")
	Sfx.at("unlock", aim_point())
	Game.noise(aim_point(), 3.0)

func _rattle() -> void:
	Sfx.at("door_locked", aim_point(), -4)
	Game.noise(aim_point(), 5.0)
	var t := create_tween()
	for a: float in [0.012, -0.012, 0.008, 0.0]:
		t.tween_property(body, "rotation:y", a, 0.05)

func _away_from(from: Vector3) -> float:
	return 1.75 if to_local(from).z > 0 else -1.75

func swing(angle: float, instant := false, slam := false) -> void:
	open = absf(angle) > 0.01
	if open:
		_block(false)                    # an open leaf never traps you against a wall
	if _tween:
		_tween.kill()
	if instant:
		body.rotation.y = angle
		_block(not open)
		return
	_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(body, "rotation:y", angle, 0.25 if slam else 0.75)
	if open:
		Sfx.at("door_open", aim_point(), -5)
	else:
		_tween.tween_callback(_block.bind(true))
		_tween.tween_callback(func() -> void: Sfx.at("door_slam" if slam else "door_close", aim_point(), 0 if slam else -6))

## Solid when shut, once nobody is standing in the frame.
func _block(on: bool) -> void:
	_solid_when_clear = on
	if not on:
		body.collision_layer = 2

## Pell walks through any door he is allowed to, and shuts it behind him.
func pell_passes(from: Vector3, hurry: bool) -> void:
	if not open and not locked and not boarded:
		swing(_away_from(from), false, hurry)
		_by_pell = true
	if _by_pell:
		_close_at = 1.8 if not hurry else 6.0

func _process(dt: float) -> void:
	if _solid_when_clear:
		var p: Player = get_tree().get_first_node_in_group("player")
		var at := to_local(p.global_position) if p else Vector3(0, 9, 0)
		if absf(at.z) > 0.3 or at.x < -0.2 or at.x > width + 0.2 or absf(at.y) > 1.5:
			_solid_when_clear = false
			body.collision_layer = 3
	if _by_pell and open:
		_close_at -= dt
		if _close_at <= 0.0:
			_by_pell = false
			swing(0.0)

func aim_point() -> Vector3:
	return global_transform * Vector3(width / 2, 1.0, 0)
