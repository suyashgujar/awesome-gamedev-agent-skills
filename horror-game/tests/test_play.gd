extends Check
## Plays whole games: walks the real house with the real controls and uses real objects, for every ending.

var done_boxes := {}

func run() -> void:
	await evening()
	await full_game(11, "together", "front")
	await full_game(402, "car", "car")
	await full_game(77, "front", "front")
	await caught_out()

# ---- the first evening, start to finish
func evening() -> void:
	await start_game(3)
	var d := world_dir
	d.prologue()
	await until(func() -> bool: return not player.frozen, "evening starts")
	player.global_position = Vector3(8, 0.1, 14.5)
	await use(house.door("front"))
	await go(Vector3(7.6, 0, 9.0), "into the hall")
	await until(func() -> bool: return d.step == "desk", "arrives at the desk")
	await frames(30)
	await use(house.thing("bell"))
	await until(func() -> bool: return Game.flag("may_sign"), "Pell greets the guest")
	ok(pell.visible and pell.global_position.distance_to(player.global_position) < 6, "Pell came to the desk")
	await use(house.thing("guestbook"))
	await until(func() -> bool: return d.step == "supper", "asked to supper")
	await frames(20)
	await go(Vector3(5.2, 0, 3.0), "to the dining room")
	var seat: Trigger = d.get_children().filter(func(n: Node) -> bool: return n is Trigger)[0]
	await use(seat)
	await until(func() -> bool: return d.step == "upstairs", "supper ends")
	ok(not player.frozen or await until(func() -> bool: return not player.frozen, "control returns after supper"), "control after supper")
	ok(player.is_physics_processing(), "body works after sitting")
	await go(Vector3(3.6, 3.2, 10.4), "up to Room 3")
	await until(func() -> bool: return Game.flag("may_sleep"), "bed offered")
	await use(house.thing("suitcase_mine"))
	ok(Game.flag("torch"), "torch found")
	await use(house.thing("bed"))
	await until(func() -> bool: return d.step == "walk", "wakes at night")
	await until(func() -> bool: return not player.frozen, "control after waking")
	await go(Vector3(7.6, 0, 9.0), "down to the desk")
	await use(house.thing("guestbook"))
	ok(UI.screen is NoteScreen, "guest book page opens")
	UI.close()
	await until(func() -> bool: return int(Game.state.night) == 1 and not player.frozen, "night one begins")
	ok(house.door("room3").locked, "locked in on night one")
	ok(Game.flag("sealed") and Game.flag("torch"), "house sealed, torch kept")

