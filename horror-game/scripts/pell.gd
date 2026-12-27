class_name Pell extends Node3D
## Mr Pell. He walks his rounds and hums; he listens, looks, searches and chases.

signal caught
enum {ROUNDS, TEA, SITTING, ASLEEP, LISTEN, SEARCH, CHASE, SCENE, GONE}
const WALK := 1.25
const BRISK := 1.9
const RUN := 3.45
const REACH := 0.95
const CHAIR := Vector3(1.62, 0, 10.62)
const TRAY := Vector3(11.65, 0, 1.25)
var state := GONE
var player: Player
var house: House
var awareness := 0.0                  # 0 has no idea, 1 has seen you
var last_seen := Vector3.ZERO
var grace := 0.0                      # seconds of peace after a night begins
var tea_in := 150.0
var speed_scale := 1.0
var _body: Node3D
var _anim: AnimationPlayer
var _names := {}
var _hum: AudioStreamPlayer3D
var _path := PackedVector3Array()
var _step := 0
var _goal := Vector3.ZERO
var _going := false
var _speed := WALK
var _wait := 0.0
var _lost := 0.0
var _repath := 0.0
var _checks: Array = []               # hiding places still to look in
var _checking: HideSpot
var _look_left := 0.0
var _saw_hide := false
var _walked := 0.0
var _here: Dictionary = {}
var _still := 0.0
var _last_pos := Vector3.ZERO
var _spoke := 0.0
var _key: Node3D

func _ready() -> void:
	add_to_group("pell")
	_body = Models.make("pell")
	_body.scale = Vector3.ONE * 1.09
	add_child(_body)
	World.cast_everywhere(_body)
	_anim = _body.find_child("AnimationPlayer", true, false)
	for a: String in _anim.get_animation_list():
		_names[a.split("_")[0].to_lower()] = a
		if a.split("_")[0].to_lower() not in ["grab", "drink"]:
			_anim.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	_hum = Sfx.attach("hum", self, -3, 17, false)
	_hum.position.y = 1.6
	_hum.unit_size = 4.5
	_key = PellKey.new()
	_key.pell = self
	add_child(_key)
	set_meta("eye", 1.68)
	Game.noise_made.connect(_on_noise)

# ---- orders from the director
func begin_night(at: Vector3) -> void:
	global_position = at
	visible = true
	awareness = 0.0
	grace = 14.0
	tea_in = randf_range(110, 170)
	_saw_hide = false
	speed_scale = Game.level().speed * (1.0 + 0.035 * (Game.stage() - 1))
	_rounds()

func vanish() -> void:
	state = GONE
	visible = false
	_going = false
	_hum.stop()

func scene(at := Vector3.INF, yaw := 0.0) -> void:
	state = SCENE
	visible = true
	_going = false
	_hum.stop()
	if at != Vector3.INF:
		global_position = at
		rotation.y = deg_to_rad(yaw)
	_play("idle")

## Used by scenes: walk somewhere and carry on when there.
func walk_to(at: Vector3) -> void:
	if Game.has_meta("fast"):
		global_position = at
		await get_tree().process_frame
		return
	_go(at, WALK)
	var limit := 25.0
	while _going and limit > 0 and state == SCENE:
		await get_tree().process_frame
		limit -= get_process_delta_time()
	_play("idle")

func play(n: String) -> void:
	_play(n)

func _play(n: String, speed := 1.0) -> void:
	if _anim.current_animation != _names[n]:
		_anim.play(_names[n], 0.25)
	_anim.speed_scale = speed

# ---- moving
func _map() -> RID:
	return get_world_3d().navigation_map

func reachable(at: Vector3) -> bool:
	var p := NavigationServer3D.map_get_path(_map(), global_position, at, true)
	return not p.is_empty() and Vector2(p[-1].x - at.x, p[-1].z - at.z).length() < 0.9 and absf(p[-1].y - at.y) < 1.0

func _go(at: Vector3, speed: float) -> void:
	_goal = at
	_speed = speed
	_path = NavigationServer3D.map_get_path(_map(), global_position, at, true)
	_step = 1
	_going = _path.size() > 1

