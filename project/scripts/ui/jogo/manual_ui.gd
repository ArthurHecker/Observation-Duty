class_name ManualUI
extends Control
## O Manual do Vigia: livreto datilografado, com o que foi acrescentado e riscado à mão. Duas folhas: as regras e como reportar.

signal fechou


static func novo(noite: int, db: Dados, s: NightSim = null) -> ManualUI:
	var m := ManualUI.new()
	Tema.cheio(m)
	var v := ColorRect.new()
	v.color = Color(0, 0, 0, 0.72)
	Tema.cheio(v)
	v.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: m.fechou.emit())
	m.add_child(v)
	var p := PanelContainer.new()
	var st := Tema.caixa(Tema.PAPEL, Color(0.6, 0.55, 0.45), 14, 1, 54)
	st.shadow_color = Color(0, 0, 0, 0.6)
	st.shadow_size = 30
	p.add_theme_stylebox_override("panel", st)
	var c1 := Tema.coluna(20)
	var c2 := Tema.coluna(20)
	c1.custom_minimum_size.x = 690
	c2.custom_minimum_size.x = 690
	var k := 0
	for r in db.regras:
		if not r.noites.has(str(noite)):
			continue
		var alvo: VBoxContainer = c1 if k < 4 else c2
		k += 1
		var t := Tema.texto("%d. %s" % [int(r.n), tr_s("REGRA_%d" % int(r.n))], 680, 32, Tema.TINTA, "maq")
		if int(r.get("extra", 0)) == noite:
			t.text += " " + tr_s("REGRA_%d_EXTRA" % int(r.n))
		alvo.add_child(t)
		if int(r.get("riscada", 0)) == noite:
			t.modulate.a = 0.55
			t.draw.connect(func(): _risca(t))
			var mao := Tema.rotulo(tr_s("REGRA_2_MAO"), 60, Color(0.10, 0.09, 0.10), "lapis")
			mao.rotation = -0.03
			alvo.add_child(mao)
	var jan := Tema.texto(tr_s("MANUAL_JANELA"), 680, 46, Color(0.10, 0.09, 0.10), "lapis")      # de quem sentou aqui antes
	c2.add_child(jan)
	c2.add_child(Tema.texto(tr_s("MANUAL_PORTAO"), 680, 46, Color(0.10, 0.09, 0.10), "lapis"))
	var regras := Tema.linha(60, [c1, c2])
	var folha := _como_reportar(noite)
	folha.visible = false
	var tit := Tema.coluna(2, [Tema.rotulo(tr_s("MANUAL_TIT"), 50, Tema.TINTA, "velha"), Tema.rotulo(tr_s("MANUAL_SUB"), 24, Color(0.42, 0.37, 0.30), "maq")])
	var esp := Control.new()
	esp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var abas := []
	var folhas := [["MANUAL_REGRAS", regras], ["MANUAL_TIPOS", folha]]
	var hoje: Control = _so_hoje(s) if s != null else null
	if hoje != null:                                               # a folha solta, a lápis, vem por cima
		folhas.push_front(["RN_TIT", hoje])
		regras.visible = false
	for q in folhas:
		var b := _aba(tr_s(q[0]))
		b.pressed.connect(func():
			Sfx.toca("papel", 0.5)
			for z in abas:
				z[1].visible = z[0] == b
				_marca_aba(z[0], z[0] == b))
		abas.append([b, q[1]])
	for i in abas.size():
		_marca_aba(abas[i][0], i == 0)
	p.add_child(Tema.coluna(24, [Tema.linha(18, [tit, esp] + abas.map(func(a): return a[0]))] + folhas.map(func(q): return q[1])))
	m.add_child(p)
	var x := BotaoIc.novo("x", "", Vector2(120, 110), func(): m.fechou.emit())
	m.add_child(x)
	m.resized.connect(func():
		p.reset_size()
		p.reset_size.call_deferred()                                # de novo, já com as frases quebradas na largura certa: senão a folha ficava mais alta depois de virar o celular
		p.position = (m.size - p.size) / 2
		x.position = Vector2(m.size.x - 150, 30))
	p.resized.connect(func(): p.position = (m.size - p.size) / 2)
	m.tree_entered.connect(func(): Legenda.rodape = true)        # quem estiver falando vai para baixo do papel
	m.tree_exiting.connect(func(): Legenda.rodape = false)
	return m


