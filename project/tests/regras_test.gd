extends Node
## As regras finas da noite, uma por uma. Sem janela.

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func perto(a: float, b: float, tol := 0.15) -> bool:
	return absf(a - b) <= tol


func limpo(n: int, sem := 1) -> NightSim:            # sem sorteio nem eventos: mede uma regra só
	var s := NightSim.new().inicia(D, n, sem, {})
	s.director.prox = INF
	s.director.vivos = []
	s.roteiro.pend = []
	return s


func corre(s: NightSim, seg: float) -> Array:
	var ev := []
	for i in int(round(seg / NightSim.DT)):
		s.tick()
		ev.append_array(s.tira_eventos())
	return ev


func ate(s: NightSim, e: String, max_s := 60.0) -> Dictionary:
	for i in int(max_s / NightSim.DT):
		s.tick()
		for x in s.tira_eventos():
			if x.e == e:
				return x
	return {}


func tem(ev: Array, e: String) -> bool:
	return ev.any(func(x): return x.e == e)


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	_chamados()
	_tipos()
	_noite_leve()
	_ritmo()
	_radio_telefone()
	_alucinacoes()
	_bandidos()
	_queda()
	_ela()
	_interfone()
	_cadeira_e_alcapao()
	_conta()
	_provas()
	_diretor()
	_nem_vazio_nem_junto()
	_comeco_justo()
	_ultimo_minuto()
	_chaves()
	_revisao()
	_calcada()
	_mistura()
	_a_vista()
	_espera_a_equipe()
	_alivio()
	_historia()
	await _legendas()
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Dezessete tipos no painel. O tipo certo limpa; o vizinho também limpa, vale um pouco menos e o laudo ensina o nome certo; o de longe não limpa.
func _tipos() -> void:
	for par in [["cor_maos", "presenca"], ["cor_riscos", "presenca"], ["frente_pegadas", "presenca"], ["por_unhas", "presenca"], ["vo_mancha_rosto", "presenca"], ["coz_rosto_janela", "aparicao"], ["cor_vulto", "presenca"], ["cor_sombra", "presenca"], ["sala_ladrao_sofa", "invasor"]]:
		var d: Dictionary = D.por_id[par[0]]
		for tipo in [d.tipo, par[1]]:
			if tipo == "invasor":
				continue
			var s := limpo(int(d.noites[0]))
			s.nasce_id(d.id)
			s.reportar(tipo, d.comodo)
			var l := ate(s, "laudo", 90.0)
			ok(not l.is_empty() and l.certo and not s.ativas.any(func(a): return a.id == d.id), "%s sai com %s" % [d.id, tipo])
			ok(s.vizinhas == int(tipo != d.tipo) and s.laudos[-1].era == ("" if tipo == d.tipo else d.tipo) and s.nota().valor == (100.0 if tipo == d.tipo else 70.0), "%s com %s: nota %.0f" % [d.id, tipo, s.nota().valor])
	for d in D.anomalias:                                            # a regra vale para todas: o que se mexe, a marca e a porta aberta têm alguém por trás
		var pede: Array = {"marca": ["presenca"], "movimento": ["presenca"], "abertura": ["movimento", "presenca"], "sombra": ["presenca"], "fantasma": ["presenca"], "sangue": ["marca"], "buraco": ["abertura"]}.get(d.tipo, [])
		if D.visuais.get(d.id, {}).has("fantasma") and d.tipo != "presenca" and not pede.has("presenca"):
			pede.append("presenca")
		var falta := pede.filter(func(q): return q != d.tipo and not d.aceita.has(q))
		ok(falta.is_empty(), "%s aceita %s" % [d.id, ", ".join(pede)] if falta.is_empty() else "%s deveria aceitar %s" % [d.id, ", ".join(falta)])
	var s := limpo(1)
	s.nasce_id("cor_maos")
	s.reportar("luz", "corredor")
	var l := ate(s, "laudo", 90.0)
	ok(not l.certo and l.linha == "LAUDO_TIPO_ERRADO" and s.erros == 0, "tipo errado com coisa errada ali: eles avisam, e não conta erro")
	s = limpo(1)
	s.reportar("luz", "corredor")
	l = ate(s, "laudo", 90.0)
	ok(not l.certo and l.linha.begins_with("LAUDO_NADA_") and s.erros == 1, "cômodo sem nada: nada encontrado, e conta erro")
	for n in [1, 2, 3]:                                               # todo tipo do painel serve para alguma coisa naquela noite, e tudo que aparece tem um tipo no painel
		var q := limpo(n)
		var tipos: Array = q.tipos + q.cfg.get("tipos_depois", {}).keys()
		var pode := D.anomalias.filter(func(d): return q.na_noite(d) and (d.comodo == "*" or q.cameras.has(d.comodo)))
		for t in tipos:
			var quantas := pode.filter(func(d): return d.tipo == t).size()
			ok(quantas >= 2, "noite %d: %d com o tipo %s" % [n, quantas, t])
		var sem := pode.filter(func(d): return not tipos.has(d.tipo) or q.desde(d) == INF)
		ok(sem.is_empty(), "noite %d: tudo que pode aparecer tem como reportar %s" % [n, sem.map(func(d): return d.id)])


## A primeira noite é leve até as três. Antes disso, nada que não tenha explicação; depois entram os tipos que faltavam.
func _noite_leve() -> void:
	const EXPLICA := ["E1", "E2", "roubo_1", "h_agentes", "h_benzia", "h_quatro", "som_mato", "som_madeira", "som_sino", "som_correm", "som_portao", "lampada", "radio_desliga", "chuvisco"]
	var antes := {}
	var depois := {}
	var cedo := {}
	var na_frente := 0
	for sem in 40:
		var s := NightSim.new().inicia(D, 1, 3000 + sem)
		s.cerco.limite = 1.0e9
		var tres := s.hora_s("03:00")
		var avisou := -1.0
		while s.acabou == "" and s.t < s.hora_s("05:50"):
			s.tick()
			if absf(s.t - tres + 0.1) < 0.06:
				for id in s.roteiro.feitos:
					cedo[id] = true
				na_frente += int(not s.director.vivos.is_empty() and s.director.vivos[0] < tres)
			for x in s.tira_eventos():
				if x.e == "tipos":
					avisou = x.t
				elif x.e == "nasceu" and not x.falsa:
					var d: Dictionary = D.por_id[x.id]
					if x.t < tres:
						antes[x.id] = d
					else:
						depois[x.id] = d
			if s.contam() > 2:
				s.tira(s.ativas[0].n)
		if sem == 0:
			ok(perto(avisou, tres, 0.2) and s.tipos.size() == 13, "às 3 da manhã o painel ganha os tipos que faltavam (%d no total)" % s.tipos.size())
	var fora := antes.values().filter(func(d): return int(d.forca) == 3 or not d.tipo in D.noites["1"].tipos)
	ok(fora.is_empty(), "Noite 1, antes das 3: %d coisas diferentes, nenhuma medonha %s" % [antes.size(), fora.map(func(d): return d.id)])
	ok(antes.values().all(func(d): return int(d.forca) == 1) and na_frente == 0, "e nem estranha: tudo ali tem explicação, e nada muda na sua frente")
	ok(cedo.size() >= 10 and cedo.keys().all(func(id): return EXPLICA.has(id)), "nenhuma fala, som, visita ou acontecimento entrega a casa antes das 3 %s" % [cedo.keys().filter(func(id): return not EXPLICA.has(id))])
	var seco := func(id: String, sim: bool) -> String: return EventosJogo.linha_do_laudo({"linha": "LAUDO_" + id}, sim)
	ok(antes.keys().all(func(id): return seco.call(id, true).length() > 8 and not seco.call(id, true).contains(". ") and not seco.call(id, true).begins_with("LAUDO_")), "antes das 3 o laudo diz só o que foi feito: %s" % seco.call("sala_tv", true))
	ok(seco.call("sala_tv", false).contains(". ") and seco.call("NADA_5", true) == seco.call("NADA_1", false) and seco.call("TIPO_ERRADO", true) == seco.call("TIPO_ERRADO", false), "o resto fica para o laudo da manhã, e os avisos que ensinam saem inteiros")
	var medo := depois.values().filter(func(d): return int(d.forca) == 3).size()
	var ha := D.anomalias.filter(func(d): return int(d.forca) == 3 and (d.noites.has(1) or d.noites.has(1.0))).size()
	ok(antes.size() >= 25 and medo >= 0.7 * ha, "e depois das 3 a casa se mostra: %d das %d aparições medonhas em 40 noites" % [medo, ha])


