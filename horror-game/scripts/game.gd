extends Node
## Autoload "Game": the state of the current game, saving, and the noise everyone can hear.

signal flag_changed(id: String)
signal items_changed
signal noise_made(at: Vector3, radius: float, by_player: bool)
signal say(text: String)                 # a thought or hint along the bottom of the screen
signal toast(text: String)               # item found, journal updated

const SAVE := "user://save.json"
const VERSION := 1
const NIGHTS := 5
## Per difficulty: his speed, how far he hears and sees, how long he searches.
const LEVELS := [
	{"name": "Gentle", "speed": 0.86, "hear": 0.75, "see": 0.8, "search": 0.7, "nights": 7},
	{"name": "Standard", "speed": 1.0, "hear": 1.0, "see": 1.0, "search": 1.0, "nights": 5},
	{"name": "Cruel", "speed": 1.12, "hear": 1.25, "see": 1.2, "search": 1.4, "nights": 4},
]
var state := {}
var layout := {}
var save_path := SAVE                    # tests use their own file
var autosave := true

func _ready() -> void:
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://level/layout.json"))
	new_game(1, 1)

func containers() -> Array:
	return layout.act.filter(func(a: Dictionary) -> bool: return a.t in ["container", "drawer"])

func region_of() -> Dictionary:
	var r := {}
	for s: Dictionary in layout.spots:
		r["spot:" + s.id] = s.region
	for c: Dictionary in containers():
		r["in:" + c.id] = c.region
	return r

func new_game(rng_seed: int, difficulty: int) -> void:
	var g := Rules.generate(rng_seed, layout.spots, containers())
	state = {"version": VERSION, "seed": rng_seed, "difficulty": difficulty, "night": 0, "flags": {}, "codes": g.codes, "where": g.where,
		"notes": [], "hides": {}, "caught": 0, "time": 0.0}

func level() -> Dictionary:
	return LEVELS[int(state.difficulty)]

func nights() -> int:
	return level().nights

## Which stage of the house's decline applies, 1 to 5, whatever the difficulty.
func stage() -> int:
	return clampi(ceili(float(state.night) * NIGHTS / nights()), 1, NIGHTS)

# ---- facts
func flag(id: String, fallback: Variant = false) -> Variant:
	return state.flags.get(id, fallback)

func set_flag(id: String, value: Variant = true) -> void:
	if state.flags.has(id) and state.flags[id] == value:
		return
	state.flags[id] = value
	flag_changed.emit(id)
	save()

# ---- items: "pocket", "hand", "used", "spot:x", "in:x", "at:x,y,z", or missing (still where the level puts it)
func where(item: String) -> String:
	return state.where.get(item, "")

func has(item: String) -> bool:
	return where(item) in ["pocket", "hand"]

func in_hand() -> String:
	for i: String in state.where:
		if state.where[i] == "hand":
			return i
	return ""

func pockets() -> Array:
	return state.where.keys().filter(func(i: String) -> bool: return state.where[i] == "pocket")

func put(item: String, place: String) -> void:
	state.where[item] = place
	items_changed.emit()
	save()

func use_up(item: String) -> void:
	put(item, "used")

# ---- notes
func read_note(id: String) -> void:
	if id not in state.notes:
		state.notes.append(id)
	set_flag("read_" + id)

func leads() -> Array:
	return Data.LEADS.filter(func(l: Array) -> bool: return (l[0] == "" or flag(l[0])) and not flag(l[1])).map(func(l: Array) -> String: return l[2])

# ---- noise
func noise(at: Vector3, radius: float, by_player := true) -> void:
	noise_made.emit(at, radius * (level().hear if by_player else 1.0), by_player)

# ---- saving
func save() -> void:
	if not autosave or int(state.night) < 1:
		return
	var f := FileAccess.open(save_path + ".tmp", FileAccess.WRITE)
	if f == null:
		push_warning("Could not save: %s" % error_string(FileAccess.get_open_error()))
		return
	f.store_string(JSON.stringify(state))
	f.close()
	DirAccess.rename_absolute(save_path + ".tmp", save_path)

func read_save() -> Dictionary:
	if not FileAccess.file_exists(save_path):
		return {}
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(save_path)) != OK:
		return {}
	var d: Variant = j.data
	if d is Dictionary and int(d.get("version", 0)) == VERSION and d.has("codes") and d.has("where") and d.has("flags"):
		return d
	return {}

func load_game() -> bool:
	var d := read_save()
	if d.is_empty():
		return false
	state = d
	if in_hand() != "":              # a carried tool is waiting by the bed
		state.where[in_hand()] = "at:2.2,3.25,10.9"
	return true

func delete_save() -> void:
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(save_path)
