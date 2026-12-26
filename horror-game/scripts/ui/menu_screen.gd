class_name MenuScreen extends Control
## The title, pause and settings screens.

signal new_game(difficulty: int, skip: bool)
signal continue_game
signal quit_to_title
const OPTIONS := [
	["fov", "Field of view", 60.0, 100.0, 1.0], ["sensitivity", "Mouse speed", 0.05, 1.0, 0.05],
	["brightness", "Brightness", 0.7, 1.7, 0.05], ["film", "Film grain and tape effect", 0.0, 1.0, 0.1],
	["master", "Volume", 0.0, 1.0, 0.05], ["music", "Music", 0.0, 1.0, 0.05],
]
const TOGGLES := [["fullscreen", "Fullscreen"], ["vsync", "Vertical sync"], ["head_bob", "Head movement when walking"], ["invert_y", "Invert mouse up and down"], ["big_subtitles", "Larger subtitles"]]
var mode := "title"
var _root: MarginContainer
var _page := ""

func _init(m: String) -> void:
	mode = m

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = Look.theme()
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.set_color(0, Color(0.01, 0.008, 0.006, 0.92))
	g.gradient.set_color(1, Color(0.01, 0.008, 0.006, 0.05 if mode == "title" else 0.75))
	g.fill_to = Vector2(0.75, 0)
	shade.texture = g
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(shade)
	_root = MarginContainer.new()
	_root.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_root.add_theme_constant_override("margin_left", 110)
	_root.add_theme_constant_override("margin_top", 90)
	_root.add_theme_constant_override("margin_bottom", 60)
	add_child(_root)
	_main()

func _fresh(page: String) -> VBoxContainer:
	_page = page
	for c: Node in _root.get_children():
		_root.remove_child(c)
		c.queue_free()
	var v := Look.column(12)
	v.size_flags_horizontal = SIZE_SHRINK_BEGIN
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	_root.add_child(v)
	return v

func _add(v: VBoxContainer, text: String, act: Callable) -> Button:
	var b := Look.button(text, act, 340)
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_size_override("font_size", 26)
	v.add_child(b)
	return b

## Esc inside a sub-page goes up one page. Returns false when there is nowhere to go.
func back() -> bool:
	if _page == "main":
		return mode == "title"
	_main()
	return true

func _main() -> void:
	var v := _fresh("main")
	v.add_child(Look.label("The Last Guest" if mode == "title" else "Paused", 92 if mode == "title" else 60, "title"))
	if mode == "title":
		v.add_child(Look.label("Pell House, Fell Road. Vacancies.", 27, "italic", Look.DIM))
	v.add_child(Control.new())
	v.get_child(-1).custom_minimum_size.y = 34
	var first: Button
	if mode == "title":
		var save := Game.read_save()
		if not save.is_empty():
			first = _add(v, "Continue, night %d" % int(save.night), func() -> void: continue_game.emit())
		var n := _add(v, "New game", _difficulty)
		if first == null:
			first = n
	else:
		first = _add(v, "Go back", UI.close)
	_add(v, "Settings", _settings)
	_add(v, "Controls", _controls)
	if mode == "title":
		_add(v, "Credits", _credits)
		_add(v, "Quit", func() -> void: get_tree().quit())
	else:
		var saved: bool = int(Game.state.night) >= 1
		_add(v, "Save and leave" if saved else "Leave", func() -> void:
			Game.save()
			get_tree().paused = false
			get_tree().get_first_node_in_group("main").to_title())
		if not saved:
			v.add_child(Look.label("The first evening is not saved.", 20, "ui", Look.DIM))
	first.grab_focus()

func _difficulty() -> void:
	var v := _fresh("difficulty")
	v.add_child(Look.label("How patient is Mr Pell?", 48, "title"))
	var skip := CheckButton.new()
	skip.text = "Skip the first evening"
	var about := ["Seven nights. He is slower and hears less.", "Five nights. The game as intended.", "Four nights. Faster, sharper, and he searches longer."]
	if not Game.read_save().is_empty():
		v.add_child(Look.label("This replaces your saved game.", 22, "ui", Look.BRASS))
	for i in 3:
		var b := _add(v, Game.LEVELS[i].name, func() -> void: new_game.emit(i, skip.button_pressed))
		v.add_child(Look.label("   " + about[i], 21, "ui", Look.DIM))
		if i == 1:
			b.grab_focus()
	v.add_child(skip)
	_add(v, "Back", _main)

func _settings() -> void:
	var v := _fresh("settings")
	v.add_child(Look.label("Settings", 48, "title"))
	var q := OptionButton.new()
	for t: String in ["Low", "Medium", "High"]:
		q.add_item(t)
	q.selected = Settings.at("quality")
	q.item_selected.connect(func(i: int) -> void: Settings.put("quality", i))
	_row(v, "Graphics quality", q)
	for o: Array in OPTIONS:
		var s := HSlider.new()
		s.min_value = o[2]
		s.max_value = o[3]
		s.step = o[4]
		s.value = Settings.at(o[0])
		s.custom_minimum_size = Vector2(300, 30)
		s.size_flags_vertical = SIZE_SHRINK_CENTER
		s.value_changed.connect(func(x: float) -> void: Settings.put(o[0], x))
		_row(v, o[1], s)
	for o: Array in TOGGLES:
		var c := CheckButton.new()
		c.button_pressed = Settings.at(o[0])
		c.toggled.connect(func(on: bool) -> void: Settings.put(o[0], on))
		_row(v, o[1], c)
	_add(v, "Back", _main).grab_focus()

func _row(v: VBoxContainer, text: String, c: Control) -> void:
	var r := Look.row(20)
	r.alignment = BoxContainer.ALIGNMENT_BEGIN
	var l := Look.label(text, 22)
	l.custom_minimum_size.x = 330
	r.add_child(l)
	r.add_child(c)
	v.add_child(r)

func _controls() -> void:
	var v := _fresh("controls")
	v.add_child(Look.label("Controls", 48, "title"))
	for l: Array in [["W A S D", "Walk"], ["Shift", "Run. Loud, and you tire"], ["Ctrl or C", "Crouch. Nearly silent"], ["E or left mouse", "Use, take, hide. Hold to search"], ["F", "Torch"], ["Q", "Put down what you carry"], ["Right mouse", "Throw a bottle"], ["Tab or J", "Journal"], ["Esc", "Pause, or step back"]]:
		var k := Look.label(l[0], 23, "bold", Look.BRASS)
		k.custom_minimum_size.x = 210
		var r := Look.row(20)
		r.alignment = BoxContainer.ALIGNMENT_BEGIN
		r.add_child(k)
		r.add_child(Look.label(l[1], 23))
		v.add_child(r)
	_add(v, "Back", _main).grab_focus()

func _credits() -> void:
	var v := _fresh("credits")
	v.add_child(Look.label("Credits", 48, "title"))
	var t := Look.label("Story, code, house, people, sound and puzzles made for this game with Godot and Blender.\n\nFurniture and scanned materials from Poly Haven, wallpaper surfaces from ambientCG, and base human meshes from the Blender Studio. All are released under CC0.\n\nFonts: IM Fell English, Special Elite, Caveat and Barlow.\n\nPell House and everyone in it are invented.", 23)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size.x = 700
	v.add_child(t)
	_add(v, "Back", _main).grab_focus()
