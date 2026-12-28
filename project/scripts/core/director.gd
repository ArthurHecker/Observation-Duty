class_name Director
extends RefCounted
## Decide o que nasce, onde e quando. Tudo sai da semente.

var prox := 0.0
var usadas := {}
var vistos := {}                           # cômodos que você já olhou nesta noite: no começo, só eles podem mudar
var reservados := {}                       # lugares que um evento marcado ainda vai usar: "comodo/lugar" → quantos
var prox_aluc := INF
var vivos: Array = []                      # horas (s) das anomalias que acontecem enquanto você olha
var armado := {}                           # a próxima delas, já escolhida: {def, comodo, em}. O tempo até "em" é para a imagem carregar
const ARMA := 1.6
const AO_VIVO := ["movimento", "abertura", "luz", "sumico", "marca", "aparelho", "sangue"]
var pressa := 1.0
var ate := INF
var pesos := {}                            # o que já apareceu nas noites jogadas sai bem menos: id → peso (Profile.pesos). O que nunca veio pesa 1
var ritmo := 1.0                           # cada noite tem o seu, um pouco mais depressa ou mais devagar
var regra: RegraNoite                      # a regra de hoje pode puxar o sorteio para um cômodo ou para um tipo
var ondas: Array = []                      # [[de, até]]: minutos em que muita coisa muda quase ao mesmo tempo


func inicia(s: NightSim, vistas := {}) -> void:
	pesos = vistas
	regra = s.regra
	ritmo = s.rnd.randf_range(s.cfg.ritmo[0], s.cfg.ritmo[1])
	prox = s.rnd.randf_range(s.cfg.calma[0], s.cfg.calma[1])
	var o: Dictionary = s.cfg.ondas
	var quantas := s.rnd.randi_range(int(o.quantas[0]), int(o.quantas[1]))
	var de := s.hora_s(o.de)
	for i in quantas:
		var m := lerpf(de, s.dura - 100.0, (i + s.rnd.randf_range(0.15, 0.85)) / quantas)
		ondas.append([m, m + s.rnd.randf_range(o.dura[0], o.dura[1])])
	var q := s.rnd.randi_range(int(s.cfg.ao_vivo[0]), int(s.cfg.ao_vivo[1]))
	for i in q:
		vivos.append(s.dura * lerpf(float(s.cfg.vivo_de), 0.9, (i + s.rnd.randf_range(0.2, 0.8)) / q))
	ate = s.dura - 35.0


func peso(id: String) -> float:
	return float(pesos.get(id, 1.0))


func novo(id: String) -> bool:
	return not pesos.has(id)


func em_onda(s: NightSim) -> bool:
	return ondas.any(func(o): return s.t >= o[0] and s.t < o[1])


func respira(s: NightSim) -> void:
	if not em_onda(s):
		prox = maxf(prox, s.t + s.rnd.randf_range(s.cfg.respiro[0], s.cfg.respiro[1]))


func passo(s: NightSim) -> void:
	if decorando(s) and s.lado == "monitor" and s.t - s.t_cam >= 2.0:
		vistos[s.camera] = true
	if s.tutorial > 0 or s.t >= s.t_escolha:
		return
	var vazio := float(s.cfg.vazio)                               # a casa não fica quieta mais do que isto, nem no fim da noite
	if prox < INF and s.dura - s.mexeu > vazio and s.t >= minf(s.mexeu + vazio, ate) - 5.0:
		prox = minf(prox, s.t + 4.0)
	for o in ondas:
		if o.size() == 2 and s.t >= o[0]:                          # começou uma onda: não espera a próxima hora marcada
			o.append(true)
			prox = minf(prox, s.t + s.rnd.randf_range(1.0, 4.0))
			s.avisa("onda", {"dura": o[1] - o[0]})
	if s.t >= prox and s.t < ate:
		if s.contam() < s.max_ativas():
			var a := _sorteia(s)
			if not a.is_empty():
				s.nasce(a.def, a.comodo)
			prox = s.t + (_intervalo(s) if not a.is_empty() or not decorando(s) else 3.0)
		else:
			prox = s.t + 4.0
	_na_sua_frente(s)
	_alucina(s)


