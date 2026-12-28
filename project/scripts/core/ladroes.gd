class_name Ladroes
extends RefCounted
## Quem entrou para roubar anda de verdade. Cada etapa do roubo (Roteiro.band) sorteia um plano: por onde cada homem entra, em que móveis para, o que
## revira e por onde sai. O plano é uma lista de trechos no tempo, e dele sai o lugar e o gesto de cada um em qualquer instante: é o que a câmera desenha e
## o que o alfinete toca. Por onde se pisa está em data/chao.json (medido nos móveis, tools/blender/chao_livre.py); o resto, em data/roubo.json.

const ANDA := 0.95                         # metros por segundo
const CORRE := 2.7
const CARREGA := 0.70                      # com a televisão nos braços
const GIRO := 0.32                         # o corpo leva isto para virar (s)
const MUDA := 0.35                         # e isto para passar de um gesto a outro
const ABRE := 1.9                          # a porta abrindo devagar
const MEDO := 2.6                          # ele percebe que não está sozinho; depois disso, a casa o pega
const SIRENE := 7.0                        # quando a sirene já se ouve: o tempo que eles têm para correr
const MEXE := 1.1                          # a gaveta saindo, a roupa voando: a bagunça aparece neste tempo
const VOLTAS := {"revira": 0.55, "mesa": 0.50, "pega": 0.42}      # por segundo
const TEMPO := {"revira": [5.0, 9.5], "mesa": [4.0, 7.0], "pega": [3.0, 5.0], "espia": [4.0, 7.0], "vigia": [5.0, 9.0]}
const PASSADA := {"anda": 1.5876, "corre": 2.4258, "carrega": 1.1401}      # metros por volta do movimento (data/ladrao.json): o pé não escorrega
static var _grades := {}
static var _rotas := {}


# ── o chão ──
static func _grade(db: Dados, c: String) -> AStarGrid2D:
	if not _grades.has(c):
		var g: Dictionary = db.chao[c]
		var a := AStarGrid2D.new()
		a.region = Rect2i(0, 0, int(g.n[0]), int(g.n[1]))
		a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		a.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		a.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		a.update()
		for j in int(g.n[1]):
			for i in int(g.n[0]):
				var k: String = g.livre[j][i]
				if k == "0":
					a.set_point_solid(Vector2i(i, j))
				elif k == "1":                                          # só passa de lado: melhor dar a volta
					a.set_point_weight_scale(Vector2i(i, j), 4.0)
		_grades[c] = a
	return _grades[c]


static func _canto(db: Dados, c: String) -> Vector2:
	var o: Array = db.chao[c].get("o", [0.0, 0.0])
	return Vector2(o[0], o[1])


static func _centro(db: Dados, c: String, k: Vector2i) -> Vector2:
	return _canto(db, c) + (Vector2(k) + Vector2(0.5, 0.5)) * float(db.chao[c].passo)


## O quadradinho onde se pisa mais perto deste ponto.
static func _cela(db: Dados, c: String, p: Vector2) -> Vector2i:
	var a := _grade(db, c)
	var q := (p - _canto(db, c)) / float(db.chao[c].passo) - Vector2(0.5, 0.5)
	var m := Vector2i(clampi(roundi(q.x), 0, a.region.size.x - 1), clampi(roundi(q.y), 0, a.region.size.y - 1))
	if not a.is_point_solid(m):
		return m
	var melhor := INF
	var r := m
	for j in a.region.size.y:
		for i in a.region.size.x:
			var d := Vector2(i, j).distance_squared_to(q)
			if d < melhor and not a.is_point_solid(Vector2i(i, j)):
				melhor = d
				r = Vector2i(i, j)
	return r


## Dá para ir reto de um quadradinho ao outro, sem espremer?
static func _reto(a: AStarGrid2D, de: Vector2i, para: Vector2i) -> bool:
	var n := maxi(1, ceili(Vector2(para - de).length() * 2.0))
	for i in n + 1:
		var q := Vector2(de).lerp(Vector2(para), float(i) / n)
		var k := Vector2i(roundi(q.x), roundi(q.y))
		if a.is_point_solid(k) or a.get_point_weight_scale(k) > 1.0:
			return false
	return true


