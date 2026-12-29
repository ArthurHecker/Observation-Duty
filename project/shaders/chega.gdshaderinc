// Quem percebeu você sai do lugar: de onde, no recorte, vem cada ponto da tela. O corpo é entortado entre duas pontas: a cabeça vem para a lente
// e cresce, os pés ficam (ou andam), e o tronco encurta no meio, como em quem se debruça para uma câmera. Quem calcula é scripts/view/chega.gd.
// Tudo na medida da largura da imagem (y × 9 ÷ 16).
uniform vec4 vai_h = vec4(0.0);                            // a cabeça: onde estava, onde está
uniform vec4 vai_f = vec4(0.0);                            // a outra ponta do corpo: onde estava, onde está
uniform vec4 vai_s = vec4(0.0);                            // há alguém assim (0 não, 1 sim, 1.25 só a cabeça vira, 2 sim e não sai do lugar, 3 o mesmo, e são vários, 4 não tem silhueta), vezes maior na cabeça, vezes maior nos pés, quanto aparece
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
	// O pescoço, por ângulo em volta dele: a cabeça gira inteira, sem se deformar; do lado que abre, a pele estica até o ombro, que fica onde está; do lado que fecha, encolhe,
	// e o que está longe do eixo da cabeça (o braço, o peito) não vai junto. Medido pela altura, como era antes, o ombro do lado que abre subia em corcova e aparecia duas vezes.
	vec2 d = p - vai_p.xy, c = vai_h.xy - vai_p.xy;
	float l = vai_p.z, raio = vai_b.y * 10.0, g = abs(vai_p.w), lado_g = vai_p.w < 0.0 ? -1.0 : 1.0, s = sin(vai_p.w), o = cos(vai_p.w);
	vec2 h = vec2(c.x * o - c.y * s, c.x * s + c.y * o);                      // a cabeça, já no lugar novo
	float f = atan((c.x * d.y - c.y * d.x) * lado_g, dot(c, d) + 1e-9);
	float w = smoothstep(-1.6, g - 0.60, f) * (1.0 - smoothstep(g + 0.60, g + 1.0, f)) * (1.0 - smoothstep(1.15 * raio, 1.75 * raio, (h.x * d.y - h.y * d.x) * lado_g / max(l, 0.0005)));
	w = max(w, 1.0 - smoothstep(1.05 * raio, 1.5 * raio, distance(d, h)));
	w *= (1.0 - smoothstep(l + 1.6 * raio, l + 3.0 * raio, length(d))) * step(0.0005, l);
	s = sin(-vai_p.w * w);
	o = cos(vai_p.w * w);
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
