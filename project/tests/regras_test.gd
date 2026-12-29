extends Node
## As regras finas da noite, uma por uma. Sem janela. O alfinete e o olhar que mata estão em mira_test.gd.
## so=bandidos,ela roda só esses grupos (os nomes estão em _ready).

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func perto(a: float, b: float, tol := 0.15) -> bool:
	return absf(a - b) <= tol


func limpo(n: int, sem := 1) -> NightSim:            # sem sorteio nem eventos: mede uma regra só
	var s := NightSim.new().inicia(D, n, sem, {"regras": false})
	s.director.prox = INF
	s.vultos.prox = INF
	s.avo.em = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.olhar("guarita")                                             # ninguém é encarado sem querer
	return s


## Aponta esta coisa onde ela está agora.
func aponta(s: NightSim, a: Dictionary) -> String:
	return s.reportar(a.comodo, Robo.onde(s, a))


func achada(s: NightSim, id: String) -> Dictionary:
	for a in s.ativas:
		if a.id == id:
			return a
	return {}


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


## Dá a volta pelas câmeras, uma a cada tantos passos, e religa a luz quando ela cai. Ninguém é encarado: ninguém percebe.
func passeia(s: NightSim, i: int, cada: int) -> void:
	if s.guarita.queda:
		for k in s.guarita.ordem.duplicate():
			s.guarita.disjuntor(s, k)
	if i % cada == 0:
		var cams := s.cameras.filter(func(c): return c != "guarita")
		s.olhar(cams[(i / cada) % cams.size()])


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	var so := []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_chamados, _noite_leve, _ritmo, _radio_telefone, _alucinacoes, _bandidos, _queda, _ela, _interfone, _cadeira_e_alcapao, _conta, _provas, _diretor, _nem_vazio_nem_junto, _comeco_justo, _ultimo_minuto,
			_chaves, _revisao, _porta_da_guarita, _mistura, _a_vista, _espera_a_equipe, _alivio, _historia, _pedacos_a_toa, _recorte_em_toda_noite, _grupo_inteiro, _legendas, _duas_faixas]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			var ini := Time.get_ticks_msec()
			await f.call()
			print("medida: grupo %s %.1f s" % [f.get_method().trim_prefix("_"), (Time.get_ticks_msec() - ini) / 1000.0])
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## A primeira noite é leve até as três: antes disso, nada que não tenha explicação.
func _noite_leve() -> void:
	const EXPLICA := ["E1", "E2", "roubo_1", "h_agentes", "h_benzia", "h_quatro", "som_mato", "som_madeira", "som_sino", "som_correm", "som_caes", "som_rua", "som_onibus", "som_portao", "lampada", "radio_desliga", "chuvisco", "camera_1"]
	var antes := {}
	var depois := {}
	var cedo := {}
	var na_frente := []                                            # em que hora a primeira coisa muda na sua frente
	for sem in 24:
		var s := NightSim.new().inicia(D, 1, 3000 + sem)
		s.cerco.limite = 1.0e9
		na_frente.append(s.director.vivos[0])
		var tres := s.hora_s("03:00")
		var i := 0
		while s.acabou == "" and s.t < s.hora_s("05:50"):
			passeia(s, i, 50)
			i += 1
			s.tick()
			if absf(s.t - tres + 0.1) < 0.06:
				for id in s.roteiro.feitos:
					cedo[id] = true
			for x in s.tira_eventos():
				if x.e == "nasceu" and not x.falsa:
					var onde := antes if x.t < tres else depois
					onde[x.id] = D.por_id[x.id]
			if s.contam() > 2:
				s.tira(s.ativas[0].n)
	antes.erase(NightSim.FORA)                                     # câmera velha que perde o sinal: isso tem explicação
	ok(antes.values().all(func(d): return int(d.forca) == 1), "Noite 1, antes das 3: %d coisas diferentes, e tudo ali tem explicação %s" % [antes.size(), antes.values().filter(func(d): return int(d.forca) > 1).map(func(d): return d.id)])
	ok(na_frente.min() >= 300.0, "na primeira hora, nada muda na sua frente (a primeira vez, %.0f min depois do começo)" % (na_frente.min() / 60.0))
	ok(cedo.size() >= 10 and cedo.keys().all(func(id): return EXPLICA.has(id)), "nenhuma fala, som, visita ou acontecimento entrega a casa antes das 3 %s" % [cedo.keys().filter(func(id): return not EXPLICA.has(id))])
	var seco := func(id: String, sim: bool) -> String: return EventosJogo.linha_do_laudo({"linha": "LAUDO_" + id}, sim)
	ok(antes.keys().all(func(id): return seco.call(id, true).length() > 8 and not seco.call(id, true).contains(". ") and not seco.call(id, true).begins_with("LAUDO_")), "antes das 3 o laudo diz só o que foi feito: %s" % seco.call("sala_tv", true))
	ok(seco.call("sala_tv", false).contains(". ") and seco.call("NADA_5", true) == seco.call("NADA_1", false) and seco.call("LUGAR_ERRADO", true) == seco.call("LUGAR_ERRADO", false), "o resto fica para o laudo da manhã, e os avisos que ensinam saem inteiros")
	for k in ["LUGAR_ERRADO", "VISITA_FALSA", "E_GENTE", "NAO_SAI", "PORTA_JA", "PORTA_NOS", "ELA_JA", "ela_relance", "ela_anda", NightSim.FORA]:
		if seco.call(k, false).begins_with("LAUDO_"):
			ok(false, "o laudo %s não tem texto" % k)
	var medo := depois.values().filter(func(d): return int(d.forca) == 3).size()
	var ha := D.anomalias.filter(func(d): return int(d.forca) == 3 and d.noites.has(1.0)).size()
	ok(antes.size() >= 25 and medo >= 0.7 * ha, "e depois das 3 a casa se mostra: %d das %d aparições medonhas em 24 noites" % [medo, ha])


## A fila, o repetido e os erros que trancam a linha estão em nucleo_test.gd.
func _chamados() -> void:
	var s := limpo(1)
	ok(s.reportar("guarita", Vector2(0.8, 0.3)) == "", "a própria guarita também se aponta: a CAM 0 mostra a porta")
	ok(ate(s, "laudo").linha.begins_with("LAUDO_NADA_") and s.erros == 1 and s.acabou == "", "sem nada ali, é chamado à toa como outro qualquer")
	s = limpo(1)
	var a := s.nasce(D.por_id["coz_geladeira"], "cozinha")
	corre(s, 7.0)
	aponta(s, a)
	ate(s, "lavadores_chegam")
	ok(s.cerco.passo == 1, "chamar não basta: ela só recua quando a equipe termina")
	ate(s, "laudo")
	corre(s, 5.0)
	ok(s.cerco.passo == 0, "terminaram, e ela se afasta")


