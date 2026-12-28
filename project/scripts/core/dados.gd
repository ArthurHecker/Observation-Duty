class_name Dados
extends RefCounted
## Tudo que o jogo lê de data/*.json, conferido ao abrir. A simulação não sabe nada desta casa além do que está aqui.

const TIPOS := ["movimento", "sumico", "aparicao", "abertura", "luz", "imagem", "aparelho", "invasor", "marca", "sombra", "presenca", "fantasma", "corpo", "sangue", "som", "interferencia", "buraco"]      # só para o motor: quem joga aponta o lugar, e não o tipo
const NOVA := {"sala": "sala_roca", "vo": "vo_bau", "davi": "davi_trem", "porao": "por_roda", "frente": "frente_anao", "corredor": "cor_fila"}      # uma imagem que só existe na arte nova de cada cômodo
var jogo := {}
var comodos := {}
var ordem: Array = []
var portas := {}                            # as que duas câmeras mostram: porta → {cômodo: [lugar, imagem dela mudada]}
var noites := {}
var anomalias: Array = []
var por_id := {}
var eventos: Array = []
var visitantes := {}
var regras: Array = []
var regras_noite: Array = []                # as que valem numa noite só (core/regra_noite.gd)
var melhorias := {}                         # o Almoxarifado: linhas, preços e poderes (core/efeitos.gd, core/poderes.gd)
var evidencias: Array = []
var evid := {}
var visuais := {}
var caminhos := {}
var fantasmas := {}                         # quem a câmera fantasma mostra: figura → {comodo, q: [[x0, y0, x1, y1, distância]…], v: ângulos}
var planta := {}                            # a planta desenhada no mapa: medidas dos cômodos e móveis (ui/jogo/planta.gd)
var moradores := {}                         # os da casa, que ela mostra sem que nada tenha mudado: cômodo → quem fica ali (core/moradores.gd)
var arte := {}
var exige_arte := true
var sem_ver: Array = []                    # aparições que este aparelho não consegue mostrar: não nascem
var chao := {}                             # por onde se pisa em cada cômodo, e a câmera dele (tools/blender/chao_livre.py)
var roubo := {}                            # o que cada etapa de um roubo pede (core/ladroes.gd)
var regioes := {}                          # onde cada aparição aparece na imagem, para o alfinete (tools/regioes.py)
var erros: Array[String] = []


static func le(caminho: String) -> Variant:
	var f := FileAccess.open(caminho, FileAccess.READ)
	return null if f == null else JSON.parse_string(f.get_as_text())


func abre() -> Dados:
	var pega := func(n: String) -> Variant:
		var v: Variant = le("res://data/%s.json" % n)
		if v == null:
			erros.append("data/%s.json não abre" % n)
			return {}
		return v
	jogo = pega.call("game")
	var r: Dictionary = pega.call("rooms")
	ordem = r.ordem
	comodos = r.comodos
	portas = r.get("portas", {})
	noites = pega.call("nights")
	anomalias = pega.call("anomalies")
	eventos = pega.call("events")
	visitantes = pega.call("visitors")
	regras = pega.call("rules")
	regras_noite = pega.call("night_rules")
	melhorias = pega.call("upgrades")
	evidencias = pega.call("evidence")
	visuais = pega.call("visuais")
	caminhos = pega.call("paths")
	fantasmas = pega.call("fantasmas")
	moradores = pega.call("moradores")
	planta = pega.call("planta")
	regioes = pega.call("regioes")
	chao = pega.call("chao")
	roubo = pega.call("roubo")
	var a: Variant = le("res://assets/placas/indice.json")
	arte = a if a is Dictionary else {}
	for f in fantasmas.keys():
		if not _sala_nova(fantasmas[f].comodo):
			fantasmas.erase(f)
	for x in anomalias:
		por_id[x.id] = x
	for x in evidencias:
		evid[x.id] = x
	_confere()
	return self


