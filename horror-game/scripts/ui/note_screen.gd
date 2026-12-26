class_name NoteScreen extends Control
## A page held up close.

var _id := ""

func _init(id: String) -> void:
	_id = id

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = Look.theme()
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.62)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(shade)
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	c.offset_bottom = -40
	add_child(c)
	c.add_child(page(_id, 700))
	var foot := Look.shadowed(Look.label("E or Esc to put it back", 20, "ui", Look.DIM))
	foot.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	foot.offset_top = -56
	foot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(foot)
	if _id == "portrait":
		c.get_child(0).queue_free()
		var t := TextureRect.new()
		t.texture = load("res://assets/tex/family_diff.jpg")
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		t.custom_minimum_size = Vector2(840, 588)
		var v := Look.column(18)
		v.add_child(t)
		var l := Look.label(Data.NOTES.portrait[2].replace("\n\n", "  "), 24, "italic")
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
		c.add_child(v)

static func page(id: String, width: int) -> Control:
	var n: Array = Data.NOTES[id]
	var p := PanelContainer.new()
	var s := StyleBoxTexture.new()
	s.texture = load("res://assets/tex/page_diff.jpg")
	s.set_content_margin_all(50)
	p.add_theme_stylebox_override("panel", s)
	p.custom_minimum_size.x = width
	var l := Look.label(Data.note_text(id, Game.state.codes), {"hand": 30, "typed": 21, "print": 25}[n[1]], n[1], Look.INK)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = width - 100
	if n[1] == "print":
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	return p
