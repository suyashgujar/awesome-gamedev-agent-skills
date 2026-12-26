class_name HideSpot extends Usable
## Somewhere to hide. Styles: wardrobe, bed, table, bath.

const EYES := {"bed": 0.26, "table": 0.5, "bath": 0.95, "wardrobe": 1.45}
var nailed := false: set = _set_nailed
var occupied := false
var style := "wardrobe"

func setup() -> void:
	add_to_group("hide")
	style = cfg.get("style", "wardrobe")
	var s: float = cfg.get("s", 1.0)
	match style:
		"bed": hit = make_hit(Vector3(cfg.get("half", 0.5) * 2.0, 0.34, 1.9) * Vector3(s, 1, s), Vector3(0, 0.19, 0))
		"table": hit = make_hit(Vector3(1.9, 0.6, 1.0), Vector3(0, 0.35, 0))
		"bath": hit = make_hit(Vector3(1.7, 1.2, 0.8), Vector3(0, 0.75, 0))

func _set_nailed(on: bool) -> void:
	nailed = on
	var b := get_node_or_null("Board")
	if on and b == null:
		b = Models.make("board")
		b.name = "Board"
		add_child(b)
		b.position = Vector3(0, 1.1, hit_at.z + hit_size.z / 2 + 0.03)
		b.rotation_degrees.z = 14
	elif b and not on:
		b.queue_free()

func prompt() -> String:
	if occupied:
		return ""
	if nailed:
		return "Nailed shut"
	return {"bed": "Hide under the bed", "table": "Hide under the table", "bath": "Hide behind the curtain"}.get(style, "Hide in the " + cfg.get("label", "wardrobe"))

func use(p: Player) -> void:
	if nailed:
		Game.say.emit("He has nailed it shut.")
		return
	if Game.in_hand() in ["battery", "petrol"]:
		Game.say.emit("Not with this in my arms.")
		return
	occupied = true
	Game.state.hides[id] = int(Game.state.hides.get(id, 0)) + 1
	Sfx.at("door_open" if style == "wardrobe" else "step_carpet", aim_point(), -12)
	Game.noise(aim_point(), 2.5)
	p.enter_hiding(self)

func left() -> void:
	occupied = false
	Sfx.at("creak", aim_point(), -14)
	Game.noise(aim_point(), 2.5)

## Eyes sit at the front face: the crack in the doors, or the edge of the bed.
func eye_point() -> Vector3:
	var at := Vector3(0, EYES[style], 0)
	if style == "wardrobe":
		at.z = hit_at.z + hit_size.z / 2 + 0.03
	return to_global(at + _side() * {"bed": cfg.get("half", 0.5) + 0.04, "table": 0.35, "bath": 0.3, "wardrobe": 0.0}[style])

func eye_yaw() -> float:
	var out := global_basis * (Vector3.BACK if style == "wardrobe" else _side())
	return atan2(-out.x, -out.z)

## The side of a bed or table that faces the most open floor.
func _side() -> Vector3:
	if style == "wardrobe":
		return Vector3.BACK
	var best := Vector3.RIGHT
	var far := 0.0
	var options := [Vector3.RIGHT, Vector3.LEFT]
	if style in ["table", "bath"]:
		options = [Vector3.BACK, Vector3.FORWARD]
	for d: Vector3 in options:
		var from := to_global(Vector3(0, 0.9, 0))
		var hit_ := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + global_basis * d * 6, 1))
		var len_: float = from.distance_to(hit_.position) if hit_ else 6.0
		if len_ > far:
			far = len_
			best = d
	return best

## Where Pell stands to look inside.
func front() -> Vector3:
	return to_global(_side() * (cfg.get("half", 0.5) + 0.55) if style != "wardrobe" else Vector3(0, 0, hit_at.z + hit_size.z / 2 + 0.65))
