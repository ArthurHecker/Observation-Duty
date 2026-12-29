// As cores da câmera térmica: do azul-preto (frio) ao branco (quente), passando por roxo, laranja e amarelo. v de 0 (8 graus) a 1 (36 graus; num cômodo frio a régua desce).
vec3 ferro(float v) {
	vec3 c = mix(vec3(0.015, 0.015, 0.07), vec3(0.12, 0.03, 0.33), smoothstep(0.0, 0.18, v));
	c = mix(c, vec3(0.43, 0.06, 0.50), smoothstep(0.14, 0.38, v));
	c = mix(c, vec3(0.76, 0.22, 0.36), smoothstep(0.34, 0.56, v));
	c = mix(c, vec3(0.93, 0.48, 0.12), smoothstep(0.54, 0.72, v));
	c = mix(c, vec3(0.99, 0.80, 0.24), smoothstep(0.70, 0.86, v));
	return mix(c, vec3(1.0, 0.99, 0.90), smoothstep(0.85, 1.0, v));
}
