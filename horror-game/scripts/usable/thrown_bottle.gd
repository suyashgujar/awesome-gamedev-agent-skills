class_name ThrownBottle extends RigidBody3D
## Breaks on the first thing it hits and draws attention there.

func _ready() -> void:
	collision_layer = 16
	collision_mask = 1
	mass = 0.4
	contact_monitor = true
	max_contacts_reported = 2
	continuous_cd = true
	var s := CollisionShape3D.new()
	s.shape = CapsuleShape3D.new()
	s.shape.radius = 0.04
	s.shape.height = 0.25
	add_child(s)
	add_child(Models.make("glass_bottle"))
	body_entered.connect(_smash)

func _smash(_b: Node) -> void:
	Sfx.at("glass", global_position, 4, 1.0, 35)
	Game.noise(global_position, 19.0, false)
	queue_free()

func _physics_process(_dt: float) -> void:
	if global_position.y < -20:
		queue_free()
