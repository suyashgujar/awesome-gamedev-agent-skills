class_name Pickup extends Usable
## An item lying in the world. cfg: item, optional needs (a flag that uncovers it).

var item := ""

## Puts a reward inside another object. It appears once `needs` is set and is gone once taken.
static func inside(parent: Node3D, item_id: String, at: Vector3, needs := "", rot := Vector3.ZERO) -> Pickup:
	var p := Pickup.new()
	p.cfg = {"item": item_id, "needs": needs}
	p.position = at
	p.rotation_degrees = rot
	parent.add_child(p)
	return p

func setup() -> void:
	item = cfg.item
	if get_node_or_null("Model") == null:
		var m := Models.make(Data.ITEMS[item][1])
		m.name = "Model"
		add_child(m)
		if item.contains("key") and item != "battery":
			m.scale = Vector3.ONE * 1.25
	if hit == null:
		var b := Models.box($Model)
		b = AABB(b.position * $Model.scale, b.size * $Model.scale)
		var least := Vector3.ONE * (0.14 if not item in Rules.BULKY else 0.2)
		hit = make_hit(b.size.max(least), b.get_center())
	if cfg.get("hook"):
		$Model.rotation_degrees = Vector3(90, 0, 0)
	on_change()

func on_change() -> void:
	var here: bool = Game.where(item) == "" and (cfg.get("needs", "") == "" or Game.flag(cfg.needs))
	if cfg.get("loose"):
		here = true
	visible = here
	enable_hit(here)

## Big things and bottles are carried in the hand, one at a time.
func _in_hand() -> bool:
	return item in Rules.BULKY or item.begins_with("bottle")

func restore() -> void:
	on_change()

func prompt() -> String:
	if not visible:
		return ""
	var n: String = Data.ITEMS[item][0]
	if _in_hand():
		return "Swap for %s" % n.to_lower() if Game.in_hand() != "" else "Carry %s" % n.to_lower()
	return "Take %s" % n.to_lower()

func use(p: Player) -> void:
	if _in_hand():
		var old := Game.in_hand()
		if old != "":
			var at := p._feet()
			Game.put(old, "at:%.2f,%.2f,%.2f" % [at.x, at.y, at.z])
		Game.put(item, "hand")
		Game.toast.emit(Data.ITEMS[item][0])
		if item in ["battery", "petrol"]:
			Game.say.emit("Heavy. I can't run with this.")
	else:
		Game.put(item, "pocket")
		Game.toast.emit(Data.ITEMS[item][0])
	Sfx.at("key" if item.contains("key") else "pickup", global_position, -4)
	Game.noise(global_position, 1.5)
