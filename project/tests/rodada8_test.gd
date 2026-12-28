extends Node
## Rodada 8: a regra de cada noite, quem toca o interfone, os poderes, os vales, o plantão curto e o tempo no laudo. Sem janela.
## so=regras,visitas roda só esses grupos.

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func corre(s: NightSim, seg: float) -> Array:
	var ev := []
	for i in int(round(seg / NightSim.DT)):
		s.tick()
		ev.append_array(s.tira_eventos())
	return ev


## Uma noite parada, sem sorteio nenhum, com as regras pedidas.
func calma(n: int, op := {}) -> NightSim:
	op.merge({"regras": false})
	var s := NightSim.new().inicia(D, n, 7, op)
	s.director.prox = INF
	s.vultos.prox = INF
	s.avo.em = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.guarita.marcados = []
	s.t = 30.0
	return s


func pronto_para(id: String, n: int) -> NightSim:
	var s := calma(n, {"regras": [id]})
	var r: Dictionary = s.regra.hoje[0] if not s.regra.hoje.is_empty() else {"v": {}}
	if r.v.has("de"):
		s.t = s.hora_s("%02d:00" % int(r.v.de)) + 4.0
		s.regra._hora = int(r.v.de)
	return s


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	var so := []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_regras, _sorteio, _visitas, _poderes, _vales, _curto, _demora, _textos]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			var ini := Time.get_ticks_msec()
			f.call()
			print("medida: grupo %s %.1f s" % [f.get_method().trim_prefix("_"), (Time.get_ticks_msec() - ini) / 1000.0])
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


func _outra(s: NightSim, f: Callable) -> String:
	return s.cameras.filter(f)[0]


func _vira(s: NightSim) -> void:                                  # o relógio passa de uma hora cheia
	s.t = s.hora_s("%02d:00" % (int(s.hora()) + 1)) - 0.5
	corre(s, 1.0)


func _nasce(s: NightSim, f: Callable, c := "", percebe := false) -> Dictionary:
	for d in D.anomalias:
		if f.call(d) and s.cameras.has(d.comodo) and (c == "" or d.comodo == c) and s.na_noite(d) and not d.get("especial", false) and not d.has("evidencia") and d.comodo != "guarita" and (percebe or Encara.percebe(d) == 0):
			s.nasce(d, d.comodo)
			return s.ativas[-1]
	return {}


