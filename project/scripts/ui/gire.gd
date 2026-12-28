class_name Gire
extends Control
## "Vire o celular de lado." Aparece com a tela em pé, pausa a noite e some quando a tela deita.
## Funciona mesmo com o jogo pausado: quem pausa é ele. Pausado junto, nunca via a tela voltar, e o aviso ficava preso.


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Tema.cheio(self)
	z_index = 90
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(Tema.fundo())
	var l := Tema.rotulo(tr("GIRE"), 84, Tema.CLARO, "uib")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Tema.cheio(l)
	add_child(l)
	visible = false


func _process(_dt: float) -> void:
	var j := get_window().size
	var em_pe := j.y > j.x * 1.05
	if em_pe and not visible:
		move_to_front()
		if Router.atual != null and Router.atual.has_method("pausa_fora"):
			Router.atual.pausa_fora()
	visible = em_pe