func _chamados() -> void:
	var s := limpo(1)
	s.camera = "guarita"
	ok(s.reportar("presenca", "guarita") == "guarita" and s.erros == 0, "guarita não aceita chamado, e não conta erro")
	ok(s.reportar("luz", "vo") == "" and s.reportar("luz", "vo") == "repetido", "não abre dois chamados iguais para o mesmo cômodo")
	corre(s, 0.2)
	s.reportar("luz", "sala")
	s.reportar("luz", "cozinha")
	s.reportar("luz", "corredor")
	ok(s.reportar("luz", "frente") == "fila", "fila de até 3 chamados")
	s = limpo(1)
	s.reportar("luz", "frente")
	ate(s, "laudo")
	ok(s.erros == 1 and s.bloqueio == 0.0, "um erro só não bloqueia")
	s.reportar("sumico", "frente")
	ate(s, "laudo")
	ok(s.erros == 2 and perto(s.bloqueio, 30.0, 0.2) and s.reportar("luz", "sala") == "ocupada", "dois erros em 60 s: linha ocupada por 30 s")
	corre(s, 30.2)
	ok(s.reportar("luz", "sala") == "", "depois de 30 s a linha volta")
	s = limpo(1)
	s.reportar("luz", "frente")
	ate(s, "laudo")
	corre(s, 62.0)
	s.reportar("luz", "frente")
	ate(s, "laudo")
	ok(s.erros == 2 and s.bloqueio == 0.0, "dois erros longe um do outro não bloqueiam")
	s = limpo(1)
	s.nasce(D.por_id["coz_geladeira"], "cozinha")
	corre(s, 7.0)
	s.reportar("abertura", "cozinha")
	ate(s, "lavadores_chegam")
	ok(s.cerco.passo == 1, "chamar não basta: ela só recua quando a equipe termina")
	ate(s, "laudo")
	corre(s, 5.0)
	ok(s.cerco.passo == 0, "terminaram, e ela se afasta")


func _ritmo() -> void:
	for n in [1, 2, 3]:
		var s := limpo(n)
		s.reportar("luz", "vo")
		s.tick()
		ok(perto(s.lavadores.dur, 11.0 * float(s.cfg.ritmo_lavadores), 0.05), "noite %d: %.1f s da van até a Vó" % [n, s.lavadores.dur])
	var s := limpo(1)
	s.reportar("luz", "vo")
	ate(s, "lavadores_chegam")
	var t: float = s.lavadores.dur
	ok(t >= float(s.cfg.trabalho[0]) and t <= float(s.cfg.trabalho[1]) and not s.sinal("vo"), "limpeza com SINAL PERDIDO (%.1f s)" % t)
	s.reportar("luz", "davi" if s.cameras.has("davi") else "corredor")
	ate(s, "laudo")
	ok(s.lavadores.estado == "indo" and s.lavadores.dur < 8.0, "com chamado na fila vão direto, sem voltar para a van (%.1f s)" % s.lavadores.dur)


func _radio_telefone() -> void:
	var s := limpo(2)
	s.cerco.empurra(s, 5, 500.0, true)
	corre(s, 10.0)
	ok(perto(s.cerco.tempo, 10.0, 0.3), "ela no vidro, música ligada: o tempo corre normal (%.1f)" % s.cerco.tempo)
	s.guarita.liga_radio(s, false)
	corre(s, 10.0)
	ok(perto(s.cerco.tempo, 24.0, 0.4), "sem música, corre 1,4 vez mais depressa (%.1f)" % s.cerco.tempo)
	s = limpo(2)
	s.guarita.fala_radio(s, "NOMES", 30.0)
	corre(s, 5.8)
	ok(s.cerco.alvo(s) == 0, "voz no rádio: 6 s de graça")
	corre(s, 1.0)
	ok(s.cerco.alvo(s) == 1, "depois, a voz a chama: um passo")
	corre(s, 9.0)
	ok(s.cerco.alvo(s) == 2, "e a cada 9 s, mais um")
	s.guarita.liga_radio(s, false)
	corre(s, 20.0)
	ok(s.cerco.alvo(s) == 2 and s.guarita.voz.is_empty(), "desligar o rádio para a voz")
	corre(s, 40.0)
	ok(s.cerco.alvo(s) == 0, "e depois de um tempo ela se vai")
	s = limpo(2)
	s.guarita.toque = {"ini": s.t, "vezes": 3, "depois": true}
	var p := ate(s, "telefone_para", 12.0)
	var l := ate(s, "telefone", 40.0)
	ok(not p.is_empty() and not l.is_empty() and perto(l.t - p.t, 25.0, 0.3) and l.falso, "três toques e para: a próxima ligação vem 25 s depois")
	s.guarita.atende(s)
	ok(s.cerco.alvo(s) == 1 and s.quebrou.has(5) and perto(s.guarita.delirio_ate - s.t, 30.0, 0.1), "quem atende a chama, e passa 30 s vendo coisas")
	ok(corre(s, 30.0).any(func(x): return x.e == "nasceu" and x.falsa), "e elas aparecem")


func _alucinacoes() -> void:
	for q in [[2, 3, 4], [3, 2, 3]]:
		var s := limpo(q[0])
		s.cerco.limite = 1.0e9
		s.cerco.empurra(s, q[1], 1.0e9, true)
		var ev := corre(s, 100.0)
		ok(not ev.any(func(x): return x.e == "nasceu"), "noite %d, ela no passo %d: sem alucinação" % [q[0], q[1]])
		s.cerco.empurra(s, 1, 1.0e9, true)
		var nasc := []
		var some := []
		var evid := false
		for i in 4000:
			s.tick()
			for x in s.tira_eventos():
				if x.e == "nasceu" and x.falsa:
					nasc.append(x.t)
					evid = evid or D.por_id[x.id].has("evidencia")
				elif x.e == "some" and x.falsa:
					some.append(x.t)
		var bom := nasc.size() >= 5
		for i in range(1, nasc.size()):
			bom = bom and nasc[i] - nasc[i - 1] > 44.8 and nasc[i] - nasc[i - 1] < 70.3
		for i in some.size():
			bom = bom and perto(some[i] - nasc[i], 20.0, 0.2)
		ok(bom and not evid, "noite %d, ela no passo %d: uma a cada 45 a 70 s, por 20 s, nunca uma evidência (%d)" % [q[0], q[2], nasc.size()])
		ok(s.cerco.alvo(s) == q[2], "alucinação não a traz para mais perto")
	var s := limpo(2)
	s.nasce(D.por_id["coz_geladeira"], "cozinha", {"falsa": true, "fim": 200.0})
	s.reportar("abertura", "cozinha")
	var l := ate(s, "laudo")
	ok(not l.certo and s.erros == 1 and s.ativas.is_empty(), "reportar alucinação é erro, e ela some")


func roubo(id: String) -> Dictionary:
	return D.eventos.filter(func(e): return e.id == id)[0]


