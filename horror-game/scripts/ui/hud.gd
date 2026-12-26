class_name Hud extends Control
## Crosshair, prompts, hints, what is in your hand, and how out of breath you are.

var player: Player
var _prompt: Label
var _say: Label
var _toast: Label
var _hand: Label
var _say_t := 0.0
var _toast_t := 0.0

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_prompt = _line(0.5, 0.56, 22)
	_say = _line(0.5, 0.80, 25)
	_toast = _line(0.5, 0.12, 25)
	_toast.add_theme_color_override("font_color", Look.BRASS)
	_hand = _line(0.86, 0.93, 20)
	Game.say.connect(func(t: String) -> void:
		_say.text = t
		_say_t = 2.4 + t.length() * 0.055)
	Game.toast.connect(func(t: String) -> void:
		_toast.text = t
		_toast_t = 2.6)

func _line(x: float, y: float, size: int) -> Label:
	var l := Look.shadowed(Look.label("", size, "bold"))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.anchor_left = x - 0.3 if x == 0.5 else x - 0.13
	l.anchor_right = x + 0.3 if x == 0.5 else x + 0.13
	l.anchor_top = y
	l.anchor_bottom = y
	add_child(l)
	return l

func clear() -> void:
	_say_t = 0.0
	_toast_t = 0.0

func _process(dt: float) -> void:
	_say_t -= dt
	_toast_t -= dt
	_say.modulate.a = clampf(_say_t * 2.5, 0, 1)
	_say.add_theme_font_size_override("font_size", 32 if Settings.at("big_subtitles") else 25)
	_toast.modulate.a = clampf(_toast_t * 2.5, 0, 1)
	var show_ := is_instance_valid(player) and not player.frozen
	_prompt.visible = show_
	_hand.visible = show_
	if show_:
		_prompt.text = ""
		_prompt.anchor_top = 0.9 if player.hiding else 0.56
		_prompt.anchor_bottom = _prompt.anchor_top
		if player.hiding:
			_prompt.text = "E   Come out"
		elif player.target and player.target.prompt() != "":
			_prompt.text = "E   " + player.target.prompt()
		var h := Game.in_hand()
		_hand.text = "" if h == "" else "%s\n%s" % [Data.ITEMS[h][0], "Right mouse to throw" if h.begins_with("bottle") else "Q to put down"]
	queue_redraw()

func _draw() -> void:
	if not is_instance_valid(player) or player.frozen:
		return
	var c := size / 2
	if not player.hiding:
		var aimed := player.target != null and player.target.prompt() != ""
		draw_circle(c, 2.6 if aimed else 1.8, Color(1, 1, 1, 0.9 if aimed else 0.4))
		if player.hold_share() > 0.0:
			draw_arc(c, 17, -PI / 2, -PI / 2 + TAU * player.hold_share(), 40, Look.BRASS, 3.5, true)
	if player.breath < 0.98:
		var w := 150.0 * player.breath
		draw_rect(Rect2(c.x - 75, size.y - 44, 150, 3), Color(1, 1, 1, 0.12))
		draw_rect(Rect2(c.x - w / 2, size.y - 44, w, 3), Color(0.9, 0.4, 0.3, 0.8) if player.winded else Color(1, 1, 1, 0.55))
