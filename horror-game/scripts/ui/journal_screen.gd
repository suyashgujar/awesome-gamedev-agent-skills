class_name JournalScreen extends Control
## What you carry, what you mean to do, and every page you have read.

var _reader: ScrollContainer

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = Look.theme()
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.026, 0.022, 0.93)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(shade)
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	for s: String in ["left", "right", "top", "bottom"]:
		m.add_theme_constant_override("margin_" + s, 64)
	add_child(m)
	var r := Look.row(64)
	r.alignment = BoxContainer.ALIGNMENT_BEGIN
	m.add_child(r)
	var left := Look.column(10)
	left.custom_minimum_size.x = 560
	var ls := ScrollContainer.new()
	ls.custom_minimum_size.x = 580
	ls.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	ls.add_child(left)
	r.add_child(ls)
	left.add_child(Look.label("Night %d of %d" % [maxi(1, int(Game.state.night)), Game.nights()], 40, "title"))
	left.add_child(Look.label("To do", 21, "bold", Look.BRASS))
	for t: String in Game.leads():
		left.add_child(_wrap(t))
	left.add_child(Look.label("Pockets", 21, "bold", Look.BRASS))
	var items: Array = Game.pockets().map(func(i: String) -> String: return Data.ITEMS[i][0])
	if Game.flag("torch"):
		items.push_front("Torch (F)")
	if Game.in_hand() != "":
		items.append("%s, in my hands" % Data.ITEMS[Game.in_hand()][0])
	left.add_child(_wrap(", ".join(items) if items else "Nothing."))
	if Game.flag("melody_known"):
		left.add_child(Look.label("The music box", 21, "bold", Look.BRASS))
		left.add_child(_wrap("   ".join(Game.state.codes.melody.map(func(n: float) -> String: return Rules.NOTES[int(n)]))))
	left.add_child(Look.label("Pages", 21, "bold", Look.BRASS))
	for id: String in Game.state.notes:
		var b := Look.button(Data.NOTES[id][0], _open.bind(id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		left.add_child(b)
	_reader = ScrollContainer.new()
	_reader.size_flags_horizontal = SIZE_EXPAND_FILL
	_reader.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	r.add_child(_reader)
	if not Game.state.notes.is_empty():
		_open(Game.state.notes.back())
	var foot := Look.label("Tab or Esc to close", 19, "ui", Look.DIM)
	foot.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	foot.offset_top = -44
	foot.offset_left = 64
	add_child(foot)

func _wrap(t: String) -> Label:
	var l := Look.label(t, 22)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 540
	return l

func _open(id: String) -> void:
	for c: Node in _reader.get_children():
		c.queue_free()
	_reader.add_child(NoteScreen.page(id, 700))
