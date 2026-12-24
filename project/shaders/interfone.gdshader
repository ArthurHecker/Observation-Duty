shader_type canvas_item;
// Interfone de 1998: olho de peixe, preto e branco, sinal ruim. O rosto se mexe um pouco: respira, treme, erra um quadro.
uniform float t = 0.0;
uniform float perto = 0.0;                       // depois do crachá, o rosto chega mais perto, devagar
float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
void fragment() {
	vec2 c = UV * 2.0 - 1.0;
	float r = dot(c, c);
	float q = mod(floor(t * 12.0), 1021.0);
	vec2 u = c * (0.90 + 0.12 * r) * (1.0 - 0.012 * sin(t * 1.1) - 0.10 * perto) * 0.5 + 0.5;
	u.y += 0.004 * sin(t * 1.1 + u.x * 3.0);
	float l = floor(UV.y * 40.0);
	u.x += step(0.985, h21(vec2(l, q))) * (h21(vec2(q, l)) - 0.5) * 0.09;
	vec3 a = texture(TEXTURE, clamp(u, 0.0, 1.0)).rgb;
	float s = dot(a, vec3(0.33));
	s = mix(s, texture(TEXTURE, clamp(u + vec2(0.02, 0.0), 0.0, 1.0)).r, 0.18);
	s = 0.05 + 0.90 * pow(clamp(s, 0.0, 1.0), 0.95);
	s *= 1.0 - 0.75 * smoothstep(0.75, 1.55, r);
	s *= 1.0 - 0.06 * step(1.0, mod(floor(UV.y * 380.0), 2.0));
	s += (h21(floor(UV * 380.0) + vec2(q * 1.7, q * 3.1)) - 0.5) * 0.10;
	COLOR = vec4(vec3(clamp(s, 0.0, 1.0)), 1.0);
}
