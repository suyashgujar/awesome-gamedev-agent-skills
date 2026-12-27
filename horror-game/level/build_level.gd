extends Node
## Turns layout.json and the models into level/house.tscn, with collision and Pell's walkable area.
## godot --headless --path . res://level/build_level.tscn
## It replaces house.tscn, so changes made by hand in the editor are lost when this runs again.

const SCRIPTS := "res://scripts/usable/"
var layout: Dictionary
var house: Node3D

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://level/layout.json"))
	house = Node3D.new()
	house.name = "House"
	house.set_script(load("res://scripts/house.gd"))
	var building := _group("Building")
	for f: String in ResourceLoader.list_directory("res://assets/house"):
		if f.ends_with(".glb"):
			_add(building, (load("res://assets/house/" + f) as PackedScene).instantiate())
	_collision()
	_occluders()
	_props()
	_garden()
	_decals()
	_lights()
	_things()
	await _navigation()
	_doors()
	var packed := PackedScene.new()
	var err := packed.pack(house)
	if err == OK:
		err = ResourceSaver.save(packed, "res://level/house.tscn")
	print("house.tscn: ", error_string(err))
	house.free()
	get_tree().quit(err)

func _add(parent: Node, n: Node) -> void:
	parent.add_child(n, true)
	n.owner = house

func _group(n: String) -> Node3D:
	var g := Node3D.new()
	g.name = n
	_add(house, g)
	return g

func _collision() -> void:
	var body := StaticBody3D.new()
	body.name = "Walls"
	body.collision_layer = 1 | 32          # 32: also blocks pointing at things, which furniture does not
	_add(house, body)
	DirAccess.make_dir_recursive_absolute("res://level/collision")
	var parts: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/house/collision.json"))
	for n: String in parts:
		var s := ConcavePolygonShape3D.new()
		var raw := PackedFloat32Array(parts[n])
		var faces := PackedVector3Array()
		for k in raw.size() / 3:
			var i := k / 3 * 3 + 2 - k % 3        # Godot winds its triangles the other way, and the route finder cares
			faces.append(Vector3(raw[i * 3], raw[i * 3 + 1], raw[i * 3 + 2]))
		s.backface_collision = true
		s.set_faces(faces)
		var path := "res://level/collision/%s.res" % n
		ResourceSaver.save(s, path)
		var c := CollisionShape3D.new()
		c.name = n
		c.shape = load(path)
		_add(body, c)
	for r: Array in layout.ramps:      # smooth slopes over the steps
		var d := Vector3(0, r[5] - r[3], r[4] - r[2])
		_box(body, "Ramp", Vector3(r[1] - r[0], 0.2, d.length() + 0.1), Transform3D(Basis(Vector3.RIGHT, atan2(-d.y, d.z)), Vector3((r[0] + r[1]) / 2, (r[3] + r[5]) / 2, (r[2] + r[4]) / 2)).translated_local(Vector3(0, -0.1, 0)))
	# the edge of the grounds, and the ceiling of the ladder hole
	for e: Array in [[1.0, 33, 0.4, 10], [19.0, 33, 0.4, 10], [10, 36.8, 20, 0.4], [-5.2, -7, 0.4, 14.5], [24.3, -4, 0.4, 20]]:
		_box(body, "Edge", Vector3(e[2], 6, e[3]), Transform3D(Basis(), Vector3(e[0], 2, e[1])))

## Walls and floors that hide whatever is behind them, so it need not be drawn.
func _occluders() -> void:
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for q: Array in JSON.parse_string(FileAccess.get_file_as_string("res://assets/house/occluders.json")):
		var k := v.size()
		for p: Array in q:
			v.append(World.v3(p))
		ix.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
	var o := ArrayOccluder3D.new()
	o.set_arrays(v, ix)
	ResourceSaver.save(o, "res://level/occluder.res")
	var n := OccluderInstance3D.new()
	n.name = "Occluder"
	n.occluder = load("res://level/occluder.res")
	_add(house, n)