## O que muda com a câmera aberta, na frente de quem olha. Nem tudo serve: gente que surge do nada seria só um susto.
func _na_sua_frente(s: NightSim) -> void:
	if not armado.is_empty():
		if s.t < armado.em:
			return
		var a := armado
		armado = {}
		var c := candidatas(s, func(d): return d.id == a.def.id, a.comodo, true)
		if not c.is_empty():
			s.nasce(a.def, a.comodo, {"ao_vivo": s.vendo(a.comodo)})
		return
	if vivos.is_empty() or s.t < vivos[0] or s.t >= ate or s.lado != "monitor" or s.t - s.t_cam < 1.5 or s.contam() >= s.max_ativas():
		return
	var l := candidatas(s, func(d): return d.vivo or (d.grav != "S" and d.tipo in AO_VIVO and not d.has("ferramenta") and not d.has("evidencia")), s.camera, true)
	if not l.is_empty():
		vivos.pop_front()
		var k: Dictionary = _tira(s, l, l.map(func(x): return _peso(x) * (4.0 if x.def.vivo or s.db.visuais.get(x.def.id, {}).get("tipo", "") == "sequencia" else 1.0)))
		armado = {"def": k.def, "comodo": k.comodo, "em": s.t + ARMA}


func _intervalo(s: NightSim) -> float:
	var v := s.intervalo()
	var x := s.rnd.randf_range(v[0], v[1]) * pressa * ritmo * s.efe.x("intervalo") * (float(s.cfg.ondas.x) if em_onda(s) else 1.0)
	if s.sem_ajuste:
		return x
	var a := float(s.cfg.ajuste)
	if s.contam() >= 3:
		return x * (1.0 + a)
	if s.contam() == 0:
		return x * (1.0 - a)
	return x


## Começo da noite: ninguém mostra como o cômodo era, então o que você ainda não viu não muda.
func decorando(s: NightSim) -> bool:
	return s.t < float(s.cfg.decora)


## Todas as anomalias que cabem agora.
func candidatas(s: NightSim, filtro := Callable(), so_em := "", olhando := false) -> Array:
	var out := []
	for d in s.db.anomalias:
		if usadas.has(d.id) or d.get("especial", false) or not s.na_noite(d) or d.get("so_evento", []).has(float(s.noite)) or not s.cabe(d) or not s.db.tem_visual(d.id):
			continue
		if d.has("depois") and s.t < s.hora_s(d.depois):
			continue
		if not s.tem_com_que_ver(d):                               # nenhum fantasma antes da câmera que o mostra
			continue
		if s.cobertura > 0 and d.has("evidencia"):                   # as provas da história são das suas noites
			continue
		if filtro.is_valid() and not filtro.call(d):
			continue
		for c in (d.comodos if d.comodo == "*" else [d.comodo]):
			if (so_em != "" and c != so_em) or not s.cameras.has(c) or (not olhando and s.vendo(c)) or s.lavadores.limpando(c):
				continue
			if s.na_sala(c).filter(func(a): return a.id != NightSim.FORA).size() >= s.por_comodo() or s.ela.visivel_em(s) == c or (d.comodo == "*" and not s.db.tem_visual(d.id, c)):
				continue
			var livre := true
			for l in d.lugar:
				if s.ocupado(c, l) or reservados.get(c + "/" + l, 0) > 0:
					livre = false
			if livre and Portas.livre(s, d):
				out.append({"def": d, "comodo": c})
	return out


