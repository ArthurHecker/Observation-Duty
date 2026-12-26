// Quem percebeu você sai do lugar: de onde, no recorte, vem cada ponto da tela. O corpo é entortado entre duas pontas: a cabeça vem para a lente
// e cresce, os pés ficam (ou andam), e o tronco encurta no meio, como em quem se debruça para uma câmera. Quem calcula é scripts/view/chega.gd.
// Tudo na medida da largura da imagem (y × 9 ÷ 16).
uniform vec4 vai_h = vec4(0.0);                            // a cabeça: onde estava, onde está
uniform vec4 vai_f = vec4(0.0);                            // a outra ponta do corpo: onde estava, onde está
uniform vec4 vai_s = vec4(0.0);                            // há alguém assim (0 ou 1), vezes maior na cabeça, vezes maior nos pés, quanto aparece
uniform vec4 vai_p = vec4(0.0);                            // pescoço: centro, comprimento (0 = não tem), giro
uniform vec4 vai_o = vec4(-9.0);                           // os olhos, no recorte
uniform vec4 vai_b = vec4(0.0);                            // brilho dos olhos, raio deles, sombra no chão, claridade

vec2 de_onde(vec2 uv) {
	vec2 q = uv * vec2(1.0, 0.5625) - vai_h.zw;
	vec2 e1 = vai_h.zw - vai_f.zw, e0 = vai_h.xy - vai_f.xy;
	float l1 = max(length(e1), 0.002), l0 = max(length(e0), 0.002);
	vec2 n1 = e1 / l1, n0 = e0 / l0;
	float r = -dot(q, n1), lado = dot(q, vec2(-n1.y, n1.x));
	float x = clamp(r / l1, 0.0, 1.0), v = 1.0 - x, m0 = 1.0 / max(vai_s.y, 0.1), m1 = 1.0 / max(vai_s.z, 0.1);
	float la = l1 * m0 * x * v * v + l0 * x * x * (3.0 - 2.0 * x) - l1 * m1 * x * x * v + min(r, 0.0) * m0 + max(r - l1, 0.0) * m1;
	vec2 p = vai_h.xy - n0 * la + vec2(-n0.y, n0.x) * lado * mix(m0, m1, x * x * (3.0 - 2.0 * x));
	vec2 d = p - vai_p.xy, c = (vai_h.xy - vai_p.xy) / max(vai_p.z, 0.0005);
	float a = vai_p.w * 0.5, s = sin(a), o = cos(a);
	float w = smoothstep(-0.15, 0.85, dot(d, vec2(c.x * o - c.y * s, c.x * s + c.y * o)) / max(vai_p.z, 0.0005)) * (1.0 - smoothstep(2.7, 3.8, length(d) / max(vai_p.z, 0.0005))) * step(0.0005, vai_p.z);
	a = -vai_p.w * w;
	s = sin(a);
	o = cos(a);
	return (vai_p.xy + vec2(d.x * o - d.y * s, d.x * s + d.y * o)) / vec2(1.0, 0.5625);
}

// Onde a imagem acaba, ela também acaba: sem isto a beirada cortada de quem estava na margem viria junto.
float beirada(vec2 p) { return smoothstep(0.0, 0.030, min(min(p.x, 1.0 - p.x), min(p.y, 1.0 - p.y) * 0.5625)); }

float olhos_acesos(vec2 p) {
	vec2 q = p * vec2(1.0, 0.5625), a = (q - vai_o.xy) / max(vai_b.y, 0.0002), b = (q - vai_o.zw) / max(vai_b.y, 0.0002);
	return vai_b.x * (exp(-dot(a, a)) + exp(-dot(b, b)));
}

float sombra_no_chao(vec2 uv) {
	vec2 d = (uv * vec2(1.0, 0.5625) - vai_f.zw) / (vec2(0.052, 0.017) * max(vai_s.z, 0.1));
	return 1.0 - vai_b.z * vai_s.w * exp(-dot(d, d));
}
