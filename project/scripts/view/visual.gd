class_name Visual
extends RefCounted
## Como cada anomalia aparece na câmera: quais recortes, quais luzes, qual truque. Os casos estão em data/visuais.json;
## sem entrada lá, é uma troca simples de imagem.



## Devolve {"recs": [{"id", "q", "m"}], "pesos": Vector4, "camera": String, "calor": [Vector4, grau]…}
static func de(id: String, t: float, sem: int, placa: Placas, noite: int, extra := {}) -> Dictionary:
	var v: Dictionary = DB.visuais.get(id, {})
	var r := {"recs": [], "pesos": Vector4.ONE, "camera": "", "calor": [], "giro": 0.0}
	var img: String = v.get("imagem", id)
	match "aberta" if extra.has("abre") else String(v.get("tipo", "recorte")):
		"recorte":                                                  # parada. "q": -1 = o último quadro; "varia": cada vez que nasce, uma das poses
			var qr: int = sem if v.get("varia", false) else int(extra.get("qual", v.get("q", 0)))
			r.recs.append({"id": img, "q": qr if qr == 0 else posmod(qr, maxi(1, placa.quadros(img, noite).size())), "m": 1.0 if t > 0.0 else 0.0})
		"funde":                                                    # t = quanto aparece, de 0 a 1 (a derrota)
			r.recs.append({"id": img, "q": 0, "m": clampf(t, 0.0, 1.0)})
		"vaivem":                                                   # balança de verdade: seno, com entrada lenta
			var amp: float = float(v.amp) * smoothstep(0.0, float(v.get("entrada", 4.0)), t) * float(extra.get("forca", 1.0))
			_perto(r, placa, img, noite, amp * sin(TAU * t / float(v.periodo)), v.has("entrada"))
		"sequencia":                                                # uma vez, devagar, e fica
			var n := placa.quadros(img, noite).size()
			var k := Portas.sequencia(v, t, float(extra.get("olhada", -1.0)))
			if n == 1:                                               # um quadro só: a cena vai virando a outra
				r.recs.append({"id": img, "q": 0, "m": smoothstep(0.0, 1.0, k)})
			else:
				_vira(r, img, k * (n - 1), n)
		"flutua":                                                   # no ar: três instantes de um balanço lento, um derretendo no outro
			var nf := maxi(1, placa.quadros(img, noite).size())
			var ordem: Array = [0] if nf == 1 else ([0, 1, 2, 1] if v.get("vai_e_volta", false) else range(nf))
			var u := fposmod((t + float(sem % 5)) / float(v.get("passo", 1.5)), float(ordem.size()))
			var i0 := int(u) % ordem.size()
			var kf := smoothstep(0.12, 0.88, u - floorf(u)) if nf > 1 else 0.0
			var sobe := smoothstep(0.0, 1.8, t)                        # na sua frente: sai do chão como quem perde o peso
			r.recs.append({"id": img, "q": ordem[i0], "m": (1.0 - kf) * sobe})
			if nf > 1:
				r.recs.append({"id": img, "q": ordem[(i0 + 1) % ordem.size()], "m": kf * sobe})
		"aberta":                                                   # porta por onde alguém passa: abre e fecha com quem a segura
			var na := maxi(1, placa.quadros(img, noite).size())
			var xa := clampf(float(extra.get("abre", 1.0)), 0.0, 1.0) * na - 1.0      # o primeiro quadro já é um pouco aberta: antes dele, a própria placa
			if na == 1:
				r.recs.append({"id": img, "q": 0, "m": 1.0 if xa > -0.6 else 0.0})
			elif xa < 0.0:
				r.recs.append({"id": img, "q": 0, "m": smoothstep(0.26, 0.74, xa + 1.0)})
			else:
				_vira(r, img, xa, na)
		"passos":                                                   # o vulto: um passo a cada visita
			var qp := int(extra.get("passo", 0))
			if v.has("cada"):
				qp = int(t / float(v.cada)) % maxi(1, placa.quadros(img, noite).size())
			r.recs.append({"id": img, "q": qp, "m": 1.0})
		"vaivem_q":                                                 # passeia pelos quadros, ida e volta, sem pressa
			var nq := maxi(1, placa.quadros(img, noite).size())
			var fq := pingpong(t / float(v.ciclo) * nq, float(nq - 1)) if nq > 1 else 0.0
			_vira(r, img, fq, nq)
		"ela_anda":                                                 # Noite 3: duas posições por cômodo, sempre de frente (na arte antiga, os quadros ímpares)
			var onde := int(extra.get("pos", 0))
			r.recs.append({"id": "ela_" + placa.nome, "q": onde * 2 + 1 if placa.quadros("ela_" + placa.nome, noite).size() >= 4 else onde, "m": 1.0})
		"luz":
			r.pesos = _pesos(v.get("pesos", {}))
			if v.has("onda"):                                       # a lâmpada respira
				var o: Dictionary = v.onda
				for g in o:
					var i := ["amb", "lamp", "out", "ir"].find(g)
					r.pesos[i] = lerpf(float(o[g][0]), float(o[g][1]), 0.5 - 0.5 * cos(TAU * t / float(o[g][2])))
			if v.has("imagem"):
				r.recs.append({"id": img, "q": 0, "m": float(v.get("m", 1.0))})
		"pendulo_luz":                                              # a lâmpada balança e as sombras vão com ela
			var ang: float = float(v.amp) * smoothstep(0.0, 5.0, t) * sin(TAU * t / float(v.periodo))
			_entre(r, placa, img, noite, ang)
			r["bulbo"] = _bulbo(placa.cab.get("bulbo", {}).get(img, []), ang)
		"camera":
			r.camera = v.modo
			if v.has("imagem"):
				r.recs.append({"id": img, "q": 0, "m": 1.0})
		"calor":
			r.calor = DB.dados.visuais.get(id, {}).get("calor", placa.cab.get("calor", {}).get(id, []))
	return r


