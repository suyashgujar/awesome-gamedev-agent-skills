extends "res://tests/test_play.gd"
## The scenes at real speed: typed dialogue, choices, fades, the lift, being caught, and driving away with Pell behind you.

var _tap := 0.0

func run() -> void:
	fast = false
	await evening()
	await lift_and_ladder()
	await caught_for_real()
	await drive(false)
	if is_instance_valid(player):
		await drive(true)

## Reads along like a person would: advances dialogue and picks the second answer.
func _process(dt: float) -> void:
	_tap -= dt
	if _tap > 0.0 or player == null or not is_instance_valid(player):
		return
	_tap = 0.7
	if UI._choices.get_child_count() > 1:
		(UI._choices.get_child(1) as Button).pressed.emit()
	elif UI.talking or UI._card.modulate.a > 0.9:
		UI._next = true

func lift_and_ladder() -> void:
	Game.state.flags.merge({"power": true, "attic_open": true, "open_room3": true, "nursery_seen": true}, true)
	world_dir.refresh()
	pell.vanish()
	await frames(20)
	await use(house.thing("lift_g"))
	ok(player.away and player.frozen, "out of reach inside the lift")
	await until(func() -> bool: return not player.frozen, "the lift arrives")
	ok(World.room_at(player.global_position) == "nursery" and not player.away, "in the nursery")
	ok(UI._fade.color.a < 0.05, "picture is back after the lift")
	house.door("nursery").use(player)
	await go(Vector3(8.4, 3.2, 10.9), "to the ladder")
	house.thing("ladder_up").use(player)
	await until(func() -> bool: return player.global_position.y > 6 and not player.frozen, "up the ladder")
	house.thing("projector").use(player)
	await until(func() -> bool: return Game.flag("slides_seen"), "the film runs and ends")
	ok(not player.frozen and not player.away, "control after the film")

func caught_for_real() -> void:
	house.thing("ladder_down").use(player)
	await until(func() -> bool: return player.global_position.y < 5 and not player.frozen, "down again")
	var night := int(Game.state.night)
	pell.begin_night(Vector3(7.4, 3.2, 3.0))
	pell.grace = 0.0
	pell.rotation.y = 0.0                 # looking down the landing, straight at the player
	player.place(Vector3(7.4, 3.25, 7.0), 180)
	await until(func() -> bool: return pell.state == Pell.SCENE, "Pell catches a player who stands there")
	await until(func() -> bool: return int(Game.state.night) == night + 1 and not player.frozen, "the next night begins")
	ok(UI._fade.color.a < 0.05 and UI._card.modulate.a < 0.05, "picture and title card are clear")
	ok(pell.visible and pell.state == Pell.ROUNDS and pell.grace > 0.0, "Pell is about, with a moment's grace")

func drive(gets_away: bool) -> void:
	Game.state.flags.merge({"power": true, "car_battery": true, "car_petrol": true, "open_room3": true}, true)
	Game.state.where["car_key"] = "pocket"
	world_dir.refresh()
	if Game.has_meta("ending"):
		Game.remove_meta("ending")
	await frames(20)
	player.place(Vector3(17.2, 0.02, 8.0), -90)
	pell.begin_night(Vector3(7.4, 0, 3) if gets_away else Vector3(17.2, 0, 6.4))
	pell.grace = 0.0
	pell.rotation.y = PI
	if gets_away:
		pell.state = Pell.ASLEEP
		pell._wait = 99.0
	var night := int(Game.state.night)
	house.thing("car").use(player)
	if gets_away:
		await until(func() -> bool: return Game.has_meta("ending"), "the car gets away")
		ok(Game.get_meta("ending", "") == "car", "car ending at real speed")
		await until(func() -> bool: return is_instance_valid(main.menu), "title after the ending", 6000)
	else:
		await until(func() -> bool: return int(Game.state.night) == night + 1 and not player.frozen, "dragged out of the car if he is close")
		if not is_instance_valid(player):
			return                      # the game went on to its ending: already reported
		ok(Game.has("car_key") and Game.flag("car_battery"), "the car stays ready for another try")
		ok(player.is_physics_processing(), "body works after the car")
