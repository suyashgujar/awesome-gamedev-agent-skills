class_name Models
## Finds a model by name, whether it came from the prop library or was made for this game.

static func path(n: String) -> String:
	for p: String in ["res://assets/own/%s.gltf" % n, "res://assets/props/%s/%s.gltf" % [n, n], "res://assets/people/%s.gltf" % n]:
		if ResourceLoader.exists(p):
			return p
	return ""

static func make(n: String) -> Node3D:
	var p := path(n)
	if p == "":
		push_error("No model named " + n)
		return Node3D.new()
	return (load(p) as PackedScene).instantiate()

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
