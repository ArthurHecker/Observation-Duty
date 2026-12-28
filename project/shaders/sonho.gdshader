shader_type canvas_item;
// O sonho: a mesma imagem das câmeras, mas de quem lembra. Sem linhas e sem grão de fita; o claro vaza, a beirada se perde e tudo ondula devagar.
render_mode unshaded;
uniform sampler2D quadro : filter_linear, repeat_disable;
uniform float t = 0.0;
varying vec4 tinta;

void vertex() { tinta = COLOR; }

void fragment() {
	vec2 uv = UV + 0.0030 * vec2(sin(UV.y * 8.0 + TIME * 0.8), cos(UV.x * 6.0 + TIME * 0.6));
	float longe = length((UV - 0.5) * vec2(1.45, 1.25));
	float r = 0.0012 + 0.016 * smoothstep(0.22, 0.80, longe);
	float s = 0.20 * texture(quadro, uv).r + 0.10 * (texture(quadro, uv + vec2(r, 0.0)).r + texture(quadro, uv - vec2(r, 0.0)).r + texture(quadro, uv + vec2(0.0, r * 1.7)).r + texture(quadro, uv - vec2(0.0, r * 1.7)).r
		+ texture(quadro, uv + vec2(r, r) * 0.7).r + texture(quadro, uv - vec2(r, r) * 0.7).r + texture(quadro, uv + vec2(r, -r) * 0.7).r + texture(quadro, uv + vec2(-r, r) * 0.7).r);
	float b = 0.25 * (texture(quadro, uv + vec2(0.030, 0.012)).r + texture(quadro, uv + vec2(-0.028, 0.018)).r + texture(quadro, uv + vec2(0.012, -0.040)).r + texture(quadro, uv + vec2(-0.014, -0.034)).r);
	s = clamp(s * 1.10 + 0.55 * max(b - 0.30, 0.0), 0.0, 1.0);
	s = smoothstep(0.02, 0.98, s);
	vec3 cor = mix(vec3(0.030, 0.026, 0.030), vec3(1.0, 0.955, 0.86), s);
	cor *= 1.0 - 0.94 * smoothstep(0.42, 0.90, longe);
	COLOR = vec4(cor * tinta.rgb, tinta.a);
}
