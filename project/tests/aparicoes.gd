extends Control
## A pasta Aparicoes: uma página por aparição que vale reporte. De um lado a foto da câmera, com a mudança marcada e a bolinha no melhor lugar;
## do outro, como reportar.
##   tools/aparicoes.sh [comodo=sala] [so=id,id]        (as frases vêm de tools/aparicoes/nomes.txt e das fichas em tools/dados/novas: ver tools/aparicoes/junta.py)
##   cego=1: só a foto com a marca, sem nome nem resposta, e o cômodo normal de cada noite, para alguém dizer o que vê sem saber o que é

const PAG := Vector2(1600, 900)
const FOTO := Rect2(28, 28, 1120, 630)
const COL := Rect2(1176, 28, 396, 844)
const TEMPOS := [2.0, 5.6, 6.3, 8.1, 12.0, 20.0]
const FITA := 273.5 / 14.0                                          # um instante da fita sem nenhuma linha escorregada
var a := {}
var nomes := {}
var marcas := {}                                                     # onde marcar, quando a conta sozinha erra (3ª coluna do nomes.txt)
var mon: MonitorCam
var let: Letreiro
var pag: Control
var ficha := []
var roubo := {}                                                     # o plano do roubo desta página: quem anda, por onde e quando
var epoca := {}                                                      # cenas da história: de quando é cada uma (tools/aparicoes/historia.txt)


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		a[x.get_slice("=", 0)] = x.get_slice("=", 1)
	theme = Tema.pega()
	Router.medidor(false)
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	size = PAG
	var raiz := ProjectSettings.globalize_path("res://").path_join("..")
	for l in FileAccess.get_file_as_string(raiz.path_join("build/aparicoes/nomes.txt")).split("\n"):
		if l.contains(" | ") and not l.begins_with("#"):
			nomes[l.get_slice(" | ", 0)] = l.get_slice(" | ", 1).strip_edges()
			if l.get_slice_count(" | ") > 2:
				marcas[l.get_slice(" | ", 0)] = l.get_slice(" | ", 2).split_floats(",")
	for l in FileAccess.get_file_as_string(raiz.path_join("build/aparicoes/historia.txt")).split("\n"):
		if l.contains(" | ") and not l.begins_with("#"):
			epoca[l.get_slice(" | ", 0)] = l.get_slice(" | ", 1).strip_edges()
	var sai: String = a.get("saida", raiz.path_join("Aparicoes"))
	var so: PackedStringArray = String(a.get("so", "")).split(",", false)
	mon = MonitorCam.new()
	mon.fps = 1000.0
	mon.position = FOTO.position
	mon.size = FOTO.size
	var fundo := Tema.fundo(Color("0b0b0c"))
	add_child(fundo)
	add_child(mon)
	let = Letreiro.new()
	let.em(mon)
	let.position = FOTO.position
	let.size = FOTO.size
	add_child(let)
	var conta := {}
	for d in DB.dados.anomalias:
		var c := _onde(d)
		conta[c] = int(conta.get(c, 0)) + 1
		if (a.has("comodo") and a.comodo != c) or (not so.is_empty() and not so.has(d.id)):
			continue
		if not DB.dados.tem_visual(d.id) or not Placas.existe(c):
			print("SEM ARTE ", d.id)
			continue
		var pasta := sai.path_join("0_camera_zero" if c == "guarita" else "%d_%s" % [int(DB.dados.comodos[c].cam), c])      # 0_guarita é das páginas do que não se reporta (tools/aparicoes/guarita.py)
		DirAccess.make_dir_recursive_absolute(pasta)
		var arq := pasta.path_join("%02d_%s.jpg" % [int(conta[c]), d.id])
		await _pagina(d, c)
		await RenderingServer.frame_post_draw
		if a.has("cego"):
			var nm := pasta.path_join("normal_noite_%d.jpg" % int(_noites(d, c)[0]))
			if not FileAccess.file_exists(nm):
				var tela := get_viewport().get_texture().get_image()      # guarda a foto da aparição antes de limpar a tela
				await _limpa(d, c)
				get_viewport().get_texture().get_image().get_region(Rect2i(FOTO)).save_jpg(nm, 0.9)
				tela.get_region(Rect2i(FOTO)).save_jpg(pasta.path_join("%02d_noite_%d.jpg" % [int(conta[c]), int(_noites(d, c)[0])]), 0.9)
			else:
				get_viewport().get_texture().get_image().get_region(Rect2i(FOTO)).save_jpg(pasta.path_join("%02d_noite_%d.jpg" % [int(conta[c]), int(_noites(d, c)[0])]), 0.9)
			print("PAGINA ", c, " ", "%02d" % int(conta[c]), " | ", d.id)
			continue
		get_viewport().get_texture().get_image().save_jpg(arq, 0.86)
		print("PAGINA ", arq.trim_prefix(sai + "/"), " | ", d.id, " | ", nomes.get(d.id, d.id))
	get_tree().quit()


