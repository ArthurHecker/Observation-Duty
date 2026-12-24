extends "res://tests/jogo_real_test.gd"
## Assiste às noites pela tela de verdade: confere se cada evento do roteiro acontece na hora e tira um print dele, na câmera certa.
## Ela é segurada longe do vidro (o teste é dos eventos, não da pontaria). -- noites=2,3 veloc=3 saida=/pasta

var pasta := ""
var n_foto := 0


func _ready() -> void:
	r.seed = 5
	Profile.d = Profile._novo()
	Profile.d.merge({"noite": 3, "prologo": true, "tutorial": true, "aviso": true}, true)
	raiz = Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.theme = Tema.pega()
	add_child(raiz)
	Router.raiz = raiz
	var ns: Array = [1, 2, 3]
	var v := 3.0
	for x in OS.get_cmdline_user_args():
		if x.begins_with("noites="):
			ns = Array(x.substr(7).split(",")).map(func(q): return int(q))
		elif x.begins_with("veloc="):
			v = float(x.substr(6))
		elif x.begins_with("saida="):
			pasta = x.substr(6)
	for n in ns:
		await _assiste(n, v)
	print("resultado: %d falha(s)" % ruins)
	Profile.d = Profile._novo()
	Profile.salva()
	get_tree().quit(1 if ruins else 0)


func _foto(nome: String) -> void:
	n_foto += 1
	if Router.nome == "jogo" and Router.atual._rep.visible:                # o relatório aberto taparia a cena
		Router.atual._rep.fecha()
		await get_tree().process_frame
	if pasta == "" or DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%02d_%s.jpg" % [pasta, n_foto, nome.replace(":", "h").replace("/", "_").replace(" ", "_")], 0.88)


func _hora(s: NightSim, seg: float) -> String:
	var m := int(seg / float(s.cfg.segundos_por_hora) * 60.0)
	return "%02d:%02d" % [m / 60, m % 60]


func _segura(s: NightSim) -> void:
	s.cerco.tempo = 0.0


func _assiste(n: int, v: float) -> void:
	await _vai("jogo", {"noite": n, "semente": 11})
	var j = Router.atual
	j.veloc = v
	var s: NightSim = j.sim
	var pend: Array = s.roteiro.pend.duplicate()
	var todos := pend.duplicate()
	var total := pend.size()
	var saiu := {}                                                 # índice → a hora em que aconteceu, anotada a cada quadro: o teste pode estar parado assistindo a um roubo
	var anota := func():
		for i in todos.size():
			if not saiu.has(i) and not s.roteiro.pend.has(todos[i]):
				saiu[i] = s.t
	get_tree().process_frame.connect(anota)
	var t0 := Time.get_ticks_msec()
	while _viva(j) and s.t_escolha == INF and Time.get_ticks_msec() - t0 < 2700000:
		_segura(s)
		for p in pend.duplicate():
			if s.roteiro.pend.has(p):
				continue
			pend.erase(p)
			var que: String = p.ev.acao + " " + str(p.ev.get("anomalia", p.ev.get("visita", p.ev.get("voz", p.ev.get("fala", "")))))
			var hora := _hora(s, p.t)
			var atraso: float = saiu.get(todos.find(p), s.t) - p.t
			ok(atraso > -0.3 and atraso < 52.0, "noite %d · %s · %s (%+.0f s)" % [n, hora, que, atraso])
			j.veloc = 1.0
			await _olha(j, p.ev, "n%d_%s_%s" % [n, hora, que])
			if _viva(j):
				j.veloc = v
		if not _viva(j):
			break
		if s.guarita.queda:
			await _acende(j)
		else:
			var alvo: Array = s.ativas.filter(func(a): return s.sinal(a.comodo) and not a.falsa and a.comodo != "guarita" and s.cameras.has(a.comodo) and not s.lavadores.fila.any(func(f): return f.comodo == a.comodo))
			if not alvo.is_empty() and s.lavadores.fila.size() < 2 and s.bloqueio <= 0.0 and alvo[0].tipo != "":
				await _manda(j, alvo[0].tipo, alvo[0].comodo)
			elif j.gua.visible:
				j.vai_monitor()
			else:
				await _proxima(j)
		await _q(0.05)
	get_tree().process_frame.disconnect(anota)
	ok(pend.is_empty() or n == 3 and pend.size() == 1, "noite %d: %d de %d eventos aconteceram" % [n, total - pend.size(), total])
	if n == 3 and _viva(j):
		await _q(1.0)
		await _foto("n3_escolha")
	print("noite %d acabou: %s, %s" % [n, s.acabou if s.acabou != "" else "na escolha", s.relogio()])


