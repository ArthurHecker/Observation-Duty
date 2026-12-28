extends Control
## Contaminado, sem susto: as telas morrem uma a uma e a CAM 0 liga sozinha. Nela está você, de costas. A cada falha da fita ela está mais perto:
## no vidro, na porta, atrás da cadeira, no seu ouvido. Depois a tela apaga, e no vidro escuro o seu reflexo não está sozinho.
## Você cai de cara na mesa, e a foto de 1979 está em pé na sua frente. Nela há duas pessoas que não estavam lá.
## Tudo sai de um relógio só (_t): um toque adianta para a próxima parte.

const ARTE := "res://assets/guarita/"
const POSTO := Vector2(2400, 1800)
const MESA := Vector2(2000, 1500)
const RUIDO := 0.9                                     # as telinhas começam a morrer
const CAM0 := 2.4                                      # a CAM 0 aparece na tela grande
## quando · câmera (é sempre a CAM 0, que vai chegando perto sozinha) · o que está lá · quanto dela já é gente
const CENAS := [[CAM0, "guarita", "", 0.0], [4.7, "guarita", "fim_vidro", 0.86], [6.9, "guarita", "fim_porta", 1.0], [8.9, "fim", "fim_entra", 1.0], [11.0, "fim", "fim_atras", 1.0], [13.3, "fim", "fim_maos", 1.0], [15.6, "fim_perto", "", 0.0]]
## Chamados à toa demais: quem vem é a equipe. Um atrás da van, dois na sua janela, e a sua cadeira vazia.
const LEVAM := [[CAM0, "guarita", "", 0.0], [5.0, "guarita", "gua_van", 1.0], [8.2, "guarita", "gua_guardas", 1.0], [12.0, "guarita", "guarita_vazia", 1.0]]
const LEVOU := 15.6                                    # e a tela apaga
const SONS_LEVAM := [[0.0, "chiado", 0.9], [0.1, "luz_cai", 0.5], [CAM0, "troca_cam", 0.8], [LEVAM[1][0], "relance", 0.5], [6.4, "passo_molhado", 0.5], [LEVAM[2][0], "relance", 0.55], [9.6, "macaneta", 0.8], [10.8, "porta_devagar", 1.0],
	[11.6, "luz_cai", 0.8], [LEVAM[3][0], "relance", 0.5], [13.6, "porta_van", 0.9], [LEVOU, "luz_cai", 0.8]]
const VOZ := 16.4                                      # "olha pra mim, meu filho"
const VIRA := [18.7, 20.1]                             # o rosto dela se vira para a câmera
const OLHO := [19.4, 21.8]                             # e o infravermelho acende devagar
const APAGA := 23.4
const REFLEXO := [24.3, 25.9, 28.2]                    # na tela apagada: você aparece · ela começa a aparecer · está inteira
const CAI := 29.8
const BATE := CAI + 0.55
const ABRE := BATE + 2.45                              # os olhos
const DOIS := [ABRE + 5.6, ABRE + 9.4]                 # as duas pessoas
const PISCA := ABRE + 11.0
const FIM := ABRE + 14.0
const SONS := [[0.0, "chiado", 0.9], [0.1, "luz_cai", 0.5], [CAM0, "troca_cam", 0.8], [CENAS[1][0], "relance", 0.5], [CENAS[2][0] - 0.7, "porta_devagar", 1.0], [CENAS[3][0], "relance", 0.45], [CENAS[4][0], "relance", 0.55], [CENAS[5][0], "relance", 0.6],
	[CENAS[5][0] + 0.4, "respiracao_perto", 0.9], [VOZ, "fala:ELA_FIM", 1.0], [VIRA[0], "madeira_range", 0.5], [APAGA, "luz_cai", 0.9], [REFLEXO[1] - 0.3, "respiracao_perto", 0.7], [BATE, "cai_mesa", 1.0], [BATE + 0.4, "desmaia", 0.9],
	[ABRE + 0.5, "lampada", 0.6], [DOIS[0] - 0.5, "lampada", 0.8], [DOIS[1] + 0.3, "respiracao", 0.6]]