func _ritmo() -> void:
	for n in [1, 2, 3]:
		var s := limpo(n)
		s.reportar("vo")
		s.tick()
		ok(perto(s.lavadores.dur, 11.0 * float(s.cfg.ritmo_lavadores), 0.05), "noite %d: %.1f s da van até a Vó" % [n, s.lavadores.dur])
	var s := limpo(1)
	s.reportar("vo")
	ate(s, "lavadores_chegam")
	var t: float = s.lavadores.dur
	ok(t >= float(s.cfg.trabalho[0]) and t <= float(s.cfg.trabalho[1]) and not s.sinal("vo"), "limpeza com SINAL PERDIDO (%.1f s)" % t)
	s.reportar("corredor")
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


func roubo(id: String) -> Dictionary:
	return D.eventos.filter(func(e): return e.id == id)[0]


## Quanto falta para a etapa do roubo acabar (cada partida sorteia a sua duração).
func falta(s: NightSim) -> float:
	return float(s.roteiro.band.plano.dura) - (s.t - s.roteiro.band.desde)


## Um roubo de verdade, da lista de acontecimentos, etapa por etapa.
func _bandidos() -> void:
	var s := limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	ok(falta(s) > 20.0, "a primeira etapa dá tempo de vê-los (%.0f s)" % falta(s))
	corre(s, falta(s) - 1.0)
	ok(s.roteiro.band.fase == "muro" and s.na_sala("frente").size() == 1 and Ladroes.figuras(s, "frente").size() > 0, "ainda na Frente, andando")
	corre(s, 1.5)
	ok(s.roteiro.band.fase == "dentro" and s.na_sala("sala").size() == 1 and s.na_sala("frente").is_empty() and Portas.nesta(s, "frente").any(func(x): return float(x.abre) == 1.0), "já na Sala, e a porta ficou aberta")
	corre(s, falta(s) - 0.5)
	ok(Ladroes.figuras(s, "sala").size() == 2 and not Ladroes.bagunca(s, "sala").is_empty(), "os dois estão à vista, e já reviraram a Sala")
	corre(s, 1.0)
	ok(s.roteiro.band.has("medo") and s.roteiro.band.fase == "dentro" and Ladroes.figuras(s, "sala").size() == 2, "percebem que não estão sozinhos")
	corre(s, Ladroes.MEDO)
	ok(s.roteiro.band.fase == "casa" and s.na_sala("sala").is_empty() and Ladroes.figuras(s, "sala").is_empty() and s.cerco.alvo(s) == 1, "a casa pega os dois, e ela chega um passo mais perto")
	var ev := corre(s, 12.0)
	var morto := achada(s, "cor_ladrao_teto")
	ok(tem(ev, "nasceu") and not morto.is_empty() and morto.tipo == "corpo" and morto.conta, "e o corpo dele aparece no teto do Corredor, para ser reportado")
	corre(s, 60.0)
	ok(s.roteiro.band.is_empty() and s.na_sala("corredor").size() == 1 and s.acabou == "", "o roubo acaba; o corpo fica até alguém reportar")
	aponta(s, morto)
	var l := ate(s, "laudo", 90.0)
	ok(l.certo and l.ids == ["cor_ladrao_teto"] and s.na_sala("corredor").is_empty() and s.erros == 0 and s.policia_em == INF, "o corpo é com a equipe, e não com a polícia")
	s = limpo(2)                                                      # outra cena no mesmo sofá espera os ladrões saírem dali
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, falta(s) + 3.0)
	var ladrao: int = s.roteiro.band.n
	var mulher: Dictionary = {"id": "teste", "acao": "anomalia", "anomalia": "sala_mulher_sofa", "sempre": true}
	s.olhar("frente")
	ok(s.roteiro._pode(s, mulher, 99.0) == "espera", "com ladrão na Sala, a cena da Sala espera")
	corre(s, falta(s) + Ladroes.MEDO + 0.5)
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
	aponta(s, achada(s, "frente_bandidos"))
	ev = corre(s, 29.0)
	ok(not s.roteiro.band.is_empty() and s.roteiro.band.has("foge") and s.ativas.any(func(a): return a.n == s.roteiro.band.n), "a sirene já se ouve, e eles correm para sair")
	ev = corre(s, 2.0)
	ok(tem(ev, "policia") and s.roteiro.band.is_empty() and s.resolvidas == 1, "polícia em 30 s: eles fogem")
	corre(s, 90.0)
	ok(s.na_sala("corredor").is_empty() and s.director.reservados.keys().all(func(q): return int(s.director.reservados[q]) == int(guardados.get(q, 0))), "quem fugiu não morre lá dentro, e os lugares guardados voltam a ser de todos")
	for q in ["roubo_bau", "roubo_poco", "roubo_facas"]:              # a polícia resolve em qualquer cômodo por onde eles passam
		var e := roubo(q)
		for i in e.etapas.size():
			s = limpo(int(e.noites[-1]))
			s.roteiro._chegam(s, e)
			for k in 4000:
				if s.roteiro.band.i == i:
					break
				s.tick()
			s.tira_eventos()
			var a := achada(s, e.etapas[i][0])
			for k in 600:                                              # a etapa começa antes de ele aparecer na imagem
				if Ladroes.alvo(s, a.comodo).x >= 0.0:
					break
				s.tick()
			aponta(s, a)
			ev = corre(s, 31.0)
			ok(s.resolvidas == 1 and s.erros == 0 and s.roteiro.band.is_empty() and s.total == 1 and e.etapas.slice(i).any(func(x): return s.laudos[-1].linha.begins_with("LAUDO_" + x[0])), "%s, parada %d (%s): a polícia leva, e conta uma vez só" % [q, i + 1, a.comodo])
	for q in [[1.0, "frente_bandidos"], [40.0, "frente_bandidos"], [44.5, "frente_bandidos"], [70.0, "sala_bandidos"], [84.5, "sala_bandidos"]]:      # eles mudam de cômodo enquanto a equipe vai
		s = limpo(2)
		s.roteiro._chegam(s, roubo("roubo_teto"))
		corre(s, q[0])
		var c: String = D.por_id[q[1]].comodo
		var fora := Robo.longe(D, c, [q[1]], 2)
		s.reportar(c, fora)
		l = ate(s, "laudo")
		ok(not l.certo and l.linha == "LAUDO_E_GENTE" and s.erros == 0 and s.policia_em == INF, "apontado ao lado deles aos %.1f s, no cômodo %s: a equipe diz que é gente, e não é erro" % [q[0], c])
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, 50.0)
	ok(s.total == 1, "da Frente para a Sala é a mesma visita: conta uma vez só")
	aponta(s, achada(s, "sala_bandidos"))
	var fichas := corre(s, 31.0).filter(func(x): return x.e == "policia")
	ok(fichas.size() == 1 and fichas[0].certo and fichas[0].get("ids", []) == ["frente_bandidos", "sala_bandidos"], "a polícia certa preenche a ficha das duas paradas no Arquivo")
	# olhando para eles, mudam de cômodo só depois de um tempo; e o corpo não brota na sua frente
	s = limpo(2)
	s.roteiro._chegam(s, roubo("roubo_facas"))
	corre(s, falta(s) - 4.0)
	s.olhar("frente")                                                # chegou agora: encarar desde o começo faria um deles vir até a lente
	corre(s, 3.8)
	ok(s.roteiro.band.fase == "muro" and Portas.nesta(s, "frente").any(func(x): return float(x.abre) > 0.9), "com você olhando, a porta se abre devagar")
	corre(s, 0.6)
	ok(s.roteiro.band.fase == "dentro" and Ladroes.figuras(s, "frente").is_empty(), "e eles entram do mesmo jeito")
	# a Noite 1: o ladrão entra depois das duas, a casa o pega às três, e deixa o corpo
	var r1 := roubo("roubo_1")
	s = limpo(1)
	s.t = s.hora_s(r1.quando[1])
	s.roteiro._chegam(s, r1)
	var pegou := ate(s, "bandidos", 60.0)
	while not pegou.is_empty() and pegou.fase != "casa":
		pegou = ate(s, "bandidos", 300.0)
	ok(pegou.t >= s.hora_s("03:00") and pegou.t < s.hora_s("03:03"), "Noite 1: a casa pega o ladrão às 3 em ponto (%.1f min depois)" % ((pegou.t - s.hora_s("03:00")) / float(s.cfg.segundos_por_hora) * 60.0))
	corre(s, 12.0)
	ok(not achada(s, "sala_ladrao_sofa").is_empty(), "e deixa o corpo no sofá")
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
	s.reportar("frente", Vector2(0.2, 0.7))
	l = ate(s, "laudo")
	ok(not l.certo and l.linha == "LAUDO_NAO_SAI" and s.erros == 0, "o quinto na van: eles também viram, e não conta erro")