## O cômodo como é naquela noite, sem marca nenhuma.
func _limpa(d: Dictionary, c: String) -> void:
	for x in pag.get_children():
		x.visible = false
	_para_fita(false)
	await _retrata(d, c, int(_noites(d, c)[0]), "", -1.0)
	let.extra = ""
	_para_fita(true)
	for i in 3:
		await RenderingServer.frame_post_draw


## As noites em que dá para ver isto: a câmera do cômodo precisa já existir (o sótão só entra na terceira).
func _noites(d: Dictionary, c: String) -> Array:
	return d.noites.filter(func(k): return DB.dados.noites[str(int(k))].cameras.has(c))


## As que aparecem em qualquer câmera ficam na pasta do cômodo onde se veem melhor.
func _onde(d: Dictionary) -> String:
	if d.comodo != "*":
		return d.comodo
	return {"ela_anda": "corredor", "lav_quarto": "sala", "int_dia": "cozinha", "int_gira": "sala", "int_rosto_lente": "vo"}.get(d.id, "sala")


func _pagina(d: Dictionary, c: String) -> void:
	if pag != null:
		pag.queue_free()
	pag = Control.new()
	pag.size = PAG
	add_child(pag)
	_para_fita(false)
	var n := int(_noites(d, c)[0])
	var fer: String = d.get("ferramenta", "")
	var vis: Dictionary = DB.dados.visuais.get(d.id, {})
	mon.noite = n
	mon.mostra(c, false)
	roubo = Ladroes.ensaio(DB.dados, d.id) if d.tipo == "invasor" else {}
	var base := await _retrata(d, c, n, fer, -1.0)
	var melhor := -1.0
	var tempos: Array = TEMPOS if roubo.is_empty() else range(4, int(roubo.dura) - 2, 3)
	var t_bom := float(tempos[0])
	if fer != "mic":
		var m := 0.0
		for t in tempos:
			var com := await _retrata(d, c, n, fer, t)
			m = _muda(base, com) * (1.0 + 2.0 * _homens(c, float(t)))               # no roubo, o instante em que todos aparecem bem
			if m > melhor * 1.08:
				melhor = m
				t_bom = t
		if vis.get("tipo", "") == "sequencia" and m > melhor * 0.7:          # quem sobe devagar de trás da poltrona só mostra o rosto no fim
			t_bom = float(tempos[-1])
	var normal := await _filtrada(d, c, n, "", -1.0)
	var quem: ImageTexture = null
	if vis.has("fantasma") and vis.get("tipo", "") != "fantasma":
		quem = await _filtrada(d, c, n, "fant", 9.0)
	var com := await _retrata(d, c, n, fer, t_bom if fer != "mic" else -1.0)
	let.titulo = "CAM %d  %s" % [int(DB.dados.comodos[c].cam), tr("CAM_" + c)]
	let.data = DB.dados.noites[str(n)].data if d.id != "vo_1979" else "24-12-1979"
	let.hora = "%02d:%02d:%02d" % [_hora(d, n), absi(hash(d.id + "m")) % 60, absi(hash(d.id + "s")) % 60]
	let.extra = {"ir": "IR", "term": tr("F_TERM").to_upper(), "fant": tr("F_FANT").to_upper(), "mic": tr("F_MIC").to_upper()}.get(fer, "")
	let.rec = true
	let.play = d.id == "int_repete"                                    # gravação passando de novo: PLAY no lugar de REC
	var rs: Array[Rect2] = []
	if fer == "mic":
		_so_som()
	else:
		var img := _imagem(d, c)
		rs = _onde_mudou(base, com, (func(p: Vector2): return Mira.toca(DB.dados, c, img, n, p, true, 0.0)) if roubo.is_empty() else Callable())
		if marcas.has(d.id) and roubo.is_empty():
			rs.clear()
			for k in range(0, marcas[d.id].size(), 4):
				rs.append(Rect2(marcas[d.id][k], marcas[d.id][k + 1], marcas[d.id][k + 2] - marcas[d.id][k], marcas[d.id][k + 3] - marcas[d.id][k + 1]))
		for r in rs:
			_marca(Rect2(FOTO.position + r.position * FOTO.size, r.size * FOTO.size))
	var lugar := Mira.onde(DB.dados, c, _imagem(d, c), n)
	var ponta := Vector2(0.5, 0.5) if lugar.is_empty() else Vector2(lugar[0], lugar[1])
	if not lugar.is_empty() and roubo.is_empty():
		ponta = _no_que_se_ve(rs, ponta, func(p: Vector2): return Mira.toca(DB.dados, c, _imagem(d, c), n, p, true, 0.0))
	if not roubo.is_empty():
		var p := Ladroes.alvo_de(DB.dados, c, Ladroes.do_ensaio(DB.dados, roubo, d.id, t_bom).atores)
		if p.x >= 0.0:
			ponta = p
	if not a.has("cego"):
		_alfinete(c, n, ponta)
	_coluna(d, c, fer, not vis.get("fantasma", {}).is_empty() and vis.get("tipo", "") != "fantasma", lugar.is_empty())
	_pe(d, normal, quem)
	_para_fita(true)
	for i in 3:
		await RenderingServer.frame_post_draw


