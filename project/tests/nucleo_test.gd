extends Node
## Regras da simulação: ela chegando perto, Lavadores, relatório, semente, sorteio dos eventos, a noite inteira, finais. Sem janela.
## so=cerco,agenda roda só esses grupos (os nomes estão em _ready).

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func sim(n: int, sem := 1, op := {}) -> NightSim:
	op = op.duplicate()
	op.merge({"regras": false})                                    # as regras de uma noite só têm o teste delas (tests/rodada8_test.gd)
	return NightSim.new().inicia(D, n, sem, op)


func corre(s: NightSim, seg: float) -> Array:
	var ev := []
	for i in int(round(seg / NightSim.DT)):
		s.tick()
		ev.append_array(s.tira_eventos())
	return ev


func limpo(n: int) -> NightSim:            # noite sem sorteio nem eventos, para medir uma regra só
	var s := sim(n)
	s.director.prox = INF
	s.vultos.prox = INF
	s.avo.em = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	return s


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	var so: Array = []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_cerco, _lavadores, _relatorio, _semente, _agenda, _vozes_e_visitas, _ja_vividos, _aula, _depois_da_aula, _noites, _robos, _finais, _paradas]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			var ini := Time.get_ticks_msec()
			f.call()
			print("medida: %s %.1f s" % [f.get_method().trim_prefix("_"), (Time.get_ticks_msec() - ini) / 1000.0])
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Aparição não se mexe sozinha: fica como apareceu até alguém reportar, ou até perceber que você a encara (core/encara.gd). Quem se mexe é móvel, lâmpada e brinquedo.
func _paradas() -> void:
	var ruim := []
	for d in D.anomalias:
		if not d.tipo in ["presenca", "corpo", "invasor", "fantasma", "sombra", "buraco", "imagem", "sangue", "marca"]:
			continue
		var v: Dictionary = D.visuais.get(d.id, {})
		if d.tipo == "invasor":
			if not v.get("tipo", "") in ["gente", "funde"]:               # quem rouba anda de verdade: a imagem só guarda a bagunça
				ruim.append("%s: %s" % [d.id, v.get("tipo", "nada")])
		elif not v.get("tipo", "recorte") in ["recorte", "calor", "fantasma", "ela_anda", "ator", "passos", "sequencia", "vaivem", "vaivem_q", "flutua", "funde"]:
			ruim.append("%s: %s" % [d.id, v.tipo])
	ok(ruim.is_empty(), "quem rouba anda, e toda aparição tem um jeito conhecido de se mostrar %s" % [ruim])
	var some := []
	var placas := {}
	for d in D.anomalias:                                            # o que balança e não estava no cômodo não pode sumir quando passa pelo meio
		var v: Dictionary = D.visuais.get(d.id, {})
		if v.get("tipo", "") != "vaivem" or v.has("entrada") or not D.arte.get(d.comodo, []).has(d.id):
			continue
		if not placas.has(d.comodo):
			placas[d.comodo] = Placas.abre(d.comodo)
		for k in 60:
			if Visual.de(d.id, 0.05 + k * 0.1, 0, placas[d.comodo], int(d.noites[-1])).recs.is_empty():
				some.append(d.id)
				break
	ok(some.is_empty(), "o que balança está na imagem o tempo todo %s" % [some])
	for id in ["vo_fant_olavo", "coz_fant_rosa", "frente_fant_cortejo", "vo_cadeira_volta"]:
		var antes := {}
		var depois := {}
		if CenaCam.quem_esta(antes, D, id, 3, 2.0, 0, 1.0, 1.0) and CenaCam.quem_esta(depois, D, id, 3, 47.0, 0, 1.0, 1.0):
			ok(antes.fantasmas == depois.fantasmas and antes.fantasmas.size() == 1, "%s: a mesma figura, na mesma pose, do começo ao fim" % id)


