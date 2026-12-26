class_name Player extends CharacterBody3D
## First-person body: walking, crouching, running, hiding, the torch, and pointing at things.

signal hidden_changed(inside: bool)
const WALK := 2.3
const RUN := 4.3
const CROUCH := 1.15
const EYE := 1.6
const EYE_LOW := 0.95
const POINT := 2 | 32               # usable things, and the walls in front of them
var cam: Camera3D
var head: Node3D
var torch: SpotLight3D
var hand: Node3D
var ray: RayCast3D
var shape: CollisionShape3D
var crouching := false
var running := false
var breath := 1.0                     # runs down while running
var winded := false
var frozen := false: set = _set_frozen  # cutscenes, screens
var look_locked := false
var away := false                      # in the lift or on the ladder, out of anyone's reach
var hiding: HideSpot
var target: Usable
var looking := Vector2.ZERO           # yaw, pitch
var ground := "wood"
var may_run := true
var _hold := 0.0
var _walked := 0.0
var _bob := 0.0
var _back := Vector3.ZERO
var _ceiling: ShapeCast3D
var _shake := 0.0
var _hide_yaw := 0.0

func _ready() -> void:
	add_to_group("player")
	collision_layer = 4
	collision_mask = 1
	floor_max_angle = deg_to_rad(50)
	floor_snap_length = 0.3
	shape = CollisionShape3D.new()
	shape.shape = CapsuleShape3D.new()
	shape.shape.radius = 0.26
	add_child(shape)
	_ceiling = ShapeCast3D.new()
	_ceiling.shape = SphereShape3D.new()
	_ceiling.shape.radius = 0.24
	_ceiling.position.y = 0.9
	_ceiling.target_position = Vector3(0, 0.6, 0)
	_ceiling.collision_mask = 1
	_ceiling.enabled = false
	add_child(_ceiling)
	head = Node3D.new()
	add_child(head)
	cam = Camera3D.new()
	cam.near = 0.04
	cam.far = 90
	head.add_child(cam)
	cam.current = true
	torch = SpotLight3D.new()
	torch.spot_range = 13
	torch.spot_angle = 27
	torch.spot_angle_attenuation = 0.7
	torch.spot_attenuation = 1.1
	torch.light_energy = 2.4
	torch.light_color = Color(1, 0.93, 0.8)
	torch.shadow_enabled = true
	torch.shadow_bias = 0.04
	torch.light_volumetric_fog_energy = 0.6
	torch.visible = false
	add_child(torch)
	hand = Node3D.new()
	hand.position = Vector3(0.27, -0.27, -0.5)
	cam.add_child(hand)
	ray = RayCast3D.new()
	ray.target_position = Vector3(0, 0, -2.1)
	ray.collision_mask = POINT
	ray.enabled = false
	cam.add_child(ray)
	_stand(1.0)
	Settings.changed.connect(_options)
	_options()
	Game.items_changed.connect(show_hand)

func _options() -> void:
	cam.fov = Settings.at("fov")

func _set_frozen(v: bool) -> void:
	frozen = v
	if v:
		velocity = Vector3.ZERO
		running = false
		target = null
		_hold = 0.0

func _stand(k: float) -> void:
	var h := lerpf(1.05, 1.72, k)
	shape.shape.height = h
	shape.position.y = h / 2
	head.position.y = lerpf(EYE_LOW, EYE, k)

func place(at: Vector3, yaw_deg: float) -> void:
	global_position = at
	velocity = Vector3.ZERO
	looking = Vector2(deg_to_rad(yaw_deg), 0)
	_aim()
	torch.global_transform = cam.global_transform
	reset_physics_interpolation()

func _aim() -> void:
	rotation.y = looking.x
	head.rotation.x = looking.y

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not look_locked:
		turn(e.relative * lerpf(0.0006, 0.0045, Settings.at("sensitivity")))
	if frozen:
		return
	if e.is_action_pressed("torch"):
		if not Game.flag("torch"):
			Game.say.emit("My torch is in my suitcase.")
			return
		torch.visible = not torch.visible
		Sfx.ui("switch", -8)
	elif e.is_action_pressed("use"):
		press_use()
	elif e.is_action_pressed("drop"):
		drop()
	elif e.is_action_pressed("throw"):
		throw()

func turn(d: Vector2) -> void:
	looking.x -= d.x
	looking.y = clampf(looking.y + (d.y if Settings.at("invert_y") else -d.y), -1.45, 1.45)
	if hiding:
		looking.x = _hide_yaw + clampf(angle_difference(_hide_yaw, looking.x), -0.7, 0.7)
		looking.y = clampf(looking.y, -0.45, 0.45)
	_aim()

func press_use() -> void:
	if hiding:
		leave_hiding()
	elif target and target.hold <= 0.0 and target.prompt() != "":
		target.use(self)

func _physics_process(dt: float) -> void:
	if hiding:
		return
	var want := Vector2.ZERO
	if not frozen:
		want = Input.get_vector("left", "right", "forward", "back")
	_crouch(dt)
	running = may_run and not frozen and want.y < 0.1 and want != Vector2.ZERO and Input.is_action_pressed("run") and not crouching and not winded and not _slow_item()
	breath = clampf(breath + (-dt / 6.5 if running else dt / 9.0), 0, 1)
	if breath <= 0.0:
		winded = true
		Sfx.bed("body", "pant", -6, 0.3)
	elif winded and breath > 0.45:
		winded = false
		Sfx.bed("body", "", 0, 1.5)
	var speed := RUN if running else CROUCH if crouching else WALK
	if _slow_item() and not crouching:
		speed *= 0.88
	var dir := (global_basis * Vector3(want.x, 0, want.y)).normalized() * minf(want.length(), 1.0)
	var flat := Vector3(velocity.x, 0, velocity.z).move_toward(dir * speed, dt * 16.0)
	velocity = Vector3(flat.x, velocity.y - 12.0 * dt if not is_on_floor() else -0.5, flat.z)
	move_and_slide()
	_steps(flat.length() * dt, dt)

