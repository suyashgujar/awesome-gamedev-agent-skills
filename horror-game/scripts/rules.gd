class_name Rules
## The puzzle chain as data: where items may lie, what opens what, and the random codes.
## Nothing here touches the scene tree, so tests can check thousands of games quickly.

## What is needed -> what it gives. Names are items, places (capitals) or facts.
const CHAIN := [
	[[], ["ROOM3", "card_thomas"]],
	[["ROOM3"], ["room3_key"]],                                        # loose floorboard
	[["room3_key"], ["MAIN"]],
	[["MAIN", "minute_hand"], ["cellar_key"]],                         # hall clock, time from the newspaper
	[["cellar_key"], ["CELLAR", "battery"]],
	[["CELLAR", "fuse_a", "fuse_b", "fuse_c"], ["power"]],
	[["MAIN", "crank"], ["melody"]],
	[["MAIN", "melody"], ["attic_key"]],                               # piano
	[["attic_key"], ["ATTIC", "room2_key"]],                           # Ruth's suitcase
	[["ATTIC", "power"], ["ages"]],                                    # slide projector
	[["room2_key"], ["ROOM2", "card_edith"]],
	[["MAIN", "power"], ["NURSERY", "back_key", "card_clara"]],        # dumbwaiter
	[["MAIN", "card_edith", "card_clara", "card_thomas"], ["office_key"]],
	[["office_key"], ["OFFICE", "room4_key"]],
	[["OFFICE", "ages"], ["front_key"]],                               # safe
	[["room4_key"], ["ROOM4", "shed_code"]],
	[["back_key"], ["YARD", "GARAGE"]],
	[["YARD", "shed_code"], ["bolt_cutters", "petrol"]],
	[["CELLAR", "valve_wheel"], ["PASSAGE", "crowbar"]],               # boiler
	[["YARD", "winch_handle"], ["cell_key"]],                          # well
	[["PASSAGE", "cell_key"], ["ines"]],
	[["MAIN", "cabinet_key"], ["sedative"]],
	[["MAIN", "sedative"], ["car_key"]],                               # his tea
	[["front_key", "bolt_cutters", "crowbar"], ["END_FRONT"]],
	[["GARAGE", "power", "battery", "petrol", "car_key"], ["END_CAR"]],
]
## Loose items and the places they may be hidden in.
const LOOSE := {
	"minute_hand": ["MAIN"], "crank": ["MAIN", "CELLAR"],
	"fuse_a": ["MAIN"], "fuse_b": ["MAIN", "CELLAR"], "fuse_c": ["CELLAR", "ATTIC"],
	"cabinet_key": ["MAIN", "CELLAR", "ATTIC", "ROOM2", "ROOM4"],
	"winch_handle": ["CELLAR", "ATTIC", "ROOM2"], "valve_wheel": ["YARD", "NURSERY", "ATTIC"],
}
const BULKY := ["winch_handle", "valve_wheel", "battery", "petrol", "bolt_cutters", "crowbar"]
const NOTES := ["C", "D", "E", "F", "G", "A", "B"]
## Circuits on the fuse board and the load each one draws. The main fuse takes MAIN_LOAD.
const CIRCUITS := [["Kitchen range", 25], ["Dumbwaiter", 10], ["Porch sign", 15], ["Garage door", 20], ["Upstairs heating", 30], ["Attic sockets", 5]]
const NEEDED := [1, 3, 5]
const MAIN_LOAD := 35

static func generate(rng_seed: int, spots: Array, containers: Array) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var melody: Array[int] = []
	while melody.size() < 5:
		var n := rng.randi_range(0, 6)
		if melody.is_empty() or melody.back() != n:
			melody.append(n)
	var shed: Array[int] = []
	for i in 4:
		shed.append(rng.randi_range(0, 9))
	var codes := {
		"clock": [rng.randi_range(1, 11), rng.randi_range(1, 11) * 5],
		"ages": [rng.randi_range(31, 39), rng.randi_range(10, 14), rng.randi_range(6, 9)],
		"shed": shed, "melody": melody,
		"valves": _valve_target(rng),
	}
	var free := {}          # region -> places still empty
	for s: Dictionary in spots:
		_push(free, ("*" if s.bulky else "") + s.region, "spot:" + s.id)
	for c: Dictionary in containers:
		_push(free, c.region, "in:" + c.id)
		_push(free, c.region, "in:" + c.id)      # furniture is twice as likely as a bare spot
	var where := {}
	for item: String in LOOSE:
		var options := []
		for region: String in LOOSE[item]:
			options.append_array(free.get(("*" if item in BULKY else "") + region, []))
		var pick: String = options[rng.randi_range(0, options.size() - 1)]
		where[item] = pick
		for region: String in free:
			free[region] = free[region].filter(func(p: String) -> bool: return p != pick)
	return {"codes": codes, "where": where}

static func _push(d: Dictionary, k: String, v: String) -> void:
	if not d.has(k):
		d[k] = []
	d[k].append(v)

static func _valve_target(rng: RandomNumberGenerator) -> Array:
	var turns := [0, 0, 0]
	while turns.count(0) > 1 or gauges(turns) == [0, 0, 0]:
		turns = [rng.randi_range(0, 3), rng.randi_range(0, 3), rng.randi_range(0, 3)]
	return gauges(turns)

## Each wheel moves its own gauge and the next one. Gauges wrap after five marks.
static func gauges(turns: Array) -> Array:
	return [(turns[0] + turns[2]) % 5, (turns[1] + turns[0]) % 5, (turns[2] + turns[1]) % 5]

## Everything reachable from the start with this item placement.
static func reachable(where: Dictionary, region_of: Dictionary) -> Dictionary:
	var have := {}
	var grew := true
	while grew:
		grew = false
		for rule: Array in CHAIN:
			if rule[0].all(func(n: String) -> bool: return have.has(n)):
				for g: String in rule[1]:
					if not have.has(g):
						have[g] = true
						grew = true
		for item: String in where:
			if not have.has(item) and have.has(region_of[where[item]]):
				have[item] = true
				grew = true
	return have

static func fuse_load(on: Array) -> int:
	var total := 0
	for i in CIRCUITS.size():
		if on[i]:
			total += CIRCUITS[i][1]
	return total
