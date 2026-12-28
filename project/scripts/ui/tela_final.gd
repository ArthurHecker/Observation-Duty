extends Control
## Os três finais da manhã: Transferência, Lavado e Olhos Fechados.

var _d := {}
var _qual := ""
var _mon: MonitorCam
var _let: Letreiro
var _leg: Legenda
var _t := -1.0                              # Olhos Fechados: segundos de escuro
var _dedo := -1.0
var _roda := 0                              # troca quando a cena muda de rumo
var _feitos := {}


func recebe(d: Dictionary) -> void:
	_d = d
	_qual = d.get("final", "transferencia")


func _ready() -> void:
	add_child(Tema.fundo(Color.BLACK))
	_mon = MonitorCam.new()
	_mon.noite = 3
	_mon.visible = false
	add_child(_mon)
	_let = Letreiro.new()
	_let.em(_mon)
	_let.visible = false
	add_child(_let)
	_leg = Legenda.new()
	add_child(_leg)
	resized.connect(_arruma)
	_arruma()
	match _qual:
		"olhos": _olhos()
		"lavado": _lavado()
		_: _transferencia()


func _arruma() -> void:
	var w := minf(size.x, size.y * 16 / 9)
	for n in [_mon, _let]:
		n.size = Vector2(w, w * 9 / 16)
		n.position = (size - n.size) / 2


func _espera(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _camera(c: String, estado: Dictionary, hora: String, titulo := "", data := "24-12-1998") -> void:
	_mon.visible = Placas.existe(c)
	_let.visible = true
	_mon.noite = 1 if c == "casa13" else 3
	_mon.mostra(c)
	_mon.atualiza(estado)
	_let.titulo = titulo if titulo != "" else "CAM %d  %s" % [int(DB.dados.comodos.get(c, {"cam": 1}).cam), tr("CAM_" + c)]
	_let.data = data
	_let.hora = hora
	Sfx.toca("troca_cam", 0.5)


# ── Transferência ──
func _transferencia() -> void:
	var r := _roda
	Sfx.toca("sol_nasce", 0.7)
	_camera("guarita", {"anoms": [], "dia": true, "sol": 0.6}, "06:00:00")
	await _espera(1.2)
	Sfx.fala("ADEMAR_NATAL")
	await _espera(4.5)
	if r != _roda:
		return
	Sfx.laco("dia", 0.55, 1.5)
	_camera("frente", {"anoms": [{"id": "frente_familia", "t": 1.0}, {"id": "frente_van_vazia", "t": 1.0}], "dia": true}, "14:12:36")
	await _espera(6.5)
	Sfx.laco("dia", 0.0, 0.1)
	_mon.chiado_extra = 1.0
	Sfx.toca("chiado", 0.8)
	await _espera(0.7)
	_mon.chiado_extra = 0.0
	Sfx.laco("mic_range", 0.8, 0.5)
	var casa := {"anoms": [{"id": "casa_balanca", "t": 3.0}]}
	_camera("casa13", casa, "03:33", tr("FIM_TRANSF_CAM"), "12-01-1999")
	for k in 65:                                                    # a cadeira balança; no fim ela para e você olha para a câmera
		await _espera(0.1)
		if r != _roda:
			return
		casa.anoms[0].t += 0.1
		if k == 47:
			Sfx.laco("mic_range", 0.0, 0.2)
			casa.anoms = [{"id": "casa_olha", "t": 1.0}]
	_carimbo(tr("FIM_TRANSF"), tr("LEMA"))


# ── Lavado ──
func _lavado() -> void:
	Sfx.laco("mic_limpeza", 1.0, 0.8)
	_camera("guarita", {"anoms": [], "sinal": true}, "05:59:41")
	var s := Tema.rotulo(tr("J_SINAL"), 80, Tema.CLARO, "cam")
	s.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.94), Color.TRANSPARENT, 18, 0, 40))
	add_child(s)
	s.position = (size - s.get_minimum_size()) / 2
	await _espera(6.0)
	s.queue_free()
	Sfx.laco("mic_limpeza", 0.0, 0.8)
	Sfx.laco("dia", 0.55, 1.0)
	var fila := []
	var rota: Array = DB.dados.caminhos.frente.rota.values()[0]
	for i in 6:
		var q := Lavadores.na_rota(rota, 0.13 + i * 0.125, false)
		q["fig"] = "lavador%d" % [0, 1, 2, 3, 4, 1][i]
		q["n"] = i
		q["passo"] = 1.0
		q["fase"] = i * 1.3
		fila.append(q)
	_camera("frente", {"anoms": [{"id": "frente_van_vazia", "t": 1.0}], "dia": true, "atores": fila}, "07:40:18")
	for k in 60:
		await _espera(0.1)
		for i in 6:
			var q := Lavadores.na_rota(rota, maxf(0.0, 0.13 + i * 0.125 - k * 0.0016), false)
			fila[i].x = q.x
			fila[i].y = q.y
			fila[i].z = q.z
			fila[i].rz = q.rz
			fila[i].fase = q.dist * 5.4
	Sfx.laco("dia", 0.0, 1.0)
	_carimbo(tr("FIM_LAV_CAR"), tr("FIM_LAV"))


