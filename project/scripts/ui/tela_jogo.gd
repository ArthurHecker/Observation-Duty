extends Control
## A noite jogável: você, sentado no posto, vendo a tela grande e as oito telinhas. Debruçado na tela, só a câmera.
## Virando-se, a mesa e a janela. Recebe {noite, pesadelo, semente, pula}.

var sim: NightSim
var cena := CenaCam.new()
var ev: EventosJogo
var mon: MonitorCam
var posto: Posto
var gua: GuaritaUI
var carga := Carga.new()
var avisos: Avisos
var leg: Legenda
var _op := {}
var _let: Letreiro
var _dica_espera := 0.0
var _relogio := 0                            # ms do último quadro
var _dedo: Control
var _hud: Control
var _bt := {}
var _ferr := {}
var _status: PanelContainer
var _status_l: Label
var _bilhete: Bilhete
var _pod := {}                              # poder → botão
var pin: Alfinete
var _mapa: PanelContainer
var _planta: Planta
var _seg: Segure
var _zoom_x: BotaoIc
var _sinal: PanelContainer
var _sinal_s: Label
var _pausa: Control
var _dica: Label
var _dica_t := 0.0
var _frente: Control
var _troca := {}                            # ferramenta esquentando: {f, on, ate}
var _cr := Rect2()
var _toques := {}
var _t0 := Vector2.ZERO
var _t0t := 0.0
var _d0 := 0.0
var _z0 := 1.0
var _arrasta := false
var _acabou := false
var _falta := []                            # chamadas marcadas: [{t, f}]
var _rt := 0.0
var _mic_leg := ""                          # o que o microfone pega nesta câmera (para a legenda)
var _mic_t := 0.0
var _assobio := false
var _ult_cam := ""
var _novas := 0
var _escolha := false
var _mudo_ate := -1.0                       # tudo se cala até aqui (em _rt)
var _calado := false
var reza := false                           # Seu Nelson está aqui dentro, segurando a porta
var _chuva_de := 0.0
var _chuva_ate := -1.0                      # o sinal das câmeras sumiu até aqui (em _rt)
var veloc := 1.0                            # só para teste


func recebe(d: Dictionary) -> void:
	_op = d


## As câmeras mudaram de jeito no meio da noite (Opções, ou a conferência de Video): o que não dá mais para ver deixa de contar.
func _opcao(k: String) -> void:
	if k != "video_compativel":
		return
	DB.dados.sem_ver = Video.FORA if Video.simples() else []
	for a in sim.ativas.duplicate():
		if DB.dados.sem_ver.has(a.id):
			sim.tira(a.n)


func _ready() -> void:
	Sfx.abafado = 0.0
	var curto := int(_op.get("cobertura", 0))                       # o plantão curto: qual dos quatro turnos
	var noite := int(DB.dados.noites.cobertura.get(str(curto), {}).get("noite", _op.get("noite", Profile.d.noite)))
	var sem: int = _op.get("semente", randi())
	DB.dados.sem_ver = Video.FORA if Video.simples() else []
	sim = NightSim.new().inicia(DB.dados, noite, sem, {"tutorial": noite == 1 and curto == 0 and not Profile.d.tutorial and not _op.get("pesadelo", false), "doze": Profile.evidencias_todas(), "pesadelo": _op.get("pesadelo", false), "pesos": Profile.pesos(), "evid": Profile.d.evidencias, "perdeu": Profile.d.perdeu.get(str(noite), 0) if curto == 0 else 0, "cobertura": curto, "melhorias": Profile.d.melhorias, "regras": _op.get("regras", true)})
	noite = sim.noite
	Profile.d.jogadas = int(Profile.d.jogadas) + 1
	Profile.salva()
	ev = EventosJogo.new(self)
	Settings.mudou.connect(_opcao)
	add_child(Tema.fundo())
	posto = Posto.new()
	posto.sim = sim
	add_child(posto)
	mon = MonitorCam.new()
	mon.no_tubo = true
	mon.noite = noite
	mon.fps = float(DB.dados.jogo.fps_camera)
	add_child(mon)
	_let = Letreiro.new()
	_let.em(mon)
	_let.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_let)
	pin = Alfinete.new()
	pin.sim = sim
	pin.mon = mon
	pin.enviou.connect(_envia)
	add_child(pin)
	_dedo = Control.new()
	Tema.cheio(_dedo)
	_dedo.gui_input.connect(_gesto)
	add_child(_dedo)
	_monta_hud()
	gua = GuaritaUI.new()
	add_child(gua)
	gua.posto = posto
	gua.mon = mon
	gua.voltou.connect(func(): vai_monitor())
	gua.interfone.espiar.connect(_espiar)
	gua.quer_janela.connect(func(): vira("janela"))
	gua.quer_mesa.connect(func(): vira("mesa"))
	gua.desligou_tudo.connect(func(): sim.desligar_tudo())
	gua.registrou_foto.connect(_registra_foto)
	avisos = Avisos.new()
	add_child(avisos)
	add_child(_dica)
	leg = Legenda.new()
	add_child(leg)
	_frente = Control.new()
	Tema.cheio(_frente)
	_frente.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_frente)
	_monta_pausa()
	resized.connect(_arruma)
	_arruma()
	_ult_cam = sim.camera
	var figura := [{"fig": "lavador0", "x": 2.0, "y": 8.0}]                                          # desenhada uma vez, atrás da parede do fundo
	carga.discreta = sim.tutorial == 1
	carga.prepara(sim.cameras, noite, [_primeira_imagem], [func(): mon.atualiza({"atores": figura}), func(): mon.redesenha(), func(): mon.atualiza({}), func(): mon.redesenha()])
	_hud.visible = false
	carga.pronta.connect(_liga_cameras, CONNECT_ONE_SHOT)
	add_child(carga)
	carga.prova(self, 1)                                              # logo acima do fundo, debaixo da câmera


func _primeira_imagem() -> void:
	mon.mostra(sim.camera, false)
	posto.liga()
	if carga.discreta:
		_desenha(0.0)


## A faixa acima da imagem: os botões de poder à esquerda; no resto, o que a equipe está fazendo ou o aviso da vez. Nada disso cobre a câmera.
func _faixa() -> Rect2:
	var s := Tema.seguro(self)
	if gua.visible:
		var y := 14.0
		if Legenda.fundo > 0.0 and not _tem_painel():                 # na guarita a frase fica no alto: o aviso desce para baixo dela
			y = Legenda.fundo + 14.0
		return Rect2(size.x / 2 - 620, y, 1240, 84)
	var x := _cr.position.x + (_pod.size() * 112.0 + 14.0 if not _pod.is_empty() else 0.0)
	var alto := clampf(_cr.position.y - 8.0 - maxf(s.y, 6.0), 56.0, 150.0)
	return Rect2(x, _cr.position.y - 8.0 - alto, _cr.end.x - x, alto)


