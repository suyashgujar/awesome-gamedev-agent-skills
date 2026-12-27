class_name Models
## Finds a model by name.

static func path(n: String) -> String:
	var p := "res://assets/models/%s.glb" % n
	return p if ResourceLoader.exists(p) else ""

static func make(n: String) -> Node3D:
	var p := path(n)
	if p == "":
		push_error("No model named " + n)
		return Node3D.new()
	return dress((load(p) as PackedScene).instantiate())

## Gives every surface the material its name asks for. The models only carry names, so one
## material file in res://materials changes everything made of it.
static func dress(root: Node) -> Node3D:
	for n: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var mesh: Mesh = n.mesh if n is MeshInstance3D else n.multimesh.mesh if n is MultiMeshInstance3D else null
		if not mesh is ArrayMesh:
			continue
		for i in mesh.get_surface_count():
			var was := mesh.surface_get_material(i)
			if was and was.resource_path.begins_with("res://materials/"):
				continue
			var file := "res://materials/%s.tres" % (was.resource_name if was else "")
			if ResourceLoader.exists(file):
				mesh.surface_set_material(i, load(file))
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
