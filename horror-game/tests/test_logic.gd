extends Node
## Every random game must be finishable by every ending. No scene needed.
## godot --headless --path . res://tests/test_logic.tscn
var failed := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
		push_error("FAIL " + label)

func _ready() -> void:
	var layout: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://level/layout.json"))
	var boxes: Array = layout.act.filter(func(a: Dictionary) -> bool: return a.t in ["container", "drawer"])
	var region := {}
	for s: Dictionary in layout.spots:
		region["spot:" + s.id] = s.region
	for c: Dictionary in boxes:
		region["in:" + c.id] = c.region
	var variety := {}
	for n in 3000:
		var g := Rules.generate(n, layout.spots, boxes)
		var have := Rules.reachable(g.where, region)
		for goal: String in ["END_FRONT", "END_CAR", "ines"]:
			check(have.has(goal), "seed %d cannot reach %s" % [n, goal])
		check(g.where.size() == Rules.LOOSE.size(), "seed %d places every item" % n)
		var used := {}
		for item: String in g.where:
			check(not used.has(g.where[item]), "seed %d puts two items in one place" % n)
			used[g.where[item]] = true
			variety[item + g.where[item]] = true
			check(region[g.where[item]] in Rules.LOOSE[item], "seed %d region of %s" % [n, item])
		check(g.codes.valves != [0, 0, 0], "valves start unsolved")
	check(variety.size() > 60, "placements vary (%d)" % variety.size())
	# an unreachable placement must be noticed, or the checks above prove nothing
	var broken := Rules.generate(1, layout.spots, boxes)
	broken.where["minute_hand"] = "in:c_cellar"
	check(not Rules.reachable(broken.where, region).has("END_FRONT"), "solver notices a locked-in item")
	# the fuse board has exactly one answer that powers what is needed
	var answers := 0
	for m in 64:
		var on := range(6).map(func(i: int) -> bool: return m >> i & 1)
		if Rules.NEEDED.all(func(i: int) -> bool: return on[i]) and Rules.fuse_load(on) <= Rules.MAIN_LOAD:
			answers += 1
	check(answers == 1, "one fuse answer, got %d" % answers)
	check(Data.clock_words([2, 50]) == "ten to three", "clock words to")
	check(Data.clock_words([11, 35]) == "twenty-five to twelve", "clock words wrap")
	check(Data.clock_words([4, 15]) == "a quarter past four", "clock words past")
	for id: String in Data.NOTES:
		check(not Data.note_text(id, broken.codes).contains("{"), "note %s has no holes" % id)
	print("Results: logic, %d failed" % failed)
	get_tree().quit(1 if failed else 0)
