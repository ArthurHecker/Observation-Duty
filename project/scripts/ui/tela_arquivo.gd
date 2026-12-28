extends Control
## Arquivo da Véu: a história em capítulos, ocorrências limpas (com a imagem da câmera e o laudo), as 12 evidências, as pessoas e os finais.

const ABAS := [["hist", "A_HISTORIA"], ["evid", "A_EVID"], ["anom", "A_ANOMALIAS"], ["gente", "A_PESSOAS"], ["vozes", "A_VOZES"], ["fins", "A_FINS"]]
const LUGARES := ["guarita", "frente", "sala", "cozinha", "jardim", "corredor", "banheiro", "davi", "vo", "porao", "sotao", "*"]      # na ordem das câmeras; "*" é o que aparece em qualquer uma
var _aba := "evid"
var _lugar := "?"                         # Ocorrências: o cômodo aberto. "?" = ainda ninguém escolheu, "" = todos fechados
var _rola: ScrollContainer
var _lista: VBoxContainer
var _ficha: PanelContainer
var _abas := {}
var _mon: MonitorCam
var _conta: Label
var _de_novo := Callable()                # refaz a ficha aberta: quando a tela muda de largura, as frases quebram noutro lugar


func _ready() -> void:
	add_child(Tema.fundo(Color("11100f")))
	Sfx.laco("amb_guarita", 0.35, 1.0)
	var s := Tema.seguro(self)
	var topo := Tema.linha(16)
	for a in ABAS:
		var b := Tema.botao(tr(a[1]), func(): _abre(a[0]), false, 32)
		b.custom_minimum_size = Vector2(250, 100)
		topo.add_child(b)
		_abas[a[0]] = b
	_conta = Tema.rotulo("", 32, Tema.CINZA, "cam")
	topo.add_child(_conta)
	topo.position = Vector2(s.x + 40, 34)
	add_child(topo)
	var v := BotaoIc.novo("x", "", Vector2(130, 110), volta)
	add_child(v)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_lista = Tema.coluna(12)
	_lista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(_lista)
	_rola = sc
	add_child(sc)
	_ficha = preload("res://scripts/ui/tela_laudo.gd").papel(900)
	add_child(_ficha)
	var arr := func():
		v.position = Vector2(size.x - s.z - 170, 30)
		var w := minf(250.0, (v.position.x - topo.position.x - 182.0) / ABAS.size() - 16.0)      # as abas encolhem para a contagem não ficar atrás do botão de fechar
		for b in _abas.values():
			b.custom_minimum_size.x = w
			b.add_theme_font_size_override("font_size", 32 if w > 220.0 else 24)
		topo.reset_size()
		sc.position = Vector2(s.x + 40, 164)
		sc.size = Vector2(620, size.y - 190)
		_ficha.position = Vector2(s.x + 710, 164)
		var larg := _ficha.custom_minimum_size.x
		_ficha.custom_minimum_size = Vector2(maxf(900.0, size.x - s.x - s.z - 760), maxf(600.0, size.y - 200))      # primeiro o mínimo: com o antigo, a folha não encolhia quando a tela virava
		if _de_novo.is_valid() and absf(larg - _ficha.custom_minimum_size.x) > 4.0:
			_de_novo.call()
		_ficha.size = _ficha.custom_minimum_size
	_ficha.minimum_size_changed.connect(func(): _ficha.set_size.call_deferred(_ficha.custom_minimum_size))      # a folha só encolhe depois que o conteúdo novo foi medido
	resized.connect(arr)
	arr.call()
	_abre("evid" if Historia.novos().is_empty() else "hist")


func _item(tx: String, on: bool, f: Callable, recuo := 0) -> Button:
	var b := Tema.botao(tx, f, false, 30)
	b.custom_minimum_size = Vector2(600 - recuo, 96)
	if recuo > 0:
		b.size_flags_horizontal = Control.SIZE_SHRINK_END
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.clip_text = true
	if not on:
		b.modulate.a = 0.5
	_lista.add_child(b)
	return b


