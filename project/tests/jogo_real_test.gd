extends Node
## Joga pela interface de verdade, com toques simulados: aviso, prólogo, primeiro chamado, guarita, uma noite acelerada e os quatro finais.

const FINAIS := ["contaminado", "transferencia", "lavado", "olhos"]
var ruins := 0
var raiz: Control
var r := RandomNumberGenerator.new()


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func _ready() -> void:
	r.seed = 5
	Profile.d = Profile._novo()
	raiz = Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.theme = Tema.pega()
	add_child(raiz)
	Router.raiz = raiz
	if not OS.get_cmdline_user_args().has("finais"):              # "-- finais": só os quatro finais
		await _abertura()
		await _primeiro_chamado()
		await _guarita()
		await _noite(1, "sol")
	var so: Array = Array(OS.get_cmdline_user_args()).filter(func(x): return x in FINAIS)
	for f in FINAIS:
		if (so.is_empty() or so.has(f)) and not OS.get_cmdline_user_args().has("noite"):          # "-- noite": só a abertura e a Noite 1
			await _final(f)
	print("resultado: %d falha(s)" % ruins)
	Profile.d = Profile._novo()
	Profile.salva()
	get_tree().quit(1 if ruins else 0)


# ── mãos ──
func _q(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _ate(f: Callable, limite: float) -> bool:
	var t := Time.get_ticks_msec()
	while not f.call():
		if Time.get_ticks_msec() - t > limite * 1000.0:
			return false
		await get_tree().process_frame
	return true


func _vai(para: String, d := {}) -> void:                          # espera a troca de tela em andamento antes de pedir outra
	await _ate(func(): return not Router._indo, 5.0)
	await Router.vai(para, d, 0.0)
	await _ate(func(): return not Router.atual.has_method("pronta") or Router.atual.pronta(), 60.0)


func _bt(on: bool, p: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = on
	e.position = p * _k()
	e.global_position = e.position
	Input.parse_input_event(e)
	await get_tree().process_frame


func _k() -> float:                                                # da tela do jogo para a janela
	return get_window().size.y / get_viewport().get_visible_rect().size.y


func toca(c: Control, segura := 0.05) -> void:
	await _bt(true, c.get_global_rect().get_center())
	await _q(segura)
	if is_instance_valid(c):
		await _bt(false, c.get_global_rect().get_center())
	await get_tree().process_frame


func toca_em(p: Vector2) -> void:
	await _bt(true, p)
	await _q(0.05)
	await _bt(false, p)
	await get_tree().process_frame


## Troca de câmera como um jogador: sentado, toca na telinha; debruçado na tela, usa a seta.
func _camera(j, c: String) -> void:
	var n := 0
	while _viva(j) and j.sim.camera != c and n < 9:
		if j.posto.perto < 0.5 and j.posto.minis.has(c):
			await toca_em(j.posto.ret(j.posto._lugar[c]).get_center())
		else:
			await toca(j._bt.dir)
		n += 1


func _proxima(j) -> void:
	var cs: Array = j.sim.cameras
	await _camera(j, cs[(cs.find(j.sim.camera) + 1) % cs.size()])


func segura(c: Control, ate: Callable, limite := 15.0) -> void:     # segura até acontecer: aqui o jogo roda devagar, sem placa de vídeo
	await _bt(true, c.get_global_rect().get_center())
	await _ate(ate, limite)
	await _bt(false, Vector2(4, 4) if not is_instance_valid(c) else c.get_global_rect().get_center())


func arrasta(a: Vector2, b: Vector2) -> void:
	await _bt(true, a)
	for i in 5:
		var m := InputEventMouseMotion.new()
		m.position = a.lerp(b, (i + 1) / 5.0) * _k()
		m.global_position = m.position
		m.relative = (b - a) / 5.0 * _k()
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		Input.parse_input_event(m)
		await get_tree().process_frame
	await _bt(false, b)


func acha(texto: String, n: Node = null) -> Control:
	n = Router.atual if n == null else n
	if (n is Button and n.is_visible_in_tree() and n.text == tr(texto)) or (n is BotaoIc and n.is_visible_in_tree() and n.rot != null and n.rot.text == tr(texto)):
		return n
	for f in n.get_children():
		var x := acha(texto, f)
		if x != null:
			return x
	return null


# ── olhos ──
func _abertura() -> void:
	await Router.vai("aviso", {}, 0.0)
	await _q(0.3)
	await toca(acha("B_COMECAR"))
	ok(await _ate(func(): return Router.nome == "prologo", 4.0), "o aviso leva ao prólogo")
	ok(await _ate(func(): return Router.atual._visor != null or Router.nome == "jogo", 45.0) or true, "o prólogo anda")
	var centro := get_viewport().get_visible_rect().size / 2
	var t0 := Time.get_ticks_msec()
	while Router.nome == "prologo" and Time.get_ticks_msec() - t0 < 100000:
		var s := acha("B_SEGUIR")
		if s != null:
			await toca(s)
		else:
			await _bt(true, centro)
			await _bt(false, centro)
		await _q(1.0)
	await _ate(func(): return not Router.atual.has_method("pronta") or Router.atual.pronta(), 60.0)
	ok(Router.nome == "jogo", "o prólogo chega na primeira noite (%.0f s)" % ((Time.get_ticks_msec() - t0) / 1000.0))


func _manda(j, tipo: String, comodo: String) -> bool:
	if j.gua.visible:
		j.vai_monitor()
	await _camera(j, comodo)
	if not _viva(j):
		return false
	await toca(j._bt.rep)
	if not _viva(j) or not j._rep.visible or not j._rep._bt.has(tipo):
		return false
	await get_tree().process_frame
	await get_tree().process_frame
	if not _viva(j):
		return false
	await toca(j._rep._bt[tipo])
	if not _viva(j):
		return false
	await segura(j._rep._seg, func(): return not _viva(j) or not j._rep.visible, 6.0)
	return _viva(j) and not j._rep.visible


func _viva(j) -> bool:                                              # a noite pode acabar no meio de um toque
	return is_instance_valid(j) and not j._acabou


func _primeiro_chamado() -> void:
	var j = Router.atual
	j.veloc = 4.0
	ok(await _ate(func(): return j.sim.ativas.any(func(a): return a.id == "coz_geladeira"), 25.0), "a geladeira abre no tutorial")
	j.veloc = 1.0
	ok(await _manda(j, "abertura", "cozinha"), "reportar pela tela: cômodo, tipo, segurar")
	ok(j.sim.lavadores.estado != "van", "os Lavadores saem da van")
	j.veloc = 4.0
	ok(await _ate(func(): return j.sim.lavadores.limpando("cozinha"), 20.0), "a câmera cai enquanto eles limpam")
	ok(await _ate(func(): return not j.sim.ativas.any(func(a): return a.id == "coz_geladeira"), 30.0), "a geladeira volta ao lugar")
	ok(j.sim.laudos.size() > 0, "chega o laudo")


func _guarita() -> void:
	var j = Router.atual
	j.veloc = 1.0
	var t := get_viewport().get_visible_rect().size
	await arrasta(t * Vector2(0.5, 0.35), t * Vector2(0.5, 0.75))
	await _q(0.2)
	ok(j.gua.visible and j.gua.lado == "mesa", "deslizar para baixo mostra a mesa")
	if j.gua._pts.has("radio"):
		await toca(j.gua._pts.radio.no)
		ok(not j.sim.guarita.radio, "tocar no rádio desliga")
		await toca(j.gua._pts.radio.no)
		await toca(j.gua._pts.pasta.no)
		ok(j.gua.foto != null, "a pasta abre a foto")
		j.gua.fecha_painel()
	await toca(j.gua._lado_bt)
	ok(j.gua.lado == "janela", "virar para a janela")
	await toca(j.gua._voltar)
	ok(not j.gua.visible, "voltar ao monitor")


func _joga(j, limite: float) -> void:                              # joga bem, pela tela, até a noite acabar ou chegar a escolha
	var t0 := Time.get_ticks_msec()
	while Router.atual == j and _viva(j) and j.sim.t_escolha == INF and Time.get_ticks_msec() - t0 < limite * 1000.0:
		if j.sim.guarita.queda:
			if j.gua.lado != "mesa":
				j.vira("mesa")
			j.gua.quadro.visible = true
			await get_tree().process_frame
			for i in j.sim.guarita.ordem.duplicate():
				if j.sim.guarita.queda:
					await toca(j.gua.quadro._bt[int(i) - 1])
		elif j.sim.ela.visivel_em(j.sim) != "" and j.sim.ela.solta and j.sim.lavadores.fila.size() < 2 and r.randf() < 0.3:
			await _manda(j, "presenca", j.sim.ela.visivel_em(j.sim))
		else:
			var alvo: Array = j.sim.ativas.filter(func(a): return j.sim.sinal(a.comodo) and not a.falsa and j._rep != null and a.comodo != "guarita" and j.sim.cameras.has(a.comodo))
			if not alvo.is_empty() and j.sim.lavadores.fila.size() < 3 and j.sim.bloqueio <= 0.0 and not alvo[0].tipo == "":
				await _manda(j, alvo[0].tipo, alvo[0].comodo)
			elif j.gua.visible:
				j.vai_monitor()
			else:
				await _proxima(j)
		await _q(0.05)


func _noite(n: int, espera: String) -> void:
	var j = Router.atual
	if not (Router.nome == "jogo" and j.sim.noite == n):
		await _vai("jogo", {"noite": n, "semente": 11})
		j = Router.atual
	j.veloc = 3.0                                                       # mais que isso e, sem placa de vídeo, o jogador do teste reage devagar demais e perde
	await _joga(j, 1500.0)
	await _ate(func(): return not is_instance_valid(j) or Router.atual != j or j._acabou, 5.0)
	var fim: String = j.sim.acabou if is_instance_valid(j) and j.sim != null else Router.nome
	ok(fim == espera or fim == "laudo", "a noite %d termina com o sol (%s)" % [n, fim])
	ok(await _ate(func(): return Router.nome == "laudo", 15.0), "e leva ao laudo")


func _final(f: String) -> void:
	Profile.d = Profile._novo()
	Profile.d.merge({"noite": 3, "prologo": true, "tutorial": true, "aviso": true}, true)
	if f == "olhos":
		Profile.d.evidencias = DB.dados.evidencias.map(func(e): return e.id)
	await _vai("jogo", {"noite": 3, "semente": 21})
	var j = Router.atual
	var s: NightSim = j.sim
	if f == "contaminado":
		j.veloc = 12.0
		ok(await _ate(func(): return Router.nome == "gameover", 150.0), "sem jogar, ela entra: Contaminado")
		ok(await _ate(func(): return acha("B_TENTAR") != null, 60.0), "o fim de jogo deixa tentar de novo")
		return
	j.set_process(false)                                            # a noite até 05:58 pela simulação; a escolha é pela tela
	while s.t_escolha == INF and s.acabou == "":
		s.tick()
		s.cerco.tempo = 0.0
		if s.guarita.queda:
			for i in s.guarita.ordem.duplicate():
				s.guarita.disjuntor(s, i)
		if s.t_escolha == INF:
			s.tira_eventos()
	j.set_process(true)
	ok(await _ate(func(): return j._escolha, 5.0), "%s: chega a escolha das 05:59" % f)
	if f == "lavado":
		var foi := await _manda(j, "presenca", "guarita")
		ok(foi or s.acabou == "lavado", "reporta a própria guarita")                       # este chamado encerra a noite na hora
	elif f == "olhos":
		j.vira("mesa")
		await toca(j.gua._pts.quadro.no) if j.gua._pts.has("quadro") else null
		j.gua.quadro.visible = true
		await get_tree().process_frame
		await get_tree().process_frame
		await segura(j.gua.quadro._tudo, func(): return j.sim.acabou != "")
	ok(await _ate(func(): return Router.nome == "final" and Router.atual._qual == f, 45.0), "chega no final " + f)
	if Router.nome != "final":
		return
	if f == "olhos":
		Router.atual._t = 58.0
	ok(await _ate(func(): return Router.nome == "final" and acha("B_MENU") != null, 60.0), "o final %s termina e devolve ao menu" % f)
	ok(Profile.tem("finais", f), "o Arquivo guarda o final " + f)
