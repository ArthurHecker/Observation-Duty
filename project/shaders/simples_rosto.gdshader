shader_type canvas_item;
// O rosto encostado na lente, no jeito simples de mostrar a câmera: os olhos no meio, e o resto se desfazendo para as beiradas.
render_mode unshaded, blend_premul_alpha;

uniform float lente = 0.0;
varying vec4 tinta;

void vertex() { tinta = COLOR; }

void fragment() {
	float m = (1.0 - smoothstep(0.62, 1.05, length((UV - 0.5) * vec2(1.72, 1.62)))) * min(1.0, lente * 1.15) * tinta.a;
	float s = texture(TEXTURE, (UV - 0.5) * (1.22 - 0.22 * lente) + 0.5).r;
	COLOR = vec4(vec3(s * m) * tinta.rgb, m);
}