## A folha de hoje: o que vale só nesta noite, a lápis. A quebrada fica riscada.
static func _so_hoje(s: NightSim) -> Control:
	if s.regra.hoje.is_empty():
		return null
	var c := Tema.coluna(26)
	c.custom_minimum_size.x = 1440
	for r in s.regra.hoje:
		var t := Tema.texto(Bilhete.frase(r, s.db), 1420, 60, Color(0.10, 0.09, 0.10), "lapis")
		t.add_theme_constant_override("line_spacing", -8)
		c.add_child(t)
		if Bilhete.jeito(r, s) == "quebrada":
			t.modulate.a = 0.6
			t.draw.connect(func(): _risca(t))
	c.add_child(Tema.texto(tr_s("RN_PE"), 1420, 28, Color(0.42, 0.37, 0.30), "maq"))
	return c


## A folha de reportar: um desenho e uma explicação curta para cada coisa que se pode apontar. O que ainda não vale nesta noite não aparece.
static func _como_reportar(noite: int) -> Control:
	var l := Tema.linha(60, [])
	var itens := [["alfinete", "PONTO"], ["presenca", "ENCARA"], ["invasor", "GENTE"], ["interferencia", "FORA"], ["nada", "NADA"]]
	if noite > 1:
		itens.insert(3, ["fantasma", "FANT"])
		itens.insert(4, ["term", "FRIO"])
	for q in 2:
		var c := Tema.coluna(24)
		c.custom_minimum_size.x = 690
		for t in (itens.slice(0, (itens.size() + 1) / 2) if q == 0 else itens.slice((itens.size() + 1) / 2)):
			var tx := Tema.coluna(2, [Tema.rotulo(tr_s("COMO_" + t[1]), 32, Tema.TINTA, "maqb"), Tema.texto(tr_s("COMO_EXP_" + t[1]), 600, 27, Color(0.30, 0.26, 0.21), "maq")])
			c.add_child(Tema.linha(22, [Icone.novo(t[0], 60, Tema.TINTA), tx]))
		if q == 1:                                                    # de quem sentou aqui antes
			c.add_child(Tema.texto(tr_s("MANUAL_DICA"), 680, 44, Color(0.10, 0.09, 0.10), "lapis"))
		l.add_child(c)
	return l


static func _aba(tx: String) -> Button:
	var b := Toque.new()
	b.text = tx
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 84)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.add_theme_font_override("font", Tema.fonte("maqb"))
	b.add_theme_font_size_override("font_size", 30)
	for k in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(k, Tema.TINTA)
	return b


## A folha aberta tem a aba da cor do papel; a outra fica mais escura, atrás.
static func _marca_aba(b: Button, aberta: bool) -> void:
	for k in ["normal", "hover", "pressed"]:
		var s := Tema.caixa(Color("f6f1e6") if aberta else Color("cfc6b3"), Color(0.45, 0.40, 0.32), 10, 3 if aberta else 1)
		s.content_margin_left = 26
		s.content_margin_right = 26
		b.add_theme_stylebox_override(k, s)


## Risca à mão cada linha do texto, até onde ela realmente vai.
static func _risca(t: Label) -> void:
	var fim := {}
	var alt := float(t.get_line_height())
	for i in t.text.length():
		var r := t.get_character_bounds(i)
		if r.size.x > 0.0:
			var l := floori((r.position.y + r.size.y * 0.5) / alt)
			fim[l] = maxf(fim.get(l, 0.0), r.end.x)
	for l in fim:
		t.draw_line(Vector2(-6, alt * (l + 0.56)), Vector2(fim[l] + 10.0, alt * (l + 0.47)), Color(0.05, 0.05, 0.06), 4.0, true)


static func tr_s(k: String) -> String:
	return TranslationServer.translate(k)
