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
#include "res://shaders/termico.gdshaderinc"

uniform float termo_cor = 0.0;                              // 1 = câmera térmica: sensor de 240 × 135 pontos, em cores, com a régua dos graus do lado
const vec2 SENSOR = vec2(240.0, 135.0);
const vec4 REGUA = vec4(0.906, 0.30, 0.917, 0.72);

varying vec4 tinta;                                         // a cor do nó (modulate): sem isto, escurecer ou sumir com a câmera não teria efeito

void vertex() { tinta = COLOR; }

void fragment() {
	float raio;
	vec2 uv = curva(UV, raio);
	float q = quadro_n();
	uv.x += escorrega(uv, q);
	vec4 im = texture(quadro, uv);
	float s = im.r;
	if (termo_cor > 0.5) {
		vec2 p = uv * SENSOR - 0.5;
		vec2 i = floor(p), f = smoothstep(vec2(0.0), vec2(1.0), p - i);
		i += 0.5;
		s = mix(mix(texture(quadro, i / SENSOR).r, texture(quadro, (i + vec2(1.0, 0.0)) / SENSOR).r, f.x), mix(texture(quadro, (i + vec2(0.0, 1.0)) / SENSOR).r, texture(quadro, (i + vec2(1.0, 1.0)) / SENSOR).r, f.x), f.y);
	}
	if (desfoco > 0.0 && im.a < 0.98) {
		vec2 b = vec2(0.0095, 0.0165) * desfoco * (1.0 - im.a);
		float giro = 6.2832 * fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))) + 0.618 * mod(q, 32.0));      // cada ponto da tela procura em volta por outro ângulo: vira grão, e não estrelinha
		vec2 v = vec2(cos(giro), sin(giro));
		float soma = s * (1.0 - im.a), peso = 1.0 - im.a;
		for (int i = 0; i < 12; i++) {
			v = vec2(-0.73737 * v.x - 0.67549 * v.y, 0.67549 * v.x - 0.73737 * v.y);
			vec4 c = texture(quadro, uv + b * v * sqrt((float(i) + 0.5) / 12.0));
			soma += c.r * (1.0 - c.a);                              // quem está nítido não espalha brilho no que está em volta
			peso += 1.0 - c.a;
		}
		s = mix(soma / max(peso, 0.001), s, im.a);
	}
	if (lente > 0.0) {                                          // do lado de dentro da lente: um rosto transparente. Não escurece nem tampa o cômodo
		vec2 ru = (uv - 0.5) * (1.22 - 0.22 * lente) + 0.5 + vec2(sin(t * 0.9), cos(t * 0.7)) * 0.006;
		float longe = length((uv - 0.5) * vec2(1.72, 1.62));
		float b = mix(0.25, 1.0, smoothstep(0.34, 0.72, longe));     // os olhos nítidos, o cabelo desfeito
		float f = 0.2 * (texture(rosto, ru + b * vec2(-0.006, -0.009)).r + texture(rosto, ru + b * vec2(-0.003, 0.0045)).r + texture(rosto, ru + b * vec2(0.0, -0.0045)).r + texture(rosto, ru + b * vec2(0.003, 0.009)).r + texture(rosto, ru + b * vec2(0.006, 0.0)).r);
		if (termo_cor > 0.5) f = 0.02 + 0.26 * f;                  // quem chega à lente está morto (gente quebra a câmera): na térmica, um rosto gelado
		float m = 1.0 - smoothstep(0.62, 1.05, longe);
		s = mix(s, f, m * min(1.0, lente * 1.15));
	}
	if (bafo > 0.0) {
		float mb = (1.0 - smoothstep(0.04, 0.40, length((uv - vec2(0.5, 0.80)) * vec2(1.5, 1.15)))) * bafo;
		float bl = 0.25 * (texture(quadro, uv + vec2(0.014, 0.008)).r + texture(quadro, uv + vec2(-0.013, 0.010)).r + texture(quadro, uv + vec2(0.009, -0.015)).r + texture(quadro, uv + vec2(-0.010, -0.012)).r);
		s = termo_cor > 0.5 ? mix(s, 0.10, mb * 0.45) : mix(s, mix(bl, s, 0.35) * 0.45 + 0.30, mb * 0.30);
	}
	if (fant > 0.0) {                                           // a imagem dupla de uma antena velha: tudo deixa um rastro ao lado
		float d = 0.011 + 0.003 * sin(t * 1.7);
		float r2 = texture(quadro, uv - vec2(d, 0.001)).r;
		s = mix(s, max(s, 0.0) * 0.90 + 0.26 * max(r2 - 0.10, 0.0), fant);
	}
	if (termo_cor > 0.5) {
		vec2 r = (uv - REGUA.xy) / (REGUA.zw - REGUA.xy);
		if (r.x > 0.0 && r.x < 1.0 && r.y > 0.0 && r.y < 1.0) s = 1.0 - r.y;
	}
	vec2 le = vec2(0.0);
	if (tem_letras > 0.5) {                                     // o gravador escreve na fita: a letra entorta, raia e granula com a imagem
		vec4 l = texture(letras, uv);
		le = vec2(l.r, l.a);
		s = le.x + s * (1.0 - le.y);
	}
	float g = grava(s, uv, raio, q);
	g = mix(g, le.x * 0.9 + g * (1.0 - le.y), chiado * le.y);    // e não se perde no chiado: sem sinal, ainda se sabe que câmera é
	vec4 c = no_tubo(termo_cor > 0.5 ? 1.0 : g, UV);
	if (termo_cor > 0.5) c.rgb *= mix(ferro(g / max(brilho, 0.01)) * min(brilho, 1.1), vec3(g), le.y);
	COLOR = c * vec4(tinta.rgb * tinta.a, tinta.a);
}
