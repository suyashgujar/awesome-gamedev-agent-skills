class_name Director extends Node3D
## Runs the evening, the nights, being caught, and the endings. Also bells, creaks and weather.

const BED := Vector3(2.6, 3.23, 10.2)
const HOME := Vector3(5.2, 0.02, 5.3)
var house: House
var player: Player
var pell: Pell
var sky: Weather
var step := ""                          # where we are in the first evening
var over := false
var _creaks: Array = []
var _creak_wait := 0.0
var _wires: Array = []
var _tension := 0.0
var _extra: Array[Node] = []
var _heart := 0.0
var _air := ""
var _bed_scare := 60.0

func _ready() -> void:
	add_to_group("director")
	pell.caught.connect(_caught)
	for c: Array in Game.layout.creaks:
		_creaks.append(World.v3(c))
	Game.flag_changed.connect(_on_flag)

func refresh() -> void:
	get_tree().call_group("usable", "restore")

func secs(t: float) -> void:
	await get_tree().create_timer(0.02 if Game.has_meta("fast") else t, false).timeout

func until(ok: Callable) -> void:
	while not ok.call():
		await get_tree().process_frame

## Doors may stay shut during the first evening. Returns true when the player may open this one.
func may_open(d: Door) -> bool:
	if int(Game.state.night) > 0:
		return true
	var ok := {"arrive": ["front"], "desk": [], "supper": ["dining"], "upstairs": ["dining", "room3"], "walk": ["room3"]}
	if d.id in ok.get(step, []):
		return true
	Game.say.emit("I just came in out of that rain." if d.id == "front" else "Not my room." if d.global_position.y > 2 else "Locked.")
	return false