## Ela, pela janela: um passo mais perto para cada coisa errada na casa. É a única medida que o jogador tem.
func _cerco() -> void:
	var s := limpo(1)
	corre(s, 30.0)
	ok(s.cerco.passo == 0 and s.cerco.tempo == 0.0, "casa em ordem: ninguém lá fora")
	s.t = s.hora_s("03:05")                                        # na primeira noite ela só chega ao portão depois das três
	var passos: Array = s._pela_hora(s.cfg.cerco.passos, s.t)      # com quantas coisas erradas ela chega a cada passo, a esta hora
	var cheia := int(passos[-1])
	var ids := ["coz_geladeira", "sala_radio", "vo_abajur", "frente_poste"].filter(func(i): return D.por_id.has(i) and D.por_id[i].grav != "S")      # objeto pequeno pesa meia: a conta dele vem depois
	for d in D.anomalias:                                          # completa a lista com o que houver, menos quem mata quem fica olhando: aqui ninguém troca de câmera
		if ids.size() < cheia and not ids.has(d.id) and d.grav != "S" and d.comodo != "*" and s.cameras.has(d.comodo) and s.na_noite(d) and not d.get("especial", false) and Encara.percebe(d) == 0:
			ids.append(d.id)
	var lugares := []
	var ev := []
	for i in cheia:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
		ev.append_array(corre(s, 13.0))
		lugares.append(s.cerco.passo)
	ok(lugares == range(1, cheia + 1).map(func(n): return passos.filter(func(q): return int(q) <= n).size()), "cada coisa errada a traz mais para perto: %s" % [lugares])
	ok(ev.filter(func(e): return e.e == "ela_perto").size() == 5, "e cada passo avisa a tela")
	var antes: float = s.cerco.tempo
	corre(s, 5.0)
	ok(absf(s.cerco.tempo - antes - 5.0) < 0.11 and s.acabou == "", "no vidro, o tempo corre (%.1f s)" % s.cerco.tempo)
	s.tira(s.ativas[0].n)
	corre(s, 5.0)
	ok(s.cerco.passo == 4 and s.cerco.tempo < antes + 5.0, "resolver uma coisa a faz recuar")
	s.nasce(D.por_id[ids[0]], D.por_id[ids[0]].comodo)
	corre(s, 7.0)
	var resta: float = s.cerco.limite - s.cerco.tempo
	corre(s, resta - 0.5)
	ok(s.acabou == "", "até o último segundo dá para se salvar")
	corre(s, 1.0)
	ok(s.acabou == "contaminado", "%.0f s no vidro: ela entra" % s.cerco.limite)
	s = limpo(1)
	for i in 3:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo, {"falsa": true})
	corre(s, 30.0)
	ok(s.cerco.passo == 0, "alucinação não a chama")
	s = limpo(2)
	var leves: Array = D.anomalias.filter(func(d): return d.grav == "S" and d.comodo != "*" and s.cameras.has(d.comodo) and s.na_noite(d) and not d.get("especial", false) and not d.has("ferramenta"))
	s.nasce(leves[0], leves[0].comodo)
	ok(s.pesam() == 0 and s.contam() == 1, "uma coisa pequena fora do lugar ainda não a chama, mas conta como coisa errada")
	s.nasce(leves[1], leves[1].comodo)
	ok(s.pesam() == 1, "duas coisas pequenas pesam como uma")
	s = limpo(1)
	for i in cheia:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
	corre(s, 60.0)
	ok(s.cerco.passo == 2 and s.cerco.tempo == 0.0, "Noite 1, antes das 3: com tudo errado, ela não passa do poste")
	corre(s, s.hora_s("03:00") - s.t + 25.0)
	ok(s.cerco.passo == 5, "e depois das 3 ela vem")
	for n in [1, 2, 3]:
		var linhas: Array = sim(n).cfg.cerco.passos
		var sobe := range(1, linhas.size()).all(func(i): return range(1, 6).all(func(k): return int(linhas[i][k]) >= int(linhas[i - 1][k])))
		ok(sobe and int(linhas[-1][5]) > int(linhas[0][5]), "Noite %d: quanto mais tarde, mais coisa errada a casa aguenta antes de ela encostar no vidro (%d, no fim %d)" % [n, linhas[0][5], linhas[-1][5]])
	s = limpo(1)
	s.cerco.empurra(s, 2, 20.0)
	corre(s, 14.0)
	var la: int = s.cerco.passo
	corre(s, 16.0)
	ok(la == 2 and s.cerco.passo == 0, "regra quebrada a traz para perto, e depois passa")
	s = limpo(1)
	s.t = s.hora_s("03:05")
	for i in 8:
		s.cerco.empurra(s, 1, 400.0)
	corre(s, 90.0)
	ok(s.cerco.passo == 4 and s.cerco.tempo == 0.0, "mas regra quebrada, sozinha, não a põe no vidro: só coisa errada na casa")
	for i in cheia:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
	corre(s, 10.0)
	ok(s.cerco.passo == 5, "com a casa cheia de coisa errada, no vidro")


