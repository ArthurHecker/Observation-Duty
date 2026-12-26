extends Node
## Salvamento: arquivo estragado não trava, volta a última cópia boa, e evidência e ficha gravam na hora.

var _falhas := 0


func ve(ok: bool, o: String) -> void:
	print(("ok " if ok else "FALHA ") + o)
	if not ok:
		_falhas += 1


func _escreve(arq: String, t: String) -> void:
	var f := FileAccess.open(arq, FileAccess.WRITE)
	f.store_string(t)
	f.close()


func _novo_perfil() -> Node:
	return load("res://scripts/autoload/profile.gd").new()


func _ready() -> void:
	# guarda o perfil de verdade de quem está rodando o teste
	var antes := {}
	for a in [Profile.ARQ, Profile.COPIA]:
		antes[a] = FileAccess.get_file_as_bytes(a) if FileAccess.file_exists(a) else null
	for a in antes:
		if FileAccess.file_exists(a):
			DirAccess.remove_absolute(a)
	var p := _novo_perfil()
	ve(p.d.noite == 1 and p.d.evidencias.is_empty(), "sem arquivo: perfil novo")
	p.junta("evidencias", "E1")
	p.free()
	p = _novo_perfil()
	ve(p.tem("evidencias", "E1"), "evidência gravada na hora")
	ve(not p.junta("evidencias", "E1"), "evidência repetida não conta de novo")
	p.d.noite = 3
	p.junta("fichas", "coz_geladeira")                       # segunda gravação: agora existe a cópia boa
	p.free()
	for lixo in ["", "{", "[1,2", "\u0001\u0002lixo", "{\"noite\": 2}", "42"]:
		_escreve(Profile.ARQ, lixo)
		p = _novo_perfil()
		ve(p.tem("evidencias", "E1"), "arquivo estragado (%s): volta a cópia boa" % lixo.c_escape().left(12))
		p.salva()                                                # gravar por cima do estragado não pode estragar a cópia
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(Profile.COPIA))
		ve(j is Dictionary and j.get("evidencias", []).has("E1"), "a cópia boa continua boa")
		p.free()
	_escreve(Profile.ARQ, "lixo")
	_escreve(Profile.COPIA, "lixo")
	p = _novo_perfil()
	ve(p.d.noite == 1 and p.d.evidencias.is_empty(), "os dois estragados: começa de novo, sem travar")
	p.free()
	_escreve(Profile.ARQ, JSON.stringify({"versao": 1, "noite": 9, "evidencias": "texto", "finais": ["sol"], "coisa": 3}))
	p = _novo_perfil()
	ve(p.d.noite == 3 and p.d.evidencias is Array and p.d.finais == ["sol"] and not p.d.has("coisa"), "campo com tipo errado é ignorado; noite fora da faixa é corrigida")
	for i in 12:
		p.junta("evidencias", "E%d" % (i + 1))
	ve(p.evidencias_todas(), "com 12 evidências o final verdadeiro abre")
	# o que já apareceu volta aos poucos, e continua anotado depois de fechar o jogo
	p.d.vistas = {}
	p.d.jogadas = 5
	p.viu(["coz_geladeira", "nelson_1"])
	ve(p.pesos() == {"coz_geladeira": 0.02, "nelson_1": 0.02}, "o que apareceu na última partida quase não volta na próxima")
	var volta := []
	for i in 6:
		p.d.jogadas = 5 + i
		volta.append(p.pesos().coz_geladeira)
	ve(volta == [0.02, 0.08, 0.25, 0.5, 0.8, 0.8], "e pesa mais a cada partida que passa %s" % [volta])
	p.viu(["coz_geladeira"])
	ve(p.pesos().coz_geladeira == 0.02 and p.pesos().nelson_1 == 0.8 and not p.pesos().has("sala_radio"), "apareceu de novo: volta ao começo; o que nunca veio nem entra na conta")
	p.salva()
	var q := _novo_perfil()
	var iguais: bool = q.pesos().size() == 2 and is_equal_approx(q.pesos().coz_geladeira, 0.02) and is_equal_approx(q.pesos().nelson_1, 0.8)
	q.free()
	ve(iguais, "fechou e abriu o jogo: a conta é a mesma")
	var de_verdade: Dictionary = Profile.d.duplicate(true)           # os capítulos leem o Perfil do jogo
	Profile.d.merge({"prologo": true, "noite": 1, "evidencias": [], "finais": ["contaminado"], "lidos": []}, true)
	ve(Historia.novos() == ["VEU", "NUMEROS", "MANHA"] and not Historia.terminou(), "perder uma noite não abre o fim da história")
	Profile.d.finais = ["contaminado", "transferencia"]
	ve(Historia.novos().size() == 9 and Historia.terminou(), "chegar a um final abre todos os capítulos")
	Profile.d = de_verdade
	p.apaga()
	ve(p.d.evidencias.is_empty() and p.d.noite == 1 and p.d.aviso, "apagar progresso")
	p.free()
	for a in antes:
		if antes[a] == null:
			if FileAccess.file_exists(a):
				DirAccess.remove_absolute(a)
		else:
			var f := FileAccess.open(a, FileAccess.WRITE)
			f.store_buffer(antes[a])
			f.close()
	print("resultado: %d falha(s)" % _falhas)
	get_tree().quit(1 if _falhas else 0)