## O caminho a pé entre dois pontos do cômodo, com as curvas arredondadas. Vazio: não dá para chegar.
static func rota(db: Dados, c: String, de: Vector2, para: Vector2) -> PackedVector2Array:
	var chave := "%s %.2f %.2f %.2f %.2f" % [c, de.x, de.y, para.x, para.y]
	if _rotas.has(chave):
		return _rotas[chave]
	if _rotas.size() > 400:
		_rotas.clear()
	var a := _grade(db, c)
	var ids := a.get_id_path(_cela(db, c, de), _cela(db, c, para))
	var l := PackedVector2Array()
	if not ids.is_empty():
		l.append(de)
		var i := 0
		while i < ids.size() - 1:
			var k := i + 1
			while k + 1 < ids.size() and _reto(a, ids[i], ids[k + 1]):
				k += 1
			if k < ids.size() - 1:
				l.append(_centro(db, c, ids[k]))
			i = k
		l.append(para)
	_rotas[chave] = _curva(l)
	return _rotas[chave]


static func _curva(l: PackedVector2Array) -> PackedVector2Array:
	if l.size() < 3:
		return l
	var r := PackedVector2Array([l[0]])
	for i in range(1, l.size() - 1):
		var a := l[i - 1]
		var m := l[i]
		var b := l[i + 1]
		var x := m.move_toward(a, minf(0.28, m.distance_to(a) * 0.5))
		var y := m.move_toward(b, minf(0.28, m.distance_to(b) * 0.5))
		for k in 5:
			var t := k / 4.0
			r.append(x.lerp(m, t).lerp(m.lerp(y, t), t))
	r.append(l[-1])
	return r


static func _anda(l: PackedVector2Array) -> float:
	var d := 0.0
	for i in l.size() - 1:
		d += l[i].distance_to(l[i + 1])
	return d


## A altura do chão ali: na Frente há degraus e alpendre.
static func chao(db: Dados, c: String, p: Vector2) -> float:
	var g: Dictionary = db.chao[c]
	if not g.has("z"):
		return 0.0
	var q := (p - _canto(db, c)) / float(g.passo) - Vector2(0.5, 0.5)
	var i := clampi(floori(q.x), 0, int(g.n[0]) - 2)
	var j := clampi(floori(q.y), 0, int(g.n[1]) - 2)
	var u := clampf(q.x - i, 0.0, 1.0)
	var v := clampf(q.y - j, 0.0, 1.0)
	return lerpf(lerpf(g.z[j][i], g.z[j][i + 1], u), lerpf(g.z[j + 1][i], g.z[j + 1][i + 1], u), v) * 0.01


# ── o plano de uma etapa ──
## Um homem e o que ele faz, trecho por trecho: {a, b (de quando até quando), c (gesto), u0, u1 (em que ponto do gesto), l, ac (o caminho e os metros
## andados), p, rz (parado), tv (já com ela nos braços)}.
class Homem:
	var t := 0.0
	var p := Vector2.ZERO
	var rz := 0.0
	var vel := 1.0
	var tv := false
	var l: Array = []

	func vai(pts: PackedVector2Array, v: float, gesto := "anda") -> void:
		if pts.size() < 2:
			return
		var ac := PackedFloat32Array([0.0])
		for i in pts.size() - 1:
			ac.append(ac[-1] + pts[i].distance_to(pts[i + 1]))
		if ac[-1] < 0.02:
			return
		var dura := ac[-1] / v + 0.3
		l.append({"a": t, "b": t + dura, "c": gesto, "u0": 0.0, "u1": ac[-1] / PASSADA[gesto], "l": pts, "ac": ac, "tv": tv})
		t += dura
		p = pts[-1]

	func fica(dura: float, gesto: String, u0: float, u1: float) -> void:
		if dura > 0.02:
			l.append({"a": t, "b": t + dura, "c": gesto, "u0": u0, "u1": u1, "p": p, "rz": rz, "tv": tv})
			t += dura

	func faz(que: String, giro: float, dura: float, r: RandomNumberGenerator) -> void:
		rz = giro
		match que:
			"revira":
				fica(0.9, "agacha", 0.0, 1.0)
				fica(dura - 1.7, "revira", 0.0, (dura - 1.7) * VOLTAS.revira)
				fica(0.8, "agacha", 1.0, 0.0)
			"mesa", "pega":
				fica(dura, que, 0.0, dura * VOLTAS[que])
			_:
				olha(dura, r)

	## Parado, a luz indo de um lado para o outro.
	func olha(dura: float, r: RandomNumberGenerator) -> void:
		var u := 0.5
		while dura > 0.05:
			var d := minf(dura, r.randf_range(1.3, 2.4))
			if dura - d < 0.8:
				d = dura
			var x := 0.5 if d == dura else (r.randf_range(0.0, 0.25) if u >= 0.5 else r.randf_range(0.75, 1.0))
			fica(d, "olha", u, x)
			u = x
			dura -= d


