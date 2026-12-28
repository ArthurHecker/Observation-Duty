extends Control
## Menu: a CAM 0 ao vivo. De vez em quando algo muda nela.

const LARG := 700.0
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
	var guardado := Guarda.le() if Profile.d.prologo else {}           # saiu no meio da noite: ela continua de onde estava
	if not guardado.is_empty():
		var qual: String = tr("M_CURTO") if int(guardado.cobertura) > 0 else tr("NOITE") % int(guardado.noite)
		var vo := Tema.botao("%s · %s · %s" % [tr("M_VOLTAR"), qual, Letreiro.so_hora(guardado.hora)], func(): Router.vai("jogo", {"guardado": guardado}, 0.8), true, 40)
		vo.custom_minimum_size = Vector2(LARG, 112)
		vo.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		c.add_child(vo)
		c.add_child(Tema.texto(tr("M_VOLTAR_NOTA"), LARG, 28, Tema.CINZA))
	var tx: String = tr("M_COMECAR") if not Profile.d.prologo else "%s · %s" % [tr("M_CONTINUAR") if guardado.is_empty() else tr("M_DO_COMECO"), tr("NOITE") % n]
	var ini := Tema.botao(tx, func(): Router.vai("jogo" if Profile.d.prologo else "prologo", {"noite": n}, 0.8), guardado.is_empty(), 42 if guardado.is_empty() else 33)
	c.add_child(ini)
	ini.custom_minimum_size = Vector2(LARG, 122 if guardado.is_empty() else 104)
	ini.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN              # o título em inglês é mais largo que a coluna
	var vales := int(Profile.d.vales)
	for l in [[["M_NOITES", "noites", ""], ["M_CURTO", "cobertura", ""]], [["M_ALMOX", "almoxarifado", "  · %d" % vales if vales > 0 else ""], ["M_ARQUIVO", "arquivo", "  · " + tr("A_NOVO") if not Historia.novos().is_empty() else ""]], [["M_OPCOES", "opcoes", ""]]]:
		var li := Tema.linha(20)
		for q in l:
			var b := Tema.botao(tr(q[0]) + q[2], func(): Router.vai(q[1]), false, 33)
			b.custom_minimum_size = Vector2((LARG - 20.0 * (l.size() - 1)) / l.size(), 116)
			b.clip_text = true                                            # as duas da linha têm a mesma largura: o nome comprido diminui a letra
			var w: float = b.get_theme_font("font").get_string_size(b.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 33).x
			b.add_theme_font_size_override("font_size", mini(33, int(33.0 * (b.custom_minimum_size.x - 78.0) / w)))
			li.add_child(b)
		c.add_child(li)
	add_child(c)
	var cr := Tema.botao(tr("M_CREDITOS"), func(): Router.vai("creditos"), false, 28)
	cr.custom_minimum_size = Vector2(220, 84)
	add_child(cr)
	var arr := func():
		var s := Tema.seguro(self)
		c.position = Vector2(maxf(90.0, s.x + 50), (size.y - c.size.y) / 2)
		var w := 1.22 * maxf(size.x, size.y * 16 / 9)                  # a janela acesa, com você de costas, ocupa o lado livre dos botões
		_mon.size = Vector2(w, w * 9 / 16)
		_mon.position = Vector2(c.position.x + LARG + 20 + (size.x - c.position.x - LARG - 20) * 0.53 - w * 0.555, size.y * 0.5 - w * 9 / 16 * 0.49)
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