## Vai olhar o que aconteceu, tira o print e resolve o que for da guarita.
func _olha(j, ev: Dictionary, nome: String) -> void:
	var s: NightSim = j.sim
	match ev.acao:
		"anomalia", "ela_sai":
			var c: String = s.db.por_id[ev.anomalia].comodo
			if s.cameras.has(c):
				if j.gua.visible:
					j.vai_monitor()
				j.vai(c)
				await _q(1.6)
				await _foto(nome)
				if s.db.por_id[ev.anomalia].get("vivo", false) or ev.anomalia in ["vo_cadeira_balanca", "vo_1979"]:
					await _q(1.5)
					await _foto(nome + "_b")
		"visita":
			j.vira("mesa")
			await _q(1.0)
			j.gua.toca("interfone")
			await _q(1.2)
			await _foto(nome)
			for k in j.gua.interfone._bt.keys():
				if not _viva(j) or s.guarita.visita.is_empty():
					break
				j.gua.interfone._pergunta(k)
				await _q(0.7)
				await _foto(nome + "_" + str(k))
			if _viva(j) and not s.guarita.visita.is_empty():
				j.gua.interfone._decide("nao")
			await _q(0.4)
			j.vai_monitor()
		"telefone_tres", "recado":
			j.vira("mesa")
			await _q(1.2)
			await _foto(nome)
			j.vai_monitor()
		"voz_radio":
			j.vira("mesa")
			await _q(1.6)
			await _foto(nome)
			j.vai_monitor()
		"outro_na_cadeira", "cadeira_vazia":
			if j.gua.visible:
				j.vai_monitor()
			j.vai("guarita")
			await _q(1.4)
			await _foto(nome)
		"bandidos":
			j.vai("frente")
			await _q(1.4)
			await _foto(nome)
			var t := s.t
			for i in range(1, ev.etapas.size()):                     # cada cômodo por onde eles passam
				j.vai("guarita")
				await _ate(func(): return not _viva(j) or s.roteiro.band.is_empty() or int(s.roteiro.band.i) >= i, 75.0)
				if _viva(j) and not s.roteiro.band.is_empty():
					j.vai(s.roteiro.band.salas[-1])
					await _q(1.4)
					await _foto("%s_%d_%s" % [nome, i, s.roteiro.band.salas[-1]])
			j.vai("guarita")
			await _ate(func(): return not _viva(j) or s.roteiro.band.is_empty() or s.roteiro.band.fase == "casa", 120.0)
			if _viva(j) and ev.get("arrasta", false):
				j.vira("janela")
				await _q(9.0)
				await _foto(nome + "_vidro")
				j.vai_monitor()
			if _viva(j) and ev.has("corpo"):
				await _ate(func(): return not _viva(j) or s.ativas.any(func(a): return a.id == ev.corpo) or s.roteiro.band.is_empty(), 60.0)
				if _viva(j) and s.ativas.any(func(a): return a.id == ev.corpo):
					j.vai(s.db.por_id[ev.corpo].comodo)
					await _q(1.4)
					await _foto(nome + "_corpo")
			ok(s.t - t < 400.0, "o roubo inteiro passou")
		"queda":
			await _q(0.8)
			await _foto(nome)
			await _acende(j)
		_:
			await _q(1.2)
			await _foto(nome)


func _acende(j) -> void:
	if j.gua.lado != "mesa":
		j.vira("mesa")
	await _q(0.6)
	j.gua.toca("quadro")
	await _q(0.6)
	await _foto("quadro_de_luz")
	for i in j.sim.guarita.ordem.duplicate():
		if _viva(j) and j.sim.guarita.queda:
			await toca(j.gua.quadro._bt[int(i) - 1])
			await _q(0.25)
	await _q(0.6)
	if _viva(j):
		j.vai_monitor()