## Um roubo de verdade, da lista de acontecimentos, etapa por etapa.
func _bandidos() -> void:
	var s := limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 44.0)
	ok(s.roteiro.band.fase == "muro" and s.na_sala("frente").size() == 1, "44 s: ainda no jardim")
	corre(s, 2.0)
	ok(s.roteiro.band.fase == "dentro" and s.na_sala("sala").size() == 1 and s.na_sala("frente").is_empty(), "45 s: já na Sala")
	corre(s, 40.0)
	ok(s.roteiro.band.fase == "casa" and s.na_sala("sala").is_empty() and s.cerco.alvo(s) == 1, "85 s: a casa pega os dois, e ela chega um passo mais perto")
	var ev := corre(s, 12.0)
	var mortos := s.ativas.filter(func(a): return a.id == "cor_ladrao_teto")
	ok(tem(ev, "nasceu") and mortos.size() == 1 and mortos[0].tipo == "corpo" and mortos[0].conta, "e o corpo dele aparece no teto do Corredor, parado, para ser reportado")
	corre(s, 60.0)
	ok(s.roteiro.band.is_empty() and s.na_sala("corredor").size() == 1 and s.acabou == "", "o roubo acaba; o corpo fica até alguém reportar")
	s.reportar("corpo", "corredor")
	var l := ate(s, "laudo", 90.0)
	ok(l.certo and l.ids == ["cor_ladrao_teto"] and s.na_sala("corredor").is_empty() and s.erros == 0, "reportar Corpo limpa")
	s = limpo(2)                                                      # outra cena no mesmo sofá espera os ladrões saírem dali
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 48.0)
	var ladrao: int = s.roteiro.band.n
	var mulher: Dictionary = {"id": "teste", "acao": "anomalia", "anomalia": "sala_mulher_sofa", "sempre": true}
	s.olhar("frente")
	ok(s.roteiro._pode(s, mulher, 99.0) == "espera", "com ladrão na Sala, a cena da Sala espera")
	corre(s, 38.0)
	ok(s.roteiro.band.fase == "casa" and s.ativas.all(func(a): return a.n != ladrao), "a casa pega os ladrões, e eles saem da Sala")
	ok(s.total == 1, "um roubo conta uma vez só, por mais cômodos que passe (%d)" % s.total)
	ok(s.roteiro._pode(s, mulher, 99.0) == "vai", "e a cena que esperava pode vir")
	s = limpo(2)                                                      # Hora Morta: nada muda com a imagem ainda na tela
	s.roteiro._faz(s, {"id": "teste", "acao": "hora_morta", "escuro": 6, "anomalias": 3})
	corre(s, Roteiro.APAGA - 0.3)
	ok(s.ativas.is_empty() and s.roteiro.tela(s.t) > 0.0, "a tela ainda está apagando, e nada mudou")
	corre(s, 0.6)
	ok(s.ativas.size() == 3 and s.roteiro.tela(s.t) <= 0.0, "tela toda apagada: agora mudam três coisas")
	corre(s, 8.0)
	ok(s.ativas.size() == 3 and s.roteiro.tela(s.t) >= 1.0, "a imagem volta, e as três estão lá")
	s = limpo(2)
	var guardados: Dictionary = s.director.reservados.duplicate()
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 40.0)
	s.reportar("invasor", "frente")
	ev = corre(s, 29.0)
	ok(not s.roteiro.band.is_empty() and s.roteiro.band.fase == "muro", "a polícia vem vindo, e eles ficam onde estão")
	ev = corre(s, 2.0)
	ok(tem(ev, "policia") and s.roteiro.band.is_empty() and s.resolvidas == 1, "polícia em 30 s: eles fogem")
	corre(s, 90.0)
	ok(s.na_sala("corredor").is_empty() and s.director.reservados.keys().all(func(q): return int(s.director.reservados[q]) == int(guardados.get(q, 0))), "quem fugiu não morre lá dentro, e os lugares guardados voltam a ser de todos")
	for q in ["roubo_bau", "roubo_poco", "roubo_facas"]:              # a polícia resolve em qualquer cômodo por onde eles passam
		var e := roubo(q)
		for i in e.etapas.size():
			s = limpo(int(e.noites[-1]))
			s.roteiro._chegam(s, e)
			var c: String = D.por_id[e.etapas[i][0]].comodo
			s.olhar("guarita")
			for k in 4000:
				if s.roteiro.band.i == i:
					break
				s.tick()
			s.tira_eventos()
			s.reportar("invasor", c)
			ev = corre(s, 31.0)
			ok(s.resolvidas == 1 and s.erros == 0 and s.roteiro.band.is_empty() and s.total == 1 and s.laudos[-1].linha.begins_with("LAUDO_" + e.etapas[i][0]), "%s, parada %d (%s): a polícia leva, e conta uma vez só" % [q, i + 1, c])
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	s.reportar("presenca", "frente")
	l = ate(s, "laudo")
	ok(not l.certo and l.linha == "LAUDO_E_GENTE" and s.erros == 0 and s.na_sala("frente").size() == 1, "mandar os Lavadores para bandido: eles dizem que é com a polícia, sem contar erro")
	for q in [[40.0, "frente"], [44.5, "frente"], [70.0, "sala"], [84.5, "sala"]]:      # eles mudam de cômodo enquanto a equipe vai
		s = limpo(2)
		s.roteiro._chegam(s, roubo("roubo_teto"))
		corre(s, q[0])
		s.reportar("presenca", q[1])
		l = ate(s, "laudo")
		ok(l.linha == "LAUDO_E_GENTE" and s.erros == 0, "reportado aos %.1f s na %s: você viu certo, não é erro" % [q[0], q[1]])
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 50.0)
	ok(s.total == 1, "da Frente para a Sala é a mesma visita: conta uma vez só")
	s.reportar("invasor", "sala")
	for x in corre(s, 31.0):
		if x.e == "policia":
			ok(x.certo and x.get("ids", []) == ["frente_bandidos", "sala_bandidos"], "a polícia certa preenche a ficha das duas paradas no Arquivo")
	s = limpo(2)
	s.reportar("invasor", "sala")
	corre(s, 31.0)
	ok(s.erros == 1, "chamar a polícia à toa é erro")
	s = limpo(2)
	s.nasce_id("sala_cracha_azul")
	s.reportar("invasor", "sala")
	ev = corre(s, 31.0)
	ok(s.erros == 0 and s.resolvidas == 1 and s.na_sala("sala").is_empty() and s.laudos[-1].linha == "LAUDO_sala_cracha_azul", "parece gente viva: a polícia vai, e ele some da imagem")
	s = limpo(2)
	s.nasce_id("sala_retratos")
	s.reportar("invasor", "sala")
	corre(s, 31.0)
	ok(s.erros == 0 and s.na_sala("sala").size() == 1 and s.laudos[-1].linha == "LAUDO_POLICIA_OUTRO", "polícia para coisa que não é gente: não resolve, e não conta erro")
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 86.0)
	s.reportar("invasor", "sala")
	corre(s, 31.0)                                                  # quando chega, a casa já se fechou
	ok(s.erros == 0 and s.laudos[-1].linha == "LAUDO_POLICIA_TARDE", "polícia tarde demais: conta o que achou, e não é erro")
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 100.0)
	s.reportar("invasor", "corredor")
	corre(s, 31.0)
	ok(s.erros == 0 and s.vizinhas == 1 and s.na_sala("corredor").is_empty() and s.laudos[-1].linha == "LAUDO_cor_ladrao_teto", "o corpo também sai com a polícia, valendo um pouco menos")
	# olhando para eles, mudam de cômodo só depois de um tempo; e o corpo não brota na sua frente
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_facas"))
	s.olhar("frente")
	corre(s, 50.0)
	ok(s.roteiro.band.fase == "muro", "com você olhando, eles esperam para entrar")
	corre(s, 10.0)
	ok(s.roteiro.band.fase == "dentro", "mas não esperam para sempre")
	# a Noite 1: o ladrão entra depois das duas, a casa o pega às três, e o corpo vem com o tipo que acabou de entrar no painel
	var r1 := roubo("roubo_1")
	s = limpo(1)
	s.t = s.hora_s(r1.quando[1])
	s.roteiro._chegam(s, r1)
	s.olhar("vo")
	var pegou := ate(s, "bandidos", 60.0)
	while not pegou.is_empty() and pegou.fase != "casa":
		pegou = ate(s, "bandidos", 200.0)
	ok(pegou.t >= s.hora_s("03:00") and pegou.t < s.hora_s("03:03"), "Noite 1: a casa pega o ladrão às 3 em ponto (%.1f min depois)" % ((pegou.t - s.hora_s("03:00")) / 200.0 * 60.0))
	corre(s, 12.0)
	ok(s.na_sala("sala").any(func(a): return a.id == "sala_ladrao_sofa") and s.tipos.has("corpo"), "e deixa o corpo no sofá, já com o tipo Corpo no painel")
	s = limpo(2)
	s.nasce_id("sala_retratos")
	var lugar: Array = D.por_id["sala_retratos"].lugar
	for d in D.anomalias:                                           # a cena marcada toma o lugar da outra: a que saiu não era sua para resolver
		if d.comodo == "sala" and d.id != "sala_retratos" and d.lugar.any(func(x): return lugar.has(x)) and D.tem_visual(d.id):
			s.nasce_id(d.id)
			break
	ok(s.total == s.contam(), "o que saiu sozinho não entra na conta da nota")
	s = limpo(3)
	s.quinto = true
	s.reportar("presenca", "frente")
	l = ate(s, "laudo")
	ok(not l.certo and l.linha == "LAUDO_NAO_SAI" and s.erros == 0, "o quinto na van: eles também viram, e não conta erro")