## O jeito errado de jogar cada tipo de regra. Depois dele, ela tem de estar quebrada; antes, não.
func _quebra(s: NightSim, r: Dictionary) -> void:
	var v: Dictionary = r.v
	match r.tipo:
		"nao_olha":
			s.olhar(v.c)
			corre(s, 2.5)
		"pares":
			s.olhar(_outra(s, func(c): return c != "guarita" and int(D.comodos[c].cam) % 2 != int(v.par)))
			corre(s, 2.5)
		"olha_hora", "janela_hora", "minimo":
			if r.tipo == "olha_hora":
				s.olhar(_outra(s, func(c): return c != v.c and c != "guarita"))
			s.t = s.hora_s("02:00")
			s.regra._hora = 2
			r.visto = 0.0
			_vira(s)
		"demora":
			corre(s, float(v.seg) + 1.5)
		"vizinhas":
			s.olhar("sala")
			corre(s, 1.0)
			s.regra.hoje[0].quebras = 0
			s.regra.hoje[0].ult = -INF
			s.olhar("cozinha")
		"volta":
			s.olhar("sala")
			corre(s, 0.5)
			s.olhar("vo")
			corre(s, 0.5)
			s.olhar("sala")
		"primeira":
			s.olhar(_outra(s, func(c): return c != v.c))
			_vira(s)
			s.olhar(_outra(s, func(c): return c != v.c and c != s.camera))
		"vira_hora":
			s.olhar("sala")
			_vira(s)
			corre(s, float(v.seg) + 1.0)
		"sem_ferramenta":
			s.liga("fant", true)
			corre(s, 7.0)
		"sem_mic":
			s.liga("mic", true)
		"janela_nunca":
			s.virar("janela")
		"janela_max":
			s.virar("janela")
			corre(s, 1.0)
			s.olhar("sala")
			corre(s, 1.0)
			s.virar("janela")
		"radio_off":
			corre(s, 13.0)
		"radio_ouve":
			s.guarita.voz = {"id": "x", "ini": s.t, "fim": s.t + 20.0}
			s.guarita.liga_radio(s, false)
		"telefone":
			s.guarita.toque = {"ini": s.t, "vezes": 3, "falso": true}
			corre(s, 30.0)
		"ninguem":
			s.guarita.chama_interfone(s, "padeiro")
			s.guarita.decide(s, "abrir")
		"primeiro":
			s.guarita.chama_interfone(s, "moca")
			s.guarita.decide(s, "nao")
		"sem_nome":
			s.guarita.chama_interfone(s, "coveiro")
			s.guarita.abre_interfone(s)
			s.guarita.pergunta(s, "QUEM")
		"confere":
			s.guarita.chama_interfone(s, "padeiro")
			s.guarita.decide(s, "nao")
		"dela", "normal":
			var a := _nasce(s, func(d): return r.tipo == "dela" or d.tipo == v.tipo, v.get("c", ""))
			ok(not a.is_empty() and s.contam() == 0, "%s: o que é de hoje não conta (%s)" % [r.id, a.get("id", "nada")])
			s.reportar(a.comodo, Robo.onde(s, a))
		"corpo":
			var a := _nasce(s, func(d): return d.tipo == "corpo", "", true)
			s.olhar(_outra(s, func(c): return c != a.comodo and c != "guarita"))
			corre(s, float(v.seg) + 1.0)
		"um_por_vez", "nao_repete", "licenca":
			s.regra.reportou(s, "sala", {"gente": false, "n": []})
			if r.tipo == "um_por_vez":
				s.lavadores.chama(s, "sala", Vector2(0.5, 0.5))
				corre(s, 3.0)
			s.regra.reportou(s, "sala", {"gente": false, "n": []})
		"maximo":
			for i in int(v.n) + 1:
				s.regra.reportou(s, "sala", {"gente": false, "n": []})
		"resolve":
			s.t = s.hora_s("%02d:00" % (int(v.ate) - 1)) + 1.0
			s.regra._hora = int(v.ate) - 1
			_vira(s)
		"van":
			s.olhar("sala")
			s.reportar("sala", Vector2(0.5, 0.5))
			for i in 3000:
				s.tick()
				if r.quebras > 0:
					break
		"casa_limpa":
			var a := _nasce(s, func(d): return d.tipo == "movimento")
			s.tira(a.n)
			corre(s, float(v.seg) + 1.0)