## O que a revisão de 24-12 achou, para não voltar.
func _revisao() -> void:
	var cena := func(id: String) -> Dictionary: return {"id": "teste", "acao": "anomalia", "anomalia": id, "sempre": true}
	var s := limpo(2)
	s.roteiro._chegam(s, roubo("roubo_teto"))
	ok(s.roteiro.band.fase == "muro" and s.roteiro._pode(s, cena.call("sala_mulher_sofa"), 99.0) == "espera", "a cena da Sala espera também quem ainda vai entrar nela")
	ok(s.roteiro._pode(s, cena.call("cor_vulto"), 99.0) == "espera", "e a do Corredor espera o corpo que vai aparecer ali")
	ok(s.roteiro._pode(s, cena.call("vo_cadeira_balanca"), 99.0) == "vai", "onde eles não passam, a cena vem")
	s = limpo(2)
	ok(s.vendo("guarita") and s.roteiro._pode(s, {"acao": "outro_na_cadeira", "dura": 9}, 0.0) == "espera", "com a CAM 0 aberta, ninguém surge na sua cadeira")
	s.olhar("sala")
	ok(s.roteiro._pode(s, {"acao": "outro_na_cadeira", "dura": 9}, 0.0) == "vai", "com outra câmera aberta, sim")
	s.roteiro._chegam(s, roubo("roubo_teto"))
	corre(s, falta(s) - 0.5)
	ok(s.roteiro.band.fase == "muro" and Portas.nesta(s, "sala").any(func(x): return float(x.abre) > 0.9), "você olha para a Sala: a porta da frente se abre devagar")
	corre(s, 4.0)
	ok(s.roteiro.band.fase == "dentro" and not Ladroes.figuras(s, "sala").is_empty(), "e eles entram na sua frente")
	var junto := false
	for k in 14:                                                      # o corpo não nasce no cômodo que a equipe está limpando: seria limpo sem ninguém ver
		s = limpo(2)
		s.roteiro._chegam(s, roubo("roubo_teto"))
		corre(s, 50.0 + 3.0 * k)
		s.reportar("corredor")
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


## As cenas da história: cinco por cômodo, cada uma com o seu laudo. As dos sete primeiros cômodos só vêm marcadas pela agenda, na noite delas, e a casa não repete uma que você já viu enquanto tiver outra.
## As do Banheiro, do Jardim e do Sótão entram no sorteio com as outras aparições ("historia" na ficha).
func _historia() -> void:
	const Q := 40
	var cenas: Array = D.eventos.filter(func(e): return e.grupo == "historia")
	var tem_cena := {}
	for e in cenas:
		var c: String = D.por_id[e.anomalia].comodo
		tem_cena[c] = tem_cena.get(c, 0) + 1
	for a in D.anomalias.filter(func(x): return x.get("historia", false)):
		tem_cena[a.comodo] = tem_cena.get(a.comodo, 0) + 1
	for c in D.ordem:
		if c != "guarita" and D.arte.get(c, []).size() > 20:              # cômodo novo ainda sem as imagens prontas fica de fora
			ok(tem_cena.get(c, 0) >= 5, "%s: 5 cenas da história (%d)" % [c, tem_cena.get(c, 0)])
	ok(cenas.all(func(e): return tr("LAUDO_" + e.anomalia) != "LAUDO_" + e.anomalia), "todas têm laudo")
	for n in [1, 2, 3]:
		var da_noite: Array = cenas.filter(func(e): return e.noites.any(func(x): return int(x) == n))
		var ja := {}
		var quantas: Array = D.da_noite(n).sorteio.historia
		var certo := true
		var cedo := 0
		var repetiu := 0
		for sem in Q:
			if ja.size() >= da_noite.size():
				ja = {}
			var s := NightSim.new().inicia(D, n, 7000 + sem, {"pesos": ja})
			var l: Array = s.roteiro.pend.filter(func(q): return q.ev.grupo == "historia")
			certo = certo and l.size() >= int(quantas[0]) - 1 and l.size() <= int(quantas[1]) and l.all(func(q): return da_noite.has(q.ev))
			cedo += int(n == 1 and l.any(func(q): return q.t < s.hora_s("03:00")))
			if da_noite.size() - ja.size() >= int(quantas[1]):
				repetiu += int(l.any(func(q): return ja.has(q.ev.id)))
			for q in l:
				ja[q.ev.id] = 0.08
		ok(certo, "noite %d: de %s cenas, só as dela" % [n, quantas])
		ok(repetiu == 0, "noite %d: cena já vista só volta quando acabam as novas" % n)
		ok(cedo == 0, "noite %d: nenhuma antes das 3h da primeira noite" % n)


## Quem perde a mesma noite de novo e de novo ganha um pouco mais de tempo com ela no vidro. No Pesadelo, não.
func _alivio() -> void:
	var base: float = limpo(2).cerco.limite
	var com := func(q: int, op := {}) -> float: return NightSim.new().inicia(D, 2, 1, {"perdeu": q}.merged(op)).cerco.limite
	ok(com.call(0) == base and com.call(1) == base + 6.0 and com.call(3) == base + 18.0 and com.call(9) == base + 18.0, "cada derrota seguida dá 6 s a mais no vidro, até 18 (%.0f a %.0f s)" % [base, com.call(9)])
	ok(com.call(3, {"pesadelo": true}) == com.call(0, {"pesadelo": true}) and D.noites["2"].cerco.vidro_seg == base, "no Pesadelo não há alívio, e os números da noite não mudam para quem ganhou")