func _lavadores() -> void:
	var s := limpo(1)
	s.nasce(D.por_id["vo_abajur"], "vo")
	ok(s.reportar("vo") == "", "chamado aceito")
	s.tick()
	var viagem: float = s.lavadores.dur
	var ev := corre(s, viagem - 0.4)
	ok(viagem > 8.0 and viagem < 13.0 and not ev.any(func(e): return e.e == "lavadores_chegam"), "a caminho do Quarto da Vó (%.1f s)" % viagem)
	ev = corre(s, 0.7)
	ok(ev.any(func(e): return e.e == "lavadores_chegam"), "chegaram na hora")
	ok(not s.sinal("vo") and s.sinal("sala"), "SINAL PERDIDO só no cômodo da limpeza")
	ev = corre(s, 12.2)
	ok(ev.any(func(e): return e.e == "laudo" and e.certo) and s.na_sala("vo").is_empty(), "limpou e deu laudo")
	var viu := {}
	for i in 230:
		s.tick()
		for p in s.lavadores.posicoes(s):
			viu[p.comodo] = maxi(viu.get(p.comodo, 0), p.n + 1)
	ok(viu.get("corredor", 0) >= 3 and viu.get("sala", 0) >= 3 and viu.get("frente", 0) >= 3, "na volta a fila passa por corredor, sala e frente " + str(viu))
	ok(s.lavadores.estado == "van", "voltaram para a van")
	_fila_inteira()


## Ninguém da fila some ou aparece no meio do caminho: cada um atravessa o cômodo inteiro, mesmo depois de o primeiro chegar.
func _fila_inteira() -> void:
	for caso in [["vo"], ["sala"], ["frente"], ["vo", "sala"], ["cozinha", "corredor"]]:
		var s := limpo(1)
		for c in caso:
			s.reportar(c)
		var antes := {}
		var ruim := []
		var fim := false
		for i in 900:
			s.tick()
			var agora := {}
			for p in s.lavadores.posicoes(s):
				if D.caminhos.get(p.comodo, {}).has("rota"):         # nos outros cômodos a câmera não os mostra andando
					agora["%s|%d" % [p.comodo, p.n]] = p
			for k in antes:
				if not agora.has(k) and antes[k].f < 0.86:
					ruim.append("sumiu %s em %.2f" % [k, antes[k].f])
				elif agora.has(k) and agora[k].de == antes[k].de and absf(agora[k].f - antes[k].f) > 0.16:
					ruim.append("saltou %s de %.2f para %.2f" % [k, antes[k].f, agora[k].f])
			for k in agora:
				if not antes.has(k) and agora[k].f > 0.1:
					ruim.append("surgiu %s em %.2f" % [k, agora[k].f])
				if not antes.has(k) and agora[k].f < 0.0 and (agora[k].de != "" or s.t - s.lavadores.viagem.t0 > 0.15):
					ruim.append("surgiu %s antes da hora" % k)
			antes = agora
			if i > 50 and s.lavadores.na_van(s):
				fim = true
				break
		ok(ruim.is_empty() and fim and antes.is_empty(), "a fila inteira anda até o fim: %s %s" % [caso, ruim.slice(0, 4)])


## O alfinete e a Central: a fila, o repetido, os erros que trancam a linha. O que ele acha em cada lugar está em mira_test.gd.
func _relatorio() -> void:
	var s := limpo(1)
	var p := Vector2(0.3, 0.5)
	ok(s.reportar("sotao", p) != "", "câmera que não existe nesta noite não se atende")
	ok(s.reportar("sala", p) == "", "chamado aceito")
	ok(s.reportar("sala", p + Vector2(Mira.RAIO * 0.9, 0)) == "repetido", "não repete chamado no mesmo lugar")
	ok(s.reportar("cozinha", p) == "", "no mesmo ponto de outra câmera, aceita")
	ok(s.reportar("sala", p + Vector2(Mira.RAIO * 1.1, 0)) == "", "ao lado do primeiro alfinete também")
	var cabem := int(s.cfg.fila_max)
	for i in cabem - 3:
		s.reportar("sala", Vector2(0.6 + 0.15 * i, 0.5))
	ok(cabem == 4 and s.lavadores.fila.size() == cabem and s.reportar("frente", p) == "fila", "fila de até %d" % cabem)
	corre(s, 1.0)
	ok(s.lavadores.fila.size() == 1 and s.reportar("sala", p) == "repetido" and s.reportar("frente", p) == "", "a equipe sai com todos os alfinetes daquele cômodo, e a fila anda")
	_erros()


