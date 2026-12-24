extends Control
## Primeira abertura: do que se trata e o conforto na mesma tela.


func _ready() -> void:
	add_child(Tema.fundo())
	var idi := Tema.botao("English" if TranslationServer.get_locale().begins_with("pt") else "Português", func():
		Settings.poe("idioma", "en" if TranslationServer.get_locale().begins_with("pt") else "pt_BR")
		Router.vai("aviso", {}, 0.2))
	idi.custom_minimum_size = Vector2(300, 96)
	add_child(idi)
	var esq := Tema.coluna(30, [Tema.rotulo(tr("AVISO_TIT"), 66, Tema.CLARO, "velha"), Tema.texto(tr("AVISO_TXT"), 760, 38, Color(0.82, 0.81, 0.79)), Tema.rotulo(tr("M_FONES"), 32, Tema.CINZA)])
	var b := Tema.botao(tr("B_COMECAR"), func():
		Profile.d.aviso = true
		Profile.salva()
		Router.vai("prologo" if not Profile.d.prologo else "menu", {}, 0.8), true, 42)
	b.custom_minimum_size = Vector2(760, 130)
	esq.add_child(b)
	var dir := Tema.coluna(6)
	for o in [["sem_piscar", "O_PISCAR"], ["grao_reduzido", "O_GRAO"], ["vibrar", "O_VIBRA"], ["legendas", "O_LEGENDAS"], ["legendas_som", "O_LEG_SOM"]]:
		dir.add_child(Chave.novo(o[0], tr(o[1]), 700))
	var l := Tema.linha(110, [esq, dir])
	esq.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(l)
	var arr := func():
		l.position = (size - l.size) / 2
		idi.position = Vector2(size.x - 340, 34)
	l.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()