func _arruma_avisos() -> void:
	avisos.faixa = _faixa()
	avisos.segura = gua.visible and gua.interfone.visible or _mapa.visible


func _tem_painel() -> bool:
	return gua.visible and gua.tem_painel()


func pronta() -> bool:
	return not carga.trabalhando()


## As câmeras estão ligadas: a noite começa.
func _liga_cameras() -> void:
	var noite := sim.noite
	_hud.visible = true
	if sim.tutorial == 1:
		silencio(1.2)                                              # vem do prólogo: o mesmo quarto da foto, em silêncio
		depois(0.4, func(): Sfx.fala("PRO_7"))
		depois(1.0, func(): Sfx.fala("PRO_8"))
		depois(1.2, func(): Sfx.fala("PRO_9"))
	elif sim.cobertura > 0:
		avisos.poe(tr("K_ABRE") % tr("K_DATA_%d" % sim.cobertura), "novo", 5.0)
		depois(1.0, func(): Sfx.fala("AD_COBRE"))
	elif noite == 2:
		depois(1.0, func(): Sfx.fala("ADEMAR_N2"))
	elif noite == 3:
		depois(1.0, func(): Sfx.fala("ADEMAR_N3"))
	var rg: int = sim.regra.hoje.size()
	if rg > 0:
		avisos.poe(tr("RN_AVISO_1") if rg == 1 else tr("RN_AVISO_N") % rg, "papel", 5.5)
		_quando_calar(2.0, func():
			Sfx.fala("AD_REGRA_1" if rg == 1 else "AD_REGRA_N")
			if not Profile.tem("dias", "bilhete"):
				Profile.junta("dias", "bilhete")
				dica("T_BILHETE"))
	depois(4.2, func():                                            # 00:00: a van encosta na frente da casa
		if sim.camera != "frente":
			Sfx.toca("van_chega", 0.5)
			Sfx.legenda_som("S_VAN_CHEGA"))


# ── montagem ──
func _monta_hud() -> void:
	_hud = Control.new()
	Tema.cheio(_hud)
	_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hud)
	var t := Vector2(150, 132)
	_bt["mapa"] = BotaoIc.novo("mapa", tr("J_MAPA"), t, func(): _abre_mapa(not _mapa.visible))
	_bt["esq"] = BotaoIc.novo("esq", "", Vector2(150, 160), func(): troca(-1))
	_bt["dir"] = BotaoIc.novo("dir", "", Vector2(150, 160), func(): troca(1))
	_bt["pausa"] = BotaoIc.novo("pausa", "", t, func(): _pausar(true))
	_bt["guarita"] = BotaoIc.novo("guarita", tr("J_GUARITA"), t, _atende)
	_bt["perto"] = BotaoIc.novo("zoom", tr("J_PERTO"), t, func(): chega(posto.quer < 0.5))
	for k in _bt:
		_hud.add_child(_bt[k])
		if not k in ["esq", "dir"]:
			_bt[k].tecla()
	_status = PanelContainer.new()
	_status.add_theme_stylebox_override("panel", Tema.caixa(Color(0.03, 0.03, 0.035, 0.80), Color(1, 1, 1, 0.16), 22, 2, 0))
	_status.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_status_l = Tema.rotulo("", 27, Tema.CLARO, "cam")
	var mg := MarginContainer.new()
	mg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for q in [["left", 26], ["right", 26], ["top", 8], ["bottom", 8]]:
		mg.add_theme_constant_override("margin_" + q[0], q[1])
	mg.add_child(_status_l)
	_status.add_child(mg)
	_hud.add_child(_status)
	_sinal = PanelContainer.new()
	_sinal.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sinal.add_theme_stylebox_override("panel", Tema.caixa(Color(0, 0, 0, 0.94), Color.TRANSPARENT, 18, 0, 44))
	_sinal_s = Tema.rotulo("", 32, Tema.CINZA, "cam")
	var st := Tema.rotulo(tr("J_SINAL"), 72, Tema.CLARO, "cam")
	for l in [st, _sinal_s]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sinal.add_child(Tema.coluna(8, [st, _sinal_s]))
	_sinal.visible = false
	_hud.add_child(_sinal)
	_seg = Segure.novo(tr("J_REGISTRAR"), Vector2(620, 112), float(sim.cfg.segurar_registro), Color(0.42, 0.42, 0.43), "registra")
	_seg.feito.connect(_registra)
	_seg.visible = false
	_hud.add_child(_seg)
	_zoom_x = BotaoIc.novo("x", "", Vector2(120, 112), func(): _zoom(1.0, Vector2(0.5, 0.5)))
	_zoom_x.visible = false
	_hud.add_child(_zoom_x)
	_dica = Tema.rotulo("", 34, Tema.CLARO, "uib")
	_dica.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.66), Color(1, 1, 1, 0.2), 24, 2, 20))
	_dica.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_dica.visible = false
	_bilhete = Bilhete.new()
	_bilhete.sim = sim
	_bilhete.visible = not sim.regra.hoje.is_empty()
	_bilhete.abrir.connect(_abre_manual)
	_hud.add_child(_bilhete)
	for k in Poderes.BOTOES:
		if sim.poderes.tem.has(k):
			var b := BotaoIc.novo(k, tr("PD_" + k), Vector2(104, 80), _poder.bind(k))
			b.baixo = true
			b.tecla()
			_hud.add_child(b)
			_pod[k] = b
	_mapa = Tema.painel(Color(0.035, 0.035, 0.04, 0.96), 34, 26)
	_planta = Planta.new()
	_planta.sim = sim
	_planta.escolheu.connect(func(c): _abre_mapa(false); vai(c))
	_mapa.add_child(_planta)
	_mapa.visible = false
	_hud.add_child(_mapa)
	monta_ferramentas()


func monta_ferramentas() -> void:
	for k in _ferr:
		_ferr[k].queue_free()
	_ferr.clear()
	for f in FERR:
		if sim.ferramentas.has(f):
			var b := BotaoIc.novo(f, tr("J_" + f.to_upper()), Vector2(150, 132), func(): _ferramenta(f)).tecla()
			_hud.add_child(b)
			_hud.move_child(b, 0)
			_ferr[f] = b
	if avisos != null:
		_arruma()


const FERR := ["fant", "ir", "term", "mic"]


## Chega o rosto na tela, ou volta a se sentar.
func chega(p: bool) -> void:
	if (posto.quer > 0.5) != p:
		Sfx.toca("cadeira", 0.35)
	if not p:
		_zoom(1.0, Vector2(0.5, 0.5))
	posto.chega(p)