# ---- the first evening
func prologue() -> void:
	Game.state.night = 0
	step = "arrive"
	for f: String in ["open_front", "open_room3"]:
		Game.state.flags[f] = true
	refresh()
	pell.vanish()
	for g: Node in house.tagged("gate"):          # standing open when you arrive, shut ever after
		g.visible = false
	player.place(Vector3(8.75, 0.0, 32.2), 8)
	player.may_run = true
	player.frozen = true
	await UI.fade(1.0, 0.01)
	await UI.card("11 November, 11.10 at night\n\nThe sign said Fell Road was closed.\nThen the engine light came on.\nThe only lamp for miles belongs to a guest house.", 6.0)
	Sfx.ui("body_fall", -14)
	await UI.fade(0.0, 2.5)
	player.frozen = false
	Game.say.emit("Rain, and no signal to speak of. The guest house it is.")
	UI.phone("Jo", ["Did you find the solicitor?", ">Road's shut. Car's dying.", "Sam. Do not sleep in the car again", ">There's a guest house, light's on", "Good. Text me when you're in bed"], 5.0)
	await until(func() -> bool: return World.room_at(player.global_position) == "hall")
	step = "desk"
	house.door("front").swing(0.0)
	Game.say.emit("Hello? There's a bell on the desk.")
	while (await Game.flag_changed) != "bell_rung":
		pass
	pell.scene(Vector3(4.6, 0.02, 9.2), 90)
	await secs(1.6)
	house.door("parlour").swing(1.6)
	await pell.walk_to(Vector3(7.7, 0.02, 9.6))
	house.door("parlour").swing(0.0)
	_turn_to_player()
	var a: int = await UI.talk(player, pell, [
		["Mr Pell", "There you are. And in all this weather."],
		["Sam", "Sorry, I know it's late. My car's given up. Do you have a room?"],
		["Mr Pell", "Room 3. It's made up. I keep it made up.", ["Were you expecting someone?", "Thank you. Just the one night."]],
	])
	await UI.talk(player, pell, [
		["Mr Pell", "Oh, always." if a == 0 else "That's what everybody says."],
		["Mr Pell", "I'm Mr Pell. Would you sign the book for me? I like to know who's at home."],
	])
	Game.set_flag("may_sign")
	Game.say.emit("The guest book is on the desk.")
	await until(func() -> bool: return Game.flag("signed"))
	_turn_to_player()
	await UI.talk(player, pell, [
		["Mr Pell", "S. Harrow."],
		["Mr Pell", "Well. Supper's on the table. We eat together in this house."],
	])
	step = "supper"
	house.door("dining").swing(-1.6)
	var seat := Trigger.new()
	seat.text = "Sit down"
	seat.size = Vector3(0.6, 1.1, 0.6)
	add_child(seat)
	seat.global_position = Vector3(4.05, 0.5, 3.1)
	pell.walk_to(Vector3(3.4, 0.02, 1.35))
	await seat.used
	seat.queue_free()
	await UI.fade(1.0, 0.5)
	pell.scene(Vector3(2.8, 0.02, 1.42), 0)
	pell.play("sit")
	_sit_player(Vector3(4.12, -0.42, 3.1), 90)
	house.door("dining").swing(0.0, true)
	await UI.fade(0.0, 1.0)
	player.frozen = true
	Sfx.ui("cutlery", -10)
	await secs(2.0)
	var b: int = await UI.talk(player, pell, [
		["Mr Pell", "You've sat in Thomas's place."],
		["Sam", "Oh. Sorry, should I move?"],
		["Mr Pell", "No, no. It suits you."],
		["Mr Pell", "Have you family, S. Harrow?", ["My mother died when I was small.", "Not really. What about you?"]],
	])
	Sfx.ui("cutlery", -12)
	await UI.talk(player, pell, [
		["Mr Pell", "She didn't, you know. Not when you think." if b == 0 else "Oh yes. A wife, a girl and a boy."],
		["Sam", "Sorry?" if b == 0 else "Are they here?"],
		["Mr Pell", "The soup. It doesn't keep. Not as long as you'd think." if b == 0 else "They will be. We're nearly all together again."],
		["Mr Pell", "I lock up at ten. It's for everybody's comfort."],
		["Mr Pell", "Up the stairs, along to the left, Room 3. Sleep well, Sam."],
	])
	await UI.fade(1.0, 0.8)
	pell.vanish()
	player.set_physics_process(true)
	player.place(Vector3(5.1, 0.02, 2.3), -90)
	step = "upstairs"
	await UI.fade(0.0, 0.8)
	player.frozen = false
	Game.say.emit("I only wrote S. in that book.")
	await until(func() -> bool: return World.room_at(player.global_position) == "room3")
	Game.set_flag("may_sleep")
	UI.phone("Jo", ["In bed?", ">Nearly. Old place. Owner's sweet", ">Bit odd. He called me Sam", "That IS your name", ">I never told him"], 6.0)
	Game.say.emit("My case is by the window. Then bed.")
	while (await Game.flag_changed) != "slept":
		pass
	await _night_walk()

func _night_walk() -> void:
	player.frozen = true
	await UI.fade(1.0, 2.0)
	step = "walk"
	Game.state.flags["night_walk"] = true
	Game.state.flags["torch"] = true
	for l: String in ["parlour", "dining", "kitchen", "landing_back", "hall_back", "room3"]:
		house.lamp(l).on = false
	refresh()
	player.place(BED, -90)
	await secs(1.5)
	Sfx.ui("chime", -14)
	await UI.card("2.07 in the morning", 2.5)
	await UI.fade(0.0, 2.0)
	player.frozen = false
	UI.phone("Jo", ["Sam", "I looked up Pell House", "It shut in 1991", ">Message not sent"], 7.0)
	Game.say.emit("Somebody is turning pages downstairs.")
	var paper := get_tree().create_timer(5.0, false)
	paper.timeout.connect(func() -> void: Sfx.at("paper", Vector3(8.6, 1.1, 8.9), 6, 1.0, 40))
	await until(func() -> bool: return Game.flag("read_guestbook"))
	await until(func() -> bool: return UI.screen == null)
	player.frozen = true
	var behind := player.global_position - Vector3(1.4, 0, 0)
	pell.scene(Vector3(maxf(behind.x, 6.7), 0.02, player.global_position.z), 90)
	Sfx.ui("sting_soft", -4)
	await secs(1.2)
	await UI.talk(player, pell, [
		["Mr Pell", "You were seven. You had a tooth out, just here."],
		["Sam", "I've never been here before."],
		["Mr Pell", "You ran off before pudding. But I've kept your place."],
		["Mr Pell", "Welcome home, Thomas."],
	])
	player.frozen = true
	Sfx.ui("sting_catch", -4)
	await UI.fade(1.0, 0.12)
	Sfx.ui("body_fall")
	await secs(2.0)
	start_nights()

