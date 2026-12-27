shader_type spatial;
// Every solid thing in the game. A scanned material, broken up so that no two objects look alike:
// vertex red = baked contact shadow, vertex green = edges that get knocked, blue = how pale skin is, UV in metres.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable;   // r blotches, g fine speckle, b scratches, a streaks
uniform vec2 metres = vec2(1.0);
uniform vec3 tint = vec3(1.0);
uniform float turn = 0.0;         // 1 for scans whose grain runs up the picture
uniform float sat = 1.0;
uniform float mono = 0.0;          // 1: keep only the light and dark of the scan and colour it with the tint
uniform float mean = 0.5;
uniform float normal_strength = 1.0;
uniform float rough_mul = 1.0;
uniform float rough_add = 0.0;
uniform float metal = 0.0;
uniform float specular = 0.5;
uniform vec3 wear_color = vec3(0.4, 0.3, 0.2);
uniform float wear = 0.0;          // how far the edges are worn through
uniform float wear_rough = 0.6;
uniform float wear_metal = 0.0;
uniform vec3 dirt_color = vec3(0.055, 0.045, 0.035);
uniform float dirt = 0.5;          // grime in corners and blotches
uniform float dust = 0.0;          // pale dust on upward faces
uniform float variation = 0.12;    // brightness between objects
uniform float stains = 0.0;        // large marks on walls and floors
uniform float bump = 0.0;          // dents from the grunge map
uniform float fuzz = 0.0;          // light catching the pile of cloth
uniform float micro = 0.0;         // fingerprints and smears in the shine
varying vec3 up_v;
varying vec3 world_v;
varying flat float seed_v;

float hash(vec3 p) { return fract(sin(dot(floor(p * 7.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453); }

void vertex() {
	seed_v = hash(NODE_POSITION_WORLD + 0.013);
	up_v = MODEL_NORMAL_MATRIX * NORMAL;
	world_v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = (turn > 0.5 ? vec2(UV.y, -UV.x) : UV) / metres;
	vec3 base = texture(albedo_tex, uv).rgb;
	vec3 orm = texture(orm_tex, uv).rgb;
	base = mix(base, vec3(dot(base, vec3(0.3, 0.59, 0.11)) / mean * 0.5), mono) * tint * mix(1.0, 2.0, mono);
	base = mix(vec3(dot(base, vec3(0.3, 0.59, 0.11))), base, sat);
	vec4 g1 = texture(grunge_tex, UV * 0.43 + seed_v);
	vec4 g2 = texture(grunge_tex, UV * 2.7 + seed_v * 3.0);
	vec4 g3 = texture(grunge_tex, UV * 0.11 + 0.37);
	float ao = COLOR.r;
	float rough = clamp(orm.g * rough_mul + rough_add, 0.03, 1.0);
	float met = mix(metal, orm.b, step(1.5, metal)) ;
	base *= 1.0 + (seed_v - 0.5) * 2.0 * variation + (g1.r - 0.5) * 0.28 + (g2.g - 0.5) * 0.10;
	// grime gathers where little light reaches
	float d = clamp((1.0 - ao) * 1.35 + (g1.r - 0.55) * 0.7 + (g2.r - 0.5) * 0.45, 0.0, 1.0) * dirt;
	base = mix(base, min(dirt_color, base * 0.6), d * 0.72);          // never paler than what it lies on
	rough = mix(rough, max(rough, 0.80), d * 0.55);
	met *= 1.0 - d * 0.6;
	if (stains > 0.0) {
		float s = smoothstep(0.56, 0.78, g3.r + (g1.a - 0.5) * 0.35) * stains;
		float ring = smoothstep(0.50, 0.57, g3.r) * (1.0 - smoothstep(0.57, 0.66, g3.r)) * stains;
		base = mix(base, base * vec3(0.58, 0.50, 0.38), clamp(s * 0.6 + ring * 0.45, 0.0, 1.0));
		rough = mix(rough, rough * 0.86, s);
	}
	// knocked edges
	float w = smoothstep(0.62, 0.86, COLOR.g * (0.22 + g2.r * 0.55 + g1.r * 0.3) + (g2.g - 0.5) * 0.25) * wear * step(0.05, COLOR.g);
	float chip = smoothstep(0.80, 0.98, g2.b * 0.55 + g1.b * 0.45) * wear * 0.45;
	w = clamp(max(w, chip), 0.0, 1.0);
	base = mix(base, wear_color * (0.75 + g2.g * 0.5), w);
	rough = mix(rough, wear_rough, w);
	met = mix(met, wear_metal, w);
	// dust settles on top
	float u = smoothstep(0.55, 0.95, normalize(up_v).y) * dust * 0.5 * (0.55 + 0.6 * g1.r) * (1.0 - w);
	base = mix(base, vec3(0.34, 0.31, 0.27), u * 0.55);
	rough = mix(rough, 0.95, u);
	rough = clamp(rough + ((g2.r - 0.5) * 0.35 + (g1.r - 0.5) * 0.25 + (g2.b - 0.3) * 0.5) * micro, 0.03, 1.0);
	base *= mix(vec3(1.0, 0.44, 0.40), vec3(1.0), COLOR.b);   // blood under the skin; 1 on everything else
	ALBEDO = clamp(base, 0.0, 0.95);
	ROUGHNESS = rough;
	METALLIC = clamp(met, 0.0, 1.0);
	SPECULAR = specular;
	AO = mix(1.0, orm.r, 0.7) * mix(1.0, ao, 0.85);
	AO_LIGHT_AFFECT = 0.35;
	vec3 n = texture(normal_tex, uv).rgb;
	if (bump > 0.0) {
		float e = 0.004;
		vec2 q = UV * 1.3 + seed_v;
		n.xy += (vec2(texture(grunge_tex, q).r - texture(grunge_tex, q + vec2(e, 0.0)).r, texture(grunge_tex, q).r - texture(grunge_tex, q + vec2(0.0, e)).r)) * bump;
	}
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = normal_strength;
	if (fuzz > 0.0) { RIM = fuzz * 0.35; RIM_TINT = 0.7; }
}
