extends Node
## Rodada 9: o turno guardado, os chamados à toa que matam, a câmera fantasma (só depois de entregue; quem é da casa não olha), os vultos e a visita errada. Sem janela.
## so=guarda,marcas roda só esses grupos.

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


## Uma noite parada, sem sorteio nenhum.
func calma(n: int, op := {}) -> NightSim:
	op.merge({"regras": false})
	var s := NightSim.new().inicia(D, n, 7, op)
	s.director.prox = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.guarita.marcados = []
	s.t = 30.0
	return s


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	var so := []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_guarda, _marcas, _so_com_ela, _moradores, _nao_olham, _vultos, _errada, _letras, _escuta, _termica, _quarto, _avo]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			var ini := Time.get_ticks_msec()
			f.call()
			print("medida: grupo %s %.1f s" % [f.get_method().trim_prefix("_"), (Time.get_ticks_msec() - ini) / 1000.0])
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Joga um trecho com os mesmos comandos: olha as câmeras em ordem, reporta o que há e erra de vez em quando.
func _joga(s: NightSim, seg: float) -> Array:
	var fim := s.t + seg
	var ev := []
	while s.t < fim and s.acabou == "":
		var k := int(s.t / 9.0)
		if absf(fposmod(s.t, 9.0)) < NightSim.DT:
			s.olhar(s.cameras[k % s.cameras.size()])
			var la := s.na_sala(s.camera)
			if not la.is_empty() and k % 3 != 0:
				s.reportar(s.camera, Mira.alvo(s, la[0]))
			elif k % 11 == 0:
				s.reportar(s.camera, Vector2(0.02, 0.98))
		s.tick()
		for e in s.tira_eventos():
			ev.append(var_to_str(e))
	return ev


## Sair no meio e voltar dá a mesma noite que não ter saído: os mesmos acontecimentos, na mesma hora.
func _guarda() -> void:
	for q in [[1, 500.0, {}], [2, 260.0, {}], [3, 1000.0, {}], [2, 300.0, {"cobertura": 2}]]:
		var op: Dictionary = q[2].duplicate()
		op["minutos"] = 30.0
		var a := NightSim.new().inicia(D, q[0], 41, op.duplicate(true))
		_joga(a, q[1])
		if a.acabou != "":
			ok(false, "noite %d acabou antes de guardar (%s)" % [q[0], a.acabou])
			continue
		ok(Guarda.salva(op, a, {"x": 1}), "noite %d: o turno foi guardado" % q[0])
		var g := Guarda.le()
		ok(not g.is_empty() and int(g.noite) == q[0] and g.hora == a.relogio() and g.tela.x == 1, "noite %d: e o arquivo abre (%s)" % [q[0], g.get("hora", "?")])
		var b := NightSim.new().inicia(D, q[0], 41, g.op.duplicate(true))
		ok(Guarda.desempacota(b, g.sim), "noite %d: a noite volta inteira" % q[0])
		ok(b.t == a.t and b.camera == a.camera and b.ativas.size() == a.ativas.size() and b.erros == a.erros and b.marcas == a.marcas, "noite %d: mesma hora, mesma câmera, as mesmas coisas na casa" % q[0])
		var ea := _joga(a, 240.0)
		var eb := _joga(b, 240.0)
		var dif := -1
		for i in mini(ea.size(), eb.size()):
			if ea[i] != eb[i]:
				dif = i
				break
		ok(ea.size() == eb.size() and dif < 0, "noite %d: e segue igual a quem não saiu (%d acontecimentos)%s" % [q[0], ea.size(), "" if dif < 0 else " · primeiro diferente: %s ≠ %s" % [ea[dif].left(160), eb[dif].left(160)]])
	Guarda.apaga()
	ok(Guarda.le().is_empty(), "apagado, não há turno para voltar")
	var f := FileAccess.open(Guarda.ARQ, FileAccess.WRITE)
	f.store_string("isto não é um turno guardado")
	f.close()
	ok(Guarda.le().is_empty(), "arquivo estragado é como não haver nenhum")
	Guarda.apaga()