func _abre(a: String) -> void:
	_aba = a
	for k in _abas:
		_abas[k].modulate = Color.WHITE if k == a else Color(0.55, 0.55, 0.55)
	for c in _lista.get_children():
		c.queue_free()
	match a:
		"hist":
			var n := 0
			for c in Historia.CAPS:
				var on := Historia.aberto(c)
				n += 1 if on else 0
				_item("%d. %s%s" % [Historia.CAPS.find(c) + 1, tr("H_" + c) if on else "—", "  · " + tr("A_NOVO") if Historia.novos().has(c) else ""], on, _capitulo.bind(c))
			_conta.text = tr("A_CONTA") % [n, Historia.CAPS.size()]
			var ns := Historia.novos()
			_capitulo(ns[0] if not ns.is_empty() else Historia.CAPS[0])
		"evid":
			for e in DB.dados.evidencias:
				var on: bool = Profile.tem("evidencias", e.id)
				_item("%s  %s" % [e.id, tr(e.id + "_T") if on else "—"], on, _mostra_evid.bind(e))
			if Profile.evidencias_todas():
				_item(tr("A_ULTIMA"), true, func(): _papel(tr("A_ULTIMA"), tr("A_ULTIMA_TXT"), "", "", true))
			_conta.text = tr("A_CONTA") % [Profile.d.evidencias.size(), 12]
			_mostra_evid(DB.dados.evidencias[0])
		"anom":
			_ocorrencias()
		"gente":
			for p in ["TREZE", "ADEMAR", "ZEFA", "LAVADORES", "CELIA", "DAVI", "ALBERTINA", "NELSON", "DOZE", "PADEIRO", "MOCA", "CELIA_PORTA", "CRACHA", "ONZE"]:
				var on: bool = Profile.d.prologo and (p not in ["PADEIRO", "MOCA", "CELIA_PORTA", "CRACHA", "ONZE"] or Profile.tem("dias", p.to_lower())) and (p != "NELSON" or int(Profile.d.jogadas) > 0) and (p != "DOZE" or Profile.tem("evidencias", "E2") or Profile.tem("evidencias", "E8") or Profile.tem("evidencias", "E11"))
				_item(tr("PES_" + p) if on else "—", on, func():
					var t := tr("PES_" + p + "_T") if on else tr("A_VAZIO")
					if p == "NELSON" and on:
						for q in ["NELSON_VIVO", "NELSON_CHAPEU"]:
							if Profile.tem("gente", q):
								t += "\n\n" + tr("PES_" + q)
					if p == "LAVADORES" and on and Profile.tem("gente", "LAVADORES_TRES"):
						t += "\n\n" + tr("PES_LAVADORES_TRES")
					_papel(tr("PES_" + p) if on else "", t, "", "res://assets/gente/%s.webp" % p.to_lower() if on else ""))
			_conta.text = ""
			_papel("", "", "", "")
		"vozes":                                                       # o que a Escuta já pegou de cada um
			var tot := 0
			var primeiro := ""
			for p in Escuta.FRASES:
				var tem := 0
				for i in Escuta.FRASES[p]:
					tem += 1 if Profile.tem("vozes", "ESC_%s_%d" % [p.to_upper(), i + 1]) else 0
				tot += Escuta.FRASES[p]
				primeiro = p if primeiro == "" and tem > 0 else primeiro
				_item("%s  · %d/%d" % [tr("ESC_QUEM_" + p.to_upper()), tem, Escuta.FRASES[p]] if tem > 0 else "—", tem > 0, _vozes.bind(p))
			_conta.text = tr("A_CONTA") % [Profile.d.vozes.size(), tot]
			if primeiro != "":
				_vozes(primeiro)
			else:
				_papel("", tr("A_VOZES_NADA"), "", "")
		"fins":
			for f in ["contaminado", "transferencia", "lavado", "olhos"]:
				var on: bool = Profile.tem("finais", f)
				_item(tr("FIM_NOME_" + f) if on else "—", on, func(): _papel(tr("FIM_NOME_" + f) if on else "", {"contaminado": tr("FIM_CONT_TIT"), "transferencia": tr("FIM_TRANSF"), "lavado": tr("FIM_LAV"), "olhos": tr("FIM_OLHOS") + "\n" + tr("FIM_OLHOS_2")}[f] if on else tr("A_VAZIO"), "", ""))
			_conta.text = tr("A_CONTA") % [Profile.d.finais.size(), 4]
			_papel("", "", "", "")


## As frases de um dos mortos, na ordem; a que falta ouvir fica em branco.
func _vozes(p: String) -> void:
	var l := PackedStringArray()
	for i in Escuta.FRASES[p]:
		var id := "ESC_%s_%d" % [p.to_upper(), i + 1]
		l.append(tr(id) if Profile.tem("vozes", id) else "· · ·")
	if p == "avo" and Profile.tem("dias", "sonho"):                  # o que ela contou no sonho
		l.append(tr("A_SONHO"))
		for i in Sonho.CENAS.size() + 1:
			l.append(tr("SONHO_%d" % (i + 1)))
	_papel(tr("ESC_QUEM_" + p.to_upper()), "\n\n".join(l), "", "", true)


