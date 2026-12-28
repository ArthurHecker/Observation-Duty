extends Node
## O macaco: toques, arrastos, teclas, pausas e trocas de aba ao acaso no jogo inteiro, para achar o erro que um roteiro certinho não acha.
## Falha se aparecer SCRIPT ERROR na saída (quem olha é tools/run_tests.sh) ou se o jogo ficar preso. Opções: seg=240 semente=1 passo=0.12

const TODAS := ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "E10", "E11", "E12"]
const NOTA := {"letra": "B", "valor": 71, "total": 14, "resolvidas": 11, "erros": 2, "perto": 4}
const HORAS := ["", "00:38", "01:18", "01:44", "02:13", "02:58", "03:31", "03:58", "04:28", "05:28", "05:57", "05:57"]
var r := RandomNumberGenerator.new()
var ate := 240.0
var passo := 0.12
var casa: Control
var telas := {}
var acoes := {}


func _ready() -> void:
	get_window().size = Vector2i(1280, 720)
	r.seed = 1
	for x in OS.get_cmdline_user_args():
		if x.begins_with("seg="):
			ate = float(x.substr(4))
		elif x.begins_with("semente="):
			r.seed = int(x.substr(8))
		elif x.begins_with("passo="):
			passo = float(x.substr(6))
	process_mode = Node.PROCESS_MODE_ALWAYS
	_perfil()
	casa = (load("res://scenes/principal.tscn") as PackedScene).instantiate()
	add_child(casa)
	Router.trocou.connect(func(n): telas[n] = telas.get(n, 0) + 1)
	Engine.time_scale = 4.0
	var t0 := Time.get_ticks_msec()
	var troca := 0.0
	var parado := 0.0
	var ultima := ""
	var pico := 0.0
	while Time.get_ticks_msec() - t0 < ate * 1000.0:
		var agora := (Time.get_ticks_msec() - t0) / 1000.0
		if agora > troca and not Router._indo:
			troca = agora + r.randf_range(8.0, 26.0)
			await _sorteia_tela()
		await _faz()
		pico = maxf(pico, Placas.peso())
		await get_tree().create_timer(passo * r.randf_range(0.3, 1.7), true, false, true).timeout
		var h := "%s %s" % [Router.nome, Router._indo]
		parado = parado + 1.0 if Router._indo and h == ultima else 0.0      # preso no meio de uma troca de tela
		ultima = h
		if parado > 200.0:
			print("FALHA preso indo para ", Router.nome)
			break
	Engine.time_scale = 1.0
	get_tree().paused = false
	print("ok telas abertas: ", telas)
	print("ok ações: ", acoes)
	print("ok imagens das câmeras na memória, no pior momento: %d MB" % int(pico))
	print("resultado: 0 falha(s)" if parado <= 200.0 else "resultado: 1 falha(s)")
	Profile.d = Profile._novo()
	Profile.salva()
	get_tree().quit(0 if parado <= 200.0 else 1)


## Metade das vezes, um perfil com tudo aberto; na outra, um começo de jogo.
func _perfil() -> void:
	Profile.d = Profile._novo()
	if r.randf() < 0.7:
		Profile.d.merge({"noite": 3, "jogadas": 9, "melhor": {"1": {"v": 90, "l": "A"}}, "evidencias": TODAS.duplicate() if r.randf() < 0.6 else TODAS.slice(0, r.randi_range(0, 11)), "fichas": ["coz_geladeira"], "gente": ["NELSON_VIVO"],
			"finais": ["contaminado", "transferencia"], "prologo": true, "tutorial": true, "aviso": true}, true)
	Profile.d.opcoes.idioma = "en" if r.randf() < 0.3 else "pt_BR"
	TranslationServer.set_locale(Profile.d.opcoes.idioma)