## Chamar à toa demais mata: a equipe vem buscar. Com aviso a cada vez, um perdão por hora, e nunca depois da escolha final.
func _marcas() -> void:
	for n in [1, 2, 3]:
		var s := calma(n)
		var max_ := s.marcas_max()
		var avisos := 0
		var veio := false
		for i in max_:
			s.erros = 0
			s.bloqueio = 0.0
			s._marca()
			for e in s.tira_eventos():
				avisos += int(e.e == "marca")
				veio = veio or e.e == "vem_buscar"
			if i < max_ - 1:
				ok(not veio and s.acabou == "", "noite %d: %d de %d ainda não é o fim" % [n, i + 1, max_]) if i == max_ - 2 else null
		ok(avisos == max_ and veio, "noite %d: cada chamado à toa avisa a conta, e no %dº eles saem da van" % [n, max_])
		corre(s, float(s.cfg.busca) - 1.0)
		ok(s.acabou == "", "noite %d: dá tempo de ver chegando" % n)
		corre(s, 2.0)
		ok(s.acabou == "contaminado" and s.causa == "chamados", "noite %d: e levam você (%s, %s)" % [n, s.acabou, s.causa])
	var s := calma(2)
	s._marca()
	s._marca()
	s.tira_eventos()
	var ev := corre(s, float(s.cfg.marca_passa) + 1.0)
	ok(s.marcas == 1 and ev.any(func(e): return e.e == "marca" and e.saiu), "de tempos em tempos, um é esquecido (%d)" % s.marcas)
	s = calma(1)
	s.reportar("sala", Vector2(0.5, 0.5))
	corre(s, 90.0)
	ok(s.marcas == 1, "um chamado onde não há nada conta um (%d)" % s.marcas)
	s = calma(1)
	for i in 30:
		s.reportar(s.cameras[1 + i % 5], Vector2(0.5, 0.5))
		corre(s, 20.0)
		if s.acabou != "":
			break
	ok(s.acabou == "contaminado" and s.causa == "chamados", "quem reporta sem olhar perde a noite (%s, %s, às %s)" % [s.acabou, s.causa, s.relogio()])


## Nenhum fantasma, nem barulho de microfone, nem gelado de térmica, antes de você ter com que ver ou ouvir.
func _so_com_ela() -> void:
	var antes := {}
	var depois := 0
	for n in [1, 2, 3]:
		for sem in 4:
			var s := NightSim.new().inicia(D, n, 300 + sem, {})
			while s.acabou == "" and s.t < s.hora_s("05:30"):
				if int(s.t * 10) % 70 == 0:
					s.olhar(s.cameras[int(s.t / 7.0) % s.cameras.size()])
				if int(s.t * 10) % 300 == 0:
					for a in s.ativas.duplicate():
						s.reportar(a.comodo, Mira.alvo(s, a))
				s.cerco.tempo = 0.0
				s.tick()
				for a in s.ativas:
					if a.def.tipo == "fantasma" or a.def.has("ferramenta"):
						var f: String = a.def.get("ferramenta", "fant")
						if s.ferramentas.has(f):
							depois += 1
						else:
							antes["%s noite %d %s" % [a.id, n, s.relogio()]] = true
	ok(antes.is_empty(), "nada que dependa de uma ferramenta aparece antes dela %s" % [antes.keys().slice(0, 4)])
	ok(depois > 0, "e depois dela aparece")


