class_name MonitorCam
extends Control
## O monitor: desenha uma câmera por vez a 14 quadros por segundo e passa pelo filtro do gravador.
## Não sabe nada das regras: recebe um retrato do cômodo (atualiza) e mostra.
## No aparelho em que isso sai preto (Video.simples), quem desenha é CamSimples, direto na tela, com contas mínimas.

const TAM := Vector2i(1280, 720)
const MAXR := 5
const VIRA := 1.7                             # a câmera que gira sozinha: quanto ela fecha o quadro, para mostrar só o que existe de verdade no cômodo
const PORTA := {"corredor": Vector2(1.0, 0.35), "davi": Vector2(0.0, 0.1), "vo": Vector2(1.0, 0.1)}      # e para que canto da imagem aponta: é sempre uma porta (sem nada aqui, a do alto, à esquerda)
const FRIOS := ["vo_ela_", "ela_", "gua_ela_", "cor_vulto", "cor_teto"]       # na térmica, gelados
const GENTE := ["presenca", "fantasma", "invasor", "corpo"]                    # no mesmo ponto da imagem, valem mais do que coisa
const NOTURNA := Vector4(0.30, 0.26, 0.24, 0.90)      # quanto sobra da luz da casa (ambiente, lâmpada, rua) e quanto entra do infravermelho da própria câmera
const LENTO := 15.0                          # quadros por segundo da câmera num aparelho que não dá conta
const SEM_SINAL := 0.70                       # a câmera que saiu do ar: só chiado

var noite := 1
var comodo := ""
var _minha := ""                           # o cômodo desta câmera; "comodo" é o que aparece nela (int_gemeo)
var placa: Placas
var fps := 30.0
var _cansado := 0.0                          # há quanto tempo o aparelho está desenhando devagar
var _devagar := false
var zoom := 1.0
var centro := Vector2(0.5, 0.5)
var chiado_extra := 0.0
var grao_x := 1.0
var sempre_sub := false                      # só a prova do Video: desenha do jeito normal mesmo sem saber se funciona
var mini := false                            # telinha do posto: pequena, poucos quadros por segundo, filtro mais simples
var tam := TAM
var no_tubo := false                         # dentro do vidro do monitor, e não solta na tela

var _vp: SubViewport                         # nulo no jeito simples
var _s: CamSimples                           # nulo no jeito normal
var _tela: ColorRect
var _extras: Array[ColorRect] = []           # as mudanças que passaram das que o shader junta de uma vez
var _mat: ShaderMaterial
var _img: Control
var _cc: ShaderMaterial
var _atores: Atores
var _t := 0.0
var _acc := 0.0
var _q := 0.0
var _troca := 0.0
var _estado := {}
var calor_agora := []                      # as manchas de calor desta imagem: [x, y, raio x, raio y, quanto]
var lampada := 1.0                         # quanto a lâmpada do cômodo está acesa
var _preto: ImageTexture
var _rosto_de := ""                        # quem está com o rosto na lente
var _fants := {}                             # quem não está vivo: id → Fantasma, por cima da placa
var _letras: Texture2D                       # a folha do letreiro, misturada à fita


func _ready() -> void:
	if mini:
		tam = Vector2i(208, 117)
	_monta()
	Settings.mudou.connect(_opcao)


## "Corrigir câmera preta" vale na hora, para todas as câmeras abertas.
func _opcao(k: String) -> void:
	if k == "video_compativel" and not sempre_sub and Video.simples() != (_s != null):
		refaz()


## Troca o jeito de desenhar com a câmera aberta.
func refaz() -> void:
	var onde := [zoom, centro]
	_solta_fants()
	for n in [_img, _vp, _atores]:
		if n != null:
			n.queue_free()
	_vp = null
	_s = null
	_extras.clear()
	_monta()
	move_child(_img, 0)
	if comodo != "":
		mostra(comodo, false)
		zoom = onde[0]
		centro = onde[1]