## O que a revisão de 24-12 achou, para não voltar.
func _revisao() -> void:
	var cena := func(id: String) -> Dictionary: return {"id": "teste", "acao": "anomalia", "anomalia": id, "sempre": true}
	var s := limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	s.olhar("guarita")
	ok(s.roteiro.band.fase == "muro" and s.roteiro._pode(s, cena.call("sala_mulher_sofa"), 99.0) == "espera", "a cena da Sala espera também quem ainda vai entrar nela")
	ok(s.roteiro._pode(s, cena.call("cor_vulto"), 99.0) == "espera", "e a do Corredor espera o corpo que vai aparecer ali")
	ok(s.roteiro._pode(s, cena.call("vo_cadeira_balanca"), 99.0) == "vai", "onde eles não passam, a cena vem")
	ok(s.roteiro._pode(s, {"acao": "outro_na_cadeira", "dura": 9}, 0.0) == "espera", "com a CAM 0 aberta, ninguém surge na sua cadeira")
	s = limpo(2)
	s.olhar("sala")
	ok(s.roteiro._pode(s, {"acao": "outro_na_cadeira", "dura": 9}, 0.0) == "vai", "com outra câmera aberta, sim")
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 52.0)
	ok(s.roteiro.band.fase == "muro", "você olha para a Sala: eles esperam para entrar nela")
	s.olhar("vo")
	corre(s, 0.3)
	ok(s.roteiro.band.fase == "dentro", "você desvia o olhar, e eles entram")
	s = limpo(2)                                                      # a polícia revista a casa toda: o laudo diz onde os achou
	s.roteiro._chegam(s, roubo("roubo_facas"))
	s.olhar("guarita")
	corre(s, 50.0)
	var onde: String = s.roteiro.band.salas[-1]
	s.reportar("invasor", "vo")
	corre(s, 31.0)
	ok(onde == "cozinha" and s.resolvidas == 1 and s.laudos[-1].comodo == "cozinha", "polícia chamada para o cômodo errado: o laudo sai com o certo (%s)" % s.laudos[-1].comodo)
	var junto := false
	for k in 14:                                                      # o corpo não nasce no cômodo que a equipe está limpando: seria limpo sem ninguém ver
		s = limpo(2)
		s.roteiro._chegam(s, roubo("roubo_teto"))
		s.olhar("guarita")
		corre(s, 50.0 + 3.0 * k)
		s.reportar("presenca", "corredor")
		for i in 1200:
			s.tick()
			if s.tira_eventos().any(func(x): return x.e == "nasceu" and x.id == "cor_ladrao_teto") and s.lavadores.limpando("corredor"):
				junto = true
	ok(not junto, "o corpo espera a equipe sair do cômodo")
	s = limpo(3)
	s.nasce_id("sala_velorio")
	s.abre_lugar(D.por_id["sala_ladrao_tv"])
	ok(s.na_sala("sala").is_empty(), "uma cena que toma o cômodo inteiro sai antes de o ladrão entrar")
	s = limpo(2)
	s.t = s.hora_s("03:33") + 1.0
	s._laudo("sala", "LAUDO_NADA_1")
	var solto: String = s.laudos[-1].hora
	s.roteiro.trava = s.t
	s._laudo("sala", "LAUDO_NADA_1")
	ok(Letreiro.so_hora(solto) != "03:33" and Letreiro.so_hora(s.laudos[-1].hora) == "03:33", "os minutos só aparecem com o relógio travado")
	s = NightSim.new().inicia(D, 1, 5, {"tutorial": true})
	s.olhar("sala")
	corre(s, s.hora_s("01:00") - 5.0)
	ok(s.tutorial == 2, "ninguém reportou a geladeira: a aula ainda espera")
	corre(s, 40.0)
	ok(s.tutorial == 0 and s.total >= 2, "à 01:00 a aula acaba sozinha, e a noite segue (%d coisas)" % s.total)


## Duas imagens que viram um remendo na câmera nunca estão juntas no mesmo cômodo (tools/cruza.py mede na arte; gera_dados.py dá a elas um lugar "#").
func _mistura() -> void:
	var s := limpo(3)
	s.olhar("cozinha")
	var so := func(a: Dictionary, b: Dictionary, marca: bool) -> bool: return a.lugar.any(func(l): return l.begins_with("#") == marca and b.lugar.has(l))
	var cabem := s.director.candidatas(s).filter(func(k): return k.comodo == "sala").map(func(k): return k.def)
	var par := []
	for a in cabem:
		for b in cabem:
			if par.is_empty() and a.id != b.id and so.call(a, b, true) and not so.call(a, b, false):
				par = [a, b]
	ok(not par.is_empty(), "há imagens que não cabem juntas na Sala")
	if par.is_empty():
		return
	s.nasce(par[0], "sala")
	ok(not s.director.candidatas(s).any(func(k): return k.def.id == par[1].id), "com %s na câmera, %s não sai" % [par[0].id, par[1].id])
	var e := {"acao": "anomalia", "anomalia": par[1].id}
	ok(s.roteiro._pode(s, e, 10.0) == "espera" and s.roteiro._pode(s, e, 61.0) == "desiste", "a cena marcada espera um minuto e depois fica para outra noite")
	e["sempre"] = true
	ok(s.roteiro._pode(s, e, 61.0) == "vai", "a que a história não dispensa vem assim mesmo")
	s = limpo(1)
	var prova: Dictionary = D.por_id["sala_livro_visitas"]
	s.nasce(prova, "sala")
	var briga: Array = D.anomalias.filter(func(d): return d.comodo == "sala" and so.call(prova, d, true) and not so.call(prova, d, false))
	ok(not briga.is_empty(), "há o que se misture com o livro de visitas")
	s.abre_lugar(briga[0])
	ok(s.na_sala("sala").size() == 1, "uma prova da história não some porque %s se mistura com ela" % briga[0].id)
	s = limpo(1)
	s.nasce(briga[0], "sala")
	s.abre_lugar(prova)
	ok(s.na_sala("sala").is_empty(), "e o que não é prova dá o lugar a ela")
	s = limpo(3)
	var nao: Array = D.comodos.sala.get("ela_nao", []).filter(func(id): return D.por_id[id].comodo == "sala")
	ok(not nao.is_empty(), "há coisas na Sala que se misturam com ela")
	s.nasce(D.por_id[nao[0]], "sala")
	s.olhar("cozinha")
	s.ela.solta = true
	s.ela.comodo = "corredor"
	s.ela._vai = "sala"
	s.ela.sai = s.t
	corre(s, 15.0)
	ok(s.ela.comodo == "corredor", "ela espera o cômodo esvaziar")
	corre(s, 15.0)
	ok(not s.ela.comodo in ["corredor", "sala"], "e, se não esvazia, passa por ele sem parar (%s)" % s.ela.comodo)