## Enquanto a imagem ainda está na tela, nada surge nem some nela.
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
	for k in 6000:
		if s.roteiro.band.salas[-1] == "vo":
			break
		s.tick()
	s.olha_alcapao()
	ok(s.na_sala("vo").any(func(a): return a.n == s.roteiro.band.n) and (s.quebrou.has(7) or NightSim.cruza(D.por_id["vo_ladrao"], D.por_id["vo_alcapao_aberto"])), "olhar o alçapão com o ladrão no quarto: ele continua lá")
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
	aponta(s, s.nasce(D.por_id["coz_geladeira"], "cozinha"))
	corre(s, 1.0)
	ok(s.lavadores.vem("cozinha") and not s.lavadores.vem("sala") and s.roteiro._pode(s, e, 0.0) == "espera" and s.roteiro._pode(s, e, 61.0) == "vai", "a equipe vai limpar a Cozinha: a cena espera, mas não a noite toda")
	for k in 6000:
		if not s.lavadores.vem("cozinha"):
			break
		s.tick()
	ok(s.na_sala("cozinha").is_empty() and s.resolvidas == 1 and s.roteiro._pode(s, e, 0.0) == "vai", "a equipe saiu: agora ela entra")
	s = limpo(2)
	s.olhar("sala")
	var v := {"acao": "visita", "visita": "padeiro"}
	s.nasce(NA_PORTA, "guarita")
	ok(s.roteiro._pode(s, v, 44.0) == "espera" and s.roteiro._pode(s, v, 46.0) == "vai", "ninguém reportou quem está na porta da guarita: a visita não espera mais que 45 s")
	s.reportar("guarita")
	ok(s.lavadores.vem("guarita", true) and s.roteiro._pode(s, v, 46.0) == "espera" and s.roteiro._pode(s, v, 91.0) == "vai", "com o chamado já feito, ela dá tempo de limpar")
	s = limpo(3)
	s.ela.comeca(s)
	ok(s.ela.visivel_em(s) == "vo", "Ela está no quarto")
	var m := s.nasce(D.por_id["vo_1979"], "vo")
	ok(s.ela.visivel_em(s) == "", "o quarto de 1979 já tem a Vó na cadeira: Ela não aparece por cima")
	s.tira(m.n)
	ok(s.ela.visivel_em(s) == "vo", "1979 passou: ela está lá")
	s.nasce(D.por_id["sala_velorio"], "sala")
	ok(not s.ela._cabe(s, "sala") and s.ela._cabe(s, "davi"), "e ela não entra na Sala durante o velório")


## Quem toca o interfone aparece na CAM 0, na porta da guarita: nada mais pode estar ali ao mesmo tempo.
const NA_PORTA := {"id": "teste_porta", "comodo": "guarita", "tipo": "presenca", "grav": "O", "noites": [1.0, 2.0, 3.0], "lugar": [NightSim.VISITA], "vivo": false, "forca": 1}

func _porta_da_guarita() -> void:
	D.anomalias.append(NA_PORTA)                                    # os dados ainda não têm nenhuma: esta vale só aqui
	D.por_id[NA_PORTA.id] = NA_PORTA
	var s := limpo(2)
	s.olhar("sala")
	var pode_nascer := func(q: NightSim) -> bool: return q.director.candidatas(q).any(func(k): return k.def.id == NA_PORTA.id)
	var e := {"acao": "visita", "visita": "padeiro"}
	ok(s.roteiro._pode(s, e, 0.0) == "vai" and pode_nascer.call(s), "porta livre: o padeiro toca")
	s.nasce(NA_PORTA, "guarita")
	ok(s.na_porta().size() == 1 and s.roteiro._pode(s, e, 0.0) == "espera" and s.roteiro._pode(s, e, 46.0) == "vai", "com alguma coisa ali, ele espera, mas não a noite toda")
	var antes := s.total
	s.roteiro._faz(s, e)
	ok(s.na_porta().is_empty() and s.total == antes - 1 and not s.guarita.visita.is_empty(), "quando ele toca, o lugar é dele")
	s.director.usadas.clear()
	ok(s.ocupado("guarita", NightSim.VISITA) and not pode_nascer.call(s), "e nada nasce ali enquanto ele espera")
	s.guarita.decide(s, "nao")
	ok(not s.ocupado("guarita", NightSim.VISITA) and pode_nascer.call(s), "foi embora: a porta volta a ser da casa")
	D.anomalias.pop_back()
	D.por_id.erase(NA_PORTA.id)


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
	s.encara._tab[3] = INF                                           # aqui só interessa por onde ela anda; o que acontece com quem a encara está em mira_test.gd
	s.nasce(D.por_id["coz_geladeira"], "cozinha")
	s.olhar("vo")
	s.ela.comeca(s)
	s.ela.sai = s.t
	corre(s, 5.0)
	ok(s.cerco.alvo(s) == 0, "no próprio quarto ela não conta")
	corre(s, 15.0)
	ok(s.ela.comodo == "vo", "com você olhando, ela não sai do lugar")
	s.reportar("vo", Robo.onde_ela(s))
	ok(ate(s, "laudo").linha == "LAUDO_ELA_JA" and s.erros == 0 and s.resolvidas == 0, "reportar ali não conta nem como erro nem como acerto")
	s.olhar("frente")
	corre(s, 1.0)
	ok(s.ela.comodo == "corredor", "você tira os olhos e ela anda")
	var sai := s.ela.sai - s.t
	ok(sai > float(s.cfg.ela_comodo[0]) - 2.0 and sai <= float(s.cfg.ela_comodo[1]), "fica de %d a %d s em cada cômodo (%.0f)" % [s.cfg.ela_comodo[0], s.cfg.ela_comodo[1], sai])
	corre(s, 26.0)                                                  # passou o efeito de tê-la encarado no quarto
	ok(s.cerco.alvo(s) == 1, "fora do quarto, conta como uma coisa errada na casa")
	s.olhar("corredor")
	corre(s, float(s.cfg.encara.fases[0]) - 1.0)
	var g: int = s.cerco.alvo(s)
	corre(s, 3.0)
	ok(g == 1 and s.cerco.alvo(s) == 2 and s.ela.comodo == "corredor", "olhar segura, e custa: quando ela percebe, chega um passo mais perto do seu vidro")
	s.reportar("corredor", Robo.onde_ela(s))
	ok(ate(s, "laudo").certo and s.ela.comodo == "vo", "apontar para ela a leva de volta para o quarto")
	sai = s.ela.sai - s.t
	ok(sai > float(s.cfg.ela_quarto[0]) - 1.0 and sai <= float(s.cfg.ela_quarto[1]) + 0.1, "e ela sai de novo em %d a %d s (%.0f)" % [s.cfg.ela_quarto[0], s.cfg.ela_quarto[1], sai])
	s = limpo(3)
	s.ela.comeca(s)
	s.olhar("cozinha")
	s.ela.comodo = "corredor"
	s.ela.sai = s.t + 4.0
	s.reportar("corredor", Robo.onde_ela(s))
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
	ok(perto(f.t, 35.0, 0.3), "olhar a CAM 0 dá 15 s para ver e voltar, uma vez só (%.1f)" % f.t)
	s = limpo(2)
	s.guarita.chama_interfone(s, "cracha_azul")
	s.guarita.abre_interfone(s)
	s.guarita.decide(s, "abrir")
	ok(s.cerco.alvo(s) == 2 and s.na_sala("sala").any(func(a): return a.tipo == "presenca") and s.quebrou.has(3), "abrir para o crachá azul: ele entra na Sala, e ela chega dois passos mais perto")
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
	for v in D.visitantes:                                           # a regra 3 vale para todos: quem não é gente cobra de quem abre; gente, nunca
		if v == "comum":
			continue
		s = limpo(2)
		s.guarita.chama_interfone(s, v)
		s.guarita.decide(s, "abrir")
		var cobra: bool = s.quebrou.has(3)
		ok(cobra != bool(D.visitantes[v].gente) and (cobra or s.cerco.alvo(s) == 0), "abrir para %s: %s" % [v, "regra 3 quebrada" if cobra else "nada de mais"])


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
	s.reportar("sala")
	ate(s, "laudo")
	ok(s.lavadores.quantos == 3 and s.na_sala("sala").any(func(a): return a.id == "lav_quarto"), "saem três, e o quarto ficou")
	corre(s, 200.0)
	ok(s.na_sala("sala").any(func(a): return a.id == "lav_quarto"), "e fica até alguém reportar")
	aponta(s, achada(s, "lav_quarto"))
	var l := ate(s, "laudo")
	ok(l.certo and s.lavadores.quantos == 4, "apontar para ele: \"um dos nossos\", e são quatro de novo")
	s = limpo(3)
	s.roteiro._faz(s, {"acao": "saem_cinco", "dura_ate": 40})
	s.reportar("sala")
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
					var a := s.nasce(D.por_id[e.anomalia], e.comodo)
					ok(s.evidencia_aqui(e.id) and s.registra(e.id) and not s.registra(e.id), "%s vale com ela no cômodo, uma vez só" % e.id)
					aponta(s, a)
					ate(s, "laudo")
					ok(not s.evidencia_aqui(e.id), "%s some depois da limpeza" % e.id)


