// A cena de um cômodo: soma as 4 luzes da placa (ambiente, lâmpada, outras, infravermelho) com pesos, troca os recortes
// das anomalias ativas e revela como a câmera aprovada (cinza suave). A mesma conta de tools/blender/tom.py.
// Escrita para chip de celular: sem listas indexadas, sem textura passada a função, sem textureSize e só com vec4 e float nos parâmetros.
uniform sampler2D base : filter_linear, repeat_disable;
uniform sampler2D r0 : filter_linear, repeat_disable;
uniform sampler2D r1 : filter_linear, repeat_disable;
uniform sampler2D r2 : filter_linear, repeat_disable;
uniform sampler2D r3 : filter_linear, repeat_disable;
uniform sampler2D r4 : filter_linear, repeat_disable;
uniform sampler2D fig : filter_linear, repeat_disable;
uniform sampler2D gmapa : filter_linear, repeat_disable;   // ganho local do cômodo: metade esquerda luzes, direita infravermelho
uniform vec4 limb = vec4(0.0, 0.0, 0.5, 0.5);              // até onde ler cada quarto da imagem, para uma luz não vazar na vizinha
uniform vec4 esc = vec4(1.0);
uniform vec4 pesos = vec4(1.0, 1.0, 1.0, 0.0);
uniform vec4 tom = vec4(1.0, 0.33, 0.88, 1.0);             // exposição, cinza médio, contraste em volta dele, ganho
uniform vec4 vista = vec4(0.5, 0.5, 1.0, 0.0);             // centro, zoom, há figuras andando (0 ou 1)
uniform vec4 modos = vec4(0.0, 1.0, 0.0, 0.0);             // térmica, calor das figuras, o zoom de quem joga pixela (0 ou 1)
uniform vec4 bulbo = vec4(0.0);                            // a lâmpada que balança: centro e raios (raio 0 = nenhuma)
// cada recorte: retângulo na tela, escala das luzes, limites de leitura e [quanto, junto com o anterior?, prioridade, frio/quente]
uniform vec4 ret0 = vec4(0.0); uniform vec4 esc0 = vec4(1.0); uniform vec4 lim0 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 inf0 = vec4(0.0);
uniform vec4 ret1 = vec4(0.0); uniform vec4 esc1 = vec4(1.0); uniform vec4 lim1 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 inf1 = vec4(0.0);
uniform vec4 ret2 = vec4(0.0); uniform vec4 esc2 = vec4(1.0); uniform vec4 lim2 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 inf2 = vec4(0.0);
uniform vec4 ret3 = vec4(0.0); uniform vec4 esc3 = vec4(1.0); uniform vec4 lim3 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 inf3 = vec4(0.0);
uniform vec4 ret4 = vec4(0.0); uniform vec4 esc4 = vec4(1.0); uniform vec4 lim4 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 inf4 = vec4(0.0);
uniform vec4 quente0 = vec4(0.0); uniform vec4 quente1 = vec4(0.0); uniform vec4 quente2 = vec4(0.0); uniform vec4 quente3 = vec4(0.0);   // manchas de calor: centro, raios
uniform vec4 graus = vec4(0.0);

#define LE4(t, q) vec4(texture(t, (q)).r, texture(t, (q) + vec2(0.5, 0.0)).r, texture(t, (q) + vec2(0.0, 0.5)).r, texture(t, (q) + vec2(0.5, 0.5)).r)

float dentro(vec2 uv, vec4 r) {              // borda macia de 1% para a emenda não aparecer; fora do recorte, zero
	vec2 a = smoothstep(vec2(0.0), vec2(0.010, 0.016), uv - r.xy), b = smoothstep(vec2(0.0), vec2(0.010, 0.016), r.zw - uv);
	a = mix(a, vec2(1.0), step(r.xy, vec2(0.001))); b = mix(b, vec2(1.0), step(vec2(0.999), r.zw));
	return a.x * a.y * b.x * b.y;
}

vec2 no_recorte(vec2 uv, vec4 r, vec4 lim) { return clamp((uv - r.xy) / max(r.zw - r.xy, vec2(0.0001)) * 0.5, lim.xy, lim.zw); }

vec4 muda(vec4 v, vec4 e, vec4 b, vec4 inf, float d) { return (v * v * e - b) * inf.x * d; }

// Onde duas anomalias se cruzam, fica a mudança mais forte, e não a soma das duas (que daria um fantasma).
// O que mal mudou (granulado, a emenda da imagem) quase não disputa: sem isso o desenho do tapete aparecia num casaco preto.
void junta(vec4 g, vec4 b, float prio, inout vec4 soma, inout float total) {
	float q = dot(abs(g), pesos + 0.1);
	float a = min(q * prio * 256.0 * max(tom.x, 1.0), 4000.0) * (0.15 + 0.85 * smoothstep(0.10, 0.40, q / (dot(b, pesos + 0.1) + 0.01)));
	a = a * a; a = a * a; a = a * a;                           // com o teto de 4000, a oitava potência ainda cabe num número de 32 bits
	soma += g * a;
	total += a;
}

float gela(float t, vec4 q, float frio, float base_l) {
	return frio == 0.0 ? t : mix(t, 0.5 + 0.44 * frio, smoothstep(0.35, 1.1, dot(abs(q), vec4(0.25)) / base_l));
}

float esquenta(float t, vec2 uv, vec4 m, float g) {
	vec2 d = (uv - m.xy) / max(m.zw, vec2(0.001));
	return mix(t, 0.5 + 0.5 * g, abs(g) * exp(-dot(d, d) * 1.6));
}

