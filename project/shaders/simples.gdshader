shader_type canvas_item;
// O jeito mais simples de mostrar uma câmera, para o aparelho em que os outros saem pretos: uma placa por retângulo, conta curta, sem função,
// laço nem condição que a placa de vídeo possa recusar. Quem põe os retângulos no lugar é scripts/view/cam_simples.gd.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D img : filter_linear, repeat_disable;     // a placa do cômodo, ou o recorte de uma mudança: quatro luzes, uma em cada quarto
uniform sampler2D chao : filter_linear, repeat_disable;    // a placa por baixo do recorte
uniform vec4 lim = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz = vec4(1.0);                              // o peso de cada luz, já com a exposição da câmera
uniform vec4 lim2 = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz2 = vec4(1.0);
uniform vec4 ret = vec4(0.0, 0.0, 1.0, 1.0);               // o pedaço do cômodo que este retângulo cobre
uniform vec4 onde = vec4(0.0, 0.0, 1.0, 1.0);              // e o pedaço da tela
uniform vec4 tom = vec4(0.0987, 0.7568, 0.82, 0.0);        // piso, contraste, brilho, térmica (0 ou 1)
uniform vec4 jeito = vec4(1.0, 0.0, 0.0, 0.0);             // quanto aparece, só onde mudou (0 ou 1), chiado, canto redondo (0 ou 1)
uniform vec4 cor = vec4(1.0);
uniform float fura = 0.0;                                  // 1 = quem estava aqui saiu do lugar: o recorte fica sem ela
uniform float t = 0.0;
#include "res://shaders/termico.gdshaderinc"
varying vec4 tinta;                                        // a cor do nó (modulate)

void vertex() { tinta = COLOR; }

void fragment() {
	vec2 p = clamp(UV * 0.5, lim.xy, lim.zw);
	vec4 v = vec4(texture(img, p).r, texture(img, p + vec2(0.5, 0.0)).r, texture(img, p + vec2(0.0, 0.5)).r, texture(img, p + vec2(0.5, 0.5)).r);
	float l = dot(v * v, luz);
	vec2 g = clamp(mix(ret.xy, ret.zw, UV) * 0.5, lim2.xy, lim2.zw);
	vec4 w = vec4(texture(chao, g).r, texture(chao, g + vec2(0.5, 0.0)).r, texture(chao, g + vec2(0.0, 0.5)).r, texture(chao, g + vec2(0.5, 0.5)).r);
	float l2 = dot(w * w, luz2);
	float muda = clamp(abs(l - l2) / (l2 + 0.03) * 7.0 - 0.35, 0.0, 1.0);
	float r = l / (l + 1.85);
	float s = tom.x + tom.y * clamp(2.259 * sqrt(r) - 0.902 * r - 0.533 * r * r, 0.0, 1.0);
	s = mix(s, 0.22 + 0.46 * s, tom.w);
	vec2 q = mix(onde.xy, onde.zw, UV);
	float n = fract(sin(dot(floor(q * vec2(960.0, 540.0)) + mod(floor(t * 12.0), 89.0) * vec2(1.7, 3.1), vec2(12.9898, 78.233))) * 43758.5453);
	s = mix(s + (n - 0.5) * 0.054, 0.10 + 0.40 * n, jeito.z);
	s *= 1.0 - 0.018 * step(0.5, fract(q.y * 360.0));
	vec2 c = q * 2.0 - 1.0;
	c *= c;
	s *= 1.0 - 0.18 * smoothstep(0.45, 1.9, c.x + c.y);
	c *= c;
	c *= c;
	float m = jeito.x * mix(1.0, muda, jeito.y) * (1.0 - jeito.w * smoothstep(0.86, 1.0, c.x + c.y));
	vec2 d = vec2(0.0016, 0.0028) / max(ret.zw - ret.xy, vec2(0.0001));
	vec4 k = vec4(texture(img, clamp(p + d, lim.xy, lim.zw)).g, texture(img, clamp(p - d, lim.xy, lim.zw)).g, texture(img, clamp(p + vec2(d.x, -d.y), lim.xy, lim.zw)).g, texture(img, clamp(p - vec2(d.x, -d.y), lim.xy, lim.zw)).g);
	k.x = max(max(max(k.x, k.y), max(k.z, k.w)), texture(img, p).g);      // uns pontos além da silhueta, ou o contorno dela sobrava no lugar antigo
	m *= tinta.a * (1.0 - fura * smoothstep(0.0, 0.5, k.x));
	COLOR = vec4(cor.rgb * tinta.rgb * mix(vec3(s), ferro(s), tom.w) * tom.z * m, m * cor.a);
}
