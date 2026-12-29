extends Node
## Prints do jogo. chave=valor: saida=, tela=camera|<tela do Router>, comodo=, noite=, anom=id:tempo:extra+…, ir=1, term=1, simples=1 (o jeito simples das câmeras),
## encara=fase:quanto[,fase:quanto…] (a 1ª aparição percebeu você: 1 se mexe, 2 chega perto, 3 está na lente; uma por quadro), fora=1 (câmera fora do ar),
## limpa=1 (sem dica nem legenda por cima), zoom=, cx=, cy=, dia=1, sinal=1, espera=segundos, passos=n (vários quadros: saida_0.png…), cada=segundos entre quadros,
## cena=dia:quadro (os Lavadores e a Zefa de dia), toque=x:y (0–1) depois da espera, chama=metodo:arg+… na tela aberta, perfil=json para o Profile, opcoes=json para os ajustes.
## chama também aceita atalhos da noite: !ev:queda (acontecimento, pelo nome), !hora:03:10 (pula o relógio, sem os eventos do meio),
## !acha (vai para a câmera da primeira aparição ativa), !aponta:<anomalia> (o chamado sai com o alfinete em cima dela), !mira:<anomalia>:0.7 (o anel ainda se fechando, parado em 70%),
## !anda:12 (passa 12 s de jogo), !roubo:casa (anda até o roubo chegar nessa fase), !lav:sala:0.7 (anda até o primeiro Lavador fazer 70% da Sala e congela a noite), !espera:2 (só espera), !calma (ela não chega perto), !chega (pula a manhã do prólogo), !ate:_dica.visible (espera ficar verdadeiro), !legenda (some com a legenda).
## album=arquivo.json: uma lista desses pedidos, todos tirados numa abertura só (tools/prints.py).

var a := {"tela": "camera", "comodo": "vo", "noite": "1", "saida": "/tmp/foto.png", "espera": "0.6", "passos": "1", "cada": "0.4", "limpo": "0"}
var _poupa := false                          # com a tela já aberta, só se desenha na hora da foto: sem placa de vídeo, é quase todo o tempo


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		if x.contains("="):
			a[x.get_slice("=", 0)] = x.substr(x.find("=") + 1)
	if not a.has("fps"):
		Router.medidor(false)                                       # a foto não leva o contador, mesmo que alguém o tenha deixado ligado neste perfil
	if a.has("album"):
		await _album()
	else:
		await _um()
	get_tree().quit()


func _um() -> void:
	Video.modo = "simples" if a.has("simples") else "sub"
	if a.has("lingua"):
		TranslationServer.set_locale(a.lingua)
	if a.tela == "camera":
		await _camera()
	else:
		await _tela()


func _album() -> void:
	var base := a.duplicate()
	var limpo: Dictionary = Profile._novo()
	for x in JSON.parse_string(FileAccess.get_file_as_string(a.album)):
		Engine.time_scale = 1.0
		a = base.duplicate()
		a.erase("album")
		a.merge(x, true)
		Profile.d = limpo.duplicate(true)
		if not a.has("lingua"):
			a.lingua = "pt_BR"
		seed(13)
		await _um()
		print("FOTO ", a.saida)
		for f in get_children():
			f.queue_free()
		Sfx.para_lacos(0.0)
		Sfx.para_fala()                                                # a fala de uma foto não continua na seguinte
		await get_tree().process_frame
		await get_tree().process_frame
		Placas.solta_tudo()


## Aceita o texto do terminal e o dicionário do álbum.
func _json(k: String, vazio := "{}") -> Variant:
	var v: Variant = a.get(k, vazio)
	return JSON.parse_string(v) if v is String else v


