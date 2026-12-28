class_name Vultos
extends RefCounted
## Alguém atravessa a casa correndo: duas, três, quatro câmeras seguidas, menos de um segundo em cada uma. Não é ocorrência (ninguém o alcança), e chamar a equipe
## para onde ele acabou de passar não conta como engano. Mas onde ele some, metade das vezes alguma coisa muda de lugar: vale a pena ir ver.

const ANDA := 5.4                          # metros por segundo
const DURA := [0.62, 1.30]                 # o que ele leva para cruzar um cômodo, por menor ou maior que seja (s)
const VAO := 0.22                          # entre uma câmera e a seguinte
const PERDOA := 25.0                       # por quanto tempo depois dele um chamado ali não conta
## Por onde ele cruza os cômodos sem data/chao.json: [de onde, para onde], em metros.
const PASSA := {"banheiro": [[2.55, 0.75], [1.05, 2.95]], "jardim": [[-4.4, 5.9], [4.3, 7.4]], "sotao": [[4.5, 3.9], [1.35, 2.2]], "guarita": [[-4.35, 10.9], [-4.35, 5.8]]}
const CORPOS := [Vector3(0.84, 1.16, 0.84), Vector3(0.78, 1.24, 0.80), Vector3(0.66, 0.68, 0.66), Vector3(0.90, 1.05, 0.90)]      # comprido, mais comprido, criança, gente

var prox := INF
var trechos: Array = []                    # a corrida de agora: [{c, ini, fim, pts, ac}]
var corpo := 0
var passou: Dictionary = {}                # cômodo → quando ele saiu dali
var rnd := RandomNumberGenerator.new()


func inicia(s: NightSim) -> void:
	rnd.seed = hash([s.semente, s.noite, s.cobertura, "vultos"])
	_marca(s, maxf(s.hora_s(s.cfg.vultos.de), 20.0))


func _marca(s: NightSim, desde: float) -> void:
	prox = desde + rnd.randf_range(s.cfg.vultos.cada[0], s.cfg.vultos.cada[1])


func passo(s: NightSim) -> void:
	if trechos.is_empty():
		if s.t >= prox:
			if s.tutorial == 0 and s.t_escolha == INF and s.busca_em == INF and not s.guarita.queda and s.roteiro.band.is_empty() and s.lavadores.estado != "limpando":
				_corre(s)
			if trechos.is_empty():
				prox = s.t + 8.0
		return
	for q in trechos:
		if s.t >= q.fim and not q.get("foi", false):
			q["foi"] = true
			passou[q.c] = s.t
	if s.t > trechos[-1].fim + 0.6:
		_some(s, trechos[-1].c)
		trechos = []
		_marca(s, s.t)


## O caminho: cômodo ao lado de cômodo. Mais da metade das vezes passa pela câmera que está aberta.
func _corre(s: NightSim) -> void:
	var pode := func(c: String) -> bool: return s.cameras.has(c) and not s.fora_do_ar(c) and not s.lavadores.limpando(c) and s.ela.visivel_em(s) != c
	var viz := func(c: String, ja: Array) -> Array: return s.db.comodos[c].vizinhos.filter(func(v): return pode.call(v) and not ja.has(v))
	var quer: String = s.camera if s.lado == "monitor" and pode.call(s.camera) and rnd.randf() < 0.62 else ""
	var de: Array = s.cameras.filter(func(c): return pode.call(c))
	if de.is_empty():
		return
	var l := [quer if quer != "" else de[rnd.randi_range(0, de.size() - 1)]]
	var n := rnd.randi_range(2, 4)
	while l.size() < n:                                            # cresce por uma ponta ou pela outra: a câmera aberta pode ser o começo, o meio ou o fim
		var fim: Array = viz.call(l[-1], l)
		var com: Array = viz.call(l[0], l)
		if fim.is_empty() and com.is_empty():
			break
		if com.is_empty() or (not fim.is_empty() and rnd.randf() < 0.5):
			l.append(fim[rnd.randi_range(0, fim.size() - 1)])
		else:
			l.push_front(com[rnd.randi_range(0, com.size() - 1)])
	if l.size() < 2:
		return
	corpo = rnd.randi_range(0, CORPOS.size() - 1)
	var t: float = s.t + 0.1
	for i in l.size():
		var pts := _por(s.db, l[i], l[i - 1] if i > 0 else "", l[i + 1] if i < l.size() - 1 else "")
		var ac := PackedFloat32Array([0.0])
		for k in pts.size() - 1:
			ac.append(ac[-1] + pts[k].distance_to(pts[k + 1]))
		var d := clampf(ac[-1] / ANDA, DURA[0], DURA[1])
		trechos.append({"c": l[i], "ini": t, "fim": t + d, "pts": pts, "ac": ac})
		t += d + VAO
	s.avisa("vulto", {"por": l, "ini": trechos.map(func(q): return q.ini)})


