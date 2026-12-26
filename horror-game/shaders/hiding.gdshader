shader_type canvas_item;
// What is in front of your eyes while you hide. style 0 doors, 1 bed, 2 tablecloth, 3 curtain
uniform int style = 0;
uniform float aspect = 1.78;
float hash(float n) { return fract(sin(n * 91.7) * 4375.5); }
void fragment() {
	vec2 p = UV;
	float a = 1.0;
	vec3 col = vec3(0.012, 0.009, 0.007);
	if (style == 0) {
		float slit = smoothstep(0.10, 0.075, abs(p.x - 0.5 + 0.004 * sin(p.y * 9.0)));
		float slats = smoothstep(0.30, 0.42, abs(fract(p.y * 7.0) - 0.5)) * step(0.16, abs(p.x - 0.5)) * step(abs(p.x - 0.5), 0.36);
		a = 1.0 - max(slit, slats * 0.75);
		col += 0.012 * hash(floor(p.x * 60.0));
	} else if (style == 1) {
		a = max(smoothstep(0.36, 0.28, p.y + 0.01 * sin(p.x * 14.0)), smoothstep(0.86, 0.97, p.y));
	} else if (style == 2) {
		float edge = 0.40 + 0.035 * sin(p.x * 21.0) + 0.02 * sin(p.x * 47.0);
		a = smoothstep(edge + 0.02, edge - 0.02, p.y) * 0.98;
		col = vec3(0.05, 0.045, 0.036) * (0.6 + 0.4 * sin(p.x * 60.0));
	} else {
		float fold = 0.5 + 0.5 * sin(p.x * 42.0 + 2.0 * sin(p.x * 9.0));
		a = 0.72 + 0.22 * fold;
		a *= 1.0 - smoothstep(0.045, 0.02, abs(p.x - 0.55));
		col = vec3(0.055, 0.052, 0.042) * (0.4 + fold);
	}
	COLOR = vec4(col, a);
}