func _grava(k: int) -> void:
	for _i in 6 if _poupa else 1:                                       # as telinhas e a câmera se atualizam em quadros diferentes
		if a.get("limpa", false):
			_limpa(Router.atual)
		await RenderingServer.frame_post_draw
	var n: String = a.saida
	if int(a.passos) > 1:
		n = n.get_basename() + "_%d." % k + n.get_extension()
	get_viewport().get_texture().get_image().save_png(n)


## limpa=1: a foto sai sem a dica e sem a legenda, que cobririam a cena.
func _limpa(n: Node) -> void:
	if n.get("_dica") is CanvasItem:
		n.get("_dica").visible = false
	for f in n.get_children():
		if f is Legenda:
			f.visible = false
		else:
			_limpa(f)


func _espera(s: float) -> void:
	var t := 0.0
	RenderingServer.render_loop_enabled = not _poupa
	while t < s:
		await get_tree().process_frame
		t += get_process_delta_time()
	RenderingServer.render_loop_enabled = true


func _camera() -> void:
	var f := MonitorCam.new()
	add_child(f)
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	f.size = get_viewport().get_visible_rect().size
	f.noite = int(a.noite)
	f.mostra(a.comodo, false)
	if f.placa == null:
		print("sem placa: ", a.comodo)
		return
	f.zoom = float(a.get("zoom", 1.0))
	f.centro = Vector2(float(a.get("cx", 0.5)), float(a.get("cy", 0.5)))
	var ini := Time.get_ticks_msec()
	for k in int(a.passos):
		var t := (Time.get_ticks_msec() - ini) / 1000.0
		var e := {"anoms": [], "ir": a.has("ir"), "term": a.has("term"), "dia": a.has("dia"), "sinal": a.has("sinal"), "atores": []}
		for x in String(a.get("anom", "")).split("+", false):
			var p := x.split(":")
			var d := {"id": p[0], "t": (float(p[1]) if p.size() > 1 else 10.0) + k * float(a.cada), "sem": 1, "passo": int(p[2]) if p.size() > 2 else 0}
			e.anoms.append(d)
			e["t_camera"] = d.t
		if a.has("encara") and not e.anoms.is_empty():
			var l := String(a.encara).split(",")
			var q := l[mini(k, l.size() - 1)].split(":")
			e.anoms[0]["encara"] = [int(q[0]), float(q[1])]
			if q.size() > 2:
				e.anoms[0]["sem"] = int(q[2])                     # fase:quanto:sorteio: 57 e 158 viram o pescoço ao máximo, para um lado e para o outro
			e.anoms[0]["eu"] = true
			CenaCam.olhada({"fase": int(q[0]), "u": float(q[1]), "quebra": false}, e)
		if a.has("fora"):
			e["fora"] = true
		if a.has("atores"):
			e.atores = _json("atores")
		if a.has("cena"):                                                 # cena=2:3 → quadro 3 da limpeza do Dia 2 neste cômodo
			e.dia = true
			e.atores = load("res://scripts/ui/tela_dia.gd").gente(int(a.cena.get_slice(":", 0)), a.comodo, int(a.cena.get_slice(":", 1)))
		if a.has("atras"):                                                # atras=4 → ela na CAM 0, neste passo (3 a 6)
			e.anoms.append({"id": "gua_ela_%d" % int(a.atras), "t": CenaCam.NA_RUA})
		if a.has("luz"):
			var l: Array = Array(String(a.luz).split(",")).map(func(q): return float(q))
			e["luz"] = Vector4(l[0], l[1], l[2], l[3])
		f.atualiza(e)
		await _espera(float(a.espera) if k == 0 else 0.15)
		await _grava(k)
	if f.retrato() != null:
		print("tom ", _tom(f.retrato()))


func _tom(i: Image) -> String:
	i.convert(Image.FORMAT_L8)
	var h := []
	h.resize(256)
	h.fill(0)
	var s := 0.0
	var n := 0
	for y in range(45, 315):
		for x in range(80, 560):
			var v := int(i.get_pixel(x, y).r * 255.0)
			h[v] += 1
			s += v
			n += 1
	var q := func(f: float) -> int:
		var ac := 0
		for v in 256:
			ac += h[v]
			if ac >= n * f:
				return v
		return 255
	return "media %.0f p5 %d p95 %d" % [s / n, q.call(0.05), q.call(0.95)]