## O sorteio do diretor: nada se repete, quase nada surge na câmera aberta sem ser de propósito, e a casa enche até o limite de cada hora, não mais.
func _diretor() -> void:
	const Q := 8
	for n in [1, 2, 3]:
		var olhando := 0
		var dupla := false
		var vivas := 0
		var limpas := 0                                               # noites com alguém arrumando de vez em quando; nas outras, ninguém arruma nada
		var sobra := -99                                             # quantas passaram do limite da hora, no pior momento
		var chegou := 0                                              # em quantas a casa bateu no limite da última hora
		var juntas := [0, 0]                                         # o mais que houve num cômodo só: antes das três, depois
		for sem in Q:
			var arruma := sem % 2 == 0
			limpas += int(arruma)
			var s := NightSim.new().inicia(D, n, 100 + sem)
			var vistas := {}
			var i := 0
			var bateu := false
			while s.acabou == "" and s.t < s.hora_s("05:50"):
				passeia(s, i, 70)
				i += 1
				s.cerco.tempo = 0.0                                   # aqui só interessa o sorteio
				s.tick()
				for x in s.tira_eventos():
					if x.e == "nasceu" and not x.falsa and D.por_id[x.id].get("especial", false) == false and x.tipo != "invasor":      # dois roubos na mesma noite entram pelo mesmo muro
						dupla = dupla or vistas.has(x.id)
						vistas[x.id] = true
						var a: Array = s.ativas.filter(func(q): return q.n == x.n)
						if not a.is_empty() and a[0].ao_vivo:
							vivas += int(arruma)
						elif s.vendo(x.comodo):
							olhando += 1
				if arruma and s.contam() > 3:
					for a in s.ativas.duplicate():
						if a.conta and s.rnd.randf() < 0.004:
							s.tira(a.n)
				elif not arruma:
					sobra = maxi(sobra, s.contam() - s.max_ativas())
					bateu = bateu or (s.t > s.hora_s("05:00") and s.contam() >= s.max_ativas())
					if i % 10 == 0:
						var k := int(s.t >= s.hora_s("03:00"))
						juntas[k] = maxi(juntas[k], s.cameras.map(func(c): return s.na_sala(c).filter(func(a): return a.id != NightSim.FORA).size()).max())
			chegou += int(bateu)
		print("medida: noite %d: ao vivo %.1f por noite, %d na câmera aberta em %d noites, %d além do limite, limite batido em %d de %d, num cômodo só %s" % [n, float(vivas) / limpas, olhando, Q, sobra, chegou, Q - limpas, juntas])
		ok(not dupla, "noite %d: nenhuma anomalia repete na mesma noite" % n)
		ok(olhando <= Q * 3, "noite %d: quase nada nasce na câmera aberta, só evento marcado (%d em %d noites)" % [n, olhando, Q])
		ok(sobra <= 8 and chegou >= 3, "noite %d: sem ninguém arrumando, a casa enche até o limite da hora (%d no fim), com os eventos por cima (%d)" % [n, D.da_noite(n).max_ativas[-1][1], sobra])
		ok(juntas[1] >= 3 and juntas[1] <= 5 and juntas[0] <= 4, "noite %d: até três sorteadas no mesmo cômodo no fim da noite, com os eventos por cima %s" % [n, juntas])
		ok(vivas >= [0, 1.5, 4, 6][n] * limpas, "noite %d: ao vivo, %.1f por noite" % [n, float(vivas) / limpas])


## A casa nunca fica quieta tempo demais, nem faz tudo de uma vez; a não ser nas ondas da madrugada, que são para isso.
func _nem_vazio_nem_junto() -> void:
	const Q := 8
	for n in [1, 2, 3]:
		var pior := 0.0
		var cheio := 0
		var onda := 0
		var em_onda := [0.0, 0]                                       # segundos e coisas dentro delas
		var fora := [0.0, 0]                                         # e na mesma parte da noite, fora delas
		for sem in Q:
			var s := NightSim.new().inicia(D, n, 4000 + sem)
			var horas := [0.0]
			var i_t := 0
			while s.acabou == "" and s.t_escolha == INF:
				s.cerco.tempo = 0.0
				passeia(s, i_t, 45)
				i_t += 1
				s.tick()
				var agora: Array = em_onda if s.director.em_onda(s) else fora
				if s.t >= s.hora_s("03:10"):
					agora[0] += NightSim.DT
				if s.mexeu > horas[-1]:
					horas.append(s.mexeu)
					if s.t >= s.hora_s("03:10"):
						agora[1] += 1
				for a in s.ativas.duplicate():                              # quem joga bem: nada fica mais de meio minuto
					if a.conta and s.t - a.nasceu > 30.0:
						s.tira(a.n)
			horas.append(s.t)
			for i in range(1, horas.size()):
				pior = maxf(pior, horas[i] - horas[i - 1])
				var q := horas.filter(func(h): return h >= horas[i] and h < horas[i] + 20.0).size()
				if s.director.ondas.any(func(o): return horas[i] >= o[0] - 20.0 and horas[i] < o[1]):
					onda = maxi(onda, q)
				else:
					cheio = maxi(cheio, q)
		var por_min := [em_onda, fora].map(func(x): return 60.0 * x[1] / maxf(1.0, x[0]))
		print("medida: noite %d: o maior vazio %.0f s, até %d coisas em 20 s (%d numa onda), por minuto %.1f nas ondas e %.1f fora delas" % [n, pior, cheio, onda, por_min[0], por_min[1]])
		ok(pior <= 80.0, "noite %d: no máximo %.0f s sem nada acontecer" % [n, pior])
		ok(cheio <= 5, "noite %d: no máximo %d coisas em 20 s" % [n, cheio])
		ok(por_min[0] > por_min[1] * 1.3 and onda <= 7, "noite %d: e nas ondas vem tudo mais depressa (%.1f por minuto, contra %.1f)" % [n, por_min[0], por_min[1]])