func _regras() -> void:
	ok(D.regras_noite.size() >= 45, "%d regras de uma noite só" % D.regras_noite.size())
	var mudas := []
	var inteiras := []
	for d in D.regras_noite:
		var n := int(d.noites[-1])
		if d.tipo in ["mod", "dobro"]:                               # estas não se quebram: mudam a noite
			if not (d.has("efe") or d.has("traz") or d.has("marca") or d.tipo == "dobro"):
				mudas.append(d.id)
			continue
		var s := pronto_para(d.id, n)
		if s.regra.hoje.size() != 1:
			mudas.append(d.id + " não entrou")
			continue
		var r: Dictionary = s.regra.hoje[0]
		if r.quebras != 0:
			mudas.append(d.id + " já começou quebrada")
		_quebra(s, r)
		if r.quebras < 1:
			mudas.append(d.id)
		elif s.cerco.extras.is_empty():
			inteiras.append(d.id)
	ok(mudas.is_empty(), "o jeito errado de jogar quebra cada regra %s" % [mudas])
	ok(inteiras.is_empty(), "e quebrar chama Ela para mais perto %s" % [inteiras])
	# quem obedece: uma hora sem quebrar a afasta
	var s := pronto_para("de_hora", 2)
	s.olhar(s.regra.hoje[0].v.c)
	s.t = s.hora_s("01:00") - 10.0
	var ev := corre(s, 12.0)
	ok(s.regra.hoje[0].quebras == 0 and ev.any(func(e): return e.e == "regra" and e.como == "hora"), "uma hora inteira obedecendo: ela recua, e a tela avisa")
	ok(s.regra.paga() == int(s.regra.hoje[0].d.paga), "regra guardada paga vales (%d)" % s.regra.paga())
	# a telinha tapada e a seta que pula
	s = pronto_para("proibida", 2)
	var c: String = s.regra.hoje[0].v.c
	ok(s.regra.tapada(s, c) and s.regra.barra(s, c) and not s.regra.barra(s, _outra(s, func(x): return x != c)), "na hora dela, a câmera proibida fica tapada e a seta passa direto")
	s.t = s.hora_s("%02d:00" % int(s.regra.hoje[0].v.ate)) + 5.0
	ok(not s.regra.tapada(s, c), "e destapa quando a hora passa")
	s = pronto_para("dobro", 2)
	var a := _nasce(s, func(d): return d.tipo in ["movimento", "aparelho", "imagem", "luz", "abertura"], s.regra.hoje[0].v.c)
	ok(not a.is_empty() and s.regra.a_mais(s) == 1, "no cômodo que vale por dois, uma coisa errada pesa como duas")
	s = calma(2, {"regras": ["apagao"]})
	ok(s.regra.hoje.size() == 1, "a regra do apagão entra")
	s = NightSim.new().inicia(D, 2, 7, {"regras": ["apagao"]})
	ok(s.guarita.marcados.filter(func(q): return q.faz == "queda").size() == 2, "e marca duas quedas de luz")


## Em muitas partidas: sempre há regra, nunca duas da mesma família, e elas mudam de uma para outra.
func _sorteio() -> void:
	var viu := {}
	var ruim := []
	var iguais := 0
	var ant := []
	for i in 90:
		var n := 1 + i % 3
		var s := NightSim.new().inicia(D, n, 500 + i)
		var ids := s.regra.hoje.map(func(r): return r.id)
		for x in ids:
			viu[x] = true
		var q: Array = s.cfg.regras
		if ids.size() < int(q[0]) or ids.size() > int(q[1]):
			ruim.append([n, ids])
		var g := []
		for r in s.regra.hoje:
			for e in r.d.grupo:
				if g.has(e):
					ruim.append(ids)
				g.append(e)
			for k in ["de", "ate"]:
				if r.v.has(k) and (int(r.v[k]) < 1 or int(r.v[k]) > 6):
					ruim.append([r.id, r.v])
		iguais += 1 if ids == ant else 0
		ant = ids
	ok(ruim.is_empty(), "toda noite tem a sua conta de regras, sem duas da mesma família %s" % [ruim.slice(0, 3)])
	ok(viu.size() >= 40 and iguais <= 2, "em 90 partidas apareceram %d regras diferentes; repetiu a da noite anterior %d vezes" % [viu.size(), iguais])
	ok(NightSim.new().inicia(D, 1, 3, {"tutorial": true}).regra.hoje.is_empty(), "na aula, só as regras de sempre")


