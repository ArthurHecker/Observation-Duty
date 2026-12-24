class_name Chave
extends Toque
## Liga/desliga de uma opção, com o nome do lado.

var op := ""


static func novo(chave: String, nome: String, larg := 760.0) -> Chave:
	var c := Chave.new()
	c.op = chave
	c.custom_minimum_size = Vector2(larg, 96)
	c.focus_mode = Control.FOCUS_NONE
	for e in ["normal", "hover", "pressed"]:
		c.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	var l := Tema.rotulo(nome, 34)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Tema.cheio(l)
	c.add_child(l)
	c.pressed.connect(func():
		Settings.poe(chave, not Settings.pega(chave))
		Sfx.toca("clique", 0.5)
		Settings.vibra(30)
		c.queue_redraw())
	return c


func _draw() -> void:
	var on: bool = Settings.pega(op)
	var r := Rect2(size.x - 112, size.y / 2 - 28, 104, 56)
	draw_style_box(Tema.caixa(Color(0.90, 0.89, 0.87) if on else Color(0.13, 0.13, 0.14), Color(1, 1, 1, 0.3), 28, 2), r)
	draw_circle(Vector2(r.end.x - 28 if on else r.position.x + 28, size.y / 2), 20, Tema.PRETO if on else Color(0.65, 0.65, 0.64), true, -1.0, true)