var _d := {}
var _t := 0.0
var _feitos := {}
var _posto: Control
var _luz: ShaderMaterial
var _cam: MonitorCam
var _let: Letreiro
var _minis: Array = []
var _mesa: Control
var _mats: Array = []
var _dois: TextureRect
var _olhos: ShaderMaterial
var _preto: ColorRect
var _foto := PackedVector2Array([Vector2(393, 326), Vector2(1465, 346), Vector2(1519, 1106), Vector2(379, 1143)])
var _pronto := false
var _primeira := false
var _curto := false                                    # plantão curto: acaba na queda. O que se vê na mesa é da história
var _cena := -1
var _reflexo: Array[TextureRect] = []
var _abrir: Array[Callable] = []                       # as imagens das câmeras de perto, abertas uma por quadro enquanto as telinhas morrem
var _cenas := CENAS
var _levou := false                                    # a equipe veio buscar você
var _olhou := false                                    # você encarou alguém por tempo demais: o rosto dele ainda está na lente


func recebe(d: Dictionary) -> void:
	_d = d
	_olhou = d.get("causa", "") == "encarou"
	_levou = d.get("causa", "") == "chamados"
	if _levou:
		_cenas = LEVAM


func _ready() -> void:
	add_child(Tema.fundo(Color.BLACK))
	_curto = int(_d.get("cobertura", 0)) > 0
	_primeira = not _curto and Profile.junta("finais", "contaminado")
	Sfx.para_lacos(0.2)
	var g: Variant = Dados.le("res://data/guarita.json")
	_monta_posto(g.get("monitor", {}))
	_monta_mesa(g.get("caida", {}))
	_preto = Tema.fundo(Color.BLACK)
	_preto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_preto)
	var ol := Tema.fundo(Color.WHITE)
	ol.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_olhos = ShaderMaterial.new()
	_olhos.shader = preload("res://shaders/palpebra.gdshader")
	ol.material = _olhos
	add_child(ol)
	var leg := Legenda.new()
	add_child(leg)
	resized.connect(_quadro)
	for c in ["guarita", "fim", "fim_perto"]:
		if Placas.existe(c):
			_abrir.append(func(): Placas.abre(c).base(_noite_de(c)))
	for q in _cenas + ([] if _levou else [[0, "fim_perto", "fim_vira"]]):
		if q[2] != "" and Placas.existe(q[1]):
			_abrir.append(func(): Placas.abre(q[1]).recorte(q[2], _noite_de(q[1])))
	_quadro()


## As câmeras de perto só existem na primeira noite.
func _noite_de(c: String) -> int:
	return int(_d.get("noite", 1)) if c == "guarita" else 1


func _tex(n: String) -> Texture2D:
	return load(ARTE + n + ".webp") if ResourceLoader.exists(ARTE + n + ".webp") else null


func _imagem(pai: Control, tx: Texture2D, r: Rect2, sh: String) -> TextureRect:
	var i := TextureRect.new()
	i.texture = tx
	i.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	i.mouse_filter = Control.MOUSE_FILTER_IGNORE
	i.material = ShaderMaterial.new()
	i.material.shader = load("res://shaders/%s.gdshader" % sh)
	pai.add_child(i)
	i.position = r.position
	i.size = r.size
	return i


func _monta_posto(m: Dictionary) -> void:
	_posto = Control.new()
	_posto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_posto)
	_luz = _imagem(_posto, _tex("monitor"), Rect2(Vector2.ZERO, POSTO), "guarita").material
	_luz.set_shader_parameter("escuro", _tex("monitor_escuro"))
	var q := func(v: Array) -> Rect2: return Rect2(Vector2(v[0], v[1]) * POSTO, Vector2(v[2] - v[0], v[3] - v[1]) * POSTO)
	var noite := int(_d.get("noite", 1))
	var usa: Array = DB.dados.noites[str(noite)].cameras
	for i in mini(Posto.ORDEM.size(), m.get("minis", []).size()):
		if not usa.has(Posto.ORDEM[i]) or not Placas.existe(Posto.ORDEM[i]):
			continue
		var f := MonitorCam.new()
		f.mini = true
		f.fps = 5.0
		f.noite = noite
		_posto.add_child(f)
		var r: Rect2 = q.call(m.minis[i])
		f.position = r.position
		f.size = r.size
		f.mostra(Posto.ORDEM[i], false)
		_minis.append(f)
	_cam = MonitorCam.new()
	_cam.no_tubo = true
	_cam.noite = noite
	_posto.add_child(_cam)
	_let = Letreiro.new()
	_let.em(_cam)
	_posto.add_child(_let)
	var t: Rect2 = q.call(m.get("tela", [0.2163, 0.2494, 0.7838, 0.675]))
	_cam.position = t.position
	_cam.size = t.size
	_let.position = t.position
	_let.size = t.size
	var c: String = _d.get("camera", "sala")
	_cam.mostra(c if Placas.existe(c) else "guarita", false)
	_let.titulo = "CAM %d  %s" % [int(DB.dados.comodos.get(c, {"cam": 0}).cam), tr("CAM_" + c)]
	_let.data = DB.dados.noites[str(noite)].data
	_let.hora = String(_d.get("hora", "03:33"))
	for n in ["reflexo", "reflexo_ela"]:                         # no vidro da tela apagada
		var r := _imagem(_posto, _tex(n), t, "reflexo")
		r.visible = false
		_reflexo.append(r)