## Os pontos de uma passagem, de fora para dentro: por ali se entra; ao contrário, se sai. "lado": o cômodo vizinho, ou "*".
static func _passagem(db: Dados, c: String, lado: String) -> PackedVector2Array:
	var pt: Dictionary = db.chao[c].portas
	var k := lado if pt.has(lado) else "*"
	var l := PackedVector2Array()
	for q in db.roubo.fora.get(c, {}).get(k, []):
		l.append(Vector2(q[0], q[1]))
	l.append(Vector2(pt[k][0], pt[k][1]))
	return l


static func _ao_contrario(l: PackedVector2Array) -> PackedVector2Array:
	var r := l.duplicate()
	r.reverse()
	return r


## A porta que separa dois cômodos e que uma câmera mostra.
static func porta_entre(db: Dados, a: String, b: String) -> String:
	for p in db.portas:
		if db.portas[p].has(a) and db.portas[p].has(b):
			return p
	return ""


## de, para: de que cômodo vieram e para qual vão ("": é a última etapa, e daqui não saem). abertas: portas que já ficaram abertas.
static func plano(db: Dados, id: String, de: String, para: String, dura: float, quantos: int, semente: int, abertas := {}) -> Dictionary:
	var c: String = db.por_id[id].comodo
	var ce: Dictionary = db.roubo.cenas.get(id, {})
	var r := RandomNumberGenerator.new()
	r.seed = semente
	var pl := {"id": id, "c": c, "dura": dura, "mexe": INF, "porta": "", "abre": INF, "quem": [], "volta": ce.get("volta", de)}
	if not db.chao.has(c):
		return pl
	var porta := porta_entre(db, c, para) if para != "" else ""
	if porta != "" and not abertas.has(porta):
		pl.porta = porta
	var entra: Array = ce.get("entra", [de]).duplicate()
	if entra.size() > 1 and r.randf() < 0.5:
		entra.reverse()
	pl.volta = entra[0]
	var paradas: Array = db.chao[c].pontos.duplicate()
	for i in range(paradas.size() - 1, 0, -1):                     # sorteio de verdade: o do Array não obedece à semente
		var k := r.randi_range(0, i)
		var x: Variant = paradas[i]
		paradas[i] = paradas[k]
		paradas[k] = x
	for k in quantos:
		var h := Homem.new()
		h.vel = ANDA * r.randf_range(0.92, 1.08)
		h.t = 0.0 if k == 0 else r.randf_range(1.6, 2.8)
		var por := _passagem(db, c, entra[k % entra.size()])
		h.p = por[0]
		if por.size() > 1:
			h.vai(por, h.vel)
		_enche(db, c, ce, h, pl, paradas, k, quantos, para, r)
		pl.quem.append(h.l)
	return pl