## Os da casa: a Vó sempre na cadeira, ninguém em dois lugares, e a mesma noite dá sempre a mesma rotina.
func _moradores() -> void:
	for c in D.moradores:
		for m in D.moradores[c]:
			if D.fantasmas.has(m.fig):
				for q in m.q:
					if int(q) >= D.fantasmas[m.fig].q.size():
						ok(false, "%s: não há quadro %d" % [m.fig, q])
			else:
				print("aviso: a figura %s ainda não foi feita" % m.fig)
	for n in [1, 2, 3]:
		var s := calma(n)
		var gente := {}
		var dois := 0
		var vazio := 0
		var vo := 0
		var total := 0
		for i in 60:
			s.t = 40.0 + i * 25.0
			var ja := []
			for c in s.cameras:
				var l := Moradores.em(s, c)
				total += 1
				vazio += int(l.is_empty())
				for f in l:
					gente[f.pessoa] = true
					if ja.has(f.pessoa):
						dois += 1
					ja.append(f.pessoa)
					vo += int(c == "vo" and f.pessoa == "avo")
		ok(vo == 60, "noite %d: a Vó está sempre na cadeira (%d de 60)" % [n, vo])
		ok(dois == 0, "noite %d: ninguém em dois cômodos ao mesmo tempo" % n)
		ok(gente.size() >= 3 and vazio > total / 5 and vazio < total * 4 / 5, "noite %d: quem se vê muda (%s), e há cômodos sem ninguém (%d de %d)" % [n, gente.keys(), vazio, total])
	var a := calma(2)
	a.t = 400.0
	var b := calma(2)
	b.t = 400.0
	Moradores._vezes.clear()
	var x := a.cameras.map(func(c): return Moradores.em(a, c).map(func(f): return f.fig))
	Moradores._vezes.clear()
	ok(x == b.cameras.map(func(c): return Moradores.em(b, c).map(func(f): return f.fig)), "a mesma noite mostra as mesmas pessoas")
	var s := calma(1)
	s.nasce(D.por_id.vo_cadeira_balanca, "vo")
	ok(Moradores.em(s, "vo").all(func(f): return f.pessoa != "avo"), "com a cadeira tomada por uma ocorrência, a rotina dá lugar a ela")
	s = calma(3)
	s.ela.solta = true
	ok(Moradores.em(s, "vo").all(func(f): return f.pessoa != "avo"), "quando Ela sai andando, a cadeira fica vazia também na câmera fantasma")


## Na câmera fantasma só encara quem é para reportar.
func _nao_olham() -> void:
	var olha := {"vo_balanca": range(9, 18), "vo_costas": range(9, 18), "davi_cavalo": range(7, 14), "frente_pneu": range(7, 14), "frente_cortejo": [2], "sala_poltrona": [1], "cor_doze": [1, 2], "cor_rodas": [1, 2], "jar_cava": [4], "gua_doze": [1]}
	var ruim := []
	for c in D.moradores:
		for m in D.moradores[c]:
			for q in m.q:
				if olha.get(m.fig, [1]).has(int(q)) and not m.fig in ["coz_olavo", "frente_varre", "por_joaquim"]:
					ruim.append("%s %d" % [m.fig, q])
	ok(ruim.is_empty(), "ninguém da rotina olha para a câmera %s" % [ruim])
	ruim = []
	var sem := []
	for id in D.visuais:
		var v: Dictionary = D.visuais[id]
		if not v.has("fantasma") or not D.fantasmas.has(v.fantasma.fig) or not D.por_id.has(id):
			continue
		var e := {}
		CenaCam.quem_esta(e, D, id, 3 if D.por_id[id].noites.has(3) else int(D.por_id[id].noites[0]), 5.0, 1, 1.0, 1.0)
		for f in e.get("fantasmas", []):
			var fig: String = v.fantasma.get("noites", {}).get("3", v.fantasma.fig)
			var encara: bool = olha.get(fig, [1]).has(int(String(f.fig).get_slice("_", String(f.fig).get_slice_count("_") - 1)))
			var coisa: bool = v.fantasma.modo in ["parado", "anda"]
			if v.get("tipo", "") == "fantasma" and not encara and not coisa:
				sem.append(id)
			if v.get("tipo", "") != "fantasma" and encara and not coisa:
				ruim.append(id)
	ok(ruim.is_empty(), "quem só mexe no que a imagem comum já mostra não olha para você %s" % [ruim])
	ok(sem.is_empty(), "e quem é ocorrência da câmera fantasma olha %s" % [sem])