## O que já foi limpo, por cômodo e com a conta de cada um: são centenas, e um cômodo aberto por vez cabe na tela. A última que você viu vem primeiro.
func _ocorrencias() -> void:
	var vistas: Array = Profile.d.fichas
	var tot := {}
	var achou := {}
	for l in LUGARES:
		tot[l] = 0
		achou[l] = []
	for x in DB.dados.anomalias:
		if DB.dados.tem_visual(x.id):
			tot[x.comodo] += 1
			if x.id in vistas:
				achou[x.comodo].append(x)
	if _lugar == "?":
		var ult: Array = vistas.filter(func(id): return DB.dados.por_id.has(id))
		_lugar = "" if ult.is_empty() else String(DB.dados.por_id[ult[-1]].comodo)
	_papel("", tr("A_VAZIO") if achou.values().all(func(q): return q.is_empty()) else "", "", "")
	for l in LUGARES:
		var q: Array = achou[l]
		_item("%s · %s" % [tr("COMODO_" + l) if l != "*" else tr("J_CASA"), tr("A_CONTA") % [q.size(), tot[l]]], not q.is_empty(), _abre_lugar.bind(l))
		if l == _lugar and not q.is_empty():
			q.sort_custom(func(a, b): return vistas.find(a.id) > vistas.find(b.id))
			for x in q:
				_item(_resumo(x), true, _mostra_anom.bind(x), 40)
			_mostra_anom(q[0])
	if _lugar != "":
		_rola_ate(_lugar)
	_conta.text = tr("A_CONTA") % [achou.values().reduce(func(n, q): return n + q.size(), 0), tot.values().reduce(func(n, q): return n + q, 0)]


func _abre_lugar(l: String) -> void:
	_lugar = "" if l == _lugar else l
	_abre("anom")


## Rola a lista até o cômodo aberto, com dois acima dele à vista: assim dá para ver que há mais para cima.
func _rola_ate(l: String) -> void:
	for k in 2:                                                     # a lista só sabe o tamanho novo no quadro seguinte
		await get_tree().process_frame
		if not is_inside_tree():
			return
	if _aba == "anom" and _lugar == l:
		_rola.scroll_vertical = int(_lista.get_child(maxi(LUGARES.find(l) - 2, 0)).position.y)      # os de cima estão fechados: cada um é uma linha


## O nome de uma ocorrência na lista: a primeira frase do laudo.
func _resumo(x: Dictionary) -> String:
	return tr("LAUDO_" + x.id).get_slice(". ", 0).trim_suffix(".")


func _limpa_ficha() -> void:
	_mon = null
	for c in _ficha.get_children():
		_ficha.remove_child(c)
		c.queue_free()


func _papel(tit: String, tx: String, sub: String, img: String, mao := false) -> void:
	_de_novo = _papel.bind(tit, tx, sub, img, mao)
	_limpa_ficha()
	var c := Tema.coluna(20)
	if tit != "":
		c.add_child(Tema.rotulo(tit, 50, Tema.TINTA, "velha"))
	if sub != "":
		c.add_child(Tema.rotulo(sub, 28, Color(0.42, 0.37, 0.30), "maq"))
	if img != "" and ResourceLoader.exists(img):
		var t := TextureRect.new()
		t.texture = load(img)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		t.custom_minimum_size = Vector2(460, 460)
		c.add_child(t)
	c.add_child(Tema.texto(tx, _ficha.custom_minimum_size.x - 110, 46 if mao else 34, Color("2a2a2e") if mao else Tema.TINTA, "lapis" if mao else "maq"))
	_ficha.add_child(c)


