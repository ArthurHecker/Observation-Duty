extends Node
## As regras do medo: nenhum susto (nem estouro de som, nem tela que pisca de repente), e o que cada cena precisa fazer.
## so=vulto,lente roda só estes grupos.

const DT := 0.05
var ruins := 0
var tela
var ouviu := []                            # [{id, vol, t}]
var t := 0.0


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func _ready() -> void:
	Profile.d = Profile._novo()
	Profile.d.tutorial = true
	Sfx.tocou.connect(func(id, v): ouviu.append({"id": id, "vol": v, "t": t}))
	var so := PackedStringArray()
	for a in OS.get_cmdline_user_args() + OS.get_cmdline_args():
		if a.begins_with("so="):
			so = a.substr(3).split(",")
	for g in [_sem_susto, _vulto, _batida, _bandido, _arrasto, _cachorro, _lente, _encarada, _cadeira, _mascara, _evidencias, _a_conta, _espia_a_cam0, _fantasma,
			_fichas, _quem_balanca, _decora, _trocas, _ela_volta, _rosto, _so_da_cabeca]:
		if so.is_empty() or so.has(String(g.get_method()).trim_prefix("_")):
			g.call()
	print("resultado: %d falha(s)" % ruins)
	Profile.d = Profile._novo()
	get_tree().quit(1 if ruins else 0)


func abre(noite: int) -> void:
	if tela != null:
		tela.free()
	tela = load("res://scripts/ui/tela_jogo.gd").new()
	tela.recebe({"noite": noite, "semente": 7})
	tela.size = Vector2(1920, 1080)
	add_child(tela)
	tela.set_process(false)
	while tela.carga.trabalhando():
		tela.carga.passo()
	tela.sim.roteiro.pend.clear()                                   # sem eventos marcados nem nada nascendo sozinho: só o que o teste puser
	tela.sim.director.ate = INF
	tela.sim.director.prox = INF
	tela.sim.director.vivos = []
	tela.sim.director.ondas = []
	ouviu.clear()
	t = 0.0


func anda(seg: float) -> void:
	for i in int(round(seg / DT)):
		tela._process(DT)
		t += DT


func quantos(id: String) -> int:
	return ouviu.filter(func(o): return o.id == id).size()


func calado() -> bool:
	return Sfx._lacos.values().all(func(l): return l.alvo <= 0.0)


func poe(id: String, c: String) -> Dictionary:
	return tela.sim.nasce(tela.sim.db.por_id[id], c)


## Alfinete em cima dela, na câmera em que ela está.
func aponta(a: Dictionary) -> String:
	return tela.sim.reportar(a.comodo, Robo.onde(tela.sim, a))


## O pedido é claro: nada pula na cara de ninguém. Cada cena que assusta roda aqui, e nenhum som passa do volume de conversa sem ter subido antes.
func _sem_susto() -> void:
	for id in DirAccess.get_files_at("res://assets/audio"):
		if id.begins_with("susto"):
			ok(false, "sobrou um som de susto: " + id)
	for n in [1, 2, 3]:
		abre(n)
		for c in tela.sim.cameras:
			for d in DB.dados.anomalias:
				if d.comodo == c and tela.sim.na_noite(d) and d.grav == "O" and DB.dados.tem_visual(d.id) and not d.get("especial", false):
					poe(d.id, c)
			tela.vai(c)
			anda(1.2)
			for a in tela.sim.ativas.duplicate():
				tela.sim.tira(a.n)
			if tela.mon.modulate != Color.WHITE:
				ok(false, "noite %d, %s: a tela apagou sozinha" % [n, c])
		var altos := ouviu.filter(func(o): return o.vol > 0.95 and not o.id.begins_with("v_") and not o.id.begins_with("ademar") and not o.id.begins_with("celia"))
		ok(altos.is_empty(), "noite %d: ver qualquer coisa da casa não solta nenhum estouro %s" % [n, altos.map(func(o): return o.id)])


## O que a câmera aberta mostra parado: [assinaturas], sem porta, equipe nem o que já nasce se mexendo.
## [o que está inteiro na imagem, o que já se vê (a porta a meio caminho também), tudo]. Seco é surgir inteiro ou sumir de um quadro para o outro o que já se via.
func _quadro(e: Dictionary) -> Array:
	return [e.anoms.filter(CenaCam._fixo).map(CenaCam._nome), e.anoms.filter(func(a): return CenaCam._fixo(a) or float(a.get("abre", 0.0)) > 0.12).map(CenaCam._nome), e.anoms.map(CenaCam._nome)]


