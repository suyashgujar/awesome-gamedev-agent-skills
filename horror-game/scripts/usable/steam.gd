extends Usable
## A burst pipe across the low passage until the boiler is set right.

var _cloud: GPUParticles3D
var _wall: StaticBody3D
var _hiss: AudioStreamPlayer3D

func setup() -> void:
	_cloud = GPUParticles3D.new()
	_cloud.amount = 90
	_cloud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # or every lamp near it redraws its shadows every frame
	_cloud.lifetime = 1.6
	_cloud.preprocess = 1.6
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = Vector3(1.2, 0.05, 0.1)
	m.direction = Vector3.DOWN
	m.spread = 24
	m.initial_velocity_min = 1.4
	m.initial_velocity_max = 2.6
	m.gravity = Vector3.ZERO
	m.scale_min = 0.6
	m.scale_max = 1.5
	_cloud.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2(0.8, 0.8)
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.albedo_color = Color(0.85, 0.85, 0.85, 0.09)
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0)
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color.WHITE)
	g.gradient.set_color(1, Color(1, 1, 1, 0))
	mat.albedo_texture = g
	mat.proximity_fade_enabled = true
	mat.proximity_fade_distance = 0.4
	q.material = mat
	_cloud.draw_pass_1 = q
	_cloud.position.y = 2.4
	add_child(_cloud)
	hit = make_hit(Vector3(2.8, 2.4, 0.5), Vector3(0, 1.2, 0))
	_wall = make_hit(Vector3(2.9, 2.5, 0.4), Vector3(0, 1.25, 0))
	_wall.collision_layer = 33
	_hiss = Sfx.attach("steam", self, -8, 12)

func restore() -> void:
	on_change()

func on_change() -> void:
	var off: bool = Game.flag("steam_off")
	_cloud.emitting = not off
	_wall.collision_layer = 0 if off else 33
	enable_hit(not off)
	_hiss.stream_paused = off

func prompt() -> String:
	return "" if Game.flag("steam_off") else "Look"

func use(_p: Player) -> void:
	Game.say.emit("Steam from a split pipe. It would take my skin off.")
