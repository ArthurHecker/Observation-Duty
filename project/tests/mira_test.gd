extends Node
## Reportar é apontar um lugar da imagem: o que o alfinete acha, o que o laudo responde, a câmera que sai do ar, a visita na CAM 0. E encarar: quem
## percebe o olhar, as fases, a morte, desviar a tempo (core/mira.gd, core/encara.gd). Sem janela.
## so=errado,dois roda só esses grupos (os nomes estão em _ready).

const FALSA := "gua_visita_moca"           # a imagem de uma visita que não é gente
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
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.olhar("guarita")                                             # ninguém é encarado sem querer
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


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	if not D.regioes.guarita.has(FALSA):                           # enquanto a arte dela não chega: em pé, no lado esquerdo da porta
		D.regioes.guarita[FALSA] = {"*": [0.2656, 0.5833, "00000000".repeat(6) + "00c00000".repeat(9) + "00000000".repeat(3)]}
	var so: Array = []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_grades, _certo, _errado, _dois, _repetido, _ladrao, _chegou_perto, _dela, _da_cabeca, _fora_do_ar, _visita, _fases, _desvia, _gente_viva, _quem_percebe]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			f.call()
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


# ── achar coisas para o teste nos dados, sem depender de uma imagem só ──
## As aparições deste cômodo que têm lugar medido na imagem desta noite e nascem sozinhas.
func _com_lugar(c: String, n: int) -> Array:
	return D.anomalias.filter(func(d): return d.comodo == c and d.noites.has(float(n)) and not d.get("especial", false) and d.tipo != "invasor" and not d.has("viz") and not Mira.onde(D, c, d.id, n).is_empty())


## Duas que cabem juntas no cômodo, cada uma no seu lugar: o alfinete de uma não toca a outra.
func _par(c: String, n: int) -> Array:
	var l := _com_lugar(c, n)
	for a in l:
		for b in l:
			if a.id != b.id and not NightSim.cruza(a, b) and not Mira.toca(D, c, b.id, n, Mira.centro(D, c, a.id, n)) and not Mira.toca(D, c, a.id, n, Mira.centro(D, c, b.id, n)):
				return [a, b]
	return []


# ── o alfinete ──
## O lugar medido de cada imagem: o melhor ponto dela sempre a toca, em todas as noites, e o alfinete não cobre a câmera inteira.
func _grades() -> void:
	var quantas := 0
	var ruim := []
	var inteira := []
	for c in D.regioes:
		for img in D.regioes[c]:
			for n in [1, 2, 3]:
				var r := Mira.onde(D, c, img, n)
				if r.is_empty():
					continue
				quantas += 1
				var certo: bool = r[2].length() == 144 and r[0] > 0.0 and r[0] < 1.0 and r[1] > 0.0 and r[1] < 1.0 and Mira.toca(D, c, img, n, Mira.centro(D, c, img, n))
				if r.size() > 3:
					certo = certo and r[3].length() == 144 and Mira.toca(D, c, img, n, Robo.ponto(D, c, img, n, true), true)
				if not certo:
					ruim.append("%s/%s noite %d" % [c, img, n])
				if Robo.longe(D, c, [img], n).x < 0.0:
					inteira.append(img)
	ok(quantas > 600 and ruim.is_empty(), "o melhor ponto de cada imagem a toca (%d medidas) %s" % [quantas, ruim.slice(0, 5)])
	ok(inteira.size() < quantas * 0.02, "e quase nenhuma toma a câmera inteira %s" % [inteira.slice(0, 5)])
	var fora := []
	for n in [1, 2, 3]:                                            # o centro serve para a própria simulação, com a coisa lá
		var s := limpo(n)
		for d in D.anomalias:
			if not s.cameras.has(d.comodo) or d.tipo == "invasor" or not d.noites.has(float(n)):
				continue
			s.ativas.clear()
			var a := s.nasce(d, d.comodo)
			if not Mira.em(s, d.comodo, Robo.onde(s, a)).n.has(a.n):
				fora.append("%s noite %d" % [d.id, n])
	ok(fora.is_empty(), "todas as aparições podem ser apontadas %s" % [fora.slice(0, 5)])
	var g := Mira.onde(D, "sala", "sala_radio", 1)
	var p := Mira.centro(D, "sala", "sala_radio", 1)
	ok(g[2].length() == 144 and Mira.toca(D, "sala", "sala_radio", 1, p) and not Mira.toca(D, "sala", "sala_radio", 1, p + Vector2(-0.45, 0)), "o rádio da Sala: em cima dele sim, longe não")


