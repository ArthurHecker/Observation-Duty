extends Node
## Perfil salvo: noites abertas, notas, evidências, fichas, finais, opções. Grava num temporário e troca de nome;
## guarda a última cópia boa. Arquivo estragado não trava o jogo.

const ARQ := "user://perfil.json"
const COPIA := "user://perfil.bom.json"
const VERSAO := 1
signal mudou

var d := {}
var _bom := false                          # o arquivo em disco foi lido sem erro (ou acabou de ser gravado)


func _novo() -> Dictionary:
	return {"versao": VERSAO, "noite": 1, "jogadas": 0, "melhor": {}, "evidencias": [], "fichas": [], "gente": [], "finais": [], "prologo": false,
		"tutorial": false, "aviso": false, "pesadelo": {}, "dias": [], "opcoes": {}, "manual": 0, "vistas": {}, "lidos": [], "perdeu": {},
		"vales": 0, "ganhou": 0, "melhorias": {}, "cobriu": {}, "vozes": []}


func _init() -> void:
	carrega()


func carrega() -> void:
	d = _novo()
	for a in [ARQ, COPIA]:
		if not FileAccess.file_exists(a):
			continue
		var j := JSON.new()
		if j.parse(FileAccess.get_file_as_string(a)) == OK and j.data is Dictionary and j.data.has("versao"):
			var lido: Dictionary = j.data
			for k in d:
				if lido.has(k) and typeof(lido[k]) == typeof(d[k]) or (lido.has(k) and d[k] is int and lido[k] is float):
					d[k] = lido[k]
			d.noite = clampi(int(d.noite), 1, 3)
			_bom = a == ARQ
			return


func salva() -> void:
	var tmp := ARQ + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify(d))
	f.close()
	var dir := DirAccess.open("user://")
	if _bom and FileAccess.file_exists(ARQ):              # arquivo estragado não passa por cima da cópia boa
		if dir.file_exists("perfil.bom.json"):
			dir.remove("perfil.bom.json")
		dir.copy(ARQ, COPIA)
	dir.rename(tmp, ARQ)
	_bom = true
	if OS.has_feature("web"):
		JavaScriptBridge.force_fs_sync()
	mudou.emit()


func apaga() -> void:
	var op: Dictionary = d.opcoes
	d = _novo()
	d.opcoes = op
	d.aviso = true
	salva()


func tem(lista: String, id: String) -> bool:
	return d[lista].has(id)


## Junta um item a uma lista (evidencias, fichas, gente, finais). Devolve se era novo; evidência e ficha salvam na hora.
func junta(lista: String, id: String) -> bool:
	if d[lista].has(id):
		return false
	d[lista].append(id)
	salva()
	return true


## O que apareceu nesta partida (aparições e acontecimentos), com o número dela.
func viu(ids: Array) -> void:
	for id in ids:
		d.vistas[id] = int(d.jogadas)


## Quanto cada coisa já vista pesa no próximo sorteio: a da última partida quase não volta, e vai voltando com o tempo. O que nunca veio pesa 1.
func pesos() -> Dictionary:
	var r := {}
	for id in d.vistas:
		r[id] = [0.02, 0.08, 0.25, 0.5, 0.8][clampi(int(d.jogadas) - int(d.vistas[id]), 0, 4)]
	return r


## Vales do Véu: os que dá para gastar e, em "ganhou", todos os que já vieram.
func paga(quanto: int) -> void:
	d.vales = int(d.vales) + quanto
	d.ganhou = int(d.ganhou) + quanto


func evidencias_todas() -> bool:
	return d.evidencias.size() >= 12


func nota_noite(chave: String, valor: float, letra: String) -> bool:
	var m: Dictionary = d.melhor.get(chave, {})
	if m.is_empty() or float(m.v) < valor:
		d.melhor[chave] = {"v": valor, "l": letra}
		return true
	return false