func _move(dt: float) -> void:
	if not _going:
		return
	var v := _speed * (1.0 if state == SCENE else speed_scale)
	var left := v * dt
	while left > 0.0 and _step < _path.size():
		var d := _path[_step] - global_position
		var l := d.length()
		if l <= left:
			global_position = _path[_step]
			_step += 1
			left -= l
		else:
			global_position += d / l * left
			left = 0.0
	if _step >= _path.size():
		_going = false
		return
	var ahead := _path[_step] - global_position
	if Vector2(ahead.x, ahead.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(ahead.x, ahead.z), minf(1.0, dt * 7.0))
	for d: Door in _doors():
		if global_position.distance_to(d.aim_point() - Vector3.UP) < 1.15 and _crosses(d):
			d.pell_passes(global_position, state == CHASE)
	_play("run" if v > 2.6 else "walk", v / (3.2 if v > 2.6 else 1.15))
	_walked += v * dt
	if _walked > (0.95 if v > 2.6 else 0.68):
		_walked = 0.0
		Sfx.at("step_" + World.surface(global_position), global_position, 1 if v > 2.6 else -5, 0.86, 24)

var _door_list: Array = []
func _doors() -> Array:
	if _door_list.is_empty():
		_door_list = get_tree().get_nodes_in_group("door")
	return _door_list

## Whether the next stretch of the path goes through this doorway.
func _crosses(d: Door) -> bool:
	var a := d.to_local(global_position)
	for i in range(_step, mini(_step + 3, _path.size())):
		var b := d.to_local(_path[i])
		if absf(b.y) < 1.5 and signf(a.z) != signf(b.z):
			var t := a.z / (a.z - b.z)
			var x := lerpf(a.x, b.x, t)
			return x > -0.25 and x < d.width + 0.25
		a = b
	return false

# ---- senses
func _on_noise(at: Vector3, radius: float, by_player: bool) -> void:
	if state in [GONE, SCENE, ASLEEP, CHASE] or grace > 0.0:
		return
	var d := at - global_position
	d.y *= 1.9
	var r := radius * (0.7 if state == SITTING else 1.0)
	if d.length() > r:
		return
	if by_player and player.hiding and state == SEARCH and d.length() < 5.0:
		_checks.push_front(player.hiding)
	_speak(Data.HEAR_LINES, 9.0)
	# he goes to roughly where it was, exactly only when it was loud
	var miss := clampf(d.length() / r, 0, 1) * 1.6
	_listen(at + Vector3(randf_range(-miss, miss), 0, randf_range(-miss, miss)), d.length() < r * 0.5)

func _speak(lines: Array, gap: float) -> void:
	if _spoke > 0.0 or Game.stage() >= 5:
		return
	_spoke = gap
	var l: String = lines.pick_random()
	Sfx.at("murmur", global_position + Vector3.UP * 1.6, 2)
	if player and player.global_position.distance_to(global_position) < 13.0:
		Game.say.emit("Mr Pell: \"%s\"" % l)

func sees_player() -> bool:
	if player == null or player.hiding or player.away or state in [GONE, SCENE, ASLEEP] or grace > 0.0:
		return false
	var eye := global_position + Vector3.UP * 1.62
	var to := player.eyes() - eye
	var far := 11.0 * float(Game.level().see)
	if player.torch.visible:
		far *= 1.35
	if player.crouching:
		far *= 0.6
	if to.length() > far:
		return false
	var flat := Vector3(to.x, 0, to.z).normalized()
	var facing := global_basis.z.normalized()
	if to.length() > 1.3 and facing.dot(flat) < (0.30 if state == CHASE else 0.5):
		return false
	return _clear(eye, player.eyes()) or _clear(eye, player.global_position + Vector3.UP * 0.6)

func _clear(a: Vector3, b: Vector3) -> bool:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)).is_empty()

# ---- choosing what to do
func _rounds() -> void:
	state = ROUNDS
	awareness = 0.0
	_wait = randf_range(0.5, 2.0)
	_going = false
	if Game.stage() < 5 and not _hum.playing:
		_hum.play()