func _cena() -> CenaCam:
	return CenaCam.new()


## Noites inteiras, com alguém olhando, reportando e chamando a polícia: nada entra nem sai da câmera aberta sem a falha da fita por cima.
func _trocas() -> void:
	var rnd := RandomNumberGenerator.new()
	for n in [1, 2, 3]:
		var secos := {}
		var cobertas := 0
		for sem in 2:
			rnd.seed = 100 * n + sem
			var s := NightSim.new().inicia(DB.dados, n, 900 + sem)
			var cena := _cena()
			var troca_em := 0.0
			var pede_em := 30.0
			var antes := []
			var onde := ""
			var agiu := false
			s.cfg.cerco.vidro_seg = 1e9                                 # aqui não se perde: a noite vai até de manhã
			s.cerco.limite = 1e9
			s.encara._tab[3] = INF                                      # nem por ficar olhando: quem percebe chega até a lente, e para ali
			while s.acabou == "" and s.t_escolha == INF:
				if s.t >= troca_em:                                     # fica mais tempo na Frente e na CAM 0, que é onde as pessoas aparecem
					troca_em = s.t + rnd.randf_range(20.0, 70.0)
					var c: String = ["frente", "guarita", "sala", "vo", s.cameras[rnd.randi_range(0, s.cameras.size() - 1)]][rnd.randi_range(0, 4)]
					s.olhar(c if s.cameras.has(c) else "sala")
					onde = ""
				if s.t >= pede_em:
					pede_em = s.t + rnd.randf_range(25.0, 60.0)
					var gente := s.ativas.filter(func(a): return a.tipo == "invasor")
					if not gente.is_empty() and rnd.randf() < 0.6:
						s.reportar(gente[-1].comodo, Robo.onde(s, gente[-1]))
					else:
						var la := s.ativas.filter(func(a): return a.conta and a.comodo != s.camera)
						if not la.is_empty():
							var a: Dictionary = la[rnd.randi_range(0, la.size() - 1)]
							s.reportar(a.comodo, Robo.onde(s, a))
				if s.guarita.queda and fposmod(s.t, 9.0) < DT:
					for i in s.guarita.ordem.duplicate():
						s.guarita.disjuntor(s, i)
				s.avanca(DT)
				s.tira_eventos()
				cena.passo(s, DT, s.vendo(s.camera))
				var e := cena.estado(s, s.camera)
				if not s.vendo(s.camera):
					onde = ""
					continue
				var q := _quadro(e)
				var mudou: Array = q[0].filter(func(x): return not antes[2].has(x)) + antes[1].filter(func(x): return not q[2].has(x)) if onde == s.camera else []
				if not mudou.is_empty():
					if e.get("falha", 0.0) >= 0.5:
						cobertas += 1
					else:
						for x in mudou:
							secos[x.get_slice(" ", 0) + "@" + s.camera] = "%.0f" % s.t
				antes = q
				onde = s.camera
		ok(secos.is_empty(), "noite %d: nada surge nem some seco na câmera aberta %s" % [n, secos])
		ok(cobertas > 0, "noite %d: e houve trocas cobertas pela falha da fita (%d)" % [n, cobertas])


## A equipe a leva de volta: com a câmera do quarto aberta, ela não surge ali. Só quando você desvia o olhar.
func _ela_volta() -> void:
	abre(3)
	var s: NightSim = tela.sim
	s.ela.solta = true
	s.ela.comodo = "sala"
	s.ela.sai = INF
	tela.vai("vo")
	anda(1.0)
	s.ela.levada(s)
	s.ela.sai = INF
	anda(3.0)
	ok(s.ela.comodo == "vo" and s.ela.visivel_em(s) == "", "Ela volta ao quarto e não surge na câmera aberta")
	tela.vai("cozinha")
	anda(1.0)
	ok(s.ela.visivel_em(s) == "vo", "você desviou o olhar: agora ela está lá")
	s.ela.comodo = "corredor"
	s.ela._vai = "sala"
	s.ela.sai = s.t
	tela.vai("sala")
	anda(5.0)
	ok(s.ela.comodo == "corredor", "ela não anda para o cômodo que você está olhando")
	tela.vai("cozinha")
	anda(1.0)
	ok(s.ela.comodo == "sala", "olhou para outro lado: ela anda")