## Um capítulo: o texto de um lado e, presa no papel, a imagem de quem ele fala.
func _capitulo(c: String) -> void:
	_de_novo = _capitulo.bind(c)
	if not Historia.aberto(c):
		_papel("", tr("A_HIST_VAZIO"), "", "")
		return
	_limpa_ficha()
	var util := _ficha.custom_minimum_size.x - 100
	var qual: String = Historia.IMAGEM.get(c, "")
	var img := "res://assets/%s.webp" % qual
	var li := Tema.linha(44)
	var foto: Control = null
	if qual == "cam/vo":
		foto = _camera("vo", "vo_cadeira_balanca", 1, 0, 1.0, Vector2(0.5, 0.5), util * 0.38, false)
	elif qual == "cam/porao" and Placas.existe("porao"):
		foto = _camera("porao", "", 3, 0, 1.0, Vector2(0.5, 0.5), util * 0.38)
	elif ResourceLoader.exists(img):
		foto = _folha(img, Vector2(util * 0.34, 560), 1.4)
	var tem := foto != null
	li.add_child(Tema.texto(tr("H_%s_T" % c), util - (foto.custom_minimum_size.x + 60 if tem else 0.0), 34, Tema.TINTA, "maq"))
	if tem:
		li.add_child(foto)
	_ficha.add_child(Tema.coluna(26, [Tema.rotulo("%d. %s" % [Historia.CAPS.find(c) + 1, tr("H_" + c)], 50, Tema.TINTA, "velha"), li]))
	if Profile.junta("lidos", c):
		var b: Button = _lista.get_child(_lista.get_child_count() - Historia.CAPS.size() + Historia.CAPS.find(c))
		b.text = b.text.trim_suffix("  · " + tr("A_NOVO"))


## A imagem vem da própria câmera, com a ocorrência ligada.
func _camera(comodo: String, id: String, noite: int, passo := 0, zoom := 1.0, centro := Vector2(0.5, 0.5), w := 0.0, quem := true) -> Control:
	if w <= 0.0:
		w = minf(_ficha.custom_minimum_size.x - 100, 860.0)
	var cx := Control.new()
	cx.custom_minimum_size = Vector2(w, w * 9 / 16)
	cx.clip_contents = true
	_mon = MonitorCam.new()
	_mon.noite = noite
	cx.add_child(_mon)
	_mon.size = cx.custom_minimum_size
	_mon.ready.connect(func():
		_mon.mostra(comodo, false)
		_mon.zoom = zoom
		_mon.centro = centro
		_mon.atualiza(_retrato(id, comodo, noite, passo, quem) if id != "" else {"anoms": []}))
	var pl := Ladroes.ensaio(DB.dados, id) if quem and id != "" else {}
	if not pl.is_empty():                                           # o roubo não é uma imagem: a fita roda, e recomeça
		var m := _mon
		var q := [3.0]
		var rel := Timer.new()
		rel.wait_time = 0.04
		rel.autostart = true
		rel.timeout.connect(func():
			q[0] = fmod(q[0] + rel.wait_time, float(pl.dura))
			m.atualiza(Ladroes.do_ensaio(DB.dados, pl, id, q[0])))
		cx.add_child(rel)
	return cx


## A câmera do jeito que a ocorrência aparece: com a ferramenta que a mostra ligada, com quem estava lá.
## quem = false nos capítulos e nas evidências: ali o fantasma entregaria o segredo e taparia o papel.
static func _retrato(id: String, comodo: String, noite: int, passo: int, quem := true) -> Dictionary:
	var v: Dictionary = DB.dados.visuais.get(id, {})
	var t := 30.0
	if v.has("periodo"):                                            # o que balança é guardado no fim do balanço, e não parado
		t = (floorf(t / float(v.periodo)) + 0.25) * float(v.periodo)
	var e := {"anoms": [{"id": id, "t": t, "passo": passo}], "atores": []}
	if quem and CenaCam.quem_esta(e, DB.dados, id, noite, t, passo, 1.0, 1.0):
		e["fant"] = true
	match v.get("tipo", ""):
		"calor":
			e["term"] = true
			if id == "cor_frio":
				e.atores.append(CenaCam.FRIO)
				e["fig_quente"] = -0.95
		"ator":
			e.atores.append(CenaCam.parado(DB.dados, comodo))
		"camera":
			e["t_camera"] = 30.0
			if v.modo == "rosto":
				e["rosto_lente"] = CenaCam.LENTE
	return e


func _noite_de(x: Dictionary) -> int:
	return int(x.noites[0])