## Cada botão tem dois lugares: a tecla no painel do monitor, e a ponta do polegar com você debruçado na tela. No caminho, ele vai de um ao outro.
func _arruma() -> void:
	posto.arruma()
	_cr = posto.ret(posto.tela)
	for n in [mon, _let, pin]:
		n.position = _cr.position
		n.size = _cr.size
	var f := smoothstep(0.0, 1.0, posto.perto)
	var s := Tema.seguro(self)
	var larg := minf(size.x - maxf(s.x, s.z) * 2 - 348.0, (size.y - Posto.FAIXA) * 16.0 / 9.0)      # a câmera, com você debruçado
	var beira := (size.x - larg) / 2
	var xe := maxf(s.x, (beira - 150) / 2 if beira > 220 else 0.0)
	var xd := size.x - xe - 150
	var topo := maxf(s.y, 24.0)
	var y := size.y - maxf(s.w, 24.0)
	var ali := {"mapa": Rect2(xe, topo, 150, 132), "pausa": Rect2(xd, topo, 150, 132), "guarita": Rect2(xd, y - 132, 150, 132), "perto": Rect2(xd, y - 132 - 14 - 132, 150, 132)}
	var n2 := 0
	for q in ["mic", "term", "ir", "fant"]:
		if _ferr.has(q):
			n2 += 1
			ali[q] = Rect2(xe, y - 132 * n2 - 14 * (n2 - 1), 150, 132)
	var p := posto.ret(posto.painel)
	var u := (p.size.x - 16.0 - 7 * 10.0) / 7.75
	var x := p.position.x + 8.0
	for k in FERR + ["perto", "mapa", "guarita", "pausa"]:
		var w: float = u * {"pausa": 0.75}.get(k, 1.0)
		var b: BotaoIc = _ferr.get(k, _bt.get(k))
		if b != null:
			var aqui := Rect2(x, p.position.y + 6.0, w, p.size.y - 15.0)
			var de: Rect2 = ali.get(k, aqui)
			b.custom_minimum_size = Vector2.ZERO
			b.position = aqui.position.lerp(de.position, f)
			b.size = aqui.size.lerp(de.size, f)
			b._arruma()
		x += w + 10.0
	_bt.esq.position = Vector2(xe, topo + 150)
	_bt.dir.position = Vector2(xd, topo + 150)
	for k in ["esq", "dir"]:                                          # sentado, quem troca de câmera são as telinhas (e o dedo, deslizando)
		_bt[k].visible = f > 0.5
		_bt[k].modulate.a = f
	_bt.perto.ic.nome = "zoom" if posto.quer < 0.5 else "monitor"
	_bt.perto.ic.queue_redraw()
	_bt.perto.texto(tr("J_PERTO") if posto.quer < 0.5 else tr("J_LONGE"))
	_seg.position = Vector2((size.x - 620) / 2, _cr.end.y - 140)
	_zoom_x.position = Vector2((size.x + 620) / 2 + 16, _cr.end.y - 140)
	_mapa.size = Vector2(minf(size.x - 120, 1440), size.y - 24 - maxf(s.w, 24.0) - 132)          # embaixo sobra a faixa das falas
	_mapa.position = Vector2((size.x - _mapa.size.x) / 2, 24)
	var i := 0
	for k in _pod:                                                    # os poderes: logo acima do canto esquerdo da imagem
		_pod[k].position = Vector2(_cr.position.x + i * 112.0, _cr.position.y - 8.0 - 80.0)
		i += 1
	var sentado := posto.reserva()
	sentado = sentado.grow_individual(12, 14, 12, 24)
	var ao_lado := Rect2(xd - 6.0 - (maxf(0.0, minf(beira - 170.0, 90.0)) if beira > 220 else 0.0), topo + 322, 162 + (maxf(0.0, minf(beira - 170.0, 90.0)) if beira > 220 else 0.0), y - 278 - 12 - topo - 322)
	_bilhete.position = sentado.position.lerp(ao_lado.position, f)
	_bilhete.size = sentado.size.lerp(ao_lado.size, f)
	_bilhete.queue_redraw()
	_arruma_avisos()


func _monta_pausa() -> void:
	_pausa = Control.new()
	Tema.cheio(_pausa)
	_pausa.process_mode = Node.PROCESS_MODE_ALWAYS
	var v := ColorRect.new()
	v.color = Color(0, 0, 0, 0.80)
	Tema.cheio(v)
	_pausa.add_child(v)
	var c := Tema.coluna(20)
	var t := Tema.rotulo(tr("J_PAUSA"), 64, Tema.CLARO, "cam")
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.add_child(t)
	for q in [["J_CONTINUAR", func(): _pausar(false)], ["M_OPCOES", _opcoes], ["J_RECOMECAR", func(): _sai("jogo", {"noite": sim.noite, "pesadelo": sim.pesadelo, "cobertura": sim.cobertura})], ["J_SAIR", func(): _sai("menu", {})]]:
		var b := Tema.botao(tr(q[0]), q[1])
		b.custom_minimum_size = Vector2(620, 124)
		c.add_child(b)
	_pausa.add_child(c)
	var tec := Tema.rotulo(tr("J_TECLAS"), 28, Tema.APAGADO)
	tec.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tec.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART                # em tela estreita os atalhos quebram em duas linhas
	tec.visible = not toque_na_tela()                                  # atalhos: só para quem joga com teclado
	_pausa.add_child(tec)
	var arr := func():
		tec.custom_minimum_size.x = minf(size.x - 120.0, 1500.0)
		c.position = (size - c.size) / 2
		tec.position = Vector2((size.x - tec.size.x) / 2, size.y - tec.size.y - 38)
	c.resized.connect(arr)
	tec.resized.connect(arr)
	resized.connect(arr)
	_pausa.visible = false
	add_child(_pausa)


## O que esta noite mostrou sai bem menos no sorteio das próximas.
func _guarda_vistas() -> void:
	Profile.viu(sim.director.usadas.keys() + sim.roteiro.feitos + sim.regra.ids())


func _opcoes() -> void:
	var o: Control = load("res://scripts/ui/tela_opcoes.gd").new()
	o.recebe({"dentro": true})
	o.process_mode = Node.PROCESS_MODE_ALWAYS
	Tema.cheio(o)
	_pausa.add_child(o)


func _sai(para: String, d: Dictionary) -> void:
	_acabou = true
	Sfx.abafado = 0.0                                              # o microfone ficou ligado: não vale para a tela seguinte
	_guarda_vistas()
	Profile.salva()
	_silencio()
	Router.vai(para, d)


func _silencio() -> void:
	Sfx.para_lacos(0.4)
	Sfx.para_fala()


