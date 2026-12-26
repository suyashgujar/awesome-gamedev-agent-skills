extends Node
## Pictures of screens and scenes. WHAT=title,settings,clock,... OUT=folder
var main: Node3D

func _ready() -> void:
	RenderingServer.render_loop_enabled = false
	main = load("res://main.tscn").instantiate()
	add_child(main)
	Game.autosave = false
	Game.save_path = "user://none.json"
	for w: String in OS.get_environment("WHAT").split(","):
		await shot(w)
	get_tree().quit()

func snap(n: String) -> void:
	for i in 3:
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/" + n + ".png")
	RenderingServer.render_loop_enabled = false

func shot(w: String) -> void:
	Game.set_meta("fast", true)
	if w in ["title", "settings", "newgame", "controls"]:
		main.to_title()
		if w == "settings": main.menu._settings()
		if w == "newgame": main.menu._difficulty()
		if w == "controls": main.menu._controls()
		main.sky._next = 99.0
		await snap(w)
		main.menu.queue_free()
		return
	if main.player == null:
		Game.new_game(5, 1)
		await main._enter()
	var p: Player = main.player
	var h: House = main.house
	main.sky._next = 99.0
	await main.director.start_nights()
	main.pell.vanish()
	main.director.set_process(false)
	Game.state.flags["torch"] = true
	UI.hud.clear()
	match w:
		"clock", "safe", "padlock", "piano", "seating", "valves", "fusebox":
			var t := h.thing({"padlock": "shed_lock"}.get(w, w))
			for c: String in ["card_clara", "card_edith", "minute_hand", "valve_wheel"]:
				Game.state.where[c] = "pocket" if c.begins_with("card") else "used"
			p.place(t.to_global(Vector3(0, 0, 1.4)), 0)
			p.global_position.y = Game.layout.levels[["C", "G", "U", "A"][World.storey(t.global_position.y - 0.3)]]
			if w == "seating": p.place(Vector3(4.6, 0, 4.6), 45)
			else: UI._face(p, t, 9.0)
			UI.puzzle(w, t)
		"note": UI.read("ruth_letter")
		"portrait": UI.read("portrait")
		"journal":
			for n: String in ["newspaper", "house_rules", "room1_note", "nursery_note"]: Game.read_note(n)
			Game.state.where["clock"] = "x"
			Game.state.where.erase("clock")
			Game.state.where["card_clara"] = "pocket"
			Game.state.where["cellar_key"] = "pocket"
			Game.state.flags["room3_open"] = true
			UI.show_screen(JournalScreen.new(), true)
		"wardrobe": h.thing("h_hall").use(p)
		"bed": h.thing("h_bed3").use(p)
		"table": h.thing("h_table").use(p)
		"bath": h.thing("h_bath").use(p)
		"supper":
			main.director._sit_player(Vector3(4.12, -0.42, 3.1), 65)
			main.pell.scene(Vector3(2.8, 0.02, 1.42), 0)
			main.pell.play("sit")
			UI._talk.visible = true
			UI._name.text = "Mr Pell"
			UI._line.text = "You've sat in Thomas's place."
			UI._line.visible_ratio = 1
		"desk":
			p.place(Vector3(7.4, 0, 8.3), -90)
			main.pell.scene(Vector3(9.3, 0.02, 8.9), -90)
			UI._face(p, main.pell, 9.0)
		"catch":
			p.place(Vector3(7.4, 0, 6.6), 0)
			main.pell.scene(Vector3(7.4, 0, 5.58), 0)
			main.pell.play("grab")
			main.director._face_light()
			main.pell._anim.seek(0.6, true)
			UI._face(p, main.pell, 9.0)
			UI.danger(0.9)
		"chair":
			p.place(Vector3(3.3, 0, 9.5), 125)
			main.pell.scene(Pell.CHAIR, -150)
			main.pell.play("sleep")
		"item":
			Game.put("bolt_cutters", "hand")
			p.place(Vector3(7.8, 0, 10.4), 180)
			p._process(0.1)
		"film":
			Game.remove_meta("fast")
			var f := FilmStrip.new()
			f.ages = [36, 12, 7]
			f._t = 1.0
			UI.add_child(f)
			UI.move_child(f, 1)
			await snap(w)
			f.queue_free()
			return
		"phone":
			Game.remove_meta("fast")
			p.place(Vector3(9.2, 0, 24), 5)
			if true:
				UI.phone("Jo", ["Did you find the solicitor?", ">Road's shut. Car's dying.", "Sam. Do not sleep in the car again"], 90)
			for g: Node in h.tagged("gate"): g.visible = false
			main.sky.outside = true
		"arrive":
			p.place(Vector3(10.2, 0, 32.2), 8)
			for g: Node in h.tagged("gate"): g.visible = false
			main.sky.outside = true
		"car":
			p.place(Vector3(17.0, 0, 6.2), 210)
			h.lamp("garage").on = true
		"shed": p.place(Vector3(20.6, -0.05, -9.1), 0)
		"steam":
			Game.state.flags["open_passage"] = true
			h.door("passage").swing(1.7, true)
			p.place(Vector3(5.6, -3, 7.3), 90)
		"ines":
			h.door("cell").swing(1.7, true)
			p.place(Vector3(2.6, -3, 10.2), 120)
			UI._face(p, h.thing("ines"), 9.0)
		"thomas": p.place(Vector3(4.4, 0, 10.6), 62)
		"guests":
			Game.state.night = 5
			main.director._dress()
			p.place(Vector3(5.2, 0, 4.6), 65)
	Engine.time_scale = 5.0 if w == "phone" else 1.0
	for i in 30:
		await get_tree().process_frame
	await snap(w)
	get_tree().paused = false
	UI._talk.visible = false
	UI.close()
	UI.danger(0)
	Game.state.where.erase("bolt_cutters")
