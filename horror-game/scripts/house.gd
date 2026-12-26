class_name House extends Node3D
## The building: lets the rest of the game find rooms, doors, lamps and things by name.

func _ready() -> void:
	for m: Node in get_tree().get_nodes_in_group("fitting"):
		for g: Node in m.find_children("*", "GeometryInstance3D", true, false):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	_glow(Vector3(3, 1.55, 12.02), Vector2(1.5, 1.3), 1.0)        # warm windows, seen only from outside
	_glow(Vector3(13, 1.55, 12.02), Vector2(1.3, 1.3), 0.35)
	_glow(Vector3(3, 4.7, 12.02), Vector2(1.3, 1.2), 0.5)
	_glow(Vector3(7.4, 4.7, 12.02), Vector2(1.1, 1.2), 0.7)

func _glow(at: Vector3, size: Vector2, strength: float) -> void:
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	q.mesh.size = size
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.62, 0.28) * strength
	q.material_override = m
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(q)
	q.position = at

func door(id: String) -> Door:
	return get_node("Doors/door_" + id)

func thing(id: String) -> Usable:
	return get_node_or_null("Things/" + id) as Usable

func lamp(id: String) -> Light3D:
	return get_node_or_null("Lights/" + id) as Light3D

func tagged(tag: String) -> Array[Node]:
	return get_tree().get_nodes_in_group("tag_" + tag)
