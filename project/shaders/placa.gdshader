shader_type canvas_item;
// Câmera de um cômodo, desenhada a 14 quadros por segundo numa imagem pequena que depois passa pelo filtro do gravador (cctv.gdshader).
render_mode unshaded, blend_disabled;

#include "res://shaders/placa.gdshaderinc"

void fragment() {
	float gente;
	float s = cena(UV, gente);
	COLOR = vec4(vec3(s), gente);
}