func _tela() -> void:
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.theme = Tema.pega()
	add_child(raiz)
	Router.raiz = raiz
	if a.has("perfil"):
		Profile.d.merge(_json("perfil"), true)
	if a.has("opcoes"):
		Profile.d.opcoes.merge(_json("opcoes"), true)
	await Router.vai(a.tela, _json("dados"), 0.0)
	RenderingServer.render_loop_enabled = a.has("carga")                # abrir as câmeras leva uma centena de quadros: sem desenhar, é questão de segundos
	while not a.has("carga") and Router.atual.has_method("pronta") and not Router.atual.pronta():
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	Engine.max_fps = 60
	_poupa = a.tela != "jogo"                                         # só a noite confere, ao abrir, se a câmera apareceu na tela: precisa dela desenhada
	await _espera(float(a.espera))
	_poupa = true
	for x in String(a.get("toque", "")).split("+", false):
		await _toca(x)
	for x in String(a.get("chama", "")).split("+", false):   # chama=vira:janela+gua.camada:ela:1 (método da tela ou de um filho dela)
		var p := x.split(":")
		if x.begins_with("!"):
			await _atalho(p)
			continue
		if p[0] == "cerco":                                                # cerco:4 ou cerco:5:0.7 (no vidro, com 70% do tempo gasto): ela para ali
			var cc: Cerco = Router.atual.sim.cerco
			cc.passo = int(p[1])
			cc.tempo = float(p[2]) * cc.limite if p.size() > 2 else 0.0
			cc._prox = INF
			if Router.atual.sim.lado == "monitor" and Router.atual.sim.camera == "guarita":
				await _espera(1.2)                                         # na CAM 0 ela muda de lugar debaixo de uma falha da fita, que corre no relógio da noite
			Router.atual.veloc = 0.0
			Router.atual.gua._poe_ela(cc.passo)
			continue
		var alvo: Object = Router.atual
		var nome: String = p[0]
		while nome.contains("."):
			alvo = alvo.get(nome.get_slice(".", 0))
			nome = nome.substr(nome.find(".") + 1)
		alvo.callv(nome, Array(p).slice(1).map(func(q): return Router.atual.sim if q == "@sim" else (str_to_var(q) if q.is_valid_float() or q in ["true", "false"] or q.begins_with("Vector2(") else q)))
		await _espera(float(a.get("entre", 0.5)))
	for k in int(a.passos):
		await _grava(k)
		if k < int(a.passos) - 1:
			await _espera(float(a.cada))
	_poupa = false


