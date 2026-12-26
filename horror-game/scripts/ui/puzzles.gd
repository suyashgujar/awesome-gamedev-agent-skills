class_name PuzzleScreen extends Control
## Close-up screens for the puzzles. The house keeps moving while one is open.

const TITLES := {"clock": "The hall clock", "piano": "The piano", "fusebox": "The fuse board", "valves": "The boiler", "seating": "The dining table", "safe": "The safe", "padlock": "The shed lock"}
var thing: Usable
var kind := ""
var _box: VBoxContainer
var _foot: Label
var _draws: Array[Control] = []

func open(k: String, t: Usable) -> void:
	kind = k
	thing = t
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = Look.theme()
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(c)
	var p := PanelContainer.new()
	c.add_child(p)
	_box = Look.column(20)
	p.add_child(_box)
	var title := Look.label(TITLES[k], 38, "title")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(title)
	call("_make_" + k)
	_foot = Look.label("Esc to step back", 19, "ui", Look.DIM)
	_foot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_box.add_child(_foot)

func _say(t: String) -> void:
	_foot.text = t

func _done() -> void:
	UI.close_later(self)

func _canvas(size_: Vector2, draw_: Callable) -> Control:
	var c := Control.new()
	c.custom_minimum_size = size_
	c.size_flags_horizontal = SIZE_SHRINK_CENTER
	c.draw.connect(func() -> void: draw_.call(c))
	_draws.append(c)
	return c

func _refresh() -> void:
	for d: Control in _draws:
		d.queue_redraw()

func _hand_line(c: Control, at: Vector2, angle: float, len_: float, w: float, col: Color) -> void:
	c.draw_line(at, at + Vector2(sin(angle), -cos(angle)) * len_, col, w, true)

# ---- clock
func _make_clock() -> void:
	var t: Array = Game.flag("clock_time", [3, 0])
	var now := [int(t[0]), int(t[1])]
	_box.add_child(_canvas(Vector2(330, 330), func(c: Control) -> void:
		var m := Vector2(165, 165)
		c.draw_circle(m, 160, Color(0.82, 0.77, 0.64))
		c.draw_arc(m, 160, 0, TAU, 80, Color(0.35, 0.25, 0.12), 6, true)
		var f := Look.font("title")
		for i in 12:
			var a := TAU * (i + 1) / 12.0
			c.draw_string(f, m + Vector2(sin(a), -cos(a)) * 130 + Vector2(-40, 10), ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"][i], HORIZONTAL_ALIGNMENT_CENTER, 80, 28, Look.INK)
		_hand_line(c, m, TAU * (now[0] % 12 + now[1] / 60.0) / 12.0, 72, 9, Look.INK)
		_hand_line(c, m, TAU * now[1] / 60.0, 112, 5, Look.INK)
		c.draw_circle(m, 9, Look.INK)))
	var turn := func(m: int) -> void:
		var total := posmod(now[0] * 60 + now[1] + m, 720)
		now[0] = total / 60
		now[1] = total % 60
		_refresh()
		if thing.set_time(now[0], now[1]):
			_say("It strikes. Something falls inside the case.")
			_done()
	var r := Look.row()
	for o: Array in [["Back an hour", -60], ["Back 5", -5], ["On 5", 5], ["On an hour", 60]]:
		r.add_child(Look.button(o[0], turn.bind(o[1])))
	_box.add_child(r)

# ---- piano
func _make_piano() -> void:
	var r := Look.row(4)
	for i in 7:
		var b := Look.button("%s\n%d" % [Rules.NOTES[i], i + 1], _press_key.bind(i))
		b.custom_minimum_size = Vector2(76, 250)
		b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		for s: String in ["normal", "hover", "pressed"]:
			var st := StyleBoxFlat.new()
			st.bg_color = {"normal": Color(0.85, 0.81, 0.70), "hover": Color(0.93, 0.89, 0.78), "pressed": Color(0.70, 0.64, 0.52)}[s]
			st.set_corner_radius_all(3)
			st.content_margin_top = 165
			b.add_theme_stylebox_override(s, st)
		for f: String in ["font_color", "font_hover_color", "font_pressed_color"]:
			b.add_theme_color_override(f, Look.INK)
		r.add_child(b)
	_box.add_child(r)

func _press_key(i: int) -> void:
	if thing.play(i):
		_done()

# ---- fuse board
func _make_fusebox() -> void:
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	var load_ := Look.label("", 24, "typed", Look.BRASS)
	load_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var buttons := []
	var show_ := func() -> void:
		for i in 6:
			buttons[i].text = "%s\n%d amps\n%s" % [Rules.CIRCUITS[i][0], Rules.CIRCUITS[i][1], "ON" if thing.on[i] else "OFF"]
			buttons[i].add_theme_color_override("font_color", Look.BRASS if thing.on[i] else Look.DIM)
		load_.text = "Load %d amps.  Main fuse takes %d." % [Rules.fuse_load(thing.on), Rules.MAIN_LOAD]
	for i in 6:
		var b := Look.button("", func() -> void:
			thing.flip(i)
			show_.call(), 215)
		buttons.append(b)
		grid.add_child(b)
	show_.call()
	_box.add_child(grid)
	_box.add_child(load_)
	var throw := Look.button("Throw the main switch", func() -> void:
		_say(thing.throw_main())
		if Game.flag("power"):
			_done())
	throw.size_flags_horizontal = SIZE_SHRINK_CENTER
	_box.add_child(throw)
	_say.call_deferred("Power is on." if Game.flag("power") else "%d of 3 fuses fitted. Esc to step back" % thing.fitted())

# ---- boiler
func _make_valves() -> void:
	var r := Look.row(30)
	for i in 3:
		var v := Look.column(14)
		v.add_child(_canvas(Vector2(190, 190), func(c: Control) -> void:
			var m := Vector2(95, 95)
			c.draw_circle(m, 90, Color(0.78, 0.74, 0.62))
			c.draw_arc(m, 90, 0, TAU, 60, Color(0.25, 0.2, 0.14), 6, true)
			var at := func(k: int) -> float: return deg_to_rad(-110.0 + k * 55.0)
			for k in 5:
				var d := Vector2(sin(at.call(k)), -cos(at.call(k)))
				c.draw_line(m + d * 66, m + d * 80, Look.INK, 3, true)
			var g: float = at.call(int(Game.state.codes.valves[i]))
			c.draw_circle(m + Vector2(sin(g), -cos(g)) * 73, 11, Color(0.16, 0.50, 0.22))
			_hand_line(c, m, at.call(Rules.gauges(thing.turns)[i]), 62, 5, Color(0.55, 0.10, 0.07))
			c.draw_circle(m, 8, Look.INK)))
		v.add_child(Look.button("Turn wheel %d" % (i + 1), func() -> void:
			var ok: bool = thing.turn(i)
			_refresh()
			if ok:
				_say("All three on green. The hissing stops.")
				_done()))
		r.add_child(v)
	_box.add_child(r)

# ---- dining table
func _make_seating() -> void:
	var names := {"": "Empty place", "pell": "Father", "card_clara": "Clara", "card_edith": "Edith", "card_thomas": "Thomas"}
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 26)
	g.add_theme_constant_override("v_separation", 18)
	var buttons := {}
	var show_ := func() -> void:
		var s: Array = thing.seats()
		for i: int in buttons:
			buttons[i].text = names[s[i]]
	var side := func(t: String) -> Label:
		var l := Look.label(t, 20, "italic", Look.DIM)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		return l
	var top: Label = side.call("the sideboard")
	_box.add_child(top)
	for cell: Variant in [null, 0, null, 1, "table", 2, null, 3, null]:
		if cell is int:
			var b := Look.button("", func() -> void:
				if cell == 0:
					_say("His own card is glued down.")
				elif thing.swap(cell):
					_say("Something clicks in the sideboard.")
					_done()
				elif thing.seats()[cell] == "" and Game.pockets().filter(func(c: String) -> bool: return c.begins_with("card_")).is_empty():
					_say("I need the other place cards.")
				show_.call(), 200)
			buttons[cell] = b
			g.add_child(b)
		elif cell == "table":
			var t: Label = side.call("windows   |   hall")
			t.custom_minimum_size = Vector2(240, 130)
			g.add_child(t)
		else:
			g.add_child(Control.new())
	show_.call()
	_box.add_child(g)

