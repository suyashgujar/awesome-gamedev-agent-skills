class_name Models
## Finds a model by name, whether it came from the prop library or was made for this game.

static func path(n: String) -> String:
	for p: String in ["res://assets/models/%s.glb" % n, "res://assets/own/%s.gltf" % n, "res://assets/props/%s/%s.gltf" % [n, n], "res://assets/people/%s.gltf" % n]:
		if ResourceLoader.exists(p):
			return p
	return ""

static func make(n: String) -> Node3D:
	var p := path(n)
	if p == "":
		push_error("No model named " + n)
		return Node3D.new()
	return dress((load(p) as PackedScene).instantiate())

## Gives every surface the material its name asks for. The models only carry names, so one
## material file in res://materials changes everything made of it.
static func dress(root: Node) -> Node3D:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var was := m.mesh.surface_get_material(i)
			if was and was.resource_path.begins_with("res://materials/"):
				continue
			var file := "res://materials/%s.tres" % (was.resource_name if was else "")
			if ResourceLoader.exists(file):
				m.mesh.surface_set_material(i, load(file))
			else:
				push_warning("no material %s for %s" % [file, root.name])
	return root

## The box around every mesh below `root`, in root's own space.
static func box(root: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: Node in root.find_children("*", "MeshInstance3D", true, false):
		var t := Transform3D.IDENTITY
		var n: Node = m
		while n != root:
			t = (n as Node3D).transform * t
			n = n.get_parent()
		var b: AABB = t * (m as MeshInstance3D).get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out