## Em cima da coisa: a equipe tira, o laudo diz o que era, e a tela sabe qual alfinete acertou.
func _certo() -> void:
	for q in [[1, "cozinha"], [2, "sala"], [3, "porao"]]:
		var d: Dictionary = _com_lugar(q[1], q[0])[0]
		var s := limpo(q[0])
		var a := s.nasce(d, q[1])
		var p := Robo.onde(s, a)
		ok(s.reportar(q[1], p) == "", "noite %d, %s apontada: a Central aceita" % [q[0], d.id])
		var l := ate(s, "laudo")
		ok(l.certo and l.ids == [d.id] and l.pontos == [[p, true]] and s.laudos[-1].linha == "LAUDO_" + d.id, "a equipe acha, e o laudo diz o que era")
		ok(s.ativas.is_empty() and s.resolvidas == 1 and s.total == 1 and s.erros == 0 and s.limpas == [d.id] and s.nota().valor == 100.0, "ela sai da casa, sem erro")
	var s := limpo(1)                                               # luz e som não têm lugar: vale a imagem inteira
	s.nasce(D.por_id["frente_poste"], "frente")
	s.reportar("frente", Vector2(0.05, 0.95))
	ok(ate(s, "laudo").certo and s.erros == 0, "o que muda a imagem toda se aponta em qualquer lugar dela")


## No cômodo certo, mas longe da coisa: ela fica, e o laudo avisa que ali há algo. Onde não há nada, é chamado à toa.
func _errado() -> void:
	for n in [1, 2]:
		var d: Dictionary = _com_lugar("cozinha", n)[0]
		var s := limpo(n)
		var a := s.nasce(d, "cozinha")
		var p := Robo.longe(D, "cozinha", [d.id], n)
		s.reportar("cozinha", p)
		var l := ate(s, "laudo")
		ok(not l.certo and l.linha == "LAUDO_LUGAR_ERRADO" and l.pontos == [[p, false]] and l.ids.is_empty() and s.ativas.has(a) and s.resolvidas == 0, "noite %d, longe de %s: o laudo diz que o lugar é outro, e ela continua lá" % [n, d.id])
		ok(s.erros == n - 1, "na Noite 1 isso não conta erro; depois, conta" if n == 1 else "na Noite 2 já conta")
		s.reportar("cozinha", Robo.onde(s, a))
		ok(ate(s, "laudo").certo and s.ativas.is_empty(), "apontando de novo, no lugar certo, resolve")
	for n in [1, 2, 3]:
		var s := limpo(n)
		s.nasce(D.por_id["coz_geladeira"], "cozinha")
		s.reportar("corredor", Vector2(0.4, 0.6))
		var l := ate(s, "laudo")
		ok(not l.certo and l.linha.begins_with("LAUDO_NADA_") and s.erros == 1 and s.ativas.size() == 1, "noite %d, cômodo sem nada: nada encontrado, e conta erro" % n)