## Enche o tempo de um homem: as paradas dele, a última obrigação (a fechadura, a televisão) e a saída.
static func _enche(db: Dados, c: String, ce: Dictionary, h: Homem, pl: Dictionary, paradas: Array, k: int, quantos: int, para: String, r: RandomNumberGenerator) -> void:
	var leva: bool = ce.has("tv") and k == 0
	var fim: float = pl.dura - 1.2 * (quantos - 1 - k) if para != "" else (pl.dura + 1.0 if leva else pl.dura + 45.0)
	var por := _passagem(db, c, ce.get("sai", para))
	var dentro := por[-1]
	var fora := _anda(por) / h.vel + (0.3 if por.size() > 1 else 0.0)
	var espera := ABRE + 0.4 if pl.porta != "" and k == 0 and not ce.has("fechadura") else 0.0      # quem chega primeiro abre
	var cabo: Array = []                                           # onde ele tem de estar no fim, e quanto tempo pelo menos
	if ce.has("fechadura") and k == 0:
		cabo = [ce.fechadura, 9.0, fora + ABRE + 0.3]
	elif leva:
		cabo = [ce.tv, 3.2, _anda(rota(db, c, Vector2(ce.tv[0], ce.tv[1]), dentro)) / CARREGA + _anda(por) / CARREGA + 1.2]
	var sai := func(q: Vector2) -> float:                          # quanto leva daqui até ter saído
		if not cabo.is_empty():
			return _anda(rota(db, c, q, Vector2(cabo[0][0], cabo[0][1]))) / h.vel + 0.3 + float(cabo[1]) + float(cabo[2])
		return 0.0 if para == "" else _anda(rota(db, c, q, dentro)) / h.vel + 0.3 + espera + fora
	var minhas := []
	if ce.has("fixa") and k == 0:                                  # primeiro, o que ele vai deixar revirado
		minhas.append([ce.fixa[0], ce.fixa[1], ce.fixa[2], ce.fixa[3] if ce.fixa.size() > 3 else "revira"])
	if not ce.has("fechadura") or k > 0 or quantos == 1:
		for i in paradas.size():
			if i % quantos == k and not (ce.has("fechadura") and paradas[i][3] == "revira"):
				minhas.append(paradas[i])
	var i := 0
	var errou := 0
	while not minhas.is_empty():
		if errou >= minhas.size():                                   # nada cabe mais. Na última etapa ninguém vai embora: espera um pouco e volta a procurar
			if para != "" or not cabo.is_empty() or h.t > fim - 4.0:
				break
			h.olha(r.randf_range(3.0, 5.0), r)
			errou = 0
		var q: Array = minhas[i % minhas.size()]
		i += 1
		var onde := Vector2(q[0], q[1])
		var cam := rota(db, c, h.p, onde)
		if cam.is_empty() or onde.distance_to(h.p) < 0.3:
			errou += 1
			continue
		var sobra: float = fim - h.t - _anda(cam) / h.vel - 0.3 - sai.call(onde)
		if sobra < 3.6:
			errou += 1
			continue
		errou = 0
		var dura := minf(r.randf_range(TEMPO[q[3]][0], TEMPO[q[3]][1]), sobra)
		var ultima: bool = cabo.is_empty() and para != "" and sobra - dura < 7.0      # depois desta não cabe outra: fica até a hora de ir
		if ultima:
			dura = sobra
		h.vai(cam, h.vel)
		if pl.mexe == INF and k == 0 and not leva:
			pl.mexe = h.t + minf(2.0, dura * 0.4)
		h.faz(q[3], q[2], dura, r)
		if ultima:
			break
		if r.randf() < 0.3 and sobra - dura > 11.0:
			h.olha(r.randf_range(1.8, 3.0), r)
		if ce.has("fixa") and i == 1:
			minhas.remove_at(0)                                       # ali ele já revirou tudo
			i = 0
	if not cabo.is_empty():
		var onde := Vector2(cabo[0][0], cabo[0][1])
		h.vai(rota(db, c, h.p, onde), h.vel)
		h.faz("mesa" if leva else "revira", cabo[0][2], maxf(float(cabo[1]), fim - h.t - float(cabo[2])), r)
		if leva:                                                      # arranca a televisão do lugar e vai para a porta com ela nos braços
			pl.mexe = h.t - 0.25
			h.tv = true
			h.fica(0.9, "carrega", 0.0, 0.0)
			h.vai(rota(db, c, h.p, dentro), CARREGA, "carrega")
			if por.size() > 1:
				h.vai(_ao_contrario(por), CARREGA, "carrega")
			return
		pl.abre = h.t
		h.rz = cabo[0][2]
		h.fica(ABRE + 0.3, "olha", 0.5, 0.62)
	elif para == "":
		h.olha(maxf(fim - h.t, 0.0), r)
		return
	else:
		var folga: float = fim - h.t - sai.call(h.p)
		if folga > 0.3:
			h.olha(folga, r)
		h.vai(rota(db, c, h.p, dentro), h.vel)
		if espera > 0.0:
			pl.abre = h.t
			h.rz = _para_onde(_ao_contrario(por), 0.0) if por.size() > 1 else h.rz
			h.fica(espera, "olha", 0.5, 0.6)
	var ate := _ao_contrario(por)
	if h.p.distance_to(ate[0]) > 0.02:
		ate.insert(0, h.p)
	h.vai(ate, h.vel)


## Correndo para fora por onde entraram: a sirene.
static func fuga(db: Dados, c: String, quem: Array, volta: String, semente: int) -> Array:
	var r := RandomNumberGenerator.new()
	r.seed = semente
	var por := _passagem(db, c, volta)
	var l := []
	for f in quem:
		var h := Homem.new()
		h.p = Vector2(f.x, f.y)
		h.rz = f.rz
		h.fica(0.55 + r.randf_range(0.0, 0.25), "susto", 0.0, 1.0)
		var ate := rota(db, c, h.p, por[-1])
		ate.append_array(_ao_contrario(por).slice(1))
		h.vai(ate, CORRE * r.randf_range(0.92, 1.06), "corre")
		l.append(h.l)
	return l


