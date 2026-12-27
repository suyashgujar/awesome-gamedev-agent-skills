class_name Weather extends Node3D
## Sky, fog, moonlight, rain around the camera, and lightning.

var outside := false:
	set(v):
		var moved := v != outside
		outside = v
		if _moon and moved:      # indoors it only has to reach in at the windows
			_moon.directional_shadow_max_distance = 45.0 if v else 16.0
			_moon.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if v else DirectionalLight3D.SHADOW_ORTHOGONAL
		get_tree().call_group("house", "seen_from_outside", v)
var env: Environment
var _moon: DirectionalLight3D
var _rain: GPUParticles3D
var _flash := 0.0
var _next := 14.0
var _after := -1.0

func _ready() -> void:
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.010, 0.013, 0.019)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.42, 0.50, 0.66)
	env.ambient_light_energy = 0.21
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.25
	env.glow_enabled = true
	env.glow_intensity = 0.55
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.0
	env.ssao_radius = 0.7
	env.ssao_intensity = 2.6
	env.ssao_power = 1.6
	env.fog_enabled = true
	env.fog_light_color = Color(0.05, 0.065, 0.085)
	env.fog_density = 0.012
	env.volumetric_fog_density = 0.018
	env.volumetric_fog_albedo = Color(0.75, 0.80, 0.88)
	env.volumetric_fog_length = 26
	env.volumetric_fog_ambient_inject = 0.05
	env.volumetric_fog_anisotropy = 0.35
	var w := WorldEnvironment.new()
	w.environment = env
	add_child(w)
	_moon = DirectionalLight3D.new()
	_moon.rotation_degrees = Vector3(-42, 28, 0)
	_moon.light_color = Color(0.55, 0.66, 0.90)
	_moon.light_energy = 0.24
	_moon.shadow_enabled = true
	_moon.directional_shadow_max_distance = 16
	_moon.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_moon.shadow_caster_mask = 2 | 4          # walls, garden and what stands in it; not the furniture
	add_child(_moon)
	_rain = GPUParticles3D.new()
	_rain.amount = 2600
	_rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # or every lamp redraws its shadows every frame
	_rain.lifetime = 0.8
	_rain.preprocess = 0.8
	_rain.visibility_aabb = AABB(Vector3(-14, -12, -14), Vector3(28, 24, 28))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = Vector3(12, 0.5, 12)
	m.direction = Vector3(0.10, -1, 0.05)
	m.spread = 1.5
	m.initial_velocity_min = 11
	m.initial_velocity_max = 14
	m.particle_flag_align_y = true
	_rain.process_material = m
	var q := QuadMesh.new()
	q.size = Vector2(0.007, 0.42)
	var mat := StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.70, 0.78, 0.92, 0.28)
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	mat.roughness = 0.3
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA      # no thick bars right in front of the eyes
	mat.distance_fade_min_distance = 1.5
	mat.distance_fade_max_distance = 5.0
	q.material = mat
	_rain.draw_pass_1 = q
	add_child(_rain)
	Settings.changed.connect(_options)
	_options()

func _options() -> void:
	var q: int = Settings.at("quality")
	env.ssao_enabled = q >= 1
	env.volumetric_fog_enabled = q >= 1
	env.ssil_enabled = q == 2          # light bouncing between nearby things
	env.ssr_enabled = q == 2           # wet ground and polished floors
	_moon.shadow_enabled = q >= 1

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam:
		_rain.global_position = cam.global_position + Vector3.UP * 6
		_rain.visible = outside
	_next -= dt
	if _next <= 0.0:
		_next = randf_range(25, 70)
		_flash = 1.0
		_after = randf_range(0.9, 3.0)
	if _after > 0.0:
		_after -= dt
		if _after <= 0.0:
			Sfx.ui("thunder", -8 if outside else -16)
	_flash = maxf(0.0, _flash - dt * 2.2)
	var f := _flash * (0.4 + 0.6 * absf(sin(_flash * 21.0)))
	_moon.light_energy = 0.24 + f * 2.2
	env.background_color = Color(0.010, 0.013, 0.019).lerp(Color(0.32, 0.38, 0.50), f)
