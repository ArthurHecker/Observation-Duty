class_name Avisos
extends Control
## As tiras de aviso: laudo dos Lavadores, recusas da Central, ferramenta nova. Uma por vez, na faixa que sobra acima da imagem da câmera: nunca em cima dela.

const ESPERA := 6                           # numa fila maior que isso, as mais velhas saem sem aparecer
const TAMS := [30, 28, 26, 24, 22]
## Com a conversa do interfone ou a planta abertas, as tiras esperam.
var segura := false
var faixa := Rect2(360, 10, 1200, 80):      # onde a tira pode ficar
	set(v):
		if faixa != v:
			faixa = v
			_poe_no_lugar()
var _fila := []
var _tira: PanelContainer
var _tl: Label
var _tt: Label
var _t := 0.0
var _dura := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Há uma tira na tela? (o resto que mora na faixa sai da frente)
func mostrando() -> bool:
	return _tira != null


## estilo: "papel" (laudo) | "central" | "novo" | "vermelho"
func poe(tx: String, estilo := "central", dura := 4.5, titulo := "") -> void:
	if _fila.any(func(q): return q[0] == tx) or (_tira != null and _tl.text == tx and _t < _dura - 1.0):      # o mesmo aviso duas vezes não é notícia
		return
	_fila.append([tx, estilo, dura, titulo])
	while _fila.size() > ESPERA:
		_fila.pop_front()
	if _tira == null and not segura:
		_proxima()


func _proxima() -> void:
	var q: Array = _fila.pop_front()
	var papel: bool = q[1] == "papel"
	var cor: Color = {"papel": Tema.PAPEL, "central": Color(0.05, 0.05, 0.055, 0.96), "novo": Color(0.93, 0.93, 0.91), "vermelho": Tema.VERM}[q[1]]
	var st := Tema.caixa(cor, Color(1, 1, 1, 0.2) if not papel else Color(0.6, 0.55, 0.45), 8 if papel else 20, 0 if papel else 2)
	st.content_margin_left = 22
	st.content_margin_right = 22
	st.content_margin_top = 6
	st.content_margin_bottom = 6
	_tira = PanelContainer.new()
	_tira.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tira.add_theme_stylebox_override("panel", st)
	var tinta := Tema.TINTA if papel else (Tema.PRETO if q[1] == "novo" else Tema.CLARO)
	_tt = Tema.rotulo(q[3], 26, tinta, "maqb")
	_tt.visible = q[3] != ""
	_tl = Tema.rotulo(q[0], 30, tinta, "maq" if papel else "uib")
	_tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_tira.add_child(Tema.linha(16, [_tt, _tl]))
	add_child(_tira)
	_t = 0.0
	_dura = float(q[2])
	_tira.modulate.a = 0.0
	_poe_no_lugar()


## A frase inteira tem de caber na faixa: primeiro numa linha, depois em duas, com a letra cada vez menor.
func _poe_no_lugar() -> void:
	if _tira == null:
		return
	var f := _tl.get_theme_font("font")
	var tit := (_tt.get_theme_font("font").get_string_size(_tt.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x + 16.0) if _tt.visible else 0.0
	var larg := maxf(200.0, minf(faixa.size.x, 1240.0) - 46.0 - tit)
	for linhas in [1, 2, 3]:
		for t in TAMS:
			var alt: float = f.get_multiline_string_size(_tl.text, HORIZONTAL_ALIGNMENT_LEFT, larg if linhas > 1 else -1.0, t).y
			var w: float = f.get_string_size(_tl.text, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
			if (linhas == 1 and w <= larg) or (linhas > 1 and alt <= minf(faixa.size.y - 12.0, linhas * f.get_height(t) * 1.02)) or (linhas == 3 and t == TAMS[-1]):
				_tl.add_theme_font_size_override("font_size", t)
				_tl.add_theme_constant_override("line_spacing", -2)
				_tl.autowrap_mode = TextServer.AUTOWRAP_OFF if linhas == 1 else TextServer.AUTOWRAP_WORD_SMART
				_tl.custom_minimum_size.x = 0.0 if linhas == 1 else minf(larg, w / linhas * 1.12 + 20.0)
				_tira.reset_size()
				_centra()
				return


func _centra() -> void:
	_tira.size = _tira.get_combined_minimum_size()
	_tira.position = Vector2(faixa.position.x + (faixa.size.x - _tira.size.x) / 2.0, faixa.position.y + maxf(0.0, (faixa.size.y - _tira.size.y) / 2.0))


func _process(dt: float) -> void:
	visible = not segura
	if segura:
		return
	if _tira == null:
		if not _fila.is_empty():
			_proxima()
		return
	_t += dt
	_centra()                                                          # a altura só fica certa depois que a frase quebra em linhas
	var fim := _dura if _fila.is_empty() else minf(_dura, 3.2)            # com outra esperando, esta fica menos tempo
	_tira.modulate.a = minf(clampf(_t / 0.18, 0.0, 1.0), clampf((fim + 0.35 - _t) / 0.35, 0.0, 1.0))
	if _t >= fim + 0.35:
		_tira.queue_free()
		_tira = null