## Apagão comprido: o rosto não aparece colado no vidro de repente. Ela some de onde estava, surge devagar, de boca fechada.
func _rosto() -> void:
	abre(2)
	tela.vira("janela")
	var g = tela.gua
	g.camada("rosto", 1.0)
	var maior := 0.0
	var antes := 0.0
	var boca_cedo := false
	for i in 120:
		g._process(DT)
		var f: float = 0.0
		for v in g._vultos:
			if v.visible and g._vidro > 0.35:
				f = maxf(f, smoothstep(0.35, 1.0, g._vidro))
		maior = maxf(maior, absf(f - antes))
		antes = f
		if g._vidro < 1.0 and g._boca > 0.0:
			boca_cedo = true
	ok(maior < 0.06 and antes >= 0.99, "o rosto surge no vidro devagar (no máximo %.3f por quadro)" % maior)
	ok(not boca_cedo and g._boca > 0.0, "e a boca só começa a abrir depois")
	g.camada("rosto", 0.0)
	g._process(DT)
	ok(g._vidro > 0.9, "a luz volta: ele também não some de uma vez")


## O que é só da sua cabeça: vem quando a cabeça está ruim, e não some com você olhando.
func _so_da_cabeca() -> void:
	abre(1)
	var s: NightSim = tela.sim
	s.guarita.delirio_ate = INF
	anda(40.0)
	ok(s.ativas.any(func(a): return a.falsa), "com a cabeça ruim, aparece o que não está lá")
	s.ativas = s.ativas.filter(func(a): return not a.falsa)
	s.guarita.delirio_ate = -1.0
	var a: Dictionary = s.nasce(s.db.por_id["sala_radio"], "sala", {"falsa": true, "fim": s.t + 2.0})
	tela.vai("sala")
	anda(6.0)
	ok(s.ativas.has(a), "com você olhando, a coisa imaginada não some")
	tela.vai("frente")
	anda(0.5)
	ok(not s.ativas.has(a), "e some quando você olha para outro lado")


## Cada visita, um passo mais perto. Sem som, sem tela preta: ele só está mais perto.
func _vulto() -> void:
	for n in [1, 2, 3]:
		abre(n)
		var a := poe("cor_vulto", "corredor")
		var passos := []
		for i in 4:
			tela.vai("corredor")
			anda(2.0)
			passos.append(a.passo)
			ok(tela.mon.modulate == Color.WHITE and not calado(), "vulto na Noite %d, visita %d: a imagem e o som continuam" % [n, i + 1])
			tela.vai("sala")
			anda(1.0)
		ok(passos == [0, 1, 2, 2], "vulto na Noite %d: mais perto a cada visita %s" % [n, passos])


func _batida() -> void:
	abre(2)
	tela.sim.guarita.apaga(tela.sim)
	anda(2.5)
	ok(calado() and quantos("batida_vidro") == 0, "queda de energia: silêncio antes da batida")
	anda(1.6)
	var b := ouviu.filter(func(o): return o.id == "batida_vidro")
	ok(b.size() == 1 and b[0].vol < 0.72, "a primeira batida no vidro é baixa (%.2f)" % (b[0].vol if not b.is_empty() else -1.0))
	anda(9.0)
	b = ouviu.filter(func(o): return o.id == "batida_vidro")
	var sobe := true
	for i in b.size() - 1:
		sobe = sobe and b[i + 1].vol >= b[i].vol and b[i + 1].vol - b[i].vol < 0.12
	ok(b.size() >= 4 and sobe, "as outras vão ficando mais fortes, aos poucos")