func _turn_to_player() -> void:
	var d := player.global_position - pell.global_position
	pell.rotation.y = atan2(d.x, d.z)

func _sit_player(at: Vector3, yaw: float) -> void:
	player.frozen = true
	player.set_physics_process(false)
	player.place(at, yaw)

# ---- the nights
func start_nights() -> void:
	Game.state.flags = {"sealed": true, "torch": Game.flag("torch")}
	Game.state.notes = []
	Game.state.night = 1
	await begin_night(true)

func begin_night(card := true) -> void:
	step = ""
	UI.stop_talk()
	UI.close()
	if player.hiding:
		player.leave_hiding()
	player.frozen = true
	player.away = false
	player.set_physics_process(true)
	player.place(BED, -90)
	player.torch.visible = false
	player.breath = 1.0
	pell.vanish()
	UI.danger(0.0)
	_set_bottles()                                 # everything else keeps its place from night to night
	refresh()
	_dress()
	Game.save()
	if card:
		await UI.fade(1.0, 0.01)
		var stage := Game.stage()
		var t: String = Data.NIGHT_LINES[stage]
		var words := ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN"]
		if Game.nights() - int(Game.state.night) == 0:
			t = Data.NIGHT_LINES[5]
		await UI.card("NIGHT %s\n\n%s" % [words[int(Game.state.night)], t.get_slice("\n\n", 1)], 4.5)
	pell.begin_night(HOME)
	await UI.fade(0.0, 1.6)
	player.frozen = false
	if int(Game.state.night) == 1 and Settings.at("tips") and not Game.flag("room3_open"):
		Game.say.emit("Room 3. Locked in. Those marks on the wall by the door, low down... I know those." )

## Something to throw. He tidies the empties back into place every day.
const BOTTLES := {"bottle": Vector3(13.3, 0.87, 2.72), "bottle_2": Vector3(10.35, -3.0, 9.6), "bottle_3": Vector3(6.25, 3.2, 5.3)}

func _set_bottles() -> void:
	for b: String in BOTTLES:
		if Game.where(b) != "hand":
			Game.state.where[b] = "at:%.2f,%.2f,%.2f" % [BOTTLES[b].x, BOTTLES[b].y, BOTTLES[b].z]
	Game.items_changed.emit()