## Duas coisas no mesmo cômodo: um alfinete para cada, uma visita só. Um alfinete em cima das duas leva as duas.
func _dois() -> void:
	for c in ["sala", "cozinha", "vo"]:
		var par := _par(c, 2)
		var s := limpo(2)
		var a := s.nasce(par[0], c)
		var b := s.nasce(par[1], c)
		ok(s.reportar(c, Robo.onde(s, a)) == "" and s.reportar(c, Robo.onde(s, b)) == "", "%s: %s e %s, um alfinete para cada" % [c, a.id, b.id])
		var l := ate(s, "laudo")
		ok(l.ids == [a.id, b.id] and l.pontos.map(func(x): return x[1]) == [true, true] and s.ativas.is_empty() and s.resolvidas == 2 and s.erros == 0, "uma visita só, e as duas saem")
		s = limpo(2)
		a = s.nasce(par[0], c)
		b = s.nasce(par[1], c)
		s.reportar(c, Robo.onde(s, a))
		l = ate(s, "laudo")
		ok(l.ids == [a.id] and s.ativas == [b] and s.erros == 0, "só uma apontada: a outra fica")
	var s := limpo(2)
	s.nasce(D.por_id["sala_radio"], "sala")
	s.nasce(D.por_id["sala_luz_respira"], "sala")
	s.reportar("sala", Mira.centro(D, "sala", "sala_radio", 2))
	ok(ate(s, "laudo").certo and s.ativas.is_empty() and s.resolvidas == 2, "um alfinete leva tudo o que ele toca")
	var tempo := []                                                 # cada alfinete a mais dá trabalho
	for k in [1, 3]:
		s = limpo(2, 7)
		for i in k:
			s.reportar("sala", Vector2(0.2 + 0.25 * i, 0.5))
		tempo.append(ate(s, "lavadores_chegam").dur)
	ok(perto(tempo[1] - tempo[0], 2 * Lavadores.MAIS, 0.01), "cada alfinete a mais no cômodo leva %.0f s" % Lavadores.MAIS)
	s = limpo(2)                                                     # quem aponta com a equipe lá dentro aproveita a visita
	var par := _par("sala", 2)
	var a := s.nasce(par[0], "sala")
	var b := s.nasce(par[1], "sala")
	s.reportar("sala", Robo.onde(s, a))
	ate(s, "lavadores_chegam")
	s.reportar("sala", Robo.onde(s, b))
	ok(s.lavadores.fila.is_empty() and ate(s, "laudo").ids == [a.id, b.id], "com a equipe já no cômodo, o segundo alfinete entra na mesma visita")


## No mesmo ponto, um chamado de cada vez; e dois alfinetes na mesma coisa não são erro.
func _repetido() -> void:
	var s := limpo(2)
	var d: Dictionary = _com_lugar("cozinha", 2)[0]
	var a := s.nasce(d, "cozinha")
	var p := Robo.onde(s, a)
	s.reportar("cozinha", p)
	ok(s.reportar("cozinha", p) == "repetido", "no mesmo ponto, só um chamado")
	ate(s, "lavadores_chegam")
	ok(s.reportar("cozinha", p + Vector2(0, 0.05)) == "repetido", "nem com a equipe já lá")
	ate(s, "laudo")
	ok(s.reportar("cozinha", p) == "", "depois do laudo, pode de novo")
	s = limpo(2)
	s.nasce(D.por_id["coz_luz"], "cozinha")                          # vale a imagem inteira: os dois tocam
	s.reportar("cozinha", Vector2(0.2, 0.5))
	s.reportar("cozinha", Vector2(0.8, 0.5))
	var l := ate(s, "laudo")
	ok(l.certo and l.pontos.map(func(x): return x[1]) == [true, false] and l.linha == "LAUDO_PORTA_JA" and s.erros == 0 and s.resolvidas == 1, "dois alfinetes na mesma coisa: o segundo já a encontra resolvida, e não conta erro")