## Três erros em 90 segundos trancam a linha por 30.
func _erros() -> void:
	var s := limpo(1)
	var ev := _erra(s) + _erra(s)
	ok(s.erros == 2 and s.bloqueio == 0.0 and not ev.any(func(e): return e.e == "bloqueio"), "dois erros ainda não trancam a linha")
	ev = _erra(s)
	ok(s.erros == 3 and ev.any(func(e): return e.e == "bloqueio" and e.dura == 30.0) and s.reportar("sala") == "ocupada", "o terceiro, em %.0f s, tranca" % s.t)
	corre(s, 29.0)
	var ainda := s.reportar("sala")
	corre(s, 1.5)
	ok(ainda == "ocupada" and s.reportar("sala") == "", "por 30 segundos")
	s = limpo(1)
	ev = []
	for i in 4:
		ev += _erra(s)
		corre(s, 40.0)
	ok(s.erros == 4 and not ev.any(func(e): return e.e == "bloqueio"), "erros espalhados não trancam")


## Um chamado à toa, até a equipe dizer que ali não havia nada.
func _erra(s: NightSim) -> Array:
	var ev := []
	s.reportar("cozinha")                                          # longe das portas que a própria equipe abre
	while not ev.any(func(e): return e.e == "laudo"):
		ev.append_array(corre(s, 0.1))
	return ev


func _semente() -> void:
	var a := Robo.joga(D, 2, "medio", 77)
	var b := Robo.joga(D, 2, "medio", 77)
	ok(JSON.stringify(a.nota) == JSON.stringify(b.nota) and a.t == b.t, "a mesma semente dá a mesma noite")
	var c := Robo.joga(D, 2, "medio", 78)
	ok(JSON.stringify(a.nota) != JSON.stringify(c.nota) or a.t != c.t, "outra semente, outra noite")
	_conta_da_nota()


## A nota vale igual numa noite curta e numa cheia: conta o que foi resolvido, e cada chamado à toa tira meia aparição.
func _conta_da_nota() -> void:
	var s := limpo(2)
	var da := func(res: int, tot: int, err: int, perto: int, novas := 0) -> Dictionary:
		s.resolvidas = res
		s.total = tot
		s.erros = err
		s.cerco.maior = perto
		return s.nota(novas)
	ok(da.call(20, 20, 4, 1).valor == 90.0 and da.call(60, 60, 12, 1).valor == 90.0, "a mesma noite, três vezes mais cheia, dá a mesma nota")
	ok(da.call(40, 40, 0, 1).letra == "S" and da.call(40, 40, 8, 2).letra == "A", "tudo resolvido sem erro é S; com um erro a cada cinco, A")
	ok(da.call(54, 56, 16, 5).letra == "C" and da.call(54, 56, 16, 5, 2).letra == "B", "quem vence no sufoco leva C, e evidência nova sobe a nota")


## Duas vozes ao mesmo tempo ninguém entende: a conversa do Ademar espera a visita ir embora.
func _vozes_e_visitas() -> void:
	var junto := 0
	var conversas := 0
	for sem in 120:
		for n in [1, 2, 3]:
			var l: Array = sim(n, 7000 + sem).roteiro.pend
			var vi := l.filter(func(q): return q.ev.acao == "visita")
			for c in l.filter(func(q): return q.ev.grupo == "conversa"):
				conversas += 1
				if vi.any(func(v): return c.t >= v.t and c.t < v.t + 35.0):
					junto += 1
	ok(junto <= conversas * 0.02, "conversa em cima de visita: %d de %d" % [junto, conversas])