func _next_round() -> void:
	var options := []
	for p: Dictionary in Game.layout.patrol:
		var at := World.v3(p.p)
		if p != _here and reachable(at):
			var w: float = p.w
			if World.storey(at.y) != World.storey(global_position.y):
				w *= 0.45
			if player and Vector3(player.global_position - at).length() < 9.0:
				w *= 1.5                  # he has a feeling about where you are
			options.append([p, w])
	if options.is_empty():
		_wait = 2.0
		return
	var pick: float = randf() * options.reduce(func(s: float, o: Array) -> float: return s + o[1], 0.0)
	for o: Array in options:
		pick -= o[1]
		if pick <= 0.0:
			_here = o[0]
			break
	_go(World.v3(_here.p), WALK)

func _listen(at: Vector3, sure: bool) -> void:
	state = LISTEN
	_hum.stop()
	var floor_ := at
	floor_.y = Game.layout.levels[["C", "G", "U", "U"][World.storey(at.y)]]       # the attic is out of his reach
	if World.storey(global_position.y) != World.storey(at.y) and not reachable(floor_):
		floor_ = NavigationServer3D.map_get_closest_point(_map(), floor_)
	last_seen = floor_
	_wait = 0.4 if sure else 1.1
	_going = false

func _start_search(at: Vector3) -> void:
	state = SEARCH
	_hum.stop()
	_checking = null
	_checks = []
	var room := get_tree().get_nodes_in_group("hide").filter(func(h: HideSpot) -> bool:
		return not h.nailed and World.storey(h.global_position.y) == World.storey(at.y) and h.global_position.distance_to(at) < 7.5)
	var score := {}
	for h: HideSpot in room:
		score[h] = _interest(h, at)
	room.sort_custom(func(a: HideSpot, b: HideSpot) -> bool: return score[a] > score[b])
	var most := 1 + int(Game.stage() >= 2) + int(Game.stage() >= 4) + int(int(Game.state.difficulty) == 2)
	for h: HideSpot in room.slice(0, most):
		_checks.append(h)
	_look_left = 13.0 * float(Game.level().search)
	_go(at, BRISK)

## He looks first where you have hidden before, then in what is nearest.
func _interest(h: HideSpot, at: Vector3) -> float:
	return float(Game.state.hides.get(h.id, 0)) * 1.6 - h.global_position.distance_to(at) * 0.6 + randf() * 2.2

func _start_chase() -> void:
	if state != CHASE:
		Sfx.ui("sting_spot", -3)
		_spoke = 0.0
		_speak(Data.SPOT_LINES, 6.0)
	state = CHASE
	_hum.stop()
	_lost = 0.0
	_repath = 0.0
	awareness = 1.0

func _physics_process(dt: float) -> void:
	if state == GONE or player == null:
		return
	grace -= dt
	_spoke -= dt
	_move(dt)
	if state == SCENE:
		return
	if UI.talking:
		return
	if sees_player():
		last_seen = player.global_position
		var d := global_position.distance_to(last_seen)
		awareness += dt * clampf(remap(d, 1.5, 11.0, 5.0, 0.75), 0.75, 5.0) * (0.55 if player.crouching else 1.0)
		if awareness >= 1.0:
			_start_chase()
		elif awareness > 0.45 and state in [ROUNDS, TEA, SITTING]:
			_listen(last_seen, true)
	elif state != CHASE:
		awareness = maxf(0.0, awareness - dt * 0.3)
	match state:
		ROUNDS: _do_rounds(dt)
		TEA: _do_tea(dt)
		SITTING, ASLEEP: _do_sit(dt)
		LISTEN: _do_listen(dt)
		SEARCH: _do_search(dt)
		CHASE: _do_chase(dt)
	_unstick(dt)

func _do_rounds(dt: float) -> void:
	tea_in -= dt
	if _going:
		return
	_play("idle")
	_wait -= dt
	if _wait <= 0.0:
		_wait = randf_range(2.0, 6.0)
		if tea_in <= 0.0 or (Game.flag("tea_drugged") and tea_in < 100.0):
			state = TEA
			_wait = 7.0
			_go(TRAY, WALK)
		else:
			_next_round()