func _monta() -> void:
	var pi := Image.create(2, 2, false, Image.FORMAT_R8)
	_preto = ImageTexture.create_from_image(pi)
	_mat = ShaderMaterial.new()
	_atores = Atores.new()
	_atores.tam = tam
	add_child(_atores)
	if Video.simples() and not sempre_sub:
		_s = CamSimples.new()
		_s.mini = mini
		_s.resized.connect(redesenha)                              # os retângulos acompanham o monitor quando ele chega perto
		_img = _s
	else:
		_vp = _novo_vp()
		_mat.shader = preload("res://shaders/placa.gdshader")
		_tela = _novo_rect(_vp, _mat)
		_cc = ShaderMaterial.new()
		_cc.shader = preload("res://shaders/mini.gdshader") if mini else preload("res://shaders/cctv.gdshader")
		if not mini:
			_cc.set_shader_parameter("quadro", _vp.get_texture())
		var tr2 := TextureRect.new()
		tr2.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr2.texture = _vp.get_texture()
		tr2.material = _cc
		_cc.set_shader_parameter("tubo", 1.0 if no_tubo else 0.0)
		_img = tr2
		_poe_letras()
	_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_img)
	_img.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _novo_vp() -> SubViewport:
	var v := SubViewport.new()
	v.size = tam
	v.disable_3d = true
	v.transparent_bg = true                                        # imagem de 8 bits por cor: o formato que nenhum celular recusa
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(v)
	return v


func _novo_rect(v: SubViewport, m: ShaderMaterial) -> ColorRect:
	var c := ColorRect.new()
	c.size = tam
	c.material = m
	v.add_child(c)
	return c


## A imagem da câmera para usar em outro lugar (o monitor visto da mesa). No jeito simples não há: vai um preto, e quem usa mostra chiado.
func textura() -> Texture2D:
	return _preto if _vp == null else _vp.get_texture()


func material_filtro() -> ShaderMaterial:
	return _cc


## O letreiro entra na imagem? No jeito simples não há filtro: ele se desenha por cima.
func aceita_letras() -> bool:
	return _s == null and not mini


## A folha do letreiro (nula = sem letras).
func letras(f: Texture2D) -> void:
	if f != _letras:
		_letras = f
		_poe_letras()


func _poe_letras() -> void:
	if _cc != null and _s == null and not mini:
		_cc.set_shader_parameter("letras", _letras)
		_cc.set_shader_parameter("tem_letras", 0.0 if _letras == null else 1.0)


func mostra(qual: String, com_chiado := true) -> void:
	_minha = qual
	_abre(qual, com_chiado)


func _abre(qual: String, com_chiado: bool) -> void:
	comodo = qual
	_solta_fants()
	placa = Placas.abre(qual)
	zoom = 1.0
	centro = Vector2(0.5, 0.5)
	if com_chiado:
		_troca = 0.22
	if placa == null:
		return
	_atores.cena(placa, noite)
	_acc = 1.0
	if _s != null:
		return
	var b := placa.base(noite)
	_mat.set_shader_parameter("base", b.tex)
	_mat.set_shader_parameter("esc", b.esc)
	_mat.set_shader_parameter("limb", b.lim)
	_mat.set_shader_parameter("gmapa", placa.ganho())


## estado: anoms [{id, t, sem, passo, vira, forca, olhada, pos}], sinal, ir, term, atores, luz (Vector4), queda, congela, dia
## gemeo: o cômodo que aparece no lugar do desta câmera
func atualiza(estado: Dictionary) -> void:
	_estado = estado
	var quer: String = estado.get("gemeo", _minha)
	if quer != comodo and quer != "":
		var z := zoom
		var ce := centro
		_abre(quer, false)
		zoom = z
		centro = ce


## Ainda está no chiado da troca de câmera?
func trocando() -> bool:
	return _troca > 0.0


## Desenha já, sem esperar a vez.
func redesenha() -> void:
	_acc = 1.0