func _atalho(p: PackedStringArray) -> void:
	var sim: NightSim = Router.atual.get("sim")
	match p[0]:
		"!evid":                                                            # !evid:E2 e !ficha:<anomalia>: abre a página no Arquivo
			Router.atual._mostra_evid(DB.dados.evidencias.filter(func(e): return e.id == p[1])[0])
			await _espera(0.4)
		"!ficha":
			Router.atual._mostra_anom(DB.dados.anomalias.filter(func(e): return e.id == p[1])[0])
			await _espera(0.4)
		"!item":                                                            # !item:3 = o quarto item da lista do Arquivo
			Router.atual._lista.get_child(int(p[1])).pressed.emit()
			await _espera(0.3)
		"!manha":                                                           # !manha:3:1 = a quarta câmera da manhã, já depois do corte (sem a espera do roteiro)
			_manha(p)
		"!nasce":                                                           # !nasce:<anomalia>:<comodo>, para as que aparecem em qualquer câmera
			sim.nasce(sim.db.por_id[p[1]], p[2])
		"!acha":
			var vivas := sim.ativas.filter(func(q): return q.conta and sim.cameras.has(q.comodo))
			if not vivas.is_empty():
				Router.atual.vai(vivas[0].comodo)
		"!aponta", "!mira":
			for q in sim.ativas.filter(func(x): return x.id == p[1]):
				if p[0] == "!aponta":
					sim.reportar(q.comodo, Robo.onde(sim, q))
				else:
					Router.atual.pin.armado = true
					Router.atual.pin.set_process(false)
					Router.atual.pin.quer = {"p": Robo.onde(sim, q), "u": float(p[2])}
					Router.atual.pin.queue_redraw()
		"!ev":
			sim.roteiro._faz(sim, Agenda.new()._pronto(sim, sim.db.eventos.filter(func(q): return q.id == p[1])[0], sim.t))
			await _espera(float(a.get("entre", 0.5)))
		"!lento":                                                  # tudo em câmera lenta: para fotografar o meio de uma virada
			Engine.time_scale = float(p[1])
		"!hora":
			sim.t = sim.hora_s(p[1] + ":" + p[2])
			sim.roteiro.pend = sim.roteiro.pend.filter(func(q): return q.t > sim.t)
		"!anda":
			for i in int(float(p[1]) * 10.0):
				sim.tick()
		"!roubo":                                                  # !roubo:casa anda até o roubo chegar nessa fase (a casa pegou um; o outro vem bater no vidro)
			for i in 4000:
				if sim.roteiro.band.get("fase", "") == p[1]:
					break
				sim.tick()
		"!avo":                                                           # a avó na frente da lente, agora
			sim.avo.em = 0.0
			sim.avo.ate = sim.t + 60.0
			sim.avo.visto = -99.0
		"!sonho":                                                         # !sonho:3 o sonho parado na quarta cena; sem número, inteiro
			Sonho.so = int(p[1]) if p.size() > 1 else -1
			Router.atual.sonha()
		"!folha":                                                         # a virada já aconteceu: a câmera mostra o quarto Lavador como ele é
			sim.folha = true
		"!lav":                                                    # !lav:sala:0.7[:3] anda até o primeiro Lavador (ou o de número 3) passar de 70% do cômodo e congela a noite
			for i in 900:
				sim.tick()
				var ali: Array = sim.lavadores.posicoes(sim).filter(func(q): return q.comodo == p[1] and q.f >= 0.0 and (p.size() < 4 or q.n == int(p[3])))
				if not ali.is_empty() and ali[0].f >= float(p[2]):
					break
			Router.atual.veloc = 0.0
			await _espera(0.6)
		"!chega":                                                  # no prólogo, pula a manhã: já é noite, e você vem chegando
			Router.atual._manha.para()
			Router.atual._manha.acabou.emit()
			await _espera(0.3)
		"!ate":                                                    # !ate:_dica.visible espera isso virar verdade (no máximo 90 s)
			for i in 900:
				if Router.atual.get_indexed(NodePath(p[1].replace(".", ":"))):
					break
				await _espera(0.1)
		"!vulto":                                                  # !vulto:corredor:0.5 alguém corre pela casa, e a noite para com ele no meio desse cômodo
			sim.camera = p[1]
			for i in 200:
				sim.vultos.trechos = []
				sim.vultos._corre(sim)
				if sim.vultos.trechos.any(func(q): return q.c == p[1]):
					break
			for q in sim.vultos.trechos:
				if q.c == p[1]:
					sim.t = lerpf(q.ini, q.fim, float(p[2]))
			Router.atual.veloc = 0.0
			await _espera(0.5)
		"!cai":                                                    # !cai:sala:2 um Lavador caído ali (o terceiro), no caminho para o cômodo de dentro
			var l2: Lavadores = sim.lavadores
			l2.fora.append(int(p[2]) if p.size() > 2 else 2)
			l2.caidos.append({"n": l2.fora[-1], "comodo": p[1], "de": sim.db.comodos[p[1]].pai, "para": "", "f": 0.46 if p.size() < 4 else float(p[3]), "seg": 6.0, "por": 0, "t": sim.t - 5.0})
			await _espera(0.4)
		"!aba":                                                     # !aba:2 a terceira aba do Manual aberto
			Router.atual.gua.painel.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and b.text != "")[int(p[1])].pressed.emit()
			await _espera(0.4)
		"!larga":                                                   # !larga:sala:1.6 o próximo que passar por ali desiste; congela tantos segundos depois
			sim.lavadores.larga_em = 0.0
			for i in 2400:
				sim.tick()
				if not sim.lavadores.larga.is_empty() and sim.t > float(sim.lavadores.larga.t0) - Lavadores.PENSA + float(p[2]):
					break
			for q in sim.lavadores.posicoes(sim):
				if q.n == sim.lavadores.larga.get("quem", [-1])[0]:
					Router.atual.vai(q.comodo)
			Router.atual.veloc = 0.0
			await _espera(0.8)
		"!visita":                                                  # !visita:padeiro alguém toca o interfone agora
			sim.guarita.chama_interfone(sim, p[1])
		"!mora":                                                   # !mora:sala:2 põe no cômodo, nesta vez, o terceiro da lista de moradores
			var kk := floori(sim.t / Moradores.VEZ) + 1
			sim.t = (kk + 0.5) * Moradores.VEZ
			Moradores._vezes[[sim.semente, sim.noite, kk]] = {p[1]: sim.db.moradores[p[1]][int(p[2])]}
			await _espera(0.4)
		"!menu":                                                   # guarda o turno e volta ao menu, como quem fecha o jogo no meio da noite
			Router.atual.guarda()
			Router.vai("menu", {}, 0.05)
			await _espera(1.5)
		"!calma":                                                  # ela não vem: a cena que demora não vira derrota
			sim.cerco._prox = INF
		"!espera":
			await _espera(float(p[1]))
		"!legenda":
			Sfx.para_fala()                                                # também as falas que ainda estavam na fila
			Sfx.legenda.emit("", 0.0, "")
			await _espera(0.5)


