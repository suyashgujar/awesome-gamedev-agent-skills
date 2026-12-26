extends Node
## Autoload "Sfx": sounds in the world, sounds in the player's head, and the ambience and music beds.

const DIR := "res://assets/audio/"
var silent := false                     # sped-up tests: every sound is made and freed, but never reaches the mixer
var _cache := {}
var _beds := {}                         # slot -> AudioStreamPlayer

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for bus: String in ["World", "Music"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
		AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	var room := AudioEffectReverb.new()
	room.room_size = 0.45
	room.wet = 0.12
	room.damping = 0.7
	AudioServer.add_bus_effect(AudioServer.get_bus_index("World"), room)

## A name such as "step_wood" picks one of step_wood1 to step_wood4.
func stream(n: String, looped := false) -> AudioStream:
	if silent:
		return null
	var pick := n
	if not ResourceLoader.exists(DIR + n + ".ogg"):
		pick = n + str(randi_range(1, 3 if n == "thunder" else 4))
	var key := pick + str(looped)
	if not _cache.has(key):
		var s: AudioStreamOggVorbis = load(DIR + pick + ".ogg").duplicate()
		s.loop = looped
		_cache[key] = s
	return _cache[key]

## One sound at a place. Louder sounds carry further.
func at(n: String, pos: Vector3, db := 0.0, pitch := 1.0, reach := 22.0) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = stream(n)
	p.volume_db = db
	p.pitch_scale = pitch * randf_range(0.96, 1.04) if pitch == 1.0 else pitch
	p.max_distance = reach
	p.unit_size = 4.0
	p.attenuation_filter_cutoff_hz = 6000
	p.bus = "World"
	add_child(p)
	p.global_position = pos
	_free_after(p)
	p.play()
	return p

## A looping sound attached to a node.
func attach(n: String, to: Node3D, db := 0.0, reach := 14.0, autoplay := true) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = stream(n, true)
	p.volume_db = db
	p.max_distance = reach
	p.unit_size = 3.0
	p.attenuation_filter_cutoff_hz = 4500
	p.bus = "World"
	p.autoplay = autoplay
	to.add_child(p)
	return p

func ui(n: String, db := 0.0, pitch := 1.0) -> void:
	var p := AudioStreamPlayer.new()
	p.stream = stream(n)
	p.volume_db = db
	p.pitch_scale = pitch
	add_child(p)
	_free_after(p)
	p.play()

## Cross-fade a looping bed in one of the slots: "air", "weather", "music", "body".
func bed(slot: String, n: String, db := 0.0, fade := 2.0) -> void:
	var old: AudioStreamPlayer = _beds.get(slot)
	if old and old.get_meta("n") == n:
		create_tween().tween_property(old, "volume_db", db, fade)
		return
	if old:
		_beds.erase(slot)
		var t := create_tween()
		t.tween_property(old, "volume_db", -60.0, fade)
		t.tween_callback(old.queue_free)
	if n == "":
		return
	var p := AudioStreamPlayer.new()
	p.stream = stream(n, n != "ending")
	p.set_meta("n", n)
	p.bus = "Music" if slot == "music" else "Master"
	p.volume_db = -50.0
	add_child(p)
	p.play()
	create_tween().tween_property(p, "volume_db", db, fade)
	_beds[slot] = p

func hush(fade := 1.0) -> void:
	for slot: String in _beds.keys():
		bed(slot, "", 0.0, fade)

func _free_after(p: Node) -> void:
	if silent:
		get_tree().create_timer(1.0).timeout.connect(p.queue_free)
	else:
		p.finished.connect(p.queue_free)
