shader_type canvas_item;
// A vista de quem acabou de bater a cabeça: a imagem entra em foco aos poucos, e a lâmpada falha.
render_mode unshaded;
uniform float raio = 0.0;                    // desfoque, em fração da largura
uniform float luz = 1.0;
uniform float cor = 1.0;
uniform vec2 aspecto = vec2(1.0, 1.0);       // para o desfoque sair redondo
uniform float grao = 0.012;
uniform float t = 0.0;

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (raio > 0.0002) {
		vec2 k = aspecto * raio;
		vec4 s = c;
		s += texture(TEXTURE, UV + k * vec2(1.0, 0.0)) + texture(TEXTURE, UV - k * vec2(1.0, 0.0));
		s += texture(TEXTURE, UV + k * vec2(0.5, 0.87)) + texture(TEXTURE, UV - k * vec2(0.5, 0.87));
		s += texture(TEXTURE, UV + k * vec2(-0.5, 0.87)) + texture(TEXTURE, UV - k * vec2(-0.5, 0.87));
		s += texture(TEXTURE, UV + k * vec2(0.43, 0.25)) + texture(TEXTURE, UV - k * vec2(0.43, 0.25));
		s += texture(TEXTURE, UV + k * vec2(0.0, 0.5)) + texture(TEXTURE, UV - k * vec2(0.0, 0.5));
		s += texture(TEXTURE, UV + k * vec2(-0.43, 0.25)) + texture(TEXTURE, UV - k * vec2(-0.43, 0.25));
		c = s / 13.0;
	}
	float l = dot(c.rgb, vec3(0.30, 0.59, 0.11));
	vec3 o = mix(vec3(l), c.rgb, cor) * luz;
	o += (h21(floor(SCREEN_UV * vec2(960.0, 540.0)) + mod(floor(t * 14.0), 1021.0) * vec2(1.7, 3.1)) - 0.5) * grao * 2.0;
	COLOR = vec4(o, c.a * COLOR.a);
}