func _sorteia_tela() -> void:
	_perfil()
	var n := r.randi_range(1, 3)
	var q: Array = [["jogo", {"noite": n, "semente": r.randi() % 999, "pesadelo": r.randf() < 0.2}], ["jogo", {"noite": n, "semente": r.randi() % 999}], ["jogo", {"noite": 3, "semente": r.randi() % 999}], ["menu", {}], ["noites", {}], ["arquivo", {}], ["opcoes", {}],
		["prologo", {}], ["dia", {"dia": r.randi_range(1, 2)}], ["gameover", {"noite": n, "hora": "03:41"}], ["final", {"final": ["transferencia", "lavado", "olhos"][r.randi() % 3]}],
		["laudo", {"noite": n, "nota": NOTA, "novas": ["E2"], "laudos": [{"hora": "00:12", "comodo": "cozinha", "linha": "LAUDO_coz_geladeira"}]}], ["creditos", {}], ["aviso", {}]][r.randi() % 3 if r.randf() < 0.45 else r.randi_range(3, 13)]
	await Router.vai(q[0], q[1], 0.0 if r.randf() < 0.5 else 0.2)
	if q[0] != "jogo":
		return
	var t := Time.get_ticks_msec()
	while is_instance_valid(Router.atual) and Router.atual.has_method("pronta") and not Router.atual.pronta() and Time.get_ticks_msec() - t < 30000:
		await get_tree().process_frame
	var h: String = HORAS[r.randi() % HORAS.size()]
	if h != "" and is_instance_valid(Router.atual) and Router.nome == "jogo" and Router.atual.sim != null:
		Router.atual.sim.t = maxf(Router.atual.sim.t, Router.atual.sim.hora_s(h))


# ── mãos ──
func _faz() -> void:
	var k := r.randf()
	var tela := get_viewport().get_visible_rect().size
	var p := Vector2(r.randf() * tela.x, r.randf() * tela.y)
	if k < 0.50:
		var bs := []
		_botoes(casa, bs)
		if not bs.is_empty():
			var b: Control = bs[r.randi() % bs.size()]
			p = b.get_global_rect().get_center()
		_conta("botao")
		await _toca(p, 0.0 if r.randf() < 0.7 else r.randf_range(0.2, 2.4))
	elif k < 0.66:
		_conta("ao acaso")
		await _toca(p, 0.0)
	elif k < 0.80:
		_conta("arrasto")
		await _arrasta(p, p + Vector2.from_angle(r.randf() * TAU) * r.randf_range(80, 900))
	elif k < 0.85:
		_conta("pinça")
		await _pinca(p)
	elif k < 0.93:
		_conta("tecla")
		var e := InputEventKey.new()
		e.keycode = [KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_SPACE, KEY_M, KEY_ESCAPE, KEY_ENTER, KEY_G, KEY_P, KEY_1, KEY_4, KEY_F, KEY_Z][r.randi() % 14]
		e.physical_keycode = e.keycode
		for on in [true, false]:
			var e2: InputEventKey = e.duplicate()
			e2.pressed = on
			Input.parse_input_event(e2)
			await get_tree().process_frame
	elif k < 0.96:
		_conta("voltar")
		get_tree().root.propagate_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	else:
		_conta("fora e de volta")
		for o in [[NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED], [NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN, NOTIFICATION_WM_WINDOW_FOCUS_IN]]:
			for x in o:
				get_tree().root.propagate_notification(x)
			await get_tree().process_frame


func _conta(k: String) -> void:
	acoes[k] = acoes.get(k, 0) + 1


func _botoes(n: Node, l: Array) -> void:
	if n is CanvasItem and not n.is_visible_in_tree():
		return
	if (n is BaseButton and not n.disabled) or n is Segure:
		l.append(n)
	for f in n.get_children():
		_botoes(f, l)


func _bt(on: bool, p: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = on
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if on else 0
	e.position = p
	e.global_position = p
	get_viewport().push_input(e, true)


func _toca(p: Vector2, segura: float) -> void:
	_bt(true, p)
	if segura > 0.0:
		await get_tree().create_timer(segura / 4.0, true, false, true).timeout
	else:
		await get_tree().process_frame
	_bt(false, p)


func _arrasta(a: Vector2, b: Vector2) -> void:
	_bt(true, a)
	for i in 5:
		var m := InputEventMouseMotion.new()
		m.position = a.lerp(b, (i + 1) / 5.0)
		m.global_position = m.position
		m.relative = (b - a) / 5.0
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		get_viewport().push_input(m, true)
		await get_tree().process_frame
	_bt(false, b)


func _pinca(p: Vector2) -> void:
	var d := Vector2.from_angle(r.randf() * TAU)
	for on in [true, false]:
		for i in 2:
			var e := InputEventScreenTouch.new()
			e.index = i
			e.pressed = on
			e.position = p + d * (80.0 if on else 300.0) * (1 if i == 0 else -1)
			get_viewport().push_input(e, true)
		if on:
			for k in 4:
				for i in 2:
					var m := InputEventScreenDrag.new()
					m.index = i
					m.position = p + d * lerpf(80.0, 300.0, (k + 1) / 4.0) * (1 if i == 0 else -1)
					get_viewport().push_input(m, true)
				await get_tree().process_frame
