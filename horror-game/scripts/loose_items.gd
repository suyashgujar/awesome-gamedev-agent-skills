class_name LooseItems extends Node3D
## Shows every item whose place is a spot or a dropped position, and keeps up as they move.

var _nodes := {}
var _spots := {}

func _ready() -> void:
	for s: Dictionary in Game.layout.spots:
		_spots["spot:" + s.id] = World.v3(s.p)
	Game.items_changed.connect(refresh)
	refresh()

func refresh() -> void:
	for item: String in _nodes.keys():
		if _nodes[item].get_meta("place") != Game.where(item):
			_nodes[item].queue_free()
			_nodes.erase(item)
	for item: String in Game.state.where:
		var place := Game.where(item)
		if _nodes.has(item) or not (place.begins_with("spot:") or place.begins_with("at:")):
			continue
		var p := Pickup.new()
		p.cfg = {"item": item, "loose": true}
		p.set_meta("place", place)
		p.position = place_of(place)
		p.rotation_degrees.y = hash(item + place) % 360
		add_child(p)
		_nodes[item] = p

func place_of(place: String) -> Vector3:
	if place.begins_with("spot:"):
		return _spots[place]
	var f := place.trim_prefix("at:").split_floats(",")
	return Vector3(f[0], f[1], f[2])
