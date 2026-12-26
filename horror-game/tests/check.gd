class_name Check extends Node
## A tiny test runner: subclasses implement run(); any failure or script error fails the process.
var failed := 0
var passed := 0
var main: Node3D
var world_dir: Director
var player: Player
var pell: Pell
var house: House
var fast := true                 # skip fades, typing and waits

func ok(good: bool, label: String) -> void:
	if good:
		passed += 1
	else:
		failed += 1
		printerr("FAIL  ", label)

func start_game(rng_seed := 5, difficulty := 1) -> void:
	if main:
		main._drop_world()
	else:
		main = load("res://main.tscn").instantiate()
		add_child(main)
	if fast:
		Game.set_meta("fast", true)
	elif Game.has_meta("fast"):
		Game.remove_meta("fast")
	Game.autosave = false
	Game.save_path = "user://test_save.json"
	Game.new_game(rng_seed, difficulty)
	await main._enter()
	world_dir = main.director
	player = main.player
	pell = main.pell
	house = main.house

func first_night() -> void:
	await world_dir.start_nights()
	pell.vanish()

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func _ready() -> void:
	# Tests run thousands of frames a second. At that speed Godot 4.8's sound mixer can read a sound's
	# volume after it was freed (AudioServer keeps it for two frames only) and crash, so nothing is mixed here.
	Sfx.silent = true
	# For the same reason the walking map must not update in the background.
	var map := get_viewport().find_world_3d().navigation_map
	NavigationServer3D.map_set_use_async_iterations(map, false)
	get_tree().node_added.connect(func(n: Node) -> void:
		if n is NavigationRegion3D:
			NavigationServer3D.region_set_use_async_iterations(n.get_rid(), false))
	await run()
	print("Results: %s, %d passed, %d failed" % [name, passed, failed])
	get_tree().quit(1 if failed else 0)

func run() -> void:
	pass