func _monta_mesa(m: Dictionary) -> void:
	_mesa = Control.new()
	_mesa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_mesa)
	var a := _imagem(_mesa, _tex("caida"), Rect2(Vector2.ZERO, MESA), "turvo")
	_mats.append(a.material)
	var r: Array = m.get("camadas", {}).get("dois", [0, 0, 1, 1])
	_dois = _imagem(_mesa, _tex("caida_dois"), Rect2(Vector2(r[0], r[1]) * MESA, Vector2(r[2] - r[0], r[3] - r[1]) * MESA), "turvo")
	_mats.append(_dois.material)
	if m.has("foto"):
		_foto = PackedVector2Array(Array(m.foto).map(func(p): return Vector2(p[0], p[1]) * MESA))
	for i in 2:
		var s: Vector2 = [a, _dois][i].size
		_mats[i].set_shader_parameter("aspecto", Vector2(MESA.x / s.x, MESA.x / s.y))


## Um ponto da foto (0 a 1) na imagem da mesa.
func _na_foto(u: float, v: float) -> Vector2:
	return _foto[0].lerp(_foto[1], u).lerp(_foto[3].lerp(_foto[2], u), v)


func _process(dt: float) -> void:
	_t += dt
	if not _abrir.is_empty() and _t > 0.25:
		(_abrir.pop_front() as Callable).call()
	for s in SONS_LEVAM if _levou else SONS:
		if _t >= s[0] and not _feitos.has(s):
			_feitos[s] = true
			if _curto and s[0] > BATE + 0.6:
				continue
			if _t - float(s[0]) > 0.5:                              # adiantado pelo toque: o que já passou não toca
				continue
			if String(s[1]).begins_with("fala:"):
				Sfx.fala(String(s[1]).substr(5))
			else:
				Sfx.toca(s[1], s[2])
	if _t >= BATE and not _feitos.has("bate"):
		_feitos["bate"] = true
		Settings.vibra(320)
	if (_t >= ABRE or _pronto) and not _feitos.has("tema"):
		_feitos["tema"] = true
		Sfx.laco("tema_menu", 0.42, 5.0, 0.5)                       # a caixinha, uma oitava abaixo
	if (_t >= FIM or (_curto and _t >= BATE + 1.6) or (_levou and _t >= LEVOU + 1.2)) and not _pronto:
		_pronto = true
		_botoes()
	_quadro()


## A cena inteira neste instante.
func _quadro() -> void:
	var t := _t
	_posto.visible = _levou or t < BATE
	_mesa.visible = t >= BATE and not _curto and not _levou
	_preto.color.a = 0.0
	if _levou:
		_no_posto(minf(t, LEVOU))
		_preto.color.a = smoothstep(LEVOU - 0.15, LEVOU, t) * (1.0 - 0.45 * smoothstep(LEVOU + 1.3, LEVOU + 3.2, t))      # a cadeira vazia volta, apagada, atrás do texto
	elif t < BATE:
		_no_posto(t)
	elif not _curto:
		_na_mesa(t)
	else:
		_preto.color.a = 1.0