func _decals() -> void:
	var g := _group("Decals")
	for d: Array in layout.decals:
		var n := Decal.new()
		n.texture_albedo = load("res://assets/tex/%s.png" % d[0])
		n.size = Vector3(d[5], 0.16, d[6])
		n.position = Vector3(d[1], d[2], d[3])
		n.basis = Basis(Vector3.UP, deg_to_rad(d[4]))
		if d[7] == "wall":
			n.basis *= Basis(Vector3.RIGHT, PI / 2)       # its flat side against the wall
		n.albedo_mix = 0.75
		n.normal_fade = 0.6
		n.cull_mask = 1 | 2
		n.distance_fade_enabled = true
		n.distance_fade_begin = 12.0
		n.distance_fade_length = 4.0
		if d[0] == "decal_puddle":
			var orm := GradientTexture2D.new()              # wet: smooth
			orm.gradient = Gradient.new()
			orm.gradient.colors = PackedColorArray([Color(1, 0.06, 0), Color(1, 0.06, 0)])
			n.texture_orm = orm
		g.add_child(n)
		n.owner = house

## Trees and bushes at chosen spots; grass and fallen leaves scattered in patches that fade out with distance.
func _garden() -> void:
	var g := _group("Garden")
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 4
	for t: Array in layout.trees:
		var m := _model(t[0])
		m.position = Vector3(t[1], -0.05, t[2])
		m.rotation.y = rnd.randf() * TAU
		m.scale = Vector3.ONE * float(t[3])
		_add(g, m)
	var cell := 6.0
	for kind: String in ["grass_1", "grass_2", "grass_3", "litter_1", "litter_2"]:
		var src := _model(kind)
		var mesh: Mesh = (src.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		for cx in range(-1, 5):
			for cz in range(-3, 6):
				var at: Array[Transform3D] = []
				for i in 70 if kind.begins_with("grass") else 14:
					var p := Vector3((cx + rnd.randf()) * cell, -0.052, (cz + rnd.randf()) * cell)
					var near := _wild(p.x, p.z)
					if rnd.randf() < near:
						at.append(Transform3D(Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3.ONE * rnd.randf_range(0.55, 1.25) * (0.6 + near * 0.5)), p - Vector3(cx * cell, 0, cz * cell)))
				if at.is_empty():
					continue
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = mesh
				mm.instance_count = at.size()
				for i in at.size():
					mm.set_instance_transform(i, at[i])
				var n := MultiMeshInstance3D.new()
				n.multimesh = mm
				n.position = Vector3(cx * cell, 0, cz * cell)
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				n.visibility_range_end = 13.0
				n.visibility_range_end_margin = 4.0
				n.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				n.name = "%s_%d_%d" % [kind, cx, cz]
				n.set_meta("scatter", true)
				_add(g, n)
		src.free()

## How overgrown the ground is at a point: nothing on paths or indoors, thickest along walls.
func _wild(x: float, z: float) -> float:
	if z > 30.6 or z < -13.5 or x < -13.8 or x > 29.8 or (z < 5 and (x < -4.9 or x > 23.9)):
		return 0.0
	if x > -0.5 and x < 21.6 and z > -0.4 and z < 12.5 and not (x > 16.2 and z < 5.3):
		return 0.0
	if x > 18.7 and x < 23.3 and z > -12.4 and z < -8.2:
		return 0.0
	if z > 12 and (absf(x - 8 - 0.5 * sin((z - 13.9) * 0.81) * (31.0 - z) / 17.0) < 1.5 or (z < 17.4 and x > 7 and x < 20.4)):
		return 0.05
	if z < 0 and Vector2(x - 3, z + 8).length() < 1.5:
		return 0.1
	var edge := minf(minf(absf(z + 13.6), absf(z - 27.8)), minf(absf(x + 5.0) if z < 0.5 else 9.0, absf(x - 24.0) if z < 5.5 else 9.0))
	if z > 12:
		edge = minf(edge, absf(z - 12.4))
	return clampf(0.95 - edge * 0.14, 0.38, 0.95)

func _box(parent: Node, n: String, size: Vector3, t: Transform3D) -> void:
	var c := CollisionShape3D.new()
	c.name = n
	c.shape = BoxShape3D.new()
	c.shape.size = size
	c.transform = t
	_add(parent, c)

func _model(n: String) -> Node3D:
	var p := Models.path(n)
	if p == "":
		push_error("missing model " + n)
		return Node3D.new()
	return load(p).instantiate()

