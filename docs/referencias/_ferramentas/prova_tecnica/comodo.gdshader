shader_type spatial;
render_mode unshaded, cull_disabled;
// cor (cinza) x luz por grupo: R ambiente, G lampada, B outras. Apagar a luz = zerar um numero.
uniform sampler2D cor : filter_linear_mipmap;
uniform sampler2D luz : filter_linear;
uniform vec3 grupos = vec3(0.10, 1.0, 1.0);
uniform float ganho = 3.2;
uniform float infra = 0.0;
varying vec3 vpos;
void vertex() { vpos = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = texture(cor, UV).r; a *= a;
	vec3 l = texture(luz, UV).rgb; l = l * l * 4.0;
	float e = a * dot(l, grupos) * ganho;
	// infravermelho: o refletor fica na camera
	float d = length(vpos);
	float ir = a * max(dot(normalize(NORMAL), normalize(-vpos)), 0.0) * 34.0 / (4.0 + d * d) * mix(0.6, 1.0, min(l.r, 1.0));
	e = mix(e, ir, infra);
	ALBEDO = vec3(1.0 - exp(-e));
}
