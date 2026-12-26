class_name Look
## Fonts, colours and small building blocks shared by every screen.

const PAPER := Color(0.90, 0.87, 0.80)
const DIM := Color(0.62, 0.59, 0.53)
const BRASS := Color(0.86, 0.66, 0.36)
const INK := Color(0.13, 0.11, 0.10)
const DARK := Color(0.045, 0.04, 0.036, 0.94)
const FONT := "res://assets/fonts/"
static var _theme: Theme

static func font(n: String) -> Font:
	return load(FONT + {"title": "IMFeENrm28P", "italic": "IMFeENit28P", "hand": "Caveat", "typed": "SpecialElite-Regular", "print": "IMFeENrm28P", "ui": "Barlow-Regular", "bold": "Barlow-Medium"}[n] + ".ttf")

static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font("ui")
	t.default_font_size = 22
	t.set_color("font_color", "Label", PAPER)
	for s: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		var b := StyleBoxFlat.new()
		b.bg_color = {"normal": Color(1, 1, 1, 0.045), "hover": Color(1, 0.85, 0.6, 0.13), "pressed": Color(1, 0.85, 0.6, 0.24), "focus": Color(0, 0, 0, 0), "disabled": Color(1, 1, 1, 0.02)}[s]
		b.set_content_margin_all(12)
		b.content_margin_left = 20
		b.content_margin_right = 20
		b.set_corner_radius_all(3)
		if s == "focus":
			b.set_border_width_all(2)
			b.border_color = BRASS
		t.set_stylebox(s, "Button", b)
		t.set_stylebox(s, "OptionButton", b)
	t.set_color("font_color", "Button", PAPER)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_disabled_color", "Button", Color(1, 1, 1, 0.28))
	var p := StyleBoxFlat.new()
	p.bg_color = DARK
	p.set_content_margin_all(36)
	p.set_corner_radius_all(4)
	t.set_stylebox("panel", "PanelContainer", p)
	_theme = t
	return t

static func label(text: String, size := 22, f := "ui", color := PAPER) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(f))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l

static func shadowed(l: Label) -> Label:
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
	l.add_theme_constant_override("outline_size", 6)
	return l

static func button(text: String, act: Callable, min_w := 0.0) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size.x = min_w
	b.pressed.connect(func() -> void: Sfx.ui("ui", -10))
	b.pressed.connect(act)
	return b

static func row(sep := 14) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	return h

static func column(sep := 12) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v