## As cenas da história: cinco por cômodo, cada uma com título, laudo e tipo aceito. Só vêm marcadas pela agenda, na noite delas, e a casa não repete uma que você já viu enquanto tiver outra.
func _historia() -> void:
	const Q := 40
	var cenas: Array = D.eventos.filter(func(e): return e.grupo == "historia")
	for c in ["frente", "sala", "cozinha", "corredor", "davi", "vo", "porao"]:
		var n: int = cenas.filter(func(e): return D.por_id[e.anomalia].comodo == c).size()
		ok(n == 5, "%s: 5 cenas da história (%d)" % [c, n])
	ok(cenas.all(func(e): return tr("LAUDO_" + e.anomalia) != "LAUDO_" + e.anomalia), "todas têm laudo")
	for n in [1, 2, 3]:
		var da_noite: Array = cenas.filter(func(e): return e.noites.any(func(x): return int(x) == n))
		var ja := []
		var quantas: Array = D.da_noite(n).sorteio.historia
		var certo := true
		var cedo := 0
		var repetiu := 0
		for sem in Q:
			if ja.size() >= da_noite.size():
				ja = []
			var s := NightSim.new().inicia(D, n, 7000 + sem, {"ja": ja})
			var l: Array = s.roteiro.pend.filter(func(q): return q.ev.grupo == "historia")
			certo = certo and l.size() >= int(quantas[0]) - 1 and l.size() <= int(quantas[1]) and l.all(func(q): return da_noite.has(q.ev))
			cedo += int(n == 1 and l.any(func(q): return q.t < s.hora_s("03:00")))
			if da_noite.size() - ja.size() >= int(quantas[1]):
				repetiu += int(l.any(func(q): return ja.has(q.ev.id)))
			ja += l.map(func(q): return q.ev.id)
		ok(certo, "noite %d: de %s cenas, só as dela" % [n, quantas])
		ok(repetiu == 0, "noite %d: cena já vista só volta quando acabam as novas" % n)
		ok(cedo == 0, "noite %d: nenhuma antes das 3h da primeira noite" % n)


## Quem perde a mesma noite de novo e de novo ganha um pouco mais de tempo com ela no vidro. No Pesadelo, não.
func _alivio() -> void:
	var base: float = limpo(2).cerco.limite
	var com := func(q: int, op := {}) -> float: return NightSim.new().inicia(D, 2, 1, {"perdeu": q}.merged(op)).cerco.limite
	ok(com.call(0) == base and com.call(1) == base + 6.0 and com.call(3) == base + 18.0 and com.call(9) == base + 18.0, "cada derrota seguida dá 6 s a mais no vidro, até 18 (%.0f a %.0f s)" % [base, com.call(9)])
	ok(com.call(3, {"pesadelo": true}) == com.call(0, {"pesadelo": true}) and D.noites["2"].cerco.vidro_seg == base, "no Pesadelo não há alívio, e os números da noite não mudam para quem ganhou")


## Enquanto a imagem ainda está na tela, nada surge nem some nela. E quem você reportou sai, mesmo com um roubo em outro cômodo.
func _a_vista() -> void:
	var s := limpo(2)
	s.olhar("sala")
	s.roteiro._faz(s, {"id": "teste", "acao": "hora_morta", "escuro": 6, "anomalias": 0})
	corre(s, Roteiro.APAGA - 0.3)
	ok(s.vendo("sala") and not s.sinal("sala") and not s.director.candidatas(s).any(func(k): return k.comodo == "sala"), "a tela ainda escurece: você está vendo a Sala, e nada muda nela")
	corre(s, 0.6)
	ok(not s.vendo("sala") and s.director.candidatas(s).any(func(k): return k.comodo == "sala"), "tela apagada: agora pode")
	corre(s, 8.0)
	s.roteiro._chuvisca(s, 2.6)
	corre(s, Roteiro.SOBE - 0.2)
	ok(s.vendo("sala"), "o chiado ainda sobe: você está vendo")
	corre(s, 0.6)
	ok(not s.vendo("sala"), "o chiado cobriu tudo")
	corre(s, 1.0)
	ok(s.vendo("sala") and s.t < s.roteiro.chuvisco_ate, "e quando ele começa a baixar, a imagem já voltou")
	s = limpo(3)                                                      # o alçapão não apaga o ladrão que está no quarto
	var bau: Dictionary = D.eventos.filter(func(e): return e.id == "roubo_bau")[0]
	s.roteiro._chegam(s, bau)
	s.olhar("guarita")
	for k in 4000:
		if s.roteiro.band.i == 2:
			break
		s.tick()
	s.olha_alcapao()
	ok(s.na_sala("vo").any(func(a): return a.n == s.roteiro.band.n) and (s.quebrou.has(7) or NightSim.cruza(D.por_id["vo_ladrao"], D.por_id["vo_alcapao_aberto"])), "olhar o alçapão com o ladrão no quarto: ele continua lá")
	s = limpo(2)                                                      # um vulto na rua e um roubo na Sala: a polícia resolve os dois
	s.roteiro._chegam(s, D.eventos.filter(func(e): return e.id == "roubo_teto")[0])
	s.olhar("guarita")
	for k in 4000:
		if s.roteiro.band.i == 1:
			break
		s.tick()
	var vulto: Dictionary = D.anomalias.filter(func(d): return d.comodo == "frente" and s.na_noite(d) and d.tipo != "invasor" and d.aceita.has("invasor") and not d.has("evidencia"))[0]
	s.nasce(vulto, "frente")
	s.reportar("invasor", "frente")
	var ev := corre(s, 31.0).filter(func(x): return x.e == "policia")
	ok(ev.size() == 1 and ev[0].certo and ev[0].ids.has(vulto.id) and ev[0].ids.has("sala_bandidos") and s.na_sala("frente").is_empty() and s.roteiro.band.is_empty() and s.resolvidas == 2 and s.laudos[-1].linha == "LAUDO_sala_bandidos", "Invasor na Frente com ladrão na Sala: saem %s e os ladrões" % vulto.id)
	var guarda: Dictionary = D.arte                                  # coisa que muda de cômodo só aparece onde a imagem dela existe
	D.exige_arte = true
	D.arte = {"sala": {"davi_coelho_fora": 1}, "corredor": {}}
	ok(D.tem_visual("davi_coelho_fora") and D.tem_visual("davi_coelho_fora", "sala") and not D.tem_visual("davi_coelho_fora", "corredor") and D.tem_visual("int_repete", "corredor"), "o coelho não nasce invisível no Corredor")
	D.arte = guarda
	D.exige_arte = false