## Num ladrão, o alfinete chama a polícia sozinho. Se tocar mais alguma coisa, vem a equipe também. Os casos do roubo estão em regras_test.gd.
func _ladrao() -> void:
	var e: Dictionary = D.eventos.filter(func(x): return x.id == "roubo_facas")[0]
	var s := limpo(2)
	s.roteiro._chegam(s, e)
	corre(s, 5.0)
	var p := Robo.onde(s, s.na_sala("frente")[0])
	ok(Mira.em(s, "frente", p).gente and s.reportar("frente", p) == "", "alfinete no ladrão")
	var ev := s.tira_eventos()
	ok(ev.any(func(x): return x.e == "policia_chamada" and x.comodo == "frente") and perto(s.policia_em - s.t, 30.0, 0.01) and s.lavadores.fila.is_empty(), "a polícia vem em 30 s, e a equipe não sai da van")
	ok(s.reportar("frente", p) == "policia", "chamar outra vez não adianta")
	ok(s.reportar("sala", p) == "", "a Central continua atendendo o resto")
	ev = corre(s, 30.2)
	ok(ev.any(func(x): return x.e == "policia" and x.certo and x.ids == ["frente_bandidos"]) and s.roteiro.band.is_empty() and s.resolvidas == 1 and s.na_sala("frente").is_empty(), "e leva o ladrão")
	s = limpo(2)
	s.roteiro._chegam(s, e)
	var outra := {}                                                 # ele anda: espera passar na frente de alguma coisa que possa ter mudado
	for k in int(30.0 / NightSim.DT):
		s.tick()
		p = Ladroes.alvo(s, "frente")
		var l := D.anomalias.filter(func(d): return d.comodo == "frente" and d.tipo != "invasor" and d.noites.has(2.0) and not d.has("viz") and Mira.toca(D, "frente", d.id, 2, p)) if p.x > 0.0 else []
		if not l.is_empty():
			outra = l[0]
			break
	ok(not outra.is_empty(), "o ladrão passa na frente de %s" % outra.get("id", "nada"))
	s.nasce(outra, "frente")
	s.reportar("frente", p)
	ok(s.policia_em < INF and s.lavadores.fila.size() == 1, "ladrão e outra coisa no mesmo lugar: vêm os dois")
	corre(s, 40.0)
	ok(s.resolvidas == 2 and s.erros == 0 and s.ativas.is_empty(), "e resolvem os dois")


## Quem percebeu você e veio para perto da lente se aponta onde está agora, e não só onde estava.
func _chegou_perto() -> void:
	var provadas := 0
	var ruim := []
	for c in D.regioes:
		for img in D.regioes[c]:
			for n in [1, 2, 3]:
				var r := Mira.onde(D, c, img, n)
				if r.size() < 4 or not D.por_id.has(img) or not D.por_id[img].noites.has(float(n)) or not D.da_noite(n).cameras.has(c):
					continue
				var so_perto := Robo.quadros(r[3]).filter(func(q): return not Mira.toca(D, c, img, n, q))
				if so_perto.is_empty():
					continue
				provadas += 1
				var s := limpo(n)
				var a := s.nasce(D.por_id[img], c)
				var p: Vector2 = so_perto[so_perto.size() / 2]
				var antes: bool = Mira.em(s, c, p).n.has(a.n)
				a.fase = Encara.PERTO
				if antes or not Mira.em(s, c, p).n.has(a.n) or not Mira.em(s, c, Robo.onde(s, a)).n.has(a.n):
					ruim.append("%s/%s noite %d" % [c, img, n])
	ok(provadas >= 10 and ruim.is_empty(), "de perto ela ocupa outro lugar da imagem, e o alfinete a acha lá (%d) %s" % [provadas, ruim.slice(0, 4)])
	var s := limpo(2)
	s.nasce(D.por_id["coz_fant_rosa"], "cozinha")
	s.olhar("cozinha")
	s.liga("fant", true)
	while s.ativas[0].get("fase", 0) < Encara.PERTO and s.acabou == "":
		s.tick()
		s.bateria = 1.0
	s.olhar("guarita")
	corre(s, 30.0)
	ok(Encara.chegou(s.ativas[0]), "desviar o olhar não a manda embora: continua perto")
	s.reportar("cozinha", Robo.onde(s, s.ativas[0]))
	var l := ate(s, "laudo")
	ok(l.certo and l.ids == ["coz_fant_rosa"] and s.erros == 0 and s.ativas.is_empty(), "até alguém apontar para ela")


