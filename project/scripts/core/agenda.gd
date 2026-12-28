class_name Agenda
extends RefCounted
## O que vai acontecer nesta noite, e quando. Tudo sorteado da semente: a lista de data/events.json diz o que pode vir, de que hora a que hora
## e com que chance; aqui se escolhe e se encaixa, sem amontoar. Só não entra em sorteio o que a noite não dispensa ("sempre"), e ainda assim a hora
## muda. O que já veio nas últimas noites jogadas pesa bem menos: duas noites nunca são iguais.

const TENTA := 90
const ESPALHA := 8                         # de tantas horas livres, fica a mais longe do resto: nem tudo junto, nem hora vazia
const CURTA := 100.0                       # janela de menos segundos do que isto: qualquer hora dela serve
const SO_NAS_SUAS := ["libera", "ela_sai", "escolha", "fala", "recado", "saem_cinco", "folha"]      # o que é da história não acontece no plantão curto
var _r := RandomNumberGenerator.new()


## Devolve [{ev, t, espera}] em ordem de hora.
func sorteia(s: NightSim) -> Array:
	_r.seed = hash("agenda/%d/%d/%d" % [s.semente, s.noite, s.cobertura])
	var vem := _escolhe(s)
	# os de janela mais curta escolhem a hora primeiro; quem depende de outro vem depois dele
	vem.sort_custom(func(a, b): return _largura(s, a) < _largura(s, b) if a.has("apos") == b.has("apos") else not a.has("apos"))
	var out: Array = []
	for e in vem:
		var q := _hora(s, e, out)
		if q >= 0.0:
			out.append({"ev": _pronto(s, e, q), "t": q, "espera": 0.0})
	out.sort_custom(func(a, b): return a.t < b.t)
	return out


func _janela(s: NightSim, e: Dictionary) -> Array:
	var j: Variant = e.get("noite", {}).get(str(s.noite), e.get("quando"))
	var de := s.hora_s(j[0])
	for id in Dados.imagens(e):                                    # nada vem antes de o tipo e a força dela valerem
		if not e.has("etapas"):
			de = maxf(de, s.desde(s.db.por_id[id]))
	if s.cobertura > 0:                                            # o turno começa no meio da noite: o que era para antes fica para já
		de = maxf(de, 25.0)
	if e.acao != "libera":                                         # fantasma só depois que a câmera que o mostra chegou
		for f in _precisa(s, e):
			de = maxf(de, _chega(s, f))
	return [de, s.hora_s(j[1])]


## As ferramentas sem as quais este acontecimento não se vê.
func _precisa(s: NightSim, e: Dictionary) -> Array:
	var r := [e.ferramenta] if e.has("ferramenta") else []
	for id in Dados.imagens(e):
		var d: Dictionary = s.db.por_id[id]
		var f: String = d.get("ferramenta", "fant" if d.tipo == "fantasma" else "")
		if f != "" and not r.has(f):
			r.append(f)
	return r


## A partir de que segundo você tem esta ferramenta. INF: nesta noite, nunca.
func _chega(s: NightSim, f: String) -> float:
	if s.ferramentas.has(f):
		return 0.0
	for e in s.db.eventos:
		if e.acao == "libera" and e.get("ferramenta", "") == f and _na_noite(s, e):
			return s.hora_s(e.get("noite", {}).get(str(s.noite), e.quando)[1]) + 30.0
	return INF


func _largura(s: NightSim, e: Dictionary) -> float:
	var j := _janela(s, e)
	return j[1] - j[0]


func _na_noite(s: NightSim, e: Dictionary) -> bool:
	if s.cobertura > 0 and (e.acao in SO_NAS_SUAS or e.grupo in ["historia", "evidencia"] or (e.has("visita") and not s.db.visitantes[e.visita].get("cobre", true)) or s.hora_s(e.get("noite", {}).get(str(s.noite), e.get("quando"))[1]) < 40.0):
		return false
	return e.noites.any(func(n): return int(n) == s.noite)


