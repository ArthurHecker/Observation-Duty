shader_type canvas_item;
// A guarita: o único lugar com cor. A lâmpada mistura duas imagens (acesa e só com a lua) e a cor some com ela chegando.
uniform sampler2D escuro : filter_linear, repeat_disable;
uniform float lampada : hint_range(0.0, 1.0) = 1.0;
uniform float rua : hint_range(0.0, 1.0) = 1.0;      // o poste falha um instante: é quando quem está lá fora chega mais perto
uniform float cor : hint_range(0.0, 1.0) = 1.0;
uniform float grao = 0.02;
uniform float t = 0.0;
uniform bool camada = false;                 // recorte com transparência
uniform float fora = 0.0;                    // 1 = quem ilumina é o poste da rua, e não a lâmpada daqui
uniform float beira = 0.0;                   // 1 = a imagem é mais estreita que a tela: os lados somem no escuro

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

void fragment() {
	vec4 a = texture(TEXTURE, UV);
	vec3 c = camada ? a.rgb * mix(0.16 + 0.84 * lampada, 1.0, fora) : mix(texture(escuro, UV).rgb, a.rgb, lampada);
	float l = dot(c, vec3(0.30, 0.59, 0.11));
	c = mix(vec3(l) * vec3(0.98, 1.0, 1.03), c, cor);
	vec2 q = SCREEN_UV * 2.0 - 1.0;
	float r = dot(q * vec2(0.8, 0.9), q);
	c *= mix(0.07, 1.0, rua);
	c *= 1.0 - 0.30 * smoothstep(0.4, 1.7, r);
	c *= mix(1.0, smoothstep(0.0, 0.05, min(UV.x, 1.0 - UV.x)), beira);
	c += (h21(floor(SCREEN_UV * vec2(960.0, 540.0)) + mod(floor(t * 14.0), 1021.0) * vec2(1.7, 3.1)) - 0.5) * grao * 2.0;
	COLOR = vec4(c, camada ? a.a * COLOR.a : 1.0);
}