float cena(vec2 onde) {
	vec2 uv = onde;
	if (modos.z > 0.5) uv = (floor(uv * vec2(320.0, 180.0)) + 0.5) / vec2(320.0, 180.0);   // zoom de gravador: pixela
	uv = (uv - 0.5) / max(vista.z, 0.01) + vista.xy;
	float fora = max(max(step(uv.x, 0.0), step(1.0, uv.x)), max(step(uv.y, 0.0), step(1.0, uv.y)));
	uv = clamp(uv, 0.0, 1.0);
	vec4 b = LE4(base, clamp(uv * 0.5, limb.xy, limb.zw));
	b = b * b * esc;
	vec4 q0 = vec4(0.0), q1 = vec4(0.0), q2 = vec4(0.0), q3 = vec4(0.0), q4 = vec4(0.0);
	if (inf0.x > 0.001) { vec2 c = no_recorte(uv, ret0, lim0); q0 = muda(LE4(r0, c), esc0, b, inf0, dentro(uv, ret0)); }
	if (inf1.x > 0.001) { vec2 c = no_recorte(uv, ret1, lim1); q1 = muda(LE4(r1, c), esc1, b, inf1, dentro(uv, ret1)); }
	if (inf2.x > 0.001) { vec2 c = no_recorte(uv, ret2, lim2); q2 = muda(LE4(r2, c), esc2, b, inf2, dentro(uv, ret2)); }
	if (inf3.x > 0.001) { vec2 c = no_recorte(uv, ret3, lim3); q3 = muda(LE4(r3, c), esc3, b, inf3, dentro(uv, ret3)); }
	if (inf4.x > 0.001) { vec2 c = no_recorte(uv, ret4, lim4); q4 = muda(LE4(r4, c), esc4, b, inf4, dentro(uv, ret4)); }
	vec4 soma = vec4(0.0);
	float total = 0.0;
	vec4 g = q0;                                               // recortes da mesma anomalia vêm em seguida e se somam (é um quadro virando o outro)
	if (inf1.y > 0.5) { g += q1; } else { junta(g, b, inf0.z, soma, total); g = q1; }
	if (inf2.y > 0.5) { g += q2; } else { junta(g, b, inf1.z, soma, total); g = q2; }
	if (inf3.y > 0.5) { g += q3; } else { junta(g, b, inf2.z, soma, total); g = q3; }
	if (inf4.y > 0.5) { g += q4; } else { junta(g, b, inf3.z, soma, total); g = q4; }
	junta(g, b, inf4.z, soma, total);
	vec4 luz = b + soma / max(total, 0.000000000001);           // sem mudança nenhuma, 0 dividido por um número que não é 0
	float l = max(dot(max(luz, vec4(0.0)), pesos), 0.0);
	float aceso = 0.0;
	if (bulbo.z > 0.0) {
		aceso = 1.0 - smoothstep(0.8, 1.2, length((uv - bulbo.xy) / max(bulbo.zw, vec2(0.0001))));
		l = max(l, aceso * (max(esc.y * pesos.y, esc.z * pesos.z) + esc.w * 0.5 * pesos.w));
	}
	float fa = 0.0;
	if (vista.w > 0.5) {
		vec4 f = texture(fig, uv);
		fa = f.a;
		if (f.a > 0.002) {
			float c = f.r / f.a;
			float li = c < 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4);
			vec2 gu = clamp(uv, vec2(0.003), vec2(0.997)) * vec2(0.5, 1.0);
			float gl = texture(gmapa, gu + vec2(pesos.w > 0.5 ? 0.5 : 0.0, 0.0)).r * 3.2;
			l = mix(l, li * 4.0 * gl, f.a);
		}
	}
	l *= 1.0 - fora;
	float e = clamp(1.0 - exp(-l * tom.x * tom.w), 0.0, 1.0);
	float s = e <= 0.0031308 ? e * 12.92 : 1.055 * pow(max(e, 0.0001), 1.0 / 2.4) - 0.055;
	s = pow(clamp(s * 1.2, 0.0001, 1.0), 0.85);
	s = tom.y + (s - tom.y) * tom.z;
	s = 0.07 + 0.86 * s;
	if (modos.x > 0.0) {                                       // térmica: o frio é escuro, o quente é claro, sem textura
		float la = luz.y + luz.z;
		float t = 0.17 + 0.17 * sqrt(clamp(luz.x * 6.0, 0.0, 1.0)) + 0.18 * smoothstep(0.012, 0.55, la) + 0.43 * smoothstep(0.35, 2.2, la);
		float base_l = dot(abs(b), vec4(0.25)) + 0.010;
		t = gela(t, q0, inf0.w, base_l); t = gela(t, q1, inf1.w, base_l); t = gela(t, q2, inf2.w, base_l); t = gela(t, q3, inf3.w, base_l); t = gela(t, q4, inf4.w, base_l);
		t = esquenta(t, uv, quente0, graus.x); t = esquenta(t, uv, quente1, graus.y); t = esquenta(t, uv, quente2, graus.z); t = esquenta(t, uv, quente3, graus.w);
		t = mix(t, 0.95, aceso);
		if (modos.y < 0.0) t = 0.17 + 0.90 * t;                  // tem um corpo gelado em cena: a câmera se ajusta, o resto clareia e ele fica um buraco preto
		t = mix(t, 0.5 + (modos.y < 0.0 ? 0.48 : 0.42) * modos.y, fa);
		s = mix(s, clamp(t, 0.05, 0.95), modos.x);
	}
	return s;
}
