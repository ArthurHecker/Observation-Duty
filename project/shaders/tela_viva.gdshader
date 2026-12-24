shader_type canvas_item;
// A câmera aberta, pequena, no monitor da mesa: tubo abaulado, cantos redondos, um pouco azulada.
uniform float liga : hint_range(0.0, 1.0) = 1.0;
uniform float chiado : hint_range(0.0, 1.0) = 0.0;
uniform float t = 0.0;

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

void fragment() {
	vec2 c = UV * 2.0 - 1.0;
	vec2 uv = c * (1.0 + 0.045 * dot(c, c)) / 1.045 * 0.5 + 0.5;
	float s = mix(texture(TEXTURE, uv).r, 0.12 + 0.4 * h21(floor(uv * vec2(160.0, 100.0)) + mod(floor(t * 14.0), 1021.0) * vec2(17.3, 7.9)), chiado);
	s *= 1.0 - 0.10 * step(0.5, fract(uv.y * 90.0));
	s *= 1.0 - 0.35 * dot(c, c) * 0.5;
	vec2 q = abs(c) - vec2(0.90, 0.88);
	float borda = 1.0 - smoothstep(0.02, 0.10, length(max(q, 0.0)));
	COLOR = vec4(vec3(0.86, 0.95, 1.0) * s * 1.05 + 0.012, borda * liga);
}