## O que ninguém pôde ver não conta: cena marcada espera a equipe sair do cômodo, a visita espera a limpeza do portão, e Ela não aparece por cima de uma
## cena que já toma o cômodo inteiro.
func _espera_a_equipe() -> void:
	var s := limpo(2)
	s.olhar("guarita")
	var e := {"acao": "anomalia", "anomalia": "coz_potes", "sempre": true}
	ok(s.roteiro._pode(s, e, 0.0) == "vai", "cozinha livre: a cena marcada entra")
	s.nasce(D.por_id["coz_geladeira"], "cozinha")
	s.reportar("abertura", "cozinha")
	corre(s, 1.0)
	ok(s.lavadores.vem("cozinha") and not s.lavadores.vem("sala") and s.roteiro._pode(s, e, 0.0) == "espera" and s.roteiro._pode(s, e, 61.0) == "vai", "a equipe vai limpar a Cozinha: a cena espera, mas não a noite toda")
	for k in 6000:
		if not s.lavadores.vem("cozinha"):
			break
		s.tick()
	ok(s.na_sala("cozinha").is_empty() and s.resolvidas == 1 and s.roteiro._pode(s, e, 0.0) == "vai", "a equipe saiu: agora ela entra")
	s = limpo(2)
	s.olhar("guarita")
	var v := {"acao": "visita", "visita": "padeiro"}
	s.nasce(D.por_id["frente_comprida"], "frente")
	ok(s.roteiro._pode(s, v, 46.0) == "vai", "ninguém reportou quem está no muro: a visita não espera mais que 45 s")
	s.reportar("presenca", "frente")
	ok(s.lavadores.vem("frente", true) and s.roteiro._pode(s, v, 46.0) == "espera" and s.roteiro._pode(s, v, 91.0) == "vai", "com o chamado certo já feito, ela dá tempo de limpar")
	s = limpo(3)
	s.olhar("guarita")
	s.ela.comeca(s)
	ok(s.ela.visivel_em(s) == "vo", "Ela está no quarto")
	var m := s.nasce(D.por_id["vo_1979"], "vo")
	ok(s.ela.visivel_em(s) == "", "o quarto de 1979 já tem a Vó na cadeira: Ela não aparece por cima")
	s.tira(m.n)
	ok(s.ela.visivel_em(s) == "vo", "1979 passou: ela está lá")
	s.nasce(D.por_id["sala_velorio"], "sala")
	ok(not s.ela._cabe(s, "sala") and s.ela._cabe(s, "davi"), "e ela não entra na Sala durante o velório")


## Quem toca o interfone aparece na CAM 1, em pé junto do muro: nada mais pode estar ali ao mesmo tempo.
func _calcada() -> void:
	var s := limpo(2)
	s.olhar("sala")
	var e := {"acao": "visita", "visita": "padeiro"}
	ok(s.roteiro._pode(s, e, 0.0) == "vai", "calçada livre: o padeiro toca")
	s.nasce(D.por_id["frente_comprida"], "frente")
	ok(s.roteiro._pode(s, e, 0.0) == "espera" and s.roteiro._pode(s, e, 46.0) == "vai", "com alguém por cima do muro, ele espera, mas não a noite toda")
	ok(s.roteiro._pode(s, {"acao": "visita", "visita": "davi_voz"}, 0.0) == "vai", "voz sem corpo não ocupa a calçada")
	var antes := s.total
	s.roteiro._faz(s, e)
	ok(s.na_sala("frente").is_empty() and s.total == antes - 1 and not s.guarita.visita.is_empty(), "quando ele toca, o lugar é dele")
	ok(s.ocupado("frente", "muro") and not s.ocupado("frente", "gramado") and not s.director.candidatas(s).any(func(k): return k.comodo == "frente" and k.def.lugar.any(func(l): return NightSim.CALCADA.has(l))), "e nada nasce ali enquanto ele espera")


func _queda() -> void:
	var s := limpo(2)
	s.nasce(D.por_id["coz_geladeira"], "cozinha")
	s.guarita.apaga(s)
	var ev := corre(s, 13.0)
	ok(s.cerco.passo == 1, "queda de energia: no começo, só o que já estava errado conta")
	ok(not s.sinal("vo") and ev.filter(func(x): return x.e == "batida").size() in [3, 4, 5], "sem câmera, e batem no vidro a cada 2 ou 3 s")
	var o: Array = s.guarita.ordem.duplicate()
	s.guarita.disjuntor(s, o[0])
	ok(s.guarita.disjuntor(s, o[2]) == "errou" and s.guarita.ligados.is_empty(), "errar a ordem desarma tudo")
	ok(tem(corre(s, 26.0), "rosto_vidro") and s.cerco.alvo(s) == 3, "no escuro ela anda: um passo a cada 14 s")
	var n: int = s.contam()
	for i in o:
		s.guarita.disjuntor(s, i)
	ok(not s.guarita.queda and s.contam() == n + 2, "a luz volta e duas coisas mudaram")
	var a := NightSim.new().inicia(D, 2, 5)
	var b := NightSim.new().inicia(D, 2, 5)
	a.guarita.apaga(a)
	b.guarita.apaga(b)
	ok(a.guarita.ordem == b.guarita.ordem, "a ordem dos disjuntores vem da semente")
	a = NightSim.new().inicia(D, 2, 6)
	a.guarita.apaga(a)
	ok(a.guarita.ordem != b.guarita.ordem or a.semente == b.semente, "e muda de uma noite para outra")


func _ela() -> void:
	var s := limpo(3)
	s.camera = "vo"
	s.t_cam = 0.0
	s.ela.comeca(s)
	s.ela.sai = s.t
	corre(s, 20.0)
	ok(s.ela.comodo == "vo", "com você olhando, ela não sai do lugar")
	ok(s.cerco.alvo(s) == 0, "no próprio quarto ela não conta")
	for q in [["movimento", "LAUDO_TIPO_ERRADO"], ["invasor", "LAUDO_POLICIA_VIU"]]:
		var e := limpo(3)
		e.ela.comeca(e)
		e.ela.comodo = "corredor"
		e.ela.sai = e.t + 500.0
		e.reportar(q[0], "corredor")
		corre(e, 40.0)
		ok(e.erros == 0 and e.laudos[-1].linha == q[1], "ela à vista no Corredor, reportada como %s: tem coisa ali, não é erro" % q[0])
	s.reportar("presenca", "vo")
	ok(ate(s, "laudo").linha == "LAUDO_ELA_JA" and s.erros == 0 and s.resolvidas == 0, "reportar ali não conta nem como erro nem como acerto")
	s.olhar("cozinha")
	corre(s, 1.0)
	ok(s.ela.comodo == "corredor", "você tira os olhos e ela anda")
	var sai := s.ela.sai - s.t
	ok(sai > 43.0 and sai <= 70.0, "fica de 45 a 70 s em cada cômodo")
	ok(s.cerco.alvo(s) == 1, "fora do quarto, conta como uma coisa errada na casa")
	s.olhar("corredor")
	corre(s, 5.0)
	var g: int = s.cerco.alvo(s)
	corre(s, 5.0)
	ok(g == 1 and s.cerco.alvo(s) == 2 and s.ela.comodo == "corredor", "olhar segura, e custa: depois de 6 s ela chega um passo mais perto do seu vidro")
	s.reportar("presenca", "corredor")
	ok(ate(s, "laudo").certo and s.ela.comodo == "vo", "reportar Presença a leva de volta para o quarto")
	sai = s.ela.sai - s.t
	ok(sai > float(s.cfg.ela_quarto[0]) - 1.0 and sai <= float(s.cfg.ela_quarto[1]) + 0.1, "e ela sai de novo em %d a %d s (%.0f)" % [s.cfg.ela_quarto[0], s.cfg.ela_quarto[1], sai])
	s = limpo(3)
	s.ela.comeca(s)
	s.olhar("cozinha")
	s.ela.comodo = "corredor"
	s.ela.sai = s.t + 4.0
	s.reportar("presenca", "corredor")
	var l := ate(s, "laudo")
	ok(s.ela.comodo != "corredor" and not l.certo and l.linha == "LAUDO_ela_relance" and s.erros == 0, "ela saiu antes de eles chegarem: chão molhado, sem erro")
	s = limpo(3)
	s.ela.comeca(s)
	s.ela.comodo = "frente"
	s.ela.sai = s.t
	s.olhar("cozinha")
	var ev := corre(s, 0.3)
	ok(tem(ev, "ela_no_vidro") and s.cerco.passo >= 2 and s.cerco.alvo(s) == 2 and s.ela.comodo == "vo", "chegou à guarita: dois passos mais perto de uma vez, e ela volta ao quarto")


