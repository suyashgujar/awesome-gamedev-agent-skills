class_name House extends Node3D
## The building: lets the rest of the game find rooms, doors, lamps and things by name.

var _high: GeometryInstance3D

func _ready() -> void:
	Models.dress(self)
	add_to_group("house")
	for m: MeshInstance3D in $Building.find_children("*_glass", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_thin_out()
	Settings.changed.connect(_quality)
	_quality()
	for m: Node in get_tree().get_nodes_in_group("fitting"):
		for g: Node in m.find_children("*", "GeometryInstance3D", true, false):
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	_glow(Vector3(3, 1.55, 12.02), Vector2(1.5, 1.3), 1.0)        # warm windows, seen only from outside
	_glow(Vector3(13, 1.55, 12.02), Vector2(1.3, 1.3), 0.35)
	_glow(Vector3(3, 4.7, 12.02), Vector2(1.3, 1.2), 0.5)
	_glow(Vector3(7.4, 4.7, 12.02), Vector2(1.1, 1.2), 0.7)

## The detail is only affordable if nothing is drawn that cannot be noticed: small things vanish at a distance
## and cast no shadows, and lamps indoors do not redraw the roof and garden for their shadows.
func _thin_out() -> void:
	for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		var size := (m.global_transform.basis * m.get_aabb().size).abs()
		var big := maxf(size.x, maxf(size.y, size.z))
		var own := str(get_path_to(m))
		if "stairs" in own:
			m.layers |= 15 << 10
		elif own.begins_with("Building/"):
			m.layers |= World.floor_layer((m.global_transform * m.get_aabb()).get_center().y)
		else:
			m.layers |= World.floor_layer(m.global_position.y)
		if own.begins_with("Building/"):
			if "outside" in own or "grounds" in own:
				m.layers = 2 | World.OUTDOORS
			elif m.name.ends_with("_walls"):
				m.layers |= 4 | World.OUTDOORS      # 4: also stands in the moonlight
			if m.name.ends_with("_high"):
				_high = m
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif own.begins_with("Garden/"):
			m.layers = 2 | World.OUTDOORS
			var far := Vector2(m.global_position.x - 8, m.global_position.z - 10)
			if far.length() > 32.0 or m is MultiMeshInstance3D:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif big > 0.6 and World.room_at(m.global_position + Vector3.UP * 0.3) == "outside":
			m.layers |= 4 | World.OUTDOORS
		elif own.begins_with("Doors/"):
			m.layers |= 4 | World.OUTDOORS
		elif own.begins_with("Props/") and big < 1.3:
			if big < 0.42 or "cobweb" in own:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = 11.0 if big < 0.42 else 17.0
			m.visibility_range_end_margin = 1.0
	for l: Light3D in $Lights.get_children():
		var open_air: bool = l.get("kind") in ["yard", "car"] or l.name == "sign"
		l.shadow_caster_mask = World.PEOPLE | (World.OUTDOORS if open_air else World.floor_layer(l.global_position.y))

func _quality() -> void:
	for m: Node in $Garden.get_children():
		if m is MultiMeshInstance3D:
			m.visible = Settings.at("quality") > 0

## Called when the player goes in or out.
func seen_from_outside(yes: bool) -> void:
	if _high:
		_high.visible = yes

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
