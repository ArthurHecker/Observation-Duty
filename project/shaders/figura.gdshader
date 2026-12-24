shader_type spatial;
// Gente em tempo real dentro da placa: a luz é calculada com as mesmas lâmpadas do cômodo e a profundidade da placa
// esconde o que está atrás dos móveis. Sai a luminância linear / 4.
// Nunca escreva ALPHA aqui: a figura viraria transparente, deixaria de gravar profundidade e o pano de trás apareceria na frente.
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D prof : filter_nearest, repeat_disable;
uniform float zmax = 10.0;
uniform vec4 lam0 = vec4(0.0); uniform vec4 lam1 = vec4(0.0); uniform vec4 lam2 = vec4(0.0); uniform vec4 lam3 = vec4(0.0);   // xyz posição, w força (grupo da lâmpada principal)
uniform vec4 out0 = vec4(0.0); uniform vec4 out1 = vec4(0.0); uniform vec4 out2 = vec4(0.0);                                  // as outras
uniform vec4 fundo = vec4(0.05, 0.05, 0.02, 0.0);   // luz de ambiente por grupo (amb, lamp, out)
uniform vec4 pesos = vec4(1.0, 1.0, 1.0, 0.0);
uniform float ir = 1.0;
uniform vec3 olho_cam = vec3(0.0);
uniform float claro = 1.0;
uniform float forca = 4.6;                    // acerto visual com o cômodo assado
uniform float fase = 0.0;                    // andar
uniform float passo = 0.0;                   // 0 parado, 1 andando
uniform float balanco = 1.0;
uniform float costura = 1.0;                 // só os Lavadores têm a boca costurada na máscara
uniform vec3 cabeca = vec3(0.0, 0.0, 9.0);   // para onde olha: giro, subida (radianos) e a altura do topo da cabeça
varying vec3 wp;
varying vec3 wn;
varying vec3 lp;                             // posição no corpo, antes de andar e virar: serve para a costura da boca

vec3 vira(vec3 q, float g, float a) {
	q = vec3(q.x, q.y * cos(a) + q.z * sin(a), q.z * cos(a) - q.y * sin(a));
	return vec3(q.x * cos(g) + q.z * sin(g), q.y, q.z * cos(g) - q.x * sin(g));
}

// O pano grosso espalha a luz: a passagem do claro para o escuro é longa, sem corte.
float pano_luz(float c) {
	float m = clamp(c * 0.5 + 0.5, 0.0, 1.0);
	return m * m * (0.45 + 0.55 * m);
}

// Quanto uma lâmpada clareia este ponto. Força zero = não há lâmpada.
float lampada(vec4 l, vec3 p, vec3 n) {
	vec3 q = l.xyz - p;
	float r2 = max(dot(q, q), 0.05);
	return l.w * pano_luz(dot(n, q) / sqrt(r2)) / r2;
}

void vertex() {
	vec3 v = VERTEX;
	lp = vec3(v.x, v.y - cabeca.z, v.z);
	float w = smoothstep(cabeca.z - 0.46, cabeca.z - 0.27, v.y);                 // o pano do capuz torce aos poucos, do ombro para cima
	if (w > 0.0 && abs(cabeca.x) + abs(cabeca.y) > 0.001) {
		vec3 eixo = vec3(0.0, cabeca.z - 0.30, 0.03);
		v = eixo + vira(v - eixo, cabeca.x * w, cabeca.y * w);
		NORMAL = vira(NORMAL, cabeca.x * w, cabeca.y * w);
	}
	float baixo = 1.0 - smoothstep(0.0, 1.05, v.y);
	float cima = smoothstep(0.0, 0.4, v.y);
	v.z += passo * baixo * 0.085 * sin(fase + v.x * 7.0) * cima;                 // a barra acompanha a perna
	v.x += passo * 0.012 * sin(fase) * smoothstep(0.2, 1.7, v.y);
	v.y += passo * 0.012 * abs(sin(fase));
	v.x += balanco * 0.004 * sin(TIME * 0.7 + float(INSTANCE_ID)) * smoothstep(0.5, 1.8, v.y);
	VERTEX = v;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float z = -VERTEX.z;
	float d = texture(prof, SCREEN_UV).r * zmax;
	if (z > d + 0.12 + z * 0.012) discard;
	vec3 n = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 e = vec3(fundo.x, fundo.y, fundo.z) * (0.72 + 0.28 * n.y);
	e.y += lampada(lam0, wp, n) + lampada(lam1, wp, n) + lampada(lam2, wp, n) + lampada(lam3, wp, n);
	e.z += lampada(out0, wp, n) + lampada(out1, wp, n) + lampada(out2, wp, n);
	vec3 k = olho_cam - wp; float k2 = max(dot(k, k), 0.09);
	float l = dot(e, pesos.xyz) + pesos.w * ir * (0.15 + 0.85 * max(dot(n, k) / sqrt(k2), 0.0)) / k2;
	float pano = pow(COLOR.r, 0.95);
	float borda = 1.0 - clamp(dot(n, k) / sqrt(k2), 0.0, 1.0);
	l *= 0.86 + 0.75 * borda * borda * borda;                                                      // a lã clareia na contraluz: desenha a silhueta
	l = 0.34 * pow(max(l, 0.0) / 0.34, 0.62);                                                    // o mesmo alívio de sombra que a placa ganhou no empacotamento
	if (costura > 0.5 && COLOR.r > 0.42 && lp.z > 0.10) {                                                          // máscara: a boca costurada
		float bx = abs(lp.x) / 0.036;
		float by = lp.y + 0.225;
		float risco = (1.0 - smoothstep(0.0022, 0.0050, abs(by))) * step(bx, 1.0);
		float ponto = (1.0 - smoothstep(0.0012, 0.0030, abs(mod(lp.x + 0.006, 0.012) - 0.006))) * (1.0 - smoothstep(0.009, 0.013, abs(by))) * step(bx, 0.95);
		pano *= 1.0 - 0.80 * max(risco, ponto);
	}
	ALBEDO = vec3(clamp(l * pano * mix(0.45, 1.0, COLOR.g) * claro * forca / 4.0, 0.0, 1.0));      // r: cor do pano; g: oclusão
}
