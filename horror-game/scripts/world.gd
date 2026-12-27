class_name World
## Questions about the building that need only the layout data.

static var _rugs: Array = []

static func room_at(p: Vector3) -> String:
	for n: String in Game.layout.rooms:
		var r: Dictionary = Game.layout.rooms[n]
		if p.y > r.y - 0.6 and p.y < r.y + r.h - 0.2 and Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), _poly(r)):
			return n
	return "stairs" if p.x > 8.8 and p.x < 10 and p.z > 0 and p.z < 5.7 and p.y < 5.9 else "attic" if p.y > 5.9 else "outside"

static func _poly(r: Dictionary) -> PackedVector2Array:
	if not r.has("packed"):
		var a := PackedVector2Array()
		for q: Array in r.poly:
			a.append(Vector2(q[0], q[1]))
		r["packed"] = a
	return r.packed

static func surface(p: Vector3) -> String:
	if _rugs.is_empty():
		_rugs = Game.layout.props.filter(func(a: Dictionary) -> bool: return a.n in ["rug", "rug_round", "runner"])
	for a: Dictionary in _rugs:
		var half: Vector2 = {"rug": Vector2(1.3, 0.85), "rug_round": Vector2(0.8, 0.8), "runner": Vector2(0.45, 1.5)}[a.n]
		var d := Vector2(p.x - a.p[0], p.z - a.p[2]).rotated(deg_to_rad(a.r))
		if absf(p.y - a.p[1]) < 0.4 and absf(d.x) < half.x and absf(d.y) < half.y:
			return "carpet"
	var room := room_at(p)
	if room in ["stairs", "attic"]:
		return "wood"
	return Game.layout.rooms[room].surface if room != "outside" else "dirt"

static func is_indoors(p: Vector3) -> bool:
	return room_at(p) != "outside"

## Which floor: 0 cellar, 1 ground, 2 upper, 3 attic.
static func storey(y: float) -> int:
	return 0 if y < -1.2 else 1 if y < 2.2 else 2 if y < 5.4 else 3

## Lamps draw shadows only of what stands on their own floor. These are the picture layers that say which floor that is.
const PEOPLE := 1 << 8
const OUTDOORS := 1 << 9

static func floor_layer(y: float) -> int:
	return 1 << (10 + (0 if y < -0.3 else 1 if y < 3.0 else 2 if y < 6.0 else 3))

static func cast_everywhere(body: Node) -> void:
	for g: GeometryInstance3D in body.find_children("*", "GeometryInstance3D", true, false):
		g.layers |= PEOPLE

static func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
