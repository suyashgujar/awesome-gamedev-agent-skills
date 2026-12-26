extends Node3D
## Shows the title over the empty house, starts and ends games.

const VIEWS := [[Vector3(7.4, 1.5, 11.0), Vector3(7.2, 1.3, 0)], [Vector3(5.2, 1.5, 5.6), Vector3(2.0, 1.0, 1.8)], [Vector3(3.4, 1.4, 34.5), Vector3(9.4, 2.4, 12)], [Vector3(7.4, 4.6, 11.3), Vector3(7.6, 4.3, 0)]]
var house: House
var player: Player
var pell: Pell
var director: Director
var sky: Weather
var menu: MenuScreen
var _cam: Camera3D
var _view := 0
var _t := 0.0

func _ready() -> void:
	add_to_group("main")
	sky = Weather.new()
	add_child(sky)
	if not OS.has_environment("GAME_TEST"):
		to_title()

func _load_house() -> void:
	_drop_world()
	house = load("res://level/house.tscn").instantiate()
	add_child(house)

func _drop_world() -> void:
	for n: Variant in [director, pell, player, house, _cam]:
		if is_instance_valid(n):
			if n.get_parent():
				n.get_parent().remove_child(n)
			n.queue_free()
	director = null
	pell = null
	player = null
	house = null
	_cam = null
	for n: Node in get_tree().get_nodes_in_group("loose"):
		n.queue_free()

func to_title() -> void:
	UI.leave_game()
	Game.new_game(1, 1)
	_load_house()
	house.lamp("carlight").on = false
	_cam = Camera3D.new()
	_cam.fov = 62
	add_child(_cam)
	_cam.current = true
	_view = 2
	_t = 0.0
	Sfx.bed("body", "")
	Sfx.bed("air", "rain_in", -10)
	Sfx.bed("weather", "wind", -18)
	Sfx.bed("music", "menu", -8, 3.0)
	menu = MenuScreen.new("title")
	menu.new_game.connect(new_game)
	menu.continue_game.connect(resume)
	UI.add_child(menu)
	UI.move_child(menu, 1)
	UI.fade(0.0, 2.0)

func _process(dt: float) -> void:
	if not is_instance_valid(_cam) or not is_instance_valid(menu):
		return
	_t += dt
	var v: Array = VIEWS[_view]
	_cam.global_position = v[0] + Vector3(sin(_t * 0.12) * 0.25, 0, 0)
	_cam.look_at(v[1])
	sky.outside = _view == 2
	if _t > 16.0:
		_t = 0.0
		_view = (_view + 1) % VIEWS.size()

func _enter() -> void:
	if is_instance_valid(menu):
		menu.queue_free()
	menu = null
	_load_house()
	var loose := LooseItems.new()
	loose.add_to_group("loose")
	add_child(loose)
	player = Player.new()
	add_child(player)
	pell = Pell.new()
	pell.player = player
	pell.house = house
	add_child(pell)
	director = Director.new()
	director.house = house
	director.player = player
	director.pell = pell
	director.sky = sky
	add_child(director)
	UI.bind(player)
	UI.in_game = true
	UI.hud.visible = true
	UI.capture(true)
	Sfx.bed("music", "", 0, 1.5)
	player.frozen = true
	await get_tree().physics_frame
	await get_tree().physics_frame

func new_game(difficulty: int, skip: bool, rng_seed := -1) -> void:
	await UI.fade(1.0, 0.8)
	Game.delete_save()
	Game.new_game(rng_seed if rng_seed >= 0 else randi() % 1000000, difficulty)
	await _enter()
	if skip:
		director.start_nights()
	else:
		director.prologue()

func resume() -> void:
	await UI.fade(1.0, 0.8)
	if not Game.load_game():
		UI.fade(0.0, 0.5)
		return
	await _enter()
	director.begin_night()
