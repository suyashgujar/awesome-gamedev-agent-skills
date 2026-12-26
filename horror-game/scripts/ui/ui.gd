extends CanvasLayer
## Autoload "UI": every screen, in one place. Knows what is open and gives control back when it closes.

var hud: Hud
var film_rect: ColorRect
var hide_rect: ColorRect
var player: Player
var talking := false
var in_game := false
var screen: Control                     # the one open screen, or null
var _fade: ColorRect
var _card: Label
var _talk: VBoxContainer
var _name: Label
var _line: Label
var _choices: VBoxContainer
var _phone: PanelContainer
var _paused_by_screen := false
var _next := false
var _choice := -1

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	layer = 20
	var under := CanvasLayer.new()
	under.layer = 5
	add_child(under)
	hide_rect = _shade(under, "res://shaders/hiding.gdshader")
	hide_rect.visible = false
	film_rect = _shade(under, "res://shaders/film.gdshader")
	hud = Hud.new()
	hud.theme = Look.theme()
	hud.visible = false
	add_child(hud)
	_make_talk()
	var over := CanvasLayer.new()
	over.layer = 40
	add_child(over)
	_fade = ColorRect.new()
	_fade.color = Color.BLACK
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(_fade)
	_card = Look.label("", 34, "title")
	_card.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_card.anchor_left = 0.22
	_card.anchor_right = 0.78
	_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_card.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_card.modulate.a = 0
	over.add_child(_card)
	Settings.changed.connect(_options)
	_options()

func _shade(parent: Node, path: String) -> ColorRect:
	var r := ColorRect.new()
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.material = ShaderMaterial.new()
	r.material.shader = load(path)
	parent.add_child(r)
	return r

func _options() -> void:
	film_rect.material.set_shader_parameter("strength", Settings.at("film"))
	film_rect.material.set_shader_parameter("brightness", Settings.at("brightness"))

func danger(v: float) -> void:
	film_rect.material.set_shader_parameter("danger", v)

func bind(p: Player) -> void:
	player = p
	hud.player = p
	p.hidden_changed.connect(func(inside: bool) -> void:
		hide_rect.visible = inside
		if inside:
			hide_rect.material.set_shader_parameter("style", ["wardrobe", "bed", "table", "bath"].find(p.hiding.style)))

func _fast() -> bool:
	return Game.has_meta("fast")

func capture(on: bool) -> void:
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if on else Input.MOUSE_MODE_VISIBLE

# ---- black screen and title cards
func fade(to: float, t := 1.0) -> void:
	if _fast():
		_fade.color.a = to
		await get_tree().process_frame
		return
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", to, t)
	await tw.finished

func card(text: String, seconds := 4.0, size := 34) -> void:
	_card.text = text
	_card.add_theme_font_size_override("font_size", size)
	if _fast():
		await get_tree().process_frame
		return
	var tw := create_tween()
	tw.tween_property(_card, "modulate:a", 1.0, 1.0)
	await tw.finished
	_next = false
	var t := 0.0
	while t < seconds and not (_next and t > 0.6):
		await get_tree().process_frame
		t += get_process_delta_time()
	tw = create_tween()
	tw.tween_property(_card, "modulate:a", 0.0, 0.8)
	await tw.finished

# ---- screens
## Shows one screen. The player's body stops; the world stops too when `stop` is set.
func show_screen(c: Control, stop: bool) -> void:
	close()
	screen = c
	add_child(c)
	move_child(c, 1)
	if player:
		player.frozen = true
	_paused_by_screen = stop
	get_tree().paused = stop
	capture(false)

func close() -> void:
	if screen == null:
		return
	screen.queue_free()
	screen = null
	if _paused_by_screen:
		get_tree().paused = false
	_paused_by_screen = false
	if in_game:
		capture(true)
		if player and not talking:
			player.frozen = false

func close_later(c: Control) -> void:
	await get_tree().create_timer(0.05 if _fast() else 1.1).timeout
	if screen == c:
		close()

func puzzle(kind: String, thing: Usable) -> void:
	var s := PuzzleScreen.new()
	show_screen(s, false)
	s.open(kind, thing)

func read(id: String) -> void:
	show_screen(NoteScreen.new(id), true)

func _input(e: InputEvent) -> void:
	if e.is_action_pressed("use") or e.is_action_pressed("ui_accept"):
		_next = true
	if talking and _choices.get_child_count() > 0:
		for i in _choices.get_child_count():
			if e.is_action_pressed("choice_%d" % (i + 1)):
				_choice = i
				get_viewport().set_input_as_handled()
	if not in_game:
		return
	if e.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		if screen:
			if screen.has_method("back") and screen.back():
				return
			close()
		elif not talking:
			show_screen(MenuScreen.new("pause"), true)
	elif e.is_action_pressed("journal") and (screen is JournalScreen or (screen == null and not talking and player and not player.frozen)):
		get_viewport().set_input_as_handled()
		if screen:
			close()
		else:
			show_screen(JournalScreen.new(), true)
	elif screen is NoteScreen and e.is_action_pressed("use"):
		get_viewport().set_input_as_handled()
		close()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and in_game and screen == null and not talking and player and not player.frozen and not OS.has_environment("GAME_TEST"):
		show_screen(MenuScreen.new("pause"), true)