func _bandido() -> void:
	abre(2)
	tela.ev._bandidos({"fase": "casa", "quantos": 1, "comodo": "cozinha"})
	anda(14.0)
	ok(quantos("grito_longe") == 1 and quantos("batida_vidro") == 0, "um ladrão só: um grito longe, e ninguém bate no vidro")
	ouviu.clear()
	tela.ev._bandidos({"fase": "casa", "quantos": 2, "arrasta": true, "comodo": "sala"})
	anda(6.8)
	ok(quantos("grito_longe") == 1 and quantos("batida_vidro") == 0, "dois: um grito longe, e depois silêncio")
	anda(5.0)
	var b := ouviu.filter(func(o): return o.id == "batida_vidro")
	ok(b.size() == 3 and b.all(func(o): return o.vol <= 0.65), "o que escapou bate no seu vidro, mais baixo do que ela, sem estouro (%s)" % [b.map(func(o): return snappedf(o.vol, 0.01))])


## Ninguém chamou a polícia: a luz do Corredor apaga, ouve-se alguém ser arrastado, e nada se mexe na tela.
func _arrasto() -> void:
	abre(2)
	var e2: Dictionary = DB.dados.eventos.filter(func(x): return x.id == "roubo_teto")[0]
	tela.sim.roteiro.band = {"ev": e2, "t0": tela.sim.t - 85.0, "i": 1, "fase": "casa", "casa_em": tela.sim.t - 0.1, "desde": tela.sim.t - 40.0, "quantos": 2, "n": 0, "ids": ["frente_bandidos", "sala_bandidos"], "salas": ["frente", "sala"]}
	tela.vai("corredor")
	anda(1.4)
	var e: Dictionary = tela.cena.estado(tela.sim, "corredor")
	ok(e.luz.y == 0.0 and e.atores.is_empty() and quantos("arrasta") == 1, "a casa pega: o Corredor apaga, e o arrasto só se ouve")
	anda(3.0)
	e = tela.cena.estado(tela.sim, "corredor")
	ok(e.luz.y == 0.0 and e.atores.is_empty() and quantos("arrasta") == 1, "a casa pega: a luz continua apagada, e o som não se repete")
	tela.sim.roteiro.band = {}
	ok(tela.cena.estado(tela.sim, "corredor").luz.y > 0.0, "a casa pega: depois a luz do Corredor volta")


## O cachorro da rua se cala quando alguma coisa muda.
func _cachorro() -> void:
	abre(2)
	tela.ev._cao = 0.0
	tela.ev._fareja = false
	tela.sim.t = 60.0
	anda(0.5)
	ok(quantos("cachorro") == 1 and tela.ev._late > 0.0, "o cachorro late longe")
	poe("sala_poltrona_camera", "sala")
	anda(0.3)
	ok(tela.ev._late == 0.0, "e se cala quando alguma coisa muda na casa")


func _lente() -> void:
	abre(3)
	tela.sim.encara._tab = [INF, INF, INF, INF]                     # aqui ele ainda não percebeu você: ver _encarada
	poe("int_rosto_lente", "sala")
	tela.vai("frente")
	anda(1.0)
	tela.vai("sala")
	anda(0.2)
	var antes: float = tela.cena.lente
	var maior := 0.0
	for i in 30:
		anda(0.2)
		maior = maxf(maior, tela.cena.lente - antes)
		antes = tela.cena.lente
	ok(maior < 0.09 and is_equal_approx(tela.cena.lente, CenaCam.LENTE), "rosto na lente: surge sem pulo (no máximo %.2f a cada quinto de segundo)" % maior)
	var parado: Dictionary = tela.cena.estado(tela.sim, "sala")
	anda(12.0)
	var depois: Dictionary = tela.cena.estado(tela.sim, "sala")
	ok(depois.rosto_lente == parado.rosto_lente and depois.bafo == parado.bafo and CenaCam.LENTE < 0.5, "e fica ali, sem se mexer, transparente: o cômodo continua à vista")
	ok(not ouviu.any(func(o): return o.vol > 0.8), "rosto na lente: sem som nenhum de susto")


