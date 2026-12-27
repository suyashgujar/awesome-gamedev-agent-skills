extends Node
## A contact sheet of models: xvfb-run godot --path . res://tests/sheet.tscn -- out.png columns size name [name:yaw] ...

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var cols := int(a[1])
	var px := int(a[2])
	var names := a.slice(3)
	var out := Image.create(cols * px, ceili(names.size() / float(cols)) * px, false, Image.FORMAT_RGB8)
	var views: Array[SubViewport] = []
	for s: String in names:
		var v := SubViewport.new()
		v.own_world_3d = true
		v.size = Vector2i(px, px)
		v.msaa_3d = Viewport.MSAA_4X
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(v)
		_stage(v, s.split(":"))
		views.append(v)
	for i in 6:
		await RenderingServer.frame_post_draw
	for i in views.size():
		var im := views[i].get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(0, 0, px, px), Vector2i(i % cols * px, i / cols * px))
	out.save_png(a[0])
	get_tree().quit()

func _stage(v: SubViewport, s: PackedStringArray) -> void:
	var m := Models.make(s[0])
	v.add_child(m)
	var b := Models.box(m)
	var r := maxf(b.size.length() / 2.0, 0.02)
	var yaw := deg_to_rad(float(s[1]) if s.size() > 1 else 28.0)
	var pitch := deg_to_rad(float(s[2]) if s.size() > 2 else -14.0)
	var c := Camera3D.new()
	v.add_child(c)
	c.fov = 30
	c.near = r * 0.05
	c.far = r * 60
	var dir := Vector3(sin(yaw) * cos(pitch), -sin(pitch), cos(yaw) * cos(pitch))
	c.position = b.get_center() + dir * r * (4.0 / (float(s[3]) if s.size() > 3 else 1.0))
	c.look_at(b.get_center())
	# name:yaw:pitch:zoom:animation:seconds:height looks at one height of a posed person
	if s.size() > 4 and s[4] != "":
		var an: AnimationPlayer = m.find_child("AnimationPlayer", true, false)
		an.play(s[4])
		an.seek(float(s[5]), true)
		an.pause()
	if s.size() > 6:
		c.position += Vector3.UP * (float(s[6]) - b.get_center().y)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.10, 0.105, 0.11)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.6, 0.66, 0.75)
	e.ambient_light_energy = 0.35
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.3
	var w := WorldEnvironment.new()
	w.environment = e
	v.add_child(w)
	for l: Array in [[Vector3(-1.4, 1.6, 1.8), Color(1, 0.86, 0.68), 3.2], [Vector3(2.2, 0.7, 0.9), Color(0.6, 0.75, 1), 1.1], [Vector3(0.6, 1.6, -2), Color(1, 0.9, 0.8), 1.8]]:
		var o := SpotLight3D.new()
		o.spot_range = r * 12
		o.spot_angle = 40
		o.spot_attenuation = 0.2
		o.light_energy = l[2] * 0.95
		o.light_color = l[1]
		o.shadow_enabled = true
		o.light_size = 0.0
		v.add_child(o)
		o.position = b.get_center() + (l[0] as Vector3).rotated(Vector3.UP, yaw - 0.4) * r * 2.0
		o.look_at(b.get_center())
	var f := MeshInstance3D.new()
	f.mesh = PlaneMesh.new()
	f.mesh.size = Vector2.ONE * r * 30
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color(0.16, 0.155, 0.15)
	f.material_override = fm
	f.position = Vector3(0, b.position.y - 0.001, 0)
	v.add_child(f)