## Quantas vezes por segundo a imagem é refeita. Aparelho fraco desce sozinho, e só volta a subir quando sobra folga.
func _ritmo(dt: float) -> float:
	if mini or fps <= LENTO:
		return fps
	var real := Engine.get_frames_per_second()
	if real > 1.0:
		_cansado = clampf(_cansado + (dt if real < 27.0 else -dt if real > 45.0 else 0.0), 0.0, 3.0)
	if _cansado >= 3.0:
		_devagar = true
	elif _cansado <= 0.0:
		_devagar = false
	return LENTO if _devagar else fps


func _process(dt: float) -> void:
	_t += dt
	_troca = maxf(0.0, _troca - dt)
	_acc += dt * _ritmo(dt)
	if _s != null:
		_passo_simples()
	elif mini:
		_cc.set_shader_parameter("t", _t)
		_cc.set_shader_parameter("liga", 0.0 if _estado.get("queda", false) or placa == null else 1.0)
	if _acc < 1.0 or placa == null:
		if _s == null:
			_cc.set_shader_parameter("chiado", _chiado())
		return
	_acc = fmod(_acc, 1.0)
	if not _estado.get("congela", false):
		_q = _t
	_desenha()


## No jeito simples não há filtro de fita: o engasgo (a pista dos fantasmas, e o que cobre uma mudança na frente do jogador) vira uma rajada de chiado.
func _passo_simples() -> void:
	_s.passo(_q, maxf(_chiado(), 0.7 * float(_estado.get("falha", 0.0))), placa != null and not _estado.get("queda", false), mini or no_tubo)


func _chiado() -> float:
	if _estado.get("fora", false) and not _estado.get("queda", false):
		return SEM_SINAL + 0.12 * sin(_t * 2.3) * sin(_t * 0.7)
	if _estado.get("sinal", false) or _estado.get("queda", false):
		return 1.0 if not _estado.get("queda", false) else 0.0
	return clampf(maxf(_troca / 0.22 * 1.3, chiado_extra), 0.0, 1.0)