## Quem corre pela casa: cômodos vizinhos, sempre dentro da imagem, rápido, e chamar por causa dele não é engano.
func _vultos() -> void:
	for n in [1, 2, 3]:
		var s := calma(n)
		s.camera = "corredor"
		s.lado = "monitor"
		var ruim := []
		var vezes := 0
		var pela := 0
		for i in 60:
			s.vultos.trechos = []
			s.vultos._corre(s)
			var l: Array = s.vultos.trechos
			if l.is_empty():
				continue
			vezes += 1
			pela += 1 if l.any(func(q): return q.c == "corredor") else 0
			for k in l.size():
				var q: Dictionary = l[k]
				if k > 0 and not D.comodos[q.c].vizinhos.has(l[k - 1].c):
					ruim.append([q.c, l[k - 1].c])
				if q.fim - q.ini > 1.31 or q.fim - q.ini < 0.6 or q.ac[-1] < 0.5:
					ruim.append([q.c, q.fim - q.ini, q.ac[-1]])
				s.t = lerpf(q.ini, q.fim, 0.5)
				var f := s.vultos.em(s, q.c)
				if f.is_empty() or not is_finite(f.x) or not is_finite(f.rz) or not is_finite(f.z):
					ruim.append([q.c, f])
			s.t = 30.0
		ok(vezes == 60 and ruim.is_empty(), "noite %d: sessenta corridas por cômodos vizinhos %s" % [n, ruim.slice(0, 4)])
		ok(pela > 30, "noite %d: mais da metade passa pela câmera aberta (%d de 60)" % [n, pela])
	var s := calma(2)
	s.vultos.trechos = []
	s.camera = "sala"
	s.vultos._corre(s)
	var c: String = s.vultos.trechos[0].c
	corre(s, 6.0)
	s.ativas = []
	s.olhar(c)
	var antes := s.marcas
	s.reportar(c, Vector2(0.5, 0.5))
	corre(s, 60.0)
	ok(s.marcas == antes and s.erros == 0, "chamar por causa de quem correu não conta como engano (%s)" % c)
	for n in [1, 2, 3]:
		var q := calma(n)
		q.vultos.inicia(q)
		var v := corre(q, 1500.0).filter(func(e): return e.e == "vulto").size()
		print("medida: noite %d, %d corrida(s) em 25 minutos" % [n, v])
		ok(v >= (1 if n == 1 else 4) and v <= 14, "noite %d: corridas na conta" % n)


## Quem entra sem ser gente mexe em vários cômodos, um de cada vez.
func _errada() -> void:
	for n in [1, 2, 3]:
		var s := calma(n)
		var id := ""
		for k in D.visitantes:
			if id == "" and not D.visitantes[k].get("gente", true):
				id = k
		Visitas.entrou(s, id)
		var ev := corre(s, 45.0)
		var m := ev.filter(func(e): return e.e == "casa_mexe")
		var onde := {}
		for a in s.ativas:
			onde[a.comodo] = true
		ok(m.size() == int(s.cfg.mudancas) and s.ativas.size() >= m.size() and onde.size() >= m.size() - 1, "noite %d: %s entrou, %d coisas mudaram em %d cômodos" % [n, id, s.ativas.size(), onde.size()])


## A data, a hora e o cômodo trocado: o que a câmera escreve, onde se toca e o que volta depois.
func _letras() -> void:
	var s := calma(3)
	var a := s.nasce(D.por_id["int_data"], "sala")
	var h := s.nasce(D.por_id["int_hora"], "cozinha")
	ok(CenaCam.letras(s, "sala")[0] != s.cfg.data and CenaCam.letras(s, "sala")[1] == s.relogio(), "a data errada: " + str(CenaCam.letras(s, "sala")))
	ok(CenaCam.letras(s, "cozinha")[0] == s.cfg.data and CenaCam.letras(s, "cozinha")[1] != s.relogio(), "a hora errada: " + str(CenaCam.letras(s, "cozinha")))
	ok(CenaCam.letras(s, "vo") == [s.cfg.data, s.relogio()], "as outras câmeras continuam certas")
	ok(Mira.toca(D, "sala", "int_data", 3, Vector2(0.15, 0.9)) and not Mira.toca(D, "sala", "int_data", 3, Vector2(0.6, 0.4)), "só vale tocar na data")
	ok(Mira.toca(D, "cozinha", "int_hora", 3, Vector2(0.86, 0.12)) and not Mira.toca(D, "cozinha", "int_hora", 3, Vector2(0.4, 0.5)), "só vale tocar na hora")
	s.ativas = []
	var g := s.nasce(D.por_id["int_gemeo"], "vo")
	var c := CenaCam.new()
	var outro := CenaCam.gemeo(s, "vo")
	var e := c.estado(s, "vo")
	ok(outro != "" and outro != "vo" and e.gemeo == outro and e.fant and e.anoms.is_empty(), "a câmera da vó mostra: " + outro)
	ok(s.ocupado("vo", "cama") and CenaCam.gemeo(s, "sala") == "", "nada mais muda ali enquanto isso, e as outras não trocam")
	s.ativas = []
	ok(not c.estado(s, "vo").has("gemeo"), "e volta sozinha para o cômodo certo")
	var m := calma(1)
	for i in m.marcas_max():
		m._marca()
	var b := c.estado(m, "guarita")
	corre(m, 5.0)
	b = c.estado(m, "guarita")
	ok(m.busca_em < INF and b.atores.size() >= 2, "a equipe vem andando na câmera da guarita (%d)" % b.atores.size())