## Cada visita muda uma coisa que nenhuma outra muda. Gente ajuda; quem não é gente atrapalha.
func _visitas() -> void:
	var gente := 0
	var vultos := 0
	var jeitos := {}
	var ruim := []
	for id in D.visitantes:
		if id == "comum":
			continue
		var v: Dictionary = D.visitantes[id]
		gente += 1 if v.gente else 0
		vultos += 0 if v.gente else 1
		var s := calma(3)
		s.lavadores.chama(s, "sala", Vector2(0.5, 0.5))
		s.lavadores.chama(s, "vo", Vector2(0.5, 0.5))
		var de_antes := s.guarita.marcados.size()
		var pr := s.director.prox
		s.director.prox = s.t + 5.0
		s.guarita.chama_interfone(s, id)
		s.guarita.decide(s, "abrir")
		var ev := s.tira_eventos()
		var muda := s.guarita.marcados.size() > de_antes or not s.efe.soltos.is_empty() or not s.efe.fixos.is_empty() or s.director.prox > s.t + 20.0 or s.de_graca > 0 or s.bloqueio > 0.0 or s.guarita.nelson != "" or ev.any(func(e): return e.e == "fila_cancelada") or s.cerco.alvo(s) > 0
		if not muda or not ev.any(func(e): return e.e == "efeito"):
			ruim.append(id)
		var j: String = JSON.stringify(v.abrir)
		if jeitos.has(j):
			ruim.append([id, "faz o mesmo que", jeitos[j]])
		jeitos[j] = id
		if v.gente == s.quebrou.has(3):
			ruim.append([id, "regra 3"])
		# não abrir: nada acontece com quem é gente
		s = calma(3)
		s.guarita.chama_interfone(s, id)
		s.guarita.decide(s, "nao")
		if v.gente and s.cerco.alvo(s) > 0:
			ruim.append([id, "cobrou por não abrir"])
	ok(gente + vultos >= 20 and gente >= 8 and vultos >= 8, "%d visitas: %d de gente e %d que não são gente" % [gente + vultos, gente, vultos])
	ok(ruim.is_empty(), "cada uma muda uma coisa só dela %s" % [ruim])
	# os efeitos com hora acabam
	var s := calma(3)
	s.guarita.chama_interfone(s, "motorista")
	s.guarita.decide(s, "abrir")
	var com := s.efe.x("ritmo")
	corre(s, float(D.visitantes.motorista.abrir.efeito.dura) + 5.0)
	ok(com < 1.0 and is_equal_approx(s.efe.x("ritmo"), 1.0), "a van de motor ligado apressa a equipe (%.2f), e depois passa" % com)
	s = calma(3)
	s.guarita.chama_interfone(s, "coveiro")
	s.guarita.decide(s, "abrir")
	ok(s.de_graca == 3, "a pá do coveiro: três chamados à toa de graça")
	s = calma(3)
	_nasce(s, func(d): return d.tipo == "movimento")
	s.guarita.chama_interfone(s, "carteiro")
	s.guarita.decide(s, "abrir")
	var ev := corre(s, 200.0).filter(func(e): return e.e == "sopro")
	ok(not ev.is_empty() and ev[0].comodo == s.ativas[0].comodo, "o carteiro diz a câmera certa")
	s = calma(3)
	s.guarita.chama_interfone(s, "voce")
	s.guarita.decide(s, "abrir")
	ok(corre(s, 260.0).any(func(e): return e.e == "chamado" and e.get("outro", false)), "o outro você chama a equipe à toa")


func _poderes() -> void:
	var s := calma(2, {"melhorias": {"olho": 5, "equipe": 5, "porta": 5, "nervo": 5, "escuta": 5}})
	ok(s.poderes.tem.size() == 5, "cinco linhas cheias, cinco poderes")
	var a := _nasce(s, func(d): return d.tipo == "movimento")
	s.tira_eventos()
	ok(s.poderes.usa(s, "varredura") and s.poderes.varre.onde == [a.comodo] and not s.poderes.usa(s, "varredura"), "varredura: acende a câmera certa, e só recarregada de novo")
	corre(s, 8.0)
	ok(s.poderes.varre.is_empty() and s.poderes.falta(s, "varredura") > 0.9, "e apaga em poucos segundos")
	var tempo := func(com: bool) -> float:
		var z := calma(2, {"melhorias": {"equipe": 5} if com else {}})
		if com:
			z.poderes.usa(z, "sirene")
		z.lavadores.chama(z, "vo", Vector2(0.5, 0.5))
		var t := 0.0
		while z.lavadores.estado != "limpando" and t < 200.0:
			corre(z, 0.5)
			t += 0.5
		return t
	var sem: float = tempo.call(false)
	var com: float = tempo.call(true)
	ok(com <= 8.0 and com < sem * 0.5, "sirene: a equipe chega em %.0f s, e não em %.0f" % [com, sem])
	s.director.prox = s.t + 1.0
	s.poderes.usa(s, "folego")
	var n := s.ativas.size()
	corre(s, 19.0)
	ok(s.poderes.parada_ate > 0.0 and s.ativas.size() == n and s.cerco.tempo == 0.0, "fôlego: vinte segundos sem nada mudar")
	s = calma(2, {"melhorias": {"porta": 5}})
	s.cerco.empurra(s, 5, 900.0, true)
	var ev := corre(s, s.cerco.limite + 30.0)
	ok(s.acabou == "" and ev.any(func(e): return e.e == "poder" and e.id == "tranca"), "tranca de sal: ela não entra na primeira vez")
	s.cerco.empurra(s, 5, 900.0, true)
	corre(s, 120.0)
	ok(s.acabou == "contaminado", "na segunda, entra")
	s = calma(2, {"melhorias": {"escuta": 5}})
	a = _nasce(s, func(d): return d.tipo == "movimento")
	ev = corre(s, 330.0).filter(func(e): return e.e == "sopro")
	ok(not ev.is_empty() and ev[0].comodo == a.comodo, "com o rádio ligado, o Doze sopra a câmera certa")
	s = calma(2, {"melhorias": {"porta": 4}, "regras": ["silencio"]})
	s.perdoes = int(s.efe.soma("perdoa_regra"))
	s.liga("mic", true)
	ok(s.regra.hoje[0].quebras == 1 and s.cerco.extras.is_empty(), "o santinho segura a primeira regra quebrada")


