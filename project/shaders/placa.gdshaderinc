// A cena de um cômodo: soma as 4 luzes da placa (ambiente, lâmpada, outras, infravermelho) com pesos, troca os recortes
// das anomalias ativas e revela como a câmera aprovada (cinza suave). A mesma conta de tools/blender/tom.py.
// Escrita para chip de celular: sem listas indexadas, sem textura passada a função, sem textureSize e só com vec4 e float nos parâmetros.
#include "res://shaders/revela.gdshaderinc"
#include "res://shaders/chega.gdshaderinc"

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
uniform vec4 vista = vec4(0.5, 0.5, 1.0, 0.0);             // centro, zoom, há figuras andando (0 ou 1)
uniform vec2 rastro = vec2(0.0);                           // quem passa correndo sai borrado nesta direção
uniform vec4 modos = vec4(0.0, 1.0, 0.0, 0.0);             // térmica, calor das figuras, lâmpada acesa, quantos graus a régua desce neste cômodo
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
	float k = abs(frio) > 1.0 ? 0.36 : 1.0;                    // acima de 1: gente na porta, de roupa escura contra a porta escura. Qualquer mudança já é ela
	return frio == 0.0 ? t : mix(t, 0.5 + 0.44 * clamp(frio, -1.0, 1.0), smoothstep(0.35 * k, 1.1 * k, dot(abs(q), vec4(0.25)) / base_l));
}

// De quem a imagem traz a silhueta, vale a silhueta inteira (frio com 2 a mais, para um lado ou para o outro, avisa que ela existe;
// com 4, que o segundo quarto da imagem traz a de todos os que vieram com ela: num velório, estão todos gelados, e não só quem olha para você).
float vulto(float t, float sil, float frio) { return mix(t, 0.5 + 0.44 * (frio - (abs(frio) > 3.5 ? 4.0 : 2.0) * sign(frio)), smoothstep(0.15, 0.75, sil)); }

vec2 todos(float frio) { return vec2(abs(frio) > 3.5 ? 0.5 : 0.0, 0.0); }

float esquenta(float t, vec2 uv, vec4 m, float g) {
	vec2 d = (uv - m.xy) / max(m.zw, vec2(0.001));
	return mix(t, 0.5 + 0.5 * g, abs(g) * exp(-dot(d, d) * 1.6));
}

// O que a camada das figuras guarda (um quarto da luz, na curva da tela) de volta em luz.
float crua(float c) {
	c = max(c, 0.0);
	return (c < 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4)) * 4.0;
}

