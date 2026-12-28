extends Control
## De manhã, a equipe põe as câmeras; à noite, "A pasta": chegada, a mesa, a foto na mão e a troca da foto pela câmera do mesmo quarto.

var _img: TextureRect
var _mat: ShaderMaterial
var _luz := 0.0
var _alvo := 0.0
var _t := 0.0
var _passo := 0
var _visor: VisorFoto
var _botoes: Control
var _dica: Label
var _hora: Label
var _anuncio: Control
var _os: PanelContainer
var _toca: Button
var _seguir: Button
var _mon: MonitorCam
var _let: Letreiro
var _fim := false
var _adianta := false
var _manha: Manha
var _pula: Button                            # só para quem já viu o prólogo


func _ready() -> void:
	add_child(Tema.fundo(Color.BLACK))
	_img = TextureRect.new()
	_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_img.texture = _tex("mesa")
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/guarita.gdshader")
	_mat.set_shader_parameter("escuro", _tex("mesa_escuro"))
	_mat.set_shader_parameter("cor", 1.0 if DB.dados.jogo.get("cor_guarita", true) else 0.0)
	_img.material = _mat
	_img.modulate.a = 0.0
	add_child(_img)
	_hora = Tema.rotulo("21-12-1998  23:50", 40, Tema.CINZA, "cam")
	add_child(_hora)
	_anuncio = Tema.coluna(4, [Tema.rotulo(tr("PRO_ANUNCIO_T"), 34, Tema.CINZA, "velha"), Tema.rotulo(tr("PRO_ANUNCIO"), 27, Color(0.42, 0.42, 0.42), "maq")])      # o recorte dos classificados que a Célia guardou
	for l_ in _anuncio.get_children():
		l_.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_anuncio.modulate.a = 0.0
	add_child(_anuncio)
	_os = preload("res://scripts/ui/tela_laudo.gd").papel(620)
	var l := Tema.texto(tr("OS_TXT"), 645, 29, Tema.TINTA, "maq")
	_os.add_child(Tema.coluna(12, [Tema.rotulo(tr("OS_TIT"), 38, Tema.TINTA, "velha"), l]))
	_os.modulate.a = 0.0
	add_child(_os)
	_toca = Button.new()
	for e in ["normal", "hover", "pressed"]:
		_toca.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	_toca.focus_mode = Control.FOCUS_NONE
	Tema.cheio(_toca)
	_toca.pressed.connect(_abre_foto)
	_toca.visible = false
	add_child(_toca)
	_dica = Tema.rotulo(tr("FOTO_TOQUE"), 38, Tema.CLARO, "uib")
	_dica.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.66), Color(1, 1, 1, 0.25), 26, 2, 22))
	_dica.visible = false
	add_child(_dica)
	_manha = Manha.new()
	add_child(_manha)
	var leg := Legenda.new()
	add_child(leg)
	if Profile.d.prologo:
		_pula = Tema.botao(tr("B_PULAR"), func(): _vai_jogo(), false, 32)
		_pula.custom_minimum_size = Vector2(204, 96)
		add_child(_pula)
		_pula.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	resized.connect(_arruma)
	_arruma()
	_roteiro()


func _tex(n: String) -> Texture2D:
	var p := "res://assets/guarita/" + n + ".webp"
	return load(p) if ResourceLoader.exists(p) else null


func _arruma() -> void:
	var t := Vector2(2400, 1080)
	var k := maxf(size.x / t.x, size.y / t.y)
	_img.size = t * k
	_img.position = (size - _img.size) / 2
	_hora.position = Vector2((size.x - _hora.size.x) / 2, size.y / 2 - 60)
	_anuncio.reset_size()
	_anuncio.position = Vector2((size.x - _anuncio.size.x) / 2, size.y / 2 + 40)
	_os.position = Vector2(size.x * 0.5 - 860, size.y * 0.5 - 250)
	_dica.position = Vector2((size.x - _dica.size.x) / 2, size.y * 0.72)
	if _pula != null:                                                      # no teste das câmeras a hora fica neste canto: o botão desce para não cobrir
		var camera := is_instance_valid(_manha) and not _manha.is_queued_for_deletion() and size.x - minf(size.x, (size.y - Manha.PE) * 16 / 9) < 468
		_pula.position = Vector2(size.x - 234, 184 if camera else 30)


func _espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _fala(id: String) -> void:
	Sfx.fala(id)
	await Sfx.fala_acabou


func _roteiro() -> void:
	await _manha.acabou
	_manha.queue_free()
	_arruma()
	_t = 0.0
	create_tween().tween_property(_anuncio, "modulate:a", 1.0, 1.6).set_delay(1.4)
	Sfx.laco("chuva", 0.5, 0.5)
	Sfx.toca("onibus", 0.8, 1.0, 0.0, 0.4)
	Sfx.toca("passos_rua", 0.8, 1.0, 0.0, 3.4)
	Sfx.toca("portao", 0.8, 1.0, 0.0, 6.6)
	Sfx.toca("porta_guarita", 0.9, 1.0, 0.0, 8.6)
	_toca.visible = true
	var ouviu := false
	while _t < 10.6 and not _adianta:
		if _t > 6.6 and not ouviu:
			ouviu = true
			Sfx.legenda_som("S_PORTAO")
		await get_tree().process_frame
	_toca.visible = false
	if _fim:
		return
	_hora.visible = false
	_anuncio.visible = false
	Sfx.laco("chuva", 0.0, 6.0)
	Sfx.laco("amb_guarita", 0.5, 3.0)
	Sfx.toca("lampada", 0.9)
	_img.modulate.a = 1.0
	_alvo = 1.0
	await _espera(1.6)
	for f in ["PRO_1", "PRO_2"]:
		if _fim:
			return
		await _fala(f)
	if _fim:
		return
	Sfx.toca("papel", 0.7)
	create_tween().tween_property(_os, "modulate:a", 1.0, 0.5)
	await _fala("PRO_3")
	if _fim or _passo > 0:
		return
	_toca.visible = true
	_dica.visible = true