func _interfone() -> void:
	var s := limpo(2)
	s.guarita.chama_interfone(s, "cracha_azul")
	var f := ate(s, "visita_fim", 40.0)
	ok(perto(f.t, 25.0, 0.3) and f.decisao == "ignorar" and s.quebrou.is_empty(), "25 s para decidir; ignorar vale como não abrir")
	s = limpo(2)
	s.guarita.chama_interfone(s, "cracha_azul")
	s.guarita.abre_interfone(s)
	var ks: Array = D.visitantes.cracha_azul.perguntas.keys() if D.visitantes.cracha_azul.perguntas is Dictionary else D.visitantes.cracha_azul.perguntas.map(func(q): return q.id if q is Dictionary else q)
	var feitas := 0
	for k in ks + ["mais_uma", "outra"]:
		feitas += int(s.guarita.pergunta(s, str(k)))
	ok(feitas == 3, "até três perguntas (%d)" % feitas)
	s = limpo(2)
	s.guarita.chama_interfone(s, "cracha_azul")
	s.guarita.abre_interfone(s)
	corre(s, 20.0)
	s.guarita.espia(s)
	corre(s, 10.0)
	s.guarita.espia(s)                                              # a segunda vez não dá mais tempo
	f = ate(s, "visita_fim", 40.0)
	ok(perto(f.t, 5.0, 0.3) or perto(f.t, 35.0, 0.3), "olhar a CAM 1 dá 15 s para ver e voltar, uma vez só (%.1f)" % f.t)
	s = limpo(2)
	s.guarita.chama_interfone(s, "cracha_azul")
	s.guarita.abre_interfone(s)
	s.guarita.decide(s, "abrir")
	ok(s.cerco.alvo(s) == 2 and s.na_sala("sala").any(func(a): return a.tipo == "presenca") and s.quebrou.has(3), "abrir para o crachá azul: uma Presença na Sala, e ela dois passos mais perto")
	s = limpo(3)
	s.guarita.chama_interfone(s, "davi_voz")
	s.guarita.decide(s, "abrir")
	ok(s.cerco.alvo(s) == 2 and s.guarita.portao_marcas, "abrir para a voz do menino: dois passos, e as marcas no portão")
	s = limpo(3)
	s.guarita.chama_interfone(s, "nelson_2")
	s.guarita.decide(s, "abrir")
	s.cerco.empurra(s, 5, 500.0, true)
	corre(s, 10.0)
	ok(perto(s.cerco.tempo, 6.0, 0.3) and s.guarita.nelson == "dentro" and s.quebrou.is_empty(), "abrir para Seu Nelson: com gente do lado, ela demora mais no vidro (%.1f em 10 s)" % s.cerco.tempo)
	s = limpo(3)
	s.guarita.chama_interfone(s, "nelson_2")
	s.guarita.decide(s, "nao")
	ok(s.guarita.nelson == "fora" and s.arquivo.size() == 1, "não abrir: o chapéu dele fica no portão")


func _cadeira_e_alcapao() -> void:
	var s := limpo(2)
	s.guarita.outro = {"ini": s.t, "dura": 12.0, "visto": -1.0, "qual": "outro"}
	s.olhar("guarita")
	corre(s, 1.0)
	s.virar("janela")
	ok(s.quebrou.has(6) and s.cerco.passo == 5, "virar-se com alguém na sua cadeira: ela está ali, no vidro")
	corre(s, 13.0)
	ok(s.cerco.alvo(s) == 1 and s.acabou == "", "e depois recua, mas fica por perto")
	s = limpo(3)
	s.olha_alcapao()
	ok(s.quebrou.has(7) and s.na_sala("vo").any(func(a): return a.id == "vo_alcapao_aberto"), "Noite 3: olhar demais abre o alçapão")
	s = limpo(2)
	s.olha_alcapao()
	ok(s.quebrou.is_empty(), "e só na Noite 3")


func _conta() -> void:
	var s := limpo(3)
	s.roteiro._faz(s, {"acao": "saem_tres", "dura_ate": 80})
	s.reportar("luz", "sala")
	ate(s, "laudo")
	ok(s.lavadores.quantos == 3 and s.na_sala("sala").any(func(a): return a.id == "lav_quarto"), "saem três, e o quarto ficou")
	corre(s, 200.0)
	ok(s.na_sala("sala").any(func(a): return a.id == "lav_quarto"), "e fica até alguém reportar")
	s.reportar("presenca", "sala")
	var l := ate(s, "laudo")
	ok(l.certo and s.lavadores.quantos == 4, "reportar Presença ali: \"um dos nossos\", e são quatro de novo")
	s = limpo(3)
	s.roteiro._faz(s, {"acao": "saem_cinco", "dura_ate": 40})
	s.reportar("luz", "sala")
	ate(s, "laudo")
	ok(s.lavadores.quantos == 5, "depois, saem cinco")
	ate(s, "lavadores_van", 40.0)
	ok(s.quinto and s.lavadores.quantos == 4 and s.evidencia_aqui("E11"), "o quinto fica na van: dá para fotografar")


## §5.11: quando cada evidência pode ser registrada.
func _provas() -> void:
	for n in [1, 2, 3]:
		var s := limpo(n)
		s.t = 5.0
		ok(s.evidencia_aqui("E4"), "o bilhete da cadeira vale na Noite %d" % n)
		ok(s.evidencia_aqui("E12"), "a foto de 1979 vale na Noite %d" % n)
		ok(s.evidencia_aqui("E10") == (n == 3), "a boca do poço só existe na Noite 3 (Noite %d)" % n)
		for e in D.evidencias:
			if e.has("anomalia"):
				ok(not s.evidencia_aqui(e.id), "%s não vale sem a anomalia (Noite %d)" % [e.id, n])
				if D.por_id[e.anomalia].noites.any(func(k): return int(k) == n):
					s.nasce(D.por_id[e.anomalia], e.comodo)
					ok(s.evidencia_aqui(e.id) and s.registra(e.id) and not s.registra(e.id), "%s vale com ela no cômodo, uma vez só" % e.id)
					s.reportar(D.por_id[e.anomalia].tipo, e.comodo)
					ate(s, "laudo")
					ok(not s.evidencia_aqui(e.id), "%s some depois da limpeza" % e.id)


func _diretor() -> void:
	for n in [1, 2, 3]:
		var teto := 0
		var olhando := 0
		var rep := {}
		var dupla := false
		var vivas := 0
		for sem in 12:
			var s := NightSim.new().inicia(D, n, 100 + sem)
			var vistas := {}
			var i := 0
			while s.acabou == "" and s.t < s.hora_s("05:50"):
				i += 1
				if i % 70 == 0:
					s.olhar(s.cameras[(i / 70) % s.cameras.size()])
				s.cerco.tempo = 0.0                                   # aqui só interessa o sorteio
				s.tick()
				for x in s.tira_eventos():
					if x.e == "nasceu" and not x.falsa and D.por_id[x.id].get("especial", false) == false and x.tipo != "invasor":      # dois roubos na mesma noite entram pelo mesmo muro
						dupla = dupla or vistas.has(x.id)
						vistas[x.id] = true
						var a: Array = s.ativas.filter(func(q): return q.n == x.n)
						if not a.is_empty() and a[0].ao_vivo:
							vivas += 1
						elif s.vendo(x.comodo):
							olhando += 1
				teto = maxi(teto, s.contam())
				if s.contam() > 3:                                         # um jogador qualquer limpa de vez em quando
					for a in s.ativas.duplicate():
						if a.conta and s.rnd.randf() < 0.004:
							s.tira(a.n)
			rep[sem] = vistas.size()
		ok(not dupla, "noite %d: nenhuma anomalia repete na mesma noite" % n)
		ok(olhando <= 12 * 3, "noite %d: quase nada nasce na câmera aberta, só evento marcado (%d em 12 noites)" % [n, olhando])
		ok(teto <= int(D.da_noite(n).max_ativas) + 3, "noite %d: no máximo %d ativas, com os eventos por cima (%d)" % [n, int(D.da_noite(n).max_ativas), teto])
		ok(vivas >= [0, 1, 12, 28][n], "noite %d: ao vivo, %.1f por noite" % [n, vivas / 12.0])      # na Noite 3 a média é 3,4 (medida em 48 noites); com 12, oscila