func _do_tea(dt: float) -> void:
	if _going:
		return
	if global_position.distance_to(TRAY) < 1.0:
		rotation.y = lerp_angle(rotation.y, PI, dt * 4)
		_play("drink")
		if _wait > 0.0:
			if _wait == 7.0:
				Sfx.at("pour", global_position)
			_wait -= dt
			return
		_go(Vector3(1.95, 0, 9.75), WALK)
		if _going:
			return
	state = SITTING
	_wait = 32.0

func _do_sit(dt: float) -> void:
	global_position = global_position.move_toward(CHAIR, dt * 0.8)
	rotation.y = lerp_angle(rotation.y, deg_to_rad(-150 + 360), dt * 3)
	_play("sit" if state == SITTING else "sleep", 1.0 if state == SITTING else 0.6)
	_wait -= dt
	if state == SITTING and Game.flag("tea_drugged") and _wait < 24.0:
		state = ASLEEP
		_wait = 95.0
		_hum.stop()
		Game.set_flag("tea_drugged", false)
		Game.set_flag("he_sleeps")
		Game.say.emit("The humming has stopped. Something heavy settled in the parlour chair.")
	if _wait <= 0.0:
		if state == ASLEEP:
			Game.set_flag("he_sleeps", false)
			if not Game.has("car_key") and Game.where("sedative") == "used":
				Game.put("sedative", "")        # there is a little left in the bottle
		tea_in = randf_range(190, 260)
		_rounds()

func _do_listen(dt: float) -> void:
	if _wait > 0.0:                         # stands and turns towards it
		_wait -= dt
		_play("idle")
		var d := last_seen - global_position
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), dt * 3)
		if _wait <= 0.0:
			_go(last_seen, BRISK)
			if not _going:
				_start_search(global_position)
	elif not _going:
		_start_search(global_position)

func _do_search(dt: float) -> void:
	if _going:
		return
	_look_left -= dt
	if _checking:
		_play("search")
		var d := _checking.global_position - global_position
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), dt * 5)
		_wait -= dt
		if _wait <= 0.0:
			if player.hiding == _checking:
				_catch()
				return
			_checking = null
		return
	if not _checks.is_empty():
		var h: HideSpot = _checks.pop_front()
		var from := global_position
		if _checking == null and from.distance_to(h.front()) > 1.0:
			_go(h.front(), BRISK * 0.85)
		_checking = h
		_wait = 1.7
		return
	_play("search" if fmod(_look_left, 6.0) > 3.0 else "idle")
	rotation.y += sin(_look_left * 1.3) * dt * 1.2
	if _look_left <= 0.0:
		_speak(Data.LOST_LINES, 8.0)
		_rounds()

func _do_chase(dt: float) -> void:
	var see := sees_player()
	_lost = 0.0 if see else _lost + dt
	if player.hiding:
		if not _saw_hide:                    # went in while he was right behind
			_saw_hide = _lost < 1.1 and global_position.distance_to(player.global_position) < 7.0
			if not _saw_hide:
				_start_search(last_seen)
				return
		if global_position.distance_to(player.hiding.front()) < 0.7 or not _going and _repath < 0.0:
			_saw_hide = false
			_catch()
			return
		_repath -= dt
		if _repath <= 0.0:
			_repath = 0.4
			_go(player.hiding.front(), RUN)
		return
	_saw_hide = false
	if _lost < 1.4:
		last_seen = player.global_position      # he can still hear you for a moment
	if not player.away and global_position.distance_to(player.global_position) < REACH and _clear(global_position + Vector3.UP * 1.3, player.eyes()):
		_catch()
		return
	_repath -= dt
	if _repath <= 0.0:
		_repath = 0.3
		_go(last_seen, RUN)
	if not _going:
		_play("idle")
		if _lost > 0.6:
			_start_search(global_position)
	elif _lost > 9.0:
		_start_search(global_position)

func _catch() -> void:
	if state == SCENE:
		return
	state = SCENE
	_going = false
	caught.emit()

## If he should be walking and is not getting anywhere, pick something else.
func _unstick(dt: float) -> void:
	if _going and global_position.distance_to(_last_pos) < 0.15:
		_still += dt
		if _still > 2.5:
			_still = 0.0
			_rounds()
	else:
		_still = 0.0
		_last_pos = global_position