func _abre_foto() -> void:
	if _hora.visible:                                       # ainda no escuro da chegada: um toque adianta
		_adianta = true
		return
	if _passo > 0:
		return
	_passo = 1
	_toca.visible = false
	_dica.visible = false
	Sfx.toca("papel_vira", 0.9)
	create_tween().tween_property(_os, "modulate:a", 0.0, 0.3)
	create_tween().tween_property(_img, "modulate:a", 0.22, 0.6)
	_visor = VisorFoto.new()
	_visor.noite = 1
	_visor.pode_registrar = not Profile.tem("evidencias", "E12")
	_visor.registrou.connect(func():
		Sfx.toca("foto", 0.9)
		Profile.junta("evidencias", "E12")
		_visor.pode_registrar = false)
	add_child(_visor)
	Tema.cheio(_visor)
	_visor.offset_left = 250
	_visor.offset_right = -250
	_visor.offset_top = 26
	_visor.offset_bottom = -26
	_visor.modulate.a = 0.0
	_visor.pivot_offset = size / 2
	var tw := create_tween()
	tw.tween_property(_visor, "modulate:a", 1.0, 0.5)
	_botoes = Control.new()
	Tema.cheio(_botoes)
	_botoes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_botoes)
	var c := Tema.coluna(18, [BotaoIc.novo("zoom", tr("B_ZOOM"), Vector2(170, 140), _visor.amplia), BotaoIc.novo("virar", tr("B_VIRAR"), Vector2(170, 140), _visor.vira)])
	_botoes.add_child(c)
	c.position = Vector2(36, 40)
	var et := PanelContainer.new()                           # a etiqueta que a Véu amarrou na foto
	et.add_theme_stylebox_override("panel", Tema.caixa(Tema.PAPEL, Color(0, 0, 0, 0.25), 8, 1, 14))
	et.add_child(Tema.texto(tr("FOTO_LEG"), 176, 21, Tema.TINTA, "maq"))
	et.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_botoes.add_child(et)
	et.position = Vector2(26, 372)
	et.rotation = -0.045
	_seguir = Tema.botao(tr("B_SEGUIR"), _vira_camera, true, 38)
	_seguir.custom_minimum_size = Vector2(230, 130)
	_botoes.add_child(_seguir)
	_seguir.visible = false
	var arr := func(): _seguir.position = Vector2(size.x - 262, size.y - 170)
	arr.call()
	resized.connect(arr)
	move_child(get_children().filter(func(n): return n is Legenda)[0], -1)
	await _espera(0.8)
	await _fala("PRO_4")
	if _passo != 1:
		return
	_seguir.visible = true
	await _fala("PRO_5")
	await _espera(0.9)
	if _passo == 1:
		Sfx.fala("PRO_6")


## A foto cresce, perde a cor e vira a câmera do mesmo quarto.
func _vira_camera() -> void:
	if _passo != 1:
		return
	_passo = 2
	Sfx.para_fala()
	_botoes.visible = false
	_visor.verso = false
	_visor.mostra(1)
	_mon = MonitorCam.new()
	_mon.noite = 1
	add_child(_mon)
	_mon.mostra("vo", false)
	_mon.atualiza({"anoms": []})
	var w := minf(size.x, size.y * 16 / 9)
	_mon.size = Vector2(w, w * 9 / 16)
	_mon.position = (size - _mon.size) / 2
	_mon.modulate.a = 0.0
	_let = Letreiro.new()
	_let.em(_mon)
	_let.size = _mon.size
	_let.position = _mon.position
	_let.titulo = "CAM %d  %s" % [int(DB.dados.comodos.vo.cam), tr("CAM_vo")]
	_let.data = DB.dados.noites["1"].data
	_let.hora = "00:00:00"
	_let.visible = false
	add_child(_let)
	Sfx.toca("monitor_liga", 0.9)
	var tw := create_tween()
	tw.tween_property(_visor, "scale", Vector2(1.25, 1.25), 1.5).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(_img, "modulate:a", 0.0, 0.8)
	tw.parallel().tween_property(_mon, "modulate:a", 1.0, 0.9).set_delay(0.8)
	Sfx.para_lacos(0.9)                                            # o quarto aparece mudo: um segundo de nada antes de o Ademar falar (já dentro da noite)
	await tw.finished
	_mon._troca = 0.3
	_let.visible = true
	_visor.visible = false
	await _espera(1.3)
	_vai_jogo()


func _vai_jogo() -> void:
	if _fim:
		return
	_fim = true
	_passo = 3
	if is_instance_valid(_manha):
		_manha.para()
		Sfx.laco("dia", 0.0, 0.3)
	Profile.d.prologo = true
	Profile.salva()
	Sfx.para_fala()
	Sfx.laco("chuva", 0.0, 0.5)
	Router.vai("jogo", {"noite": 1}, 0.12)


func _process(dt: float) -> void:
	_t += dt
	_luz = move_toward(_luz, _alvo * (1.0 if fmod(_t, 7.0) > 0.12 else 0.75), dt * 5.0)
	_mat.set_shader_parameter("lampada", _luz)
	_mat.set_shader_parameter("t", _t)
	if _dica.visible:
		_dica.modulate.a = 0.65 + 0.35 * sin(_t * 4.0)


func volta() -> void:
	if Profile.d.prologo:
		_fim = true
		if is_instance_valid(_manha):
			_manha.para()
		Sfx.para_fala()
		Sfx.para_lacos(0.3)
		Router.vai("menu")