## Nada no jogo mostra como o cômodo era: no começo da noite, o que você ainda não viu não muda sozinho. Evento marcado vem na hora dele.
func _comeco_justo() -> void:
	var marcados: Array = D.eventos.map(func(e): return e.get("anomalia", ""))
	for n in [1, 2, 3]:
		var sem_ver := 0
		var primeira := INF
		var quantas := 0
		for sem in 40:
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
		ok(sem_ver == 0 and quantas >= 34, "noite %d: no começo, só muda cômodo que você já viu (%d mudanças em 40 noites)" % [n, quantas])
		ok(primeira >= 24.0, "noite %d: dá tempo de olhar a casa antes da primeira mudança (%.0f s)" % [n, primeira])
		var parado := NightSim.new().inicia(D, n, 900)                     # quem não olha nada não segura a noite
		parado.roteiro.pend = []
		var ev := corre(parado, float(parado.cfg.decora) + 90.0).filter(func(x): return x.e == "nasceu")
		ok(ev.size() >= 1, "noite %d: ficar parado numa câmera só não impede a casa de mudar" % n)
	ok(["1", "2", "3"].map(func(k): return D.noites[k].ferramentas) == [["registrar"], ["registrar", "fant", "mic", "caixa"], ["registrar", "fant", "mic", "caixa", "term"]], "ferramentas de cada noite, sem nada que mostre o cômodo de antes")


## 05:59 (§5.12): só nesse minuto, apontar para si mesmo na CAM 0 acaba a noite; e a Central aceita mesmo ocupada ou com a fila cheia.
func _ultimo_minuto() -> void:
	var s := limpo(3)
	ok(s.reportar("guarita") == "" and s.acabou == "" and s.lavadores.fila.size() == 1, "antes das 05:59, apontar a guarita é um chamado como os outros")
	for c in ["sala", "cozinha", "vo", "corredor", "frente"]:
		s.reportar(c)
	ok(s.impede("sala", Vector2(0.9, 0.9)) == "fila", "a fila de chamados está cheia")
	s.comeca_escolha()
	ok(s.impede("porao") == "fila" and s.acabou == "", "05:59: nos outros cômodos, nada muda")
	s.bloqueio = 9.0
	ok(s.reportar("guarita", Vector2(0.1, 0.1)) == "" and s.acabou == "lavado", "05:59, você se aponta: Lavado, mesmo com a Central ocupada e a fila cheia")


## As chaves de data/ que se pode mudar sem mexer no código: cada uma liga e desliga o que promete.
func _chaves() -> void:
	for liga in [true, false]:
		for n in [1, 2, 3]:
			var s := NightSim.new().inicia(D, n, 5, {"regras": false})
			var marcadas: Array = s.roteiro.pend.filter(func(p): return p.ev.acao == "visita").map(func(p): return p.ev.visita)
			s.cfg = s.cfg.duplicate(true)
			s.cfg.visitantes = liga
			s.cfg.ela_anda = liga and n == 3
			s.director.prox = INF
			s.director.vivos = []
			s.director.ondas = []
			s.virar("mesa")                                          # uma noite inteira na mesma câmera acabaria com alguém encarado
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
			var vieram: Array = quer.filter(func(v): return visitas.has(v))      # quem encontra outra cena acontecendo espera até 50 s e desiste: uma por noite, no máximo
			ok(visitas == vieram and visitas.size() >= quer.size() - (1 if liga and quer.size() > 1 else 0), "visitantes %s, noite %d: %s (marcadas: %s)" % ["ligados" if liga else "desligados", n, visitas, quer])
			if n == 3:
				ok(saiu == liga, "ela anda: %s" % ("sai do quarto" if liga else "só vira a cadeira para a câmera"))
	for k in ["cor_guarita", "vozes", "anuncios", "marca_na_abertura"]:
		ok(DB.dados.jogo.has(k), "game.json tem a chave " + k)


## Um pedaço da câmera longe da aparição que muda igual em muitas cenas é defeito de imagem: o chapéu do corredor clareava sozinho em 22 delas, e os pratos da Vó em 19.
## Vira pista falsa, e o jogo aceitaria a bolinha nele. Aqui se olha onde o jogo aceita a bolinha (data/regioes.json), pedaço por pedaço. O espelho não conta: ele muda com
## razão, porque mostra quem está na frente dele. Em quadradinhos: [x, y, largura, altura].
const ESPELHOS := {"corredor": Rect2i(21, 11, 9, 7), "sotao": Rect2i(19, 4, 3, 4)}


func _pedacos_a_toa() -> void:
	for c in DB.dados.regioes:
		var soltos := []                                                # [id, 18 linhas de bits, quantos quadradinhos]
		for d in DB.dados.anomalias:
			if d.comodo != c or not DB.dados.regioes[c].has(d.id):
				continue
			var r := Mira.onde(DB.dados, c, d.id, int(d.noites[-1]))
			if r.size() < 3:
				continue
			for p in _partes(Mira._linhas(r[2])):
				if p[1] >= 2 and not _so_no_espelho(c, p[0]) and not (p[0][mini(17, int(r[1] * 18.0))] >> (31 - mini(31, int(r[0] * 32.0))) & 1):
					soltos.append([d.id, p[0], p[1]])
		var pior := []
		for i in soltos.size():
			var junto := [soltos[i][0]]
			for j in soltos.size():
				var em_comum := 0
				for l in 18:
					em_comum += _bits(soltos[i][1][l] & soltos[j][1][l])
				if em_comum > 0.5 * (soltos[i][2] + soltos[j][2] - em_comum) and not junto.has(soltos[j][0]):
					junto.append(soltos[j][0])
			if junto.size() > pior.size():
				pior = junto
		ok(pior.size() < 8, "%s: nenhum pedaço da câmera muda sozinho junto com muitas cenas (o que mais se repete: %d) %s" % [c, pior.size(), pior.slice(0, 4) if pior.size() >= 8 else ""])