## A casa nunca fica quieta tempo demais, nem faz tudo de uma vez.
func _nem_vazio_nem_junto() -> void:
	for n in [1, 2, 3]:
		var pior := 0.0
		var cheio := 0
		for sem in 12:
			var s := NightSim.new().inicia(D, n, 4000 + sem)
			var cams: Array = s.cameras.filter(func(c): return c != "guarita")
			var horas := [0.0]
			var i_t := 0
			while s.acabou == "" and s.t_escolha == INF:
				s.cerco.tempo = 0.0
				if i_t % 45 == 0:
					s.olhar(cams[(i_t / 45) % cams.size()])
				i_t += 1
				s.tick()
				if s.mexeu > horas[-1]:
					horas.append(s.mexeu)
				for a in s.ativas.duplicate():                              # quem joga bem: nada fica mais de meio minuto
					if a.conta and s.t - a.nasceu > 30.0:
						s.tira(a.n)
			horas.append(s.t)
			for i in range(1, horas.size()):
				pior = maxf(pior, horas[i] - horas[i - 1])
				cheio = maxi(cheio, horas.filter(func(h): return h >= horas[i] and h < horas[i] + 20.0).size())
		ok(pior <= 80.0, "noite %d: no máximo %.0f s sem nada acontecer" % [n, pior])
		ok(cheio <= 5, "noite %d: no máximo %d coisas em 20 s" % [n, cheio])


## Nada no jogo mostra como o cômodo era: no começo da noite, o que você ainda não viu não muda sozinho. Evento marcado vem na hora dele.
func _comeco_justo() -> void:
	var marcados: Array = D.eventos.map(func(e): return e.get("anomalia", ""))
	for n in [1, 2, 3]:
		var sem_ver := 0
		var primeira := INF
		var quantas := 0
		for sem in 60:
			var s := NightSim.new().inicia(D, n, 500 + sem)
			var cams: Array = s.cameras.filter(func(c): return c != "guarita")
			var viu := {}
			var i := 0
			while s.t < float(s.cfg.decora):
				if i % 40 == 0:                                            # uma volta pela casa, 4 s em cada câmera
					s.olhar(cams[(i / 40) % cams.size()])
				if s.t - s.t_cam >= 2.0:
					viu[s.camera] = true
				s.tick()
				i += 1
				for x in s.tira_eventos():
					if x.e == "nasceu" and not x.falsa and not x.id in marcados and D.por_id[x.id].tipo != "invasor":
						quantas += 1
						primeira = minf(primeira, s.t)
						sem_ver += int(not viu.has(x.comodo))
		ok(sem_ver == 0 and quantas >= 50, "noite %d: no começo, só muda cômodo que você já viu (%d mudanças em 60 noites)" % [n, quantas])
		ok(primeira >= 24.0, "noite %d: dá tempo de olhar a casa antes da primeira mudança (%.0f s)" % [n, primeira])
		var parado := NightSim.new().inicia(D, n, 900)                     # quem não olha nada não segura a noite
		parado.roteiro.pend = []
		var ev := corre(parado, float(parado.cfg.decora) + 90.0).filter(func(x): return x.e == "nasceu")
		ok(ev.size() >= 1, "noite %d: ficar parado numa câmera só não impede a casa de mudar" % n)
	ok(["1", "2", "3"].map(func(k): return D.noites[k].ferramentas) == [["registrar"], ["registrar", "fant", "ir", "mic"], ["registrar", "fant", "ir", "mic", "term"]], "ferramentas de cada noite, sem nada que mostre o cômodo de antes")


## 05:59 (§5.12): só nesse minuto, com a CAM 0 aberta, a Central aceita Presença na guarita; e aceita mesmo ocupada ou com a fila cheia.
func _ultimo_minuto() -> void:
	var s := limpo(3)
	s.olhar("guarita")
	ok(s.impede("presenca", "guarita") == "guarita", "antes das 05:59 a guarita não pode ser reportada")
	for c in ["sala", "cozinha", "vo", "corredor", "frente"]:
		s.reportar("movimento", c)
	ok(s.impede("luz", "sala") == "fila", "a fila de chamados está cheia")
	s.comeca_escolha()
	ok(s.impede("movimento", "guarita") == "guarita", "05:59: só Presença vale para a guarita")
	s.olhar("sala")
	ok(s.impede("presenca", "guarita") == "guarita", "05:59: é preciso estar na CAM 0")
	s.olhar("guarita")
	s.bloqueio = 9.0
	ok(s.reportar("presenca", "guarita") == "" and s.acabou == "lavado", "05:59, CAM 0, Presença na guarita: Lavado, mesmo com a Central ocupada")


## As chaves de data/ que se pode mudar sem mexer no código: cada uma liga e desliga o que promete.
func _chaves() -> void:
	for liga in [true, false]:
		for n in [1, 2, 3]:
			var s := NightSim.new().inicia(D, n, 5, {})
			var marcadas: Array = s.roteiro.pend.filter(func(p): return p.ev.acao == "visita").map(func(p): return p.ev.visita)
			s.cfg = s.cfg.duplicate(true)
			s.cfg.visitantes = liga
			s.cfg.ela_anda = liga and n == 3
			s.director.prox = INF
			s.director.vivos = []
			var visitas := []
			var saiu := false
			while s.t < s.hora_s("05:50") and s.acabou == "":
				s.cerco.tempo = 0.0
				if s.guarita.queda:
					for i in s.guarita.ordem.duplicate():
						s.guarita.disjuntor(s, i)
				s.tick()
				for x in s.tira_eventos():
					if x.e == "interfone":
						visitas.append(x.visita)
				saiu = saiu or s.ela.solta
			var quer: Array = marcadas.filter(func(v): return liga or v == "cracha_azul")
			ok(visitas == quer, "visitantes %s, noite %d: %s" % ["ligados" if liga else "desligados", n, visitas])
			if n == 3:
				ok(saiu == liga, "ela anda: %s" % ("sai do quarto" if liga else "só vira a cadeira para a câmera"))
	for k in ["cor_guarita", "vozes", "anuncios", "marca_na_abertura"]:
		ok(DB.dados.jogo.has(k), "game.json tem a chave " + k)


## Fala longa: em partes curtas, sem perder nem repetir palavra, e o tempo todo somado continua o mesmo.
func _legendas() -> void:
	var antes := TranslationServer.get_locale()
	var longas := 0
	var certas := true
	for l in ["pt_BR", "en"]:
		TranslationServer.set_locale(l)
		for id in Sfx.indice:
			if not String(id).begins_with("v_"):
				continue
			var tx := tr("FALA_" + String(id).trim_prefix("v_").to_upper())
			var q := Legenda.divide(tx, 10.0)
			var junto := " ".join(q.map(func(x): return x[0]))
			var tempo: float = q.reduce(func(a, x): return a + x[1], 0.0)
			longas += int(q.size() > 1)
			if junto != tx or not perto(tempo, 10.0, 0.01) or q.any(func(x): return x[0].length() > 125 or x[0].length() < 8 and q.size() > 1):
				certas = false
				print("   ", l, " ", id, ": ", q)
	TranslationServer.set_locale(antes)
	ok(certas and longas >= 6, "legendas longas divididas nas pausas (%d falas)" % longas)
	var tam: int = Settings.pega("tam_legenda")
	var pior := 0.0
	for i in 3:                                                    # a altura tem de estar certa no próprio quadro em que a frase entra
		Settings.poe("tam_legenda", i)
		var leg := Legenda.new()
		add_child(leg)
		for tx in ["Oi.", "Tudo naquele quarto tem que continuar como está, até o último dia, entendeu bem?", "Sim.", "A cadeira continua no lugar dela. O tapete continua no lugar dele. Menos ela, claro."]:
			leg._mostra(tx, 4.0, "ADEMAR")
			var logo: float = leg._p.size.y
			await get_tree().process_frame
			await get_tree().process_frame
			pior = maxf(pior, absf(logo - leg._p.size.y))
		leg.queue_free()
	Settings.poe("tam_legenda", tam)
	ok(pior < 1.0, "a caixa da legenda não pisca grande quando a frase troca (sobra %.0f px)" % pior)
