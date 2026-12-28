extends Node
## Uma porta, duas câmeras: o que uma mostra, a outra mostra, em toda anomalia, em todo roubo e em toda passagem da equipe. E apontar de qualquer lado resolve.
## so=reportar,noites roda só esses grupos (os nomes estão em _ready).

const DT := NightSim.DT
var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func limpo(n: int, sem := 1) -> NightSim:            # sem sorteio nem eventos: mede uma regra só
	var s := NightSim.new().inicia(D, n, sem, {"regras": false})
	s.director.prox = INF
	s.vultos.prox = INF
	s.avo.em = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.director.reservados = {}
	s.camera = "guarita"
	return s


func corre(s: NightSim, seg: float) -> Array:
	var ev := []
	for i in int(round(seg / DT)):
		s.tick()
		ev.append_array(s.tira_eventos())
	return ev


func laudos(s: NightSim, q: int, max_s := 240.0) -> Array:
	var l := []
	for i in int(max_s / DT):
		s.tick()
		l.append_array(s.tira_eventos().filter(func(e): return e.e == "laudo"))
		if l.size() >= q:
			break
	return l


## A porta "p" na imagem da câmera de "c": mudada (aberta; a do Davi, fechada) ou como sempre.
func mudada(e: Dictionary, p: String, c: String) -> bool:
	return e.anoms.any(func(a): return a.id == D.portas[p][c][1] or (D.por_id.get(a.id, {}).get("porta", "") == p and D.por_id[a.id].comodo == c))


func ve(s: NightSim, p: String, mini := false) -> Array:            # [em cada câmera que a mostra nesta noite]
	return D.portas[p].keys().filter(func(c): return s.cameras.has(c)).map(func(c):
		var cena := CenaCam.new()
		return mudada(cena.estado(s, c, mini), p, c))


## As câmeras discordam de alguma porta? A que está sem sinal não conta. "cenas": uma por câmera; a que está aberta mostra a troca por baixo da falha da fita.
func discorda(s: NightSim, cenas := {}) -> String:
	for p in D.portas:
		var q := {}
		for c in D.portas[p]:
			if not s.cameras.has(c) or not s.sinal(c) or s.na_sala(c).any(func(a): return a.id == "int_gemeo"):      # com a imagem de outro cômodo, a porta deste não aparece
				continue
			if not cenas.has(c):
				cenas[c] = CenaCam.new()
			var e: Dictionary = cenas[c].estado(s, c)
			if not (s.vendo(c) and e.has("falha")):
				q[mudada(e, p, c)] = c
		if q.size() > 1:
			return "%s aos %.1f s: mudada em %s, não em %s (equipe %s)" % [p, s.t, q[true], q[false], s.lavadores.estado]
	return ""


func quem_mexe(n: int) -> Array:
	return D.anomalias.filter(func(d): return d.has("viz") and d.noites.has(float(n)))


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	ok(D.portas.size() >= 3 and D.portas.values().all(func(p): return p.size() == 2), "as portas que duas câmeras mostram: " + ", ".join(D.portas.keys()))
	var so: Array = []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_anomalias, _so_na_cabeca, _reportar, _ladroes, _equipe, _nao_cabem, _noites, _sem_imagem]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			f.call()
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Quem mexe numa porta de um lado mexe do outro, e o quadro normal também combina.
func _anomalias() -> void:
	for n in [1, 2, 3]:
		var s := limpo(n)
		var ruim := []
		for p in D.portas:
			if ve(s, p).has(true):
				ruim.append(p + " de saída")
		for d in quem_mexe(n):
			var a := s.nasce_id(d.id)
			corre(s, 0.5)
			if ve(s, d.porta).has(false):
				ruim.append(d.id)
			for p in D.portas:
				if p != d.porta and ve(s, p).has(true):
					ruim.append("%s mexe em %s" % [d.id, p])
			if s.contam() != 1 or s.total != 1:
				ruim.append("%s conta %d" % [d.id, s.contam()])
			s.tira(a.n)
			s.total = 0
			corre(s, 0.5)
			if ve(s, d.porta).has(true):
				ruim.append(d.id + " saiu")
		ok(ruim.is_empty() and quem_mexe(n).size() >= 3, "noite %d: as duas câmeras concordam em cada uma das %d coisas que mexem numa porta, e ela conta uma vez só %s" % [n, quem_mexe(n).size(), ruim])


