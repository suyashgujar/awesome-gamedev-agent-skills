extends Check
## Pell's senses, searching, chasing, catching and tea.

func run() -> void:
	await start_game(5)
	await world_dir.start_nights()
	pell.grace = 0.0
	for d: Door in get_tree().get_nodes_in_group("door"):
		if d.id in ["room3"]:
			d.locked = false
			d._refresh()
	await frames(20)
	await senses()
	await hearing()
	await bottle()
	await hiding()
	await chase()
	await walls()
	await tea()
	await rounds()

func at(p: Vector3, yaw := 0.0) -> void:
	pell.scene(p, yaw)
	pell._going = false
	pell.awareness = 0.0
	pell.state = Pell.ROUNDS
	pell._wait = 99.0
	pell._spoke = 0.0

func senses() -> void:
	at(Vector3(7.4, 0, 2), 0)
	player.place(Vector3(7.4, 0.02, 8), 0)
	await frames(2)
	ok(pell.sees_player(), "sees you standing in the hall")
	player.crouching = true
	player._stand(0)
	player.place(Vector3(7.4, 0.02, 9.2), 0)
	ok(not pell.sees_player(), "crouched at 7 m he does not")
	player._stand(1)
	player.crouching = false
	pell.rotation.y = PI
	player.place(Vector3(7.4, 0.02, 6), 0)
	ok(not pell.sees_player(), "not behind his back")
	at(Vector3(4, 0, 10), 90)
	player.place(Vector3(7.4, 0.02, 10.4), 0)
	await frames(3)
	ok(not pell.sees_player(), "not through a wall")
	UI.talking = false

func hearing() -> void:
	at(Vector3(7.4, 0, 2), 0)
	player.place(Vector3(3, 0.02, 10.5), 0)
	await frames(2)
	Game.noise(player.global_position, 4.0)
	ok(pell.state == Pell.ROUNDS, "a quiet step far away is not heard")
	Game.noise(player.global_position, 20.0)
	ok(pell.state == Pell.LISTEN, "a loud noise is")
	await until(func() -> bool: return pell.state != Pell.LISTEN, 1200, "he goes to look")
	ok(pell.global_position.distance_to(player.global_position) < 5.0 or pell.state == Pell.CHASE, "he ends up near the noise, %s" % pell.global_position)
	at(Vector3(7.4, 0, 2), 0)
	Game.noise(Vector3(7.4, 4.5, 2.5), 5.0)
	ok(pell.state == Pell.ROUNDS, "a floor between you softens noise")

func bottle() -> void:
	player.place(Vector3(7.4, 0.02, 9.0), 180)
	pell.begin_night(Vector3(7.4, 0, 2.6))
	pell.grace = 0.0
	pell.rotation.y = PI
	Game.put("bottle", "hand")
	player.throw()
	ok(Game.in_hand() == "" and Game.where("bottle") == "", "bottle leaves the hand")
	await until(func() -> bool: return pell.state == Pell.LISTEN, 240, "he goes to look where a bottle breaks")

func hiding() -> void:
	at(Vector3(7.4, 0, 9.0), 0)
	player.place(Vector3(7.4, 0.02, 2.0), 0)
	house.thing("h_hall").use(player)
	ok(player.hiding != null and not pell.sees_player(), "cannot be seen in a wardrobe")
	pell._start_search(Vector3(7.4, 0, 2.0))
	pell._checks = [house.thing("h_hall")]
	var night := int(Game.state.night)
	await until(func() -> bool: return int(Game.state.night) == night + 1 and not player.frozen, 2400, "a searched wardrobe gives you away")
	pell.grace = 0.0
	# not every search finds you
	at(Vector3(7.4, 0, 9.0), 0)
	player.place(Vector3(7.4, 0.02, 2.0), 0)
	house.thing("h_hall").use(player)
	pell._start_search(Vector3(7.4, 0, 4.0))
	pell._checks = []
	await until(func() -> bool: return pell.state == Pell.ROUNDS, 2400, "gives up a search")
	ok(player.hiding != null, "still hidden after he gives up")
	player.leave_hiding()