## Ela, na última noite: apontada fora do quarto, volta para ele. No quarto não se tira ninguém.
func _dela() -> void:
	var s := limpo(3)
	s.olhar("cozinha")
	s.ela.comeca(s)
	s.ela.comodo = "corredor"
	s.ela.sai = s.t + 500.0
	var p := Robo.onde_ela(s)
	ok(Mira.em(s, "corredor", p).ela and not Mira.em(s, "sala", p).ela, "o alfinete toca nela no Corredor")
	s.reportar("corredor", p)
	var l := ate(s, "laudo")
	ok(l.certo and l.ids == ["ela_anda"] and s.ela.comodo == "vo" and s.erros == 0 and s.resolvidas == 1, "a equipe a leva de volta para o quarto")
	s = limpo(3)
	s.olhar("cozinha")
	s.ela.comeca(s)
	s.ela.comodo = "corredor"
	s.ela.sai = s.t + 500.0
	var q := Robo.quadros(Mira.onde(D, "corredor", "ela_corredor", 3)[2]).filter(func(x): return Vector2(x.x - p.x, (x.y - p.y) * Mira.ASP).length() > Mira.RAIO)
	s.reportar("corredor", p)
	s.reportar("corredor", q[0])
	l = ate(s, "laudo")
	ok(l.certo and s.resolvidas == 1 and s.total == 1 and s.erros == 0 and l.pontos.all(func(x): return x[1]), "dois alfinetes nela: conta uma vez, e nenhum é erro")
	s = limpo(3)
	s.olhar("cozinha")
	s.ela.comeca(s)
	s.ela.comodo = "corredor"
	s.ela.sai = s.t + 500.0
	s.reportar("corredor", Robo.longe(D, "corredor", ["ela_corredor"], 3))
	l = ate(s, "laudo")
	ok(l.linha == "LAUDO_LUGAR_ERRADO" and s.ela.comodo == "corredor", "longe dela: o lugar é outro")
	for outra in ["", "cor_crucifixo"]:                              # ela saiu antes de a equipe chegar, com e sem outra coisa errada no cômodo
		s = limpo(3)
		s.olhar("cozinha")
		s.ela.comeca(s)
		s.ela.comodo = "corredor"
		s.ela.sai = s.t + 500.0
		s.reportar("corredor", p)
		if outra != "":                                             # nasce depois do alfinete: ele não a toca
			s.nasce(D.por_id[outra], "corredor")
		s.ela.comodo = "sala"
		var ch: Dictionary = s.lavadores.fila[0] if not s.lavadores.fila.is_empty() else s.lavadores.atuais[0]
		if outra != "" and Mira.toca(D, "corredor", outra, 3, ch.p):
			ok(false, "o teste precisa de uma coisa que o alfinete dela não toque")
		l = ate(s, "laudo")
		ok(not l.certo and l.linha == "LAUDO_ela_relance" and s.erros == 0 and s.resolvidas == 0 and s.ela.comodo == "sala", "apontada certo, e ela já não está: chão molhado, e não é erro" + (" (com outra coisa no cômodo)" if outra != "" else ""))


## O que é só da sua cabeça: a equipe não acha nada, e a coisa some.
func _da_cabeca() -> void:
	var s := limpo(2)
	var a := s.nasce(D.por_id["coz_geladeira"], "cozinha", {"falsa": true, "fim": 200.0})
	var p := Robo.onde(s, a)
	ok(Mira.em(s, "cozinha", p).n.is_empty(), "o alfinete não toca o que não existe")
	s.reportar("cozinha", p)
	var l := ate(s, "laudo")
	ok(not l.certo and l.linha.begins_with("LAUDO_NADA_") and s.erros == 1 and s.ativas.is_empty() and s.total == 0, "nada encontrado, conta erro, e ela some")