func _pausar(on: bool) -> void:
	if _acabou:
		return
	_pausa.visible = on
	get_tree().paused = on
	_relogio = Time.get_ticks_msec()


# ── comandos ──
func vendo(c: String) -> bool:
	return sim.vendo(c)


func troca(d: int) -> void:
	var i: int = sim.cameras.find(sim.camera)
	for k in range(1, sim.cameras.size()):                             # a seta pula a câmera que a regra de hoje proíbe
		var c: String = sim.cameras[posmod(i + d * k, sim.cameras.size())]
		if not sim.regra.barra(sim, c):
			vai(c)
			return
	Sfx.toca("erro", 0.4)


func vai(c: String) -> void:
	if c != sim.camera:
		Sfx.toca("troca_cam", 0.55)
	sim.olhar(c)
	if c != _ult_cam:
		_ult_cam = c
		pin.cancela()
		mon.mostra(c)
		if cena.term and not c in ["corredor", "vo"]:
			_liga("term", false)
		_dica_some("T_CAMERAS")
	if gua.visible:
		vai_monitor()


func vira(l: String) -> void:
	if _acabou or sim.acabou != "":
		return
	fecha_tudo()
	Sfx.toca("cadeira", 0.6)
	sim.virar(l)
	gua.abre(sim, l)
	_hud.visible = false
	_dica_some("T_GUARITA")
	if l == "janela":
		var perto: bool = ["rosto", "ela", "bandido"].any(func(k): return gua.fixas.has(k))
		if perto or sim.cerco.passo >= 4:
			Sfx.toca("tensao_baixa", 0.7)


## Do interfone direto para a CAM 0, que mostra a porta da guarita: é lá que se vê se quem tocou é gente. O botão Guarita volta para a conversa.
func _espiar() -> void:
	sim.guarita.espia(sim)
	vai("guarita")


## O botão Guarita. Com o interfone tocando ele já abre a conversa; o telefone fica para a pessoa decidir (regra 5).
func _atende() -> void:
	vira("mesa")
	if gua.visible and not sim.guarita.visita.is_empty():
		gua.toca("interfone")


func _abre_manual() -> void:
	vira("mesa")
	if gua.visible:
		gua.toca("manual")


func regra_quebrou() -> void:
	_bilhete.quebrou()


func _poder(k: String) -> void:
	if not sim.poderes.usa(sim, k):
		Sfx.toca("erro", 0.4)


func vai_monitor() -> void:
	gua.fecha()
	_hud.visible = true
	Sfx.toca("cadeira", 0.4)
	sim.olhar(sim.camera)
	mon.mostra(sim.camera)


func fecha_tudo() -> void:
	pin.cancela()
	_mapa.visible = false
	_zoom(1.0, Vector2(0.5, 0.5))


func _abre_mapa(on: bool) -> void:
	_mapa.visible = on
	_arruma()


## Tocou na imagem: o alfinete cai ali e, se ninguém desistir, vira um chamado.
func aponta(p: Vector2) -> void:
	var c := sim.camera
	var m := ""
	if sim.guarita.queda:
		m = "R_QUEDA"
	elif sim.lavadores.limpando(c):
		m = "R_EQUIPE"
	elif not sim.sinal(c) and not sim.fora_do_ar(c):
		m = "R_SEM_SINAL"
	if m == "":
		pin.toca(p)
	else:
		Sfx.toca("erro", 0.4)
		avisos.poe(tr(m), "central", 2.2)


func _envia(c: String, p: Vector2) -> void:
	if sim.reportar(c, p) != "":
		return
	_dica_some("T_ACHOU")
	if sim.tutorial == 2:
		Sfx.fala("TUT_4")
		dica("T_VER")


func _ferramenta(f: String) -> void:
	if not _troca.is_empty() or sim.guarita.queda:
		return
	if f == "fant" and not sim.ligadas.get("fant", false) and sim.bateria < float(sim.cfg.fant_minimo):
		Sfx.toca("erro", 0.5)
		dica("T_FANT_3")
		return
	if f == "term" and not sim.camera in ["corredor", "vo"]:
		Sfx.toca("erro", 0.5)
		return
	var on: bool = not sim.ligadas.get(f, false)
	Sfx.toca("ferramenta" if f != "fant" or not on else "fant_liga", 0.6)
	if f == "fant" and on:
		Sfx.legenda_som("S_FANT", 2.6)
	if f == "mic":
		_liga(f, on)
	else:
		_troca = {"f": f, "on": on, "ate": sim.t + float(sim.cfg.ferramenta_seg)}


func _liga(f: String, on: bool) -> void:
	sim.liga(f, on)
	cena.ir = sim.ligadas.get("ir", false)
	cena.term = sim.ligadas.get("term", false)
	cena.fant = sim.ligadas.get("fant", false)
	Sfx.abafado = 1.0 if sim.ligadas.get("mic", false) else 0.0


func cena_mic() -> bool:
	return sim.ligadas.get("mic", false)


func _zoom(z: float, c: Vector2) -> void:
	mon.zoom = clampf(z, 1.0, 4.0)
	if mon.zoom > 1.05 and posto.quer < 0.5:                         # para ver de perto, primeiro chega o rosto
		posto.chega(true)
	var m := 0.5 / mon.zoom
	mon.centro = c.clamp(Vector2(m, m), Vector2(1 - m, 1 - m))


func _na_imagem(p: Vector2) -> Vector2:
	return ((p - _cr.position) / _cr.size - Vector2(0.5, 0.5)) / mon.zoom + mon.centro


## Uma evidência enquadrada? Devolve o id, ou "alcapao", ou "".
func _enquadrada() -> String:
	var p := mon.placa
	if p == null or mon.zoom < float(sim.cfg.zoom_evidencia) - 0.02 or not sim.sinal(sim.camera):
		return ""
	for e in sim.db.evidencias:
		if e.comodo != sim.camera or not sim.evidencia_aqui(e.id):
			continue
		var uv := Vector2(-1, -1)
		if e.has("anomalia"):
			var r := p.recorte(sim.db.visuais.get(e.anomalia, {}).get("imagem", e.anomalia), sim.noite)
			if not r.is_empty():
				uv = Vector2(r.ret.x + r.ret.z, r.ret.y + r.ret.w) / 2
		if e.has("ponto"):
			uv = p.na_tela(e.ponto)
		if uv.x >= 0 and ((uv - mon.centro) * mon.zoom).abs().x < 0.45 and ((uv - mon.centro) * mon.zoom).abs().y < 0.45:
			return e.id
	if sim.noite == 3 and sim.camera == "vo":
		var a := p.na_tela([2.25, 3.0, 0.0])
		if ((a - mon.centro) * mon.zoom).length() < 0.4:
			return "alcapao"
	return ""


