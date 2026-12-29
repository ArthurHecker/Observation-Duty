extends Node
## Cada anomalia muda a imagem o bastante? Compara a câmera com e sem ela, a 640 × 360, antes do filtro (sem grão).
## Quem percebe o olhar é medido também em cada fase: a imagem tem de avisar antes de matar.
## Guarda as folhas em docs/prints/anomalias/<comodo>.png (pares: sem | com). comodo=vo limita a um cômodo; so=id,id a estas aparições (e não grava folha).
## portas=1: só as portas que o cômodo vizinho mexe, sem gravar folha.

## A medida é só de claro e escuro, no infravermelho da rodada 10. O S são as mudanças pequenas de objeto, as mais difíceis do jogo de propósito.
const META := {"S": 0.10, "M": 0.17, "O": 0.45}
## Olhos que brilham no escuro: ponto pequeno e muito claro, que se vê de longe.
const PONTOS := {"por_olhos_potes": 0.04, "cor_olhos_fundo": 0.05, "jar_olhos_mata": 0.10, "davi_olhos_cama": 0.03}
var ruins := 0
var so := ""
var so_portas := false
var so_ids: PackedStringArray = []


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		if x.begins_with("comodo="):
			so = x.substr(7)
		elif x.begins_with("so="):
			so_ids = x.substr(3).split(",")
		so_portas = so_portas or x == "portas=1"
	var d: Dados = DB.dados
	var pasta := ProjectSettings.globalize_path("res://").path_join("../docs/prints/anomalias")
	DirAccess.make_dir_recursive_absolute(pasta)
	for c in d.arte:
		if (so != "" and c != so) or not d.comodos.has(c):
			continue
		var f := MonitorCam.new()
		add_child(f)
		f.size = Vector2(640, 360)
		f.fps = 1000.0
		var pares := []
		for a in ([] if so_portas else d.anomalias):
			if not so_ids.is_empty() and not so_ids.has(a.id):
				continue
			var ids: Array = d.arte[c]
			if (a.comodo != c and a.comodo != "*") or not d.tem_visual(a.id) or a.id in ["lav_quarto", "cam_fora"] or int(a.get("encara", 0)) == 2 or String(a.id).begins_with("int_"):
				continue
			var v: Dictionary = d.visuais.get(a.id, {})
			if v.get("tipo", "") in ["som", "calor"] or (not ids.has(v.get("imagem", a.id)) and not v.get("sem_arte", false)):
				continue
			if v.get("tipo", "") == "ela_anda" and not ids.has("ela_" + c):
				continue
			if v.get("tipo", "") == "fantasma":                       # só a câmera fantasma mostra: mede cada quadro, em cada noite
				await _fantasma(f, d, a, v.fantasma, pares)
				continue
			var n := int(a.noites[-1])
			f.noite = n
			f.mostra(c, false)
			var na_termica: bool = a.get("ferramenta", "") == "term"
			var base := await _tira(f, {"anoms": [], "term": na_termica})
			var melhor := 0.0
			var quando := 2.0
			var img: Image
			for t in [2.0, 5.6, 6.3, 8.1, 12.0, 20.0]:              # o que balança ou respira precisa de mais de um instante
				var com := await _tira(f, {"anoms": [{"id": a.id, "t": t, "sem": 0, "passo": 1}], "term": na_termica})
				var m := _muda(base, com)
				if m > melhor or img == null:
					melhor = m
					img = com
					quando = t
			var pede: float = PONTOS.get(a.id, META[a.grav]) * (0.85 if v.get("tipo", "") in ["vaivem_q", "passos", "sequencia"] else (0.75 if c == "corredor" and v.get("tipo", "") == "ela_anda" else 1.0))      # o que se mexe sozinho já chama o olho; Ela entra no corredor pelo fundo, pequena
			var passou: bool = melhor >= pede * 0.92      # a medida oscila um pouco com o chiado
			if not passou:
				ruins += 1
			print("%s %s %s %.2f%% (pede %.2f%%)" % ["ok" if passou else "FALHA", a.id, a.grav, melhor, pede])
			pares.append([a.id, base, img])
			if int(a.get("encara", 0)) > 0 and not na_termica:
				await _percebe(f, a, quando, img, pares, melhor)
		if so_ids.is_empty():
			await _portas(f, d, c, pares)
		if not pares.is_empty() and not so_portas and so_ids.is_empty():
			_folha(pares).save_png(pasta.path_join(c + ".png"))
		f.queue_free()
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