func _confere() -> void:
	for a in anomalias:
		if not TIPOS.has(a.tipo):
			erros.append("%s: tipo %s não existe" % [a.id, a.tipo])
		if a.comodo != "*" and not comodos.has(a.comodo):
			erros.append("%s: cômodo %s não existe" % [a.id, a.comodo])
		if not ["S", "M", "O"].has(a.grav):
			erros.append("%s: gravidade %s" % [a.id, a.grav])
		if not [1, 2, 3].has(int(a.get("forca", 0))):
			erros.append("%s: sem força (1 leve, 2 estranha, 3 medonha)" % a.id)
		for v in a.get("viz", []):
			if not portas.get(a.get("porta", ""), {}).has(v[0]) or portas[a.porta][v[0]][1] != v[2]:
				erros.append("%s: a porta %s não aparece em %s como %s" % [a.id, a.get("porta", ""), v[0], v[2]])
	for p in portas:
		for c in portas[p]:
			if not comodos.has(c):
				erros.append("porta %s: cômodo %s não existe" % [p, c])
			elif portas[p][c][1] != "" and not por_id.has(portas[p][c][1]) and visuais.get(portas[p][c][1], {}).get("tipo", "") != "aberta":
				erros.append("porta %s: a imagem %s não é de porta" % [p, portas[p][c][1]])
	for e in eventos:
		if e.has("anomalia") and not por_id.has(e.anomalia):
			erros.append("evento %s: anomalia %s não existe" % [e.id, e.anomalia])
		for id in imagens(e):
			if not por_id.has(id):
				erros.append("evento %s: %s não existe" % [e.id, id])
	for c in comodos:
		for v in comodos[c].vizinhos:
			if not comodos.has(v):
				erros.append("%s: vizinho %s não existe" % [c, v])
	for e in evidencias:
		if e.has("anomalia") and not por_id.has(e.anomalia):
			erros.append("%s: anomalia %s não existe" % [e.id, e.anomalia])
	for e in eventos:
		if e.has("visita") and not visitantes.has(e.visita):
			erros.append("evento %s: a visita %s não existe" % [e.id, e.visita])
	for v in visitantes:
		var r: Dictionary = visitantes[v].get("abrir", {})
		if r.has("anomalia") and not por_id.has(r.anomalia):
			erros.append("visita %s: %s não existe" % [v, r.anomalia])


## A imagem de uma porta e, se ela é das que duas câmeras mostram, a do outro lado também: [[cômodo, imagem], …]
func dois_lados(c: String, img: String) -> Array:
	for p in portas:
		if portas[p].get(c, ["", ""])[1] == img:
			return portas[p].keys().filter(func(k): return portas[p][k][1] != "").map(func(k): return [k, portas[p][k][1]])
	return [[c, img]]


## Tem imagem (ou é som, luz, truque de câmera)? Sem arte pronta, não nasce no jogo. Com "onde", a imagem tem de ser a daquele cômodo.
func tem_visual(id: String, onde := "") -> bool:
	if sem_ver.has(id):
		return false
	if not exige_arte:
		return true
	var v: Dictionary = visuais.get(id, {})
	if v.get("tipo", "") == "fantasma":
		return fantasmas.has(v.fantasma.fig)
	if v.get("sem_arte", false):
		return true
	var img: String = v.get("imagem", id)
	for c in arte:
		if arte[c].has(img) and onde in ["", c]:
			return true
	return false


## Dá para ver Ela andando neste cômodo?
func tem_ela(c: String) -> bool:
	return not exige_arte or arte.get(c, {}).has("ela_" + c)


## Acontecimento que depende de imagem (a da aparição, o retrato da visita) só entra no sorteio com ela pronta.
func pronto(e: Dictionary) -> bool:
	if not exige_arte:
		return true
	if imagens(e).any(func(id): return not tem_visual(id)):
		return false
	return not e.has("visita") or ResourceLoader.exists("res://assets/gente/%s.webp" % visitantes[e.visita].rosto)


## As aparições de que um acontecimento precisa: a dele, ou todas as etapas de um roubo e o corpo que fica.
static func imagens(e: Dictionary) -> Array:
	var l: Array = [e.anomalia] if e.has("anomalia") else []
	for q in e.get("etapas", []):
		l.append(q[0])
	if e.has("corpo"):
		l.append(e.corpo)
	return l


## Os fantasmas foram postos nos cômodos já com os móveis novos: num cômodo ainda com a arte antiga ficariam fora do lugar.
func _sala_nova(c: String) -> bool:
	return not NOVA.has(c) or arte.get(c, {}).has(NOVA[c])


## A noite n; ou, com cobertura, o plantão curto daquela dificuldade, que usa a casa da noite n das três às seis.
func da_noite(n: int, cobertura := 0) -> Dictionary:
	var d: Dictionary = noites.comum.duplicate(true)
	d.merge(noites[str(n)].duplicate(true), true)
	if cobertura > 0:
		for q in [noites.cobertura.comum, noites.cobertura[str(cobertura)]]:
			for k in q:
				if q[k] is Dictionary and d.get(k) is Dictionary and k != "sorteio":
					d[k] = d[k].merged(q[k], true)
				else:
					d[k] = q[k].duplicate(true) if q[k] is Dictionary or q[k] is Array else q[k]
	if exige_arte:                                                 # câmera cuja imagem ainda não foi feita não aparece no posto
		d.cameras = d.cameras.filter(func(c): return c == "guarita" or arte.has(c))
	return d