func _desenha() -> void:
	var e := _estado
	var p := Placas._v4(_lista_pesos(placa.cab.pesos))
	var luz: Vector4 = e.get("luz", Vector4.ONE)
	p *= luz
	var grupos := []                                           # cada mudança: {recs, pri (quem ganha no mesmo ponto), frio}
	var cam := ""
	var calor := []
	var bulbo := Vector4.ZERO
	var anoms: Array = e.get("anoms", []) if not e.get("fora", false) else []
	var vai := Chega.qual(anoms)
	var pose := {}
	if vai > 0:                                                 # quem percebeu você vai no primeiro recorte: é o único que sabe sair do lugar
		anoms = [anoms[vai]] + anoms.slice(0, vai) + anoms.slice(vai + 1)
	for i in anoms.size():
		var a: Dictionary = anoms[i]
		var v := Visual.de(a.id, a.t, a.get("sem", 0), placa, noite, a)
		p *= v.pesos
		if i == 0 and vai >= 0 and not v.recs.is_empty():
			var r: Dictionary = _maior(v.recs)
			var corpo := placa.gente(r.id, noite, r.q)
			if not corpo.is_empty() or not placa.tem_corpo(r.id, noite) or a.id in Chega.PARADAS:      # olhos que piscam embaixo da cama: no quadro sem silhueta, fica nítido o que mudou
				pose = Chega.pose(placa, corpo, int(a.encara[0]), float(a.encara[1]), _q, int(a.get("sem", hash(a.id) % 97)), not e.get("dia", false) and not e.get("fant", false), a.id)
			if not pose.is_empty():
				v.recs = [{"id": r.id, "q": r.q, "m": 1.0}]
				if pose.vai_s.x > 3.5:                              # sem corpo: só o lugar dela fica nítido, e não um brilho que mudou no outro lado do cômodo
					pose.vai_b = Mira.caixa(DB.dados, comodo, r.id, noite)
		if not v.recs.is_empty():
			var td: String = DB.dados.por_id.get(a.id, {}).get("tipo", "presenca")
			grupos.append({"recs": v.recs, "pri": 3.0 if td in GENTE and DB.dados.visuais.get(a.id, {}).get("tipo", "") != "aberta" else 1.0})      # porta não é gente
		calor.append_array(v.calor)
		bulbo = v.get("bulbo", bulbo)
		if v.camera != "":
			cam = v.camera
	if e.has("voce"):
		calor.append([0.449, 0.425, 0.036, 0.078, float(e.voce)])
	calor_agora = calor
	lampada = clampf(p.y * 2.0, 0.0, 1.0)
	var resto := _aperta(grupos, not pose.is_empty())
	var recs := []
	var gr := []                                               # recorte → de qual mudança ele é
	var pri := []
	for g in grupos:
		for x in g.recs:
			gr.append(pri.size())
			recs.append(x)
		pri.append(g.pri)
	if e.get("ir", false):                                       # só o infravermelho, sem luz nenhuma da casa
		p = Vector4(0.22, 0.0, 0.0, 1.0)
	elif e.get("fant", false):                                    # a casa escurece e esfria: quem está ali é que acende
		p = Vector4(0.34, 0.05, 0.50, 0.26)
	else:
		p = Vector4(p.x * NOTURNA.x, p.y * NOTURNA.y, p.z * NOTURNA.z, NOTURNA.w * luz.w)      # a câmera enxerga pelo infravermelho dela; a luz da casa aparece por cima, mais fraca
		p = p.lerp(Vector4(0.22, 0.0, 0.0, 1.0), float(e.get("ir_sobe", 0.0)))       # o infravermelho acendendo devagar (a derrota)
	var de_dia: bool = e.get("dia", false) or cam == "dia"
	if de_dia:
		p = Placas._v4(placa.cab.sol) * float(e.get("sol", 1.0))
	var tom := Vector4(float(placa.cab.expo), float(placa.cab.pivo), float(placa.cab.get("suave", 0.88)), 0.0 if e.get("queda", false) or e.get("fora", false) else float(e.get("ganho", 1.0)))
	var ce := centro
	var zo := zoom
	if cam == "gira":
		var zg := lerpf(1.0, VIRA, smoothstep(0.0, 9.0, float(e.get("t_camera", 0.0))))
		var m := Vector2(0.5, 0.5) / zg
		ce = (centro - Vector2(0.5, 0.5)) / zg + m + (Vector2.ONE - 2.0 * m) * PORTA.get(comodo, Vector2.ZERO)      # nunca sai da imagem: não aparece borda preta
		zo = zoom * zg
	var ats: Array = e.get("atores", []) if Video.tem_imagem() else []
	var imgs := recs.map(_imagem_de)
	_atores.mostra(ats, p, de_dia, _tampas(recs, imgs, pose) if not ats.is_empty() else [], pose)
	if _s != null:
		var ord := range(imgs.size())
		ord.sort_custom(func(x, y): return pri[gr[x]] < pri[gr[y]] or (pri[gr[x]] == pri[gr[y]] and x < y))      # gente na frente de coisa
		_s.pinta({"base": placa.base(noite), "ganho": placa.ganho(), "recs": (resto.map(func(x): return [_imagem_de(x), x.m]) if not e.get("term", false) else []) + ord.map(func(i): return [imgs[i], recs[i].m, pose.vai_s.x if i == 0 and not pose.is_empty() and pose.vai_s.x < 3.5 else 0.0, _calor(recs[i]) if e.get("term", false) else 0.0]), "pesos": p,
			"mapa": Termico.textura(comodo) if e.get("term", false) else null, "manchas": calor, "lampada": lampada, "desce": Termico.desce(comodo), "tom": tom, "centro": ce, "zoom": zo,
			"gente": _atores.textura() if not ats.is_empty() else null, "calor": float(e.get("fig_quente", 1.0)), "term": e.get("term", false), "fant": e.get("fant", false), "vai": pose, "rosto": float(e.get("rosto_lente", 0.0)) if not mini else 0.0, "rosto_qual": e.get("rosto_qual", "lente")})
		_s.modulate = Color.WHITE if de_dia or e.get("fant", false) or e.get("term", false) else Color(0.84, 1.0, 0.90)      # o tom do infravermelho
		_passo_simples()                                           # a força de cada recorte chega no mesmo quadro que a imagem dele
		_fantasmas(e.get("fantasmas", []), ce, zo)
		return
	var infra: bool = not de_dia and not e.get("fant", false) and not e.get("term", false)
	var mapa: Texture2D = Termico.textura(comodo) if e.get("term", false) else null      # na térmica, o mapa de calor ocupa o lugar do quinto recorte
	for i in MAXR:
		var r: Dictionary = imgs[i] if i < imgs.size() and (mapa == null or i < MAXR - 1) else {}
		_mat.set_shader_parameter("r%d" % i, mapa if mapa != null and i == MAXR - 1 else r.get("tex", _preto))
		if r.is_empty():
			_mat.set_shader_parameter("inf%d" % i, Vector4.ZERO)
			continue
		_mat.set_shader_parameter("ret%d" % i, r.ret)
		_mat.set_shader_parameter("esc%d" % i, r.esc)
		_mat.set_shader_parameter("lim%d" % i, r.lim)
		_mat.set_shader_parameter("inf%d" % i, Vector4(recs[i].m, 1.0 if i > 0 and gr[i] == gr[i - 1] else 0.0, pri[gr[i]], _calor(recs[i]) if mapa != null else 0.0))
	_mat.set_shader_parameter("vai_s", Vector4.ZERO)
	_olhos_no_escuro(grupos if infra and pose.is_empty() else [])
	for k in pose:
		_mat.set_shader_parameter(k, pose[k])
	_poe_extras(resto.map(func(x): return [_imagem_de(x), x.m]) if not e.get("term", false) else [], p, tom, ce, zo)      # na térmica, coisa parada não aparece
	_mat.set_shader_parameter("bulbo", bulbo)
	_mat.set_shader_parameter("pesos", p)
	_mat.set_shader_parameter("tom", tom)
	var graus := Vector4.ZERO
	for i in mini(4, calor.size()):
		_mat.set_shader_parameter("quente%d" % i, Vector4(calor[i][0], calor[i][1], calor[i][2], calor[i][3]))
		graus[i] = float(calor[i][4])
	_mat.set_shader_parameter("graus", graus)
	_mat.set_shader_parameter("modos", Vector4(1.0 if e.get("term", false) else 0.0, float(e.get("fig_quente", 1.0)), lampada, Termico.desce(comodo)))
	_mat.set_shader_parameter("vista", Vector4(ce.x, ce.y, zo, 0.0 if ats.is_empty() else 1.0))
	_mat.set_shader_parameter("fig", _atores.textura() if not ats.is_empty() else _preto)
	_mat.set_shader_parameter("rastro", _atores.rastro if not ats.is_empty() else Vector2.ZERO)
	_fantasmas(e.get("fantasmas", []), ce, zo)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if mini:
		_cc.set_shader_parameter("chiado", _chiado())
		return
	_cc.set_shader_parameter("t", _q)
	_cc.set_shader_parameter("termo_cor", 1.0 if e.get("term", false) else 0.0)
	_cc.set_shader_parameter("infra", 1.0 if infra else 0.0)
	_cc.set_shader_parameter("falha", float(e.get("falha", 0.0)))
	_cc.set_shader_parameter("fant", 1.0 if e.get("fant", false) else 0.0)
	var lente := float(e.get("rosto_lente", 0.0))
	var qual := "res://assets/ela/%s.webp" % e.get("rosto_qual", "lente")
	if lente > 0.0 and _rosto_de != qual and ResourceLoader.exists(qual):
		_rosto_de = qual
		_cc.set_shader_parameter("rosto", load(qual))
	_cc.set_shader_parameter("lente", lente if _cc.get_shader_parameter("rosto") != null else 0.0)
	_cc.set_shader_parameter("bafo", float(e.get("bafo", 0.0)))
	_cc.set_shader_parameter("desfoco", float(e.get("desfoco", 0.0)))
	_cc.set_shader_parameter("grao", 0.017 * grao_x)
	_cc.set_shader_parameter("zoom", zoom)
	_cc.set_shader_parameter("chiado", _chiado())