## Da porta por onde entra à porta por onde sai; num cômodo sem saída, até o canto mais longe dela.
func _por(db: Dados, c: String, de: String, para: String) -> PackedVector2Array:
	if not db.chao.has(c):
		var q: Array = PASSA.get(c, [[0, 0], [1, 1]])
		var l := PackedVector2Array([Vector2(q[0][0], q[0][1]), Vector2(q[1][0], q[1][1])])
		if rnd.randf() < 0.5:
			l.reverse()
		return l
	var pt: Dictionary = db.chao[c].portas
	var porta := func(v: String) -> Vector2:
		var k: String = v if pt.has(v) else ("casa" if c == "frente" and v == "sala" else ("gramado" if c == "frente" and v == "guarita" else "*"))
		return Vector2(pt[k][0], pt[k][1])
	var a: Vector2 = porta.call(de) if de != "" else Vector2.INF
	var b: Vector2 = porta.call(para) if para != "" else Vector2.INF
	if a == Vector2.INF or b == Vector2.INF or a.distance_to(b) < 0.8:
		var daqui := a if a != Vector2.INF else b
		var longe := daqui
		for p in db.chao[c].pontos:
			var v := Vector2(p[0], p[1])
			if v.distance_to(daqui) > longe.distance_to(daqui):
				longe = v
		if a == Vector2.INF:
			a = longe
		else:
			b = longe
	var r := Ladroes.rota(db, c, a, b)
	return r if r.size() > 1 else PackedVector2Array([a, b])


## Onde ele some, metade das vezes alguma coisa muda. Nunca na sua frente.
func _some(s: NightSim, c: String) -> void:
	if rnd.randf() > float(s.cfg.vultos.muda) or s.vendo(c):
		return
	var l := s.director.candidatas(s, func(d): return not d.has("ferramenta") and not d.has("evidencia") and int(d.get("forca", 1)) < 3 and d.comodo != "*", c)
	if not l.is_empty():
		s.nasce(l[rnd.randi_range(0, l.size() - 1)].def, c)


## Ele acabou de passar por aqui? Quem chamou por causa dele não chamou à toa.
func recente(c: String, quando: float) -> bool:
	return passou.has(c) and quando >= passou[c] - 3.0 and quando - passou[c] < PERDOA


## Onde ele está nesta câmera agora: a ficha de um ator (view/atores.gd), ou {}.
func em(s: NightSim, c: String) -> Dictionary:
	for q in trechos:
		if q.c != c or s.t < q.ini or s.t > q.fim:
			continue
		var d: float = (s.t - q.ini) / (q.fim - q.ini) * q.ac[-1]
		var i := 0
		while i < q.ac.size() - 2 and q.ac[i + 1] < d:
			i += 1
		var p: Vector2 = q.pts[i].lerp(q.pts[i + 1], (d - q.ac[i]) / maxf(q.ac[i + 1] - q.ac[i], 0.001))
		var v: Vector2 = q.pts[i + 1] - q.pts[i]
		return {"fig": "ladrao0", "n": 900, "x": p.x, "y": p.y, "z": Ladroes.chao(s.db, c, p) if s.db.chao.has(c) else 0.0, "rz": rad_to_deg(atan2(v.x, -v.y)), "clipe": "corre", "u": d / Ladroes.PASSADA.corre,
			"claro": 0.0, "luz": 0.0, "sombra": false, "esc": CORPOS[corpo], "vel": v.normalized() * (q.ac[-1] / (q.fim - q.ini))}
	return {}