## O sorteio da noite: o que a noite não dispensa vem sempre, tudo dentro da hora permitida, sem amontoar, e cada noite sai diferente.
func _agenda() -> void:
	const Q := 200
	const OBRIGA := {1: ["caixa", "fant"], 2: ["telinha"], 3: ["acorda", "ela_sai", "escolha", "folha", "olha"]}      # as ferramentas chegarem, Ela sair do quarto, a escolha das 05:59: o resto todo é sorteio
	for n in [1, 2, 3]:
		var certos := D.eventos.filter(func(e): return e.get("sempre", false) and e.noites.any(func(k): return int(k) == n)).map(func(e): return e.id)
		certos.sort()
		ok(certos == OBRIGA[n], "noite %d: só o que a história não dispensa fica fora do sorteio %s" % [n, certos])
		var faltou := {}
		var fora := []
		var quebra := []
		var colados := 0
		var grandes := 0
		var saiu := {}                                              # id → horas em que caiu
		var listas := []
		var teto_s := 0
		for sem in Q:
			var s := sim(n, 5000 + sem)
			var l: Array = s.roteiro.pend
			var ids: Array = l.map(func(p): return p.ev.id)
			listas.append(ids)
			for e in D.eventos:
				if e.noites.any(func(k): return int(k) == n) and e.get("sempre", false) and not ids.has(e.id):
					faltou[e.id] = true
			var por_grupo := {}
			for p in l:
				saiu[p.ev.id] = saiu.get(p.ev.id, []) + [p.t]
				var j: Array = Agenda.new()._janela(s, D.eventos.filter(func(e): return e.id == p.ev.id)[0])
				if p.t < j[0] - 0.01 or p.t > j[1] + 0.01:
					fora.append(p.ev.id)
				if not p.ev.get("sempre", false):
					por_grupo[p.ev.grupo] = por_grupo.get(p.ev.grupo, 0) + 1
				if p.ev.get("contra", []).any(func(c): return ids.has(c)):
					quebra.append(p.ev.id)
			for g in por_grupo:
				if por_grupo[g] > int(s.cfg.sorteio[g][1]):
					quebra.append("%s demais" % g)
			var gs := l.filter(func(p): return p.ev.get("grande", false))
			for i in range(1, gs.size()):
				grandes += 1
				colados += int(gs[i].t - gs[i - 1].t < 0.5 * float(gs[i - 1].ev.ocupa))
			teto_s = maxi(teto_s, l.size())
		ok(faltou.is_empty(), "noite %d: o que é da história vem em todas as %d noites %s" % [n, Q, faltou.keys()])
		ok(fora.is_empty() and quebra.is_empty(), "noite %d: tudo na hora permitida e sem combinação proibida %s %s" % [n, fora.slice(0, 3), quebra.slice(0, 3)])
		ok(colados <= grandes * 0.02, "noite %d: acontecimentos grandes não se atropelam (%d de %d)" % [n, colados, grandes])
		var sorteado := {}                                          # id → acontece alguma coisa (true) ou é só som, fala e truque de fundo, que são poucos e voltam
		for e in D.eventos:
			if not e.get("sempre", false):
				sorteado[e.id] = not e.grupo in ["natural", "som", "truque", "conversa"]
		var parecidas := [0.0, 0.0]                                  # [tudo, só o que acontece]
		for i in range(1, Q):
			for k in 2:
				var sa: Array = listas[i].filter(func(x): return sorteado.has(x) and (k == 0 or sorteado[x]))
				var sb: Array = listas[i - 1].filter(func(x): return sorteado.has(x) and (k == 0 or sorteado[x]))
				var comum := sa.filter(func(x): return sb.has(x)).size()
				parecidas[k] += float(comum) / maxf(1.0, sa.size() + sb.size() - comum) / (Q - 1)
		ok(parecidas[1] < 0.45, "noite %d: do que acontece, duas noites seguidas têm %.0f%% em comum (com os sons e as falas de fundo, %.0f%%)" % [n, parecidas[1] * 100.0, parecidas[0] * 100.0])
		var presos := []
		for id in saiu:                                             # hora fixa só para o que é de hora marcada na história
			var e: Dictionary = D.eventos.filter(func(x): return x.id == id)[0]
			var h: Array = saiu[id]
			if h.size() >= 20 and not (id in ["olha", "escolha"]) and e.grupo != "hora333" and h.max() - h.min() < 40.0:
				presos.append(id)
		ok(presos.is_empty(), "noite %d: nada cai sempre na mesma hora %s" % [n, presos])
		var pool := D.eventos.filter(func(e): return e.noites.any(func(k): return int(k) == n)).size()
		ok(saiu.size() >= pool - 1, "noite %d: a lista inteira pode sair (%d de %d; até %d numa noite)" % [n, saiu.size(), pool, teto_s])