## Quem está parado no cômodo e pode tampar quem anda: o recorte da pessoa, e a que distância ela está, da cabeça aos pés.
## Onde são vários, a própria imagem diz a distância de cada um; se um deles saiu do lugar, vai à parte.
func _tampas(recs: Array, imgs: Array, pose: Dictionary) -> Array:
	var l := []
	for i in recs.size():
		var g: Dictionary = placa.gente(recs[i].id, noite, recs[i].q) if not imgs[i].is_empty() and recs[i].m > 0.5 else {}
		if g.is_empty():
			continue
		var vai := i == 0 and not pose.is_empty()
		var k: float = pose.vai_s.y if vai else 1.0
		var a := Vector2(pose.vai_h.w / Chega.ASP if vai else float(g.cab[1]), placa.longe(g.c3) / k)
		var b := Vector2(pose.vai_f.w / Chega.ASP if vai else float(g.fim[1]), placa.longe(g.pe) / k if g.has("pe") else a.y)
		var x := {"tex": imgs[i].tex, "ret": imgs[i].ret, "lim": imgs[i].lim, "longe": a.y}
		if g.has("t"):
			var saiu: bool = vai and pose.vai_s.x < 1.5
			l.append(x.merged({"z": Vector4(-1.0, Placas.LONGE, 0.0, 1.0 if saiu else 0.0), "vai": false}))
			if not saiu:
				continue
		l.append(x.merged({"z": Vector4(a.x, a.y, b.x, b.y) if b.x >= a.x else Vector4(b.x, b.y, a.x, a.y), "vai": vai}))
	l.sort_custom(func(x, y): return x.vai or (not y.vai and x.longe < y.longe))      # a que saiu do lugar vai na primeira: é a única que o shader sabe seguir
	return l.slice(0, 3)