func _place(n: Node3D, a: Dictionary) -> void:
	n.position = World.v3(a.p)
	n.rotation_degrees.y = a.r

func _solid(body: Node, m: Node3D, n: String, t: Transform3D) -> void:
	var b := Models.box(m)
	b = AABB(b.position * m.scale, b.size * m.scale)
	if maxf(b.size.x, b.size.z) < 0.35 or b.size.y < 0.25:
		return
	var s := b.size * Vector3(0.94, 1, 0.94)
	_box(body, n, s, t.translated_local(b.get_center()))

func _props() -> void:
	var g := _group("Props")
	var body := StaticBody3D.new()
	body.name = "PropBodies"
	_add(house, body)
	for p: Dictionary in layout.props:
		var m := _model(p.n)
		m.name = p.tag if p.tag else p.n
		_place(m, p)
		m.scale = Vector3.ONE * p.s
		if p.tag:
			m.set_meta("tag", p.tag)
		if ["bulb", "chandelier", "pendant", "sconce", "lamp", "lantern", "candl"].any(func(k: String) -> bool: return k in p.n):
			m.add_to_group("fitting", true)          # a lamp must not shade its own light
		_add(g, m)
		if p.tag:
			m.add_to_group("tag_" + p.tag, true)
		if p.col == null:
			_solid(body, m, p.n, Transform3D(Basis(Vector3.UP, deg_to_rad(p.r)), World.v3(p.p)))

func _lights() -> void:
	var g := _group("Lights")
	for l: Dictionary in layout.lights:
		var o: Light3D
		if l.k == "car":
			o = SpotLight3D.new()
			o.spot_range = l.r
			o.spot_angle = 32
			o.rotation_degrees = Vector3(-6, -102, 0)
		else:
			o = OmniLight3D.new()
			o.omni_range = l.r
			o.omni_attenuation = 1.25
		o.name = l.id
		o.position = World.v3(l.p)
		o.light_color = Color(l.c[0], l.c[1], l.c[2]).lerp(Color(1, 0.95, 0.86), 0.0 if l.k == "fire" else 0.35)
		o.light_energy = l.e * 2.4
		o.light_size = 0.04
		o.light_specular = 0.45
		o.shadow_enabled = l.sh
		o.shadow_bias = 0.06
		o.shadow_normal_bias = 1.2
		o.distance_fade_enabled = true
		o.distance_fade_begin = 16.0 if l.k != "yard" else 40.0
		o.distance_fade_shadow = 11.0 if l.k != "yard" else 24.0
		o.distance_fade_length = 4.0
		o.set_script(load("res://scripts/lamp.gd"))
		o.set("kind", l.k)
		_add(g, o)

func _things() -> void:
	var g := _group("Things")
	var body: Node = house.get_node("PropBodies")
	for a: Dictionary in layout.act:
		var file: String = {"pickup": "pickup", "look": "note", "drawer": "container"}.get(a.t, a.t)
		var u := Node3D.new()
		u.set_script(load(SCRIPTS + file + ".gd"))
		u.name = a.id if not g.has_node(NodePath(a.id)) else a.id + "_" + a.t
		_place(u, a)
		var cfg := {}
		for k: String in a:
			if k not in ["t", "id", "p", "r"]:
				cfg[k] = a[k]
		u.set("id", a.id)
		u.set("cfg", cfg)
		_add(g, u)
		var name_: String = a.get("model", {"safe": "safe", "piano": "piano", "guestbook": "guestbook", "bell": "bell", "dumbwaiter": "dumbwaiter", "tea": "tea",
			"ladder": "ladder" if a.id == "ladder_up" else "hatch", "musicbox": "musicbox", "floorboard": "floorboard", "suitcase_mine": "suitcase", "medcab": "medcab",
			"dollhouse": "dollhouse", "projector": "filmstrip_projector_8mm", "suitcase_ruth": "suitcase", "valves": "valves", "shutter": "garage_shutter", "padlock": "padlock", "well": "well"}.get(a.t, ""))
		if name_ != "" and name_ != "scratches":
			var m := _model(name_)
			m.name = "Model"
			m.scale = Vector3.ONE * a.get("s", 1.0)
			_add(u, m)
			var b := Models.box(m)
			b = AABB(b.position * m.scale, b.size * m.scale)
			if a.t in ["note", "bell", "guestbook", "tea"]:
				b = b.grow(0.04)
			u.set("hit_size", b.size)
			u.set("hit_at", b.get_center())
			if a.t not in ["note", "look", "pickup", "floorboard", "ladder", "valves", "shutter", "suitcase_mine", "well", "dumbwaiter"]:
				_solid(body, m, a.id, u.transform)
			if a.t == "dumbwaiter":
				u.set("hit_size", Vector3(1.0, 1.0, 0.25))
				u.set("hit_at", Vector3(0, 1.15, 0.42))
				_box(body, a.id, Vector3(1.0, 2.6, 0.85), u.transform.translated_local(Vector3(0, 1.3, 0)))
			if a.t == "well":
				_box(body, a.id, Vector3(1.9, 0.95, 1.9), u.transform.translated_local(Vector3(0, 0.45, 0)))
			if a.t == "shutter":
				_box(body, a.id, Vector3(2.8, 2.4, 0.12), u.transform.translated_local(Vector3(0, 1.2, 0)))