## Foto de documento não tem defeito de fita no meio: o filtro para num instante limpo.
func _para_fita(sim: bool) -> void:
	_janela(sim)
	mon.set_process(not sim)
	if sim:
		mon.material_filtro().set_shader_parameter("t", FITA)


## O estado da câmera sai da noite de verdade, com esta aparição e mais nada.
func _estado(d: Dictionary, c: String, n: int, fer: String, t: float) -> Dictionary:
	var s := NightSim.new().inicia(DB.dados, n, 77, {})
	s.camera = c
	s.t = 200.0
	s.ativas.clear()
	s.tira_eventos()
	var cena := CenaCam.new()
	cena.term = fer == "term"
	cena.fant = fer == "fant"
	if t >= 0.0:
		var x := s.nasce(d, c, {"quantos": 2})
		x.passo = clampi(int(t / 4.0), 0, 2)
		x.olhada = t                                                   # cena que só começa com alguém olhando: a página mostra como ela termina
		if d.id == "ela_anda":
			s.ela.solta = true
		var q := 0.0
		while q < t:
			s.t += 0.1
			q += 0.1
			cena.passo(s, 0.1, true)
	else:
		for k in 30:
			cena.passo(s, 0.1, true)
	var e := cena.estado(s, c)
	if d.id == "ela_anda" and t >= 0.0:
		e.anoms = [{"id": "ela_anda", "t": t, "vira": 0.0, "pos": 1}]
	if t >= 0.0 and not roubo.is_empty():
		e = Ladroes.do_ensaio(DB.dados, roubo, d.id, t)
	e["falha"] = 0.0
	return e


## Quantos ladrões aparecem inteiros na imagem neste instante.
func _homens(c: String, t: float) -> int:
	if roubo.is_empty():
		return 0
	return Ladroes.do_ensaio(DB.dados, roubo, "", t).atores.filter(func(f): return Ladroes.alvo_de(DB.dados, c, [f]).x >= 0.0).size()


## A janela inteira só é desenhada quando a foto dela vai ser lida. Para medir, basta a imagem da câmera, que se desenha sozinha (em cada página são umas nove fotos, e só duas passam pela janela).
func _janela(sim: bool) -> void:
	RenderingServer.viewport_set_update_mode(get_viewport().get_viewport_rid(), RenderingServer.VIEWPORT_UPDATE_ALWAYS if sim else RenderingServer.VIEWPORT_UPDATE_DISABLED)


func _retrata(d: Dictionary, c: String, n: int, fer: String, t: float) -> Image:
	_janela(false)
	mon.atualiza(_estado(d, c, n, fer, t))
	mon.redesenha()                                                # em máquina cansada o monitor desenha mais devagar, e a foto sairia do estado de antes
	for i in 2:
		await RenderingServer.frame_post_draw
	var i := mon.retrato()
	i.convert(Image.FORMAT_L8)
	return i


