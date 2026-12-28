class_name Sonho
extends Control
## O sonho da Albertina: por que ela passava a noite naquela cadeira, o que ela via e quem anda pela casa agora. São as cenas da casa, uma por frase, na voz dela.
## A noite fica parada enquanto ele dura. Um toque avisa como acordar; o segundo acorda.

signal acabou

const CENAS := [                           # cômodo, aparição, de que aproximação a que aproximação
	["porao", "por_reza_altar", 1.10, 1.45], ["porao", "por_inquilino", 1.35, 1.85], ["porao", "por_corpo_sobe", 1.30, 1.80], ["corredor", "cor_vela_anda", 1.05, 1.35],
	["vo", "vo_duas_cadeiras", 1.25, 1.50], ["vo", "vo_rosa_morta", 1.25, 1.75], ["vo", "vo_ela_sentada", 1.25, 1.80], ["vo", "vo_ela_em_pe", 1.15, 2.10]]
const TROCA := 0.9                         # uma cena entra por cima da outra
static var so := -1                        # só para as fotos: fica parado nesta cena

var _mons: Array[MonitorCam] = []
var _alvo := [Vector2(0.5, 0.5), Vector2(0.5, 0.5)]
var _cena := [-1, -1]
var _ini := [0.0, 0.0]
var _dura := [4.0, 4.0]
var _qual := 0
var _t := 0.0
var _olhos: ShaderMaterial
var _abre := 1.0
var _frase: Label
var _dica: Label
var _toques := 0
var _fim := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var preto := Tema.fundo(Color.BLACK)
	preto.name = "preto"
	preto.visible = false
	add_child(preto)
	for i in 2:
		var m := MonitorCam.new()
		m.noite = 3
		m.visible = false
		add_child(m)
		if m.material_filtro() != null and not Video.simples():
			m.material_filtro().shader = preload("res://shaders/sonho.gdshader")
		_mons.append(m)
	_frase = Tema.rotulo("", 40, Color(0.96, 0.93, 0.86), "maq")
	_frase.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_frase.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_frase.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_frase.add_theme_constant_override("outline_size", 14)
	_frase.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_frase.modulate.a = 0.0
	add_child(_frase)
	var o := ColorRect.new()
	_olhos = ShaderMaterial.new()
	_olhos.shader = preload("res://shaders/palpebra.gdshader")
	o.material = _olhos
	o.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(o)
	o.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dica = Tema.rotulo(tr("J_ACORDAR"), 26, Color(1, 1, 1, 0.55), "maq")
	_dica.visible = false
	add_child(_dica)
	resized.connect(_arruma)
	_arruma()
	_conta()


func _arruma() -> void:
	var w := maxf(size.x, size.y * 16.0 / 9.0)                       # cobre a tela inteira: num sonho não há moldura
	for m in _mons:
		m.size = Vector2(w, w * 9.0 / 16.0)
		m.position = (size - m.size) / 2.0
	_frase.size = Vector2(minf(size.x * 0.84, 1500.0), 190.0)
	_frase.position = Vector2((size.x - _frase.size.x) / 2.0, size.y - 250.0)
	_dica.position = Vector2(size.x / 2.0 - _dica.get_minimum_size().x / 2.0, 46.0)


