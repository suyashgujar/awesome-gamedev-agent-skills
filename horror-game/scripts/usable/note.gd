extends Usable
## Something to read. cfg.note overrides the text id; pinned pages hang on the wall.

func setup() -> void:
	var note_id: String = cfg.get("note", id)
	cfg["note"] = note_id
	if cfg.get("model", "") == "scratches":
		var q := MeshInstance3D.new()
		q.mesh = QuadMesh.new()
		q.mesh.size = Vector2(0.9, 0.45)
		var m := StandardMaterial3D.new()
		m.albedo_texture = load("res://assets/tex/scratches_diff.png")
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.roughness = 0.95
		q.material_override = m
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(q)
		hit = make_hit(Vector3(0.9, 0.5, 0.1), Vector3.ZERO)
	elif cfg.get("invisible"):
		hit = make_hit(Vector3(2.6, 1.0, 0.4), Vector3.ZERO)
	elif cfg.get("pinned"):
		$Model.rotation_degrees.x = 90

func prompt() -> String:
	return "Look" if cfg.note in ["portrait", "scratches", "graves"] else "Read"

func use(_p: Player) -> void:
	Sfx.ui("paper", -8)
	Game.read_note(cfg.note)
	UI.read(cfg.note)
