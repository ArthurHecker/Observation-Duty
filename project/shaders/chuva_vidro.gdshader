shader_type canvas_item;
// Vidro da guarita molhado: gotas paradas e gotas que escorrem. Só chove no prólogo: na Noite 1 as gotas vão secando e nas outras o vidro está seco
// (o homem do crachá diz que está chovendo; quem olha a janela vê que não). Cada gota mostra a rua de cabeça para baixo, como uma lente.
// TEXTURE: R = onde há vidro, G = sujeira e marcas de pano, B = respingo mais grosso perto dos caixilhos.
uniform sampler2D fundo : filter_linear, repeat_disable;
uniform sampler2D escuro : filter_linear, repeat_disable;
uniform float lampada : hint_range(0.0, 1.0) = 1.0;
uniform float cor : hint_range(0.0, 1.0) = 1.0;
uniform float t = 0.0;
uniform float gotas : hint_range(0.0, 1.0) = 0.0;

vec3 h33(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xxy + q.yzz) * q.zyx); }

// xy = para onde a gota desvia o olhar, z = quanto ela cobre
vec3 paradas(vec2 uv, float n, float semente) {
	vec2 g = uv * n, id = floor(g);
	vec3 h = h33(id + semente);
	vec2 d = fract(g) - 0.5 - (h.xy - 0.5) * 0.62;
	d.y *= 0.82;
	float vida = fract(t * 0.013 + h.z * 9.0);                 // nasce, engorda e some
	float r = (0.07 + 0.20 * h.x * h.x) * smoothstep(0.0, 0.12, vida) * (1.0 - smoothstep(0.86, 1.0, vida)) * step(1.0 - 0.64 * gotas, h.y);
	float m = r > 0.02 ? 1.0 - smoothstep(r * 0.72, r, length(d)) : 0.0;
	return vec3(d / max(r, 0.02), m);
}

vec3 correm(vec2 uv) {
	float col = floor(uv.x * 17.0);
	vec3 h = h33(vec2(col, 7.0));
	float y = uv.y - t * (0.045 + 0.075 * h.x) * step(0.45, h.z) + h.y * 9.0;
	float ha = step(1.62 - gotas, h.x + 0.2 * h.y);                // colunas que ainda escorrem
	float lin = floor(y / 1.15);
	vec3 k = h33(vec2(col, lin));
	float fy = fract(y / 1.15) * 1.15;
	float x = (fract(uv.x * 17.0) - 0.5) / 17.0 - (k.x - 0.5) * 0.025 - 0.006 * sin(uv.y * 23.0 + k.y * 20.0);
	vec2 d = vec2(x, (fy - 1.04) * 0.72);
	float r = 0.0085 + 0.004 * k.z;
	float m = (1.0 - smoothstep(r * 0.7, r, length(d))) * step(0.40, k.x);
	float rastro = (1.0 - smoothstep(r * 0.2, r * 0.55, abs(x))) * smoothstep(0.55, 1.03, fy) * step(fy, 1.04) * step(0.40, k.x);
	return vec3(d / r, max(m, rastro * 0.30) * ha);
}

void fragment() {
	vec4 mk = texture(TEXTURE, UV);
	vec2 uv = vec2(UV.x * 2.2222, UV.y);                        // em alturas da imagem
	vec3 a = paradas(uv, 34.0, 3.0), b = paradas(uv, 61.0, 17.0), c = correm(uv);
	vec3 g = c.z > max(a.z, b.z) ? c : (a.z > b.z ? a : b);
	float m = g.z * mk.r;
	vec2 olha = clamp(UV + vec2(-g.x * 0.030, -g.y * 0.095), vec2(0.0), vec2(1.0));
	vec3 l = mix(texture(escuro, olha).rgb, texture(fundo, olha).rgb, lampada);
	l = l * (0.80 + 0.55 * smoothstep(-0.2, 0.9, g.y)) + vec3(0.30, 0.27, 0.21) * (1.0 - smoothstep(0.0, 0.42, length(g.xy - vec2(-0.30, -0.42)))) * 0.55;
	float y = dot(l, vec3(0.30, 0.59, 0.11));
	l = mix(vec3(y), l, cor);
	float suj = mk.g * mk.r;
	vec3 po = mix(vec3(0.21), vec3(0.25, 0.22, 0.17), cor) * (0.25 + 0.75 * lampada);
	float al = clamp(m * 0.92 + suj * (1.0 - m), 0.0, 1.0);
	COLOR = vec4(mix(po, l, m / max(m + suj * (1.0 - m), 0.001)), al * COLOR.a);
}
