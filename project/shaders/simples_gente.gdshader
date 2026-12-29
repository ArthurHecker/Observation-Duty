shader_type canvas_item;
// Quem anda pela câmera no jeito simples (cam_simples.gd): a figura vem em luz crua, e aqui ganha a mesma revelação da placa.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D gmapa : filter_linear, repeat_disable;   // ganho local do cômodo
uniform vec4 lado = vec4(0.003, 0.003, 0.497, 0.997);      // metade esquerda: luzes; direita: infravermelho
uniform vec4 tom = vec4(0.0987, 0.7568, 0.82, 0.0);        // piso, contraste, brilho, térmica (0 ou 1)
uniform vec4 jeito = vec4(1.0, 1.0, 0.0, 0.0);             // exposição, calor da figura
uniform vec4 cor = vec4(1.0);
varying vec4 tinta;
#include "res://shaders/termico.gdshaderinc"

void vertex() { tinta = COLOR; }

float mostra(float l) {
	float r = l / (l + 1.85);
	return clamp(2.259 * sqrt(r) - 0.902 * r - 0.533 * r * r, 0.0, 1.0);
}

float crua(float c) { return c * (c * (c * 0.305 + 0.682) + 0.0125) * 4.0; }

void fragment() {
	vec4 f = texture(TEXTURE, UV);
	float g = jeito.x * texture(gmapa, mix(lado.xy, lado.zw, UV)).r * 3.2;
	float s = tom.x + tom.y * mostra(crua(f.r / max(f.a, 0.02)) * g);
	float pele = sqrt(clamp(crua(f.r / max(f.a, 0.02)) * 5.0, 0.0, 1.0));      // rosto e mão são mais quentes que roupa
	s = mix(s, mix(mix(0.45, 0.60 + 0.35 * pele, max(jeito.y, 0.0)), 0.02 + 0.09 * pele, step(jeito.y, -0.001)), tom.w);
	float m = f.a * tinta.a;
	float facho = tom.y * 0.8 * mostra((crua(max(f.g - f.r, 0.0)) * (1.0 - f.a) + crua(max(f.b - f.r, 0.0))) * g) * (1.0 - tom.w) * tinta.a;      // a lanterna só soma luz
	COLOR = vec4(cor.rgb * tinta.rgb * (mix(vec3(s), ferro(s), tom.w) * m + facho) * tom.z, m * cor.a);
}
