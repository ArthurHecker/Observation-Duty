shader_type canvas_item;
// As pálpebras de quem caiu: duas curvas escuras que abrem e fecham.
render_mode unshaded;
uniform float abre : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float b = abre * 1.42 * (1.0 - 0.34 * q.x * q.x);
	float d = abs(q.y - 0.10 * (1.0 - abre));
	COLOR = vec4(0.0, 0.0, 0.0, smoothstep(b - 0.10 - 0.34 * abre, b + 0.02, d) * step(0.0001, 1.0 - step(1.0, abre) * step(d, 0.55)));
}