## A Escuta: frase nova de quem está no cômodo, nome de cômodo com coisa errada, e quem escuta demais é escutado.
func _escuta() -> void:
	var s := calma(3)
	s.ferramentas = ["registrar", "fant", "mic", "caixa", "term"]
	s.olhar("vo")
	s.liga("caixa", true)
	var ev := corre(s, 12.0)
	var f := ev.filter(func(e): return e.e == "escuta")
	ok(not f.is_empty() and f[0].quem in ["avo", "olavo"] and f[0].nova, "no quarto da vó alguém fala: %s" % [f.map(func(e): return e.id)])
	ok(s.ligadas.caixa and s.escuta.fome > 0.3 and s.escuta.fome < 0.6, "doze segundos ainda cabem (%.2f)" % s.escuta.fome)
	var antes := s.cerco.alvo(s)
	ev = corre(s, 18.0)
	ok(ev.any(func(e): return e.e == "escutam") and not s.ligadas.caixa, "trinta segundos seguidos: ela ouviu, e a caixa se cala")
	ok(s.cerco.alvo(s) > antes, "e ela vem um passo (%d → %d)" % [antes, s.cerco.alvo(s)])
	corre(s, 60.0)
	ok(s.escuta.fome == 0.0, "um minuto de silêncio e ela esquece")
	s = calma(2)
	s.ferramentas = ["registrar", "fant", "mic", "caixa"]
	s.nasce(D.por_id["sala_radio"], "sala")
	s.olhar("frente")
	s.escuta.ditas = {"rosa": 3, "menina": 3, "luto": 3}
	s.liga("caixa", true)
	ev = corre(s, 8.0)
	ok(ev.any(func(e): return e.e == "escuta_lugar" and e.c == "sala"), "sem ninguém para ouvir, sai o nome do cômodo errado")
	var todas := 0
	for p in Escuta.FRASES:
		todas += Escuta.FRASES[p]
		for i in Escuta.FRASES[p]:
			ok(tr("ESC_%s_%d" % [p.to_upper(), i + 1]) != "ESC_%s_%d" % [p.to_upper(), i + 1], "texto de %s %d" % [p, i + 1]) if TranslationServer.get_translation_object("pt_BR") != null else null
	var t := calma(3)
	t.escuta.inicia(t, ["ESC_AVO_1", "ESC_AVO_2"])
	t.ferramentas = ["caixa"]
	t.olhar("vo")
	t.liga("caixa", true)
	var g := corre(t, 6.0).filter(func(e): return e.e == "escuta")
	ok(not g.is_empty() and not g[0].id in ["ESC_AVO_1", "ESC_AVO_2"], "o que você já ouviu não volta como novo (%d frases ao todo)" % todas)


## A térmica mostra graus de verdade: um mapa por cômodo, quente onde há chama e cano, frio no porão.
func _termica() -> void:
	var media := {}
	for c in D.comodos:
		ok(ResourceLoader.exists("res://assets/termico/%s.webp" % c), "mapa de calor: " + c)
		var v := range(240).map(func(i): return Termico.graus(c, Vector2(fposmod(i * 0.6180, 1.0), fposmod(i * 0.3247, 1.0)), 1.0))
		media[c] = v.reduce(func(a, b): return a + b) / v.size()
		ok(v.min() >= 4.0 and v.max() <= 60.0 and v.max() - v.min() > 3.0, "%s: de %.0f a %.0f graus" % [c, v.min(), v.max()])
	ok(media.cozinha > media.porao + 1.5, "o porão é mais frio que a cozinha (%.1f e %.1f)" % [media.porao, media.cozinha])