## Quem é encarado percebe, chega perto e encosta na lente: em cada passo a imagem muda aos poucos, ou por baixo da falha da fita, e nenhum som estoura.
func _encarada() -> void:
	for q in [["cor_vulto", "corredor", 1], ["int_rosto_lente", "sala", 3]]:
		abre(q[2])
		var s: NightSim = tela.sim
		s.encara._tab[3] = INF                                         # a morte tem tela própria: aqui interessa o caminho até ela
		var a := poe(q[0], q[1])
		tela.vai(q[1])
		var pulo := 0.0
		var embaca := 0.0
		var antes := {}
		while a.get("fase", 0) < Encara.LENTE and t < 80.0:
			anda(DT)
			var e: Dictionary = tela.cena.estado(s, q[1])
			if not antes.is_empty():
				embaca = maxf(embaca, absf(e.get("desfoco", 0.0) - antes.get("desfoco", 0.0)))
				if e.get("falha", 0.0) < 0.35 and antes.get("falha", 0.0) < 0.35:
					pulo = maxf(pulo, absf(e.get("rosto_lente", 0.0) - antes.get("rosto_lente", 0.0)))
			antes = e
		var seg := t
		anda(3.0)
		ok(a.fase == Encara.LENTE and seg > 0.8 * float(s.cfg.encara.fases[2]) / 1.2, "%s encarado chega até a lente (em %.0f s)" % [q[0], seg])
		ok(pulo < 0.09, "%s: o rosto não salta na lente (no máximo %.2f por quadro sem a falha da fita)" % [q[0], pulo])
		print("    medida: o desfoque anda no máximo %.2f num quadro" % embaca)
		ok(tela.mon.modulate == Color.WHITE, "%s: a tela não pisca nem apaga" % q[0])
		ok(not ouviu.any(func(o): return o.vol > 0.8 and not o.id.begins_with("v_") and not o.id.begins_with("ademar") and not o.id.begins_with("celia")), "%s: nenhum som estoura %s" % [q[0], ouviu.filter(func(o): return o.vol > 0.8).map(func(o): return o.id)])
		tela.vai("frente" if q[1] != "frente" else "sala")
		anda(0.5)
		ok(a.fase == Encara.PERTO and tela.cena.estado(s, "frente").get("rosto_lente", 0.0) == 0.0, "%s: desviou o olhar, e a lente fica livre" % q[0])


func _cadeira() -> void:
	abre(2)
	tela.sim.guarita.outro = {"ini": tela.sim.t, "dura": 12.0, "visto": -1.0, "qual": "outro"}
	anda(1.0)
	ok(not calado(), "alguém na sua cadeira: antes de olhar a CAM 0, tudo normal")
	tela.vai("guarita")
	anda(1.0)
	ok(calado() and not ouviu.any(func(o): return o.id.begins_with("susto")), "alguém na sua cadeira: o som da guarita some")
	tela.vai("sala")
	anda(1.0)
	ok(not calado(), "alguém na sua cadeira: fora da CAM 0 o som volta")


func _mascara() -> void:
	abre(1)
	aponta(poe("sala_poltrona_camera", "sala"))
	tela.vai("sala")
	var virou := 0
	var antes := -1.0
	for i in int(60.0 / DT):
		anda(DT)
		if tela.cena.mascara >= 0.0 and antes < 0.0:
			virou += 1
			ok(tela.cena.estado(tela.sim, "sala").atores.size() > 0, "o último da fila está na imagem quando vira a máscara")
		antes = tela.cena.mascara
	ok(virou == 1, "o último Lavador vira a máscara para a câmera uma vez (%d)" % virou)


## Cada evidência que se fotografa precisa ser aceita quando o objeto dela está no quadro, e recusada quando não está.
func _evidencias() -> void:
	for e in DB.dados.evidencias:
		if e.get("foto", false) or e.get("radio", false) or not Placas.existe(e.comodo):
			continue
		abre(int(e.noite))
		var s: NightSim = tela.sim
		s.t = s.hora_s(e.de) + 1.0
		if e.has("anomalia"):
			poe(e.anomalia, e.comodo)
		if e.get("quinto", false):
			s.quinto = true
		tela.vai(e.comodo)
		anda(0.5)
		var uv: Vector2 = tela.mon.placa.na_tela(e.ponto)
		ok(uv.x > 0.02 and uv.x < 0.98 and uv.y > 0.02 and uv.y < 0.98, "%s: o objeto aparece na câmera (%.2f, %.2f)" % [e.id, uv.x, uv.y])
		if e.has("anomalia"):
			var r: Dictionary = tela.mon.placa.recorte(DB.dados.visuais.get(e.anomalia, {}).get("imagem", e.anomalia), int(e.noite))
			ok(not r.is_empty() and Rect2(r.ret.x, r.ret.y, r.ret.z - r.ret.x, r.ret.w - r.ret.y).grow(0.02).has_point(uv), "%s: o ponto da mira está dentro do que muda na imagem" % e.id)
		tela._zoom(1.0, uv)
		ok(tela._enquadrada() == "", "%s: sem zoom não vale" % e.id)
		tela._zoom(2.5, uv + Vector2(0.09, -0.07))
		ok(tela._enquadrada() == e.id, "%s: enquadrada com zoom 2,5, um pouco fora do centro" % e.id)
		tela._zoom(4.0, Vector2(0.9 if uv.x < 0.5 else 0.1, 0.9 if uv.y < 0.5 else 0.1))
		ok(tela._enquadrada() != e.id, "%s: apontando para o canto oposto, não" % e.id)
		tela._zoom(2.5, uv)
		tela._registra()
		anda(0.3)
		ok(s.evidencias.has(e.id) and Profile.tem("evidencias", e.id), "%s: foi para o Arquivo" % e.id)