func _escolhe(s: NightSim) -> Array:
	var pode := s.db.eventos.filter(func(e): return _na_noite(s, e) and s.db.pronto(e) and (e.acao == "libera" or _precisa(s, e).all(func(f): return _chega(s, f) < INF)))
	var certo := func(e): return e.get("sempre", false)
	var vem := pode.filter(certo)
	var grupos := {}
	for e in pode:
		if not certo.call(e):
			if not grupos.has(e.grupo):
				grupos[e.grupo] = []
			grupos[e.grupo].append(e)
	var quer: Dictionary = s.cfg.sorteio
	for g in quer:                                                 # de cada tipo de acontecimento, entre tantos e tantos
		var l: Array = grupos.get(g, []).duplicate()
		var n := _r.randi_range(int(quer[g][0]), int(quer[g][1]))
		while n > 0 and not l.is_empty():
			var novas := l.filter(func(x): return _nova(s, x)) if g in ["conversa", "historia", "evidencia"] else []      # nem o Ademar nem a casa repetem história enquanto tiverem outra, e a prova que falta vem antes da que você já tem
			var e: Dictionary = _tira(l if novas.is_empty() else novas, s)
			l.erase(e)
			if vem.any(func(x): return e.get("contra", []).has(x.id) or (e.has("anomalia") and x.get("anomalia", "") == e.anomalia)):
				continue
			vem.append(e)
			n -= 1
	return vem


func _nova(s: NightSim, e: Dictionary) -> bool:
	return not s.colhidas.has(e.get("evidencia", e.id)) if e.grupo == "evidencia" else s.director.novo(e.id)


func _tira(l: Array, s: NightSim) -> Dictionary:
	var peso := func(e): return float(e.get("peso", 1.0)) * s.director.peso(e.id)
	var x: float = _r.randf() * l.reduce(func(a, e): return a + peso.call(e), 0.0)
	for e in l:
		x -= peso.call(e)
		if x < 0.0:
			return e
	return l[-1]


## Um lugar livre na janela dele, longe do que já está marcado. Acontecimento grande pede folga dos outros grandes; sem lugar, a folga vai encolhendo.
func _hora(s: NightSim, e: Dictionary, ja: Array) -> float:
	var j := _janela(s, e)
	if e.has("apos"):
		for q in ja:
			if q.ev.get("id", "") == e.apos:
				j[0] = maxf(j[0], q.t + float(e.get("folga", 30.0)))
	if j[0] > j[1]:
		return -1.0
	var melhor := -1.0
	var longe := -1.0
	var livres := 0
	for i in TENTA:
		var aperto := 1.0 - 0.8 * float(i) / TENTA
		var q := _r.randf_range(j[0], j[1])
		if ja.all(func(x): return absf(x.t - q) >= (_folga(s, e, x.ev) if q < x.t else _folga(s, x.ev, e)) * aperto):
			var perto: float = ja.reduce(func(a, x): return minf(a, absf(x.t - q)), INF)
			if perto > longe:
				longe = perto
				melhor = q
			livres += 1
			if livres == ESPALHA or j[1] - j[0] < CURTA:
				break
	return melhor if livres > 0 else _r.randf_range(j[0], j[1])


## Quanto "b" tem de esperar depois de "a".
func _folga(s: NightSim, a: Dictionary, b: Dictionary) -> float:
	var g := float(s.cfg.folga.qualquer)
	if a.get("grande", false):
		g = float(a.ocupa) if b.get("grande", false) else minf(float(a.ocupa), float(s.cfg.folga.grande))
	if a.grupo != "" and a.grupo == b.grupo:
		g = maxf(g, float(s.cfg.folga.igual))
	if b.grupo == "conversa" and a.acao in ["visita", "bandidos", "voz_radio"]:      # duas vozes ao mesmo tempo e você não entende nenhuma
		g = maxf(g, float(a.dura) if a.acao == "voz_radio" else 45.0)
	return g


## O evento com o que ainda faltava sortear: por quanto tempo vale, se a regra 5 vale, quantos vêm.
func _pronto(s: NightSim, e: Dictionary, q: float) -> Dictionary:
	var x := e.duplicate(true)
	if x.has("dura_ate"):                                          # fica valendo por tantos segundos
		x["ate_s"] = q + float(x.dura_ate)
	for k in x:
		if x[k] is Dictionary and x[k].has("sorteia"):
			var l: Array = x[k].sorteia
			x[k] = l[_r.randi_range(0, l.size() - 1)]
	return x
