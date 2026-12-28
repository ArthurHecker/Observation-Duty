// O gravador: curva leve da lente, vinheta, grão, linhas, falhas e o chiado.
uniform float t = 0.0;                       // tempo quebrado em passos (quadros da câmera)
uniform float grao = 0.028;
uniform float chiado : hint_range(0.0, 1.0) = 0.0;
uniform float falha : hint_range(0.0, 1.0) = 0.0;
uniform float zoom = 1.0;
uniform float brilho = 1.0;
uniform float fant : hint_range(0.0, 1.0) = 0.0;     // câmera fantasma: a luz esfria
uniform float infra : hint_range(0.0, 1.0) = 0.0;    // a lâmpada infravermelha da própria câmera: tudo num tom só, mais forte no meio
uniform float tubo : hint_range(0.0, 1.0) = 0.0;     // 1 = dentro do tubo do monitor: cantos redondos, e o vidro continua por baixo da imagem

float h21(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }

vec2 curva(vec2 u, out float raio) {
	vec2 c = u * 2.0 - 1.0;
	raio = dot(c, c);
	return c * (1.0 + 0.05 * raio) / 1.05 * 0.5 + 0.5;
}

// A imagem acesa num vidro: soma com o reflexo dele em vez de tampar.
vec4 no_tubo(float s, vec2 u) {
	vec2 c = abs(u * 2.0 - 1.0);
	float m = mix(1.0, 1.0 - smoothstep(0.86, 1.0, pow(c.x, 7.0) + pow(c.y, 7.0)), tubo);
	vec3 cor = mix(mix(mix(vec3(1.0), vec3(0.965, 0.995, 1.0), tubo), vec3(0.80, 1.0, 0.87), infra), vec3(0.80, 0.965, 1.0), fant);
	float limpo = mix(0.96, 0.60, smoothstep(0.80, 1.0, max(c.x, c.y)));          // o reflexo do vidro fica só na beirada: no meio, nada por cima da câmera
	return vec4(cor * s * m, m * mix(1.0, limpo, tubo));
}

float quadro_n() { return mod(floor(t * 14.0), 1021.0); }

// falha de linha: uma faixa escorrega de vez em quando
float escorrega(vec2 uv, float q) {
	float faixa = floor(uv.y * 26.0 + h21(vec2(q, 3.0)) * 26.0);
	float cai = step(1.0 - (0.004 + 0.8 * falha), h21(vec2(faixa, q)));
	return cai * (h21(vec2(faixa, q + 9.0)) - 0.5) * (0.03 + 0.25 * falha);
}

float grava(float s, vec2 uv, float raio, float q) {
	float lin = floor(uv.y * 360.0);
	s *= 1.0 - 0.18 * smoothstep(0.45, 1.9, raio) + infra * 0.12 * exp(-raio * 2.2);
	s += infra * 0.32 * (s - 0.27) * (1.0 - s);                    // a lâmpada da câmera marca o contorno de tudo
	s *= 1.0 - 0.018 * step(1.0, mod(floor(uv.y * 720.0), 2.0));
	vec2 p = floor(uv * vec2(1280.0, 720.0));
	float g = h21(p + vec2(q * 1.7, q * 3.1)) + h21(p + vec2(q * 5.3, q * 0.7)) - 1.0;
	s += g * grao * 1.7;
	if (chiado > 0.0) {
		float n = h21(vec2(floor(uv.x * 320.0) + q * 17.3, floor(lin * 0.5) + q * 7.9));
		float b = smoothstep(0.35, 0.65, sin(uv.y * 5.0 + t * 7.0) * 0.5 + 0.5);
		s = mix(s, 0.10 + 0.42 * n * (0.55 + 0.45 * b), clamp(chiado, 0.0, 1.0));
	}
	return clamp(s, 0.0, 1.0) * brilho;
}