func _imagem_de(x: Dictionary) -> Dictionary:
	return placa.recorte(x.id, noite, x.q) if x.m > 0.0 and (not mini or placa.pronto(x.id, noite, x.q)) else {}      # a telinha nunca trava o jogo para abrir uma imagem


static func _maior(l: Array) -> Dictionary:
	var r: Dictionary = l[0]
	for x in l:
		if x.m > r.m:
			r = x
	return r


## O shader junta MAXR recortes de uma vez. Passou disso: primeiro cada mudança fica com um quadro só, depois as de menor peso saem da conta
## (de "grupos") e são devolvidas, para irem por cima, cada uma no seu retângulo.
static func _aperta(grupos: Array, primeiro_fica: bool) -> Array:
	var conta := func() -> int: return grupos.reduce(func(n, g): return n + g.recs.size(), 0)
	if conta.call() > MAXR:
		for g in grupos:
			if g.recs.size() > 1:
				var r := _maior(g.recs)
				g.recs = [{"id": r.id, "q": r.q, "m": 1.0 if g.recs.reduce(func(n, x): return n + x.m, 0.0) > 0.9 else r.m}]
	var fora := []
	while conta.call() > MAXR:
		var k := grupos.size() - 1
		for i in range(1 if primeiro_fica else 0, grupos.size()):
			if grupos[i].pri < grupos[k].pri:
				k = i
		fora.append_array(grupos.pop_at(k).recs)
	return fora


