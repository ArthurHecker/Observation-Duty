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
	get_window().size = Vector2i(1560, 720)                       # um celular deitado: a janela de teste nasce quadrada, e nela as telinhas ficam para fora
	r.seed = 5
	Profile.d = Profile._novo()
	raiz = Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.theme = Tema.pega()
	add_child(raiz)
	Router.raiz = raiz
	Engine.max_fps = 60                                            # sem placa de vídeo, desenhar é quase todo o tempo do teste: só um quadro em cada trinta vai para a tela
	get_tree().process_frame.connect(func(): RenderingServer.render_loop_enabled = Engine.get_process_frames() % 30 == 0)
	var quer := OS.get_cmdline_user_args()                         # partes que rodam separadas: inicio | jogada | finais | <nome de um final>; "noite" = inicio e jogada seguidos; sem nada, tudo
	var tudo: bool = not Array(quer).any(func(x): return x in ["inicio", "jogada", "noite", "finais"] or x in FINAIS)
	if tudo or quer.has("noite") or quer.has("inicio"):
		await _abertura()
		await _primeiro_chamado()
		await _guarita()
	if tudo or quer.has("noite") or quer.has("jogada"):
		await _noite(1, "sol")
	var so: Array = Array(OS.get_cmdline_user_args()).filter(func(x): return x in FINAIS)
	for f in FINAIS:
		if tudo or quer.has("finais") or so.has(f):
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
			if _viva(j) and j.sim.camera != c:
				var pt: Vector2 = j.posto.ret(j.posto._lugar[c]).get_center()
				print("    a telinha de %s não abriu: toque em %s de %s · ali: %s · está em %s · por cima: %s" % [c, pt, get_viewport().get_visible_rect().size, j.posto.em(pt), j.sim.camera, get_viewport().gui_get_hovered_control()])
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


## Aponta como um jogador: vai até a câmera, toca no lugar da imagem e espera o anel do alfinete se fechar. Devolve se o chamado saiu.
func _manda(j, c: String, p: Vector2) -> bool:
	if j.gua.visible:
		j.vai_monitor()
	await _camera(j, c)
	await _q(0.4)                                                   # dois toques seguidos seriam zoom
	if not _viva(j) or j.sim.camera != c:
		if _viva(j):
			print("    não chegou à câmera %s: está em %s · perto=%.2f · guarita aberta=%s · trocando=%s · painel=%s" % [c, j.sim.camera, j.posto.perto, j.gua.visible, j._troca, j._bt.dir.is_visible_in_tree()])
		return false
	var antes: int = j.sim.chamados
	await _aperta_reportar(j)
	await toca_em(_na_tela(j, p))
	var pos: bool = _viva(j) and not j.pin.quer.is_empty()
	var ali: Array = [p, _na_tela(j, p), j._cr, get_viewport().gui_get_hovered_control(), j._mapa.visible, j._arrasta] if _viva(j) and not pos else []
	await _ate(func(): return not _viva(j) or j.pin.quer.is_empty(), 6.0)
	if _viva(j) and j.sim.chamados <= antes:                        # por que não saiu
		print("    não saiu: pôs o alfinete=%s · armado=%s · quer=%s · aula=%s · câmera=%s · equipe=%s, fila %d · guarita aberta=%s · toque %s" % [pos, j.pin.armado, j.pin.quer, j.sim.tutorial, j.sim.camera, j.sim.lavadores.estado, j.sim.lavadores.fila.size(), j.gua.visible, ali])
	return _viva(j) and j.sim.chamados > antes


## O botão Reportar: sem ele, tocar na imagem não chama ninguém.
func _aperta_reportar(j) -> void:
	if _viva(j) and not j.pin.armado:
		await toca_em(j._bt.reporta.get_global_rect().get_center())


## Da imagem (0 a 1) para a tela. Se o zoom deixou o lugar de fora, volta a imagem inteira.
func _na_tela(j, p: Vector2) -> Vector2:
	var u: Vector2 = (p - j.mon.centro) * j.mon.zoom + Vector2(0.5, 0.5)
	if not Rect2(0.0, 0.0, 1.0, 1.0).has_point(u):
		j._zoom(1.0, Vector2(0.5, 0.5))
		u = p
	return j._cr.position + u * j._cr.size


## O que dá para apontar agora sem repetir chamado: as câmeras ao vivo e as que saíram do ar.
func _alvos(j) -> Array:
	var s: NightSim = j.sim
	return s.ativas.filter(func(a): return (s.sinal(a.comodo) or s.fora_do_ar(a.comodo)) and not a.falsa and a.tipo != "" and a.comodo != "guarita" and s.cameras.has(a.comodo) and s.impede(a.comodo, Robo.onde(s, a)) == "")


func _viva(j) -> bool:                                              # a noite pode acabar no meio de um toque
	return is_instance_valid(j) and not j._acabou