func _no_posto(t: float) -> void:
	var k := minf(maxf(size.x / POSTO.x, size.y / POSTO.y), size.y / 1010.0)
	var foco := Vector2(1200, 860)
	var c := size / 2
	var q := pow(clampf((t - CAI) / (BATE - CAI), 0.0, 1.0), 2.2)    # a queda: a tela sobe, gira e chega perto
	var perto := smoothstep(CAM0, _cenas[-1][0], t)                       # e, antes dela, você se inclina para ver melhor
	k *= 1.0 + 0.30 * perto + 0.22 * smoothstep(REFLEXO[0], CAI, t) + 1.1 * q
	foco = foco.lerp(Vector2(1200, 832), perto) + Vector2(-60, 620) * q
	_posto.rotation = -0.62 * q
	_posto.scale = Vector2.ONE * k
	_posto.position = c - (foco * k).rotated(_posto.rotation)
	var falha := 0.5 + 0.5 * sin(t * 31.0) * sin(t * 13.7)
	var luz := 1.0 if t < 0.1 else (0.35 * falha if t < 1.1 else 0.16 + 0.05 * falha)
	if t >= APAGA:
		luz = 0.0 if t < CAI else 0.75 * (1.0 - q)                  # na queda a lâmpada volta por um instante: dá para ver a mesa chegando
	_luz.set_shader_parameter("lampada", luz)
	_luz.set_shader_parameter("cor", 0.25)
	_luz.set_shader_parameter("t", t)
	_preto.color.a = 1.0 - smoothstep(REFLEXO[0] - 0.5, REFLEXO[0] + 0.6, t) if t > APAGA and t < CAI else (maxf(1.0 - smoothstep(CAI, CAI + 0.10, t), smoothstep(0.82, 1.0, q)) if t >= CAI else 0.0)
	for i in _minis.size():
		_minis[i].atualiza({"sinal": true, "queda": t > RUIDO + i * 0.17 or t >= APAGA})
	for i in _reflexo.size():
		_reflexo[i].visible = t > REFLEXO[0] and t < CAI + 0.3
		_reflexo[i].material.set_shader_parameter("quanto", smoothstep(REFLEXO[0], REFLEXO[1], t) * (1.0 - smoothstep(REFLEXO[1], REFLEXO[2], t)) if i == 0 else smoothstep(REFLEXO[1], REFLEXO[2], t))
		_reflexo[i].material.set_shader_parameter("t", t)
	_let.visible = t < APAGA
	var qual := -1
	for i in _cenas.size():
		if t >= _cenas[i][0] and Placas.existe(_cenas[i][1]):
			qual = i
	if qual < 0:
		if _olhou and t < CAM0 - 0.8:
			var o := {"anoms": [], "t_camera": 99.0}
			var quem: String = _d.get("quem", "")
			if DB.dados.por_id.has(quem):
				o.anoms.append({"id": quem, "t": 99.0, "encara": [Encara.LENTE, 1.0], "eu": true})
			CenaCam.olhada({"fase": Encara.LENTE, "u": 1.0, "quebra": false}, o)
			o["falha"] = maxf(0.9 * smoothstep(CAM0 - 1.3, CAM0 - 0.8, t), 0.35 * falha * smoothstep(0.3, 1.0, t))
			_cam.atualiza(o)
			return
		_cam.atualiza({"sinal": true, "queda": t >= APAGA})
		return
	if qual != _cena:                                            # a fita falha, e ela está noutro lugar
		_cena = qual
		_cam.noite = _noite_de(_cenas[qual][1])
		_cam.mostra(_cenas[qual][1])
		_let.titulo = "CAM 0  " + tr("CAM_guarita")
	var olho := smoothstep(OLHO[0], OLHO[1], t)
	var e := {"anoms": [], "queda": t >= APAGA, "luz": Vector4(1, 0.62 + 0.25 * falha, 1.25, 1), "falha": 0.18 * smoothstep(OLHO[1], APAGA, t), "ir_sobe": olho}
	if _cenas[qual][2] != "":
		e.anoms.append({"id": _cenas[qual][2], "t": _cenas[qual][3]})
	if _cenas[qual][1] == "fim_perto" and t > VIRA[0]:
		e.anoms.append({"id": "fim_vira", "t": smoothstep(VIRA[0], VIRA[1], t)})
	_cam.atualiza(e)