# ---- a whole game
func full_game(rng_seed: int, want: String, exit_by: String) -> void:
	print("-- seed ", rng_seed, " to ", want)
	done_boxes.clear()
	await start_game(rng_seed)
	await first_night()
	await until(func() -> bool: return not player.frozen, "control on night one")
	var door := house.door("room3")
	door.use(player)
	ok(door.locked and not door.open, "Room 3 is locked")
	await use(house.thing("floorboard"))
	await take("room3_key")
	await use(house.thing("card_thomas"))
	door.use(player)
	ok(not door.locked, "Room 3 unlocks")
	await gather(["MAIN"])
	# clock, by its buttons
	await use(house.thing("clock"))
	await use(house.thing("clock"))
	ok(UI.screen is PuzzleScreen, "clock screen opens")
	for i in 24:
		if Game.flag("clock_done"): break
		if int(Game.flag("clock_time", [3, 0])[1]) != int(Game.state.codes.clock[1]):
			press("On 5")
		else:
			press("On an hour")
	ok(Game.flag("clock_done"), "clock solved with its buttons")
	await until(func() -> bool: return UI.screen == null and not player.frozen, "clock screen closes")
	await take("cellar_key")
	unlock("cellar")
	await gather(["MAIN", "CELLAR"])
	await use(house.thing("musicbox"))
	await use(house.thing("musicbox"))
	await until(func() -> bool: return Game.flag("melody_known"), "music box plays")
	await use(house.thing("piano"))
	for n: float in Game.state.codes.melody:
		press("%s\n%d" % [Rules.NOTES[int(n)], int(n) + 1])
	ok(Game.flag("piano_done"), "piano solved")
	UI.close()
	await take("attic_key")
	await go(Vector3(8.4, 3.2, 10.9), "to the ladder")
	await use(house.thing("ladder_up"))
	await until(func() -> bool: return player.global_position.y > 6 and not player.frozen, "climbs to the attic")
	await gather(["ATTIC"])
	await climb_down()
	# power
	await use(house.thing("fusebox"))
	press("Throw the main switch")
	ok(not Game.flag("power"), "default switches do not give power")
	for i in 6:
		if house.thing("fusebox").on[i] != (i in Rules.NEEDED):
			press_part(Rules.CIRCUITS[i][0])
	press("Throw the main switch")
	ok(Game.flag("power"), "power on")
	UI.close()
	save_and_load_check()
	await use(house.thing("ladder_up"))
	await until(func() -> bool: return player.global_position.y > 6 and not player.frozen, "back up")
	await use(house.thing("projector"))
	await until(func() -> bool: return Game.flag("slides_seen"), "film shown")
	UI.close()
	await use(house.thing("suitcase_ruth"))
	UI.close()
	await take("room2_key")
	await climb_down()
	unlock("room2")
	await gather(["ROOM2"])
	await use(house.thing("card_edith"))
	# nursery
	await use(house.thing("lift_g"))
	await until(func() -> bool: return World.room_at(player.global_position) == "nursery" and not player.frozen, "rides to the nursery")
	await use(house.thing("card_clara"))
	await use(house.thing("dollhouse"))
	await take("back_key")
	await gather(["NURSERY"])
	house.door("nursery").use(player)
	ok(not house.door("nursery").locked, "nursery unbolts from inside")
	# table, sideboard, office, safe
	await use(house.thing("seating"))
	var table: Usable = house.thing("seating")
	for i in [1, 2, 3]:
		for k in 5:
			if table.seats()[i] == table.RIGHT[i]: break
			table.swap(i)
	ok(Game.flag("seating_done"), "seating solved")
	UI.close()
	await use(house.thing("sideboard"))
	await take("office_key")
	unlock("office")
	ok(not house.door("office_back").locked, "one key opens both office doors")
	await use(house.thing("room4_key"))
	await use(house.thing("safe"))
	ok(not house.thing("safe").enter([1, 2, 3]), "wrong safe numbers do nothing")
	ok(house.thing("safe").enter(Game.state.codes.ages.map(func(v: float) -> int: return int(v))), "safe opens")
	UI.close()
	await take("front_key")
	unlock("room4")
	await use(house.thing("ines_note"))
	UI.close()
	await gather(["ROOM4"])
	# yard
	unlock("back")
	await use(house.thing("shed_lock"))
	ok(house.thing("shed_lock").enter(Game.state.codes.shed.map(func(v: float) -> int: return int(v))), "shed lock opens")
	UI.close()
	await gather(["YARD"])
	# boiler
	await fetch("valve_wheel", house.thing("valves"))
	ok(Game.where("valve_wheel") == "used", "wheel fitted")
	await use(house.thing("valves"))
	for a in 5:
		for b in 5:
			for c in 5:
				if not Game.flag("steam_off") and Rules.gauges([a, b, c]) == Game.state.codes.valves.map(func(v: float) -> int: return int(v)):
					var goal := [a, b, c]
					for w in 3:
						while house.thing("valves").turns[w] != goal[w] and not Game.flag("steam_off"):
							press("Turn wheel %d" % (w + 1))
	ok(Game.flag("steam_off"), "boiler solved")
	UI.close()
	await frames(3)
	if want == "together":
		await fetch("winch_handle", house.thing("well"))
		await use(house.thing("well"))
		await take("cell_key")
		unlock("cell")
		await use(house.thing("ines"))
		await until(func() -> bool: return Game.flag("ines_free"), "Ines agrees to come")
	if exit_by == "car":
		await use(house.thing("medcab"))
		await take("sedative")
		await use(house.thing("tea"))
		ok(Game.flag("tea_drugged"), "tea is drugged")
		pell.visible = true
		pell.grace = 999.0            # deaf and blind for this part; test_pell covers his senses
		pell.global_position = Pell.TRAY
		pell.state = Pell.TEA
		pell._wait = 1.0
		await until(func() -> bool: return pell.state == Pell.ASLEEP, "Pell drinks and sleeps", 6000)
		await go(pell.global_position + Vector3(1.1, 0, -0.4), "up to the sleeping Pell")
		await use(pell._key)
		ok(Game.has("car_key"), "car key taken")
		await fetch("battery", house.thing("car"))
		await fetch("petrol", house.thing("car"))
		ok(Game.flag("car_ready"), "car is ready")
	else:
		await use(house.thing("frontdoor"))
		ok(Game.flag("fd_key"), "front door unlocked")
		await fetch("bolt_cutters", house.thing("frontdoor"))
		ok(Game.flag("fd_chain"), "chain cut")
		await fetch("crowbar", house.thing("frontdoor"))
		ok(Game.flag("fd_boards"), "boards off")
		await frames(2)
		ok(Game.flag("frontdoor_open"), "door is ready")
	Game.remove_meta("ending") if Game.has_meta("ending") else null
	if exit_by == "car":
		await use(house.thing("car"))
	else:
		await use(house.thing("frontdoor"))
	await until(func() -> bool: return Game.has_meta("ending"), "an ending plays", 3000)
	ok(Game.get_meta("ending", "") == want, "ending is %s, got %s" % [want, Game.get_meta("ending", "none")])
	await until(func() -> bool: return is_instance_valid(main.menu), "back at the title", 3000)
	main.menu.queue_free()
	main.menu = null
	await frames(3)

