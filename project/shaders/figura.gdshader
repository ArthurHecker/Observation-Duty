shader_type spatial;
// Gente de capa em tempo real dentro da placa: a barra acompanha a perna e o capuz vira para a câmera. A luz está em figura.gdshaderinc.
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/figura.gdshaderinc"

uniform float fase = 0.0;                    // andar
uniform float passo = 0.0;                   // 0 parado, 1 andando
uniform float balanco = 1.0;
uniform float cai = 0.0;                     // caiu: o joelho dobra, o corpo se enrosca e a barra se espalha, para não ficar duro como uma tábua
uniform vec3 cabeca = vec3(0.0, 0.0, 9.0);   // para onde olha: giro, subida (radianos) e a altura do topo da cabeça

vec3 vira(vec3 q, float g, float a) {
	q = vec3(q.x, q.y * cos(a) + q.z * sin(a), q.z * cos(a) - q.y * sin(a));
	return vec3(q.x * cos(g) + q.z * sin(g), q.y, q.z * cos(g) - q.x * sin(g));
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
	if (cai > 0.0) {
		float perna = 1.0 - smoothstep(0.10, 0.95, v.y);
		v.z += cai * (0.26 * sin(clamp(v.y / 0.98, 0.0, 1.0) * 3.14159) + 0.13 * smoothstep(1.15, 1.75, v.y));
		v.x += cai * (0.12 * sin(v.y * 2.6) - 0.20 * perna * step(0.0, v.x));
		v.y += cai * 0.22 * perna;
		v.x *= 1.0 + cai * 0.16 * perna;
	}
	v.x += balanco * 0.004 * sin(TIME * 0.7 + float(INSTANCE_ID)) * smoothstep(0.5, 1.8, v.y);
	VERTEX = v;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