## Quem joga de novo: o que já veio pesa menos no sorteio, e o Ademar conta primeiro o que ainda não contou.
func _ja_vividos() -> void:
	const Q := 200
	var velhos := ["nelson_1", "cena_vulto", "hist_vo_pratos"]
	var antes := {}
	var depois := {}
	for sem in Q:
		for q in [[antes, {}], [depois, {"pesos": _pesa(velhos)}]]:
			for p in sim(1, 9000 + sem, q[1]).roteiro.pend:
				q[0][p.ev.id] = q[0].get(p.ev.id, 0) + 1
	var bem_menos := velhos.all(func(k): return depois.get(k, 0) < antes[k] * 0.6)
	ok(bem_menos, "o que já veio nas últimas noites vem bem menos: %s" % [velhos.map(func(k): return "%s %d → %d" % [k, antes.get(k, 0), depois.get(k, 0)])])
	ok(depois.get("nelson_1", 0) > 0 and depois.get("cena_vulto", 0) > 0, "mas ainda pode vir")
	var visita := 0
	var velha := 0
	var faltou := 0
	for k in [2, 3]:                                               # a noite tem seis conversas e conta quatro
		var ouvidas: Array = D.eventos.filter(func(e): return e.grupo == "conversa" and e.noites.has(1.0)).map(func(e): return e.id).slice(0, k)
		for sem in Q:
			var ids: Array = sim(1, 9500 + sem, {"pesos": _pesa(ouvidas)}).roteiro.pend.map(func(p): return p.ev)
			visita += int(ids.any(func(e): return e.acao == "visita"))
			var c: Array = ids.filter(func(e): return e.grupo == "conversa").map(func(e): return e.id)
			velha += int(c.filter(func(i): return ouvidas.has(i)).size() > maxi(0, 4 - (6 - k)))
			faltou += int(c.size() != 4)
	ok(visita == 2 * Q, "alguém sempre aparece no portão")
	ok(velha == 0 and faltou == 0, "conversa já ouvida só volta quando acabam as novas")


func _pesa(ids: Array) -> Dictionary:
	var r := {}
	for i in ids:
		r[i] = 0.12                                                  # entre a última e a penúltima partida (Profile.pesos)
	return r


## A primeira vez: uma coisa leve num cômodo que você não está vendo; resolvida, vem outra; quem não acha segue sozinho à uma hora.
func _aula() -> void:
	var salas := {}
	var coisas := {}
	var ruim := []
	for sem in 40:
		var s := sim(1, sem, {"tutorial": true})
		var ev := corre(s, 21.0).filter(func(e): return e.e == "tutorial")
		if ev.size() != 1 or int(ev[0].passo) != 2 or s.ativas.size() != 1 or s.ativas[0].comodo != ev[0].comodo or s.vendo(ev[0].comodo) or int(s.ativas[0].def.forca) != 1 or s.ativas[0].grav == "S":
			ruim.append(sem)
			continue
		salas[ev[0].comodo] = true
		coisas[s.ativas[0].id] = true
		s.olhar(ev[0].comodo)
		s.reportar(ev[0].comodo, Robo.onde(s, s.ativas[0]))
		ev = corre(s, 60.0).filter(func(e): return e.e == "tutorial")
		if ev.map(func(e): return int(e.passo)) != [3, 4] or s.tutorial != 0 or s.resolvidas != 1 or s.total != 2:
			ruim.append(sem)
	ok(ruim.is_empty(), "a aula: uma coisa leve para achar, e mais uma depois do primeiro acerto %s" % [ruim])
	ok(salas.size() >= 2 and coisas.size() >= 3, "e não é sempre a mesma: %d cômodos, %s" % [salas.size(), coisas.keys()])
	var s := sim(1, 3, {"tutorial": true})
	corre(s, s.hora_s("01:00") - 1.0)
	var antes := s.tutorial
	var nasceu := s.total
	var ev := corre(s, 1.5)
	ok(antes == 2 and s.tutorial == 0 and ev.any(func(e): return e.e == "tutorial" and int(e.passo) == 4), "quem não acha segue sozinho à uma hora")
	corre(s, 120.0)
	ok(nasceu == 1 and s.total > 1, "e só então a noite começa de verdade")


