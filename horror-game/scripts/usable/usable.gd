class_name Usable extends Node3D
## Base for everything the player can point at and use.
## The level builder fills `id`, `cfg` and the hit box; looks are ordinary child nodes.

@export var id := ""
@export var cfg := {}
@export var hit_size := Vector3.ZERO
@export var hit_at := Vector3.ZERO
var hold := 0.0                    # seconds the key must be held
var hit: StaticBody3D

func _ready() -> void:
	add_to_group("usable")
	if hit_size != Vector3.ZERO:
		hit = make_hit(hit_size, hit_at)
	setup()
	restore()
	Game.flag_changed.connect(func(_f: String) -> void: on_change())
	Game.items_changed.connect(on_change)

func make_hit(size: Vector3, at: Vector3, parent: Node3D = self) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = 2
	b.collision_mask = 0
	var s := CollisionShape3D.new()
	s.shape = BoxShape3D.new()
	s.shape.size = size
	b.add_child(s)
	b.position = at
	b.set_meta("usable", self)
	parent.add_child(b)
	return b

func enable_hit(on: bool) -> void:
	if hit:
		hit.collision_layer = 2 if on else 0

## Overridden by each object.
func setup() -> void: pass
func restore() -> void: pass          # put yourself into the state the save describes
func on_change() -> void: pass
func prompt() -> String: return ""    # empty means there is nothing to do here
func use(_p: Player) -> void: pass
func hold_step(_p: Player, _t: float) -> void: pass

func part(n: String) -> Node3D:
	return find_child(n, true, false) as Node3D

func make_noise(radius: float) -> void:
	Game.noise(global_position, radius)

## Uses the item if the player carries it, otherwise says what is missing.
func spend(item: String, missing: String) -> bool:
	if Game.has(item):
		Game.use_up(item)
		return true
	Game.say.emit(missing)
	return false

func aim_point() -> Vector3:
	return hit.global_position if hit else global_position