# ── a câmera que sai do ar ──
## Sem imagem até alguém reportar, apontando qualquer lugar dela.
func _fora_do_ar() -> void:
	var s := limpo(2)
	var a := s.nasce(D.por_id["sala_radio"], "sala")
	s.olhar("sala")
	s.apaga_camera("sala")
	ok(s.fora_do_ar("sala") and not s.sinal("sala") and not s.vendo("sala") and s.sinal("cozinha"), "a Sala sai do ar, e só ela")
	corre(s, 900.0)
	ok(s.fora_do_ar("sala") and s.contam() == 2, "quinze minutos depois, ainda: não volta sozinha, e conta como coisa errada na casa")
	s.apaga_camera("sala")
	s.apaga_camera("guarita")
	ok(s.ativas.size() == 2 and not s.fora_do_ar("guarita"), "não sai do ar duas vezes, e a CAM 0 nunca sai")
	var m := Mira.em(s, "sala", Robo.onde(s, a))
	ok(m.n.size() == 1 and not m.n.has(a.n), "sem imagem, o alfinete só pega a própria câmera")
	s.reportar("sala", Vector2(0.93, 0.07))
	var l := ate(s, "laudo")
	ok(l.certo and l.ids == [NightSim.FORA] and not s.fora_do_ar("sala") and s.sinal("sala") and s.erros == 0 and s.ativas == [a], "apontada em qualquer canto, volta; o que havia no cômodo continua lá")
	s = limpo(2)                                                      # o acontecimento da agenda
	for i in 3:
		s.roteiro._faz(s, {"id": "teste", "acao": "camera_fora"})
	var foras := s.ativas.filter(func(x): return x.id == NightSim.FORA).map(func(x): return x.comodo)
	ok(foras.size() == 3 and not foras.has("guarita") and foras.all(func(c): return foras.count(c) == 1), "o acontecimento escolhe uma câmera que ainda tem imagem %s" % [foras])
	var caiu := {}
	for sem in 30:
		var q := limpo(1, sem)
		q.roteiro._faz(q, {"id": "teste", "acao": "camera_fora"})
		caiu[q.ativas[0].comodo] = true
	ok(caiu.size() >= 5, "e cada noite sorteia a sua %s" % [caiu.keys()])


# ── quem toca o interfone ──
## Quem chega à guarita aparece na CAM 0. Se não é gente, dá para apontar.
func _visita() -> void:
	var s := limpo(2)
	s.guarita.chama_interfone(s, "moca")
	var p := Mira.centro(D, "guarita", FALSA, 2)
	ok(Mira.em(s, "guarita", p).visita == "moca", "ela está na CAM 0, e o alfinete a toca")
	s.reportar("guarita", p)
	var ev := corre(s, 24.0)
	var l: Array = ev.filter(func(x): return x.e == "laudo")
	ok(l.size() == 1 and l[0].certo and s.laudos[-1].linha == "LAUDO_VISITA_FALSA" and s.resolvidas == 1 and s.total == 1 and s.erros == 0, "a equipe a leva: conta como resolvida")
	ok(s.guarita.visita.is_empty() and ev.any(func(x): return x.e == "visita_fim" and x.decisao == "equipe" and not x.abriu) and s.quebrou.is_empty() and s.cerco.extras.is_empty(), "e ninguém abriu a porta")
	s = limpo(2)
	s.guarita.chama_interfone(s, "moca")
	var q := Robo.quadros(Mira.onde(D, "guarita", FALSA, 2)[2]).filter(func(x): return Vector2(x.x - p.x, (x.y - p.y) * Mira.ASP).length() > Mira.RAIO)
	s.reportar("guarita", p)
	ok(s.reportar("guarita", q[0]) == "" and Mira.em(s, "guarita", q[0]).visita == "moca", "outro alfinete, mais longe, na mesma visita")
	ate(s, "laudo")
	ok(s.resolvidas == 1 and s.total == 1 and s.erros == 0 and s.laudos.filter(func(x): return x.linha == "LAUDO_VISITA_FALSA").size() == 1, "conta uma vez só (%d de %d)" % [s.resolvidas, s.total])
	s = limpo(2)
	s.guarita.chama_interfone(s, "moca")
	s.reportar("guarita", Robo.longe(D, "guarita", [FALSA], 2))
	ok(ate(s, "laudo").certo == false and s.erros == 1 and s.resolvidas == 0, "longe dela, nada")
	s = limpo(2)                                                      # foi embora antes: quem apontou viu certo
	s.guarita.chama_interfone(s, "moca")
	corre(s, 20.0)
	s.reportar("guarita", p)
	ok(ate(s, "laudo").certo and s.erros == 0 and s.resolvidas == 1, "se ela for embora antes de a equipe chegar, vale do mesmo jeito")
	s = limpo(2)
	s.guarita.chama_interfone(s, "padeiro")
	s.reportar("guarita", p)
	l = [ate(s, "laudo")]
	ok(l[0].linha == "LAUDO_NAO_SAI" and s.erros == 0 and s.resolvidas == 0, "gente de verdade: não é caso para a equipe, e não conta erro")


