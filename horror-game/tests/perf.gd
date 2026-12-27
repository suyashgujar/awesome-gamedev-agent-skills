extends Node
## Prints how many triangles and draw calls each view settles at: SHOTS="name:x,y,z:yaw,pitch;..."
func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	var main: Node = load("res://main.tscn").instantiate()
	add_child(main)
	Game.set_meta("fast", true)
	Game.autosave = false
	Game.new_game(5, 1)
	await main._enter()
	Game.state.flags["sealed"] = true
	main.director.refresh()
	main.director._dress()
	main.pell.vanish()
	UI.fade(0.0)
	main.player.set_physics_process(false)
	var vp := get_viewport().get_viewport_rid()
	for s: String in OS.get_environment("SHOTS").split(";", false):
		var p := s.split(":")
		var at := p[1].split_floats(",")
		main.player.place(Vector3(at[0], at[1] - Player.EYE, at[2]), float(p[2].split(",")[0]))
		if p.size() > 3:          # with Mr Pell walking about
			main.pell.scene(Vector3(at[0], at[1] - Player.EYE, at[2] - 3.0), 0)
			main.pell.play("walk")
		for i in 3:
			await get_tree().process_frame
		RenderingServer.render_loop_enabled = true
		var out := []
		for i in 5:
			await RenderingServer.frame_post_draw
			var n := []
			for t: int in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]:
				n.append(RenderingServer.viewport_get_render_info(vp, t, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000)
				n.append(RenderingServer.viewport_get_render_info(vp, t, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
			out.append(n)
		RenderingServer.render_loop_enabled = false
		print("%s [seen k-tris, calls, shadow k-tris, calls] " % p[0], out)
	get_tree().quit()