## Do interfone dá para olhar a CAM 0, que mostra a porta da guarita, e voltar à mesma conversa: a pista de "é gente?" está lá.
func _espia_a_cam0() -> void:
	abre(2)
	tela.vira("mesa")
	tela.sim.guarita.chama_interfone(tela.sim, "cracha_azul")
	tela.vai_monitor()
	anda(0.1)
	ok(tela._bt.guarita.rot.text == tr("G_INTERFONE") and tela._bt.guarita.aceso, "quem está nas câmeras vê o botão Guarita chamar")
	tela._bt.guarita.pressed.emit()
	var itf: InterfoneUI = tela.gua.interfone
	ok(itf.visible, "o botão já abre a conversa")
	itf._pergunta("QUEM")
	anda(1.0)
	itf.find_child("ver", true, false).pressed.emit()
	anda(1.0)
	ok(not tela.gua.visible and tela.sim.vendo("guarita") and not tela.sim.guarita.visita.is_empty(), "o botão do interfone leva à CAM 0, e a visita continua esperando")
	tela._bt.guarita.pressed.emit()
	anda(0.2)
	ok(itf.visible and itf._bt.QUEM.disabled and not itf._bt.CRACHA.disabled, "o botão Guarita volta para a conversa, com o que já foi perguntado")
	itf._decide("nao")
	anda(0.2)
	tela.vai("sala")
	anda(0.1)
	tela._bt.guarita.pressed.emit()
	ok(tela.gua.visible and not itf.visible and tela._bt.guarita.rot.text == tr("J_GUARITA") and not tela._bt.guarita.aceso, "sem visita, a guarita abre normal")


## A câmera fantasma: a comum não mostra ninguém; ela mostra, gasta bateria, e quem se vê nela se aponta como qualquer outra coisa.
func _fantasma() -> void:
	Profile.d.dias = []
	abre(1)
	ok(not tela._ferr.has("fant"), "Noite 1: a câmera fantasma ainda não foi liberada")
	tela.sim.roteiro._faz(tela.sim, DB.dados.eventos.filter(func(e): return e.id == "fant")[0])
	anda(0.2)
	ok(tela._ferr.has("fant") and tela.sim.ferramentas.has("fant"), "o Ademar libera, e o botão aparece")
	var rosa := poe("coz_fant_rosa", "cozinha")
	tela.vai("cozinha")
	anda(1.0)
	var e: Dictionary = tela.cena.estado(tela.sim, "cozinha")
	ok(e.anoms.is_empty() and not e.has("fantasmas"), "na câmera comum não há ninguém na cozinha")
	tela._ferramenta("fant")
	anda(3.2)
	e = tela.cena.estado(tela.sim, "cozinha")
	ok(e.fant and e.get("fantasmas", []).size() == 1 and e.fantasmas[0].fig.ends_with("_1"), "com a câmera fantasma, ela está lá, de frente para você")
	ok(not tela.cena.estado(tela.sim, "cozinha", true).has("fantasmas"), "a telinha continua sem mostrar ninguém")
	anda(4.6)
	e = tela.cena.estado(tela.sim, "cozinha")
	ok(e.fantasmas.size() == 1 and e.fantasmas[0].fig.ends_with("_1") and e.fantasmas[0].forca > 0.9, "e não se mexe nos primeiros segundos, com você olhando")
	ok(tela._dica.visible or Profile.tem("dias", "fant_2"), "a primeira vez ensina a apontar quem aparece")
	var b: float = tela.sim.bateria
	ok(b < 0.75, "a bateria desce (%.2f)" % b)
	anda(11.0)
	ok(not tela.cena.fant and not tela.sim.ligadas.fant, "sem bateria, ela desliga sozinha")
	tela._ferramenta("fant")
	anda(2.0)
	ok(not tela.cena.fant, "vazia, não liga")
	anda(9.0)
	tela._ferramenta("fant")
	anda(2.0)
	ok(tela.cena.fant, "com um quarto de carga, liga de novo")
	ok(aponta(rosa) == "", "dá para apontar")
	anda(30.0)
	ok(not tela.sim.ativas.any(func(a): return a.id == "coz_fant_rosa") and tela.sim.erros == 0, "os Lavadores levam a figura embora")
	abre(3)
	tela._ferramenta("term")
	anda(2.0)
	ok(tela.cena.term, "a térmica liga")
	tela._ferramenta("fant")
	anda(2.0)
	ok(tela.cena.fant and not tela.cena.term, "a câmera fantasma troca de lugar com a térmica")
	poe("sala_poltrona_camera", "sala").falsa = true
	tela.vai("sala")
	anda(2.0)
	ok(not tela.cena.estado(tela.sim, "sala").has("fantasmas"), "alucinação não tem ninguém atrás")


