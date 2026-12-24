extends Node
## Regras da simulação: ela chegando perto, Lavadores, relatório, semente, sorteio dos eventos, finais. Sem janela.

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func sim(n: int, sem := 1, op := {}) -> NightSim:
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
	s.director.vivos = []
	s.roteiro.pend = []
	return s


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	_cerco()
	_lavadores()
	_relatorio()
	_semente()
	_agenda()
	_vozes_e_visitas()
	_ja_vividos()
	_depois_da_aula()
	_noites()
	_finais()
	_paradas()
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Aparição não se mexe: fica como apareceu até alguém reportar. Quem se mexe é móvel, lâmpada e brinquedo.
func _paradas() -> void:
	var ruim := []
	for d in D.anomalias:
		if not d.tipo in ["presenca", "corpo", "invasor", "fantasma", "sombra", "buraco", "imagem", "sangue", "marca"]:
			continue
		var v: Dictionary = D.visuais.get(d.id, {})
		if not v.get("tipo", "recorte") in ["recorte", "calor", "fantasma", "ela_anda", "ator"] and not (v.tipo == "passos" and not v.has("cada")):
			ruim.append("%s: %s" % [d.id, v.tipo])
	ok(ruim.is_empty(), "toda aparição fica parada na imagem %s" % [ruim])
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
	var ids := ["coz_geladeira", "sala_radio", "vo_abajur", "cor_retrato_vira", "frente_poste"].filter(func(i): return D.por_id.has(i))
	for d in D.anomalias:                                          # completa a lista com o que houver, um por cômodo
		if ids.size() < 5 and not ids.has(d.id) and d.comodo != "*" and s.cameras.has(d.comodo) and s.na_noite(d) and not d.get("especial", false):
			ids.append(d.id)
	var lugares := []
	var ev := []
	var passos: Array = s.cfg.cerco.passos
	for i in int(passos[-1]):
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
		ev.append_array(corre(s, 13.0))
		lugares.append(s.cerco.passo)
	ok(lugares == range(1, int(passos[-1]) + 1).map(func(n): return passos.filter(func(q): return int(q) <= n).size()), "cada coisa errada a traz mais para perto: %s" % [lugares])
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
	s = limpo(1)
	for i in 5:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
	corre(s, 60.0)
	ok(s.cerco.passo == 2 and s.cerco.tempo == 0.0, "Noite 1, antes das 3: com tudo errado, ela não passa do poste")
	corre(s, s.hora_s("03:00") - s.t + 25.0)
	ok(s.cerco.passo == 5, "e depois das 3 ela vem")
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
	for i in 5:
		s.nasce(D.por_id[ids[i]], D.por_id[ids[i]].comodo)
	corre(s, 10.0)
	ok(s.cerco.passo == 5, "com a casa cheia de coisa errada, no vidro")


func _lavadores() -> void:
	var s := limpo(1)
	s.nasce(D.por_id["vo_abajur"], "vo")
	ok(s.reportar("luz", "vo") == "", "chamado aceito")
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
			s.reportar("luz", c)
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


func _relatorio() -> void:
	var s := limpo(1)
	ok(s.reportar("luz", "guarita") == "guarita", "guarita não se atende")
	s.reportar("luz", "sala")
	ok(s.reportar("luz", "sala") == "repetido", "não repete chamado igual")
	s.reportar("movimento", "sala")
	s.reportar("sumico", "sala")
	s.reportar("abertura", "sala")
	ok(s.reportar("luz", "frente") == "fila", "fila de até 3")
	var ev := corre(s, 60.0)
	ok(s.erros >= 2 and ev.any(func(e): return e.e == "bloqueio"), "dois erros em 60 s bloqueiam a linha")
	s = limpo(1)
	s.nasce(D.por_id["sala_radio"], "sala")
	s.nasce(D.por_id["sala_luz_respira"], "sala")
	s.nasce(D.por_id["sala_croche"], "sala")
	s.reportar("luz", "sala")
	corre(s, 20.0)
	ok(s.resolvidas == 2 and s.na_sala("sala").size() == 1, "um chamado limpa todas as do tipo, as outras ficam")