## Quem percebe o olhar só se mexe onde há o recorte da figura, e ele tem de existir em todas as noites em que ela aparece: faltar é foto refeita sem o recorte.
## Estas não têm figura para recortar: rosto no espelho, na tela, no abajur ou no papel, cabelo sozinho, pano com alguém atrás. Nelas (e nas sombras) só o resto da imagem se fecha.
const SEM_FIGURA := ["frente_janela_acesa", "sala_tv_rosto", "sala_cortina_alguem", "sala_sofa_senta", "sala_retratos_gritam", "sala_cabelo_teto", "cor_espelho", "cor_cacos", "ban_olho", "ban_espelho", "vo_mancha_rosto", "vo_1979",
	"vo_cabelo", "vo_cabelo_cadeira", "vo_abajur_rosto", "vo_papel_olhos", "jar_cabelo_arvore", "por_olhos_potes", "sot_manequim"]


func _recorte_em_toda_noite() -> void:
	for c in DB.dados.comodos:
		var f := FileAccess.open("res://assets/placas/%s.vg" % c, FileAccess.READ)
		if f == null:
			continue
		f.get_32()
		var h: Dictionary = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
		var tem_r := {}                                                 # "id/noite" → há recorte em algum quadro
		for m in h.imgs:
			if m.has("noite"):
				var k := "%s/%d" % [m.id, int(m.noite)]
				tem_r[k] = tem_r.get(k, false) or m.has("g")
		var falta := []
		var vistas := 0
		for a in DB.dados.anomalias:
			if a.comodo != c or int(a.get("encara", 0)) != 1:
				continue
			var iguais: Dictionary = h.iguais.get(a.id, {})
			var t: Array = a.noites.map(func(n): return tem_r.get("%s/%d" % [a.id, int(iguais.get(str(int(n)), n))]))
			if t.has(null) or a.tipo == "sombra" or a.id in SEM_FIGURA:      # sem foto: quem desenha é o jogo
				continue
			vistas += 1
			if t.has(false):
				falta.append(a.id)
		ok(falta.is_empty(), "%s: quem percebe o olhar tem o recorte em todas as noites (%d figuras) %s" % [c, vistas, falta if not falta.is_empty() else ""])
		var p := Placas.abre(c)
		var cortadas := {}
		vistas = 0
		for i in h.imgs.size():                                         # quadro guardado como pedaço de outro: a silhueta vai colada junto, e a figura inteira tem de caber nele
			var m: Dictionary = h.imgs[i]
			if not m.has("g") or not m.has("pai") or (i + 1 < h.imgs.size() and h.imgs[i + 1].id == m.id and h.imgs[i + 1].has("g") and h.imgs[i + 1].noite == m.noite):
				continue                                                    # basta o último: é nele que ela fica quando percebe você
			vistas += 1
			if _silhueta_cortada(p, i):
				cortadas[m.id] = true
		ok(cortadas.is_empty(), "%s: a figura que percebe o olhar está inteira no pedaço guardado (%d) %s" % [c, vistas, cortadas.keys() if not cortadas.is_empty() else ""])


## Num grupo, a imagem traz a silhueta de todos e a distância de cada um. Sem isto, a térmica esfriava uma pessoa só, e os Lavadores passavam por cima das outras.
func _grupo_inteiro() -> void:
	var grupos := {}
	for c in DB.dados.comodos:
		var p := Placas.abre(c)
		if p == null:
			continue
		var ruins := []
		for i in p.cab.imgs.size():
			var m: Dictionary = p.cab.imgs[i]
			if not m.has("g") or not m.g.has("t") or (i + 1 < p.cab.imgs.size() and p.cab.imgs[i + 1].id == m.id and p.cab.imgs[i + 1].has("g") and p.cab.imgs[i + 1].noite == m.noite):
				continue
			var img := p._quadro(i)
			var w := img.get_width() / 2
			var h := img.get_height() / 2
			var ela := 0
			var todos := 0
			var fora := 0
			var longe := []
			for y in range(0, h, 4):
				for x in range(0, w, 4):
					var a := img.get_pixel(x, y).g > 0.5
					var b := img.get_pixel(w + x, y).g > 0.5
					ela += int(a)
					todos += int(b)
					fora += int(a and not b)
					if a:
						longe.append(img.get_pixel(x, h + y).g * Placas.LONGE)
			longe.sort()
			var d: float = longe[longe.size() / 2] if not longe.is_empty() else -1.0
			var z := [p.longe(m.g.c3), p.longe(m.g.pe)]
			grupos[m.id] = maxf(grupos.get(m.id, 0.0), float(todos) / maxf(ela, 1.0))
			if fora > ela * 0.04 or d < z.min() - 0.6 or d > z.max() + 0.6:
				ruins.append("%s noite %d: %d de %d pontos dela fora do grupo, a %.1f m (é entre %.1f e %.1f)" % [m.id, m.noite, fora, ela, d, z.min(), z.max()])
		ok(ruins.is_empty(), "%s: nos grupos, a imagem traz todos, cada um na sua distância %s" % [c, ruins if not ruins.is_empty() else ""])
		Placas.solta_tudo()
	var sos := grupos.keys().filter(func(k): return grupos[k] < 1.05)
	ok(grupos.size() >= 70 and sos.size() <= 4, "há %d cenas com mais de uma pessoa; em %d só se vê uma delas %s" % [grupos.size(), sos.size(), sos if sos.size() > 4 else ""])


## A silhueta acaba reta na beira do pedaço, sem continuar no quadro de origem? Ou não há silhueta nenhuma?
func _silhueta_cortada(p: Placas, i: int) -> bool:
	var m: Dictionary = p.cab.imgs[i]
	var o: Dictionary = p.cab.imgs[int(m.pai)]
	var fi := p._imagem(i)
	var fo := p._imagem(int(m.pai))
	var w := fi.get_width() / 2
	var h := fi.get_height() / 2
	var lo := fo.get_width() / 2
	var ao := fo.get_height() / 2
	var x0 := roundi((m.r[0] - o.r[0]) * lo / (o.r[2] - o.r[0]))
	var y0 := roundi((m.r[1] - o.r[1]) * ao / (o.r[3] - o.r[1]))
	var corte := 0
	for k in w:                                                       # (o segundo canal, g, é a silhueta)
		if y0 > 0 and fi.get_pixel(k, 0).g > 0.5 and fo.get_pixel(x0 + k, y0 - 1).g < 0.3:
			corte += 1
		if y0 + h < ao and fi.get_pixel(k, h - 1).g > 0.5 and fo.get_pixel(x0 + k, y0 + h).g < 0.3:
			corte += 1
	for k in h:
		if x0 > 0 and fi.get_pixel(0, k).g > 0.5 and fo.get_pixel(x0 - 1, y0 + k).g < 0.3:
			corte += 1
		if x0 + w < lo and fi.get_pixel(w - 1, k).g > 0.5 and fo.get_pixel(x0 + w, y0 + k).g < 0.3:
			corte += 1
	if corte > 16:                                                    # até aí é a beira natural da figura, que coincide com a do pedaço
		return true
	for y in range(0, h, 2):
		for x in range(0, w, 2):
			if fi.get_pixel(x, y).g > 0.5:
				return false
	for y in range(0, ao, 3):
		for x in range(0, lo, 3):
			if fo.get_pixel(x, y).g > 0.5:
				return false
	return true


