shader_type spatial;
// A mancha de sombra embaixo de cada figura. Some onde há um móvel na frente.
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;

uniform sampler2D prof : filter_nearest, repeat_disable;
uniform float zmax = 10.0;

void fragment() {
	if (-VERTEX.z > texture(prof, SCREEN_UV).r * zmax + 0.30) discard;
	vec2 c = UV * 2.0 - 1.0;
	ALBEDO = vec3(0.0);
	ALPHA = clamp(exp(-dot(c, c) * 3.2) * 0.78 - 0.03, 0.0, 1.0);
}