## Na primeira partida os acontecimentos esperam a aula. Quando ela acaba, vêm um de cada vez.
func _depois_da_aula() -> void:
	var juntos := 0
	var soltos := 0
	for sem in 40:
		var s := sim(1, 400 + sem, {"tutorial": true})
		var antes := 0
		var ultimo := -99.0
		while s.t < s.hora_s("01:30") + 45.0:
			s.tick()
			_salva(s)
			var q := s.roteiro.feitos.size()
			if q > antes:
				soltos += q - antes
				juntos += q - antes - 1 + int(s.t - ultimo < 3.0)
				ultimo = s.t
				antes = q
	ok(soltos > 60 and juntos <= soltos * 0.03, "depois da aula, um acontecimento de cada vez (%d juntos em %d)" % [juntos, soltos])


func _noites() -> void:
	for n in [1, 2, 3]:
		var s := sim(n, 5)
		var marcados: Array = s.roteiro.pend.duplicate()
		var ev := []
		while s.acabou == "":                                    # um jogador perfeito que limpa tudo na hora
			s.tick()
			_salva(s)
			for e in s.tira_eventos():
				ev.append(e)
				if e.e == "queda":
					for k in s.guarita.ordem.duplicate():
						s.guarita.disjuntor(s, k)
			if int(s.t * 10) % 50 == 0:
				var cs := s.cameras.filter(func(c): return c != "guarita")
				s.olhar(cs[int(s.t / 5.0) % cs.size()])
				for x in s.ativas.duplicate():
					if s.t - x.nasceu > 25.0 and x.tipo != "invasor":
						s.ativas.erase(x)
		ok(s.acabou == ("transferencia" if n == 3 else "sol"), "noite %d termina (%s)" % [n, s.acabou])
		ok(absf(s.t - (1820.0 if n == 3 else 1800.0)) < 0.2 and s.hora_s("01:00") == 300.0, "noite %d dura %.1f minutos, 5 por hora da casa" % [n, s.t / 60.0])      # na última, o minuto das 05:59 é esticado
		var falta := []
		for p in marcados:
			if p.ev.get("sempre", false) and p.ev.has("anomalia") and not ev.any(func(q): return q.e == "nasceu" and q.id == p.ev.anomalia):
				falta.append(p.ev.anomalia)
		ok(falta.is_empty(), "noite %d: tudo o que é da história aconteceu %s" % [n, falta])
		var feitos := marcados.filter(func(p): return s.roteiro.feitos.has(p.ev.id)).size()
		ok(feitos >= marcados.size() * 0.8, "noite %d: %d dos %d eventos sorteados aconteceram" % [n, feitos, marcados.size()])
		var nasc := ev.filter(func(q): return q.e == "nasceu" and not q.falsa).size()
		ok(nasc >= [0, 28, 48, 64][n], "noite %d: %d anomalias" % [n, nasc])
		if marcados.any(func(p): return p.ev.acao == "trava_relogio"):
			ok(ev.any(func(x): return x.e == "trava_relogio") and ev.any(func(x): return x.e == "destrava_relogio"), "noite %d: o relógio trava e volta" % n)
		if n == 3:
			for q in ["casa_acorda", "escolha", "ela_sai", "ela_andou"]:
				ok(ev.any(func(x): return x.e == q), "noite 3: " + q)
	var s := sim(3, 5)                                              # quando a noite sorteia a prova dos cinco, eles são mesmo cinco na van
	s.roteiro.pend = [{"ev": D.eventos.filter(func(e): return e.id == "E11")[0], "t": 5.0, "espera": 0.0}]
	s.director.prox = INF
	s.director.ondas = []
	corre(s, 120.0)
	ok(s.quinto, "noite 3: sorteada a prova, são cinco na van")