## The house gets worse each night.
func _dress() -> void:
	for n: Node in _extra:
		n.queue_free()
	_extra.clear()
	_wires.clear()
	var stage := Game.stage()
	for w: Dictionary in Game.layout.wires:
		if int(w.night) <= stage and not Game.flag("wire_%s" % str(w.p)):
			_lay_wire(w)
	var d := house.door("parlour_dining")
	d.set_boarded(stage >= 3 and not Game.flag("pried_parlour_dining"))
	house.door("room1").set_boarded(false)
	var liked := get_tree().get_nodes_in_group("hide").filter(func(h: HideSpot) -> bool: return h.style == "wardrobe" and int(Game.state.hides.get(h.id, 0)) > 0)
	liked.sort_custom(func(a: HideSpot, b: HideSpot) -> bool: return int(Game.state.hides[a.id]) > int(Game.state.hides[b.id]))
	for h: HideSpot in get_tree().get_nodes_in_group("hide"):
		h.nailed = false
	for i in mini(liked.size(), [0, 0, 0, 1, 1, 2][stage]):
		liked[i].nailed = true
	for l: Node in get_tree().get_nodes_in_group("lamp"):
		l.on = not (stage >= 4 and l.name in ["landing", "landing_back", "hall_back", "room1", "utility"])
	house.lamp("carlight").on = false
	for g: Node in house.tagged("gate"):
		g.visible = true
	var guests := [[Vector3(1.5, -0.3, 3.1), 90.0, 2], [Vector3(2.8, -0.3, 4.8), 180.0, 3], [Vector3(7.4, 3.2, 1.0), 0.0, 4], [Vector3(2.0, 3.2, 11.4), 160.0, 5]]
	for g: Array in guests:
		if stage >= g[2]:
			var m := Models.make("mannequin")
			World.cast_everywhere(m)
			add_child(m)
			m.global_position = g[0]
			m.rotation_degrees.y = g[1]
			_extra.append(m)

func _lay_wire(w: Dictionary) -> void:
	var n := Node3D.new()
	add_child(n)
	n.position = World.v3(w.p) + Vector3(0, 0.16, 0)
	n.rotation_degrees.y = w.r
	var line := MeshInstance3D.new()
	line.mesh = CylinderMesh.new()
	line.mesh.top_radius = 0.003
	line.mesh.bottom_radius = 0.003
	line.mesh.height = 2.6
	line.rotation.z = PI / 2
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.75, 0.72, 0.66)
	m.metallic = 0.6
	m.roughness = 0.35
	line.material_override = m
	n.add_child(line)
	for x: float in [-0.6, 0.0, 0.6]:
		var b := Models.make("bell_wire")
		n.add_child(b)
		b.position.x = x
	_extra.append(n)
	_wires.append([n, "wire_%s" % str(w.p), w])

func _on_flag(id: String) -> void:
	if id == "nursery_seen" and pell.state == Pell.ROUNDS:
		pell.tea_in = minf(pell.tea_in, 60.0)

func _caught() -> void:
	if over:
		return
	UI.stop_talk()
	UI.close()
	var item := Game.in_hand()
	if player.hiding:
		player.leave_hiding()
	player.frozen = true
	player.torch.visible = false
	if item != "":
		player.drop()
	var d := pell.global_position - player.global_position
	d.y = 0
	d = d.normalized() if d.length() > 0.05 else -player.global_basis.z
	pell.global_position = player.global_position + d * 1.02
	pell.rotation.y = atan2(-d.x, -d.z)
	pell.play("grab")
	Sfx.bed("music", "", 0, 0.2)
	Sfx.ui("sting_catch", 1)
	player.shake(0.9)
	_face_light()
	var t := 0.0
	while t < 1.05 and not Game.has_meta("fast"):
		UI._face(player, pell, get_process_delta_time() * 3.0)
		UI.danger(t)
		await get_tree().process_frame
		t += get_process_delta_time()
	await UI.fade(1.0, 0.1)
	pell.vanish()
	Sfx.ui("body_fall")
	await secs(1.2)
	Game.state.caught = int(Game.state.caught) + 1
	Game.state.night = int(Game.state.night) + 1
	if int(Game.state.night) > Game.nights():
		ending("caught")
		return
	await UI.card("\"%s\"" % Data.CATCH_LINES[(int(Game.state.caught) - 1) % Data.CATCH_LINES.size()], 2.2)
	begin_night()

## A little light from below, so the face is the last thing you see.
func _face_light() -> void:
	var o := OmniLight3D.new()
	o.light_color = Color(1.0, 0.78, 0.55)
	o.light_energy = 0.9
	o.omni_range = 1.6
	player.cam.add_child(o)
	o.position = Vector3(0.1, -0.5, -0.35)
	get_tree().create_timer(1.6, false).timeout.connect(o.queue_free)

