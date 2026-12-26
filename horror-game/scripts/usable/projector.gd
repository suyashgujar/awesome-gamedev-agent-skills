extends Usable
## Shows the birthday film that gives the three ages.

var _beam: SpotLight3D
var _noise: AudioStreamPlayer3D

func setup() -> void:
	_beam = SpotLight3D.new()
	_beam.position = Vector3(0, 0.25, 0.25)
	_beam.rotation_degrees = Vector3(8, 180, 0)
	_beam.spot_range = 5
	_beam.spot_angle = 17
	_beam.light_energy = 3
	_beam.light_color = Color(0.95, 0.9, 0.75)
	_beam.shadow_enabled = true
	_beam.visible = false
	add_child(_beam)
	_noise = Sfx.attach("projector", self, -6, 10, false)

func prompt() -> String:
	return "Run the projector"

func use(p: Player) -> void:
	if not Game.flag("power"):
		Sfx.at("switch", global_position)
		Game.say.emit("Threaded and ready, but there is no power up here.")
		return
	_beam.visible = true
	_noise.play()
	Game.noise(global_position, 5.0)
	p.frozen = true
	p.away = true
	await UI.film(Game.state.codes.ages)
	p.frozen = false
	p.away = false
	Game.read_note("slides")
	Game.set_flag("slides_seen")
	_noise.stop()
	_beam.visible = false