## O que é só da sua cabeça aparece dos dois lados, e o infravermelho apaga dos dois.
func _so_na_cabeca() -> void:
	var s := limpo(2)
	s.nasce(D.por_id["cor_porta_vo"], "corredor", {"falsa": true, "fim": s.t + 5.0})
	ok(ve(s, "vo") == [true, true] and ve(s, "vo", true) == [false, false], "porta imaginada: as duas câmeras mostram, e nas telinhas nenhuma")
	s.camera = "vo"
	s.t_cam = s.t
	corre(s, 8.0)
	ok(s.ativas.size() == 1, "não some com você olhando a outra câmera dela")
	s.camera = "cozinha"
	corre(s, 0.5)
	ok(s.ativas.is_empty() and ve(s, "vo") == [false, false], "e some das duas quando você olha para longe")


## Do outro lado, apontar a porta que mudou é apontar a mesma coisa: conta uma vez só, e o segundo chamado não é erro.
func _reportar() -> void:
	for n in [1, 2, 3]:
		var ruim := []
		var fez := 0
		for d in quem_mexe(n):
			for v in d.viz:
				if d.tipo == "invasor" or not limpo(n).cameras.has(v[0]):
					continue
				var s := limpo(n)
				var a := s.nasce_id(d.id)
				corre(s, 1.0)
				s.reportar(v[0], Robo.onde(s, a, v[0]))
				var l := laudos(s, 1)
				fez += 1
				if l.is_empty() or not l[0].certo or l[0].ids != [d.id] or s.erros != 0 or s.resolvidas != 1 or s.total != 1 or s.contam() != 0:
					ruim.append("%s de %s" % [d.id, v[0]])
				if s.laudos[-1].comodo != v[0] or s.laudos[-1].linha != "LAUDO_" + d.id:
					ruim.append("%s: o laudo diz %s" % [d.id, s.laudos[-1]])
				corre(s, 40.0)                                      # eles saem, e a porta fica como sempre foi
				if ve(s, d.porta).has(true) or not s.lavadores.na_van(s):
					ruim.append("%s de %s: a porta não voltou" % [d.id, v[0]])
				# os dois lados apontados: o segundo já encontra a porta no lugar
				for ordem in [[v[0], d.comodo], [d.comodo, v[0]]]:
					s = limpo(n)
					a = s.nasce_id(d.id)
					corre(s, 1.0)
					for c in ordem:
						s.reportar(c, Robo.onde(s, a, c))
					l = laudos(s, 2)
					if l.size() != 2 or not l[0].certo or l[1].certo or l[1].linha != "LAUDO_PORTA_JA" or s.erros != 0 or s.resolvidas != 1:
						ruim.append("%s dos dois lados %s: %s" % [d.id, ordem, l.map(func(x): return x.linha)])
				s = limpo(n)                                      # longe da porta: o lugar é outro, e ela continua aberta
				s.nasce_id(d.id)
				corre(s, 1.0)
				s.reportar(v[0], Robo.longe(D, v[0], [v[2]], n))
				l = laudos(s, 1)
				if l.is_empty() or l[0].linha != "LAUDO_LUGAR_ERRADO" or s.erros != int(n > 1) or s.contam() != 1 or ve(s, d.porta).has(false):
					ruim.append("%s, apontando longe da porta: %s" % [d.id, l])
		ok(ruim.is_empty() and fez >= [0, 2, 3, 3][n], "noite %d: apontar pela câmera do outro lado resolve a mesma coisa, sem erro e sem contar duas (%d chamados) %s" % [n, fez, ruim])
	var s := limpo(2)
	corre(s, 1.0)
	s.reportar("vo", Mira.centro(D, "vo", "vo_porta", 2))
	var l := laudos(s, 1)
	ok(l[0].linha.begins_with("LAUDO_NADA") and s.erros == 1, "porta no lugar: chamar à toa continua sendo erro")