## Trinta minutos com um jogador de verdade: a casa enche conforme a noite anda, e a mesma noite com outra semente é outra noite.
func _robos() -> void:
	const Q := 8
	for n in [1, 2, 3]:
		var ha := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]                      # por hora da casa: quantas coisas erradas ao mesmo tempo, em média
		var nasc := [0, 0, 0, 0, 0, 0]                               # e quantas nascem
		var cheio := [0, 0]                                         # segundos com três coisas num cômodo só: antes das três, depois
		var listas := []
		var mortes := []
		for sem in Q:
			var s := sim(n, 800 + sem)
			var b := Robo.novo("medio", sem)
			var ids := []
			while s.acabou == "":
				s.tick()
				_salva(s)
				var ev := s.tira_eventos()
				b.passo(s, ev)
				var h := mini(5, int(s.hora()))
				ha[h] += s.contam() * NightSim.DT / 300.0 / Q
				if s.cameras.any(func(c): return s.na_sala(c).size() >= 3):
					cheio[int(h >= 3)] += 1
				for e in ev:
					if e.e == "nasceu" and not e.falsa:
						nasc[h] += 1
						ids.append(e.id)
			listas.append(ids)
			if s.causa != "" and s.causa != "chamados":
				mortes.append(s.quem_matou)
		print("medida: noite %d, por hora: ao mesmo tempo %s, nascem %s; três num cômodo %s" % [n, ha.map(func(x): return snappedf(x, 0.1)), nasc.map(func(x): return snappedf(float(x) / Q, 0.1)), cheio.map(func(x): return snappedf(x * NightSim.DT / Q, 0.1))])
		ok(mortes.is_empty(), "noite %d: quem não insiste em olhar não morre por isso %s" % [n, mortes])
		ok(ha[5] > ha[0] * 1.5 and nasc[5] > nasc[0] * 1.5, "noite %d: na última hora há muito mais coisa errada ao mesmo tempo do que na primeira" % n)
		var igual := 0.0
		var comeco := 0
		var pares := 0
		for i in Q:
			for k in i:
				pares += 1
				var comum: float = listas[i].filter(func(x): return listas[k].has(x)).size()
				igual += comum / (listas[i].size() + listas[k].size() - comum)
				comeco += int(listas[i].slice(0, 3) == listas[k].slice(0, 3))
		igual /= pares
		ok(igual < 0.4 and comeco == 0, "noite %d: duas partidas têm %.0f%% das coisas em comum, e nenhuma começa igual a outra" % [n, igual * 100.0])


## Segura a noite para o teste chegar ao fim: ninguém no vidro.
func _salva(s: NightSim) -> void:
	s.cerco.tempo = 0.0


func _finais() -> void:
	var s := _ate_a_escolha()
	ok(s.relogio().begins_with("05:59"), "a escolha começa às 05:59 (%s)" % s.relogio())
	ok(not s.desligar_tudo(), "sem as 12, a chave está lacrada")
	s.tem_doze = true
	ok(s.desligar_tudo() and s.acabou == "olhos", "com as 12, Olhos Fechados")
	s = _ate_a_escolha()
	s.olhar("guarita")
	s.bloqueio = 20.0                                               # a linha trancada e a fila cheia não valem para este chamado
	ok(s.reportar("guarita", Vector2(0.2, 0.7)) == "" and s.acabou == "lavado", "apontar a própria guarita: Lavado")
	s = _ate_a_escolha()
	while s.acabou == "":
		s.tick()
		_salva(s)
	ok(s.acabou == "transferencia" and s.t - s.t_escolha >= 24.0, "sem escolher: Transferência (minuto final de %.0f s)" % (s.t - s.t_escolha))
	s = sim(1, 3)
	while s.acabou == "":
		s.tick()
	ok(s.acabou == "contaminado", "quem não joga perde (noite 1, %s)" % s.relogio())
	s = sim(1, 3)
	s.virar("mesa")
	while s.acabou == "":
		s.tick()
	ok(s.acabou == "contaminado" and s.causa == "" and s.cerco.passo == Cerco.VIDRO, "e quem nem olha as câmeras também: ela entra (%s)" % s.relogio())


## A última noite até as 05:59, com ninguém olhando as câmeras: quem fica parado na mesma acaba percebido.
func _ate_a_escolha() -> NightSim:
	var s := sim(3, 9)
	s.virar("mesa")
	while s.t_escolha == INF and s.acabou == "":
		s.tick()
		_salva(s)
	return s
