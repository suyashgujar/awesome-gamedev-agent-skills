extends Light3D
## A lamp that breathes a little, and can be switched off or fail.

@export var kind := "lamp"
var base := 1.0
var on := true: set = _set_on
var _fill: OmniLight3D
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
	visible = v

func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	match kind:
		"fire": light_energy = base * (1.0 + _noise.get_noise_1d(_t * 9.0) * 0.6)
		"bulb": light_energy = base * (0.25 if _noise.get_noise_1d(_t * 1.6) > 0.42 and fmod(_t, 0.13) > 0.06 else 1.0)
		"lamp", "sconce": light_energy = base * (1.0 + _noise.get_noise_1d(_t * 3.0) * 0.14)
	if _fill:
		_fill.light_energy = light_energy * 0.085
