extends Control
## Plantão curto: as quatro noites entre o Vigia 12 e você. Quinze minutos, das três às seis. Não anda a história; paga vales.


func _ready() -> void:
	add_child(Tema.fundo(Color("121110")))
	Sfx.laco("tema_menu", 0.3, 2.0)
	tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.0))
	var tit := Tema.rotulo(tr("K_TIT"), 62, Tema.CLARO, "cam")
	add_child(tit)
	var tx := Tema.texto(tr("K_TXT"), 1400, 31, Tema.CINZA)
	add_child(tx)
	var li := Tema.linha(24, [1, 2, 3, 4].map(func(n): return _cartao(n)))
	add_child(li)
	var v := Tema.botao(tr("B_VOLTAR"), volta, false, 34)
	v.custom_minimum_size = Vector2(260, 104)
	add_child(v)
	var arr := func():
		var s := Tema.seguro(self)
		var larg := minf(size.x - maxf(s.x, s.z) * 2 - 120.0, 1840.0)
		var x := (size.x - larg) / 2
		tit.position = Vector2(x, 44)
		v.position = Vector2(x + larg - 260, 40)
		tx.custom_minimum_size.x = larg - 40.0
		tx.size = Vector2(larg - 40.0, 0)
		tx.position = Vector2(x, 158)
		for c in li.get_children():
			c.custom_minimum_size = Vector2((larg - 72.0) / 4.0, 560)
			for q in c.find_children("*", "Label", true, false):
				if q.autowrap_mode != TextServer.AUTOWRAP_OFF:
					q.custom_minimum_size.x = c.custom_minimum_size.x - 64.0
		li.reset_size()
		li.position = Vector2(x, minf(tx.position.y + tx.get_combined_minimum_size().y + 56.0, size.y - 560 - maxf(s.w, 24.0) - 24.0))
	resized.connect(arr)
	arr.call()
	arr.call_deferred()


func _cartao(n: int) -> Control:
	var q: Dictionary = DB.dados.noites.cobertura[str(n)]
	var aberto := Vales.aberto(Profile.d, n)
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = not aberto
	b.clip_contents = true
	var cor := Tema.CLARO if aberto else Tema.APAGADO
	var vezes := int(Profile.d.cobriu.get(str(n), 0))
	var c := Tema.coluna(16, [Tema.texto(tr("K_DATA_%d" % n), 340, 44, cor, "cam"), Tema.texto(tr("K_CENA_%d" % n), 340, 32, cor, "maq"),
		Tema.rotulo(tr("K_CAMERAS") % DB.dados.noites[str(int(q.noite))].cameras.size(), 28, Tema.CINZA if aberto else Tema.APAGADO),
		Tema.rotulo(tr("K_PAGA") % int(DB.dados.melhorias.vales.cobertura[str(n)]), 28, Tema.CINZA if aberto else Tema.APAGADO)])
	if not aberto:
		c.add_child(Icone.novo("cadeado", 40, Tema.CINZA))
		c.add_child(Tema.texto(tr("K_TRAVA_%d" % n), 340, 28, Tema.CINZA))
	elif vezes > 0:
		c.add_child(Tema.rotulo(tr("K_VEZES_1") if vezes == 1 else tr("K_VEZES_N") % vezes, 28, Tema.CINZA))
	c.position = Vector2(32, 34)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(c)
	var m: Dictionary = Profile.d.melhor.get("k%d" % n, {})
	if not m.is_empty():
		var no := Tema.rotulo(m.l, 130, Tema.VERM, "velha")
		no.rotation = -0.12
		b.add_child(no)
		b.resized.connect(func(): no.position = Vector2(b.size.x - 140, b.size.y - 190))
	b.pressed.connect(func():
		Sfx.toca("clique", 0.5)
		Router.vai("jogo", {"cobertura": n}, 0.8))
	return b


func volta() -> void:
	Router.vai("menu")