# ── um instante do plano ──
## Quanto do caminho já andou, de 0 a 1: arranca e para sem tranco.
static func _embala(x: float, dura: float) -> float:
	var r := minf(0.45 / maxf(dura, 0.01), 0.33)
	x = clampf(x, 0.0, 1.0)
	if x < r:
		return x * x / (2.0 * r * (1.0 - r))
	if x > 1.0 - r:
		return 1.0 - (1.0 - x) * (1.0 - x) / (2.0 * r * (1.0 - r))
	return (x - r * 0.5) / (1.0 - r)


static func _no_caminho(l: PackedVector2Array, ac: PackedFloat32Array, d: float) -> Vector2:
	for i in l.size() - 1:
		if d <= ac[i + 1] or i == l.size() - 2:
			return l[i].lerp(l[i + 1], clampf((d - ac[i]) / maxf(ac[i + 1] - ac[i], 0.0001), 0.0, 1.0))
	return l[0]


static func _giro(v: Vector2) -> float:
	return rad_to_deg(atan2(v.x, -v.y))                            # a frente da figura é −Y


static func _para_onde(l: PackedVector2Array, d: float) -> float:
	var ac := PackedFloat32Array([0.0])
	for i in l.size() - 1:
		ac.append(ac[-1] + l[i].distance_to(l[i + 1]))
	return _giro(_no_caminho(l, ac, minf(d + 0.25, ac[-1])) - _no_caminho(l, ac, maxf(minf(d, ac[-1] - 0.05) - 0.05, 0.0)))


static func _rumo(l: Array, q: float) -> float:
	var s: Dictionary = l[_trecho(l, q)]
	if not s.has("l"):
		return s.rz
	var tot: float = s.ac[-1]
	var d := _embala((q - s.a) / (s.b - s.a), s.b - s.a) * tot
	return _giro(_no_caminho(s.l, s.ac, minf(d + 0.22, tot)) - _no_caminho(s.l, s.ac, maxf(minf(d, tot - 0.08) - 0.06, 0.0)))


static func _trecho(l: Array, q: float) -> int:
	for i in l.size():
		if q < l[i].b:
			return i
	return l.size() - 1


## Onde este homem está e o que faz, "q" segundos depois de a etapa começar: {fig, n, x, y, z, rz, clipe, u, de, du, mist, cabeca, braco, luz}.
## Vazio: ainda não entrou, ou já saiu.
static func figura(db: Dados, c: String, l: Array, q: float, k: int) -> Dictionary:
	if l.is_empty() or q < l[0].a or q >= l[-1].b:
		return {}
	var i := _trecho(l, q)
	var s: Dictionary = l[i]
	var x: float = clampf((q - s.a) / (s.b - s.a), 0.0, 1.0)
	var e := _embala(x, s.b - s.a) if s.has("l") else x
	var p: Vector2 = _no_caminho(s.l, s.ac, e * float(s.ac[-1])) if s.has("l") else s.p
	var v := Vector2.ZERO
	for j in 5:
		v += Vector2.from_angle(deg_to_rad(_rumo(l, clampf(q + (j - 2) * GIRO * 0.5, l[0].a, l[-1].b - 0.001))))
	var tv: bool = s.tv
	var f := {"fig": "ladrao_tv" if tv else "ladrao%d" % (k % 2), "n": k, "x": p.x, "y": p.y, "z": chao(db, c, p), "rz": rad_to_deg(v.angle()), "clipe": s.c, "u": lerpf(s.u0, s.u1, e), "mist": 1.0, "luz": 0.0 if tv else 1.0}
	var m := clampf((q - s.a) / MUDA, 0.0, 1.0)
	var solto := _solto(s.c)
	if i > 0 and m < 1.0:
		var a: Dictionary = l[i - 1]
		f["de"] = a.c
		f["du"] = a.u1
		f.mist = m
		solto = lerpf(_solto(a.c), solto, m)
	var w := q + k * 7.3
	f["cabeca"] = Vector2(24.0 * sin(w * 0.83) + 9.0 * sin(w * 2.1), -2.0 + 5.0 * sin(w * 0.61)) * solto
	f["braco"] = Vector2(17.0 * sin(w * 1.07 + 1.0), 7.0 * sin(w * 0.71)) * solto if not tv else Vector2.ZERO
	return f


## Quanto a cabeça e a luz passeiam sozinhas em cada gesto.
static func _solto(c: String) -> float:
	return {"anda": 1.0, "olha": 0.45, "corre": 0.25, "carrega": 0.8, "revira": 0.3, "mesa": 0.35, "pega": 0.25}.get(c, 0.0)


