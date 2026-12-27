extends Light3D
## A lamp that breathes a little, and can be switched off or fail.

@export var kind := "lamp"
var base := 1.0
var on := true: set = _set_on
var _fill: OmniLight3D
var _wait := randf() * 0.2
var _t := randf() * 100.0
var _noise := FastNoiseLite.new()

func _ready() -> void:
	base = light_energy
	_noise.frequency = 0.9
	light_volumetric_fog_energy = 0.7
	add_to_group("lamp")
	if is_class("OmniLight3D") and shadow_enabled:      # stands in for light bouncing off the walls
		_fill = OmniLight3D.new()
		_fill.omni_range = float(get("omni_range")) * 1.15
		_fill.omni_attenuation = 0.8
		_fill.light_color = light_color
		_fill.light_specular = 0.0
		_fill.light_volumetric_fog_energy = 0.0
		_fill.distance_fade_enabled = true
		_fill.distance_fade_begin = 9.0
		_fill.distance_fade_length = 3.0
		add_child(_fill)

func _set_on(v: bool) -> void:
	on = v
	_check()

## Lamps on other floors or far down the house are not worked out at all: there are only so many shadows to go round.
func _check() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null:
		visible = on
		return
	var d := cam.global_position - global_position
	var reach := 26.0 if kind in ["yard", "car"] else 13.0
	var outdoors := kind in ["yard", "car"]
	var stairs := World.room_at(cam.global_position) == "stairs"
	var same_side := (global_position.y < -0.5) == (cam.global_position.y < -0.3)      # the cellar ceiling is solid
	var level := outdoors or stairs and absf(d.y) < 4.0 or same_side and absf(d.y) < 2.6
	visible = on and level and Vector2(d.x, d.z).length() < reach

func _process(dt: float) -> void:
	_wait -= dt
	if _wait <= 0.0:
		_wait = 0.2
		_check()
	if not visible:
		return
	_t += dt
	match kind:
		"fire": light_energy = base * (1.0 + _noise.get_noise_1d(_t * 9.0) * 0.6)
		"bulb": light_energy = base * (0.25 if _noise.get_noise_1d(_t * 1.6) > 0.42 and fmod(_t, 0.13) > 0.06 else 1.0)
		"lamp", "sconce": light_energy = base * (1.0 + _noise.get_noise_1d(_t * 3.0) * 0.14)
	if _fill:
		_fill.light_energy = light_energy * 0.15