## Quem entrou para roubar deixa a porta aberta: visto de fora, é com a polícia, e não é erro de ninguém.
func _ladroes() -> void:
	for e in D.eventos.filter(func(x): return x.acao == "bandidos"):
		for n in e.noites:
			var s := limpo(int(n))
			s.t = 100.0 if not e.has("pega") else s.hora_s(e.quando[0])
			s.roteiro._chegam(s, e)
			var ruim := ""
			var abriu := false
			var cenas := {}
			for i in int((260.0 if not e.has("pega") else 600.0) / DT):      # o da Noite 1 só é pego às três
				s.tick()
				if i % 3 == 0 and ruim == "":
					ruim = discorda(s, cenas)
					abriu = abriu or ve(s, "frente").has(true)
				if s.roteiro.band.is_empty():
					break
			var entra: bool = e.etapas.any(func(q): return D.por_id[q[0]].has("viz"))
			ok(ruim == "" and abriu == entra and s.roteiro.band.is_empty(), "%s na noite %d: do muro até o corpo, as câmeras concordam%s %s" % [e.id, n, ", e a porta da frente fica aberta nas duas" if entra else "", ruim])
	for d in D.anomalias.filter(func(x): return x.has("viz") and x.tipo == "invasor"):
		var s := limpo(int(d.noites[-1]))
		var e: Dictionary = D.eventos.filter(func(x): return x.acao == "bandidos" and x.noites.has(d.noites[-1]) and x.etapas.any(func(q): return q[0] == d.id))[0]
		s.roteiro._chegam(s, e)
		while s.roteiro.band.ids[-1] != d.id:
			s.roteiro._etapa(s)
		s.roteiro.band.desde = INF
		var c: String = d.viz[0][0]
		s.reportar(c, Robo.longe(D, c, [d.viz[0][2]], s.noite))
		var l := laudos(s, 1)
		if l.is_empty():
			ok(false, "%s, apontado em %s longe da porta: nenhum laudo (equipe %s, polícia %s, roubo %s)" % [d.id, c, s.lavadores.estado, s.policia_em, s.roteiro.band.get("fase", "acabou")])
			continue
		ok(l[0].linha == "LAUDO_E_GENTE" and s.erros == 0 and s.ativas.any(func(a): return a.id == d.id), "%s, apontado em %s longe da porta: %s, sem erro" % [d.id, c, l[0].linha])
		s.reportar(c, Mira.centro(D, c, d.viz[0][2], s.noite))
		ok(s.policia_em < INF, "apontar a porta que ele deixou aberta chama a polícia")
		corre(s, 31.0)
		ok(s.erros == 0 and s.resolvidas == 1 and s.roteiro.band.is_empty() and not ve(s, d.porta).has(true), "e a polícia chamada de lá leva quem entrou, e fecha a porta nas duas")


## A fila passa por uma porta: ela abre dos dois lados com o primeiro e só fecha depois do último, uma vez na ida e uma na volta.
func _equipe() -> void:
	for n in [1, 2, 3]:
		for c in limpo(n).cameras:
			if c == "guarita":
				continue
			var s := limpo(n)
			corre(s, 1.0)
			s.reportar(c, Vector2(0.06, 0.08))
			var ruim := ""
			var vezes := {}
			var antes := {}
			var cenas := {}
			var atras := []
			for i in int(120.0 / DT):
				s.tick()
				if ruim == "":
					ruim = discorda(s, cenas)
				var q := Portas.da_equipe(s)
				for x in ["frente/frente_porta", "corredor/cor_porta_vo"]:
					var a: bool = q.get(x.get_slice("/", 0), {}).has(x.get_slice("/", 1))
					if a and not antes.get(x, false):
						vezes[x] = vezes.get(x, 0) + 1
					antes[x] = a
				for p in s.lavadores.posicoes(s):                      # ninguém atravessa uma porta fechada
					if p.comodo == "sala" and p.f >= 0.0 and p.f < 0.02 and p.de == "frente" and not q.get("sala", {}).has("sala_porta_frente"):
						atras.append("%.1f" % s.t)
				if s.lavadores.estado == "van" and s.lavadores.na_van(s) and i > 50:
					break
			var pela_frente: int = 1 if c == "frente" else 2             # ao sair da Frente, o último da fila ainda está no vão da porta
			var pela_vo: int = 2 if c in ["vo", "porao"] else 0
			ok(ruim == "" and atras.is_empty() and vezes.get("frente/frente_porta", 0) == pela_frente and vezes.get("corredor/cor_porta_vo", 0) == pela_vo,
				"noite %d, equipe até %s e de volta: as portas abrem dos dois lados, uma vez na ida e uma na volta %s %s %s" % [n, c, vezes, ruim, atras])
	_cobre()
	var s := limpo(2)                                                 # e reportar a porta que eles mesmos seguram não é erro
	s.reportar("vo", Vector2(0.06, 0.08))
	for i in int(60.0 / DT):
		s.tick()
		if s.lavadores.estado == "voltando" and Portas.da_equipe(s).has("vo"):
			break
	var e: Dictionary = CenaCam.new().estado(s, "vo")
	ok(mudada(e, "vo", "vo") and e.anoms.any(func(a): return CenaCam._fixo(a)), "saindo do quarto da Vó, a porta aparece aberta lá dentro, e fecha por baixo da falha da fita")
	s.tira_eventos()
	s.erros = 0
	s.reportar("vo", Mira.centro(D, "vo", "vo_porta", 2))
	var l := laudos(s, 1)
	ok(l[0].linha == "LAUDO_PORTA_NOS" and s.erros == 0, "reportar a porta que a equipe está segurando: %s, sem erro" % l[0].linha)