## A imagem pequena, já com o filtro da câmera: sai da própria tela.
func _filtrada(d: Dictionary, c: String, n: int, fer: String, t: float) -> ImageTexture:
	let.visible = false
	await _retrata(d, c, n, fer, t)
	_para_fita(true)
	for k in 2:
		await RenderingServer.frame_post_draw
	var tudo := get_viewport().get_texture().get_image()
	_para_fita(false)
	var i := tudo.get_region(Rect2i(FOTO))
	i.resize(640, 360, Image.INTERPOLATE_LANCZOS)
	let.visible = true
	return ImageTexture.create_from_image(i)


func _muda(x: Image, y: Image) -> float:
	var p := x.get_data()
	var q := y.get_data()
	var n := 0
	for i in range(0, p.size(), 3):
		n += 1 if absi(p[i] - q[i]) > 12 else 0
	return float(n)


## Os retângulos (0 a 1) do que mudou de verdade, no máximo três: a claridade espalhada e a sombra fraca ficam de fora. Mudou a imagem quase toda: não marca nada.
## vale(ponto) = o jogo aceita a bolinha ali? O brilho que mudou num objeto do outro lado do cômodo não leva marca.
func _onde_mudou(x: Image, y: Image, vale := Callable()) -> Array[Rect2]:
	const C := 10                                                   # quadradinhos de 10 × 10 pontos (na foto reduzida à metade)
	var p := _metade(x)
	var q := _metade(y)
	var gw := 320 / C
	var gh := 180 / C
	var g := PackedFloat32Array()
	g.resize(gw * gh)
	var topo := 0.0
	for j in 180:
		for i in 320:
			var dif := absi(p[j * 320 + i] - q[j * 320 + i])
			if dif > 11:
				g[(j / C) * gw + i / C] += float(dif)
	for v in g:
		topo = maxf(topo, v)
	if topo < 250.0:
		return []
	var lim := maxf(topo * 0.16, 250.0)
	var visto := {}
	var grupos := []                                                # [força, retângulo em quadradinhos, o jogo aceita?]
	for k in g.size():
		if g[k] < lim or visto.has(k):
			continue
		var fila := [k]
		visto[k] = true
		var r := Rect2i(k % gw, k / gw, 1, 1)
		var soma := 0.0
		var aceita := false
		while not fila.is_empty():
			var o: int = fila.pop_back()
			soma += g[o]
			var cx := o % gw
			var cy := o / gw
			aceita = aceita or (vale.is_valid() and vale.call(Vector2((cx + 0.5) / gw, (cy + 0.5) / gh)))
			r = r.merge(Rect2i(cx, cy, 1, 1))
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					var nx: int = cx + dx
					var ny: int = cy + dy
					var no := ny * gw + nx
					if nx >= 0 and ny >= 0 and nx < gw and ny < gh and not visto.has(no) and g[no] >= lim:
						visto[no] = true
						fila.append(no)
		grupos.append([soma, r, aceita])
	if grupos.any(func(k): return k[2]):
		grupos = grupos.filter(func(k): return k[2])
	grupos.sort_custom(func(m, n): return m[0] > n[0])
	var bons: Array[Rect2i] = []
	for k in grupos:
		if k[0] >= grupos[0][0] * 0.12:
			bons.append(k[1])
	# marcas espalhadas (mãos, gotas, velas) viram um retângulo só; coisas longe uma da outra ficam cada uma com o seu
	while bons.size() > 1:
		var par := []
		var custo := INF
		for i in bons.size():
			for j in range(i + 1, bons.size()):
				var u := bons[i].merge(bons[j])
				var cu := 0.0 if bons[i].grow(1).intersects(bons[j]) else float(u.get_area()) / float(bons[i].get_area() + bons[j].get_area())
				if cu < custo:
					custo = cu
					par = [i, j, u]
		if custo > 2.0 and bons.size() <= 3:
			break
		bons[par[0]] = par[2]
		bons.remove_at(par[1])
	var saida: Array[Rect2] = []
	for b in bons:
		if b.get_area() > gw * gh * 0.62:
			return []
		saida.append(Rect2(Vector2(b.position) / Vector2(gw, gh), Vector2(b.size) / Vector2(gw, gh)).grow(0.006).intersection(Rect2(0.012, 0.02, 0.976, 0.96)))
	return saida