# ── encarar ──
## Alguém que percebe o olhar, sem ferramenta, neste cômodo.
func _que_percebe(c: String, n: int) -> Dictionary:
	return D.anomalias.filter(func(d): return d.comodo == c and d.noites.has(float(n)) and Encara.percebe(d) == 1 and not d.has("ferramenta") and not d.has("evidencia"))[0]


## Olhar parado: mexe, chega perto, encosta na lente, e acabou. Os tempos são os de data/nights.json, e cada uma tem a sua pressa.
func _fases() -> void:
	for n in [1, 2, 3]:
		var s := limpo(n)
		var d := _que_percebe("sala", n)
		var a := s.nasce(d, "sala")
		s.olhar("sala")
		var tab: Array = s.cfg.encara.fases
		var t0 := s.t
		var quando := []
		var fim := {}
		while s.acabou == "" and s.t < 120.0:
			s.tick()
			for x in s.tira_eventos():
				if x.e == "encara":
					quando.append([int(x.fase), s.t - t0])
				elif x.e == "fim":
					fim = x
		var pressa: float = a.pressa
		ok(quando.map(func(x): return x[0]) == [1, 2, 3], "noite %d, %s: mexe, chega perto, encosta na lente" % [n, d.id])
		ok(quando.size() == 3 and [0, 1, 2].all(func(i): return perto(quando[i][1], float(tab[i]) / pressa, 0.3)) and pressa >= 0.85 and pressa <= 1.2, "nos segundos dela %s" % [quando.map(func(x): return snappedf(x[1], 0.1))])
		ok(fim.get("como", "") == "contaminado" and s.causa == "encarou" and s.quem_matou == d.id and perto(s.t - t0, float(tab[3]) / pressa, 0.3), "e quem insiste morre, em %.0f s" % (s.t - t0))
	var s := limpo(3)                                                 # Ela também
	s.ela.comeca(s)
	s.ela.comodo = "corredor"
	s.ela.sai = INF
	s.olhar("corredor")
	var ev := corre(s, 40.0)
	ok(ev.filter(func(x): return x.e == "encara").map(func(x): return [x.id, int(x.fase)]) == [["ela_anda", 1], ["ela_anda", 2], ["ela_anda", 3]] and s.acabou == "contaminado" and s.quem_matou == "ela_anda", "Ela, andando pela casa, também não aguenta ser encarada")


## Desviar o olhar salva. Quem só se mexeu volta ao que era; quem já chegou perto fica perto, e não morre ninguém.
func _desvia() -> void:
	var s := limpo(2)
	var a := s.nasce(_que_percebe("sala", 2), "sala")
	s.olhar("sala")
	while a.get("fase", 0) < Encara.MEXE:
		s.tick()
	ok(s.encara.olhando.get("n", 0) == a.n and int(s.encara.olhando.fase) == Encara.MEXE, "ela se mexe")
	s.olhar("cozinha")
	s.tick()
	ok(s.encara.olhando.is_empty(), "olhando para outra câmera, ninguém percebe você")
	corre(s, 25.0)
	ok(a.fase == Encara.LONGE and a.olho == 0.0, "e ela se acalma")
	s.olhar("sala")
	while a.fase < Encara.PERTO:
		s.tick()
	s.olhar("cozinha")
	corre(s, 300.0)
	ok(a.fase == Encara.PERTO and a.olho < float(s.cfg.encara.fases[1]), "mas quem chegou perto não volta para o lugar, nem cinco minutos depois")
	s.olhar("sala")
	while a.fase < Encara.LENTE:
		s.tick()
	s.olhar("cozinha")
	s.tick()
	ok(a.fase == Encara.PERTO and s.acabou == "", "da lente, ela só se afasta até onde estava")
	for i in 60:                                                      # quem olha de relance não morre
		s.olhar("sala" if i % 2 == 0 else "cozinha")
		corre(s, 4.0 if i % 2 == 0 else 9.0)
	ok(s.acabou == "", "olhar de relance não mata, por mais que se volte")
	s = limpo(2)
	a = s.nasce(_que_percebe("sala", 2), "sala")
	s.olhar("sala")
	corre(s, 5.0)
	var antes: float = a.olho
	s.virar("mesa")
	corre(s, 3.0)
	ok(a.olho < antes, "largar o monitor também é desviar")
	s.virar("monitor")
	s.nasce(D.por_id["sala_radio"], "sala")
	s.apaga_camera("sala")
	corre(s, 60.0)
	ok(a.olho == 0.0 and s.acabou == "", "e sem imagem não há quem encarar")


