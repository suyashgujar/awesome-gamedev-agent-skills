extends Node
## Autoload "Settings": player options, saved in user://settings.cfg, and the key bindings.

signal changed
const PATH := "user://settings.cfg"
const DEFAULTS := {"sensitivity": 0.5, "invert_y": false, "fov": 75.0, "master": 0.8, "music": 0.7, "quality": 1, "film": 0.7,
	"brightness": 1.0, "fullscreen": true, "vsync": true, "head_bob": true, "big_subtitles": false, "tips": true}
const KEYS := {
	"forward": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT],
	"run": [KEY_SHIFT], "crouch": [KEY_CTRL, KEY_C], "use": [KEY_E], "torch": [KEY_F], "drop": [KEY_Q],
	"journal": [KEY_TAB, KEY_J], "pause": [KEY_ESCAPE], "choice_1": [KEY_1], "choice_2": [KEY_2],
}
var values := DEFAULTS.duplicate()

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for action: String in KEYS:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
			for key: Key in KEYS[action]:
				var e := InputEventKey.new()
				e.physical_keycode = key
				InputMap.action_add_event(action, e)
	_mouse("use", MOUSE_BUTTON_LEFT)
	InputMap.add_action("throw")
	_mouse("throw", MOUSE_BUTTON_RIGHT)
	var f := ConfigFile.new()
	if f.load(PATH) == OK:
		for k: String in DEFAULTS:
			var v: Variant = f.get_value("options", k, DEFAULTS[k])
			if typeof(v) == typeof(DEFAULTS[k]):
				values[k] = v
	apply.call_deferred()

func _mouse(action: String, button: MouseButton) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = button
	InputMap.action_add_event(action, e)

func at(k: String) -> Variant:
	return values[k]

func put(k: String, v: Variant) -> void:
	values[k] = v
	apply()
	var f := ConfigFile.new()
	for i: String in values:
		f.set_value("options", i, values[i])
	f.save(PATH)

func apply() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(values.master, 0.0001)))
	var m := AudioServer.get_bus_index("Music")
	if m >= 0:
		AudioServer.set_bus_volume_db(m, linear_to_db(maxf(values.music, 0.0001)))
	if DisplayServer.get_name() != "headless" and not OS.has_environment("GAME_TEST"):
		var mode := DisplayServer.WINDOW_MODE_FULLSCREEN if values.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode() != mode:
			DisplayServer.window_set_mode(mode)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if values.vsync else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 240 if not OS.has_environment("GAME_TEST") else 0   # Godot 4.8's sound mixer needs a frame to last a few milliseconds
	var q: int = values.quality
	get_viewport().scaling_3d_scale = [0.7, 1.0, 1.0][q]
	get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q]      # hair and railings sparkle without it
	get_viewport().mesh_lod_threshold = [5.0, 1.5, 1.0][q]      # how soon distant things get simpler, in pixels
	# sixty-four equal places for lamp shadows: with Godot's uneven ones a dozen lamps push each other out and redraw every frame
	get_viewport().positional_shadow_atlas_size = [4096, 8192, 8192][q]
	for i in 4:
		get_viewport().set_positional_shadow_atlas_quadrant_subdiv(i, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16)
	changed.emit()