func _semente() -> void:
	var a := Robo.joga(D, 2, "medio", 77)
	var b := Robo.joga(D, 2, "medio", 77)
	ok(JSON.stringify(a.nota) == JSON.stringify(b.nota) and a.t == b.t, "a mesma semente dá a mesma noite")
	var c := Robo.joga(D, 2, "medio", 78)
	ok(JSON.stringify(a.nota) != JSON.stringify(c.nota) or a.t != c.t, "outra semente, outra noite")


## O sorteio da noite: o que é obrigatório vem sempre, tudo dentro da hora permitida, sem amontoar, e cada noite sai diferente.
## Duas vozes ao mesmo tempo ninguém entende: a conversa do Ademar espera a visita ir embora. E quem conta a saída vem sempre, na primeira vez.
func _vozes_e_visitas() -> void:
	var junto := 0
	var conversas := 0
	var onze := 0
	for sem in 120:
		for n in [1, 2, 3]:
			var l: Array = NightSim.new().inicia(D, n, 7000 + sem).roteiro.pend
			var vi := l.filter(func(q): return q.ev.acao == "visita")
			for c in l.filter(func(q): return q.ev.grupo == "conversa"):
				conversas += 1
				if vi.any(func(v): return c.t >= v.t and c.t < v.t + 35.0):
					junto += 1
			if n == 3 and vi.any(func(v): return v.ev.id == "onze"):
				onze += 1
	ok(junto <= conversas * 0.02, "conversa em cima de visita: %d de %d" % [junto, conversas])
	ok(onze == 120, "na primeira partida, a Onze sempre vem na Noite 3 (%d de 120)" % onze)


func _agenda() -> void:
	const Q := 200
	for n in [1, 2, 3]:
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
		var parecidas := 0.0
		for i in range(1, Q):
			var a: Array = listas[i]
			var b: Array = listas[i - 1]
			var sorteados := func(x): return x.filter(func(id): return not D.eventos.any(func(e): return e.id == id and e.get("sempre", false)))
			var sa: Array = sorteados.call(a)
			var sb: Array = sorteados.call(b)
			var comum := sa.filter(func(x): return sb.has(x)).size()
			parecidas += float(comum) / maxf(1.0, sa.size() + sb.size() - comum)
		parecidas /= Q - 1
		ok(parecidas < 0.45, "noite %d: duas noites seguidas têm %.0f%% dos sorteados em comum" % [n, parecidas * 100.0])
		var presos := []
		for id in saiu:                                             # hora fixa só para o que é de hora marcada na história
			var e: Dictionary = D.eventos.filter(func(x): return x.id == id)[0]
			var h: Array = saiu[id]
			if h.size() >= 20 and not (id in ["olha", "escolha"]) and e.grupo != "hora333" and h.max() - h.min() < 40.0:
				presos.append(id)
		ok(presos.is_empty(), "noite %d: nada cai sempre na mesma hora %s" % [n, presos])
		var pool := D.eventos.filter(func(e): return e.noites.any(func(k): return int(k) == n)).size()
		ok(saiu.size() >= pool - 1, "noite %d: a lista inteira pode sair (%d de %d; até %d numa noite)" % [n, saiu.size(), pool, teto_s])


