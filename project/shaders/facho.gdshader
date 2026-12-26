shader_type spatial;
// O facho da lanterna de quem anda pela câmera. Um quadro do tamanho da imagem: para cada ponto da placa, acha onde ele fica no cômodo (pela profundidade), quanto
// da luz chega ali e quanto a superfície devolve (a camada infravermelha é uma foto com a luz na câmera: dela sai a cor do que está ali).
// Soma nos canais verde (o que ele acende) e azul (a poeira no ar), que nas figuras são iguais ao vermelho: a placa separa pela diferença.
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D prof : filter_nearest, repeat_disable;
uniform sampler2D base : filter_linear, repeat_disable;    // a placa da noite: quatro luzes, a infravermelha é o quarto de baixo, à direita
uniform float zmax = 10.0;
uniform vec4 lim = vec4(0.5, 0.5, 1.0, 1.0);               // até onde ler o quarto dela
uniform vec2 devolve = vec2(1.0);                          // escala da camada, força da luz infravermelha
uniform vec4 daqui = vec4(0.0);                            // xyz da lente, w força
uniform vec3 para = vec3(0.0, 0.0, 1.0);
uniform vec3 abre = vec3(0.985, 0.90, 0.40);               // cosseno do miolo, da beira, e quanto a sobra em volta vale
uniform float poeira = 0.05;
uniform vec4 cega = vec4(0.0);                             // onde a lente dela está na imagem, quanto aponta para a câmera, a que distância

// quanto da luz vai nesta direção: o miolo forte, um anel fraco e a beira macia
float foco(float c) {
	float m = smoothstep(abre.y, abre.x, c);
	return m * m * (0.55 + 0.45 * smoothstep(abre.x - 0.004, 1.0, c)) + 0.10 * abre.z * smoothstep(abre.y - 0.18, abre.y, c);
}

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

void fragment() {
	float z = texture(prof, SCREEN_UV).r * zmax;
	vec3 r = vec3((SCREEN_UV.x * 2.0 - 1.0) / PROJECTION_MATRIX[0][0], (1.0 - SCREEN_UV.y * 2.0) / PROJECTION_MATRIX[1][1], -1.0);
	vec3 olho = INV_VIEW_MATRIX[3].xyz;
	vec3 d = (INV_VIEW_MATRIX * vec4(r, 0.0)).xyz;          // por metro de profundidade
	vec3 p = olho + d * z;
	vec3 q = p - daqui.xyz;
	float q2 = max(dot(q, q), 0.02);
	vec3 l = q / sqrt(q2);
	vec3 n = cross(dFdx(p), dFdy(p));
	float nn = length(n);
	n = nn > 0.0000001 ? n / nn : -d;
	n *= dot(n, olho - p) < 0.0 ? -1.0 : 1.0;
	vec3 k = olho - p;
	float k2 = max(dot(k, k), 0.09);
	float ir = texture(base, clamp(SCREEN_UV * 0.5 + 0.5, lim.xy, lim.zw)).r;
	ir = ir * ir * devolve.x;
	ir = 0.34 * pow(ir / 0.34, 1.613);                      // desfaz o alívio de sombra do empacotamento
	float cor = clamp(ir * k2 / (devolve.y * (0.15 + 0.85 * max(dot(n, k) / sqrt(k2), 0.0)) * 4.6), 0.01, 0.9);
	float bate = clamp(-dot(n, l) * 0.9 + 0.1, 0.0, 1.0);   // a beirada dos móveis não tem normal boa: nunca zera de uma vez
	float a = cor * daqui.w * foco(dot(l, para)) * bate / (q2 + 0.25);
	a = 0.34 * pow(max(a, 0.0) / 0.34, 0.62);
	// a poeira: caminha do olho até a parede somando o que o facho acende no ar
	float ate = min(z, 9.0), po = 0.0, passo = ate / 12.0;
	float s = fract(sin(dot(floor(SCREEN_UV * 720.0), vec2(12.9898, 78.233))) * 43758.5453) * passo;
	for (int i = 0; i < 12; i++) {
		vec3 w = olho + d * s - daqui.xyz;
		float w2 = dot(w, w) + 0.03;
		po += foco(dot(w, para) / sqrt(w2)) / (w2 + 0.10);
		s += passo;
	}
	po *= passo * length(d) * poeira * daqui.w;
	if (cega.z > 0.001) {                                   // a luz direto na lente: o clarão e o risco de alto a baixo das câmeras de tubo
		vec2 v = (SCREEN_UV - cega.xy) * vec2(1.0, 0.5625);
		float r2 = length(v);
		float livre = smoothstep(-0.45, -0.10, texture(prof, cega.xy).r * zmax - cega.w);
		float perto = clamp(1.6 / max(cega.w, 0.3), 0.22, 1.0);        // de longe é um ponto com um halo curto; debaixo da câmera toma um pedaço da imagem
		po += livre * cega.z * (3.0 * exp(-r2 * 44.0 / perto) + 0.55 * perto * exp(-r2 * 9.0 / sqrt(perto)) + 0.06 * perto + 0.40 * perto * exp(-abs(v.x) * 170.0) * exp(-abs(v.y) * 2.6));
	}
	ALBEDO = vec3(0.0, clamp(a / 4.0, 0.0, 1.0), clamp(po / 4.0, 0.0, 1.0));
	ALPHA = 0.0;
}
