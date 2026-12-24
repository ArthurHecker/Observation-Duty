extends Control
## Menu: a CAM 0 ao vivo. De vez em quando algo muda nela.

var _mon: MonitorCam
var _t := 0.0
var _muda := 14.0
var _an := {}
var _painel: ColorRect


func _ready() -> void:
	add_child(Tema.fundo())
	_mon = MonitorCam.new()
	_mon.noite = clampi(int(Profile.d.noite), 1, 3)
	add_child(_mon)
	_mon.mostra("guarita" if Placas.existe("guarita") else "vo", false)
	_painel = ColorRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(0, 0, 0, 0.97), Color(0, 0, 0, 0.86), Color(0, 0, 0, 0.0)])
	g.offsets = PackedFloat32Array([0.0, 0.66, 1.0])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	var gr := TextureRect.new()
	gr.texture = gt
	gr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	gr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(gr)
	var c := Tema.coluna(20)
	var tit := Tema.rotulo(DB.nome(), 118, Tema.CLARO, "cam")
	var lema := Tema.rotulo(tr("LEMA"), 38, Tema.CINZA, "maq")
	c.add_child(tit)
	c.add_child(lema)
	if Video.falhou:
		c.add_child(Tema.texto(tr("M_SEM_CAMERA"), 600, 30, Tema.CINZA))
	var esp := Control.new()
	esp.custom_minimum_size.y = 26
	c.add_child(esp)
	var n := clampi(int(Profile.d.noite), 1, 3)
	var tx: String = tr("M_COMECAR") if not Profile.d.prologo else "%s · %s" % [tr("M_CONTINUAR"), tr("NOITE") % n]
	var ini := Tema.botao(tx, func(): Router.vai("jogo" if Profile.d.prologo else "prologo", {"noite": n}, 0.8), true, 42)
	c.add_child(ini)
	for q in [["M_NOITES", "noites"], ["M_ARQUIVO", "arquivo"], ["M_OPCOES", "opcoes"]]:
		var novo: String = "  · " + tr("A_NOVO") if q[1] == "arquivo" and not Historia.novos().is_empty() else ""
		c.add_child(Tema.botao(tr(q[0]) + novo, func(): Router.vai(q[1])))
	for b in c.get_children():
		if b is Button:
			b.custom_minimum_size = Vector2(600, 122)
	add_child(c)
	var cr := Tema.botao(tr("M_CREDITOS"), func(): Router.vai("creditos"), false, 28)
	cr.custom_minimum_size = Vector2(220, 84)
	add_child(cr)
	var arr := func():
		var s := Tema.seguro(self)
		c.position = Vector2(maxf(90.0, s.x + 50), (size.y - c.size.y) / 2)
		var w := 1.22 * maxf(size.x, size.y * 16 / 9)                  # a janela acesa, com você de costas, ocupa o lado livre dos botões
		_mon.size = Vector2(w, w * 9 / 16)
		_mon.position = Vector2(c.position.x + 620 + (size.x - c.position.x - 620) * 0.53 - w * 0.555, size.y * 0.5 - w * 9 / 16 * 0.49)
		gr.size = Vector2(c.position.x + 900, size.y)
		cr.position = Vector2(size.x - s.z - 250, size.y - 114)
	c.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	Sfx.laco("tema_menu", 0.62, 2.0)
	Sfx.laco("amb_guarita", 0.35, 2.0)
	tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.5))


func _process(dt: float) -> void:
	_t += dt
	if _t > _muda:
		if _an.is_empty():
			_an = {"id": ["guarita_outro", "guarita_vazia", "guarita_inclina"].pick_random(), "t": 1.0}
			_muda = _t + randf_range(2.5, 5.0)
			_mon._troca = 0.12
		else:
			_an = {}
			_muda = _t + randf_range(14.0, 28.0)
	_mon.grao_x = 0.5 if Settings.pega("grao_reduzido") else 1.0
	_mon.atualiza({"anoms": [_an] if not _an.is_empty() else [], "falha": 0.0})