## toque=0.5:0.5 · 0.5:0.5:1.2 (segura) · 0.8:0.5>0.2:0.5 (arrasta) · espera entre toques: 0.4 s
func _toca(x: String) -> void:
	var tam := Vector2(get_window().size)                   # o toque chega em coordenadas da janela, não da tela do jogo
	var v := func(s: String) -> Vector2: return Vector2(float(s.get_slice(":", 0)), float(s.get_slice(":", 1))) * tam
	var p: Vector2 = v.call(x.get_slice(">", 0))
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.pressed = true
	ev.position = p
	ev.global_position = p
	Input.parse_input_event(ev)
	await get_tree().process_frame
	if x.contains(">"):
		var q: Vector2 = v.call(x.get_slice(">", 1))
		for i in 6:
			var m := InputEventMouseMotion.new()
			m.position = p.lerp(q, (i + 1) / 6.0)
			m.global_position = m.position
			m.relative = (q - p) / 6.0
			m.button_mask = MOUSE_BUTTON_MASK_LEFT
			Input.parse_input_event(m)
			await get_tree().process_frame
		p = q
	else:
		await _espera(float(x.get_slice(":", 2)) if x.count(":") > 1 else 0.05)
	ev = ev.duplicate()
	ev.pressed = false
	ev.position = p
	ev.global_position = p
	Input.parse_input_event(ev)
	await _espera(0.45)


func _manha(p: Array) -> void:
	var m: Manha = Router.atual._manha
	m.para()
	m._dica.visible = false
	m._abre(int(p[1]))
	m._mon._troca = 0.0
	if p.size() > 2 and p[2] == "1":
		m._corta()
		m._mon._troca = 0.0
