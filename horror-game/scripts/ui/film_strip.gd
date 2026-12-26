class_name FilmStrip extends Control
## Three birthdays on flickering film. The candles can be counted.

signal finished
const NAMES := ["EDITH", "CLARA", "THOMAS"]
var ages := []
var _t := 0.0
var _last := -1

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE

func _process(dt: float) -> void:
	_t += dt
	var n := int(_t / 5.0)
	if n != _last:
		_last = n
		Sfx.ui("slide", -8)
	if _t > 15.2:
		set_process(false)
		finished.emit()
	queue_redraw()

func _draw() -> void:
	var n := mini(int(_t / 5.0), 2)
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.012, 0.010, 0.008))
	var w := minf(size.x * 0.62, size.y * 1.05)
	var r := Rect2(size.x / 2 - w / 2, size.y / 2 - w * 0.375, w, w * 0.75)
	r.position += Vector2(randf_range(-1.5, 1.5), randf_range(-2, 2))
	var glow := randf_range(0.92, 1.0) * clampf(fmod(_t, 5.0) * 3.0, 0, 1)
	draw_rect(r, Color(0.20, 0.13, 0.07) * glow)
	for i in 7:
		draw_circle(r.get_center() + Vector2(0, w * 0.04), w * (0.36 - i * 0.045), Color(0.75, 0.45, 0.16, 0.055 * glow))
	var count := int(ages[n])
	var cake := Rect2(r.position.x + w * 0.14, r.position.y + w * 0.47, w * 0.72, w * 0.16)
	# the birthday face behind the candles, a shape and two lit eyes
	var face := Vector2(r.get_center().x, r.position.y + w * [0.20, 0.25, 0.29][n])
	draw_circle(face, w * 0.075, Color(0.62, 0.42, 0.24) * glow)
	draw_rect(Rect2(face.x - w * 0.11, face.y + w * 0.075, w * 0.22, w * 0.2), Color(0.16, 0.10, 0.07) * glow)
	for x: float in [-0.027, 0.027]:
		draw_circle(face + Vector2(x * w, -w * 0.006), w * 0.0085, Color(0.05, 0.03, 0.02))
	draw_rect(cake, Color(0.80, 0.70, 0.54) * glow)
	draw_rect(Rect2(cake.position, Vector2(cake.size.x, w * 0.02)), Color(0.93, 0.86, 0.72) * glow)
	var rows := ceili(count / 13.0)
	for i in count:
		var row := i / 13
		var in_row := mini(13, count - row * 13)
		var x := cake.position.x + cake.size.x * ((i % 13) + 0.5 + (13 - in_row) / 2.0) / 13.0
		var y := cake.position.y + row * w * 0.05
		draw_rect(Rect2(x - w * 0.004, y - w * 0.045, w * 0.008, w * 0.045), Color(0.90, 0.80, 0.68) * glow)
		draw_circle(Vector2(x, y - w * 0.053), w * 0.0085 * randf_range(0.85, 1.15), Color(1.0, 0.78, 0.30) * glow)
	var f := Look.font("title")
	draw_string(f, Vector2(r.position.x, r.end.y - w * 0.035), "%s   %d" % [NAMES[n], count], HORIZONTAL_ALIGNMENT_CENTER, w, int(w * 0.055), Color(0.95, 0.87, 0.70) * glow)
	for i in 3:
		var sx := r.position.x + randf() * w
		draw_line(Vector2(sx, r.position.y), Vector2(sx + randf_range(-3, 3), r.end.y), Color(1, 1, 0.9, 0.07), 1.0)