func _mostra_anom(x: Dictionary) -> void:
	_de_novo = _mostra_anom.bind(x)
	if not Profile.tem("fichas", x.id):
		_papel("", tr("A_VAZIO"), "", "")
		return
	_limpa_ficha()
	var c := Tema.coluna(20)
	var com: String = x.comodo if x.comodo != "*" else "sala"
	c.add_child(Tema.rotulo(tr("COMODO_" + x.comodo) if x.comodo != "*" else tr("J_CASA"), 44, Tema.TINTA, "velha"))
	var v: Dictionary = DB.dados.visuais.get(x.id, {})
	if v.get("tipo", "") == "som":                                 # só o microfone pegou: o que se guarda é o som
		c.add_child(BotaoIc.novo("som", tr("A_OUVIR"), Vector2(420, 220), func(): Sfx.toca(v.som, 1.0)))
	elif Placas.existe(com) and v.get("modo", "") != "repete":     # fita que se repete não tem o que mostrar parada
		c.add_child(_camera(com, x.id, _noite_de(x), 2 if x.has("passos") else 0))
	c.add_child(Tema.texto(tr("LAUDO_" + x.id), _ficha.custom_minimum_size.x - 110, 34, Tema.TINTA, "maq"))
	_ficha.add_child(c)


## O documento ampliado e, preso ao lado, o que a câmera viu.
func _mostra_evid(e: Dictionary) -> void:
	_de_novo = _mostra_evid.bind(e)
	if not Profile.tem("evidencias", e.id):
		var onde: String = tr("A_DICA_FOTO") if e.get("foto", false) else (tr("A_DICA_RADIO") if e.get("radio", false) else tr("A_DICA_N") % [int(e.noite), tr("COMODO_" + e.comodo)])
		_papel(e.id, tr("A_EVID_VAZIO"), onde, "")
		return
	_limpa_ficha()
	var c := Tema.coluna(26)
	c.add_child(Tema.rotulo("%s · %s" % [e.id, tr(e.id + "_T")], 46, Tema.TINTA, "velha"))
	var util := _ficha.custom_minimum_size.x - 100
	var li := Tema.linha(44)
	var doc := "res://assets/provas/%s.webp" % String(e.id).to_lower()
	if ResourceLoader.exists(doc):
		var d := _folha(doc, Vector2(util * 0.60, 505), -1.6)
		li.add_child(d)
		util -= d.custom_minimum_size.x + 44
	if e.get("foto", false):
		li.add_child(_folha("res://assets/foto/frente.webp", Vector2(util, 505), 1.2))
	elif e.get("radio", false):
		li.add_child(BotaoIc.novo("som", tr("A_OUVIR"), Vector2(420, 220), func(): Sfx.fala("RADIO_DOZE")))
	elif Placas.existe(e.comodo):
		var id: String = e.get("anomalia", "frente_quinto" if e.get("quinto", false) else "")
		var ct := Vector2(0.5, 0.5)
		if e.has("ponto"):
			ct = Placas.abre(e.comodo).na_tela(e.ponto)
		elif id != "":
			var r := Placas.abre(e.comodo).recorte(id, maxi(1, int(e.noite)))
			if not r.is_empty():
				ct = Vector2(r.ret.x + r.ret.z, r.ret.y + r.ret.w) / 2
		var m := 0.5 / 2.6
		var cam := _camera(e.comodo, id, maxi(1, int(e.noite)), 0, 2.6, ct.clamp(Vector2(m, m), Vector2(1 - m, 1 - m)), minf(util, 860.0), false)
		cam.size_flags_vertical = Control.SIZE_SHRINK_END
		li.add_child(cam)
	c.add_child(li)
	c.add_child(Tema.texto(tr(e.id), _ficha.custom_minimum_size.x - 110, 34, Tema.TINTA, "maq"))
	_ficha.add_child(c)


## Uma folha solta em cima da ficha: um pouco torta, com sombra.
func _folha(img: String, cabe: Vector2, giro: float) -> Control:
	var tx: Texture2D = load(img)
	var f := minf(cabe.x / tx.get_width(), cabe.y / tx.get_height())
	var tam := Vector2(tx.get_size() * f)
	var c := Control.new()
	c.custom_minimum_size = tam
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := Panel.new()
	var cx := Tema.caixa(Color(0, 0, 0, 0.25), Color.TRANSPARENT, 2, 0, 0)
	cx.shadow_color = Color(0, 0, 0, 0.45)
	cx.shadow_size = 14
	cx.shadow_offset = Vector2(4, 7)
	s.add_theme_stylebox_override("panel", cx)
	var t := TextureRect.new()
	t.texture = tx
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	for x in [s, t]:
		x.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.add_child(x)
		x.size = tam
		x.pivot_offset = tam / 2
		x.rotation_degrees = giro
	return c


func volta() -> void:
	Router.vai("menu")
