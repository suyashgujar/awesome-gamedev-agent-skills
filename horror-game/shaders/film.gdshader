shader_type canvas_item;
// The look over everything: lens softness at the edges, grain, vignette and a little worn tape.
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float strength : hint_range(0.0, 1.0) = 0.7;
uniform float brightness : hint_range(0.5, 1.8) = 1.0;
uniform float danger : hint_range(0.0, 1.0) = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 uv = SCREEN_UV;
	float line = floor(uv.y * 240.0);
	float wobble = (hash(vec2(line, floor(TIME * 12.0))) - 0.5) * 0.0006;
	float roll = smoothstep(0.985, 1.0, sin(uv.y * 3.0 - TIME * 0.35)) * 0.003;
	uv.x += (wobble + roll) * strength;
	vec2 c = uv - 0.5;
	float r2 = dot(c, c);
	vec2 split = c * r2 * (0.011 * strength + 0.02 * danger);
	vec3 col = vec3(texture(screen, uv + split).r, texture(screen, uv).g, texture(screen, uv - split).b);
	vec2 px = SCREEN_PIXEL_SIZE;
	vec3 soft = (texture(screen, uv + vec2(px.x, 0.0)).rgb + texture(screen, uv - vec2(px.x, 0.0)).rgb) * 0.5;
	col = mix(col, soft, smoothstep(0.03, 0.30, r2) * 0.5 * strength);     // the lens is only soft towards the corners
	col = pow(col, vec3(1.0 / brightness));
	float luma = dot(col, vec3(0.299, 0.587, 0.114));
	col = mix(col, vec3(luma), 0.12 * strength + 0.35 * danger);
	col = mix(col, col * vec3(1.03, 1.0, 0.94) + vec3(0.0, 0.004, 0.006), strength);
	float grain = hash(floor(SCREEN_UV / SCREEN_PIXEL_SIZE / 1.5) + fract(TIME * 7.0) * 91.0) - 0.5;
	col += grain * (0.018 + 0.014 * (1.0 - luma)) * strength;
	col *= 1.0 - 0.035 * strength * step(0.5, fract(SCREEN_UV.y * 270.0));
	col *= 1.0 - smoothstep(0.18, 0.62 - 0.14 * danger, r2) * (0.55 * strength + 0.4 * danger);
	COLOR = vec4(max(col, 0.0), 1.0);
}