func caught_out() -> void:
	await start_game(9)
	await first_night()
	Game.remove_meta("ending")
	for n in Game.nights():
		await until(func() -> bool: return not player.frozen or Game.has_meta("ending"), "night %d begins" % (n + 1))
		ok(int(Game.state.night) == n + 1, "night count %d" % (n + 1))
		if n == 1:                               # caught inside a wardrobe with something in hand
			Game.put("bolt_cutters", "hand")
			house.thing("h_room3").use(player)
			ok(player.hiding != null, "hides")
		if n == 2:
			house.thing("safe").use(player)      # caught at a puzzle
		if n == 3:
			player.global_position = Vector3(7.4, 3.3, 5)
			player.crouching = true
		pell._catch()
		await frames(3)
		if n < Game.nights() - 1:
			await until(func() -> bool: return int(Game.state.night) == n + 2 and not player.frozen, "wakes on night %d" % (n + 2))
			ok(UI.screen == null and player.hiding == null and not player.shape.disabled and player.is_physics_processing(), "body and screens are normal on night %d" % (n + 2))
			var from := player.global_position
			Input.action_press("forward")
			await frames(30)
			Input.action_release("forward")
			ok(from.distance_to(player.global_position) > 0.4, "can walk on night %d" % (n + 2))
			if n == 1:
				ok(Game.where("bolt_cutters").begins_with("at:"), "dropped tool stays in the world")
	await until(func() -> bool: return Game.has_meta("ending"), "the family supper", 3000)
	ok(Game.get_meta("ending", "") == "caught", "fail ending")

# ---- save in the middle and compare
func save_and_load_check() -> void:
	Game.autosave = true
	Game.save()
	Game.autosave = false
	var before := JSON.stringify(Game.state)
	ok(not Game.read_save().is_empty(), "save file is readable")
	ok(Game.load_game(), "loads")
	var hand := Game.in_hand()
	ok(hand == "", "hands are empty after loading")
	var a: Dictionary = JSON.parse_string(before)
	for f: String in a.flags:
		ok(Game.state.flags.has(f), "flag %s survives saving" % f)
	Game.items_changed.emit()
	world_dir.refresh()
	ok(house.thing("clock").prompt() == "" and house.thing("piano").part("panel").rotation.x > 1.0, "solved puzzles stay solved after loading")
	var f := FileAccess.open(Game.save_path, FileAccess.WRITE)
	f.store_string("{ broken")
	f.close()
	ok(Game.read_save().is_empty(), "a damaged save is ignored")
	Game.delete_save()

# ---- the bot's hands and feet
func until(good: Callable, label: String, limit := 1500) -> bool:
	if not fast:
		limit *= 8
	for i in limit:
		if good.call():
			return true
		await get_tree().physics_frame
	ok(false, label)
	return false

func unlock(id: String) -> void:
	var d := house.door(id)
	d.use(player)
	ok(not d.locked, "unlock " + id)

func climb_down() -> void:
	await go(Vector3(9.3, 6.1, 7.5), "to the hatch")
	house.thing("ladder_down").use(player)
	await until(func() -> bool: return player.global_position.y < 5 and not player.frozen, "climbs down")

func find_item(item: String) -> Pickup:
	for p: Node in get_tree().get_nodes_in_group("usable"):
		if p is Pickup and p.item == item and p.visible and not p.is_queued_for_deletion():
			return p
	return null

func take(item: String) -> void:
	var p := find_item(item)
	ok(p != null, "%s is lying somewhere (%s)" % [item, Game.where(item)])
	if p:
		await use(p)
		ok(Game.has(item), "take " + item)