## O quarto Lavador nunca esteve vivo: sem sombra, sem calor, riscado na câmera fantasma. Depois da folha de pagamento, some também na câmera comum.
func _quarto() -> void:
	var s := calma(3)
	var ve := func(e: Dictionary, f: float) -> Dictionary:
		e.merge({"term": false, "fant": false})
		var q := {}
		q["ha"] = CenaCam._alma(s, e, q, f)
		return q
	ok(not ve.call({"term": true}, 0.4).ha, "na térmica, o quarto não está lá")
	ok(ve.call({"fant": true}, 0.4).ha and float(ve.call({"fant": true}, 0.4).alma) > 0.1, "na fantasma, ele aparece riscado")
	ok(ve.call({}, 0.4).ha and not ve.call({}, 0.4).has("alma") and ve.call({}, 0.4).sombra == false, "na câmera comum só falta a sombra")
	var ev: Array = D.eventos.filter(func(x): return x.id == "folha")
	ok(ev.size() == 1 and ev[0].noites == [3.0] and ev[0].get("sempre", false), "a conversa da folha é da noite 3, e vem sempre")
	s.folha = true
	ok(ve.call({}, 0.2).ha and not ve.call({}, 1.2).ha, "depois da conversa, ele se desfaz no meio do caminho")


## A avó na frente da lente: rara, só no quarto dela, nunca na noite 1, e um segundo olhando basta.
func _avo() -> void:
	var tem := {1: 0, 2: 0, 3: 0}
	var de_novo := 0
	for i in 400:
		for n in [1, 2, 3]:
			tem[n] += int(NightSim.new().inicia(D, n, i, {"regras": false}).avo.em < INF) if i < 100 or n == 2 else 0
		de_novo += int(NightSim.new().inicia(D, 2, i, {"regras": false, "sonhou": true}).avo.em < INF)
	ok(tem[1] == 0 and tem[2] > 120 and tem[2] < 200 and tem[3] > 25, "quem nunca sonhou: %s em 100, 400 e 100 noites" % [tem])
	ok(de_novo > 8 and de_novo < 60, "quem já sonhou quase não a vê de novo (%d de 400)" % de_novo)
	var s := calma(2)
	s.olhar("sala")
	s.avo.em = s.t + 1.0
	corre(s, 3.0)
	ok(s.avo.aqui(s, "vo") and not s.avo.aqui(s, "sala"), "ela chega com a câmera do quarto fechada")
	var antes := s.ativas.size()
	s.olhar("vo")
	var e: Dictionary = CenaCam.new().estado(s, "vo")
	ok(is_equal_approx(e.get("rosto_lente", 0.0), 1.0) and e.get("rosto_qual", "") == "avo", "e está rente à lente")
	var ev := corre(s, 0.8)
	ok(not ev.any(func(x): return x.e == "sonho"), "antes de um segundo, nada")
	ev = corre(s, 0.6)
	ok(ev.filter(func(x): return x.e == "sonho").size() == 1 and not s.avo.aqui(s, "vo"), "um segundo olhando: o sonho; e ela não está mais ali")
	ok(s.ativas.size() == antes and s.acabou == "", "não é ocorrência, e não faz mal")
	ok(not corre(s, 200.0).any(func(x): return x.e == "sonho"), "uma vez por noite")
	var f := calma(2)
	f.olhar("sala")
	f.avo.em = f.t + 1.0
	corre(f, Avo.FICA + 6.0)
	f.olhar("vo")
	ok(not corre(f, 3.0).any(func(x): return x.e == "sonho"), "quem não olha a tempo não sonha")
	for c in Sonho.CENAS:
		ok(D.por_id.has(c[1]) and D.por_id[c[1]].comodo == c[0], "cena do sonho: " + c[1])