func _na_mesa(t: float) -> void:
	var a := t - BATE
	var abre := smoothstep(ABRE, ABRE + 2.6, t)
	if t < ABRE + 1.3:                                                  # abre um pouco, pesa, abre de vez
		abre = 0.45 * smoothstep(ABRE, ABRE + 0.7, t) * (1.0 - 0.75 * smoothstep(ABRE + 0.7, ABRE + 1.2, t))
	else:
		abre = lerpf(0.11, 1.0, smoothstep(ABRE + 1.3, ABRE + 3.0, t))
	var pisca := smoothstep(PISCA - 0.14, PISCA, t) * (1.0 - smoothstep(PISCA + 0.16, PISCA + 0.55, t))
	abre *= 1.0 - pisca
	abre = lerpf(abre, 0.74, smoothstep(FIM - 1.4, FIM + 1.2, t))
	_olhos.set_shader_parameter("abre", abre)
	var u := smoothstep(ABRE + 1.0, PISCA, t) * 0.8 + 0.2 * smoothstep(PISCA + 0.1, PISCA + 0.2, t)      # chega mais perto; depois de piscar, um pouco mais
	var giro := lerpf(-0.30, -0.13, smoothstep(ABRE, ABRE + 5.0, t)) + 0.006 * sin(a * 1.1)
	var co := absf(cos(giro))
	var se := absf(sin(giro))
	var cobre := maxf((size.x * co + size.y * se) / MESA.x, (size.x * se + size.y * co) / MESA.y)
	var alto := _foto[3].distance_to(_foto[0])
	var k := maxf(cobre, lerpf(cobre * 1.05, size.y * 1.46 / alto, u))
	var foco := _na_foto(0.5, 0.52).lerp(_na_foto(0.455, 0.31), u)
	var m := (MESA / 2 - foco)                                           # sem mostrar a borda da imagem
	var folga := Vector2(maxf(0.0, MESA.x / 2 - (size.x * co + size.y * se) / 2 / k), maxf(0.0, MESA.y / 2 - (size.x * se + size.y * co) / 2 / k))
	foco = MESA / 2 - m.clamp(-folga, folga)
	_mesa.rotation = giro
	_mesa.scale = Vector2.ONE * k
	_mesa.position = size / 2 + Vector2(0, 3.0 * sin(a * 1.1)) - (foco * k).rotated(giro)
	var falha := 1.0
	for q in [[DOIS[0] - 0.45, 0.10], [DOIS[0] - 0.18, 0.22], [DOIS[1] + 0.35, 0.09]]:      # a lâmpada pisca antes de eles aparecerem
		if t > q[0] and t < q[0] + q[1]:
			falha = 0.10
	var turvo := 0.016 * (1.0 - smoothstep(ABRE + 0.6, ABRE + 3.6, t)) + 0.004 * pisca
	for i in 2:
		_mats[i].set_shader_parameter("raio", turvo)
		_mats[i].set_shader_parameter("luz", falha * (1.0 + 0.03 * sin(t * 17.0) * sin(t * 5.3)) * lerpf(1.0, 0.72, smoothstep(FIM - 1.0, FIM + 1.0, t)))
		_mats[i].set_shader_parameter("t", t)
	_mats[1].set_shader_parameter("grao", 0.0)
	_dois.modulate.a = smoothstep(DOIS[0], DOIS[1], t)


func _input(e: InputEvent) -> void:
	if _pronto or _t < 1.5 or (_primeira and _t < (LEVOU if _levou else CAI - 0.4)) or not (e is InputEventScreenTouch or e is InputEventMouseButton or e is InputEventKey) or not e.pressed:
		return
	if e is InputEventMouseButton and (e.button_index != MOUSE_BUTTON_LEFT or e.device == InputEvent.DEVICE_ID_EMULATION):
		return
	get_viewport().set_input_as_handled()
	Sfx.para_fala()
	if _levou:
		_t = maxf(_t, LEVOU)
		return
	_t = CAI - 0.4 if _t < CAI - 0.4 else (DOIS[0] - 0.6 if _t < DOIS[0] - 0.6 and _t > ABRE else (FIM - 0.2 if _t > DOIS[0] else _t))      # um toque pula para a próxima parte