func fetch(item: String, target: Usable) -> void:
	if not Game.has(item):
		await take(item)
	await use(target)

func gather(regions: Array) -> void:
	for c: Dictionary in Game.containers():
		if c.region in regions and not done_boxes.has(c.id):
			done_boxes[c.id] = true
			var node: Usable = house.thing(c.id)
			if node.prompt() != "":
				await use(node)
	for s: Dictionary in Game.layout.spots:
		if s.region in regions and not s.bulky:
			for item: String in Game.state.where:
				if Game.state.where[item] == "spot:" + s.id:
					await take(item)
					break

func use(u: Usable) -> void:
	if u == null:
		ok(false, "thing exists")
		return
	await go(stand_near(u), "to " + (u.id if u.id else str(u.cfg)))
	var label := u.prompt()
	ok(label != "", "%s offers something" % (u.id if u.id else str(u.cfg)))
	if u.hold > 0.0:
		u.hold_step(player, 0.0)
	u.use(player)
	await frames(2)

func stand_near(u: Usable) -> Vector3:
	var aim := u.aim_point()
	var map := pell.get_world_3d().navigation_map
	var best := player.global_position
	var score := INF
	for k in 16:
		for ring: float in [0.75, 1.15]:
			var y: float = aim.y - 1.0 if World.storey(aim.y - 0.3) != 3 else 6.1
			var at := NavigationServer3D.map_get_closest_point(map, Vector3(aim.x + cos(TAU * k / 16) * ring, y, aim.z + sin(TAU * k / 16) * ring))
			var e := at + Vector3.UP * Player.EYE
			var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(e, e + (aim - e).normalized() * 2.1, Player.POINT))
			var seen: bool = hit and hit.collider.has_meta("usable") and hit.collider.get_meta("usable") == u
			var s := Vector2(at.x - aim.x, at.z - aim.z).length() + (0.0 if seen else 5.0) + absf(at.y - y) * 0.5
			if s < score:
				score = s
				best = at
	return best

## Walks there with the forward key held, opening doors on the way.
func go(to: Vector3, label: String) -> void:
	if player.frozen:
		await until(func() -> bool: return not player.frozen, "control before going " + label)
	if to.y > 5.4 and player.global_position.y < 5.4:
		await go(Vector3(8.4, 3.2, 10.9), "to the ladder")
		house.thing("ladder_up").use(player)
		await until(func() -> bool: return player.global_position.y > 6 and not player.frozen, "climbs up")
	elif to.y < 5.4 and player.global_position.y > 5.4:
		await go(Vector3(9.3, 6.1, 7.5), "to the hatch")
		house.thing("ladder_down").use(player)
		await until(func() -> bool: return player.global_position.y < 5 and not player.frozen, "climbs down first")
	var map := pell.get_world_3d().navigation_map
	for attempt in 3:
		await frames(2)
		var path := NavigationServer3D.map_get_path(map, player.global_position, to, true)
		if path.is_empty() or path[-1].distance_to(to) > 1.3:
			await frames(12)
			path = NavigationServer3D.map_get_path(map, player.global_position, to, true)
			if path.is_empty() or path[-1].distance_to(to) > 1.3:
				ok(false, "a way %s from %s, ends %s" % [label, player.global_position, path[-1] if path.size() else "nowhere"])
				player.place(to + Vector3.UP * 0.05, 0)
				return
		var stuck := 0
		var i := 1
		Input.action_press("forward")
		while i < path.size() and stuck < 90:
			var d := path[i] - player.global_position
			if Vector2(d.x, d.z).length() < 0.16:
				i += 1
				continue
			player.looking.x = atan2(-d.x, -d.z)
			player._aim()
			for door: Door in get_tree().get_nodes_in_group("door"):
				if not door.open and not door.locked and door.aim_point().distance_to(player.eyes()) < 1.5:
					door.use(player)
			var was := player.global_position
			await get_tree().physics_frame
			stuck = stuck + 1 if was.distance_to(player.global_position) < 0.008 else 0
		Input.action_release("forward")
		if i >= path.size():
			return
	ok(false, "walks %s: stuck at %s" % [label, player.global_position])
	player.place(to + Vector3.UP * 0.05, 0)

func press(text: String) -> void:
	press_part(text, true)

func press_part(text: String, exact := false) -> void:
	if UI.screen:
		for b: Node in UI.screen.find_children("*", "Button", true, false):
			if b.text == text or not exact and b.text.begins_with(text):
				b.pressed.emit()
				return
	ok(false, "button '%s' is on screen" % text)