func _slow_item() -> bool:
	return Game.in_hand() in ["battery", "petrol"]

func _crouch(dt: float) -> void:
	var low := crouching
	if not frozen:
		low = Input.is_action_pressed("crouch")
	if crouching and not low:
		_ceiling.force_shapecast_update()
		low = _ceiling.is_colliding()
	crouching = low
	var k := inverse_lerp(EYE_LOW, EYE, head.position.y)
	var to := 0.0 if crouching else 1.0
	if absf(k - to) > 0.001:
		_stand(move_toward(k, to, dt * 5.0))

func _steps(d: float, dt: float) -> void:
	if d < 0.001 or not is_on_floor():
		cam.position = cam.position.lerp(Vector3.ZERO, dt * 5)
		return
	_walked += d
	_bob += d * 4.1
	if Settings.at("head_bob"):
		cam.position = Vector3(cos(_bob * 0.5) * 0.012, absf(sin(_bob * 0.5)) * 0.03 - 0.012, 0) * (1.5 if running else 0.7 if crouching else 1.0)
	if _walked > (1.15 if running else 0.62 if crouching else 0.82):
		_walked = 0.0
		ground = World.surface(global_position)
		Sfx.at("step_" + ground, global_position, 0 if running else -22 if crouching else -9)
		var k := 1.15 if ground in ["tile", "stone"] else 0.8 if ground == "carpet" else 1.0
		Game.noise(global_position, (11.0 if running else 1.2 if crouching else 4.6) * k)

func _process(dt: float) -> void:
	_shake = maxf(0.0, _shake - dt)
	cam.h_offset = randf_range(-1, 1) * _shake * 0.02
	cam.v_offset = randf_range(-1, 1) * _shake * 0.02
	if torch.visible:
		var goal := cam.global_transform.translated_local(Vector3(0.16, -0.14, -0.05))
		torch.global_position = goal.origin
		torch.global_basis = torch.global_basis.orthonormalized().slerp(goal.basis.orthonormalized(), minf(1.0, dt * 14))
	if frozen or hiding:
		target = null
		return
	target = _pointed()
	if target and target.hold > 0.0 and Input.is_action_pressed("use") and target.prompt() != "":
		_hold += dt
		target.hold_step(self, _hold / target.hold)
		if _hold >= target.hold:
			_hold = 0.0
			target.use(self)
	else:
		_hold = 0.0

func hold_share() -> float:
	return _hold / target.hold if target and target.hold > 0.0 else 0.0

func _pointed() -> Usable:
	ray.force_raycast_update()
	var c := ray.get_collider()
	if c and c.has_meta("usable"):
		return c.get_meta("usable")
	return null

func shake(t: float) -> void:
	_shake = maxf(_shake, t)

# ---- things in the hand
func show_hand() -> void:
	for c: Node in hand.get_children():
		c.queue_free()
	var item := Game.in_hand()
	if item == "":
		return
	var m := Models.make(Data.ITEMS[item][1])
	hand.add_child(m)
	var b := Models.box(m)
	var s := 0.34 / maxf(b.size[b.size.max_axis_index()], 0.01)
	m.scale = Vector3.ONE * s
	m.rotation_degrees = Vector3(8, 160, 0)
	m.position = -(m.basis * b.get_center())
	for g: Node in m.find_children("*", "MeshInstance3D", true, false):
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Where something put down at the player's feet ends up.
func _feet() -> Vector3:
	var space := get_world_3d().direct_space_state
	var ahead := global_position + Vector3.UP * 0.6
	var goal := ahead - global_basis.z * 0.55
	var wall := space.intersect_ray(PhysicsRayQueryParameters3D.create(ahead, goal, 1))
	var top: Vector3 = ahead if wall else goal
	var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * 3.0, 1))
	return down.position if down else global_position

func drop() -> void:
	var item := Game.in_hand()
	if item == "":
		return
	var p := _feet()
	Game.put(item, "at:%.2f,%.2f,%.2f" % [p.x, p.y, p.z])
	Sfx.at("thud", p, -8 if not crouching else -20)
	Game.noise(p, 2.0 if crouching else 7.0)

func throw() -> void:
	var bottle := Game.in_hand()
	if not bottle.begins_with("bottle"):
		return
	Game.state.where.erase(bottle)
	Game.items_changed.emit()
	var b := ThrownBottle.new()
	get_parent().add_child(b)
	b.global_position = cam.global_position - cam.global_basis.z * 0.4
	b.linear_velocity = -cam.global_basis.z * 10.0 + Vector3.UP * 2.0
	b.angular_velocity = Vector3(9, 3, 5)

# ---- hiding
func enter_hiding(h: HideSpot) -> void:
	_back = global_position
	hiding = h
	crouching = false
	_stand(1.0)
	cam.position = Vector3.ZERO
	torch.visible = false
	global_position = h.eye_point() - Vector3.UP * EYE
	_hide_yaw = h.eye_yaw()
	looking = Vector2(_hide_yaw, 0)
	_aim()
	shape.disabled = true
	velocity = Vector3.ZERO
	hidden_changed.emit(true)
	Sfx.bed("body", "breath", -8, 1.0)

func leave_hiding() -> void:
	if hiding == null:
		return
	var h := hiding
	hiding = null
	h.left()
	global_position = _back
	shape.disabled = false
	hidden_changed.emit(false)
	Sfx.bed("body", "", 0, 1.0)

func eyes() -> Vector3:
	return cam.global_position
