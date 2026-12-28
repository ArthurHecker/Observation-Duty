class_name Guarda
extends RefCounted
## O turno guardado: quem sai no meio da noite encontra a casa como deixou. A simulação inteira vira dados simples e volta deles.
## Vale para tudo o que for variável de um objeto de core/, inclusive o que ainda não existe: não há lista de campos para manter em dia.
## Morrer, ou chegar ao fim do turno, apaga.

const ARQ := "user://turno.sav"
const VERSAO := 1
const MARCA := 0x31335654                  # os quatro primeiros bytes: sem eles, não é um turno


# ── a simulação em dados ──
static func _campos(o: Object) -> Array:
	return o.get_property_list().filter(func(p): return p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE).map(func(p): return String(p.name))


## Guarda um valor. O mesmo dicionário em dois lugares continua sendo um só: "ja" sabe quem já foi (conteúdo → [[ele, número]]).
static func _poe(v: Variant, db: Dados, ja: Dictionary, conta: Array) -> Variant:
	if v is Object or v is Callable:
		if v is Dados:
			return {"@": "db"}
		if v is RandomNumberGenerator:
			return {"@": "rnd", "a": v.seed, "b": v.state}
		if v is RefCounted and v.get_script() != null:
			var d := {}
			for k in _campos(v):
				d[k] = _poe(v.get(k), db, ja, conta)
			return {"@": "obj", "v": d}
		return null
	if not (v is Dictionary or v is Array):
		return v
	if v is Dictionary and v.has("id") and v.id is String and db.por_id.has(v.id) and is_same(v, db.por_id[v.id]):      # a ficha de uma aparição: basta o nome dela
		return {"@": "def", "id": v.id}
	var h: int = v.hash()
	for q in ja.get(h, []):
		if is_same(q[0], v):
			return {"@": "o", "n": q[1]}
	var n: int = conta[0]
	conta[0] = n + 1
	ja.get_or_add(h, []).append([v, n])
	if v is Array:
		return {"@": "l", "n": n, "v": v.map(func(x): return _poe(x, db, ja, conta))}
	return {"@": "d", "n": n, "k": v.keys().map(func(x): return _poe(x, db, ja, conta)), "v": v.values().map(func(x): return _poe(x, db, ja, conta))}


## Devolve um valor. "atual" é o que está no lugar dele numa noite recém-aberta: objeto não se troca, se preenche.
static func _tira(q: Variant, db: Dados, feitos: Dictionary, atual: Variant = null) -> Variant:
	if not (q is Dictionary and q.has("@")):
		return q
	match q["@"]:
		"db":
			return db
		"rnd":
			if atual is RandomNumberGenerator:
				atual.seed = q.a
				atual.state = q.b
			return atual
		"def":
			return db.por_id.get(q.id)
		"obj":
			if atual == null:
				return null
			for k in q.v:
				if k in atual:
					var velho: Variant = atual.get(k)
					var novo: Variant = _tira(q.v[k], db, feitos, velho)
					if not (velho is Object):
						atual.set(k, novo)
			return atual
		"o":
			return feitos.get(q.n)
		"l":
			var l := []
			feitos[q.n] = l
			for x in q.v:
				l.append(_tira(x, db, feitos))
			return l
		"d":
			var d := {}
			feitos[q.n] = d
			for i in q.k.size():
				d[_tira(q.k[i], db, feitos)] = _tira(q.v[i], db, feitos)
			return d
	return null


static func empacota(s: NightSim) -> Dictionary:
	return _poe(s, s.db, {}, [0])


## Põe a noite guardada em cima de uma recém-aberta com as mesmas opções. Falso: alguma aparição dela não existe mais (o jogo mudou), e não dá para voltar.
static func desempacota(s: NightSim, q: Dictionary) -> bool:
	_tira(q, s.db, {}, s)
	return s.ativas.all(func(a): return a is Dictionary and a.get("def") is Dictionary) and (s.director.armado.is_empty() or s.director.armado.get("def") is Dictionary)


# ── o arquivo ──
## op: com que opções a noite foi aberta · sim: a noite · tela: o que só a tela sabe
static func salva(op: Dictionary, s: NightSim, tela: Dictionary) -> bool:
	var tmp := ARQ + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_32(MARCA)
	f.store_var({"versao": VERSAO, "op": op, "sim": empacota(s), "tela": tela, "noite": s.noite, "cobertura": s.cobertura, "pesadelo": s.pesadelo, "hora": s.relogio()})
	f.close()
	DirAccess.open("user://").rename(tmp, ARQ)
	if OS.has_feature("web"):
		JavaScriptBridge.force_fs_sync()
	return true


## O que há guardado, ou {}. Arquivo estragado ou de outra versão não atrapalha: é como se não houvesse.
static func le() -> Dictionary:
	if not FileAccess.file_exists(ARQ):
		return {}
	var f := FileAccess.open(ARQ, FileAccess.READ)
	if f == null or f.get_length() < 12 or f.get_32() != MARCA:
		return {}
	var q: Variant = f.get_var()
	return q if q is Dictionary and q.get("versao", 0) == VERSAO and q.has("sim") and q.has("op") else {}


static func apaga() -> void:
	if FileAccess.file_exists(ARQ):
		DirAccess.open("user://").remove("turno.sav")
		if OS.has_feature("web"):
			JavaScriptBridge.force_fs_sync()
