extends Control


func _ready() -> void:
	add_child(Tema.fundo())
	Sfx.laco("tema_menu", 0.5, 1.0)
	tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.0))
	var t := Tema.texto(tr("C_TXT") % DB.nome(), 1300, 32, Color(0.85, 0.84, 0.82), "maq")
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.position = Vector2((size.x - 1300) / 2, size.y)
	add_child(t)
	resized.connect(func(): t.position.x = (size.x - 1300) / 2)
	await get_tree().process_frame                                  # espera o texto saber a própria altura
	var tw := create_tween()
	var fim := -t.size.y - 60.0
	tw.tween_method(func(y: float): t.position.y = y, size.y * 0.62, fim, (size.y * 0.62 - fim) / 46.0)
	tw.tween_callback(volta)
	var v := Tema.botao(tr("B_VOLTAR"), volta)
	v.custom_minimum_size = Vector2(300, 110)
	v.position = Vector2(size.x - 360, 40)
	resized.connect(func(): v.position = Vector2(size.x - 360, 40))
	add_child(v)


func volta() -> void:
	Router.vai("menu")
