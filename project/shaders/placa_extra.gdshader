shader_type canvas_item;
// O que passa das cinco mudanças que a conta da câmera junta de uma vez: cada uma no seu retângulo, por cima, só onde difere da placa.
render_mode unshaded, blend_mix;

uniform sampler2D img : filter_linear, repeat_disable;     // o recorte da mudança: quatro luzes, uma em cada quarto
uniform sampler2D chao : filter_linear, repeat_disable;    // a placa do cômodo
uniform vec4 lim = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz = vec4(1.0);                              // o peso de cada luz vezes a escala dela
uniform vec4 lim2 = vec4(0.0, 0.0, 0.5, 0.5);
uniform vec4 luz2 = vec4(1.0);
uniform vec4 ret = vec4(0.0, 0.0, 1.0, 1.0);               // o pedaço do cômodo que este retângulo cobre
uniform float quanto = 1.0;
uniform sampler2D gente : filter_linear, repeat_disable;   // quem anda pelo cômodo passa na frente
uniform float tem_gente = 0.0;

#include "res://shaders/revela.gdshaderinc"

void fragment() {
	vec2 p = clamp(UV * 0.5, lim.xy, lim.zw);
	vec4 v = vec4(texture(img, p).r, texture(img, p + vec2(0.5, 0.0)).r, texture(img, p + vec2(0.0, 0.5)).r, texture(img, p + vec2(0.5, 0.5)).r);
	vec2 g = clamp(mix(ret.xy, ret.zw, UV) * 0.5, lim2.xy, lim2.zw);
	vec4 w = vec4(texture(chao, g).r, texture(chao, g + vec2(0.5, 0.0)).r, texture(chao, g + vec2(0.0, 0.5)).r, texture(chao, g + vec2(0.5, 0.5)).r);
	float s = revela(dot(v * v, luz)), z = revela(dot(w * w, luz2));
	COLOR = vec4(vec3(s), quanto * smoothstep(0.008, 0.035, abs(s - z)) * (1.0 - tem_gente * texture(gente, mix(ret.xy, ret.zw, UV)).a));
}
