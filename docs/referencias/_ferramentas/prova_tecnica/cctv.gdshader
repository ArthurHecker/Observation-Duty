shader_type canvas_item;
uniform float t = 0.0;
uniform float ganho = 1.2;
uniform float suave = 0.66;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + t) * 43758.5453); }
void fragment() {
	vec2 c = UV * 2.0 - 1.0;
	float r2 = dot(c, c);
	vec2 uv = (c * (1.0 + 0.05 * r2) / 1.05) * 0.5 + 0.5;
	vec3 s = texture(TEXTURE, uv).rgb;
	float l = dot(s, vec3(0.299, 0.587, 0.114));
	l = pow(clamp(l * ganho, 0.0, 1.0), 0.85);
	l = mix(0.33, l, suave); // cinza suave: aproxima o AgX da referencia (1.0 = sem suavizar)
	l = 0.07 + 0.86 * l;
	l += (h(floor(UV * vec2(960.0, 540.0))) - 0.5) * 0.056;
	l *= 1.0 - 0.035 * step(0.5, fract(UV.y * 270.0));
	l *= 1.0 - 0.26 * smoothstep(0.35, 1.9, r2);
	COLOR = vec4(vec3(l), 1.0);
}