## Entre dois quadros vizinhos: fica num e vira o outro depressa, como quem se mexe aos poucos. x = a posição, de 0 a n − 1.
static func _vira(r: Dictionary, img: String, x: float, n: int) -> void:
	var i := clampi(int(x), 0, n - 1)
	var k := smoothstep(0.26, 0.74, x - i) if i < n - 1 else 0.0
	if k < 1.0:
		r.recs.append({"id": img, "q": i, "m": 1.0 - k})
	if k > 0.0:
		r.recs.append({"id": img, "q": i + 1, "m": k})


static func _pesos(d: Dictionary) -> Vector4:
	return Vector4(d.get("amb", 1.0), d.get("lamp", 1.0), d.get("out", 1.0), d.get("ir", 1.0))


## Mistura os dois quadros vizinhos: para luz que se move, onde pular de um para outro aparece.
static func _entre(r: Dictionary, placa: Placas, img: String, noite: int, a: float) -> void:
	var qs: Array = placa.quadros(img, noite)
	var ant := {"v": 0.0, "i": -1}
	var dep := {"v": 0.0, "i": -1}
	var da := INF
	var dd := INF
	for i in range(-1, qs.size()):
		var x: float = 0.0 if i < 0 else qs[i]
		if x <= a and a - x <= da:                                 # no empate vale o quadro assado, e não a placa
			da = a - x
			ant = {"v": x, "i": i}
		if x >= a and x - a <= dd:
			dd = x - a
			dep = {"v": x, "i": i}
	if da == INF or dd == INF or ant.i == dep.i:
		_perto(r, placa, img, noite, a, true)
		return
	var k: float = (a - ant.v) / maxf(dep.v - ant.v, 0.001)
	for p in [[ant.i, 1.0 - k], [dep.i, k]]:
		if p[0] >= 0:
			r.recs.append({"id": img, "q": p[0], "m": p[1]})


## Onde o bulbo está quando a lâmpada pende "a" graus: centro e raios na tela.
static func _bulbo(l: Array, a: float) -> Vector4:
	for i in l.size() - 1:
		if a <= l[i + 1][0] or i == l.size() - 2:
			var k := clampf((a - l[i][0]) / maxf(l[i + 1][0] - l[i][0], 0.001), 0.0, 1.0)
			return Vector4(lerpf(l[i][1], l[i + 1][1], k), lerpf(l[i][2], l[i + 1][2], k), lerpf(l[i][3], l[i + 1][3], k), lerpf(l[i][4], l[i + 1][4], k))
	return Vector4.ZERO


## da_casa: o que balança já estava no cômodo (o cavalinho, a cadeira), então parado no meio é a própria placa. Senão ele sumiria a cada volta.
static func _perto(r: Dictionary, placa: Placas, img: String, noite: int, a: float, da_casa: bool) -> void:
	var qs := placa.quadros(img, noite)
	var melhor := -1
	var d := absf(a) if da_casa else INF
	for i in qs.size():
		if absf(qs[i] - a) < d:
			d = absf(qs[i] - a)
			melhor = i
	if melhor >= 0:
		r.recs.append({"id": img, "q": melhor, "m": 1.0})
