shader_type canvas_item;
// Quem percebeu você, no jeito simples de mostrar a câmera (cam_simples.gd): só a pessoa, no lugar aonde ela já chegou.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D img : filter_linear, repeat_disable;     // o recorte da aparição: quatro luzes, uma em cada quarto; no segundo canal, a silhueta
uniform vec4 lim = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz = vec4(1.0);
uniform vec4 ret = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 tom = vec4(0.0987, 0.7568, 0.82, 0.0);        // piso, contraste, brilho, térmica (0 ou 1)
uniform vec4 jeito = vec4(1.0, 0.0, 0.0, 0.0);
uniform vec4 cor = vec4(1.0);
uniform float t = 0.0;
uniform vec4 termo = vec4(0.0);                            // na térmica: z = frio (−1) ou quente (1)
varying vec4 tinta;

#include "res://shaders/chega.gdshaderinc"
#include "res://shaders/termico.gdshaderinc"

void vertex() { tinta = COLOR; }

void fragment() {
	vec2 o = de_onde(UV);
	vec2 k = (o - ret.xy) / max(ret.zw - ret.xy, vec2(0.0001));
	vec2 p = clamp(k * 0.5, lim.xy, lim.zw);
	float ali = step(0.0, k.x) * step(k.x, 1.0) * step(0.0, k.y) * step(k.y, 1.0);
	vec4 v = vec4(texture(img, p).r, texture(img, p + vec2(0.5, 0.0)).r, texture(img, p + vec2(0.0, 0.5)).r, texture(img, p + vec2(0.5, 0.5)).r);
	float l = dot(v * v, luz) * vai_b.w + olhos_acesos(o);
	float r = l / (l + 1.85);
	float s = tom.x + tom.y * clamp(2.259 * sqrt(r) - 0.902 * r - 0.533 * r * r, 0.0, 1.0);
	s = mix(s, 0.5 + 0.44 * termo.z, tom.w);
	float n = fract(sin(dot(floor(UV * vec2(960.0, 540.0)) + mod(floor(t * 12.0), 89.0) * vec2(1.7, 3.1), vec2(12.9898, 78.233))) * 43758.5453);
	s = mix(s + (n - 0.5) * 0.054, 0.10 + 0.40 * n, jeito.z);
	vec2 c = UV * 2.0 - 1.0;
	c *= c;
	s *= 1.0 - 0.18 * smoothstep(0.45, 1.9, c.x + c.y);
	float m = texture(img, p).g * ali * mix(beirada(o), 1.0, step(1.1, vai_s.x)) * vai_s.w * tinta.a;
	COLOR = vec4(cor.rgb * tinta.rgb * mix(vec3(s), ferro(s), tom.w) * tom.z * m, m * cor.a);
}