func chase() -> void:
	at(Vector3(7.4, 0, 2.0), 0)
	player.place(Vector3(7.4, 0.02, 7.0), 180)
	var night := int(Game.state.night)
	await until(func() -> bool: return pell.state == Pell.CHASE, 300, "spots you and gives chase")
	await until(func() -> bool: return int(Game.state.night) == night + 1 and not player.frozen, 1200, "catches someone standing still")
	pell.grace = 0.0
	# running away down the hall keeps you ahead for a while
	at(Vector3(7.4, 0, 1.5), 0)
	player.place(Vector3(7.4, 0.02, 5.5), 180)
	pell._start_chase()
	Input.action_press("forward")
	Input.action_press("run")
	var least := 99.0
	for i in 80:
		await get_tree().physics_frame
		least = minf(least, pell.global_position.distance_to(player.global_position))
	Input.action_release("forward")
	Input.action_release("run")
	ok(least > 3.0, "running outpaces him (closest %.1f)" % least)
	# diving into a hiding place in front of him does not work
	at(Vector3(7.4, 0, 4.5), 180)
	player.place(Vector3(7.4, 0.02, 1.8), 0)
	pell._start_chase()
	await frames(4)
	night = int(Game.state.night)
	house.thing("h_hall").use(player)
	await until(func() -> bool: return int(Game.state.night) == night + 1 and not player.frozen, 900, "drags you out if he saw you hide")
	pell.grace = 0.0

func walls() -> void:
	var night := int(Game.state.night)
	at(Vector3(5.6, 0, 8.3), 90)
	player.place(Vector3(6.35, 0.02, 8.3), 0)
	pell.state = Pell.CHASE
	for i in 12:
		pell._going = false
		pell.global_position = Vector3(5.6, 0, 8.3)
		pell._repath = 1.0
		await get_tree().physics_frame
	ok(int(Game.state.night) == night and not player.frozen, "no catching through a wall")
	player.global_position = Vector3(9.3, 6.15, 7.4)
	at(Vector3(9.3, 3.2, 9.0), 0)
	Game.noise(player.global_position, 30.0)
	await frames(300)
	ok(World.storey(pell.global_position.y) < 3, "the attic is out of his reach")

func tea() -> void:
	player.place(Vector3(2.6, 3.23, 10.2), 0)
	Game.set_flag("tea_drugged")
	Game.state.where["sedative"] = "used"
	at(Vector3(11.8, 0, 2.2), 0)
	pell._wait = 0.0
	pell.tea_in = 0.0
	await until(func() -> bool: return pell.state == Pell.ASLEEP, 6000, "tea sends him to sleep")
	ok(pell.global_position.distance_to(Pell.CHAIR) < 1.2, "in his chair")
	ok(pell._key.prompt() != "", "his key can be taken")
	player.place(Vector3(2.6, 0.02, 9.6), 0)
	Game.noise(player.global_position, 20.0)
	ok(pell.state == Pell.ASLEEP and not pell.sees_player(), "nothing wakes him early")
	player.place(Vector3(2.6, 3.23, 10.2), 0)
	pell._wait = 0.1
	await until(func() -> bool: return pell.state == Pell.ROUNDS, 200, "he wakes")
	ok(Game.where("sedative") == "", "a second dose is left if you missed the key")

func rounds() -> void:
	# ten minutes of rounds: he must keep moving, visit many places, and never leave the floor
	player.place(Vector3(9.3, 6.15, 7.4), 0)
	pell._rounds()
	var seen := {}
	var low := 99.0
	var still := 0.0
	var worst := 0.0
	var last := pell.global_position
	for i in 36000:
		await get_tree().physics_frame
		seen[World.room_at(pell.global_position)] = true
		low = minf(low, pell.global_position.y)
		if pell.global_position.distance_to(last) > 0.3:
			last = pell.global_position
			still = 0.0
		else:
			still += 1.0 / 60
			worst = maxf(worst, still)
	print("   visited ", seen.keys(), " longest stop %.0f s" % worst)
	ok(seen.size() >= 6, "visits many rooms (%s)" % str(seen.keys()))
	ok(worst < 60.0, "never stuck (%.0f s)" % worst)
	ok(low > -3.3, "never falls out of the world")

func until(good: Callable, limit: int, label: String) -> void:
	for i in limit:
		if good.call():
			ok(true, label)
			return
		await get_tree().physics_frame
	ok(false, label + " (state %d at %s)" % [pell.state, pell.global_position])
