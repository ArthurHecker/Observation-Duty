shader_type canvas_item;
// O filtro do gravador por cima da imagem pequena da câmera.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D quadro : filter_linear, repeat_disable;
uniform sampler2D rosto : filter_linear, repeat_disable;
uniform float lente : hint_range(0.0, 1.0) = 0.0;   // o rosto colado na lente
uniform float bafo : hint_range(0.0, 1.0) = 0.0;    // a respiração dele embaçando o vidro

uniform float desfoco : hint_range(0.0, 1.0) = 0.0;   // a lente sem foco: na instalação, e quando alguém na imagem percebe você (ele fica nítido, o resto não)
uniform sampler2D letras : filter_linear, repeat_disable;   // o letreiro do gravador: já vem multiplicado pela própria transparência
uniform float tem_letras = 0.0;

#include "res://shaders/cctv.gdshaderinc"

varying vec4 tinta;                                         // a cor do nó (modulate): sem isto, escurecer ou sumir com a câmera não teria efeito

void vertex() { tinta = COLOR; }

void fragment() {
	float raio;
	vec2 uv = curva(UV, raio);
	float q = quadro_n();
	uv.x += escorrega(uv, q);
	vec4 im = texture(quadro, uv);
	float s = im.r;
	if (desfoco > 0.0 && im.a < 0.98) {
		vec2 b = vec2(0.0095, 0.0165) * desfoco * (1.0 - im.a);
		s = 0.11 * s + 0.0742 * (texture(quadro, uv + b * vec2(1.0, 0.0)).r + texture(quadro, uv - b * vec2(1.0, 0.0)).r + texture(quadro, uv + b * vec2(0.0, 1.0)).r + texture(quadro, uv - b * vec2(0.0, 1.0)).r
			+ texture(quadro, uv + b * 0.70).r + texture(quadro, uv - b * 0.70).r + texture(quadro, uv + b * vec2(0.70, -0.70)).r + texture(quadro, uv + b * vec2(-0.70, 0.70)).r
			+ texture(quadro, uv + b * vec2(0.45, 0.2)).r + texture(quadro, uv + b * vec2(-0.2, 0.45)).r + texture(quadro, uv + b * vec2(-0.45, -0.2)).r + texture(quadro, uv + b * vec2(0.2, -0.45)).r);
	}
	if (lente > 0.0) {                                          // do lado de dentro da lente: um rosto transparente. Não escurece nem tampa o cômodo
		vec2 ru = (uv - 0.5) * (1.22 - 0.22 * lente) + 0.5 + vec2(sin(t * 0.9), cos(t * 0.7)) * 0.006;
		float longe = length((uv - 0.5) * vec2(1.72, 1.62));
		float b = mix(0.25, 1.0, smoothstep(0.34, 0.72, longe));     // os olhos nítidos, o cabelo desfeito
		float f = 0.2 * (texture(rosto, ru + b * vec2(-0.006, -0.009)).r + texture(rosto, ru + b * vec2(-0.003, 0.0045)).r + texture(rosto, ru + b * vec2(0.0, -0.0045)).r + texture(rosto, ru + b * vec2(0.003, 0.009)).r + texture(rosto, ru + b * vec2(0.006, 0.0)).r);
		float m = 1.0 - smoothstep(0.62, 1.05, longe);
		s = mix(s, f, m * min(1.0, lente * 1.15));
	}
	if (bafo > 0.0) {
		float mb = (1.0 - smoothstep(0.04, 0.40, length((uv - vec2(0.5, 0.80)) * vec2(1.5, 1.15)))) * bafo;
		float bl = 0.25 * (texture(quadro, uv + vec2(0.014, 0.008)).r + texture(quadro, uv + vec2(-0.013, 0.010)).r + texture(quadro, uv + vec2(0.009, -0.015)).r + texture(quadro, uv + vec2(-0.010, -0.012)).r);
		s = mix(s, mix(bl, s, 0.35) * 0.45 + 0.30, mb * 0.30);
	}
	if (fant > 0.0) {                                           // a imagem dupla de uma antena velha: tudo deixa um rastro ao lado
		float d = 0.011 + 0.003 * sin(t * 1.7);
		float r2 = texture(quadro, uv - vec2(d, 0.001)).r;
		s = mix(s, max(s, 0.0) * 0.90 + 0.26 * max(r2 - 0.10, 0.0), fant);
	}
	vec2 le = vec2(0.0);
	if (tem_letras > 0.5) {                                     // o gravador escreve na fita: a letra entorta, raia e granula com a imagem
		vec4 l = texture(letras, uv);
		le = vec2(l.r, l.a);
		s = le.x + s * (1.0 - le.y);
	}
	float g = grava(s, uv, raio, q);
	g = mix(g, le.x * 0.9 + g * (1.0 - le.y), chiado * le.y);    // e não se perde no chiado: sem sinal, ainda se sabe que câmera é
	COLOR = no_tubo(g, UV) * vec4(tinta.rgb * tinta.a, tinta.a);
}