# ---- endings
func ending(kind: String) -> void:
	if over:
		return
	if kind == "car" and not await _drive():
		return
	over = true
	player.frozen = true
	UI.in_game = false
	UI.danger(0.0)
	if kind == "front":
		Sfx.ui("door_open")
	pell.vanish()
	Sfx.hush(1.5)
	await UI.fade(1.0, 1.0 if kind != "car" else 2.5)
	if kind == "caught":
		await _supper()
	elif Game.flag("ines_free"):
		kind = "together"
	Game.set_meta("ending", kind)
	Sfx.bed("music", "ending", -6, 1.0)
	await secs(1.5)
	await UI.card(Data.ENDINGS[kind][0], 3.0, 64)
	await UI.card(Data.ENDINGS[kind][1], 13.0, 30)
	var got := 0
	for l: Array in Data.LEADS:
		got += int(bool(Game.flag(l[1])))
	await UI.card("Nights used: %d of %d\nTimes caught: %d\nTime: %d minutes\n\n%s" % [mini(int(Game.state.night), Game.nights()), Game.nights(), int(Game.state.caught), int(Game.state.time / 60.0),
		"" if kind == "together" else "Someone in the cellar never came home." if kind != "caught" else "There are three other ways this could have ended."], 7.0, 28)
	Game.delete_save()
	Sfx.bed("music", "", 0, 2.0)
	await secs(1.0)
	get_tree().get_first_node_in_group("main").to_title()

## Three turns of the starter while he comes for you.
const CAR_DOOR := Vector3(17.2, 0, 8.8)      # where he has to stand to drag you out

func _drive() -> bool:
	_sit_player(Vector3(18.7, -0.25, 11.05), 180)
	player.frozen = true
	var was := pell.state
	if was != Pell.ASLEEP:
		pell.last_seen = CAR_DOOR
	for i in 3:
		Sfx.at("crank", player.global_position, 4, 1.0, 60)
		if was != Pell.ASLEEP:
			Game.noise(CAR_DOOR, 80.0, false)
		var t := 0.0
		while t < 2.4:
			await get_tree().physics_frame
			t += 1.0 if Game.has_meta("fast") else get_physics_process_delta_time()
			player.shake(0.1)
			if pell.state == Pell.SCENE:             # he got there first
				return false
			if pell.global_position.distance_to(CAR_DOOR) < 1.5 and pell.state not in [Pell.ASLEEP, Pell.GONE]:
				player.set_physics_process(true)
				player.place(Vector3(17.2, 0.02, 9.0), 0)
				pell._catch()
				return false
	Sfx.at("engine_start", player.global_position, 6, 1.0, 60)
	Sfx.at("shutter", player.global_position, 4, 1.0, 60)
	var m := house.thing("shutter").get_node("Model") as Node3D
	var glow := SpotLight3D.new()
	glow.light_energy = 6
	glow.spot_range = 22
	glow.spot_angle = 38
	add_child(glow)
	glow.global_position = Vector3(18.7, 0.8, 11.3)
	glow.rotation_degrees = Vector3(-3, 180, 0)
	var tw := create_tween()
	tw.tween_property(m, "position:y", 2.2, 0.05 if Game.has_meta("fast") else 2.8)
	await tw.finished
	return true