## O Arquivo guarda o que se viu: nenhuma ficha pode mostrar o cômodo sem nada.
func _fichas() -> void:
	var arq: GDScript = load("res://scripts/ui/tela_arquivo.gd")
	var vazias := []
	var vistas := 0
	for x in DB.dados.anomalias:
		var v: Dictionary = DB.dados.visuais.get(x.id, {})
		var c: String = x.comodo if x.comodo != "*" else "sala"
		if v.get("tipo", "") == "som" or v.get("modo", "") == "repete" or not Placas.existe(c) or not DB.dados.tem_visual(x.id):
			continue
		var n := int(x.noites[0])
		if x.tipo == "invasor":                                        # o roubo é uma fita que roda: em algum momento dela eles estão na imagem
			var pl := Ladroes.ensaio(DB.dados, x.id)
			vistas += 1
			if pl.is_empty() or not range(int(pl.dura)).any(func(q): return not Ladroes.do_ensaio(DB.dados, pl, x.id, float(q)).atores.is_empty()):
				vazias.append(x.id)
			continue
		var e: Dictionary = arq._retrato(x.id, c, n, 2 if x.has("passos") else 0)
		var r := Visual.de(x.id, e.anoms[0].t, 0, Placas.abre(c), n, e.anoms[0])
		vistas += 1
		if not r.recs.any(func(q): return q.m > 0.3) and r.pesos == Vector4.ONE and r.camera == "" and r.calor.is_empty() and e.get("fantasmas", []).is_empty() and e.atores.is_empty():
			vazias.append(x.id)
	ok(vazias.is_empty() and vistas > 60, "nenhuma das %d fichas do Arquivo mostra o cômodo vazio %s" % [vistas, vazias])


## A cadeira que balança sozinha: a avó da foto está sentada nela, no mesmo ângulo, a cada quadro.
func _quem_balanca() -> void:
	for q in [["vo_cadeira_balanca", "vo", 1], ["davi_cavalinho", "davi", 2], ["frente_balanco", "frente", 2]]:
		var fig: Dictionary = DB.dados.fantasmas.get(DB.dados.visuais[q[0]].fantasma.fig, {})
		if not DB.dados._sala_nova(q[1]):
			print("    pulado ", q[0], ": a arte nova desse lugar ainda está na fila")
			continue
		if fig.is_empty() or fig.get("v", []).size() < 5 or not Placas.existe(q[1]):
			ok(false, "%s: ainda sem a figura de quem balança" % q[0])
			continue
		abre(q[2])
		if not tela.sim.ferramentas.has("fant"):
			tela.sim.ferramentas.append("fant")
		poe(q[0], q[1])
		tela.vai(q[1])
		tela._liga("fant", true)
		var fora := 0
		var angulos := {}
		for i in 160:
			anda(DT)
			var e: Dictionary = tela.cena.estado(tela.sim, q[1])
			var x: Dictionary = e.anoms.filter(func(a): return a.id == q[0])[0]
			var v := Visual.de(q[0], x.t, x.sem, tela.mon.placa, q[2], x)
			var ang: float = 0.0 if v.recs.is_empty() else tela.mon.placa.quadros(q[0], q[2])[v.recs[0].q]
			var g: Dictionary = e.fantasmas[0]
			var n: int = int(String(g.fig).get_slice("_", String(g.fig).get_slice_count("_") - 1)) % fig.v.size()
			angulos[ang] = true
			if absf(float(fig.v[n]) - ang) > 0.05:
				fora += 1
		ok(fora == 0 and angulos.size() >= 5, "%s: quem está sentado balança junto (%d ângulos, %d quadros fora)" % [q[0], angulos.size(), fora])