# ── Olhos Fechados ──
const PASSOS := [[0.0, "chave_cai", "S_CHAVE", 400], [2.5, "", "S_SILENCIO", 0], [6.0, "porta_casa", "S_PORTA_CASA", 0], [14.0, "passos_mato", "S_MATO", 0], [22.0, "batida_vidro", "S_BATIDA", 260], [24.0, "batida_vidro", "S_BATIDA", 320], [26.2, "batida_vidro", "S_BATIDA", 380], [28.4, "batida_vidro", "", 420],
	[30.5, "fala:ADEMAR_ORDEM", "", 0], [37.0, "macaneta", "S_MACANETA", 300], [39.6, "macaneta", "S_MACANETA", 300], [42.3, "fala:ELA_FIM", "", 0], [49.0, "crianca", "S_CRIANCA", 0], [55.0, "respiracao_perto", "S_RESP_PERTO", 60]]


func _olhos() -> void:
	_leg.escuro = true
	DisplayServer.screen_set_keep_on(true)
	_t = 0.0
	_feitos.clear()


func _process(dt: float) -> void:
	if _t < 0.0:
		return
	_t += dt
	for i in PASSOS.size():
		if not _feitos.has(i) and _t >= PASSOS[i][0]:
			_feitos[i] = true
			var p: Array = PASSOS[i]
			if p[1].begins_with("fala:"):
				Sfx.fala(p[1].substr(5))
			elif p[1] != "":
				Sfx.toca(p[1], 1.0)
			if p[2] != "":
				Sfx.legenda_som(p[2])
			if p[3] > 0:
				Settings.vibra(p[3])
	if _dedo >= 0.0:
		_dedo += dt
		if _dedo > 0.08:
			_abriu_os_olhos()
			return
	if _t >= 60.0:
		_t = -1.0
		_amanhece()


func _input(e: InputEvent) -> void:
	if _t < 0.0:
		return
	if e is InputEventScreenTouch or (e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION and e.button_index == MOUSE_BUTTON_LEFT):
		if e.pressed and _t > 3.0:
			_dedo = 0.0
		elif not e.pressed:
			_dedo = -1.0
		get_viewport().set_input_as_handled()


func _notification(o: int) -> void:
	if (o == NOTIFICATION_APPLICATION_PAUSED or o == NOTIFICATION_APPLICATION_FOCUS_OUT) and _t >= 0.0:
		Sfx.para_fala()                                             # uma ligação não pune: recomeça os 60 s
		_t = 0.0
		_feitos.clear()


func _abriu_os_olhos() -> void:
	_t = -1.0
	_dedo = -1.0
	_leg.escuro = false
	Sfx.para_fala()
	Sfx.para_lacos(0.2)
	Settings.vibra(120)
	Profile.d.finais.erase("olhos")
	Profile.junta("finais", "transferencia")
	_qual = "transferencia"
	var t := Fantasma.novo("vidro", 5.0)                            # os olhos se acostumam com o escuro, e ela já estava ali
	add_child(t)
	t.size = Vector2(size.y * 1.35 * t.aspecto(), size.y * 1.35)
	t.position = Vector2((size.x - t.size.x) / 2, -size.y * 0.06)
	t.pivot_offset = t.size * Vector2(0.5, 0.4)
	t.p({"desfaz": 0.10, "ondula": 0.35, "halo": 0.10, "forca": 0.0, "luz": 0.9})
	var mostra := func(q: float) -> void: t.p({"forca": q, "t": q * 4.0})
	create_tween().tween_method(mostra, 0.0, 1.0, 4.2)
	create_tween().tween_property(t, "scale", Vector2.ONE * 1.12, 9.5)
	Sfx.toca("tensao_baixa", 0.8)
	await _espera(4.2)
	Sfx.fala("ELA_FIM")
	await _espera(4.6)
	create_tween().tween_method(mostra, 1.0, 0.0, 1.2)
	await _espera(1.4)
	t.queue_free()
	_transferencia()