## Olhando um lado enquanto a equipe conserta o outro: a porta se fecha por baixo da falha da fita, nunca num quadro só.
func _cobre() -> void:
	for d in quem_mexe(3).filter(func(x): return x.tipo != "invasor"):
		var c: String = d.viz[0][0]
		var s := limpo(3)
		s.nasce_id(d.id)
		s.camera = c
		s.t_cam = s.t
		corre(s, 14.0)                                                 # a que abre devagar já está aberta
		var cena := CenaCam.new()
		var antes := mudada(cena.estado(s, c), d.porta, c)
		s.tira(s.ativas[0].n)
		s.tick()
		var e: Dictionary = cena.estado(s, c)
		var meio := mudada(e, d.porta, c) and e.has("falha")
		corre(s, 1.0)
		ok(antes and meio and not mudada(cena.estado(s, c), d.porta, c), "%s some com você olhando %s: a falha da fita cobre" % [d.id, c])


## O que precisa da porta fechada não divide a noite com quem a abre no cômodo vizinho.
func _nao_cabem() -> void:
	var pares := [["frente_machado", "sala_porta_frente", 2], ["vo_pendente", "cor_porta_vo", 2], ["vo_bau", "cor_porta_vo", 1], ["davi_guarda_porta", "cor_fila", 2]]
	for q in pares:
		var ruim := []
		for par in [[q[0], q[1]], [q[1], q[0]]]:
			var s := limpo(q[2])
			s.t = s.hora_s("05:10")                                     # a essa hora todas as forças já entraram
			s.tick()
			var tem := func(id: String) -> bool: return s.director.candidatas(s).any(func(k): return k.def.id == id)
			if not tem.call(par[1]):
				ruim.append(par[1] + " nem sozinha")
			s.nasce_id(par[0])
			if tem.call(par[1]):
				ruim.append("%s com %s" % [par[1], par[0]])
			s.nasce_id(par[1])                                         # um acontecimento marcado toma o lugar: a outra sai, sem pesar na nota
			if s.ativas.size() != 1 or s.ativas[0].id != par[1] or s.total != 1:
				ruim.append("%s não tirou %s" % [par[1], par[0]])
		ok(ruim.is_empty(), "%s e %s não cabem juntas %s" % [q[0], q[1], ruim])
	var s := limpo(3)
	s.t = s.hora_s("05:10")
	s.tick()
	s.nasce_id("vo_1979")
	ok(not s.director.candidatas(s).any(func(k): return k.def.id == "cor_porta_vo"), "com o quarto em 1979, a porta dele não abre no Corredor")
	s = limpo(2)
	s.camera = "frente"
	s.t_cam = 0.0
	var abre := func() -> bool: return s.director.candidatas(s).any(func(k): return k.def.id == "sala_porta_frente")
	ok(not abre.call(), "olhando a Frente, ninguém abre a porta da frente pela Sala")
	s.camera = "cozinha"
	var solta: bool = abre.call()
	s.director.reservados = {"frente/%s" % D.portas.frente.frente[0]: 1}
	var guardada: bool = abre.call()
	s.director.reservados = {}
	s.lavadores.estado = "limpando"
	s.lavadores.onde = "frente"
	ok(solta and not guardada and not abre.call(), "nem com a porta guardada para um acontecimento da Frente, nem com a equipe trabalhando lá")


