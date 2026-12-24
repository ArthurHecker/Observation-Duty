extends Control
## Noites já abertas, com a melhor nota e as pistas que faltam.


## Modo de teste: tudo aberto, com atalhos para os dias e os finais. Liga junto com o contador de quadros (Opções, cinco toques na versão),
## e só se "modo_teste" estiver ligado em data/game.json. No arquivo da loja (exportado sem depuração) ele nunca abre.
static func teste() -> bool:
	return DB.dados.jogo.get("modo_teste", false) and Settings.pega("fps") and (OS.is_debug_build() or OS.has_feature("web"))


func _ready() -> void:
	add_child(Tema.fundo())
	Sfx.laco("amb_guarita", 0.4, 1.0)
	var l := Tema.linha(34)
	for n in [1, 2, 3]:
		l.add_child(_cartao(n))
	var col := Tema.coluna(34, [Tema.rotulo(tr("M_NOITES"), 60, Tema.CLARO, "velha"), l])
	if Historia.terminou():
		var pl := Tema.linha(20)
		for n in [1, 2, 3]:
			var m: Dictionary = Profile.d.melhor.get("p%d" % n, {})
			var b := Tema.botao("%s · %s%s" % [tr("PESADELO"), tr("NOITE") % n, "   " + m.l if not m.is_empty() else ""], func(): Router.vai("jogo", {"noite": n, "pesadelo": true}, 0.8), false, 32)
			b.custom_minimum_size = Vector2(500, 110)
			pl.add_child(b)
		col.add_child(Tema.rotulo(tr("PESADELO_EXP"), 28, Tema.CINZA))
		col.add_child(pl)
	if teste():
		var at := Tema.linha(14, [Tema.rotulo(tr("T_TESTE"), 28, Tema.CINZA)])
		for a in [[tr("T_DIA") % 1, "dia", {"dia": 1}], [tr("T_DIA") % 2, "dia", {"dia": 2}], [tr("FIM_NOME_contaminado"), "gameover", {"noite": 1, "hora": "04:26"}],
				[tr("FIM_NOME_transferencia"), "final", {"final": "transferencia"}], [tr("FIM_NOME_lavado"), "final", {"final": "lavado"}], [tr("FIM_NOME_olhos"), "final", {"final": "olhos"}]]:
			var b := Tema.botao(a[0], func(): Router.vai(a[1], a[2], 0.8), false, 28)
			b.custom_minimum_size = Vector2(200, 96)
			at.add_child(b)
		col.add_child(at)
	add_child(col)
	var v := Tema.botao(tr("B_VOLTAR"), volta)
	v.custom_minimum_size = Vector2(300, 110)
	add_child(v)
	var arr := func():
		col.position = Vector2((size.x - col.size.x) / 2, (size.y - col.size.y) / 2)
		v.position = Vector2(size.x - 360, 40)
	col.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()


func _cartao(n: int) -> Control:
	var aberta: bool = n == 1 or (n <= int(Profile.d.noite) and Profile.d.prologo) or teste()
	var b := Button.new()
	b.custom_minimum_size = Vector2(500, 520)
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = not aberta
	b.clip_contents = true
	var falta := 0
	for e in DB.dados.evidencias:
		if int(e.noite) == n and not Profile.tem("evidencias", e.id):
			falta += 1
	var m: Dictionary = Profile.d.melhor.get(str(n), {})
	var cor := Tema.CLARO if aberta else Tema.APAGADO
	var c := Tema.coluna(12, [Tema.rotulo(tr("NOITE") % n, 58, cor, "cam"), Tema.rotulo(tr("NOITE_%d_NOME" % n), 38, cor, "maq"), Tema.rotulo(DB.dados.noites[str(n)].data, 28, Tema.CINZA if aberta else Tema.APAGADO, "cam")])
	c.position = Vector2(38, 34)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(c)
	if aberta:
		if not m.is_empty():
			var no := Tema.rotulo(m.l, 170, Tema.VERM, "velha")
			no.rotation = -0.12
			no.position = Vector2(300, 250)
			b.add_child(no)
		var t := Tema.rotulo(tr("SEM_NOTA") if m.is_empty() else "", 28, Tema.CINZA)
		t.position = Vector2(38, 400)
		b.add_child(t)
		if falta > 0 and not m.is_empty():
			var fa := Tema.texto(tr("L_FALTA_1" if falta == 1 else "L_FALTA_N").split(".")[0] % falta + ".", 250, 26, Tema.CINZA)
			fa.position = Vector2(38, 380)
			b.add_child(fa)
	else:
		var t := Tema.texto(tr("NOITE_FECHADA"), 400, 28, Tema.APAGADO)
		t.position = Vector2(38, 400)
		b.add_child(t)
	b.pressed.connect(func():
		Sfx.toca("clique", 0.5)
		if Profile.d.prologo or n > 1:
			Router.vai("jogo", {"noite": n}, 0.8)
		else:
			Router.vai("prologo", {}, 0.8))
	return b


func volta() -> void:
	Router.vai("menu")