func _poe_extras(l: Array, p: Vector4, tom: Vector4, ce: Vector2, zo: float) -> void:
	while _extras.size() < l.size():
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/placa_extra.gdshader")
		var c := _novo_rect(_vp, m)
		_vp.move_child(c, 1 + _extras.size())                        # por cima da placa, por baixo de quem não está vivo
		_extras.append(c)
	for i in _extras.size():
		var tem: bool = i < l.size() and not l[i][0].is_empty()
		_extras[i].visible = tem
		if not tem:
			continue
		var d: Dictionary = l[i][0]
		var b := placa.base(noite)
		var r: Vector4 = d.ret
		_extras[i].position = ((Vector2(r.x, r.y) - ce) * zo + Vector2(0.5, 0.5)) * Vector2(tam)
		_extras[i].size = Vector2(r.z - r.x, r.w - r.y) * zo * Vector2(tam)
		var par := {"gente": _atores.textura(), "tem_gente": 0.0 if _estado.get("atores", []).is_empty() else 1.0, "img": d.tex, "lim": d.lim, "luz": d.esc * p, "chao": b.tex, "lim2": b.lim, "luz2": b.esc * p, "ret": r, "tom": tom, "quanto": l[i][1]}
		for k in par:
			_extras[i].material.set_shader_parameter(k, par[k])


## fantasmas: [{id, fig, p: [x, y, z do pé] e alt, ou ret: [x0, y0, x1, y1] e dist; forca, luz, corpo, desfaz, ondula, halo, espelho, livre (não se esconde atrás de nada)}]
func _fantasmas(lista: Array, ce: Vector2, zo: float) -> void:
	var vivos := {}
	var q := Vector2(tam) if _vp != null else size
	for g in lista:
		vivos[g.id] = true
		if not _fants.has(g.id):
			var novo := Fantasma.novo(g.fig, float(hash(g.id) % 97))
			var pf := placa.profundidade()
			novo.p({"mascara": pf.tex, "zmax": pf.zmax})
			(_vp if _vp != null else _s).add_child(novo)
			_fants[g.id] = novo
		var f: Fantasma = _fants[g.id]
		f.veste(g.fig)
		var r: Rect2
		var some := 1.0
		var giro := 0.0
		var dist := float(g.get("dist", 0.0))
		if g.has("ret"):
			var rr: Array = g.ret
			if g.has("encara"):                                      # também percebe quem olha: não pisa no chão, vem inteira
				var z := Chega.paira(rr, dist, int(g.encara[0]), float(g.encara[1]), _q, int(g.get("sem", 0)))
				rr = z[0]
				dist = z[1]
				giro = z[2]
				some = z[3]
			r = Rect2(rr[0], rr[1], rr[2] - rr[0], rr[3] - rr[1])
		else:
			var pe := placa.na_tela(g.p)
			var topo := placa.na_tela([g.p[0], g.p[1], float(g.p[2]) + float(g.alt)])
			var h := pe.y - topo.y
			var w := h * f.aspecto() * TAM.y / TAM.x
			r = Rect2(lerpf(topo.x, pe.x, 0.3) - w / 2, topo.y, w, h)
		f.position = ((r.position - ce) * zo + Vector2(0.5, 0.5)) * q
		f.size = r.size * zo * q
		f.pivot_offset = f.size * Vector2(g.get("eixo", [0.5, 1.0])[0], g.get("eixo", [0.5, 1.0])[1])
		f.rotation = float(g.get("gira", 0.0))
		var termica: bool = _estado.get("term", false)
		var perto := 0.0                                                # alguém passa entre ela e a câmera?
		var longe_ := dist if g.has("dist") else (placa.longe(g.p) if g.has("p") else 0.0)
		for a in _estado.get("atores", []):
			var x := placa.na_tela([a.x, a.y, float(a.get("z", 0.0)) + 1.0]).x
			if placa.longe([a.x, a.y, float(a.get("z", 0.0)) + 1.0]) < longe_ and x > r.position.x - 0.08 and x < r.end.x + 0.08:
				perto = 1.0
		f.p({"anda": _atores.textura(), "anda_perto": perto})
		f.p({"onde": Vector4(r.position.x, r.position.y, r.end.x, r.end.y), "dist": -1.0 if g.get("livre", false) else (dist if g.has("dist") else placa.longe(g.p)), "t": _q, "pesc": Vector4(g.get("pesc", [0.5, 0.17, 0.16])[0], g.get("pesc", [0.5, 0.17, 0.16])[1], g.get("pesc", [0.5, 0.17, 0.16])[2], giro), "asp": r.size.y * 0.5625 / maxf(r.size.x, 0.001), "forca": some * float(g.get("forca", 1.0)) * (1.0 - _chiado() if _s != null else 1.0) * (0.0 if _estado.get("queda", false) else clampf(float(_estado.get("ganho", 1.0)), 0.0, 1.0)),
			"luz": 0.05 if termica else float(g.get("luz", 1.0)), "corpo": 0.8 if termica else float(g.get("corpo", 0.95)), "desfaz": float(g.get("desfaz", 0.30)),
			"ondula": float(g.get("ondula", 1.0)), "halo": 0.0 if termica else float(g.get("halo", 0.18)), "espelho": 1.0 if g.get("espelho", false) else 0.0})
	for k in _fants.keys():
		if not vivos.has(k):
			_fants[k].queue_free()
			_fants.erase(k)


