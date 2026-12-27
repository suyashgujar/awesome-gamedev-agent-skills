extends Node
## Takes pictures of the house. SHOTS="name:x,y,z:yaw,pitch;..." OUT=folder  (needs a display, xvfb works)
var main: Node3D

func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	main = load("res://main.tscn").instantiate()
	add_child(main)
	Game.set_meta("fast", true)
	Game.autosave = false
	Game.new_game(5, 1)
	await main._enter()
	Game.state.night = int(OS.get_environment("NIGHT")) if OS.has_environment("NIGHT") else 1
	Game.state.flags["sealed"] = true
	Game.state.flags["torch"] = true
	for f: String in OS.get_environment("FLAGS").split(",", false):
		Game.state.flags[f] = true
	main.director.refresh()
	main.director._dress()
	main.pell.vanish()
	UI.fade(0.0)
	UI.hud.visible = OS.has_environment("HUD")
	main.player.set_physics_process(false)
	main.sky._next = 999.0
	for s: String in OS.get_environment("SHOTS").split(";", false):
		var p := s.split(":")
		var at := p[1].split_floats(",")
		var look := p[2].split_floats(",")
		main.player.place(Vector3(at[0], at[1] - Player.EYE, at[2]), look[0])
		main.player.looking.y = deg_to_rad(look[1])
		main.player._aim()
		main.player.torch.visible = p.size() > 3 and p[3].contains("t")
		if p.size() > 3 and p[3].contains("p"):
			var f: Vector3 = main.player.cam.global_position - main.player.cam.global_basis.z * 2.2
			main.pell.scene(Vector3(f.x, at[1] - Player.EYE, f.z), look[0])
			main.pell.play("walk")
		await get_tree().process_frame
		await get_tree().process_frame
		RenderingServer.render_loop_enabled = true       # software drawing is slow, so only draw what is kept
		for i in 2:
			await RenderingServer.frame_post_draw
		var vp := get_viewport().get_viewport_rid()
		print("%s draws %d thousand triangles" % [p[0], (RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) + RenderingServer.viewport_get_render_info(vp, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)) / 1000])
		if OS.has_environment("FIND"):           # what is near this point?
			var q := World.v3(Array(OS.get_environment("FIND").split_floats(",")))
			for m: MeshInstance3D in get_tree().root.find_children("*", "MeshInstance3D", true, false):
				var a := m.global_transform * m.get_aabb()
				if a.has_point(q): print("  ", m.get_path(), " ", a)
		get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/" + p[0] + ".png")
		RenderingServer.render_loop_enabled = false
	get_tree().quit()