// gente: 1 onde está quem se mexe (o filtro da câmera deixa essa pessoa nítida enquanto o resto perde o foco)
float cena(vec2 onde, out float gente) {
	vec2 uv = onde;
	uv = (uv - 0.5) / max(vista.z, 0.01) + vista.xy;
	float fora = max(max(step(uv.x, 0.0), step(1.0, uv.x)), max(step(uv.y, 0.0), step(1.0, uv.y)));
	uv = clamp(uv, 0.0, 1.0);
	vec4 b = LE4(base, clamp(uv * 0.5, limb.xy, limb.zw));
	b = b * b * esc;
	vec4 q0 = vec4(0.0), q1 = vec4(0.0), q2 = vec4(0.0), q3 = vec4(0.0), q4 = vec4(0.0);
	if (inf0.x > 0.001) {
		vec2 c = no_recorte(uv, ret0, lim0);
		q0 = muda(LE4(r0, c), esc0, b, inf0, dentro(uv, ret0));
		if (vai_s.x > 0.5 && vai_s.x < 1.5) {                  // ela saiu dali: fica só o que ela mexeu. Uns pontos além da silhueta, ou o contorno dela sobrava no lugar antigo
			vec2 d = vec2(0.0016, 0.0028) / max(ret0.zw - ret0.xy, vec2(0.0001));
			float s = max(texture(r0, clamp(c + d, lim0.xy, lim0.zw)).g, texture(r0, clamp(c - d, lim0.xy, lim0.zw)).g);
			d.y = -d.y;
			s = max(s, max(texture(r0, clamp(c + d, lim0.xy, lim0.zw)).g, texture(r0, clamp(c - d, lim0.xy, lim0.zw)).g));
			q0 *= 1.0 - smoothstep(0.0, 0.5, max(s, texture(r0, c).g));
		}
	}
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
	vec4 dela = vec4(0.0);
	float olhar = 0.0;
	gente = 0.0;
	if (vai_s.x > 3.5) {                                       // sem silhueta (sombra, reflexo, cabelo no teto): fica nítido o que a cena mudou no lugar dela (vai_b)
		vec2 beira = smoothstep(vai_b.xy - 0.05, vai_b.xy - 0.01, uv) * (1.0 - smoothstep(vai_b.zw + 0.01, vai_b.zw + 0.05, uv));
		gente = smoothstep(0.18, 0.45, dot(abs(q0), pesos + 0.1) / (dot(b, pesos + 0.1) + 0.03)) * beira.x * beira.y;
	}
	else if (vai_s.x > 0.5) {                                  // quem percebeu você, por cima de tudo, no lugar aonde já chegou
		vec2 p = de_onde(uv);
		vec2 c = no_recorte(p, ret0, lim0);
		float m = texture(r0, c).g * dentro(p, ret0) * (vai_s.x > 1.1 ? 1.0 : beirada(p)) * vai_s.w;
		vec4 f = LE4(r0, c);
		f = f * f * esc0 * vai_b.w;
		luz = mix(luz * sombra_no_chao(uv), f, m);
		dela = (f - b) * m;
		olhar = olhos_acesos(p) * m;
		gente = vai_s.x > 2.5 ? texture(r0, c + vec2(0.5, 0.0)).g * dentro(p, ret0) : m;      // oito mãos no vidro: ficam as oito nítidas
	}
	if (vai_s.x < 0.5 && vai_b.x > 0.0) olhar = olhos_acesos(uv);      // parado, mas de olho na câmera: o infravermelho volta
	float l = max(dot(max(luz, vec4(0.0)), pesos), 0.0) + olhar / max(tom.x, 0.01);
	float aceso = 0.0;
	if (bulbo.z > 0.0) {
		aceso = 1.0 - smoothstep(0.8, 1.2, length((uv - bulbo.xy) / max(bulbo.zw, vec2(0.0001))));
		l = max(l, aceso * (max(esc.y * pesos.y, esc.z * pesos.z) + esc.w * 0.5 * pesos.w));
	}
	float fa = 0.0;
	float pele = 0.0;                                          // rosto e mão são mais quentes que roupa
	if (vista.w > 0.5) {
		vec4 f = texture(fig, uv);
		if (dot(rastro, rastro) > 0.0) {
			f = vec4(0.0);
			for (int i = 0; i < 9; i++) f += texture(fig, uv + rastro * (float(i) / 8.0 - 0.5));
			f /= 9.0;
		}
		fa = f.a;
		pele = sqrt(clamp(crua(f.r / max(f.a, 0.01)) * 5.0, 0.0, 1.0));
		gente = max(gente, fa);
		vec2 gu = clamp(uv, vec2(0.003), vec2(0.997)) * vec2(0.5, 1.0);
		float gl = texture(gmapa, gu + vec2(pesos.w > 0.5 ? 0.5 : 0.0, 0.0)).r * 3.2;
		l += crua(f.g - f.r) * gl * (1.0 - f.a);                // a lanterna de quem anda com uma: o que ela acende no cômodo
		if (f.a > 0.002) l = mix(l, crua(f.r / f.a) * gl, f.a);
		l += crua(f.b - f.r) * gl;                              // e a poeira no ar, na frente de tudo
	}
	l *= 1.0 - fora;
	float s = revela(l);
	if (modos.x > 0.0) {                                       // térmica: o mapa de calor do cômodo, com o contorno do que está nele agora. 0 = 8 graus, 1 = 36 (num cômodo frio a régua inteira desce: Termico.DESCE)
		vec4 m = texture(r4, uv);                                // na térmica, o quinto recorte dá lugar ao mapa (tools/arte/termico.py: r = a temperatura do que não sai do lugar, g = o que a lâmpada esquenta, 4 a 40 graus): celular simples só aceita oito imagens por desenho
		float t = 4.0 + 36.0 * (m.r + m.g * modos.z) + 9.0 * (0.30 * sqrt(clamp(luz.x * 6.0, 0.0, 1.0)) + 0.70 * s - 0.36);
		t = (t - 8.0 + modos.w) / 28.0;
		float base_l = dot(abs(b), vec4(0.25)) + 0.010;
		if (abs(inf0.w) < 1.5) t = gela(t, q0 + dela, inf0.w, base_l);
		else {
			vec2 c = no_recorte(uv, ret0, lim0);
			float juntos = texture(r0, c + todos(inf0.w)).g;
			t = vulto(t, vai_s.x > 0.5 ? max(gente, (juntos - texture(r0, c).g) * dentro(uv, ret0)) : juntos * dentro(uv, ret0) * inf0.x, inf0.w);      // uma saiu do lugar; as outras, não
		}
		if (abs(inf1.w) < 1.5) t = gela(t, q1, inf1.w, base_l);
		else t = vulto(t, texture(r1, no_recorte(uv, ret1, lim1) + todos(inf1.w)).g * dentro(uv, ret1) * inf1.x, inf1.w);
		if (abs(inf2.w) < 1.5) t = gela(t, q2, inf2.w, base_l);
		else t = vulto(t, texture(r2, no_recorte(uv, ret2, lim2) + todos(inf2.w)).g * dentro(uv, ret2) * inf2.x, inf2.w);
		if (abs(inf3.w) < 1.5) t = gela(t, q3, inf3.w, base_l);
		else t = vulto(t, texture(r3, no_recorte(uv, ret3, lim3) + todos(inf3.w)).g * dentro(uv, ret3) * inf3.x, inf3.w);
		t = esquenta(t, uv, quente0, graus.x); t = esquenta(t, uv, quente1, graus.y); t = esquenta(t, uv, quente2, graus.z); t = esquenta(t, uv, quente3, graus.w);
		t = mix(t, 0.98, aceso);
		if (modos.y < 0.0) t = 0.07 + 0.95 * t;                  // tem um corpo gelado em cena: a câmera se ajusta, o resto clareia e ele fica um buraco escuro
		t = mix(t, modos.y < 0.0 ? 0.02 + 0.09 * pele : mix(0.45, 0.60 + 0.35 * pele, modos.y), fa);
		s = mix(s, clamp(t, 0.01, 0.985) * clamp(tom.w * 4.0, 0.0, 1.0) * (1.0 - fora), modos.x);
	}
	return s;
}