## O calor de um recorte na térmica: gelado, quente ou nada; com 2 a mais se a imagem traz a silhueta de quem está nele, com 4 se traz também a de todos os outros.
func _calor(r: Dictionary) -> float:
	var id := String(r.id)
	var v := -1.0 if FRIOS.any(func(k): return id.begins_with(k)) else 0.85 * Termico.vida(DB.dados, id)
	var g: Dictionary = placa.gente(id, noite, r.q)
	if v != 0.0 and not g.is_empty():
		return v + (4.0 if g.has("t") else 2.0) * signf(v)
	if id.begins_with("gua_visita_"):
		return v * 1.3
	return 0.0 if v > 0.0 else v      # a porta que o ladrão arrombou não está quente


## No infravermelho, o fundo do olho devolve a luz da câmera: dois pontos acesos em quem está de frente, mesmo parado. De vez em quando, piscam.
func _olhos_no_escuro(grupos: Array) -> void:
	for g in grupos:
		if g.pri < 2.0:
			continue
		for r in g.recs:
			var q: Dictionary = placa.gente(r.id, noite, r.q) if r.m > 0.5 else {}
			var ol: Array = q.get("olhos", [])
			if ol.size() < 2:
				continue
			var sem := float(hash(r.id) % 97)
			var abre := 0.0 if fposmod(_q + sem, 5.0 + fposmod(sem, 3.0)) < 0.18 else 1.0
			_mat.set_shader_parameter("vai_o", Vector4(ol[0][0], ol[0][1] * Chega.ASP, ol[-1][0], ol[-1][1] * Chega.ASP))
			_mat.set_shader_parameter("vai_b", Vector4(0.48 * abre * float(r.m), float(q.cab[2]) * 0.13, 0.0, 1.0))
			return
	_mat.set_shader_parameter("vai_b", Vector4.ZERO)


func _solta_fants() -> void:
	for k in _fants:
		_fants[k].queue_free()
	_fants.clear()


static func _lista_pesos(d: Dictionary) -> Array:
	return [d.get("amb", 1.0), d.get("lamp", 1.0), d.get("out", 1.0), d.get("ir", 0.0)]


## Imagem parada do que está na tela (laudo, Arquivo).
func retrato() -> Image:
	var i: Image = null if _vp == null else _vp.get_texture().get_image()
	if i != null and not i.is_empty():
		i.convert(Image.FORMAT_RGB8)                                # a transparência só diz onde há gente
	return i