# ---- number locks
func _make_safe() -> void:
	_digits(3, 60, "Three numbers. Scratched above the dial: MY THREE, ELDEST FIRST", true)

func _make_padlock() -> void:
	_digits(4, 10, "", false)

func _digits(count: int, top: int, hint: String, button_: bool) -> void:
	var v := []
	v.resize(count)
	v.fill(0)
	if hint != "":
		var h := Look.label(hint, 21, "italic", Look.DIM)
		h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_box.add_child(h)
	var r := Look.row(18)
	for i in count:
		var c := Look.column(6)
		var n := Look.label("0", 60, "typed")
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		n.custom_minimum_size.x = 110
		var step := func(d: int) -> void:
			v[i] = posmod(v[i] + d, top)
			n.text = str(v[i])
			Sfx.ui("dial", -8)
			if not button_ and thing.enter(v):
				_say("It opens.")
				_done()
		for d: int in ([10, 1] if top > 10 else [1]):
			c.add_child(Look.button("+%d" % d if top > 10 else "Up", step.bind(d)))
		c.add_child(n)
		for d: int in ([-1, -10] if top > 10 else [-1]):
			c.add_child(Look.button("%d" % d if top > 10 else "Down", step.bind(d)))
		r.add_child(c)
	_box.add_child(r)
	if button_:
		var t := Look.button("Turn the handle", func() -> void:
			if thing.enter(v):
				_say("The handle drops.")
				_done()
			else:
				_say("It doesn't move."))
		t.size_flags_horizontal = SIZE_SHRINK_CENTER
		_box.add_child(t)

func _unhandled_key_input(e: InputEvent) -> void:
	if kind == "piano" and e.is_pressed() and not e.is_echo() and e is InputEventKey:
		var n: int = e.physical_keycode - KEY_1
		if n >= 0 and n < 7:
			_press_key(n)