func _amanhece() -> void:
	_leg.escuro = false
	DisplayServer.screen_set_keep_on(false)
	Sfx.toca("passarinhos", 0.8)
	Sfx.legenda_som("S_PASSARINHO")
	var luz := Tema.fundo(Color(0.93, 0.90, 0.84, 0.0))
	add_child(luz)
	var tw := create_tween()
	tw.tween_property(luz, "color:a", 1.0, 4.5)
	await tw.finished
	Sfx.toca("tema_fim", 1.0)
	var v := VisorFoto.new()
	v.noite = 4
	add_child(v)
	Tema.cheio(v)
	v.offset_top = 60
	v.offset_bottom = -60
	v.modulate.a = 0.0
	create_tween().tween_property(luz, "color", Color(0.07, 0.065, 0.06, 1.0), 2.5)
	create_tween().tween_property(v, "modulate:a", 1.0, 2.5)
	await _espera(9.0)
	create_tween().tween_property(v, "modulate:a", 0.0, 1.0)
	await _espera(1.0)
	v.visible = false
	luz.visible = false
	for k in 6:                                                     # as cinco fotos caem, uma por uma
		_camera("porao", {"anoms": [{"id": "por_fotos_cairam", "t": 1.0, "passo": k}]}, "06:%02d:12" % (10 + k), "", "24-12-1998")
		if k > 0:
			Sfx.toca("papel", 0.6)
		await _espera(1.3)
	await _espera(1.5)
	_mon.visible = false
	_let.visible = false
	_carimbo(tr("FIM_OLHOS"), tr("FIM_OLHOS_2"))


# ── o carimbo e a saída ──
func _carimbo(a: String, b: String) -> void:
	var veu := Tema.fundo(Color(0, 0, 0, 0.0))                       # escurece a câmera para o texto se ler
	add_child(veu)
	create_tween().tween_property(veu, "color:a", 0.66, 0.9)
	Sfx.laco("mic_range", 0.0, 2.0)
	if _qual != "olhos":
		Sfx.laco("tema_menu", 0.5, 2.0)
		tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.0))
	Sfx.toca("carimbo", 1.0)
	Settings.vibra(80)
	var c := Tema.rotulo(a, 92, Tema.VERM, "velha")
	c.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.35), Color(Tema.VERM, 0.9), 12, 8, 34))
	c.rotation = -0.04
	var l := Tema.rotulo(b, 46, Tema.CLARO, "maq")
	var bs := Tema.linha(24)
	for q in [["B_MENU", func(): Router.vai("menu", {}, 0.8), true], ["M_ARQUIVO", func(): Router.vai("arquivo", {}, 0.8), true], ["M_CREDITOS", func(): Router.vai("creditos", {}, 0.8), false]]:
		var bt := Tema.botao(tr(q[0]), q[1], q[2])
		bt.custom_minimum_size = Vector2(400, 126)
		bs.add_child(bt)
	bs.alignment = BoxContainer.ALIGNMENT_CENTER
	var lst := [c, l]
	var falta: int = 12 - Profile.d.evidencias.size()
	if _qual != "olhos" and falta > 0:
		lst.append(Tema.rotulo(tr("FIM_DICA") % falta, 32, Tema.CINZA))
	elif _qual == "olhos":
		lst.append(Tema.rotulo(tr("FIM_OBRIGADO"), 34, Tema.CINZA, "maq"))
	if not Historia.novos().is_empty():                              # os capítulos que explicam o fim acabaram de abrir
		lst.append(Tema.rotulo(tr("FIM_ARQUIVO"), 34, Tema.CLARO, "maq"))
	lst.append(bs)
	for x in lst:
		if x is Label:
			x.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			x.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var col := Tema.coluna(42, lst)
	add_child(col)
	var arr := func(): col.position = (size - col.size) / 2
	col.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()
	bs.modulate.a = 0.0
	create_tween().tween_property(bs, "modulate:a", 1.0, 1.0).set_delay(1.8)


func volta() -> void:
	if _t < 0.0:
		_roda += 1
		Sfx.para_lacos(0.4)
		Router.vai("menu")
