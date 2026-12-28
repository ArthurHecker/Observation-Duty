class_name Moradores
extends RefCounted
## Quem é da casa, visto pela câmera fantasma: cada um na sua rotina, sem olhar para você (data/moradores.json). Não é ocorrência nem dá pista de quantas há,
## mas quem aponta alguém que viu nunca aponta para nada: a equipe vai, e a pessoa fica um bom tempo sem voltar. Uns nunca saem do lugar (a Vó na cadeira, o Doze às suas costas). Os outros mudam de cômodo de tempos em tempos,
## cada pessoa num lugar só, e às vezes não há ninguém.

const VEZ := 75.0                          # de quanto em quanto tempo eles mudam de lugar (s)
const SOME := 3.0                          # surgem e somem neste tempo, nas pontas da vez
const NINGUEM := 0.7                       # o peso de não haver ninguém
const FICA_FORA := 540.0                   # por quanto tempo não volta quem a equipe tirou (s)
const LEMBRA := 25.0                       # e por quanto tempo vale apontar quem você viu, mesmo com a câmera fantasma já desligada (s)
const CABE := 0.22                         # se uma coisa toma mais do que isto do lugar dele na imagem, ele não está
static var _vezes := {}
static var _cabem := {}                    # contas já feitas: [figura, imagem, noite] → cabe?


## Quem está em "c" agora: [{fig, qs (os quadros por que passa), periodo, pessoa, livre, quanto (0 a 1)}].
static func em(s: NightSim, c: String) -> Array:
	var out := []
	for m in s.db.moradores.get(c, []):
		if m.get("sempre", false) and da_noite(s, m) and not foi(s, m) and cabe(s, c, m):
			out.append(_ficha(m, 1.0))
	var k := floori(s.t / VEZ)
	var m: Dictionary = _da_vez(s, k).get(c, {})
	if not m.is_empty() and not foi(s, m) and cabe(s, c, m):
		var u := s.t - k * VEZ
		out.append(_ficha(m, smoothstep(0.0, SOME, u) * smoothstep(0.0, SOME, VEZ - u)))
	return out


## A equipe tirou esta pessoa dali há pouco?
static func foi(s: NightSim, m: Dictionary) -> bool:
	return m.get("gente", [m.pessoa]).any(func(p): return float(s.idos.get(p, 0.0)) > s.t)


## Quem a câmera fantasma está mostrando agora. Vale por um tempo: ninguém perde o chamado porque a pessoa mudou de cômodo enquanto a bolinha fechava.
static func anota(s: NightSim) -> void:
	if not s.vendo(s.camera) or s.fora_do_ar(s.camera):
		return
	for f in em(s, s.camera):
		if f.quanto > 0.2:
			s.vistos[f.pessoa] = [s.camera, f, s.t]


## As pessoas da casa que o alfinete em p pega.
static func toca(s: NightSim, c: String, p: Vector2, raio: float) -> Array:
	var out := []
	for v in s.vistos.values():
		var q: Array = s.db.fantasmas.get(v[1].fig, {}).get("q", [])
		if v[0] == c and s.t - float(v[2]) <= LEMBRA and float(s.idos.get(v[1].pessoa, 0.0)) <= s.t and v[1].qs.any(func(i): return Mira.no_ret(p, q[mini(int(i), q.size() - 1)], raio)):
			out.append(v[1])
	return out


static func _ficha(m: Dictionary, quanto: float) -> Dictionary:
	return {"fig": m.fig, "qs": m.q, "periodo": float(m.get("periodo", 0.0)), "pessoa": m.pessoa, "gente": m.get("gente", [m.pessoa]), "livre": m.get("livre", false), "quanto": quanto}


## Quem se mexe passa de um quadro ao outro sem salto: [[quadro, quanto dele], …] em t.
static func quadros(f: Dictionary, t: float) -> Array:
	var qs: Array = f.qs
	if qs.size() < 2 or f.periodo <= 0.0:
		return [[int(qs[0]), 1.0]]
	var u := fposmod(t / f.periodo, 1.0) * qs.size()
	var i := int(u) % qs.size()
	var j := (i + 1) % qs.size()
	var v := smoothstep(0.55, 1.0, u - floorf(u))
	return [[int(qs[i]), 1.0]] if qs[i] == qs[j] or v <= 0.0 else [[int(qs[i]), 1.0 - v], [int(qs[j]), v]]


static func da_noite(s: NightSim, m: Dictionary) -> bool:
	return m.noites.any(func(n): return int(n) == s.noite) and s.db.fantasmas.has(m.fig) and (not m.has("desde") or s.t > s.hora_s(m.desde[str(s.noite)]))


## Onde alguma coisa mudou, ele não está: o lugar está tomado, ou é ele mesmo que olha para você. A Vó só fica na cadeira enquanto não sai andando.
static func cabe(s: NightSim, c: String, m: Dictionary) -> bool:
	if m.pessoa == "avo" and (s.ela.solta or s.t >= s.t_escolha):
		return false
	if c == "guarita" and not (s.guarita.outro.is_empty() and s.guarita.vazia.is_empty()):
		return false
	for l in m.lugar:
		if s.ocupado(c, l):
			return false
	return not s.ativas.any(func(a): return a.comodo == c and (s.db.visuais.get(a.id, {}).get("fantasma", {}).get("fig", "") == m.fig or _tomou(s, c, a.id, m)))


## Uma coisa que ocupa na imagem o lugar em que ele aparece: os dois juntos ninguém entenderia.
static func _tomou(s: NightSim, c: String, id: String, m: Dictionary) -> bool:
	var k := [m.fig, id, s.noite]
	if not _cabem.has(k):
		var q: Array = s.db.fantasmas[m.fig].q
		_cabem[k] = Mira.toma(s.db, c, id, s.noite, q[mini(int(m.q[0]), q.size() - 1)]) > CABE
	return _cabem[k]


## Quem está em que cômodo nesta vez: sempre a mesma resposta para a mesma noite, e ninguém em dois lugares.
static func _da_vez(s: NightSim, k: int) -> Dictionary:
	var chave := [s.semente, s.noite, k]
	if _vezes.has(chave):
		return _vezes[chave]
	if _vezes.size() > 60:
		_vezes.clear()
	var r := RandomNumberGenerator.new()
	r.seed = hash(chave)
	var ja := []
	for c in s.cameras:
		for m in s.db.moradores.get(c, []):
			if m.get("sempre", false) and da_noite(s, m):
				ja.append_array(m.get("gente", [m.pessoa]))
	var cs := s.cameras.duplicate()
	for i in range(cs.size() - 1, 0, -1):                          # a ordem também muda: não é sempre o mesmo cômodo que escolhe primeiro
		var j := r.randi_range(0, i)
		var x = cs[i]
		cs[i] = cs[j]
		cs[j] = x
	var q := {}
	for c in cs:
		var l: Array = s.db.moradores.get(c, []).filter(func(m): return not m.get("sempre", false) and da_noite(s, m) and not m.get("gente", [m.pessoa]).any(func(p): return ja.has(p)))
		var soma := NINGUEM
		for m in l:
			soma += float(m.get("peso", 1.0))
		var x := r.randf() * soma
		for m in l:
			x -= float(m.get("peso", 1.0))
			if x < 0.0:
				q[c] = m
				ja.append_array(m.get("gente", [m.pessoa]))
				break
	_vezes[chave] = q
	return q