func _vales() -> void:
	var p := {"vales": 0, "melhorias": {}}
	ok(Vales.troca(D, p, "olho") == 0, "sem vale, não leva")
	p.vales = 1000
	var gasto := 0
	for i in 5:
		gasto += Vales.preco(D, p.melhorias, "olho")
		Vales.troca(D, p, "olho")
	ok(p.melhorias.olho == 5 and p.vales == 1000 - gasto and Vales.troca(D, p, "olho") == 0, "uma linha inteira custa %d vales, e acaba no quinto" % gasto)
	var tab: Dictionary = D.melhorias.vales
	var noite: Dictionary = Vales.conta(tab, {"venceu": true, "noite": 2, "letra": "A", "horas": 6.0, "regras": 10})
	var curto: Dictionary = Vales.conta(tab, {"venceu": true, "noite": 2, "cobertura": 2, "letra": "A", "horas": 3.0, "regras": 10})
	var perdeu: Dictionary = Vales.conta(tab, {"venceu": false, "noite": 2, "letra": "D", "horas": 4.0, "regras": 10})
	ok(noite.total > curto.total and curto.total * 2 <= noite.total * 1.3 and perdeu.total > 0 and perdeu.total <= 8, "noite inteira paga %d, plantão curto %d, derrota %d" % [noite.total, curto.total, perdeu.total])
	ok(gasto / noite.total >= 1 and gasto / noite.total <= 4, "a primeira linha se completa em umas %.1f noites" % (float(gasto) / noite.total))
	ok(not Vales.aberto({"noite": 1, "finais": []}, 1) and Vales.aberto({"tutorial": true, "noite": 1, "finais": ["contaminado"]}, 1) and not Vales.aberto({"noite": 2, "finais": []}, 3) and not Vales.aberto({"noite": 3, "finais": ["contaminado"]}, 4) and Vales.aberto({"noite": 3, "finais": ["lavado"]}, 4), "os plantões abrem um a um; perder não abre o último")


## Quinze minutos, das três às seis; sem nada da história.
func _curto() -> void:
	for n in [1, 2, 3, 4]:
		var s := NightSim.new().inicia(D, 1, 40 + n, {"cobertura": n})
		s.cerco.limite = INF
		s.virar("mesa")                                              # ninguém olhando: ninguém percebe
		var q: Dictionary = D.noites.cobertura[str(n)]
		var hist := []
		var ev := []
		var falas := []
		while s.acabou == "" and s.t < 1000.0:
			s.cerco.tempo = 0.0
			s.tick()
			for e in s.tira_eventos():
				if e.e == "nasceu" and (D.por_id[e.id].has("evidencia") or D.por_id[e.id].get("historia", false) and e.id.begins_with("h_")):
					hist.append(e.id)
				if e.e == "evidencia":
					hist.append(e.id)
				if e.e == "fala":
					falas.append(e.fala)
			if s.contam() > 2:
				s.tira(s.ativas[0].n)
		ok(s.acabou == "sol" and absf(s.t - 900.0) < 2.0 and s.noite == int(q.noite), "plantão %d: casa da Noite %d, %.0f minutos, termina com o sol (%s)" % [n, s.noite, s.t / 60.0, s.acabou])
		ok(hist.is_empty() and s.evidencias.is_empty(), "nada dele entra na história %s" % [hist])
		ok(s.regra.hoje.size() >= 1, "e também tem regra de hoje (%d)" % s.regra.hoje.size())
	var s := NightSim.new().inicia(D, 1, 3, {"cobertura": 3})
	ok(s.relogio().begins_with("03:00") and s.cfg.data == "20-12-1998", "começa às três, no dia 20 de dezembro de 1998")