## Decorar a casa é com você: a dica aparece uma vez em cada noite, e nenhuma ferramenta mostra como o cômodo era.
func _decora() -> void:
	Profile.d.dias = []
	for n in [1, 2, 3]:
		abre(n)
		tela.vai("sala")
		anda(6.0)
		ok(tela._dica.visible and tela._dica.text == tr("T_DECORA" if n == 1 else "T_DECORA_2"), "noite %d: a dica manda decorar a casa" % n)
		ok(tela._ferr.keys() == [[], ["fant", "mic", "caixa"], ["fant", "term", "mic", "caixa"]][n - 1], "noite %d: ferramentas na tela %s" % [n, tela._ferr.keys()])
		abre(n)
		tela.vai("sala")
		anda(6.0)
		ok(not tela._dica.visible, "noite %d: na segunda vez, a dica não volta" % n)
	Profile.d.dias = []
	Profile.d.tutorial = false                                         # primeira vez: primeiro trocar de câmera, depois decorar
	abre(1)
	anda(5.0)
	ok(tela._dica.visible and String(tela._dica.get_meta("k")).begins_with("T_CAMERAS"), "primeira noite: a dica ensina a trocar de câmera")
	tela.vai("sala")
	anda(0.2)
	ok(tela._dica.visible and tela._dica.text == tr("T_DECORA"), "trocou de câmera: agora, decorar")
	Profile.d.tutorial = true


## Saem três, na Noite 3, com as imagens de verdade: o quarto fica no canto do cômodo, inteiro na câmera. Depois, saem cinco.
func _a_conta() -> void:
	for c in DB.dados.caminhos:
		if not Placas.existe(c):
			continue
		abre(3)
		var s: NightSim = tela.sim
		s.t = s.hora_s("02:21")
		s.roteiro._faz(s, {"acao": "saem_tres", "dura_ate": 80, "volta": 140})
		tela.vai(c)
		s.reportar(c)
		var fim := t + 60.0
		while s.lavadores.quantos == 4 and t < fim:
			anda(0.5)
		ok(s.lavadores.quantos == 3 and s.na_sala(c).any(func(a): return a.id == "lav_quarto"), "%s: saem três, e o quarto fica" % c)
		anda(1.0)
		var q: Array = DB.dados.caminhos[c].canto
		var z: float = q[2] if q.size() > 2 else 0.0
		for h in [0.9, 1.8]:
			var uv: Vector2 = tela.mon.placa.na_tela([q[0], q[1], z + h])
			ok(uv.x > 0.03 and uv.x < 0.97 and uv.y > 0.03 and uv.y < 0.97, "%s: ele aparece na câmera, a %.1f m do chão (%.2f, %.2f)" % [c, h, uv.x, uv.y])
		aponta(s.na_sala(c).filter(func(a): return a.id == "lav_quarto")[0])
		fim = t + 60.0
		while s.lavadores.quantos == 3 and t < fim:
			anda(0.5)
		ok(s.lavadores.quantos == 4 and not s.na_sala(c).any(func(a): return a.id == "lav_quarto"), "%s: apontar para ele traz o quarto de volta" % c)
	abre(3)
	var z3: NightSim = tela.sim
	z3.t = z3.hora_s("04:30")
	z3.roteiro._faz(z3, {"acao": "saem_cinco", "dura_ate": 40})
	z3.reportar("sala")
	var ate := t + 60.0
	while z3.lavadores.quantos == 4 and t < ate:
		anda(0.5)
	ok(z3.lavadores.quantos == 5, "depois, saem cinco")
