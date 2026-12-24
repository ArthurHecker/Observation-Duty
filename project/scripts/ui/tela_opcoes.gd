extends Control
## Opções: som, conforto, idioma. Abre sozinha ou por cima da pausa ({dentro: true}).

var _dentro := false
var _toques := 0


func recebe(d: Dictionary) -> void:
	_dentro = d.get("dentro", false)


func _ready() -> void:
	var f := Tema.fundo(Color(0.035, 0.035, 0.04))
	f.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(f)
	var esq := Tema.coluna(14, [Tema.rotulo(tr("O_SOM"), 44, Tema.CLARO, "velha")])
	for o in [["musica", "O_MUSICA"], ["voz", "O_VOZ"], ["efeitos", "O_EFEITOS"]]:
		var s := HSlider.new()
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = Settings.pega(o[0])
		s.custom_minimum_size = Vector2(430, 90)
		s.focus_mode = Control.FOCUS_NONE
		s.value_changed.connect(func(v): Settings.poe(o[0], v))
		s.drag_ended.connect(func(_m): Sfx.toca("clique", 0.7))
		var l := Tema.rotulo(tr(o[1]), 34)
		l.custom_minimum_size.x = 250
		esq.add_child(Tema.linha(30, [l, s]))
	esq.add_child(_ciclo("O_TAM_LEG", func(): return tr("TAM_%d" % int(Settings.pega("tam_legenda"))), func(): Settings.poe("tam_legenda", (int(Settings.pega("tam_legenda")) + 1) % 3)))
	if not _dentro:
		esq.add_child(_ciclo("O_IDIOMA", func(): return "Português" if TranslationServer.get_locale().begins_with("pt") else "English", func():
			Settings.poe("idioma", "en" if TranslationServer.get_locale().begins_with("pt") else "pt_BR")
			Router.vai("opcoes", {}, 0.15)))
		var ap := Tema.botao(tr("O_APAGAR"), _apagar)
		ap.custom_minimum_size = Vector2(710, 100)
		esq.add_child(ap)
	var dir := Tema.coluna(2, [Tema.rotulo(tr("O_CONFORTO"), 44, Tema.CLARO, "velha")])
	for o in [["sem_piscar", "O_PISCAR"], ["grao_reduzido", "O_GRAO"], ["vibrar", "O_VIBRA"], ["legendas", "O_LEGENDAS"], ["legendas_som", "O_LEG_SOM"], ["video_compativel", "O_VIDEO"]]:
		dir.add_child(Chave.novo(o[0], tr(o[1]), 720))
	var l2 := Tema.linha(130, [esq, dir])
	add_child(l2)
	var v := Tema.botao(tr("B_VOLTAR"), volta)
	v.custom_minimum_size = Vector2(330, 116)
	add_child(v)
	var ver := Tema.rotulo("v" + str(ProjectSettings.get_setting("application/config/version")), 26, Tema.APAGADO)
	ver.mouse_filter = Control.MOUSE_FILTER_STOP
	ver.custom_minimum_size = Vector2(150, 90)
	ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ver.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	ver.gui_input.connect(_toca_versao)
	add_child(ver)
	var arr := func():
		ver.position = size - Vector2(190, 120)
		l2.position = Vector2((size.x - l2.size.x) / 2, (size.y - l2.size.y) / 2 - 30)
		v.position = Vector2((size.x - 330) / 2, size.y - 150)
	l2.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()


func _ciclo(nome: String, valor: Callable, muda: Callable) -> HBoxContainer:
	var l := Tema.rotulo(tr(nome), 34)
	l.custom_minimum_size.x = 370
	var b := Tema.botao(valor.call(), Callable(self, "_nada"))
	b.custom_minimum_size = Vector2(310, 96)
	b.pressed.connect(func():
		muda.call()
		b.text = valor.call())
	return Tema.linha(30, [l, b])


func _toca_versao(e: InputEvent) -> void:                           # cinco toques: contador de quadros
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT):
		return
	_toques += 1
	if _toques >= 5:
		_toques = 0
		Settings.poe("fps", not Settings.pega("fps"))
		Router.medidor(Settings.pega("fps"))
		Sfx.toca("clique", 0.7)


func _nada() -> void:
	pass


func _apagar() -> void:
	var c := Control.new()
	Tema.cheio(c)
	var f := Tema.fundo(Color(0, 0, 0, 0.85))
	f.mouse_filter = Control.MOUSE_FILTER_STOP
	c.add_child(f)
	var s := Tema.botao(tr("B_SIM"), func():
		Profile.apaga()
		Router.vai("menu"), true)
	var n := Tema.botao(tr("B_NAO"), c.queue_free)
	for b in [s, n]:
		b.custom_minimum_size = Vector2(320, 120)
	var li := Tema.linha(30, [s, n])
	li.alignment = BoxContainer.ALIGNMENT_CENTER
	var p := Tema.painel()
	p.add_child(Tema.coluna(40, [Tema.rotulo(tr("O_APAGAR_CERTEZA"), 42, Tema.CLARO, "uib"), li]))
	c.add_child(p)
	p.resized.connect(func(): p.position = (size - p.size) / 2)
	add_child(c)


func volta() -> void:
	if _dentro:
		queue_free()
	else:
		Router.vai("menu")