## Entorta o pescoço, chega perto, cobre a lente: cada fase muda mais a imagem do que a anterior. O foco que se fecha em volta não conta aqui.
func _percebe(f: MonitorCam, a: Dictionary, t: float, parado: Image, pares: Array, dela := 1.0) -> void:
	var v := Visual.de(a.id, t, 0, f.placa, f.noite, {"id": a.id, "t": t, "passo": 1})
	if a.id not in Chega.PARADAS and (v.recs.is_empty() or f.placa.gente(v.recs[0].id, f.noite, v.recs[0].q).is_empty()):      # uma cena que acontece: só no fim dela há quem perceba
		t = 60.0
		v = Visual.de(a.id, t, 0, f.placa, f.noite, {"id": a.id, "t": t, "passo": 1})
		parado = await _tira(f, {"anoms": [{"id": a.id, "t": t, "sem": 0, "passo": 1}]})
	if a.id in Chega.PARADAS or v.recs.is_empty() or f.placa.gente(v.recs[0].id, f.noite, v.recs[0].q).is_empty():
		print("ok %s percebe o olhar: %s" % [a.id, "presa ao lugar, só os olhos acendem" if a.id in Chega.PARADAS else "espera o recorte de quem se mexe"])
		return
	var l := []
	var passou := true
	var pouco: float = 0.5 * PONTOS.get(a.id, clampf(0.1 * dela, 0.06, 0.08))                # ninguém mais cresce na imagem: o que avisa é o pescoço e o corpo que se vira
	for q in [[Encara.MEXE, 0.95, pouco * 0.6], [Encara.PERTO, 0.95, pouco], [Encara.LENTE, 0.04, pouco]]:      # na lente a imagem inteira já se fechou em volta: isto é só o corpo
		var com := await _tira(f, {"anoms": [{"id": a.id, "t": t, "sem": 0, "passo": 1, "encara": [q[0], q[1]], "eu": true}]})
		l.append(_muda(parado, com))
		passou = passou and l[-1] >= q[2]
		if q[0] == Encara.PERTO:
			pares.append([a.id, parado, com])
	if not passou:
		ruins += 1
	print("%s %s percebe o olhar: %s" % ["ok" if passou else "FALHA", a.id, "  ".join(l.map(func(x): return "%.2f%%" % x))])


## A porta que o cômodo vizinho mexe tem de se ver também daqui, em cada noite em que pode acontecer. Daqui ela aparece de lado, mais estreita: vale três quartos do que a gravidade da coisa pede.
func _portas(f: MonitorCam, d: Dados, c: String, pares: Array) -> void:
	var pede := {}                                                  # imagem → {noite: quanto}
	for a in d.anomalias:
		for v in a.get("viz", []).filter(func(q): return q[0] == c):
			for n in a.noites:
				if not pede.has(v[2]):
					pede[v[2]] = {}
				pede[v[2]][int(n)] = maxf(pede[v[2]].get(int(n), 0.0), META[a.grav] * 0.75)
	for id in pede:
		if not d.arte[c].has(id):
			print("ok %s em %s: espera a arte" % [id, c])
			continue
		for n in pede[id]:
			f.noite = n
			f.mostra(c, false)
			var base := await _tira(f, {"anoms": []})
			var com := await _tira(f, {"anoms": [{"id": id, "t": 10.0, "abre": 1.0, "n": 1}]})
			var m := _muda(base, com)
			if m < pede[id][n]:
				ruins += 1
			print("%s %s em %s, noite %d: %.2f%% (pede %.2f%%)" % ["ok" if m >= pede[id][n] else "FALHA", id, c, n, m, pede[id][n]])
			pares.append([id, base, com])


func _fantasma(f: MonitorCam, d: Dados, a: Dictionary, quem: Dictionary, pares: Array) -> void:
	var qs: Array = d.fantasmas.get(quem.fig, {}).get("q", [])
	if qs.is_empty():
		print("ok %s: espera a arte" % a.id)
		return
	for n in a.noites:
		f.noite = int(n)
		f.mostra(a.comodo, false)
		var base := await _tira(f, {"anoms": [], "fant": true})
		var l := []
		for k in qs.size():
			var e := {"anoms": [], "fant": true}
			CenaCam._poe_quem(e, quem, qs, [[k, 1.0, "a"]], 1.0)
			var com := await _tira(f, e)
			l.append(_muda(base, com))
			if n == a.noites[-1]:
				pares.append([a.id, base, com])
		var passou: bool = l.min() >= META.S * 0.85 and l.max() >= META[a.grav] * 0.85
		if not passou:
			ruins += 1
		print("%s %s noite %d %s" % ["ok" if passou else "FALHA", a.id, int(n), "  ".join(l.map(func(x): return "%.2f%%" % x))])


func _tira(f: MonitorCam, e: Dictionary) -> Image:
	f.atualiza(e)
	for i in 3:
		await RenderingServer.frame_post_draw
	var i := f.retrato()
	i.convert(Image.FORMAT_L8)
	return i


func _muda(a: Image, b: Image) -> float:
	var x := a.get_data()
	var y := b.get_data()
	var n := 0
	for i in x.size():
		if absi(x[i] - y[i]) > 12:
			n += 1
	return 100.0 * n / x.size()


func _folha(p: Array) -> Image:
	var w := 480
	var h := 270
	var col := 2
	var t := Image.create(w * 2 * col + 12, (h + 6) * ceili(p.size() / float(col)), false, Image.FORMAT_L8)
	for i in p.size():
		for k in 2:
			var q: Image = p[i][1 + k].duplicate()
			q.resize(w, h, Image.INTERPOLATE_LANCZOS)
			t.blit_rect(q, Rect2i(0, 0, w, h), Vector2i((i % col) * (w * 2 + 12) + k * w, (i / col) * (h + 6)))
	return t
