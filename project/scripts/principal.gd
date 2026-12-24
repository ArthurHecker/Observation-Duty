extends Control
## Primeira cena: monta o tema, prepara o roteador e abre o aviso (primeira vez) ou o menu. Também cuida do botão Voltar e da tela em pé.

var _gire: Control


func _ready() -> void:
	theme = Tema.pega()
	Router.raiz = self
	get_tree().quit_on_go_back = false
	_gire = _tela_gire()
	add_child(_gire)
	var v := Video.new()
	add_child(v)
	if Video.modo == "":
		await v.tree_exited
	await _marca()
	Router.vai("menu" if Profile.d.aviso else "aviso", {}, 0.4)


const MARCA := "res://assets/ui/marca.png"


## A marca do estúdio na abertura. Desligada por padrão: precisa de "marca_na_abertura": true em data/game.json e do arquivo MARCA.
func _marca() -> void:
	if not DB.dados.jogo.get("marca_na_abertura", false) or not ResourceLoader.exists(MARCA):
		return
	var t := TextureRect.new()
	t.texture = load(MARCA)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	Tema.cheio(t)
	t.offset_top = 380
	t.offset_bottom = -380
	t.modulate.a = 0.0
	add_child(t)
	var tw := create_tween()
	tw.tween_property(t, "modulate:a", 1.0, 0.6)
	tw.tween_interval(1.4)
	tw.tween_property(t, "modulate:a", 0.0, 0.5)
	await tw.finished
	t.queue_free()


func _tela_gire() -> Control:
	var c := Control.new()
	Tema.cheio(c)
	c.z_index = 90
	c.add_child(Tema.fundo())
	var l := Tema.rotulo(tr("GIRE"), 84, Tema.CLARO, "uib")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	Tema.cheio(l)
	c.add_child(l)
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.visible = false
	return c


func _process(_dt: float) -> void:
	var j := DisplayServer.window_get_size()
	var em_pe := j.y > j.x * 1.05
	if em_pe and not _gire.visible:
		_gire.move_to_front()
		if Router.atual != null and Router.atual.has_method("pausa_fora"):
			Router.atual.pausa_fora()
	_gire.visible = em_pe


func _volta() -> void:
	if Router.atual != null and Router.atual.has_method("volta"):
		Router.atual.volta()


func _notification(o: int) -> void:
	if o == NOTIFICATION_WM_GO_BACK_REQUEST:
		_volta()


func _input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		_volta()
		get_viewport().set_input_as_handled()
