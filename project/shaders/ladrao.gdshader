shader_type spatial;
// Gente com esqueleto: 17 ossos, dois por ponto (UV = quais, COLOR.b = quanto vale o primeiro). As matrizes vêm de view/ladrao.gd.
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/figura.gdshaderinc"

uniform vec4 osso[51];                       // três linhas por osso: da pose neutra para a de agora

void vertex() {
	int a = int(UV.x + 0.5) * 3;
	int b = int(UV.y + 0.5) * 3;
	float w = COLOR.b;
	vec4 v = vec4(VERTEX, 1.0);
	vec4 l0 = mix(osso[b], osso[a], w), l1 = mix(osso[b + 1], osso[a + 1], w), l2 = mix(osso[b + 2], osso[a + 2], w);
	VERTEX = vec3(dot(l0, v), dot(l1, v), dot(l2, v));
	NORMAL = normalize(vec3(dot(l0.xyz, NORMAL), dot(l1.xyz, NORMAL), dot(l2.xyz, NORMAL)));
	lp = vec3(0.0);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
