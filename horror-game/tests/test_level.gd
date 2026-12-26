extends Check
## Pell can walk everywhere he should, the player can stand where they are put, and everything usable can be pointed at.

func run() -> void:
	await start_game()
	await first_night()
	for d: Door in get_tree().get_nodes_in_group("door"):
		d.locked = false
		d.link.enabled = true
	await frames(40)
	var map := pell.get_world_3d().navigation_map
	var from := Vector3(7.4, 0, 10.4)
	for p: Dictionary in Game.layout.patrol:
		var at := World.v3(p.p)
		var path := NavigationServer3D.map_get_path(map, from, at, true)
		var end := path[-1] if path.size() else Vector3.INF
		ok(end.distance_to(at) < 0.75, "Pell reaches %s (ends %s, wants %s)" % [p.n, end, at])
	for at: Vector3 in [Director.BED, Director.HOME, Pell.TRAY, Vector3(1.95, 0, 9.75), Vector3(17.6, 0, 7.6), Vector3(7.7, 0, 9.6), Vector3(3.4, 0, 1.35)]:
		var c := NavigationServer3D.map_get_closest_point(map, at)
		ok(c.distance_to(at) < 0.6, "open floor at %s (nearest %s)" % [at, c])
	for h: HideSpot in get_tree().get_nodes_in_group("hide"):
		var c := NavigationServer3D.map_get_closest_point(map, h.front())
		ok(Vector2(c.x - h.front().x, c.z - h.front().z).length() < 0.8 and absf(c.y - h.front().y) < 0.5, "Pell can check %s (front %s, nearest %s)" % [h.id, h.front(), c])
	# every usable thing: from some open spot nearby, a ray from eye height must hit it first
	for u: Usable in get_tree().get_nodes_in_group("usable"):
		if u is PellKey or u.id == "bed" or u is Door or u.hit == null:
			continue
		ok(await reach(u, map), "can point at %s (%s) at %s" % [u.id if u.id else str(u.cfg), u.get_script().get_global_name(), u.aim_point()])
	for s: Dictionary in Game.layout.spots:
		var p := Pickup.new()
		p.cfg = {"item": "winch_handle" if s.bulky else "crank", "loose": true}
		p.position = World.v3(s.p)
		main.add_child(p)
		ok(await reach(p, map), "can point at spot %s %s" % [s.id, s.p])
		p.queue_free()
	for b: String in Director.BOTTLES:
		var p := Pickup.new()
		p.cfg = {"item": b, "loose": true}
		p.position = Director.BOTTLES[b]
		main.add_child(p)
		ok(await reach(p, map), "can point at %s" % b)
		var q := PhysicsRayQueryParameters3D.create(p.position + Vector3.UP * 0.1, p.position + Vector3.DOWN * 0.2, 1)
		var under := player.get_world_3d().direct_space_state.intersect_ray(q)
		ok(not under.is_empty() and absf(under.position.y - p.position.y) < 0.06, "%s stands on something: %s" % [b, under.get("position")])
		p.queue_free()

func reach(u: Usable, map: RID) -> bool:
	u.visible = true
	u.enable_hit(true)
	if u.get_parent() is Usable:             # a reward is taken after its box has opened
		u.get_parent().enable_hit(false)
	await get_tree().physics_frame
	var aim := u.aim_point()
	var space := player.get_world_3d().direct_space_state
	for ring: float in [0.8, 1.2, 0.5, 1.5]:
		for k in 16:
			var a := TAU * k / 16.0
			var floor_y: float = Game.layout.levels[["C", "G", "U", "A"][World.storey(aim.y - 0.3)]] if aim.y < 5.9 else 6.1
			var want := Vector3(aim.x + cos(a) * ring, floor_y, aim.z + sin(a) * ring)
			var at := NavigationServer3D.map_get_closest_point(map, want)
			if at.distance_to(want) > 0.3:
				continue
			for eye: float in [Player.EYE, Player.EYE_LOW]:
				var e := at + Vector3.UP * eye
				if e.distance_to(aim) > 2.05:
					continue
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(e, e + (aim - e).normalized() * 2.1, Player.POINT))
				if hit and hit.collider.has_meta("usable") and hit.collider.get_meta("usable") == u:
					return true
	return false
