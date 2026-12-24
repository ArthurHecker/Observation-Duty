shader_type canvas_item;
// Uma telinha do posto: a câmera pequena, com o chiado e as linhas de um tubo velho. Soma com o vidro que está por baixo.
render_mode unshaded, blend_premul_alpha;

uniform float liga : hint_range(0.0, 1.0) = 1.0;
uniform float chiado : hint_range(0.0, 1.0) = 0.0;
uniform float t = 0.0;
uniform float brilho = 0.82;

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

void fragment() {
	vec2 c = UV * 2.0 - 1.0;
	vec2 uv = c * (1.0 + 0.05 * dot(c, c)) / 1.05 * 0.5 + 0.5;
	float q = mod(floor(t * 9.0), 1021.0);
	float n = h21(floor(uv * vec2(150.0, 84.0)) + q * vec2(17.3, 7.9));
	float s = texture(TEXTURE, uv).r;
	s = mix(s + (n - 0.5) * 0.10, 0.10 + 0.40 * n, chiado);
	s *= 1.0 - 0.12 * step(0.5, fract(uv.y * 54.0));
	float rolo = fract(uv.y * 0.8 - t * 0.11);
	s *= 1.0 + 0.10 * smoothstep(0.92, 1.0, rolo);                     // a faixa clara que sobe devagar
	s *= 1.0 - 0.20 * dot(c, c);
	vec2 a = abs(c);
	float m = (1.0 - smoothstep(0.82, 1.0, pow(a.x, 9.0) + pow(a.y, 9.0))) * liga;
	COLOR = vec4(vec3(0.95, 0.99, 1.0) * max(s, 0.0) * brilho * m, m * 0.55);
}