func _registra() -> void:
	Sfx.toca("foto", 0.9)
	_clarao()
	var id := _enquadrada()
	if id == "alcapao":
		sim.olha_alcapao()
	elif id != "":
		sim.registra(id)
	else:
		avisos.poe(tr("J_NADA_FOTO"), "central", 2.0)


func _registra_foto() -> void:
	Sfx.toca("foto", 0.9)
	_clarao()
	sim.registra("E12")
	if gua.foto != null:
		gua.foto.pode_registrar = false


func registrou(id: String) -> void:
	_novas += 1
	avisos.poe(tr(id + "_T"), "novo", 5.0, tr("J_REGISTRADO") + " ·")
	if Profile.evidencias_todas():
		sim.tem_doze = true


func _clarao() -> void:
	var c := ColorRect.new()
	c.color = Color(1, 1, 1, 0.35 if Settings.pega("sem_piscar") else 0.7)
	Tema.cheio(c)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_frente.add_child(c)
	var tw := create_tween()
	tw.tween_property(c, "modulate:a", 0.0, 0.35)
	tw.tween_callback(c.queue_free)


## Tudo se cala por um tempo.
func silencio(seg: float) -> void:
	_mudo_ate = _rt + seg


## A luz da guarita falha por uns segundos: só o monitor fica aceso.
func apaga_lampada(seg: float) -> void:
	gua.sem_lampada = seg


## O sinal some das câmeras por dois ou três segundos.
func chuvisca(seg: float) -> void:
	_chuva_de = _rt
	_chuva_ate = _rt + seg


## O chiado vai subindo e vai baixando: nada estoura na tela.
func _chuva() -> float:
	var m := minf(0.7, (_chuva_ate - _chuva_de) * 0.4)
	return smoothstep(0.0, 1.0, minf((_rt - _chuva_de) / m, (_chuva_ate - _rt) / m)) if _rt < _chuva_ate else 0.0


## O monitor mudou de câmera por conta própria (a simulação já mudou: aqui é só a imagem).
func trocou_sozinha() -> void:
	if gua.visible:
		return
	_ult_cam = sim.camera
	pin.cancela()
	_zoom(1.0, Vector2(0.5, 0.5))
	mon.mostra(sim.camera)
	if cena.term and not sim.camera in ["corredor", "vo"]:
		_liga("term", false)


func sem_bateria() -> void:
	cena.fant = false
	dica("T_FANT_3")


func depois(seg: float, f: Callable) -> void:
	_falta.append({"t": _rt + seg, "f": f})


## Espera quem está falando acabar.
func _quando_calar(seg: float, f: Callable) -> void:
	depois(seg, func():
		if Sfx.falando != "":
			_quando_calar(1.0, f)
		else:
			f.call())


func toque_na_tela() -> bool:
	return DisplayServer.is_touchscreen_available()


