class_name Ladrao
extends RefCounted
## O corpo de quem entrou para roubar, andando de verdade pela câmera. data/ladrao.json guarda os movimentos quadro a quadro (tools/blender/exporta_ladrao.py):
## 17 ossos, uma matriz 3 × 4 por osso, da pose neutra da malha para a pose do quadro. Aqui eles são misturados, a cabeça e a lanterna ganham a direção
## do momento, e saem as 51 linhas que o shader lê.

const CABECA := 4
const PESCOCO := 3
const BRACO := [8, 9, 10]                  # o braço direito, que segura a lanterna
const N := 17
static var _d := {}
static var _q := PackedFloat32Array()


static func dados() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://data/ladrao.json"))
		_q = Marshalls.base64_to_raw(_d.quadros).to_float32_array()
	return _d


static func passada(clipe: String) -> float:
	return float(dados().clipes[clipe].get("passada", 1.0))


static func _osso(quadro: int, i: int) -> Transform3D:
	var k := (quadro * N + i) * 12
	return Transform3D(Vector3(_q[k], _q[k + 4], _q[k + 8]), Vector3(_q[k + 1], _q[k + 5], _q[k + 9]), Vector3(_q[k + 2], _q[k + 6], _q[k + 10]), Vector3(_q[k + 3], _q[k + 7], _q[k + 11]))


static func _meio(a: Transform3D, b: Transform3D, t: float) -> Transform3D:
	return Transform3D(a.basis.x.lerp(b.basis.x, t), a.basis.y.lerp(b.basis.y, t), a.basis.z.lerp(b.basis.z, t), a.origin.lerp(b.origin, t))


## Um movimento no ponto u: nos que repetem, u conta voltas; nos outros, vai de 0 a 1.
static func quadro(clipe: String, u: float) -> Array:
	var c: Dictionary = dados().clipes[clipe]
	var n: int = c.n
	var f := fposmod(u, 1.0) * n if c.laco else clampf(u, 0.0, 1.0) * (n - 1)
	var a := int(f)
	var b := (a + 1) % n if c.laco else mini(a + 1, n - 1)
	var l := []
	for i in N:
		l.append(_meio(_osso(int(c.ini) + a, i), _osso(int(c.ini) + b, i), f - a))
	return l


## Gira estes ossos em volta de uma junta até "frente" (no último deles) olhar para o alvo: só uma parte do caminho, e nunca além do que a junta dá (radianos).
static func _aponta(l: Array, quais: Array, junta: Array, frente: Vector3, ponto: Array, alvo: Vector3, quanto: float, max_: float) -> void:
	var e: Transform3D = l[quais[-1]]
	var f := (e.basis * frente).normalized()
	var d := (alvo - e * Vector3(ponto[0], ponto[1], ponto[2])).normalized()
	var eixo := f.cross(d)
	if eixo.length() < 0.002:
		return
	var c := (l[quais[0]] as Transform3D) * Vector3(junta[0], junta[1], junta[2])
	var r := Transform3D(Basis(eixo.normalized(), minf(acos(clampf(f.dot(d), -1.0, 1.0)) * quanto, max_)), Vector3.ZERO)
	r.origin = c - r.basis * c
	for i in quais:
		l[i] = r * l[i]


## p: {clipe, u, de, du (o movimento que está acabando), mist (0 a 1: quanto do novo), cabeca (giro, subida), braco (giro, subida), em graus}; com mira (um ponto do
## cômodo) e mirando (0 a 1), a cabeça e a lanterna vão para lá.
## Devolve {osso: 51 linhas, luz: [ponto, direção] da lanterna no corpo}.
static func pose(p: Dictionary) -> Dictionary:
	var l := quadro(p.clipe, float(p.u))
	var m := float(p.get("mist", 1.0))
	if m < 1.0 and p.has("de"):
		var v := quadro(p.de, float(p.get("du", 0.0)))
		for i in N:
			l[i] = _meio(v[i], l[i], smoothstep(0.0, 1.0, m))
	var j: Dictionary = _d.juntas
	var gira := func(quais: Array, junta: Array, g: Vector2) -> void:
		var e: Transform3D = l[quais[0]]
		var c := e * Vector3(junta[0], junta[1], junta[2])
		var r := Transform3D(Basis(Vector3.UP, deg_to_rad(g.x)) * Basis(Vector3.RIGHT, deg_to_rad(-g.y)), Vector3.ZERO)
		r.origin = c - r.basis * c
		for i in quais:
			l[i] = r * l[i]
	var ca: Vector2 = p.get("cabeca", Vector2.ZERO)
	if ca != Vector2.ZERO:
		gira.call([PESCOCO, CABECA], j.pescoco, ca * 0.4)
		gira.call([CABECA], j.cabeca, ca * 0.6)
	var br: Vector2 = p.get("braco", Vector2.ZERO)
	if br != Vector2.ZERO:
		gira.call(BRACO, j.braco_d, br * 0.35)
		gira.call([BRACO[1], BRACO[2]], j.ante_d, br * 0.65)
	var la: Dictionary = _d.lanterna
	var m2 := float(p.get("mirando", 0.0))
	if m2 > 0.0:
		var q: Vector3 = p.mira
		var la_longe := Transform3D(Basis(Vector3.UP, deg_to_rad(float(p.rz))), Vector3(p.x, p.z, -p.y)).affine_inverse() * Vector3(q.x, q.z, -q.y)
		_aponta(l, [PESCOCO, CABECA], j.pescoco, Vector3(0, 0, 1), j.cabeca, la_longe, 0.4 * m2, 0.6)
		_aponta(l, [CABECA], j.cabeca, Vector3(0, 0, 1), j.cabeca, la_longe, 0.9 * m2, 0.8)
		if p.get("luz", 0.0) > 0.0:
			var d := Vector3(la.d[0], la.d[1], la.d[2])
			_aponta(l, BRACO, j.braco_d, d, la.p, la_longe, 0.4 * m2, 0.8)
			_aponta(l, [BRACO[1], BRACO[2]], j.ante_d, d, la.p, la_longe, 0.75 * m2, 1.2)
			_aponta(l, [BRACO[2]], j.mao_d, d, la.p, la_longe, 0.96 * m2, 0.9)
	var s := PackedVector4Array()
	s.resize(N * 3)
	for i in N:
		var t: Transform3D = l[i]
		s[i * 3] = Vector4(t.basis.x.x, t.basis.y.x, t.basis.z.x, t.origin.x)
		s[i * 3 + 1] = Vector4(t.basis.x.y, t.basis.y.y, t.basis.z.y, t.origin.y)
		s[i * 3 + 2] = Vector4(t.basis.x.z, t.basis.y.z, t.basis.z.z, t.origin.z)
	var mao: Transform3D = l[BRACO[2]]
	return {"osso": s, "luz": [mao * Vector3(la.p[0], la.p[1], la.p[2]), (mao.basis * Vector3(la.d[0], la.d[1], la.d[2])).normalized()]}