# ── agora, na casa ──
## Os que estão à vista neste cômodo, com o gesto deste instante. Só lê a noite.
static func figuras(s: NightSim, c: String) -> Array:
	var b: Dictionary = s.roteiro.band
	if b.is_empty() or b.get("fase", "") == "casa" or b.get("plano", {}).get("c", "") != c:
		return []
	var l := []
	if b.has("foge"):
		for k in b.foge.quem.size():
			var f := figura(s.db, c, b.foge.quem[k], s.t - b.foge.t, k)
			if not f.is_empty():
				l.append(f)
		return l
	var q: float = minf(s.t, b.get("medo", INF)) - b.desde
	for k in b.plano.quem.size():
		var f := figura(s.db, c, b.plano.quem[k], q, k)
		if not f.is_empty():
			l.append(f)
	if b.has("medo"):
		for f in l:
			_apavora(f, s.t - b.medo)
	else:
		for a in s.ativas:
			if a.n == b.n and int(a.get("fase", 0)) > 0:
				_viu(s, c, l, int(a.fase), s.encara.quanto(a), s.t - float(a.get("em", s.t)))
	return l


## A casa chegou: ele se vira de um salto, procura em volta, e a lanterna começa a falhar.
static func _apavora(f: Dictionary, t: float) -> void:
	if f.fig != "ladrao_tv":
		f.merge({"de": f.clipe, "du": f.u}, true)
		f.clipe = "susto"
		f.u = clampf(t / 0.55, 0.0, 1.0)
		f.mist = clampf(t / 0.3, 0.0, 1.0)
		f.luz = 1.0 if t < 0.5 else clampf(0.55 + 0.9 * sin(t * 31.0) * sin(t * 13.7), 0.04, 1.0) * clampf((MEDO - t) * 1.4, 0.0, 1.0)
	f.cabeca = Vector2(58.0 * sin((t - 0.5) * 3.4) * smoothstep(0.5, 1.0, t), -4.0)
	f.braco = Vector2.ZERO


## Alguém fica olhando para eles pela câmera: um percebe. Levanta, vira a luz para a lente, vem até embaixo dela. u: de 0 a 1 em cada fase; t: há quanto tempo.
static func _viu(s: NightSim, c: String, l: Array, fase: int, u: float, t: float) -> void:
	var g: Dictionary = s.db.chao[c]
	var cam := Vector2(g.cam.p[0], g.cam.p[1])
	var eu := {}
	for f in l:
		if eu.is_empty() or Vector2(f.x, f.y).distance_to(cam) < Vector2(eu.x, eu.y).distance_to(cam):
			eu = f
	for f in l:
		if f.n == eu.n:
			continue
		if f.clipe in VOLTAS:                                        # o outro continua no que estava fazendo
			f.u += t * float(VOLTAS[f.clipe])
		elif f.clipe != "olha":                                      # ou espera, no lugar
			f.merge({"de": f.clipe, "du": f.u}, true)
			f.clipe = "olha"
			f.u = 0.5 + 0.35 * sin(t * 0.9)
			f.mist = clampf(t / 0.6, 0.0, 1.0)
	if eu.is_empty():
		return
	var p := Vector2(eu.x, eu.y)
	var de := {"c": eu.clipe, "u": eu.u}
	var levanta: bool = eu.clipe in ["revira", "agacha"]
	eu.erase("de")
	eu.mist = 1.0
	eu.cabeca = Vector2.ZERO
	eu.braco = Vector2.ZERO
	var virou := smoothstep(0.10, 0.55, u) if fase == Encara.MEXE else 1.0
	if fase == Encara.MEXE:
		if levanta and u < 0.4:
			eu.clipe = "agacha"
			eu.u = 1.0 - smoothstep(0.08, 0.4, u)
		elif eu.clipe != "carrega":
			eu.clipe = "agacha" if levanta else "olha"
			eu.u = 0.0 if levanta else 0.5
			if not levanta:
				eu.merge({"de": de.c, "du": de.u}, true)
				eu.mist = clampf(t / 0.5, 0.0, 1.0)
	else:
		var ate := rota(s.db, c, p, _embaixo(s.db, c))
		var tot := _anda(ate)
		var d := 0.0
		if ate.size() > 1 and tot > 0.05:
			var ac := PackedFloat32Array([0.0])
			for i in ate.size() - 1:
				ac.append(ac[-1] + ate[i].distance_to(ate[i + 1]))
			var fim := Encara.para_em(p.distance_to(cam))                  # ele vem, mas não até embaixo da câmera: de lá, ficava enorme e cortado
			while d < tot and _no_caminho(ate, ac, d + 0.1).distance_to(cam) >= fim:
				d += 0.1
			d = minf(d, tot) * (smoothstep(0.02, 0.94, u) if fase == Encara.PERTO else 1.0)
			p = _no_caminho(ate, ac, d)
		var gesto := "carrega" if eu.fig == "ladrao_tv" else "anda"
		eu.clipe = gesto
		eu.u = d / PASSADA[gesto]
		var para := smoothstep(0.90, 1.0, u) if fase == Encara.PERTO else 1.0
		if para > 0.0 and gesto == "anda":                           # chegou: de pé, a mão subindo para a lente
			eu.merge({"de": "anda", "du": eu.u}, true)
			eu.clipe = "pega" if fase == Encara.LENTE else "olha"
			eu.u = 0.5 if fase != Encara.LENTE else 0.15 * sin(u * 5.0)
			eu.mist = para if fase != Encara.LENTE else smoothstep(0.0, 0.25, u)
			if fase == Encara.LENTE:
				eu.de = "olha"
				eu.du = 0.5
	eu.x = p.x
	eu.y = p.y
	eu.z = chao(s.db, c, p)
	eu.rz = rad_to_deg(lerp_angle(deg_to_rad(eu.rz), deg_to_rad(_giro(cam - p)), virou))
	eu["mira"] = Vector3(g.cam.p[0], g.cam.p[1], g.cam.p[2])      # a cabeça e a luz vão para a lente
	eu["mirando"] = smoothstep(0.35, 0.85, u) if fase == Encara.MEXE else 1.0