# ---- conversation
func _make_talk() -> void:
	_talk = Look.column(8)
	_talk.theme = Look.theme()
	_talk.anchor_left = 0.2
	_talk.anchor_right = 0.8
	_talk.anchor_top = 0.72
	_talk.anchor_bottom = 0.72
	_talk.visible = false
	add_child(_talk)
	_name = Look.shadowed(Look.label("", 21, "bold", Look.BRASS))
	_line = Look.shadowed(Look.label("", 28))
	for l: Label in [_name, _line]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_talk.add_child(l)
	_choices = Look.column(6)
	_choices.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_talk.add_child(_choices)

## Plays lines of [speaker, text]. A line may be [speaker, text, [option, option]]; returns the last option picked.
func talk(p: Player, who: Node3D, lines: Array) -> int:
	close()
	talking = true
	p.frozen = true
	hud.clear()
	var picked := -1
	_talk.visible = true
	for l: Array in lines:
		_name.text = "" if l[0] == "" else l[0]
		_line.text = l[1]
		_line.add_theme_font_size_override("font_size", 36 if Settings.at("big_subtitles") else 28)
		_next = false
		var t := 0.0
		var spoken := 0.0
		var total: float = l[1].length() / 34.0
		while not _fast():
			t += get_process_delta_time()
			if is_instance_valid(who):
				_face(p, who, get_process_delta_time())
			_line.visible_ratio = minf(1.0, t / maxf(total, 0.1))
			if t < total and t > spoken and l[0] != "Sam":
				spoken = t + randf_range(0.15, 0.24)
				if is_instance_valid(who):
					Sfx.at("murmur" if l[0] == "Mr Pell" else "murmur_f", who.global_position + Vector3.UP * 1.5, -9, randf_range(0.92, 1.08))
			if _next:
				_next = false
				if t < total:
					t = total
				else:
					break
			if t > total + 6.0 and l.size() < 3:
				break
			await get_tree().process_frame
			if not talking:
				return picked
		if l.size() > 2:
			picked = await _pick(l[2])
	_talk.visible = false
	talking = false
	p.frozen = false
	return picked

func _pick(options: Array) -> int:
	if _fast():
		return 0
	_choice = -1
	capture(false)
	for i in options.size():
		_choices.add_child(Look.button("%d   %s" % [i + 1, options[i]], func() -> void: _choice = i, 420))
	while _choice < 0 and talking:
		await get_tree().process_frame
	for c: Node in _choices.get_children():
		_choices.remove_child(c)
		c.queue_free()
	capture(true)
	return maxi(_choice, 0)

func stop_talk() -> void:
	talking = false
	_talk.visible = false

func _face(p: Player, who: Node3D, dt: float) -> void:
	var head := who.global_position + Vector3.UP * (who.get_meta("eye", 1.0) as float)
	var d := head - p.eyes()
	var yaw := atan2(-d.x, -d.z)
	var pitch := atan2(d.y, Vector2(d.x, d.z).length())
	p.looking.x = lerp_angle(p.looking.x, yaw, minf(1, dt * 5))
	p.looking.y = lerpf(p.looking.y, pitch, minf(1, dt * 5))
	p._aim()

# ---- phone messages, along the right edge
func phone(who: String, lines: Array, seconds := 6.0) -> void:
	if _phone:
		_phone.queue_free()
	Sfx.ui("buzz", -6)
	_phone = PanelContainer.new()
	_phone.theme = Look.theme()
	_phone.anchor_left = 1.0
	_phone.anchor_right = 1.0
	_phone.anchor_top = 0.5
	_phone.anchor_bottom = 0.5
	_phone.offset_left = -420
	_phone.offset_right = -36
	_phone.grow_vertical = Control.GROW_DIRECTION_BOTH
	var v := Look.column(12)
	_phone.add_child(v)
	v.add_child(Look.label(who, 21, "bold", Look.BRASS))
	add_child(_phone)
	var mine := _phone
	for l: String in lines:
		if not is_instance_valid(mine):
			return
		var me := l.begins_with(">")
		var b := PanelContainer.new()
		var s := StyleBoxFlat.new()
		s.bg_color = Color(0.20, 0.30, 0.26) if me else Color(0.19, 0.18, 0.17)
		s.set_corner_radius_all(12)
		s.set_content_margin_all(12)
		b.add_theme_stylebox_override("panel", s)
		b.size_flags_horizontal = Control.SIZE_SHRINK_END if me else Control.SIZE_SHRINK_BEGIN
		var t := Look.label(l.trim_prefix(">"), 21)
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		t.custom_minimum_size.x = 250
		b.add_child(t)
		v.add_child(b)
		Sfx.ui("send" if me else "ui", -10)
		await get_tree().create_timer(0.01 if _fast() else 1.8, false).timeout
	await get_tree().create_timer(0.01 if _fast() else seconds, false).timeout
	if is_instance_valid(mine):
		mine.queue_free()

# ---- the birthday film
func film(ages: Array) -> void:
	if _fast():
		await get_tree().process_frame
		return
	var f := FilmStrip.new()
	f.ages = ages
	add_child(f)
	move_child(f, 1)
	hud.visible = false
	await f.finished
	f.queue_free()
	hud.visible = true

func leave_game() -> void:
	stop_talk()
	in_game = false
	close()
	hud.visible = false
	hud.clear()
	hide_rect.visible = false
	player = null
	hud.player = null
	if is_instance_valid(_phone):
		_phone.queue_free()
	danger(0.0)
	capture(false)