func _so_no_espelho(c: String, linhas: Array) -> bool:
	if not ESPELHOS.has(c):
		return false
	var e: Rect2i = ESPELHOS[c]
	for y in 18:
		var fora: int = linhas[y]
		if y >= e.position.y and y < e.end.y:
			for x in range(e.position.x, e.end.x):
				fora &= ~(1 << (31 - x))
		if fora != 0:
			return false
	return true


## Os pedaços separados de uma grade de 32 × 18: [as 18 linhas de bits, quantos quadradinhos].
func _partes(linhas: Array) -> Array:
	var resta := linhas.duplicate()
	var out := []
	for y in 18:
		while resta[y] != 0:
			var p := []
			p.resize(18)
			p.fill(0)
			p[y] = resta[y] & -resta[y]
			var cresce := true
			while cresce:                                               # espalha um quadradinho para cada lado, só por onde a grade continua
				cresce = false
				for l in 18:
					var v: int = p[l] | (p[l - 1] if l > 0 else 0) | (p[l + 1] if l < 17 else 0)
					v = (v | v << 1 | v >> 1) & resta[l]
					if v != p[l] and v | p[l] != p[l]:
						p[l] |= v
						cresce = true
			var n := 0
			for l in 18:
				resta[l] &= ~p[l]
				n += _bits(p[l])
			out.append([p, n])
	return out


func _bits(v: int) -> int:
	var n := 0
	while v != 0:
		v &= v - 1
		n += 1
	return n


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
			var logo: float = leg._f[0].p.size.y
			await get_tree().process_frame
			await get_tree().process_frame
			pior = maxf(pior, absf(logo - leg._f[0].p.size.y))
		leg.queue_free()
	Settings.poe("tam_legenda", tam)
	ok(pior < 1.0, "a caixa da legenda não pisca grande quando a frase troca (sobra %.0f px)" % pior)
	var casa := Control.new()                                      # a tela que aparece com alguém já falando (o começo da noite): escondida, a caixa mede a frase letra por letra
	casa.visible = false
	add_child(casa)
	Legenda.faixa = Rect2(400, 940, 1120, 50)
	var nova := Legenda.new()
	casa.add_child(nova)
	nova.set_process(false)
	nova._mostra("Viu? Igualzinho.", 4.0, "ADEMAR")
	await get_tree().process_frame
	nova._process(0.016)
	casa.visible = true
	await get_tree().process_frame                                  # o que foi desenhado neste quadro
	var cx: Control = nova._f[0].p
	var viu := cx.size.y if cx.modulate.a > 0.01 else 0.0
	nova._process(0.016)
	ok(viu < 80.0 and cx.size.y < 80.0 and cx.modulate.a > 0.9, "nem quando a tela aparece no meio de uma fala (%.0f px no primeiro quadro, %.0f no seguinte)" % [viu, cx.size.y])
	var fresca := Legenda.new()                                     # a primeira frase da noite, com a tela já aberta: a caixa deixa de quebrar linhas e passa a uma só
	casa.add_child(fresca)
	await get_tree().process_frame
	fresca._mostra("Viu? Igualzinho.", 4.0, "ADEMAR")
	ok(fresca._f[0].p.size.y < 80.0, "nem na primeira frase da noite (%.0f px)" % fresca._f[0].p.size.y)
	Legenda.solta()
	casa.queue_free()


## Som nenhum corta uma fala: enquanto alguém fala, o que se ouve em volta sai na outra faixa, e cada uma acaba na sua hora.
func _duas_faixas() -> void:
	const FALA := "Tudo naquele quarto tem que continuar como está, até o último dia. A cadeira continua no lugar dela. O tapete continua no lugar dele. Menos ela, claro."
	var leg := Legenda.new()
	add_child(leg)
	leg.set_process(false)                                          # o tempo aqui é contado à mão
	var na := func(i: int) -> String: return leg._f[i].t.text if leg._f[i].p.visible else ""
	var anda := func(seg: float) -> void:
		for i in int(round(seg * 20.0)):
			leg._process(0.05)
	leg._mostra(FALA, 8.0, "ADEMAR")
	var comeco: String = na.call(0)
	anda.call(1.0)
	leg._mostra("[cachorro late]", 2.0, "som")
	ok(comeco != "" and na.call(0) == comeco and na.call(1) == "[cachorro late]", "o cachorro late no meio da fala: ela continua na faixa dela, e o som sai na outra")
	var lido := [comeco]
	var falta := 7.0
	while falta > 0.0:
		anda.call(0.1)
		falta -= 0.1
		if falta > 1.0 and int(falta * 10) % 7 == 0:                # e a casa não para de fazer barulho
			leg._mostra("[porta range]", 0.5, "som")
		if na.call(0) != "" and na.call(0) != lido[-1]:
			lido.append(na.call(0))
	ok(" ".join(lido) == FALA, "a fala é lida inteira, por mais sons que toquem (%d partes)" % lido.size())
	anda.call(1.0)
	ok(na.call(0) == "" and na.call(1) == "", "cada faixa some na sua hora")
	leg._mostra("[música]", 3.0, "som")
	ok(na.call(0) == "[música]" and na.call(1) == "", "ninguém falando: o som usa a faixa principal")
	leg._mostra("Alô?", 2.0, "ADEMAR")
	ok(na.call(0) == "Alô?" and na.call(1) == "[música]", "quem começa a falar toma a principal, e o som desce para a outra sem sumir")
	anda.call(3.5)
	leg._mostra("Reza no rádio.", 6.0, "voz")
	leg._mostra("[batida]", 1.0, "som")
	ok(na.call(0) == "Reza no rádio." and na.call(1) == "[batida]", "a voz do rádio também não é cortada por som")
	anda.call(2.0)
	leg._mostra("Desliga isso.", 2.0, "ADEMAR")
	ok(na.call(0) == "Desliga isso." and na.call(1) == "Reza no rádio.", "o Ademar fala por cima do rádio: os dois se leem")
	leg._mostra("", 0.0, "")
	anda.call(0.5)
	ok(na.call(0) == "" and na.call(1) == "Reza no rádio.", "fala interrompida sai sozinha da tela")
	leg._f[1].ate = 0.0
	anda.call(1.0)
	var ordem := []                                                # e as duas nunca ficam uma em cima da outra
	for alto in [false, true]:
		Legenda.no_alto = alto
		leg._mostra("Uma fala qualquer, de tamanho médio, só para medir.", 3.0, "ADEMAR")
		leg._mostra("[passos no corredor]", 3.0, "som")
		leg._process(0.05)
		var a := Rect2(leg._f[0].p.position, leg._f[0].p.size)
		var b := Rect2(leg._f[1].p.position, leg._f[1].p.size)
		ordem.append(not a.intersects(b) and (a.position.y < b.position.y) == alto)
		anda.call(4.0)
	Legenda.no_alto = false
	ok(ordem == [true, true], "as duas faixas não se cobrem, e a da fala fica na beira da tela")
	leg.queue_free()
