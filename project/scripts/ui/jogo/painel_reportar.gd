class_name PainelReportar
extends Control
## "O que mudou?": tipo, cômodo, segurar para enviar. A noite continua atrás.

signal enviou(tipo: String, comodo: String)
signal fechou
var sim: NightSim
var tipo := ""
var comodo := ""
var _p: PanelContainer
var _grade: GridContainer
var _bt := {}
var _com: Button
var _lista: HFlowContainer
var _seg: Segure
var _exp: Label


func _ready() -> void:
	Tema.cheio(self)
	var v := ColorRect.new()
	v.color = Color(0, 0, 0, 0.55)
	Tema.cheio(v)
	v.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: fecha())
	add_child(v)
	_p = Tema.painel(Color(0.045, 0.045, 0.05, 0.97), 36, 34)
	var tit := Tema.rotulo(tr("R_TITULO"), 44, Tema.CLARO, "uib")
	_com = Tema.botao("", func(): _escolhe_comodo(not _lista.visible))
	_com.custom_minimum_size = Vector2(430, 84)
	_com.add_theme_font_size_override("font_size", 32)
	var x := BotaoIc.novo("x", "", Vector2(96, 84), fecha)
	var esp := Control.new()
	esp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var top := Tema.linha(22, [tit, esp, _com, x])
	_grade = GridContainer.new()
	_grade.columns = 5
	_grade.add_theme_constant_override("h_separation", 16)
	_grade.add_theme_constant_override("v_separation", 16)
	_lista = HFlowContainer.new()
	_lista.add_theme_constant_override("h_separation", 16)
	_lista.add_theme_constant_override("v_separation", 16)
	_lista.custom_minimum_size = Vector2(1080, 340)
	_lista.visible = false
	_exp = Tema.rotulo(" ", 29, Tema.CINZA)
	_exp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_seg = Segure.novo("", Vector2(1080, 112), 0.7)
	_seg.feito.connect(func(): enviou.emit(tipo, comodo))
	_p.add_child(Tema.coluna(22, [top, _grade, _lista, _exp, _seg]))
	add_child(_p)
	visible = false
	tree_exiting.connect(func(): Legenda.margem = 74.0)


func abre(s: NightSim) -> void:
	sim = s
	comodo = s.camera
	tipo = ""
	for c in _grade.get_children():
		c.queue_free()
	_bt.clear()
	var n := s.tipos.size()
	_grade.columns = 3 if n <= 6 else (4 if n <= 8 else (5 if n <= 10 else (6 if n <= 12 else (5 if n <= 15 else 6))))
	var tot := 1080.0 if n <= 10 else 1236.0                         # de onze tipos em diante, um pouco mais larga; de treze em diante, três linhas
	var alt := 170.0 if n <= 8 else (164.0 if n <= 12 else 138.0)
	var lw := floorf((tot - 16.0 * (_grade.columns - 1)) / _grade.columns)
	_lista.custom_minimum_size.x = tot
	_seg.custom_minimum_size.x = tot
	for t in s.tipos:
		var b := BotaoIc.novo(t, tr("TIPO_" + t), Vector2(lw, alt), func(): _marca(t))
		b.rot.add_theme_font_size_override("font_size", 27)
		_grade.add_child(b)
		_bt[t] = b
	for c in _lista.get_children():
		c.queue_free()
	for c in s.cameras:
		var q := Tema.botao(tr("COMODO_" + c), func():
			comodo = c
			_escolhe_comodo(false)
			_mostra(), false, 32)
		q.custom_minimum_size = Vector2(258, 100)
		_lista.add_child(q)
	_escolhe_comodo(false)
	visible = true
	_mostra()


## Entraram tipos novos com o painel aberto: o que você já tinha marcado continua marcado.
func renova() -> void:
	var t := tipo
	var c := comodo
	abre(sim)
	tipo = t
	comodo = c
	_mostra()


## A lista de cômodos toma o lugar dos tipos.
func _escolhe_comodo(lista: bool) -> void:
	_lista.visible = lista
	_grade.visible = not lista
	_exp.visible = not lista


func _marca(t: String) -> void:
	tipo = t
	_mostra()


func _mostra() -> void:
	for t in _bt:
		_bt[t].aceso = t == tipo
	_com.text = tr("COMODO_" + comodo)
	_exp.text = tr("TIPO_EXP_" + tipo) if tipo != "" else tr("R_ESCOLHA")
	var m := sim.impede(tipo, comodo) if tipo != "" else ""
	_seg.ativo = tipo != "" and m == ""
	_seg.texto({"": tr("R_POLICIA") if tipo == "invasor" else tr("R_SEGURE"), "guarita": tr("R_GUARITA"), "ocupada": tr("R_OCUPADA"), "fila": tr("R_CHEIA"), "repetido": tr("R_IGUAL"), "policia": tr("R_IGUAL")}[m])


func fecha() -> void:
	if visible:
		visible = false
		fechou.emit()


func _process(_dt: float) -> void:
	if not visible:
		return
	_p.reset_size()
	_p.position = Vector2((size.x - _p.size.x) / 2, maxf(100.0, (size.y - _p.size.y) * 0.30))      # mais para cima: a legenda cabe embaixo, e a tira de aviso, no alto
	if tipo != "" and not _seg.preso:
		_mostra()
