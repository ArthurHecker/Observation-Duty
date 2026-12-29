shader_type canvas_item;
// A câmera térmica no jeito simples de mostrar uma câmera (cam_simples.gd): a mesma conta de placa.gdshaderinc, um retângulo de cada vez.
// Fica à parte de simples.gdshader para a câmera de sempre continuar com a conta curta.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D img : filter_linear, repeat_disable;     // a placa do cômodo, ou o recorte de uma mudança: quatro luzes, uma em cada quarto; no segundo canal, a silhueta
uniform sampler2D chao : filter_linear, repeat_disable;    // a placa por baixo do recorte
uniform sampler2D mapa : filter_linear, repeat_disable;    // o calor do cômodo (tools/arte/termico.py): r = o que não sai do lugar, g = o que a lâmpada esquenta
uniform vec4 lim = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz = vec4(1.0);
uniform vec4 lim2 = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz2 = vec4(1.0);
uniform vec4 ret = vec4(0.0, 0.0, 1.0, 1.0);               // o pedaço do cômodo que este retângulo cobre
uniform vec4 onde = vec4(0.0, 0.0, 1.0, 1.0);              // e o pedaço da tela
uniform vec4 tom = vec4(0.0987, 0.7568, 0.82, 0.0);
uniform vec4 jeito = vec4(1.0, 0.0, 0.0, 0.0);             // quanto aparece, só onde mudou (0 ou 1), chiado, canto redondo (0 ou 1)
uniform vec4 cor = vec4(1.0);
uniform vec4 termo = vec4(0.0);                            // lâmpada acesa, quantos graus a régua desce, frio (−1) ou quente (1) quem está neste recorte, onde está a silhueta (0 = de quem reage, 0,5 = de todos, −1 = não tem: vale o que mudou)
uniform vec4 sente = vec4(0.35, 1.1, 1.0, 0.0);            // sem silhueta, a partir de quanto conta o que mudou; e a força da primeira luz
uniform vec4 quente0 = vec4(0.0); uniform vec4 quente1 = vec4(0.0); uniform vec4 quente2 = vec4(0.0); uniform vec4 quente3 = vec4(0.0);   // manchas de calor: centro, raios
uniform vec4 graus = vec4(0.0);
uniform float fura = 0.0;                                  // 1 = quem estava aqui saiu do lugar: o recorte fica sem ela
uniform float t = 0.0;
#include "res://shaders/termico.gdshaderinc"
varying vec4 tinta;

void vertex() { tinta = COLOR; }

void fragment() {
	vec2 q = mix(onde.xy, onde.zw, UV);
	vec2 u = ((floor(q * vec2(240.0, 135.0)) + 0.5) / vec2(240.0, 135.0) - onde.xy) / max(onde.zw - onde.xy, vec2(0.0001));      // o sensor tem 240 × 135 pontos
	vec2 p = clamp(u * 0.5, lim.xy, lim.zw);
	vec4 v = vec4(texture(img, p).r, texture(img, p + vec2(0.5, 0.0)).r, texture(img, p + vec2(0.0, 0.5)).r, texture(img, p + vec2(0.5, 0.5)).r);
	float l = dot(v * v, luz);
	vec2 a = mix(ret.xy, ret.zw, u);
	vec2 g = clamp(a * 0.5, lim2.xy, lim2.zw);
	vec4 w = vec4(texture(chao, g).r, texture(chao, g + vec2(0.5, 0.0)).r, texture(chao, g + vec2(0.0, 0.5)).r, texture(chao, g + vec2(0.5, 0.5)).r);
	float l2 = dot(w * w, luz2);
	float dif = abs(l - l2);
	float r = l / (l + 1.85);
	float s = tom.x + tom.y * clamp(2.259 * sqrt(r) - 0.902 * r - 0.533 * r * r, 0.0, 1.0);
	vec4 m = texture(mapa, clamp(a, 0.0, 1.0));
	float h = (4.0 + 36.0 * (m.r + m.g * termo.x) + 9.0 * (0.30 * sqrt(clamp(v.x * v.x * sente.z * 6.0, 0.0, 1.0)) + 0.70 * s - 0.36) - 8.0 + termo.y) / 28.0;
	float sil = texture(img, clamp(p + vec2(max(termo.w, 0.0), 0.0), vec2(0.0), vec2(1.0))).g;
	float gelo = abs(termo.z) * mix(smoothstep(0.15, 0.75, sil), smoothstep(sente.x, sente.y, dif / (l2 + 0.02)), step(termo.w, -0.5));
	h = mix(h, 0.5 + 0.44 * termo.z, gelo);
	vec2 d0 = (a - quente0.xy) / max(quente0.zw, vec2(0.001));
	vec2 d1 = (a - quente1.xy) / max(quente1.zw, vec2(0.001));
	vec2 d2 = (a - quente2.xy) / max(quente2.zw, vec2(0.001));
	vec2 d3 = (a - quente3.xy) / max(quente3.zw, vec2(0.001));
	h = mix(h, 0.5 + 0.5 * graus.x, abs(graus.x) * exp(-dot(d0, d0) * 1.6));
	h = mix(h, 0.5 + 0.5 * graus.y, abs(graus.y) * exp(-dot(d1, d1) * 1.6));
	h = mix(h, 0.5 + 0.5 * graus.z, abs(graus.z) * exp(-dot(d2, d2) * 1.6));
	h = mix(h, 0.5 + 0.5 * graus.w, abs(graus.w) * exp(-dot(d3, d3) * 1.6));
	float n = fract(sin(dot(floor(q * vec2(480.0, 270.0)) + mod(floor(t * 12.0), 89.0) * vec2(1.7, 3.1), vec2(12.9898, 78.233))) * 43758.5453);
	h = mix(clamp(h, 0.01, 0.985) + (n - 0.5) * 0.03, 0.10 + 0.40 * n, jeito.z);
	vec2 c = q * 2.0 - 1.0;
	c *= c;
	h *= 1.0 - 0.10 * smoothstep(0.45, 1.9, c.x + c.y);
	c *= c;
	c *= c;
	float o = jeito.x * mix(1.0, max(clamp(dif / (l2 + 0.03) * 7.0 - 0.35, 0.0, 1.0), gelo), jeito.y) * (1.0 - jeito.w * smoothstep(0.86, 1.0, c.x + c.y));
	vec2 d = vec2(0.0016, 0.0028) / max(ret.zw - ret.xy, vec2(0.0001));
	vec4 k = vec4(texture(img, clamp(p + d, lim.xy, lim.zw)).g, texture(img, clamp(p - d, lim.xy, lim.zw)).g, texture(img, clamp(p + vec2(d.x, -d.y), lim.xy, lim.zw)).g, texture(img, clamp(p - vec2(d.x, -d.y), lim.xy, lim.zw)).g);
	k.x = max(max(max(k.x, k.y), max(k.z, k.w)), texture(img, p).g);
	o *= tinta.a * (1.0 - fura * smoothstep(0.0, 0.5, k.x));
	COLOR = vec4(cor.rgb * tinta.rgb * ferro(h) * tom.z * o, o * cor.a);
}