## Quem anda ou chega mais perto tem na grade todos os lugares por onde passa, e o centro deles pode estar vazio neste instante: a bolinha vai no que a foto mostra.
func _no_que_se_ve(rs: Array[Rect2], ponta: Vector2, vale: Callable) -> Vector2:
	if rs.is_empty() or rs.any(func(r): return r.has_point(ponta)):
		return ponta
	var bom := ponta
	var menos := INF
	for j in 13:
		for i in 13:
			var p := rs[0].position + rs[0].size * Vector2(i + 0.5, j + 0.5) / 13.0
			var longe := p.distance_to(rs[0].get_center())
			if longe < menos and vale.call(p):
				menos = longe
				bom = p
	return bom


## Metade do tamanho: o chuvisco das coisas finas (grade, fios, galhos) se anula, e o que mudou de verdade fica.
func _metade(x: Image) -> PackedByteArray:
	var i: Image = x.duplicate()
	i.resize(320, 180, Image.INTERPOLATE_BILINEAR)
	return i.get_data()


## O nome da imagem desta aparição em data/regioes.json: Ela tem uma por cômodo.
func _imagem(d: Dictionary, c: String) -> String:
	return "ela_" + c if d.id == "ela_anda" else d.id


## A bolinha do Reportar, do tamanho que tem no jogo.
func _alfinete(c: String, n: int, p: Vector2) -> void:
	var x := Alfinete.new()
	x.sim = NightSim.new().inicia(DB.dados, n, 77, {})
	x.sim.camera = c
	x.mon = mon
	x.armado = true
	x.passa = p
	x.position = FOTO.position
	x.size = FOTO.size
	x.set_process(false)
	pag.add_child(x)


func _marca(r: Rect2) -> void:
	var p := Panel.new()
	p.add_theme_stylebox_override("panel", Tema.caixa(Color.TRANSPARENT, Color(0.92, 0.16, 0.18, 0.95), 18, 4, 0))
	p.position = r.position
	p.size = r.size
	pag.add_child(p)


func _so_som() -> void:
	var c := Tema.coluna(10, [Icone.novo("mic", 120), Tema.rotulo("Só se ouve", 40, Tema.CLARO, "uib")])
	for x in c.get_children():
		x.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var p := Tema.painel(Color(0, 0, 0, 0.62), 30, 34)
	p.add_child(c)
	pag.add_child(p)
	p.reset_size()
	p.position = FOTO.get_center() - p.size / 2


func _coluna(d: Dictionary, c: String, fer: String, tem_quem: bool, inteira: bool) -> void:
	var gente: bool = d.tipo == "invasor"
	var l := Tema.coluna(12)
	l.position = COL.position
	l.custom_minimum_size.x = COL.size.x
	l.add_child(Tema.rotulo("Como reportar", 40, Tema.CLARO, "uib"))
	var num := [0]                                                  # numa lista: dentro da função sem nome, um número solto seria só uma cópia
	var diz := func(tx: String) -> void:
		num[0] += 1
		l.add_child(Tema.texto("%d. %s" % [num[0], tx], COL.size.x, 25, Tema.CINZA, "uib"))
	diz.call("Abra a câmera")
	var com := Tema.botao(tr("COMODO_" + c) if d.comodo != "*" else "Onde ela aparecer", func(): pass, false, 32)
	com.custom_minimum_size = Vector2(COL.size.x, 72)
	l.add_child(com)
	if fer != "" or tem_quem:
		diz.call("Ligue a ferramenta" if fer != "" else "Para ver quem está mexendo")
		var b := BotaoIc.novo(fer if fer != "" else "fant", tr("F_" + (fer if fer != "" else "fant").to_upper()), Vector2(COL.size.x, 86))
		b.deitado = true
		b.aceso = true
		b._arruma()
		l.add_child(b)
	diz.call("Toque em")
	var rep := BotaoIc.novo("alfinete", tr("J_REPORTAR"), Vector2(COL.size.x, 86))
	rep.deitado = true
	rep.aceso = true
	rep._arruma()
	l.add_child(rep)
	diz.call("Leve a bolinha até o que mudou e solte" if not inteira else "Solte a bolinha em qualquer lugar da imagem")
	if not inteira:
		l.add_child(Tema.texto("Na foto, ela está no melhor lugar.", COL.size.x, 24, Tema.CINZA, "ui"))
	diz.call("Em um segundo a polícia é chamada sozinha" if gente else "Em um segundo a equipe sai sozinha")
	var avisos := []
	match int(d.get("encara", 0)):
		1: avisos.append("Percebe quem olha. Reporte logo e troque de câmera: quem fica olhando não volta.")
		2: avisos.append("É gente viva. Se você ficar olhando, quebra a câmera.")
	if d.has("viz"):                                                # a porta é a mesma dos dois lados
		var la: Array = d.viz.map(func(v): return "CAM\u00a0%d (%s)" % [int(DB.dados.comodos[v[0]].cam), tr("COMODO_" + v[0])])
		avisos.append(("A porta aberta também aparece na %s. Reportar de lá também chama a polícia." if gente else "A porta também aparece na %s. Reportar de lá vale o mesmo.") % " e na ".join(la))
	for x in avisos:
		l.add_child(Tema.texto(x, COL.size.x, 24, Color(0.95, 0.45, 0.42) if x == avisos[0] and int(d.get("encara", 0)) > 0 else Tema.CINZA, "uib" if x == avisos[0] and int(d.get("encara", 0)) > 0 else "ui"))
	pag.add_child(l)