## "Ficou 6 minutos atrás da cortina."
func _demora() -> void:
	TranslationServer.set_locale("pt_BR")
	ok(Demora.frase({"ficou": 362.0, "visitas": 0, "lugar": "cortina", "tipo": "presenca", "comodo": "sala"}) == "Ficou 6 minutos atrás da cortina.", Demora.frase({"ficou": 362.0, "visitas": 0, "lugar": "cortina", "tipo": "presenca", "comodo": "sala"}))
	ok(Demora.frase({"ficou": 41.0, "visitas": 2, "lugar": "nao_existe", "tipo": "luz", "comodo": "porao"}) == "Ficou 40 segundos no porão. Você passou por ali 2 vezes sem ver.", "lugar sem nome: diz o cômodo")
	ok(Demora.frase({"comodo": "sala"}) == "", "chamado à toa não tem tempo")
	var s := calma(2)
	var a := _nasce(s, func(d): return d.tipo == "movimento")
	corre(s, 60.0)
	s.olhar(a.comodo)
	corre(s, 1.0)
	s.reportar(a.comodo, Robo.onde(s, a))
	corre(s, 120.0)
	var l: Dictionary = s.laudos[-1] if not s.laudos.is_empty() else {}
	ok(l.has("ficou") and absf(float(l.get("ficou", 0.0)) - 61.0) < 2.0, "o tempo do laudo vai até você apontar, e não até a equipe chegar (%.0f s)" % float(l.get("ficou", -1)))
	s = calma(2)
	a = _nasce(s, func(d): return d.tipo == "movimento")
	ok(s.onde_falta() == [a.comodo], "a derrota sabe em que câmera ficou coisa errada")


## Toda regra, visita, peça e turno tem texto nas duas línguas.
func _textos() -> void:
	var falta := []
	for lg in ["pt_BR", "en"]:
		TranslationServer.set_locale(lg)
		var k := []
		for d in D.regras_noite:
			k.append_array(["RN_" + d.id, "RN_%s_C" % d.id])
			var s := calma(int(d.noites[-1]), {"regras": [d.id]})
			for r in s.regra.hoje:
				for c in [true, false]:
					var f := Bilhete.frase(r, D, c)
					if f.contains("{") or f.contains("  ") or f.contains("CAM 0 proib") or f.contains(" às 1h") or f.contains("Das 1h"):
						falta.append([d.id, f])
		for id in D.visitantes:
			if id == "comum":
				continue
			k.append_array(["V_" + id, "V_%s_ABRIU" % id, "V_%s_NAO" % id, "EFE_" + id])
			for p in D.visitantes[id].perguntas:
				k.append("V_%s_%s" % [id, p])
				if tr("V_P_%s_%s" % [id, p]) == "V_P_%s_%s" % [id, p]:
					k.append("V_P_" + p)
		for l in D.melhorias.linhas:
			k.append("W_L_" + l.id)
			for i in 5:
				k.append_array(["W_%s_%d" % [l.id, i + 1], "W_%s_%d_D" % [l.id, i + 1]])
		for x in k:
			if tr(x) == x:
				falta.append(lg + " " + x)
	ok(falta.is_empty(), "nenhum texto faltando ou torto %s" % [falta.slice(0, 12)])