func dica(k: String, com: Variant = null) -> void:
	_dica.text = tr(k) if com == null else tr(k) % com
	_dica_espera = 0.0
	var w: float = _dica.get_theme_font("font").get_string_size(_dica.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
	var cabe := size.x * 0.8 if gua.visible else minf(size.x * 0.8, _cr.size.x * 0.86)      # em cima da câmera, não passa da tela dela
	_dica.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if w > cabe else TextServer.AUTOWRAP_OFF
	_dica.custom_minimum_size.x = w / ceilf(w / cabe) + 90.0 if w > cabe else 0.0
	_dica.size = Vector2(_dica.custom_minimum_size.x, 0)          # já na largura nova: medida com a antiga, a caixa ficava várias linhas mais alta que a frase
	_dica.get_line_count()
	_dica.set_meta("k", k)
	_dica.visible = true
	_dica.reset_size()
	_dica_t = 9.0


func _dica_some(k: String) -> void:
	if _dica.visible and String(_dica.get_meta("k", "")).begins_with(k):
		_dica_t = minf(_dica_t, 0.6)
		_dica.visible = _dica.modulate.a > 0.0                         # ainda esperava a fala acabar: já não precisa aparecer


func escolha() -> void:
	_escolha = true
	if gua.visible and gua.lado == "janela":
		vira("mesa")


# ── gestos ──
func _gesto(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			_toques[e.index] = e.position
			if _toques.size() == 1:
				_comeca(e.position)
			elif _toques.size() == 2:
				var v := _toques.values()
				_d0 = v[0].distance_to(v[1])
				_z0 = mon.zoom
				_arrasta = true
		else:
			var sozinho := _toques.size() == 1
			_toques.erase(e.index)
			if sozinho:
				_solta(e.position)
	elif e is InputEventScreenDrag:
		_toques[e.index] = e.position
		if _toques.size() >= 2:
			var v := _toques.values()
			_zoom(_z0 * v[0].distance_to(v[1]) / maxf(_d0, 30.0), mon.centro if mon.zoom > 1.05 else _na_imagem((v[0] + v[1]) / 2))
		else:
			_move(e.position, e.relative)
	elif e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_comeca(e.position)
			else:
				_solta(e.position)
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var alvo := _na_imagem(e.position)
			var z := mon.zoom * (1.18 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1 / 1.18)
			z = 1.0 if z < 1.04 else z
			_zoom(z, alvo + (mon.centro - alvo) * mon.zoom / maxf(z, 1.0))
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION:
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT:
			_move(e.position, e.relative)
		pin.passa = _na_imagem(e.position) if _cr.has_point(e.position) else Vector2(-1, -1)      # o anel acompanha o cursor: dá para ver o que ele cobre antes de clicar


var _toque_ant := -1.0


func _comeca(p: Vector2) -> void:
	_t0 = p
	_t0t = _rt
	_arrasta = false
	if _mapa.visible:
		_abre_mapa(false)
	if _rt - _toque_ant < 0.32 and _cr.has_point(p):                 # dois toques: chega perto, e não reporta
		pin.cancela()
		if posto.quer < 0.5:
			chega(true)
		else:
			_zoom(1.0 if mon.zoom > 1.5 else 2.7, _na_imagem(p))
		_arrasta = true
		_toque_ant = -1.0
	else:
		_toque_ant = _rt


func _move(p: Vector2, rel: Vector2) -> void:
	if mon.zoom > 1.05:
		_zoom(mon.zoom, mon.centro - rel / (_cr.size * mon.zoom))
		_arrasta = true


func _solta(p: Vector2) -> void:
	if _arrasta:
		return
	var d := p - _t0
	if absf(d.x) > 110 and absf(d.x) > absf(d.y) * 1.3:
		troca(-1 if d.x > 0 else 1)
	elif d.y > 130 and d.y > absf(d.x) * 1.3:
		vira("mesa")
	elif d.length() < 24:
		var q := posto.em(p)
		if q != "":
			vai(q)
		elif _cr.has_point(p):
			aponta(_na_imagem(p))


func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventKey) or not e.pressed or e.echo or _acabou:
		return
	match e.keycode:
		KEY_LEFT, KEY_A: vai_ou(-1)
		KEY_RIGHT, KEY_D: vai_ou(1)
		KEY_DOWN, KEY_S:
			if not gua.visible:
				vira("mesa")
		KEY_UP, KEY_W:
			if gua.visible:
				vai_monitor()
		KEY_SPACE, KEY_R:
			var m := get_global_mouse_position()
			if not gua.visible and not _mapa.visible and _cr.has_point(m):
				aponta(_na_imagem(m))
		KEY_M:
			if not gua.visible:
				_abre_mapa(not _mapa.visible)
		KEY_I: _tecla("ir")
		KEY_F: _tecla("fant")
		KEY_Z:
			if not gua.visible:
				chega(posto.quer < 0.5)
		KEY_C: _tecla("mic")
		KEY_T: _tecla("term")
		KEY_P: _pausar(true)
		KEY_1, KEY_2, KEY_3:
			if not gua.visible and _pod.size() > e.keycode - KEY_1:
				_poder(_pod.keys()[e.keycode - KEY_1])


func _tecla(f: String) -> void:
	if _ferr.has(f) and not gua.visible:
		_ferramenta(f)


func vai_ou(d: int) -> void:
	if gua.visible:
		vira("janela" if gua.lado == "mesa" else "mesa")
	else:
		troca(d)


## Botão Voltar do Android e Esc: fecha o que estiver por cima; sem nada aberto, pausa.
func volta() -> void:
	if _pausa.visible:
		_pausar(false)
	elif not pin.quer.is_empty():
		pin.cancela()
	elif _mapa.visible:
		_abre_mapa(false)
	elif gua.visible and gua.tem_painel():
		gua.fecha_painel()
	elif gua.visible:
		vai_monitor()
	elif mon.zoom > 1.05:
		_zoom(1.0, Vector2(0.5, 0.5))
	elif posto.quer > 0.5:
		chega(false)
	else:
		_pausar(true)


func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_PAUSED and sim != null and not _acabou:
		_pausar(true)


## Pausa que não veio de um botão: celular em pé, aba escondida.
func pausa_fora() -> void:
	if sim != null and not _acabou and not get_tree().paused:
		_pausar(true)


# ── cada quadro ──
func _process(dt: float) -> void:
	var agora := Time.get_ticks_msec()
	var parado := agora - _relogio                                 # pelo relógio: o motor nunca entrega um dt maior que uns décimos
	_relogio = agora
	if parado > 3000 and _rt > 4.0 and OS.has_feature("web") and not carga.trabalhando():      # a aba ficou escondida: volta pausado (nos primeiros segundos, é só a câmera sendo desenhada pela primeira vez num aparelho lento)
		pausa_fora()
		return
	if carga.trabalhando():
		carga.passo()
		return
	_rt += dt
	for q in _falta.duplicate():
		if _rt >= q.t:
			_falta.erase(q)
			q.f.call()
	if _acabou:
		_desenha(dt)
		return
	sim.avanca(minf(dt, 0.25) * veloc)
	for e in sim.tira_eventos():
		ev.trata(e)
	if _acabou:
		return
	ev.passo(dt)
	cena.passo(sim, dt, sim.vendo(sim.camera))
	if not _troca.is_empty() and sim.t >= _troca.ate:
		_liga(_troca.f, _troca.on)
		_troca = {}
	_sons(dt)
	carga.adianta(sim, dt)
	_desenha(dt)


func _desenha(dt: float) -> void:
	var c := sim.camera
	var ia := posto.andando()
	posto.visible = not gua.visible
	posto.sem_lampada = gua.sem_lampada
	posto.passo(dt, cena, not _acabou and (gua.visible and gua.lado == "mesa" or not gua.visible and posto.perto < 0.97))
	if ia:
		_arruma()
	Legenda.margem = maxf(Tema.seguro(self).w, 24.0) if _mapa.visible else 74.0 if posto.perto > 0.5 else maxf(74.0, size.y - _cr.end.y + 16.0)      # sentado, a frase fica dentro da tela grande: embaixo dela estão os botões; com a planta aberta, na faixa que sobra embaixo
	cena.zoom = mon.zoom
	var e := cena.estado(sim, c)
	if cena.engasgou:
		cena.engasgou = false
		Sfx.toca("troca_cam", 0.3)
	if not gua.visible or gua.lado == "mesa":                       # na mesa, o monitor continua ligado
		mon.grao_x = 0.4 if Settings.pega("grao_reduzido") else 1.0
		mon.chiado_extra = maxf(_chuva(), 0.85 if not _troca.is_empty() else 0.0)
		mon.atualiza(e)
	mon.visible = not gua.visible and mon.placa != null
	_let.visible = not gua.visible
	pin.visible = mon.visible and not (e.sinal or e.queda)
	_let.titulo = "CAM %d  %s" % [int(sim.db.comodos[c].cam), tr("CAM_" + c)]
	_let.data = sim.cfg.data if not e.anoms.any(func(a): return a.id == "vo_1979") else "24-12-1979"
	_let.hora = sim.relogio()
	_let.play = e.get("congela", false)
	_let.extra = tr("J_FORA") if e.get("fora", false) else "IR" if cena.ir else (tr("F_TERM").to_upper() if cena.term else ("%s  %d%%" % [tr("F_FANT").to_upper(), int(ceilf(sim.bateria * 100.0))] if cena.fant else ""))
	_let.rec = not sim.guarita.queda
	_let.desvia(Legenda.topo, Legenda.larg)
	_hud_estado(e)
	if _rt > 3.0 and mon.visible and not Video.relatorio.has("na_tela") and not (e.sinal or e.queda or cena.ir or cena.term or cena.fant or e.get("fora", false) or _mapa.visible or _pausa.visible or e.has("rosto_lente")) and _frente.get_child_count() == 0 and mon.chiado_extra <= 0.0 and not c in ["guarita", "porao"] and not mon.trocando():      # o vidro do monitor apagado se parece com essas duas
		Video.confere_na_tela(mon, _cr)
	mon.position = _cr.position
	_arruma_avisos()
	if _dica.visible:
		if Legenda.topo < INF and not gua.visible and _dica_espera < 7.0:      # enquanto alguém fala, a dica espera: as duas juntas tampam a câmera
			_dica_espera += dt
			_dica.modulate.a = 0.0
			return
		_dica_t -= dt
		_dica.size = _dica.get_combined_minimum_size()          # a altura só fica certa depois que a frase quebra em linhas
		var yd := _cr.end.y - (_dica.size.y + 40 if posto.perto < 0.5 else 250.0)
		yd = minf(yd, Legenda.topo - _dica.size.y - 16)
		_dica.position = Vector2((size.x - _dica.size.x) / 2, yd)
		_dica.modulate.a = clampf(_dica_t, 0.0, 1.0) if _hud.visible and not _mapa.visible else 0.0
		if _dica_t <= 0.0:
			_dica.visible = false


func _hud_estado(e: Dictionary) -> void:
	var l := sim.lavadores
	var c := sim.camera
	var tx := ""
	if sim.policia_em < INF:
		tx = tr("J_POLICIA") % int(ceilf(sim.policia_em - sim.t))
	elif sim.bloqueio > 0.0:
		tx = tr("R_OCUPADA") + " %d" % int(ceilf(sim.bloqueio))
	else:
		match l.estado:
			"van": tx = tr("J_LAV_VAN")
			"indo": tx = tr("J_LAV_INDO") % tr("COMODO_" + l.destino)
			"limpando": tx = tr("J_LAV_LIMPA") % tr("COMODO_" + l.onde) + "  %02d:%02d" % [int(l.falta(sim)) / 60, int(l.falta(sim)) % 60]
			"voltando": tx = tr("J_LAV_VOLTA")
		if not l.fila.is_empty():
			tx += "  +%d" % l.fila.size()
	if sim.poderes.sirene:
		tx += "  ·  " + tr("PD_sirene")
	if sim.poderes.parada(sim):
		tx = "%s  %d" % [tr("PD_folego"), int(ceilf(sim.poderes.parada_ate - sim.t))]
	for q in sim.efe.soltos.slice(0, 2):                               # quem você deixou entrar, enquanto ainda pesa
		var ck := "CURTO_" + String(q.id)
		if tr(ck) != ck:
			tx += "  ·  " + tr(ck)
	_status_l.text = tx
	_status_l.add_theme_font_size_override("font_size", 27 if tx.length() < 42 else 22)
	_status.reset_size()
	_status.visible = not avisos.mostrando()
	var fx := _faixa()
	_status.position = Vector2(maxf(fx.position.x, fx.get_center().x - _status.size.x / 2), fx.end.y - _status.size.y - 2.0)
	for k in _pod:
		var falta := sim.poderes.falta(sim, k)
		_pod[k].carga(1.0 - falta, 0.0)
		_pod[k].modulate.a = 1.0 if falta <= 0.0 else 0.55
		_pod[k].aceso = k == "sirene" and sim.poderes.sirene or k == "folego" and sim.poderes.parada(sim) or k == "varredura" and not sim.poderes.varre.is_empty()
	_sinal.visible = (e.sinal or e.queda) and not _mapa.visible
	if _sinal.visible:
		_sinal_s.text = tr("J_EQUIPE") if e.sinal else tr("J_SEM_LUZ") if sim.guarita.queda else tr("J_HORA_MORTA")
		_sinal.reset_size()
		_sinal.position = _cr.get_center() - _sinal.size / 2
	var ch := GuaritaUI.chama(sim)                                    # quem joga sem som também precisa saber que estão chamando
	_bt.guarita.texto(tr(ch) if ch in ["G_INTERFONE", "G_TELEFONE"] else tr("J_GUARITA"))
	_bt.guarita.aceso = ch != "" and (Settings.pega("sem_piscar") or fmod(_rt, 0.9) < 0.5)
	for f in FERR:
		if _ferr.has(f):
			_ferr[f].aceso = sim.ligadas.get(f, false)
	if _ferr.has("term"):
		_ferr.term.trava(not c in ["corredor", "vo"])
	if _ferr.has("fant"):
		_ferr.fant.carga(sim.bateria, float(sim.cfg.fant_minimo))
	var z := mon.zoom > 1.05
	_zoom_x.visible = z
	_seg.visible = z and mon.zoom >= float(sim.cfg.zoom_evidencia) - 0.02 and sim.sinal(c) and not _mapa.visible


const LEG_MIC := {"mic_trem": "S_TREM", "mic_roca": "S_ROCA", "mic_chiado": "S_CHIADO", "mic_choro": "S_CHORO", "mic_reza": "S_REZA", "mic_canta": "S_CANTA", "mic_mastiga": "S_MASTIGA", "mic_passos": "S_PASSOS", "mic_poco": "S_RESPIRA", "mic_caixinha": "S_CAIXINHA", "mic_range": "S_RANGE", "mic_relogio": "S_RELOGIO",
	"mic_corrente": "S_LAMPADA", "mic_corda": "S_CORDA", "mic_unhas": "S_UNHAS", "mic_cavalinho": "S_CAVALINHO"}


## Sons contínuos: rádio, a tensão que cresce com ela chegando, o que o microfone pega no cômodo.
func _sons(dt: float) -> void:
	if _rt < _mudo_ate or (sim.vendo("guarita") and not sim.guarita.outro.is_empty()):     # antes do pior, tudo para; e some também quando há alguém na sua cadeira
		if not _calado:
			_calado = true
			Sfx.para_lacos(0.15)
		return
	_calado = false
	var g := sim.cerco.valor()
	var escuro: bool = sim.guarita.queda or sim.roteiro.volta_luz > 0.0 or sim.roteiro.trava >= 0.0
	var mic: bool = cena_mic() and sim.lado == "monitor" and sim.sinal(sim.camera)
	var ouve := 0.25 if mic else 1.0
	Sfx.laco("musica_radio", 0.0 if escuro or not sim.guarita.radio or sim.guarita.voz_ativa() or _escolha else 0.30 * ouve * (1.0 - 0.5 * smoothstep(60, 95, g)), 0.8, 1.0 - 0.06 * smoothstep(50, 90, g))
	Sfx.laco("chiado_radio", 0.45 if sim.guarita.voz_ativa() else (0.0 if escuro or not sim.guarita.radio else 0.14 * smoothstep(25, 80, g)), 0.8)
	Sfx.laco("amb_guarita", 0.0 if sim.roteiro.trava >= 0.0 or (sim.guarita.queda and sim.guarita.queda_t < 5.0) else (0.2 if sim.guarita.queda else 0.5 * ouve), 0.8)
	Sfx.laco("reza_nelson", (0.34 if sim.lado == "monitor" else 0.62) * ouve if reza else 0.0, 2.5)
	var pausa := 0.0 if sim.guarita.queda and sim.guarita.queda_t < 5.0 else 1.0
	Sfx.laco("tensao", 0.75 * smoothstep(22, 90, g) * pausa if not _escolha else 0.5, 1.5)
	Sfx.laco("tensao_alta", 0.8 * smoothstep(70, 95, g) * pausa, 1.0)
	var c := sim.camera
	Sfx.laco("mic_" + ("fora" if c in ["frente", "guarita"] else "casa"), 0.55 if mic else 0.0, 0.4)
	Sfx.laco("mic_casa" if c in ["frente", "guarita"] else "mic_fora", 0.0, 0.4)
	Sfx.laco("mic_limpeza", 0.9 if cena_mic() and sim.lado == "monitor" and sim.lavadores.limpando(c) else (0.10 if sim.lavadores.limpando(c) and sim.lado == "monitor" else 0.0), 0.5)
	var quer := {}
	for a in sim.ativas:
		if a.comodo == c and sim.lado == "monitor" and sim.sinal(c) and not (a.falsa and cena.ir) and sim.db.visuais.get(a.id, {}).has("som"):
			if a.id == "vo_cadeira_balanca":                        # o rangido dela passa até sem o microfone, e para junto com a cadeira
				quer["mic_range"] = (0.95 if mic else 0.30) * cena.forca
			elif mic:
				quer[sim.db.visuais[a.id].som] = 0.95
	Sfx.laco("fant_ar", 0.55 if cena.fant and sim.lado == "monitor" and sim.sinal(c) else 0.0, 0.7)
	for id in LEG_MIC:
		Sfx.laco(id, quer.get(id, 0.0), 0.25 if id == "mic_range" else 0.8)
	_ouvido(dt, mic, c, quer)
	Sfx.laco("passos_equipe", 0.42 if sim.lado == "monitor" and cena.estado(sim, c).atores.any(func(a): return a.get("passo", 0.0) > 0.0) else 0.0, 0.5)


## O que o microfone ouve, escrito para quem não ouve. E, uma vez, alguém assobiando a música da caixinha.
func _ouvido(dt: float, mic: bool, c: String, quer: Dictionary) -> void:
	var k := ""
	if cena_mic() and sim.lado == "monitor":
		if sim.lavadores.limpando(c):
			k = "S_MURMURIO"
		elif mic:
			k = LEG_MIC.get(quer.keys()[0], "") if not quer.is_empty() else "S_NADA"
	if c + k != _mic_leg:
		_mic_leg = c + k
		_mic_t = 0.0
		return
	if k == "":
		return
	var antes := _mic_t
	_mic_t += dt
	var hora := 2.2 if k == "S_NADA" else 0.7
	if antes < hora and _mic_t >= hora and Sfx.falando == "":
		Sfx.legenda_som(k, 2.4)
	if k == "S_NADA" and _mic_t > 12.0 and not _assobio and sim.noite > 1 and c != "guarita" and Sfx.falando == "":
		_assobio = true
		if not Profile.tem("dias", "assobio") or randf() < 0.25:
			Profile.junta("dias", "assobio")
			Sfx.toca("assobio", 0.85)
			Sfx.legenda_som("S_ASSOBIO", 5.0)


# ── fim ──
func acaba(como: String) -> void:
	_acabou = true
	Sfx.abafado = 0.0
	fecha_tudo()
	_guarda_vistas()
	if sim.cobertura > 0:
		_acaba_curto(como)
		return
	Profile.d.tutorial = true
	Profile.junta("dias", "n%d" % sim.noite)
	if not sim.pesadelo:
		Profile.d.perdeu[str(sim.noite)] = int(Profile.d.perdeu.get(str(sim.noite), 0)) + 1 if como == "contaminado" else 0
	if como == "contaminado":                                     # perdeu: na próxima, o Ademar explica a janela de novo
		Profile.d.dias.erase("janela")
	var d := _resumo(como)
	if como in ["sol", "transferencia"]:
		var k := ("p%d" if sim.pesadelo else "%d") % sim.noite
		Profile.nota_noite(k, d.nota.valor, d.nota.letra)
		if como == "sol":
			Profile.d.noite = maxi(int(Profile.d.noite), sim.noite + 1)
	Profile.salva()
	match como:
		"sol":
			Sfx.para_lacos(3.0)
			Sfx.toca("passarinhos", 0.7)
			Sfx.legenda_som("S_PASSARINHO")
			depois(1.0, func(): Sfx.fala("ADEMAR_FIM_%d" % sim.noite))
			_clareia()
			depois(6.5, func(): Router.vai("laudo", d, 0.8))
		"contaminado":
			_silencio()
			Router.vai("gameover", d, 0.05)
		_:
			_silencio()
			Profile.junta("finais", como)
			d["final"] = como
			Router.vai("final", d, 0.05 if como == "olhos" else 0.8)


## O que o laudo e a tela da derrota precisam saber deste turno. Aqui também se paga: cada fim de turno dá vales.
func _resumo(como: String) -> Dictionary:
	var d := {"noite": sim.noite, "pesadelo": sim.pesadelo, "cobertura": sim.cobertura, "camera": sim.camera, "nota": sim.nota(_novas), "laudos": sim.laudos, "novas": sim.evidencias, "hora": sim.relogio(), "nelson": sim.guarita.nelson,
		"faltam": sim.contam(), "onde": sim.onde_falta(), "causa": sim.causa, "quem": sim.quem_matou, "regras": sim.regra.hoje.size(), "guardadas": sim.regra.guardadas().size()}
	d["vales"] = Vales.conta(sim.db.melhorias.vales, {"venceu": como != "contaminado", "noite": sim.noite, "cobertura": sim.cobertura, "pesadelo": sim.pesadelo, "letra": d.nota.letra, "horas": sim.hora() - sim.comeca, "regras": sim.regra.paga()})
	Profile.paga(int(d.vales.total))
	return d


## O plantão curto não mexe na história: nem ficha, nem noite aberta, nem fim. Só paga.
func _acaba_curto(como: String) -> void:
	var d := _resumo(como)
	if como == "contaminado":
		Profile.salva()
		_silencio()
		Router.vai("gameover", d, 0.05)
		return
	var k := str(sim.cobertura)
	Profile.d.cobriu[k] = int(Profile.d.cobriu.get(k, 0)) + 1
	Profile.nota_noite("k" + k, d.nota.valor, d.nota.letra)
	Profile.salva()
	Sfx.para_lacos(3.0)
	Sfx.toca("passarinhos", 0.7)
	Sfx.legenda_som("S_PASSARINHO")
	_clareia()
	depois(5.0, func(): Router.vai("laudo", d, 0.8))


func _clareia() -> void:
	var c := ColorRect.new()
	c.color = Color(0.92, 0.90, 0.86, 0.0)
	Tema.cheio(c)
	_frente.add_child(c)
	create_tween().tween_property(c, "color:a", 0.75, 6.0)