func _pe(d: Dictionary, normal: ImageTexture, quem: ImageTexture) -> void:
	var y := FOTO.end.y + 22.0
	var x := FOTO.position.x
	for q in [["Normal", normal], ["Com a câmera fantasma", quem]]:
		if q[1] == null:
			continue
		var t := TextureRect.new()
		t.texture = q[1]
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.position = Vector2(x, y)
		t.size = Vector2(341, 192)
		pag.add_child(t)
		var r := Tema.rotulo(q[0], 22, Tema.CLARO, "uib")
		r.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.72), Color.TRANSPARENT, 6, 0, 8))
		r.position = Vector2(x, y)
		pag.add_child(r)
		x += 341 + 18
	var w := FOTO.end.x - x - 8
	var c := Tema.coluna(8)
	c.position = Vector2(x + 8, y - 4)
	var tx := [[nomes.get(d.id, d.id), 38 if quem == null else 32, Tema.CLARO, "uib"]]
	var ln := tr("LAUDO_" + d.id)
	if not ln.begins_with("LAUDO_"):
		tx.append(["Laudo: " + ln, 25, Tema.CINZA, "maq"])
	var ns := _noites(d, _onde(d))
	tx.append(["Noite" + ("s " if ns.size() > 1 else " ") + ", ".join(ns.map(func(k): return str(int(k)))) + ("" if not epoca.has(d.id) else ".  Cena da história: " + epoca[d.id]), 24, Tema.CINZA, "ui"])
	if d.get("evidencia", "") != "":
		tx.append(["É evidência: dê zoom e segure para registrar antes de reportar.", 24, Color(0.95, 0.45, 0.42), "uib"])
	var cabe := 900.0 - 14.0 - c.position.y                                    # título e laudo de duas linhas empurravam o aviso para fora da página: a letra diminui até caber tudo
	var k_ := 1.0
	while k_ > 0.6:
		var alt := 8.0 * (tx.size() - 1)
		for t in tx:
			var tam := roundi(t[1] * k_)
			var f := Tema.fonte(t[3])
			var q := f.get_multiline_string_size(t[0], HORIZONTAL_ALIGNMENT_LEFT, w, tam).y
			alt += q + 3.0 * roundf(q / f.get_height(tam))
		if alt <= cabe:
			break
		k_ -= 0.04
	for t in tx:
		c.add_child(Tema.texto(t[0], w, roundi(t[1] * k_), t[2], t[3]))
	pag.add_child(c)


## Uma hora em que isto pode mesmo acontecer na noite da foto: na primeira, o mais forte só aparece depois das 3.
func _hora(d: Dictionary, n: int) -> int:
	var cfg: Dictionary = DB.dados.noites[str(n)]
	var de := 1
	for l in cfg.forca:
		if float(l[int(d.forca)]) > 0.0:
			de = maxi(de, String(l[0]).get_slice(":", 0).to_int())
			break
	return de + absi(hash(d.id)) % (6 - de)
