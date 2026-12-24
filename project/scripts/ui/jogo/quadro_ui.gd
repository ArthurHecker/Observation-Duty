class_name QuadroUI
extends Control
## Quadro de luz: cinco disjuntores na ordem rabiscada na tampa. No último minuto, com as 12 evidências, "Desligar tudo".

signal fechou
signal desligou
var sim: NightSim
var _bt: Array[Button] = []
var _p: PanelContainer
var _tudo: Segure
var _ordem: Label
var _depois: Label
var _como: Label


func _ready() -> void:
	Tema.cheio(self)
	var v := ColorRect.new()
	v.color = Color(0, 0, 0, 0.66)
	Tema.cheio(v)
	v.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: fechou.emit())
	add_child(v)
	_p = PanelContainer.new()
	_p.add_theme_stylebox_override("panel", Tema.caixa(Color("2a2c2b"), Color("50524f"), 18, 4, 40))
	var tampa := PanelContainer.new()
	tampa.add_theme_stylebox_override("panel", Tema.caixa(Color("393b39"), Color("5c5e5a"), 10, 3, 30))
	_ordem = Tema.rotulo("", 78, Color("d8d6cd"), "lapis")
	_como = Tema.texto(tr("Q_ORDEM"), 400, 28, Color("9a9890"), "ui")
	var vao := Control.new()
	vao.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var doze := Tema.rotulo("12   I I", 46, Color("7d7b73"), "lapis")          # o Doze contou as noites dele: só deu tempo de duas
	doze.rotation = -0.05
	tampa.add_child(Tema.coluna(14, [Tema.rotulo(tr("Q_TIT"), 34, Color("c9c8c1"), "velha"), _ordem, _como, vao, doze]))
	tampa.custom_minimum_size = Vector2(470, 520)
	var ds := Tema.linha(18)
	for i in range(1, 6):
		var b := Button.new()
		b.custom_minimum_size = Vector2(134, 300)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_toca.bind(i))
		b.draw.connect(_desenha.bind(b, i))
		for e in ["normal", "hover", "pressed", "disabled"]:
			b.add_theme_stylebox_override(e, Tema.caixa(Color("161716"), Color("4b4d49"), 12, 3))
		ds.add_child(b)
		_bt.append(b)
	_tudo = Segure.novo(tr("Q_TUDO"), Vector2(742, 150), 2.0)
	_tudo.feito.connect(func(): desligou.emit())
	_depois = Tema.rotulo(tr("Q_CONFIRMA"), 32, Tema.CLARO, "maq")
	_depois.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_p.add_child(Tema.linha(44, [tampa, Tema.coluna(26, [ds, _tudo, _depois])]))
	add_child(_p)
	var x := BotaoIc.novo("x", "", Vector2(120, 110), func(): fechou.emit())
	add_child(x)
	Tema.canto(x, Vector2(120, 110))


func _toca(i: int) -> void:
	if not sim.guarita.queda:
		Sfx.toca("disjuntor_ok", 0.35)
		return
	sim.guarita.disjuntor(sim, i)


func _desenha(b: Button, i: int) -> void:
	var on := not sim.guarita.queda or sim.guarita.ligados.has(i)
	var c := b.size / 2
	b.draw_style_box(Tema.caixa(Color("0c0d0c"), Color("33352f"), 8, 2), Rect2(c.x - 30, 60, 60, 150))
	b.draw_style_box(Tema.caixa(Color("d9d7cf") if on else Color("8c8a83"), Color("5f5d57"), 8, 2), Rect2(c.x - 26, 66 if on else 138, 52, 66))
	b.draw_string(Tema.fonte("maqb"), Vector2(c.x - 13, 268), str(i), HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Color("d9d7cf"))
	b.draw_circle(Vector2(c.x, 32), 10, Color("d8b56a") if on else Color("2c2a26"), true, -1.0, true)


func _process(_dt: float) -> void:
	if sim == null or not visible:
		return
	_ordem.text = " ".join(sim.guarita.ordem.map(func(x): return str(x))) if not sim.guarita.ordem.is_empty() else ""
	_ordem.visible = sim.guarita.queda
	_como.visible = sim.guarita.queda                                  # com a luz ligada não há o que mandar fazer
	for b in _bt:
		b.queue_redraw()
	_tudo.ativo = sim.t_escolha < INF and sim.tem_doze
	_tudo.texto(tr("Q_TUDO") if _tudo.ativo else tr("Q_LACRE"))
	_depois.visible = _tudo.ativo
	_p.reset_size()
	_p.position = (size - _p.size) / 2
