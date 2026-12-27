extends Usable
## Ines Calder, the guest before you.

var _body: Node3D
var _anim: AnimationPlayer

func setup() -> void:
	_body = Models.make("ines")
	add_child(_body)
	World.cast_everywhere(_body)
	_anim = _body.find_child("AnimationPlayer", true, false)
	_anim.speed_scale = 0.8
	hit = make_hit(Vector3(0.9, 1.4, 0.9), Vector3(0, 0.6, 0))

func restore() -> void:
	_play("sit_free" if Game.flag("ines_free") else "floor")

## She breathes only when someone is near: a moving figure makes every lamp around it redraw its shadows.
func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	_anim.active = cam != null and cam.global_position.y < -0.3 and cam.global_position.distance_to(global_position) < 5.0

func _play(n: String) -> void:
	var a := "look_up" if n == "sit_free" else n
	for k: String in _anim.get_animation_list():
		if k == a or k.begins_with(a):
			_anim.get_animation(k).loop_mode = Animation.LOOP_LINEAR
			_anim.play(k, 0.5)
			return

func prompt() -> String:
	return "Talk"

func use(p: Player) -> void:
	if Game.flag("ines_free"):
		await UI.talk(p, self, [["Ines", "Get a way out open. The second it is, I am right behind you."]])
		return
	_play("look_up")
	await UI.talk(p, self, [
		["Ines", "Don't. Don't call me that name. Please."],
		["Sam", "I'm Sam. I'm a guest. I was a guest."],
		["Ines", "Sam Harrow. He practised saying it. He's been so happy about you."],
		["Ines", "I heard him make the phone calls. He did a voice. He said he was a solicitor."],
		["Sam", "Can you walk?"],
		["Ines", "I can run. Listen, he stops humming when he hears something. And he always has his tea."],
		["Ines", "When there's a door open to the outside, any door, I'll hear you go. I'll be right behind you."],
	])
	Game.set_flag("ines_free")
	_play("sit_free")
	Game.toast.emit("Ines will follow when you leave")
