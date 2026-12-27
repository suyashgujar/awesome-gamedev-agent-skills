shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Old window glass at night: grubby at the edges, slightly wavy, with rain creeping down the outside.
uniform sampler2D grunge_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
varying vec3 at;

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 45758.5453); }

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

// height of the water: beads that sit still, and drops that slide and leave a trail
vec2 drops(vec2 p) {
	vec2 g = p * vec2(26.0, 26.0);
	vec2 c = floor(g);
	vec2 f = fract(g) - 0.5 - (vec2(hash(c), hash(c + 7.0)) - 0.5) * 0.6;
	float r = 0.10 + 0.20 * hash(c + 3.0);
	float bead = smoothstep(r, r * 0.2, length(f)) * step(0.45, hash(c + 11.0));
	vec2 s = vec2(p.x * 13.0, p.y * 2.2);
	float lane = floor(s.x);
	float t = TIME * (0.10 + 0.22 * hash(vec2(lane, 2.0))) + hash(vec2(lane, 5.0)) * 9.0;
	float y = fract(s.y + t);
	float x = fract(s.x) - 0.5 + sin(p.y * 31.0 + lane) * 0.16;
	float on = step(0.52, hash(vec2(lane, floor(s.y + t))));
	float drop = smoothstep(0.20, 0.05, length(vec2(x, (y - 0.12) * 5.0))) * on;
	float trail = smoothstep(0.09, 0.02, abs(x)) * smoothstep(0.75, 0.12, y) * step(0.12, y) * on * 0.35;
	return vec2(max(bead, drop), trail);
}

void fragment() {
	vec2 p = abs(NORMAL.x) > 2.0 ? at.zy : vec2(at.x + at.z, at.y);
	float e = 0.0025;
	vec2 a = drops(p);
	vec2 dx = drops(p + vec2(e, 0.0));
	vec2 dy = drops(p + vec2(0.0, e));
	vec4 g = texture(grunge_tex, p * 0.6);
	vec2 n = vec2(a.x + a.y - dx.x - dx.y, a.x + a.y - dy.x - dy.y);
	n += (texture(grunge_tex, p * 0.23).rg - 0.5) * 0.06;
	vec3 behind = textureLod(screen_tex, SCREEN_UV + n * 0.035, 0.8 + g.r).rgb;
	float dirt = smoothstep(0.45, 0.85, g.r) * 0.16 + 0.05;
	ALBEDO = vec3(0.10, 0.10, 0.09) * dirt;
	EMISSION = behind * (0.72 - dirt * 0.8);
	NORMAL = normalize(NORMAL + (TANGENT * n.x + BINORMAL * n.y) * 0.9);
	ROUGHNESS = 0.05 + dirt * 0.9;
	METALLIC = 0.0;
	SPECULAR = 0.6;
}
