extends Node3D
## Photographs the Pell family for the parlour portrait: xvfb-run godot --path . res://tests/portrait.tscn -- out.png
## tools/portrait.py then ages it.
func _ready() -> void:
	get_window().size = Vector2i(1900, 1330)
	UI.queue_free()
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color(0.03, 0.03, 0.03)
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color.WHITE
	e.environment.ambient_light_energy = 0.35
	e.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.environment.ssao_enabled = true
	add_child(e)
	_person("pell", -0.33, -0.35, 1.0, 6)
	_person("ines", 0.33, -0.30, 0.98, -8)
	_person("ines", -0.32, 0.35, 0.74, 5)
	_person("ines", 0.27, 0.35, 0.73, -5)
	var wall := MeshInstance3D.new()
	wall.mesh = QuadMesh.new()
	wall.mesh.size = Vector2(8, 6)
	wall.mesh.material = load("res://materials/plaster_old.tres")
	add_child(wall)
	wall.position = Vector3(0, 1, -1.1)
	for l: Array in [[Vector3(-1.9, 2.5, 2.6), 5.5], [Vector3(2.4, 1.6, 2.2), 1.5]]:
		var o := SpotLight3D.new()
		o.light_energy = l[1]
		o.spot_range = 8
		o.spot_angle = 40
		o.light_size = 0.25
		o.shadow_enabled = true
		add_child(o)
		o.look_at_from_position(l[0], Vector3(0, 1.2, 0))
	var cam := Camera3D.new()
	cam.fov = 24
	add_child(cam)
	cam.position = Vector3(0, 1.28, 3.7)
	cam.make_current()
	for i in 6:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	get_tree().quit()

func _person(who: String, x: float, z: float, size: float, yaw: float) -> void:
	var p := Models.make(who)
	add_child(p)
	p.position = Vector3(x, 0, z)
	p.scale = Vector3.ONE * size
	p.rotation_degrees.y = yaw
	var a: AnimationPlayer = p.find_child("AnimationPlayer", true, false)
	a.play("idle")
	a.advance(0.5)
