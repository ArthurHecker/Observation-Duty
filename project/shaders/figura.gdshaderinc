// A luz de quem anda pela câmera em tempo real (Lavadores, Zefa, ladrões): as mesmas lâmpadas do cômodo, e a profundidade da placa
// esconde o que está atrás dos móveis. Sai a luminância linear / 4. Quem inclui escreve o vertex(), que preenche wp, wn e lp.
// Nunca escreva ALPHA aqui: a figura viraria transparente, deixaria de gravar profundidade e o pano de trás apareceria na frente.
uniform sampler2D prof : filter_nearest, repeat_disable;
uniform float zmax = 10.0;
// quem está parado no cômodo (o recorte da pessoa, no canal verde) cobre quem passa atrás. ocz: altura da cabeça na imagem e a distância dela; altura dos pés e a deles.
// Se são vários, ocz.x é −1: o segundo quarto da imagem traz a silhueta de todos, e o terceiro, a distância de cada ponto deles (1 = ocz.y metros). ocz.w = 1: quem reagiu saiu dali, e o lugar dela está vazio
#include "res://shaders/chega.gdshaderinc"
uniform sampler2D oc0 : filter_linear, repeat_disable; uniform sampler2D oc1 : filter_linear, repeat_disable; uniform sampler2D oc2 : filter_linear, repeat_disable;
uniform vec4 ocr0 = vec4(0.0); uniform vec4 ocl0 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 ocz0 = vec4(0.0);
uniform vec4 ocr1 = vec4(0.0); uniform vec4 ocl1 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 ocz1 = vec4(0.0);
uniform vec4 ocr2 = vec4(0.0); uniform vec4 ocl2 = vec4(0.0, 0.0, 0.5, 0.5); uniform vec4 ocz2 = vec4(0.0);
#define NELE(RR, LL, QQ) clamp((QQ - RR.xy) / max(RR.zw - RR.xy, vec2(0.0001)) * 0.5, LL.xy, LL.zw)
#define UM(T, RR, LL, ZZ, QQ) (z > mix(ZZ.y, ZZ.w, clamp((SCREEN_UV.y - ZZ.x) / max(ZZ.z - ZZ.x, 0.001), 0.0, 1.0)) + 0.05 && texture(T, NELE(RR, LL, QQ)).g > 0.5)
#define VARIOS(T, RR, LL, ZZ, QQ) (texture(T, NELE(RR, LL, QQ) + vec2(0.5, 0.0)).g > 0.5 && z > texture(T, NELE(RR, LL, QQ) + vec2(0.0, 0.5)).g * ZZ.y + 0.08 && (ZZ.w < 0.5 || texture(T, NELE(RR, LL, QQ)).g < 0.5))
#define TAMPA(T, RR, LL, ZZ, QQ) (RR.z > RR.x && QQ.x > RR.x && QQ.y > RR.y && QQ.x < RR.z && QQ.y < RR.w && (ZZ.x < -0.5 ? VARIOS(T, RR, LL, ZZ, QQ) : UM(T, RR, LL, ZZ, QQ)))
uniform vec4 lam0 = vec4(0.0); uniform vec4 lam1 = vec4(0.0); uniform vec4 lam2 = vec4(0.0); uniform vec4 lam3 = vec4(0.0);   // xyz posição, w força (grupo da lâmpada principal)
uniform vec4 out0 = vec4(0.0); uniform vec4 out1 = vec4(0.0); uniform vec4 out2 = vec4(0.0);                                  // as outras
uniform vec4 fundo = vec4(0.05, 0.05, 0.02, 0.0);   // luz de ambiente por grupo (amb, lamp, out)
uniform vec4 pesos = vec4(1.0, 1.0, 1.0, 0.0);
uniform float ir = 1.0;
uniform vec3 olho_cam = vec3(0.0);
uniform float claro = 1.0;
uniform float forca = 4.6;                    // acerto visual com o cômodo assado
uniform float costura = 1.0;                 // só os Lavadores têm a boca costurada na máscara
uniform vec4 mao = vec4(0.0);                // a claridade que volta da lanterna de quem anda com uma: onde bate e quanto
uniform float lente = 0.0;                   // a lanterna acesa: o vidro dela brilha
uniform float alma = 0.0;                    // 0 = gente viva; daí para cima falta linha do tubo na imagem dele, até sumir em 1
varying vec3 wp;
varying vec3 wn;
varying vec3 lp;                             // posição no corpo, antes de andar e virar: serve para a costura da boca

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

void fragment() {
	float z = -VERTEX.z;
	float d = texture(prof, SCREEN_UV).r * zmax;
	if (z > d + 0.12 + z * 0.012) discard;
	vec2 q0 = vai_s.x > 0.5 ? de_onde(SCREEN_UV) : SCREEN_UV;
	if (TAMPA(oc0, ocr0, ocl0, ocz0, q0) || TAMPA(oc1, ocr1, ocl1, ocz1, SCREEN_UV) || TAMPA(oc2, ocr2, ocl2, ocz2, SCREEN_UV)) discard;
	if (alma > 0.0) {
		float y = floor(FRAGCOORD.y);
		if (0.5 * fract(sin(dot(vec2(y, floor(TIME * 11.0)), vec2(12.9898, 78.233))) * 43758.5453) + 0.5 * mod(y, 2.0) < alma) discard;
	}
	vec3 n = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 e = vec3(fundo.x, fundo.y, fundo.z) * (0.72 + 0.28 * n.y);
	e.y += lampada(lam0, wp, n) + lampada(lam1, wp, n) + lampada(lam2, wp, n) + lampada(lam3, wp, n);
	e.z += lampada(out0, wp, n) + lampada(out1, wp, n) + lampada(out2, wp, n);
	e.z += lampada(mao, wp, n);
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
	float s = pow(clamp(l * pano * mix(0.45, 1.0, COLOR.g) * claro * forca / 4.0 + 0.0011, 0.0, 1.0), 0.4545);      // r: cor do pano; g: oclusão. O piso evita o corte seco da curva da tela perto do preto
	s += (fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 190.0;                 // a camada guarda 256 tons: sem este grão fino, o escuro de perto sai em degraus
	ALBEDO = vec3(pow(max(s, 0.0), 2.2));
	if (COLOR.r > 0.985) ALBEDO = vec3(mix(0.02, 1.0, lente));                                       // o vidro da lanterna
}
