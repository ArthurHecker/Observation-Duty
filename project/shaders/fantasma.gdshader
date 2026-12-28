shader_type canvas_item;
// Quem não está vivo: a figura recortada (assets/ela) respirando no ar. O pano ondula, a borda se desfaz para cima, e um resto de luz vaza dela.
render_mode unshaded, blend_premul_alpha;
uniform sampler2D mascara : filter_linear, repeat_disable, hint_default_white;   // onde dá para vê-la: o vidro da janela, o que nenhum móvel tampa
uniform vec4 onde = vec4(0.0, 0.0, 1.0, 1.0);    // o retângulo da figura dentro da máscara
uniform float dist = 0.0;                        // nas câmeras: a que distância ela está (m). A máscara passa a ser a profundidade do cômodo, e os móveis da frente a escondem
uniform float zmax = 1.0;
uniform sampler2D anda : filter_linear, repeat_disable;       // nas câmeras: quem anda pelo cômodo, e se passa entre ela e a lente
uniform float anda_perto = 0.0;
uniform float espelho = 0.0;
uniform float t = 0.0;
uniform float semente = 0.0;
uniform float forca = 1.0;                       // 0 = não está
uniform float corpo = 0.95;                      // quanto ela tampa o que há atrás: 0 = só luz
uniform float luz = 1.0;
uniform float ondula = 1.0;
uniform float desfaz = 0.30;                     // 0 = inteira; 1 = só fumaça
uniform float halo = 0.18;
uniform float grao = 0.0;
uniform vec4 tom = vec4(0.90, 0.96, 1.0, 1.0);   // a cor da luz dela; w = quanto de cor (0 = cinza)
uniform vec4 pesc = vec4(0.5, 0.17, 0.16, 0.0);  // o pescoço na figura: x, y, comprimento até o meio da cabeça; e quanto ele entortou (radianos)
uniform float asp = 2.0;                         // altura ÷ largura da figura na tela

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

float ruido(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * vec2(2.4, 4.2) + vec2(semente, semente * 1.7);
	float n1 = ruido(p + vec2(0.0, t * 0.26));
	float n2 = ruido(p * 2.6 + vec2(t * 0.17, t * 0.42) + 7.0);
	float barra = smoothstep(0.12, 0.95, UV.y);                       // a cabeça quase não mexe; a barra do véu flutua
	vec2 d = vec2((n1 - 0.5) * 0.070 + (n2 - 0.5) * 0.024, (n2 - 0.5) * 0.020) * ondula * (0.10 + 0.90 * barra);
	vec2 u = vec2(mix(UV.x, 1.0 - UV.x, espelho), UV.y);
	if (abs(pesc.w) > 0.001) {                                        // percebeu você: a cabeça entorta em volta do pescoço
		vec2 c = (u - pesc.xy) * vec2(1.0 / asp, 1.0) / max(pesc.z, 0.01);
		float g = -pesc.w * smoothstep(-0.15, 0.85, dot(c, vec2(sin(pesc.w * 0.5), -cos(pesc.w * 0.5)))) * (1.0 - smoothstep(2.0, 3.0, length(c)));
		u = pesc.xy + vec2(c.x * cos(g) - c.y * sin(g), c.x * sin(g) + c.y * cos(g)) * pesc.z * vec2(asp, 1.0);
	}
	vec2 q = clamp(u + d, vec2(0.002), vec2(0.998));
	vec4 c = texture(TEXTURE, q);
	float some = smoothstep(desfaz - 0.32, desfaz + 0.30, c.a * 0.80 + (n2 - 0.35) * 0.55 * (0.35 + 0.65 * barra) + 0.12 * (1.0 - barra));
	float m = texture(mascara, mix(onde.xy, onde.zw, UV)).r;
	if (dist > 0.0) m = smoothstep(dist - 0.30, dist - 0.12, m * zmax);
	else if (dist < 0.0) m = 1.0;                                     // sentada no móvel: nada a esconde
	if (anda_perto > 0.0) m *= 1.0 - anda_perto * texture(anda, mix(onde.xy, onde.zw, UV)).a;
	float a = c.a * some * forca * m;
	vec2 e = vec2(0.045, 0.024);
	float v = 0.25 * (texture(TEXTURE, clamp(q + e, 0.002, 0.998)).a + texture(TEXTURE, clamp(q - e, 0.002, 0.998)).a + texture(TEXTURE, clamp(q + vec2(e.x, -e.y), 0.002, 0.998)).a + texture(TEXTURE, clamp(q + vec2(-e.x, e.y), 0.002, 0.998)).a);
	vec3 cor = c.rgb * luz * a + vec3(halo * v * (1.0 - c.a) * forca * m * (0.6 + 0.8 * n1) * luz);
	cor += (h21(floor(SCREEN_UV * vec2(960.0, 540.0)) + mod(floor(t * 14.0), 1021.0) * vec2(1.7, 3.1)) - 0.5) * grao * 2.0 * a;
	float cinza = dot(cor, vec3(0.30, 0.59, 0.11));
	COLOR = vec4(mix(vec3(cinza), cor * tom.rgb, tom.w), a * corpo);
}