func _supper() -> void:
	for l: String in ["dining"]:
		house.lamp(l).on = true
	_sit_player(Vector3(4.12, -0.42, 3.1), 90)
	pell.scene(Vector3(2.8, 0.02, 1.42), 0)
	pell.play("sit")
	pell.state = Pell.SCENE
	for g: Array in [[Vector3(1.5, -0.3, 3.1), 90.0], [Vector3(2.8, -0.3, 4.8), 180.0]]:
		var m := Models.make("mannequin")
		World.cast_everywhere(m)
		add_child(m)
		m.global_position = g[0]
		m.rotation_degrees.y = g[1]
	await UI.fade(0.0, 3.0)
	await UI.talk(player, pell, [["Mr Pell", "There. All of us."], ["Mr Pell", "Elbows off the table, Thomas."]])
	player.frozen = true
	await UI.fade(1.0, 3.0)

# ---- every frame: air, music, bells, creaks, heartbeat
func _process(dt: float) -> void:
	if over or not is_instance_valid(player):
		return
	if int(Game.state.night) > 0 and not player.frozen:
		Game.state.time = float(Game.state.time) + dt
	var room := World.room_at(player.global_position)
	var out := room == "outside"
	var air := "rain" if out else "amb_cellar" if player.global_position.y < -1.2 else "amb_house"
	if air != _air:
		_air = air
		Sfx.bed("air", air, -9 if out else -10)
		Sfx.bed("weather", "wind" if out or room == "attic" else "" if air == "amb_cellar" else "rain_in", -15)
	sky.outside = out
	if int(Game.state.night) < 1:
		return
	_danger(dt)
	_traps(dt)

func _danger(dt: float) -> void:
	var chase := pell.state == Pell.CHASE
	var near := 0.0
	if pell.visible and pell.state != Pell.SCENE:
		var d := pell.global_position - player.global_position
		d.y *= 2.0
		near = clampf(1.0 - d.length() / 9.0, 0, 1)
	var goal := 1.0 if chase else near * (0.75 if pell.state != Pell.ASLEEP else 0.2)
	_tension = move_toward(_tension, goal, dt * (1.5 if goal > _tension else 0.35))
	UI.danger(_tension * 0.55)
	Sfx.bed("music", "chase" if chase else "", -8, 0.25 if chase else 3.0)
	_heart -= dt
	if _tension > 0.3 and _heart <= 0.0 and not player.frozen:
		_heart = lerpf(1.25, 0.55, _tension)
		Sfx.ui("heart", lerpf(-20, -5, _tension))

func _traps(dt: float) -> void:
	_creak_wait -= dt
	var p := player.global_position
	var moving := Vector2(player.velocity.x, player.velocity.z).length()
	if moving > 0.4 and _creak_wait <= 0.0:
		for c: Vector3 in _creaks:
			if absf(c.y - p.y) < 0.5 and Vector2(c.x - p.x, c.z - p.z).length() < 0.42:
				_creak_wait = 2.5
				Sfx.at("creak", c, -14 if player.crouching else 0)
				Game.noise(c, 3.0 if player.crouching else 10.0)
	for w: Array in _wires.duplicate():
		var n: Node3D = w[0]
		var l := n.to_local(p)
		if absf(l.y + 0.16) < 0.5 and absf(l.z) < 0.16 and absf(l.x) < 1.2 and moving > 0.2:
			_wires.erase(w)
			_extra.erase(n)
			n.queue_free()
			if player.crouching:                 # slow and low, you can unhook it
				Game.set_flag(w[1])
				Game.say.emit("A bell wire. Unhooked it.")
				Sfx.at("wire_bell", p, -24)
			else:
				Sfx.at("wire_bell", p, 4, 1.0, 40)
				Game.noise(p, 18.0)
				Game.say.emit("Bells. He strung bells across the floor.")
	_bed_scare -= dt
	if _bed_scare <= 0.0:                          # the house talks to itself now and then
		_bed_scare = randf_range(45, 110)
		if pell.state in [Pell.ROUNDS, Pell.TEA, Pell.SITTING] and not player.frozen:
			var a := randf() * TAU
			Sfx.at(["creak", "thud", "door_close", "whisper"].pick_random(), p + Vector3(cos(a) * 6, 1, sin(a) * 6), -9, 0.85)