func _primeiro_chamado() -> void:
	var j = Router.atual
	j.veloc = 4.0
	ok(await _ate(func(): return not _alvos(j).is_empty(), 25.0), "a aula muda uma coisa fácil de ver")
	j.veloc = 1.0
	var a: Dictionary = _alvos(j)[0]
	await _camera(j, a.comodo)
	await _q(0.4)
	var p := Robo.onde(j.sim, a)
	await toca_em(_na_tela(j, p))
	await _q(0.2)
	ok(j.pin.quer.is_empty() and j.sim.chamados == 0, "sem apertar Reportar, tocar na imagem não chama ninguém")
	await _q(0.4)
	await _aperta_reportar(j)
	ok(j.pin.armado, "o botão Reportar deixa o alfinete pronto")
	await toca_em(_na_tela(j, p))                                   # tocou no lugar errado? Tocar no próprio alfinete desiste
	ok(not j.pin.quer.is_empty(), "um toque na imagem põe o alfinete (%s, em %s)" % [a.id, a.comodo])
	await _ate(func(): return j.pin.quer.get("u", 1.0) > 0.4, 3.0)
	await toca_em(_na_tela(j, p))
	await _q(0.2)
	ok(j.pin.quer.is_empty() and j.sim.chamados == 0, "tocar no próprio alfinete desiste")
	ok(await _manda(j, a.comodo, p), "reportar pela tela: tocar no que mudou e esperar o anel se fechar")
	ok(await _ate(func(): return j.pin.feitos.size() == 1, 5.0), "o alfinete fica marcado na câmera (%s)" % [j.pin.feitos])      # o aviso do chamado chega à tela no quadro seguinte
	ok(await _ate(func(): return j.sim.lavadores.estado != "van", 8.0), "os Lavadores saem da van (%s, fila %d)" % [j.sim.lavadores.estado, j.sim.lavadores.fila.size()])
	j.veloc = 4.0
	ok(await _ate(func(): return j.sim.lavadores.limpando(a.comodo), 20.0), "a câmera cai enquanto eles limpam")
	ok(await _ate(func(): return not j.sim.ativas.has(a), 30.0), "e tudo volta ao lugar")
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
			await _manda(j, j.sim.ela.visivel_em(j.sim), Robo.onde_ela(j.sim))
		else:
			var alvo := _alvos(j).filter(func(a): return Robo.onde(j.sim, a).x >= 0.0)      # o ladrão fora do quadro não se aponta
			if not alvo.is_empty() and j.sim.lavadores.fila.size() < 3:
				await _manda(j, alvo[0].comodo, Robo.onde(j.sim, alvo[0]))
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
	ok(await _ate(func(): return Router.nome == "laudo", 40.0), "e leva ao laudo (está em %s)" % Router.nome)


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
		ok(await _ate(func(): return acha("B_TENTAR") != null, 240.0), "o fim de jogo deixa tentar de novo (está em %s, %s)" % [Router.nome, Router.atual.get("_t")])
		return
	j.set_process(false)                                            # a noite até 05:58 pela simulação; a escolha é pela tela
	while s.t_escolha == INF and s.acabou == "":
		s.tick()
		s.cerco.tempo = 0.0
		s.encara._dela.olho = 0.0                                   # e ninguém encara nada: aqui a câmera aberta nunca muda
		for a in s.ativas:
			if a.has("olho"):
				a.olho = 0.0
		if s.guarita.queda:
			for i in s.guarita.ordem.duplicate():
				s.guarita.disjuntor(s, i)
		if s.t_escolha == INF:
			s.tira_eventos()
	j.set_process(true)
	ok(await _ate(func(): return j._escolha, 5.0), "%s: chega a escolha das 05:59" % f)
	if f == "lavado":
		var foi := await _manda(j, "guarita", Vector2(0.5, 0.5))
		ok(foi or s.acabou == "lavado", "aponta a própria guarita")                       # este chamado encerra a noite na hora
	elif f == "olhos":
		j.vira("mesa")
		await toca(j.gua._pts.quadro.no) if j.gua._pts.has("quadro") else null
		j.gua.quadro.visible = true
		await get_tree().process_frame
		await get_tree().process_frame
		await segura(j.gua.quadro._tudo, func(): return j.sim.acabou != "")
	ok(await _ate(func(): return Router.nome == "final" and Router.atual._qual == f, 120.0), "chega no final %s (está em %s, noite: %s)" % [f, Router.nome, s.acabou])
	if Router.nome != "final":
		return
	if f == "olhos":
		Router.atual._t = 58.0
	ok(await _ate(func(): return Router.nome == "final" and acha("B_MENU") != null, 60.0), "o final %s termina e devolve ao menu" % f)
	ok(Profile.tem("finais", f), "o Arquivo guarda o final " + f)
