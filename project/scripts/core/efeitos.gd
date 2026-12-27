class_name Efeitos
extends RefCounted
## O que muda as contas desta noite: o material comprado no Almoxarifado, quem você deixou entrar e a regra de hoje. Cada fonte traz alguns números, e aqui
## eles se juntam. As chaves estão em data/upgrades.json, data/visitors.json e data/night_rules.json; quem usa cada uma é a parte do núcleo que ela muda.

var fixos: Array = []                      # valem a noite inteira: [{chave: número}]
var soltos: Array = []                     # valem por um tempo: [{id, ate, dura, de: {chave: número}, bom}]


func poe(de: Dictionary) -> void:
	if not de.is_empty():
		fixos.append(de)


## Começa um efeito com hora para acabar. O mesmo de novo recomeça a contagem.
func por(s: NightSim, id: String, de: Dictionary, dura: float, bom: bool) -> void:
	soltos = soltos.filter(func(q): return q.id != id)
	soltos.append({"id": id, "ate": s.t + dura, "dura": dura, "de": de, "bom": bom})


func passo(s: NightSim) -> void:
	for q in soltos.duplicate():
		if s.t >= q.ate:
			soltos.erase(q)
			s.avisa("efeito_fim", {"id": q.id, "bom": q.bom})


func _todos() -> Array:
	return fixos + soltos.map(func(q): return q.de)


## Quantas vezes o normal (1 = nada mudou).
func x(k: String) -> float:
	var v := 1.0
	for d in _todos():
		v *= float(d.get(k, 1.0))
	return v


## Quanto a mais, somado (0 = nada mudou).
func soma(k: String) -> float:
	var v := 0.0
	for d in _todos():
		v += float(d.get(k, 0.0))
	return v


func tem(k: String) -> bool:
	return _todos().any(func(d): return d.has(k))
