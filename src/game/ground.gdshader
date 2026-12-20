// Yard surfaces (asphalt, concrete): world-space value noise gives broad
// weathering blotches, fine aggregate grain and a little roughness variation,
// so the ground reads as a worn surface rather than flat paint.
shader_type spatial;

uniform vec4 albedo : source_color = vec4(0.17, 0.16, 0.16, 1.0);
uniform float blotch = 0.10;     // large-scale light/dark patches
uniform float grain = 0.08;      // fine speckle of aggregate
uniform float grain_scale = 13.0;
uniform float roughness = 0.9;
uniform float metallic = 0.0;
uniform float seed = 0.0;

varying vec3 wpos;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21) + seed);
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int k = 0; k < 4; k++) {
		v += a * vnoise(p);
		p = p * 2.03 + vec2(17.1, 9.7);
		a *= 0.5;
	}
	return v;
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = wpos.xz;
	float big = fbm(p * 0.18) - 0.5;
	float fine = vnoise(p * grain_scale) - 0.5;
	float mid = vnoise(p * 2.3) - 0.5;
	vec3 c = albedo.rgb * (1.0 + big * blotch * 2.0 + mid * blotch * 0.6 + fine * grain * 2.0);
	ALBEDO = clamp(c, vec3(0.0), vec3(1.0));
	ROUGHNESS = clamp(roughness + big * 0.25, 0.05, 1.0);
	METALLIC = metallic;
}