## Quem joga de novo: o vizinho, a cadeira que ensina a câmera fantasma e o recado deixam de vir à força, e o Ademar conta primeiro o que ainda não contou.
func _ja_vividos() -> void:
	const Q := 150
	var ouvidas := ["h_agentes", "h_veu", "h_nome"]
	var vem := {"nelson_1": 0, "cadeira_1": 0, "celia_1": 0}
	var visita := 0
	var repetiu := 0
	for sem in Q:
		var s := sim(1, 9000 + sem, {"ja": vem.keys() + ouvidas})
		var ids: Array = s.roteiro.pend.map(func(p): return p.ev.id)
		for k in vem:
			vem[k] += int(ids.has(k))
		visita += int(s.roteiro.pend.any(func(p): return p.ev.acao == "visita"))
		repetiu += int(ids.any(func(i): return ouvidas.has(i)))
	ok(vem.values().all(func(q): return q > 5 and q < Q * 0.85), "quem já viveu não vem mais à força, só no sorteio: %s de %d" % [vem, Q])
	ok(visita == Q, "e alguém sempre aparece no portão")
	ok(repetiu == 0, "conversa já ouvida só volta quando acabam as novas")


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
		ok(s.acabou == ("transferencia" if n == 3 else "sol"), "noite %d termina (%s, %.0f s)" % [n, s.acabou, s.t])
		var falta := []
		for p in marcados:
			if p.ev.get("sempre", false) and p.ev.has("anomalia") and not ev.any(func(q): return q.e == "nasceu" and q.id == p.ev.anomalia):
				falta.append(p.ev.anomalia)
		ok(falta.is_empty(), "noite %d: tudo o que é da história aconteceu %s" % [n, falta])
		var feitos := marcados.filter(func(p): return s.roteiro.feitos.has(p.ev.id)).size()
		ok(feitos >= marcados.size() * 0.8, "noite %d: %d dos %d eventos sorteados aconteceram" % [n, feitos, marcados.size()])
		var nasc := ev.filter(func(q): return q.e == "nasceu" and not q.falsa).size()
		ok(nasc >= [0, 7, 12, 16][n], "noite %d: %d anomalias" % [n, nasc])
		for p in marcados:
			if p.ev.has("corpo") and s.roteiro.feitos.has(p.ev.id) and p.ev.get("sempre", false):
				ok(ev.any(func(q): return q.e == "nasceu" and q.id == p.ev.corpo), "noite %d: %s, e a casa fica com ele" % [n, p.ev.id])
		if marcados.any(func(p): return p.ev.acao == "trava_relogio"):
			ok(ev.any(func(x): return x.e == "trava_relogio") and ev.any(func(x): return x.e == "destrava_relogio"), "noite %d: o relógio trava e volta" % n)
		if n == 3:
			for q in ["casa_acorda", "escolha", "ela_sai", "ela_andou"]:
				ok(ev.any(func(x): return x.e == q), "noite 3: " + q)
			ok(s.quinto, "noite 3: são cinco na van")


## Segura a noite para o teste chegar ao fim: ninguém no vidro.
func _salva(s: NightSim) -> void:
	s.cerco.tempo = 0.0


func _finais() -> void:
	var s := sim(3, 9)
	while s.t_escolha == INF and s.acabou == "":
		s.tick()
		_salva(s)
	ok(s.relogio().begins_with("05:59"), "a escolha começa às 05:59 (%s)" % s.relogio())
	ok(not s.desligar_tudo(), "sem as 12, a chave está lacrada")
	s.tem_doze = true
	ok(s.desligar_tudo() and s.acabou == "olhos", "com as 12, Olhos Fechados")
	s = sim(3, 9)
	while s.t_escolha == INF and s.acabou == "":
		s.tick()
		_salva(s)
	s.olhar("guarita")
	ok(s.reportar("presenca", "guarita") == "" and s.acabou == "lavado", "reportar a própria guarita: Lavado")
	s = sim(3, 9)
	while s.acabou == "":
		s.tick()
		_salva(s)
	ok(s.acabou == "transferencia" and s.t - s.t_escolha >= 24.0, "sem escolher: Transferência (minuto final de %.0f s)" % (s.t - s.t_escolha))
	s = sim(1, 3)
	while s.acabou == "":
		s.tick()
	ok(s.acabou == "contaminado", "quem não joga perde (noite 1, %s)" % s.relogio())