func _botoes() -> void:
	var tx := Tema.rotulo(tr("FIM_OLHOU_TIT" if _olhou else ("FIM_CHAM_TIT" if _levou else "FIM_CONT_TIT")), 62, Tema.CLARO, "cam")
	var falta := int(_d.get("faltam", 0))
	var h := Tema.rotulo(tr("FIM_CONT_HORA") % Letreiro.so_hora(String(_d.get("hora", ""))) + ("  " + (tr("FIM_CONT_FALTA_N") % falta if falta > 1 else tr("FIM_CONT_FALTA_1")) if falta > 0 else ""), 34, Tema.CLARO, "maq")
	var onde := _onde()                                          # em que câmeras ainda havia coisa errada. O quê, não: isso é olhar de novo
	var pagou: Dictionary = _d.get("vales", {})
	var vl := Tema.rotulo(tr("L_CONSOLO") % int(pagou.total), 30, Tema.CLARO) if int(pagou.get("total", 0)) > 0 else null
	var dois := Tema.texto(tr("FIM_CONT_DOIS"), 1300, 34, Tema.CLARO, "maq")          # quem são os dois a mais na foto
	var olhou := Tema.texto(tr("FIM_OLHOU") % int(DB.dados.comodos.get(_d.get("camera", "sala"), {"cam": 0}).cam), 1300, 34, Tema.CLARO, "maq") if _olhou else (Tema.texto(tr("FIM_CHAM"), 1300, 34, Tema.CLARO, "maq") if _levou else null)      # por que acabou assim
	if _curto or _levou:                                                      # a foto e quem está nela são da história: o plantão curto não passa por ali
		dois = null
	for l in [tx, olhou, dois, h, onde, vl]:
		if l != null:
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var g := Gradient.new()                                       # o pé da imagem escurece para o texto se ler
	g.set_color(0, Color(0, 0, 0, 0))
	g.set_color(1, Color(0, 0, 0, 0.95))
	g.add_point(0.42, Color(0, 0, 0, 0.74))
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill_to = Vector2(0, 1)
	gt.width = 4
	gt.height = 128
	var pe := TextureRect.new()
	pe.texture = gt
	pe.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(pe)
	pe.set_anchors_preset(Control.PRESET_FULL_RECT)
	pe.anchor_top = 0.36
	pe.modulate.a = 0.0
	create_tween().tween_property(pe, "modulate:a", 1.0, 1.2)
	var a := Tema.botao(tr("B_TENTAR"), func(): Router.vai("jogo", {"noite": _d.get("noite", 1), "pesadelo": _d.get("pesadelo", false), "cobertura": _d.get("cobertura", 0)}, 0.8), true, 40)
	var b := Tema.botao(tr("B_MENU"), func(): Router.vai("menu"))
	var bs := [a, b]
	if int(pagou.get("total", 0)) > 0:
		bs.insert(1, Tema.botao(tr("M_ALMOX") + "  · %d" % int(Profile.d.vales), func(): Router.vai("almoxarifado")))
	for q in bs:
		q.custom_minimum_size = Vector2(430, 126)
	var li := Tema.linha(24, bs)
	li.alignment = BoxContainer.ALIGNMENT_CENTER
	var c := Tema.coluna(16, [tx, olhou, dois, h, onde, vl, li].filter(func(l): return l != null))
	add_child(c)
	c.modulate.a = 0.0
	create_tween().tween_property(c, "modulate:a", 1.0, 1.2)
	var arr := func(): c.position = Vector2((size.x - c.size.x) / 2, size.y - c.size.y - 52)
	c.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	arr.call_deferred()


## "Ainda tinha coisa errada em: CAM 2 Sala · CAM 7 Quarto do Davi"
func _onde() -> Label:
	var l: Array = _d.get("onde", []).map(func(c): return tr("FIM_CAM") % [int(DB.dados.comodos[c].cam), tr("COMODO_" + c)]).map(func(x): return x.replace(" ", "\u00a0"))
	if l.is_empty():
		return null
	return Tema.texto(tr("FIM_ONDE") % "  ·  ".join(l), 1500, 32, Tema.CLARO, "maqb")


func _exit_tree() -> void:
	Sfx.laco("tema_menu", 0.0, 0.8, 0.5)


## Para as fotos e os testes: vai direto a um instante da cena.
func pula(t: float) -> void:
	_t = t
	set_process(false)
	if t >= FIM and not _pronto:
		_pronto = true
		_botoes()
	_quadro()


func volta() -> void:
	Router.vai("menu")