func _sorteia(s: NightSim) -> Dictionary:
	var g := "O"
	var x := s.rnd.randf()
	if x < float(s.cfg.mistura[0]):
		g = "S"
	elif x < float(s.cfg.mistura[0]) + float(s.cfg.mistura[1]):
		g = "M"
	var todas := candidatas(s)
	if decorando(s):
		todas = todas.filter(func(k): return Portas.toma(k.def, k.comodo).all(func(x): return vistos.has(x[0])))
	if todas.is_empty():
		return {}
	# a hora diz com que força a casa se mostra: só coisa leve no começo da primeira noite, cada vez mais medonha até o fim
	var p := s.forcas(s.t)
	var tem := [1, 2, 3].filter(func(f): return float(p[f - 1]) > 0.0 and todas.any(func(k): return int(k.def.forca) == f))
	var f: int = _tira(s, tem, tem.map(func(q): return float(p[q - 1])))
	todas = todas.filter(func(k): return int(k.def.forca) == f)
	var c := todas.filter(func(k): return k.def.grav == g) if f < 3 else todas      # das medonhas poucas são sutis: escolher pela gravidade traria sempre as mesmas
	if c.is_empty():
		c = todas
	# primeiro o cômodo, depois a anomalia: assim cada câmera tem a mesma chance
	var salas := {}
	for k in c:
		salas[k.comodo] = maxf(salas.get(k.comodo, 0.0), _peso(k))
	var sala: String = _tira(s, salas.keys(), salas.values())
	c = c.filter(func(k): return k.comodo == sala)
	return _tira(s, c, c.map(_peso))


func _peso(k: Dictionary) -> float:
	return peso(k.def.id) * regra.puxa(k.def, k.comodo) * (0.35 if k.def.comodo == "*" else 1.0)      # as da imagem concorrem em todos os cômodos


## Uma destas, pela força que vale a esta hora: a luz que volta e o sinal que cai também trazem o que é da hora.
func escolhe(s: NightSim, l: Array) -> Dictionary:
	var p := s.forcas(s.t)
	var ha := [0, 0, 0]
	for k in l:
		ha[int(k.def.forca) - 1] += 1
	return _tira(s, l, l.map(func(k): return float(p[int(k.def.forca) - 1]) / ha[int(k.def.forca) - 1] * peso(k.def.id)))


## Um da lista, com o peso de cada um.
func _tira(s: NightSim, l: Array, pesos: Array) -> Variant:
	var x := s.rnd.randf() * float(pesos.reduce(func(a, b): return a + b, 0.0))
	for i in l.size():
		x -= float(pesos[i])
		if x < 0.0:
			return l[i]
	return l[-1]


func _alucina(s: NightSim) -> void:
	var forte := s.t < s.guarita.delirio_ate
	if s.cerco.passo < int(s.cfg.alucinacao) and not forte and not s.efe.tem("delira"):      # sem dormir, vem mesmo com Ela longe
		prox_aluc = INF
		return
	if prox_aluc == INF:
		prox_aluc = s.t + (3.0 if forte else s.rnd.randf_range(6.0, 20.0))
	if s.t < prox_aluc or s.evento_em_curso():
		return
	prox_aluc = s.t + (s.rnd.randf_range(8.0, 12.0) if forte else s.rnd.randf_range(45.0, 70.0) * s.efe.x("aluc"))
	var c := candidatas(s, func(d): return not d.has("evidencia") and not d.has("ferramenta") and not d.tipo in ["interferencia", "invasor", "luz", "aparelho"])      # a prova é a telinha, que nunca mostra o que é da sua cabeça: tem de ser coisa que se veja nela
	var feias := c.filter(func(k): return int(k.def.forca) > 1)      # no começo da noite 1 nada feio vale ainda: a cabeça ruim inventa uma cadeira fora do lugar
	c = feias if not feias.is_empty() else c
	if not c.is_empty():
		var k: Dictionary = c[s.rnd.randi_range(0, c.size() - 1)]
		s.nasce(k.def, k.comodo, {"falsa": true, "fim": s.t + 20.0})