func _gui_input(e: InputEvent) -> void:
	if (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or (e is InputEventScreenTouch and e.pressed):
		accept_event()
		_toca()


func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo():
		get_viewport().set_input_as_handled()
		_toca()


func _toca() -> void:
	if _t < 1.5:
		return
	_toques += 1
	_dica.visible = true
	if _toques >= 2:
		_acorda()


func _process(dt: float) -> void:
	_t += dt
	_olhos.set_shader_parameter("abre", _abre)
	for i in 2:
		var m := _mons[i]
		if not m.visible:
			continue
		var c: Array = CENAS[_cena[i]]
		var u := clampf((_t - _ini[i]) / _dura[i], 0.0, 1.3)
		m.zoom = lerpf(c[2], c[3], u)
		var f := 0.5 / m.zoom
		m.centro = Vector2(0.5, 0.5).lerp(_alvo[i], smoothstep(0.0, 1.0, minf(u, 1.0)) * 0.9).clamp(Vector2(f, f), Vector2(1.0 - f, 1.0 - f))
		m.atualiza({"anoms": [{"id": c[1], "t": 1.0 + _t - _ini[i], "sem": 3, "n": 900 + i}], "atores": []})
		if i == 1:
			m.modulate.a = clampf(m.modulate.a + (dt if _qual == 1 else -dt) / TROCA, 0.0, 1.0)


## Abre a cena k no monitor de trás e troca os dois.
func _poe(k: int, dura: float) -> void:
	_qual = k % 2
	var m := _mons[_qual]
	var id: String = CENAS[k][1]
	var a: Dictionary = DB.dados.por_id.get(id, {})
	m.noite = 3 if a.is_empty() or a.noites.has(3) else int(a.noites.max())
	m.mostra(CENAS[k][0], false)
	_cena[_qual] = k
	_ini[_qual] = _t
	_dura[_qual] = dura
	_alvo[_qual] = Mira.centro(DB.dados, CENAS[k][0], id, m.noite) if not Mira.onde(DB.dados, CENAS[k][0], id, m.noite).is_empty() else Vector2(0.5, 0.55)
	m.visible = true
	if k == 0:
		m.modulate.a = 1.0
		_mons[1].modulate.a = 0.0


func _palpebra(ate: float, seg: float) -> void:
	var tw := create_tween()
	tw.tween_property(self, "_abre", ate, seg).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tw.finished


func _diz(k: int) -> float:
	_frase.text = tr("SONHO_%d" % k)
	var tw := create_tween()
	tw.tween_property(_frase, "modulate:a", 1.0, 0.5)
	Sfx.toca("v_sonho_%d" % k, 1.0)
	return maxf(3.4, Sfx.dura("v_sonho_%d" % k) + 1.1)


func _cala() -> void:
	create_tween().tween_property(_frase, "modulate:a", 0.0, 0.35)


func _conta() -> void:
	if so >= 0:
		$preto.visible = true
		_poe(so, 4.0)
		_diz(so + 1)
		return
	await _palpebra(0.0, 0.30)
	$preto.visible = true
	Sfx.laco("sonho", 0.7, 2.0)
	await get_tree().create_timer(0.8).timeout
	for k in CENAS.size():
		if _fim:
			return
		var d := _diz(k + 1)
		_poe(k, d + TROCA)
		if k == 0:
			_palpebra(1.0, 1.5)
		await get_tree().create_timer(d - 0.35).timeout
		if _fim:
			return
		_cala()
		await get_tree().create_timer(0.35).timeout
	if _fim:
		return
	await _palpebra(0.0, 0.7)
	for m in _mons:
		m.visible = false
	Sfx.laco("sonho", 0.0, 0.5)
	await get_tree().create_timer(0.7).timeout
	if _fim:
		return
	move_child(_frase, -1)
	_frase.position.y = size.y / 2.0 - 95.0
	await get_tree().create_timer(_diz(CENAS.size() + 1)).timeout
	_acorda()


## Os olhos abrem de volta na guarita. Antes de abrir, quem chamou já pôs a noite no lugar (o sinal vem com a tela toda preta).
func _acorda() -> void:
	if _fim:
		return
	_fim = true
	_dica.visible = false
	Sfx.laco("sonho", 0.0, 0.3)
	Sfx.corta("v_sonho", 0.2)
	if _abre > 0.02:
		await _palpebra(0.0, 0.25)
	_frase.visible = false
	for m in _mons:
		m.visible = false
	$preto.visible = false
	acabou.emit()
	await _palpebra(0.45, 0.5)
	await _palpebra(0.10, 0.22)
	await _palpebra(1.0, 0.7)
	queue_free()