## O lugar mais perto da câmera onde ela ainda pega alguém em pé.
static func _embaixo(db: Dados, c: String) -> Vector2:
	var chave := "embaixo " + c
	if not _rotas.has(chave):
		var g: Dictionary = db.chao[c]
		var a := _grade(db, c)
		var cam := Vector2(g.cam.p[0], g.cam.p[1])
		var melhor := INF
		var r := cam
		for j in a.region.size.y:
			for i in a.region.size.x:
				if a.is_point_solid(Vector2i(i, j)):
					continue
				var p := _centro(db, c, Vector2i(i, j))
				var q := na_tela(db, c, Vector3(p.x, p.y, chao(db, c, p) + 1.62))
				var n := absf(p.distance_to(cam) - 1.45) + absf(q.x - 0.5) * 0.8
				if q.z > 0.0 and q.y > 0.16 and q.y < 0.9 and absf(q.x - 0.5) < 0.38 and n < melhor:
					melhor = n
					r = p
		_rotas[chave] = PackedVector2Array([r])
	return _rotas[chave][0]


## De um ponto do cômodo para a imagem da câmera: x e y de 0 a 1, z = a distância (negativa: atrás dela).
static func na_tela(db: Dados, c: String, p: Vector3) -> Vector3:
	var g: Dictionary = db.chao[c].cam
	var v := p - Vector3(g.p[0], g.p[1], g.p[2])
	var z := -v.dot(Vector3(g.z[0], g.z[1], g.z[2]))
	var k := float(g.f) / maxf(absf(z), 0.01)
	return Vector3(0.5 + v.dot(Vector3(g.x[0], g.x[1], g.x[2])) * k, 0.5 - v.dot(Vector3(g.y[0], g.y[1], g.y[2])) * k / Mira.ASP, z)


## Onde o corpo dele aparece: [pé, cabeça, meia largura], na medida da imagem. Vazio: fora dela.
static func corpo(db: Dados, c: String, f: Dictionary) -> Array:
	var alto := 1.72
	if f.clipe == "revira":
		alto = 1.05
	elif f.clipe == "agacha":
		alto = lerpf(1.72, 1.05, f.u)
	var a := na_tela(db, c, Vector3(f.x, f.y, f.z + 0.05))
	var b := na_tela(db, c, Vector3(f.x, f.y, f.z + alto))
	if b.z < 0.2 or b.x < -0.05 or b.x > 1.05 or b.y > 1.0 or (a.z > 0.2 and a.y < 0.0):
		return []
	if a.z < 0.2:
		a = Vector3(b.x, 1.4, b.z)
	return [Vector2(a.x, a.y), Vector2(b.x, b.y), minf(0.24 * float(db.chao[c].cam.f) / b.z, 0.10)]