## Noites inteiras, com alguém olhando e reportando dos dois lados: as câmeras nunca se contradizem, e nada que briga por uma porta fica junto.
func _noites() -> void:
	var rnd := RandomNumberGenerator.new()
	for n in [1, 2, 3]:
		var ruim := []
		var mexeu := 0
		var de_la := 0
		var noites := 0
		for sem in 24:                                                      # três noites, e mais algumas se em nenhuma delas uma porta tiver mudado: cena de porta sai em uma noite a cada três
			if noites >= 3 and mexeu > 0:
				break
			noites += 1
			rnd.seed = 10 * n + sem
			var s := NightSim.new().inicia(D, n, 300 + sem)
			s.cfg.cerco.vidro_seg = 1e9
			s.cerco.limite = 1e9
			s.encara._tab[3] = INF                                    # olha até meio minuto cada câmera, e ninguém morre por isso aqui
			var cenas := {}
			var troca := 0.0
			var pede := 20.0
			var i := 0
			while s.acabou == "" and s.t_escolha == INF:
				i += 1
				if s.t >= troca:
					troca = s.t + rnd.randf_range(8.0, 30.0)
					s.olhar(s.cameras[rnd.randi_range(0, s.cameras.size() - 1)])
				if s.t >= pede:
					pede = s.t + rnd.randf_range(15.0, 45.0)
					var portas := s.ativas.filter(func(a): return a.conta and a.def.has("viz") and a.tipo != "invasor")
					if not portas.is_empty():
						var v: Array = portas[0].def.viz[0]
						if s.cameras.has(v[0]) and s.reportar(v[0], Robo.onde(s, portas[0], v[0])) == "":
							de_la += 1
					elif not s.ativas.is_empty():
						var a: Dictionary = s.ativas[rnd.randi_range(0, s.ativas.size() - 1)]
						if a.conta:
							s.reportar(a.comodo, Robo.onde(s, a))
				if s.guarita.queda and i % 90 == 0:
					for k in s.guarita.ordem.duplicate():
						s.guarita.disjuntor(s, k)
				s.tick()
				for e in s.tira_eventos():
					if e.e == "nasceu" and D.por_id[e.id].has("viz"):
						mexeu += 1
				if i % 3 == 0:
					for c in cenas:
						cenas[c].passo(s, DT * 3, s.vendo(c))
					var q := discorda(s, cenas)
					if q != "" and ruim.size() < 5:
						ruim.append("semente %d, %s" % [300 + sem, q])
				if i % 20 == 0:
					for x in s.ativas:
						for y in s.ativas:
							if x.n < y.n and x.comodo != y.comodo and Portas.briga(x.def, x.comodo, y.def, y.comodo) and ruim.size() < 5:
								ruim.append("%s com %s" % [x.id, y.id])
		ok(ruim.is_empty() and mexeu > 0, "noite %d, %d noites inteiras: as câmeras concordam o tempo todo (%d vezes uma porta mudou, %d chamados do outro lado) %s" % [n, noites, mexeu, de_la, ruim])


## Imagem que ainda não foi feita: a câmera segue sem ela, e nada quebra.
func _sem_imagem() -> void:
	for p in D.portas:
		for c in D.portas[p]:
			var id: String = D.portas[p][c][1]
			if id == "" or not Placas.existe(c):
				continue
			var v := Visual.de(id, 1.0, 0, Placas.abre(c), 2, {"abre": 1.0, "n": 1})
			var r: Dictionary = Placas.abre(c).recorte(v.recs[0].id, 2, v.recs[0].q)
			ok(v.recs.size() == 1 and (r.is_empty() or r.has("tex")), "%s em %s: %s" % [id, c, "ainda sem imagem, e a câmera segue" if r.is_empty() else "imagem pronta"])
