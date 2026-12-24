shader_type canvas_item;
// Quem anda pela câmera no jeito simples (cam_simples.gd): a figura vem em luz crua, e aqui ganha a mesma revelação da placa.
render_mode unshaded, blend_premul_alpha;

uniform sampler2D gmapa : filter_linear, repeat_disable;   // ganho local do cômodo
uniform vec4 lado = vec4(0.003, 0.003, 0.497, 0.997);      // metade esquerda: luzes; direita: infravermelho
uniform vec4 tom = vec4(0.0987, 0.7568, 0.82, 0.0);        // piso, contraste, brilho, térmica (0 ou 1)
uniform vec4 jeito = vec4(1.0, 1.0, 0.0, 0.0);             // exposição, calor da figura
uniform vec4 cor = vec4(1.0);
varying vec4 tinta;

void vertex() { tinta = COLOR; }

void fragment() {
	vec4 f = texture(TEXTURE, UV);
	float c = f.r / max(f.a, 0.02);
	float l = c * (c * (c * 0.305 + 0.682) + 0.0125) * 4.0 * jeito.x * texture(gmapa, mix(lado.xy, lado.zw, UV)).r * 3.2;
	float r = l / (l + 1.85);
	float s = tom.x + tom.y * clamp(2.259 * sqrt(r) - 0.902 * r - 0.533 * r * r, 0.0, 1.0);
	s = mix(s, 0.5 + (jeito.y < 0.0 ? 0.48 : 0.42) * jeito.y, tom.w);
	float m = f.a * tinta.a;
	COLOR = vec4(cor.rgb * tinta.rgb * s * tom.z * m, m * cor.a);
}