## O alfinete em p pega um deles?
static func toca(s: NightSim, c: String, p: Vector2) -> bool:
	for f in figuras(s, c):
		var q := corpo(s.db, c, f)
		if q.is_empty():
			continue
		var k := Vector2(1.0, Mira.ASP)
		if Geometry2D.get_closest_point_to_segment(p * k, q[0] * k, q[1] * k).distance_to(p * k) <= s.raio() + float(q[2]):
			return true
	return false


## Onde pôr o alfinete para pegar um deles agora. x negativo: nenhum na imagem.
static func alvo(s: NightSim, c: String) -> Vector2:
	return alvo_de(s.db, c, figuras(s, c))


static func alvo_de(db: Dados, c: String, figs: Array) -> Vector2:
	for f in figs:
		var q := corpo(db, c, f)
		if not q.is_empty():
			var m: Vector2 = (q[0] as Vector2).lerp(q[1], 0.6)
			if m.x > 0.03 and m.x < 0.97 and m.y > 0.03 and m.y < 0.97:
				return m
	return Vector2(-1, -1)


# ── o que eles deixam ──
## As portas que eles abriram, e quanto: {porta: 0 a 1}. Ficam abertas até o roubo acabar.
static func portas(s: NightSim) -> Dictionary:
	var b: Dictionary = s.roteiro.band
	if not b.has("plano") or b.fase == "casa":
		return {}
	var r: Dictionary = b.abertas.duplicate()
	if b.plano.porta != "" and not b.has("foge"):
		var u := clampf((s.t - b.desde - float(b.plano.abre)) / ABRE, 0.0, 1.0)
		if u > 0.0:
			r[b.plano.porta] = u * u * (3.0 - 2.0 * u)
	return r


## O que ficou revirado neste cômodo, desta etapa e das que passaram: [{id, t (quanto já aparece, de 0 a 1), n}].
static func bagunca(s: NightSim, c: String) -> Array:
	var b: Dictionary = s.roteiro.band
	if not b.has("plano") or b.fase == "casa":
		return []
	var l := []
	for i in int(b.i) + 1:
		var d: Dictionary = s.db.por_id[b.ids[i]]
		if d.comodo != c or l.any(func(x): return x.id == d.id) or s.db.visuais.get(d.id, {}).get("sem_arte", false):
			continue
		var m := 1.0 if i < int(b.i) else clampf((minf(s.t, b.get("medo", INF)) - b.desde - float(b.plano.mexe)) / MEXE, 0.0, 1.0)
		if m > 0.0:
			l.append({"id": d.id, "t": m, "n": b.n})
	return l


## Para o Arquivo: o plano do roubo que esta câmera grava, sem uma noite por trás. Vazio se a ocorrência não é um roubo.
static func ensaio(db: Dados, id: String, semente := 7) -> Dictionary:
	for ev in db.eventos:
		var et: Array = ev.get("etapas", [])
		for i in et.size():
			if et[i][0] == id and ev.has("quantos"):
				return plano(db, id, db.por_id[et[i - 1][0]].comodo if i > 0 else "", db.por_id[et[i + 1][0]].comodo if i < et.size() - 1 else "", float(et[i][1]), int(ev.quantos), semente, {"frente": 1.0} if i > 0 else {})
	return {}


## O que a câmera mostra nesse plano aos q segundos.
static func do_ensaio(db: Dados, pl: Dictionary, id: String, q: float) -> Dictionary:
	var e := {"anoms": [], "atores": []}
	if pl.porta != "":
		var img: String = db.portas[pl.porta].get(pl.c, ["", ""])[1]
		var u := clampf((q - float(pl.abre)) / ABRE, 0.0, 1.0)
		if img != "" and u > 0.0:
			e.anoms.append({"id": img, "t": q, "abre": u * u * (3.0 - 2.0 * u), "n": 1})
	var m := clampf((q - float(pl.mexe)) / MEXE, 0.0, 1.0)
	if m > 0.0 and not db.visuais.get(id, {}).get("sem_arte", false):
		e.anoms.append({"id": id, "t": m, "n": 1, "aos_poucos": true})
	for k in pl.quem.size():
		var f := figura(db, pl.c, pl.quem[k], q, k)
		if not f.is_empty():
			f["pose"] = Ladrao.pose(f)
			e.atores.append(f)
	return e


## Há sinal deles neste cômodo: gente, porta aberta ou coisa revirada?
static func aqui(s: NightSim, c: String) -> bool:
	return not figuras(s, c).is_empty() or not bagunca(s, c).is_empty() or portas(s).keys().any(func(p): return s.db.portas[p].has(c))