## Gente viva não atravessa a lente: arrebenta a câmera, que fica fora do ar até alguém reportar.
func _gente_viva() -> void:
	var s := limpo(2)
	var e: Dictionary = D.eventos.filter(func(x): return x.id == "roubo_facas")[0].duplicate(true)
	e.etapas[0][1] = 500.0                                            # este não sai dali
	s.roteiro._chegam(s, e)
	s.olhar("frente")
	var quebrou := {}
	while quebrou.is_empty() and s.t < 60.0:
		s.tick()
		for x in s.tira_eventos():
			if x.e == "nasceu" and x.id == NightSim.FORA:
				quebrou = x
	ok(quebrou.get("comodo", "") == "frente" and s.acabou == "" and s.causa == "" and s.fora_do_ar("frente"), "o ladrão encarado quebra a câmera, e ninguém morre")
	ok(s.ativas.any(func(a): return a.id == NightSim.FORA and a.quebrou) and s.ativas.any(func(a): return a.tipo == "invasor"), "e ele continua lá")
	s.reportar("frente")
	ok(ate(s, "laudo").certo and not s.fora_do_ar("frente"), "reportada, a câmera volta")


## Só percebe quem está à vista: fantasma, com a câmera fantasma; o que é da sua cabeça, sem o infravermelho; coisa parada, nunca.
func _quem_percebe() -> void:
	var olha := func(id: String, op: Dictionary, f: String) -> NightSim:
		var s := limpo(3)
		var d: Dictionary = D.por_id[id]
		s.nasce(d, d.comodo, op)
		s.olhar(d.comodo)
		if f != "":
			s.liga(f, true)
		for i in 600:
			s.tick()
			s.bateria = 1.0
			if s.acabou != "":
				break
		return s
	ok(olha.call("coz_fant_rosa", {}, "").acabou == "" and olha.call("coz_fant_rosa", {}, "fant").quem_matou == "coz_fant_rosa", "fantasma só percebe quem o vê pela câmera dele")
	var id: String = _que_percebe("sala", 3).id
	ok(olha.call(id, {"falsa": true}, "").quem_matou == id and olha.call(id, {"falsa": true}, "ir").acabou == "", "o que é da sua cabeça some no infravermelho, e ali não percebe nada")
	ok(olha.call("sala_radio", {}, "").acabou == "", "um rádio pode ser olhado a noite toda")
	var tipos := {}
	for d in D.anomalias:
		if Encara.percebe(d) > 0:
			tipos[d.tipo] = tipos.get(d.tipo, 0) + 1
	ok(D.anomalias.all(func(d): return (Encara.percebe(d) == 2) == (d.tipo == "invasor")), "gente viva é só quem entrou para roubar %s" % [tipos])
	for n in [1, 2, 3]:
		var f: Array = D.da_noite(n).encara.fases
		ok(f.size() == 4 and f[0] >= 6 and range(1, 4).all(func(i): return f[i] - f[i - 1] >= 4), "noite %d: dá tempo de ver que se mexeu e desviar %s" % [n, f])
