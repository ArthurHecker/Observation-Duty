extends Control
## Laudo da noite: papel datilografado, linhas dos Lavadores e o carimbo com a nota.

var _d := {}


func recebe(d: Dictionary) -> void:
	_d = d


static func papel(larg: float) -> PanelContainer:
	var p := PanelContainer.new()
	var s := Tema.caixa(Tema.PAPEL, Color(0.62, 0.57, 0.47), 10, 1, 48)
	s.shadow_color = Color(0, 0, 0, 0.55)
	s.shadow_size = 34
	p.add_theme_stylebox_override("panel", s)
	p.custom_minimum_size.x = larg
	return p


func _ready() -> void:
	add_child(Tema.fundo(Color("121110")))
	Sfx.para_lacos(1.0)
	Sfx.laco("tema_menu", 0.25, 3.0)
	tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.0))
	var n: Dictionary = _d.nota
	var p := papel(1000)
	var c := Tema.coluna(8)
	var curto := int(_d.get("cobertura", 0))
	var vales: Dictionary = _d.get("vales", {})
	c.add_child(Tema.rotulo("VÉU · " + (tr("K_LAUDO") % tr("K_DATA_%d" % curto).to_upper() if curto > 0 else tr("L_TIT") % int(_d.noite)), 44, Tema.TINTA, "velha"))
	c.add_child(Tema.rotulo("O.S. 0413/98 · " + tr("J_CASA"), 26, Color(0.42, 0.37, 0.30), "maq"))
	var rol := [["L_TOTAL", "%d" % n.total], ["L_RESOLVIDAS", "%d" % n.resolvidas], ["L_ERROS", "%d" % n.erros], ["L_PERTO", tr("PERTO_%d" % int(n.perto))]]
	if curto == 0:
		rol.append(["L_EVID", "%d" % _d.novas.size()])
		rol.append(["L_DIARIAS", tr("L_DIARIAS_4") if Profile.tem("gente", "LAVADORES_TRES") else "3"])      # a pista está aqui desde a primeira manhã
	var pior := Demora.pior(_d.laudos)
	if not pior.is_empty():
		rol.append(["L_MAIS", "%s (%s)" % [Demora.curto(float(pior.ficou)), tr("COMODO_" + pior.comodo)]])
	if int(_d.get("regras", 0)) > 0:
		rol.append(["L_REGRAS", tr("L_REGRAS_V") % [int(_d.guardadas), int(_d.regras)]])
	for q in rol:
		var pts := tr(q[0]) + " "
		while pts.length() < 33:
			pts += "."
		c.add_child(Tema.rotulo(pts + " " + q[1], 30, Tema.TINTA, "maq"))
	c.add_child(Tema.rotulo(" ", 10))
	c.add_child(Tema.rotulo(tr("L_LINHAS"), 30, Tema.TINTA, "maqb"))
	var sc := ScrollContainer.new()
	sc.custom_minimum_size = Vector2(900, 370 - 42 * maxi(0, rol.size() - 5))
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var ls := Tema.coluna(8)
	for l in _d.laudos:
		ls.add_child(Tema.texto("%s  %s: %s" % [Letreiro.so_hora(l.hora), tr("COMODO_" + l.comodo), EventosJogo.linha_do_laudo(l)], 870, 28, Tema.TINTA, "maq"))
		var dem := Demora.frase(l)
		if dem != "":                                                # quanto tempo aquilo esteve ali
			ls.add_child(Tema.texto(dem, 870, 27, Tema.CANETA, "maqb" if l == pior else "maq"))
	if _d.laudos.is_empty():
		ls.add_child(Tema.rotulo(tr("L_VAZIO"), 28, Tema.TINTA, "maq"))
	sc.add_child(ls)
	c.add_child(sc)
	p.add_child(c)
	add_child(p)
	var car := _carimbo(n.letra)
	add_child(car)
	var lado := Tema.coluna(20)
	lado.custom_minimum_size.x = 520
	lado.alignment = BoxContainer.ALIGNMENT_CENTER
	var falta := 0
	for e in DB.dados.evidencias:
		if curto == 0 and int(e.noite) == int(_d.noite) and not Profile.tem("evidencias", e.id):
			falta += 1
	if falta > 0:
		lado.add_child(Tema.texto(tr("L_FALTA_1" if falta == 1 else "L_FALTA_N") % falta, 520, 32, Tema.CINZA))
	var caps := Historia.novos()
	if curto > 0:
		lado.add_child(Tema.texto(tr("K_FIM"), 520, 32, Tema.CINZA))
	elif not caps.is_empty():
		lado.add_child(Tema.texto(tr("L_CAPITULO") % tr("H_" + caps[-1]), 520, 32, Tema.CLARO))
	if int(vales.get("total", 0)) > 0:                             # o pagamento
		var pg := Tema.painel(Tema.PAPEL, 10, 20)
		pg.add_child(Tema.linha(18, [Icone.novo("vale", 58, Tema.TINTA), Tema.coluna(2, [Tema.rotulo(tr("L_GANHOU") % int(vales.total), 40, Tema.TINTA, "maqb"),
			Tema.texto(tr("L_GANHOU_P" if int(vales.extra) > 0 else "L_GANHOU_V") % [int(vales.turno), int(vales.nota), int(vales.regras)], 400, 21, Color(0.42, 0.37, 0.30), "maq")])]))
		lado.add_child(pg)
	var ir := func():
		if curto > 0:
			Router.vai("cobertura")
		elif int(_d.noite) < 3 and not _d.get("pesadelo", false):
			Router.vai("dia", {"dia": int(_d.noite)}, 0.8)
		else:
			Router.vai("menu")
	var s := Tema.botao(tr("K_OUTRO") if curto > 0 else tr("B_SEGUIR"), ir, true, 40)
	var t := Tema.botao(tr("B_TENTAR"), func(): Router.vai("jogo", {"noite": _d.noite, "pesadelo": _d.get("pesadelo", false), "cobertura": curto}, 0.8))
	var w := Tema.botao(tr("M_ALMOX") + "  · %d" % int(Profile.d.vales), func(): Router.vai("almoxarifado", {"de": "cobertura" if curto > 0 else "menu"}))
	for b in [s, w, t]:
		b.custom_minimum_size = Vector2(520, 112)
		lado.add_child(b)
	add_child(lado)
	var arr := func():
		var tot := p.size.x + 90 + 520
		p.position = Vector2((size.x - tot) / 2, (size.y - p.size.y) / 2)
		lado.position = Vector2(p.position.x + p.size.x + 90, (size.y - lado.size.y) / 2)
		car.position = p.position + Vector2(p.size.x - 214, 22)
	p.resized.connect(arr)
	lado.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()
	car.pivot_offset = Vector2(120, 120)
	car.scale = Vector2(2.6, 2.6)
	car.modulate.a = 0.0
	Sfx.toca("papel", 0.8)
	var tw := create_tween()
	tw.tween_interval(1.1)
	tw.tween_callback(func(): Sfx.toca("carimbo", 1.0); Settings.vibra(60))
	tw.tween_property(car, "modulate:a", 1.0, 0.06)
	tw.parallel().tween_property(car, "scale", Vector2.ONE, 0.10)


func _carimbo(l: String) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(240, 240)
	c.size = Vector2(240, 240)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.rotation = -0.16
	c.draw.connect(func():
		c.draw_arc(Vector2(120, 120), 112, 0, TAU, 80, Color(Tema.VERM, 0.85), 8, true)
		c.draw_arc(Vector2(120, 120), 98, 0, TAU, 80, Color(Tema.VERM, 0.7), 3, true)
		var f := Tema.fonte("velha")
		var w := f.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 150)
		c.draw_string(f, Vector2(120 - w.x / 2, 172), l, HORIZONTAL_ALIGNMENT_LEFT, -1, 150, Color(Tema.VERM, 0.88)))
	return c


func volta() -> void:
	Router.vai("menu")
