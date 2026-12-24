shader_type canvas_item;
render_mode blend_add;
// O reflexo no vidro da tela apagada: só soma luz. O vidro é um pouco bojudo e está empoeirado.
uniform float quanto : hint_range(0.0, 1.0) = 0.0;
uniform float t = 0.0;

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	vec2 u = (q * (1.0 + 0.055 * dot(q, q))) * 0.5 + 0.5;
	u.y += 0.0012 * sin(t * 1.3);                                   // a respiração de quem olha
	float l = u.x < 0.0 || u.x > 1.0 || u.y < 0.0 || u.y > 1.0 ? 0.0 : texture(TEXTURE, u).r;
	float borda = smoothstep(1.0, 0.86, abs(q.x)) * smoothstep(1.0, 0.80, abs(q.y));
	float po = 0.90 + 0.20 * h21(floor(UV * vec2(640.0, 360.0)));
	COLOR = vec4(vec3(0.93, 0.98, 1.05) * l * borda * po * quanto, 1.0);
}