func _navigation() -> void:
	var region := NavigationRegion3D.new()
	region.name = "Walkable"
	var nm := NavigationMesh.new()
	nm.agent_radius = 0.28
	nm.agent_height = 1.75
	nm.agent_max_climb = 0.25
	nm.agent_max_slope = 48
	nm.cell_size = 0.07
	nm.cell_height = 0.05
	nm.region_min_size = 12
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_collision_mask = 1
	nm.filter_baking_aabb = AABB(Vector3(-6, -3.2, -14), Vector3(31, 12, 30))
	region.navigation_mesh = nm
	_add(house, region)
	# close every doorway while baking; a link bridges it when the door may be used
	var plugs := StaticBody3D.new()
	var stage := Node3D.new()              # a copy in the running tree, just for baking
	add_child(stage)
	stage.add_child(house.get_node("Walls").duplicate())
	stage.add_child(house.get_node("PropBodies").duplicate())
	stage.add_child(plugs)
	for d: Dictionary in layout.doors:
		var s := CollisionShape3D.new()
		s.shape = BoxShape3D.new()
		s.shape.size = Vector3(d.w + 0.3, 2.2, 0.3) if d.ax == 0 else Vector3(0.3, 2.2, d.w + 0.3)
		plugs.add_child(s)
		s.position = Vector3(d.x, d.y + 1.1, d.z)
	await get_tree().physics_frame
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nm, src, stage)
	NavigationServer3D.bake_from_source_geometry_data(nm, src)
	stage.queue_free()
	print("walkable polygons: ", nm.get_polygon_count())
	ResourceSaver.save(nm, "res://level/walkable.res")
	region.navigation_mesh = load("res://level/walkable.res")

func _doors() -> void:
	var g := _group("Doors")
	for d: Dictionary in layout.doors:
		var n := Node3D.new()
		n.set_script(load(SCRIPTS + "door.gd"))
		n.name = "door_" + d.id
		n.position = Vector3(d.x - (d.w / 2 if d.ax == 0 else 0.0), d.y, d.z - (d.w / 2 if d.ax == 1 else 0.0))
		n.rotation_degrees.y = 0 if d.ax == 0 else -90
		n.set("id", d.id)
		n.set("lock", d.lock if d.lock else "")
		n.set("label", d.label if d.label else "")
		n.set("width", d.w)
		_add(g, n)
		n.add_to_group("door", true)
		var leaf := AnimatableBody3D.new()
		leaf.name = "Leaf"
		leaf.collision_layer = 3
		leaf.sync_to_physics = false
		_add(n, leaf)
		var m := _model(d.model)
		m.name = "Model"
		m.scale.x = (d.w - 0.01) / Models.box(m).end.x
		_add(leaf, m)
		_box(leaf, "Shape", Vector3(d.w - 0.03, 2.05, 0.06), Transform3D(Basis(), Vector3(d.w / 2, 1.03, 0)))
		var link := NavigationLink3D.new()
		link.name = "Link"
		link.start_position = Vector3(d.w / 2, 0.05, -0.62)
		link.end_position = Vector3(d.w / 2, 0.05, 0.62)
		_add(n, link)
