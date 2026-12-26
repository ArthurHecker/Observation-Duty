// Da luz da cena ao cinza da câmera: a exposição, a curva e o contraste. A mesma conta de tools/blender/tom.py.
uniform vec4 tom = vec4(1.0, 0.33, 0.88, 1.0);             // exposição, cinza médio, contraste em volta dele, ganho

float revela(float l) {
	float e = clamp(1.0 - exp(-l * tom.x * tom.w), 0.0, 1.0);
	float s = e <= 0.0031308 ? e * 12.92 : 1.055 * pow(max(e, 0.0001), 1.0 / 2.4) - 0.055;
	s = pow(clamp(s * 1.2, 0.0001, 1.0), 0.85);
	s = tom.y + (s - tom.y) * tom.z;
	return 0.07 + 0.86 * s;
}
