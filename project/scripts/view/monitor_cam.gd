class_name MonitorCam
extends Control
## O monitor: desenha uma câmera por vez a 14 quadros por segundo e passa pelo filtro do gravador.
## Não sabe nada das regras: recebe um retrato do cômodo (atualiza) e mostra.
## No aparelho em que isso sai preto (Video.simples), quem desenha é CamSimples, direto na tela, com contas mínimas.

const TAM := Vector2i(640, 360)
const MAXR := 5
const VIRA := 1.7                             # a câmera que gira sozinha: quanto ela fecha o quadro, para mostrar só o que existe de verdade no cômodo
const PORTA := {"corredor": Vector2(1.0, 0.35), "davi": Vector2(0.0, 0.1), "vo": Vector2(1.0, 0.1)}      # e para que canto da imagem aponta: é sempre uma porta (sem nada aqui, a do alto, à esquerda)
const FRIOS := ["vo_ela_", "ela_", "gua_ela_", "cor_vulto", "cor_teto"]       # na térmica, gelados

var noite := 1
var comodo := ""
var placa: Placas
var fps := 14.0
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
var _mat: ShaderMaterial
var _img: Control
var _cc: ShaderMaterial
var _atores: Atores
var _t := 0.0
var _acc := 0.0
var _q := 0.0
var _troca := 0.0
var _estado := {}
var _preto: ImageTexture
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
	comodo = qual
	_solta_fants()
	placa = Placas.abre(qual)
	zoom = 1.0
	centro = Vector2(0.5, 0.5)
	if com_chiado:
		_troca = 0.22
	if placa == null:
		return
	_atores.cena(placa)
	_acc = 1.0
	if _s != null:
		return
	var b := placa.base(noite)
	_mat.set_shader_parameter("base", b.tex)
	_mat.set_shader_parameter("esc", b.esc)
	_mat.set_shader_parameter("limb", b.lim)
	_mat.set_shader_parameter("gmapa", placa.ganho())


## estado: anoms [{id, t, sem, passo, vira, forca, olhada, pos}], sinal, ir, term, atores, luz (Vector4), queda, congela, dia
func atualiza(estado: Dictionary) -> void:
	_estado = estado


## Ainda está no chiado da troca de câmera?
func trocando() -> bool:
	return _troca > 0.0


## Desenha já, sem esperar a vez.
func redesenha() -> void:
	_acc = 1.0


func _process(dt: float) -> void:
	_t += dt
	_troca = maxf(0.0, _troca - dt)
	_acc += dt * fps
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
	if _estado.get("sinal", false) or _estado.get("queda", false):
		return 1.0 if not _estado.get("queda", false) else 0.0
	return clampf(maxf(_troca / 0.22 * 1.3, chiado_extra), 0.0, 1.0)


func _desenha() -> void:
	var e := _estado
	var p := Placas._v4(_lista_pesos(placa.cab.pesos))
	var luz: Vector4 = e.get("luz", Vector4.ONE)
	p *= luz
	var recs := []
	var gr := []                                               # recorte → de qual anomalia ele é
	var pri := [1.0, 1.0, 1.0, 1.0, 1.0]
	var cam := ""
	var calor := []
	var bulbo := Vector4.ZERO
	for a in e.get("anoms", []):
		var v := Visual.de(a.id, a.t, a.get("sem", 0), placa, noite, a)
		p *= v.pesos
		if not v.recs.is_empty():
			var k := mini(MAXR - 1, gr[-1] + 1 if not gr.is_empty() else 0)
			var td: String = DB.dados.por_id.get(a.id, {}).get("tipo", "presenca")
			pri[k] = 3.0 if td in ["presenca", "fantasma", "invasor", "corpo"] and DB.dados.visuais.get(a.id, {}).get("tipo", "") != "aberta" else 1.0      # porta não é gente
			for x in v.recs:
				gr.append(k)
			recs.append_array(v.recs)
		calor.append_array(v.calor)
		bulbo = v.get("bulbo", bulbo)
		if v.camera != "":
			cam = v.camera
	if e.get("ir", false):
		p = Vector4(0.22, 0.0, 0.0, 1.0)
	elif e.get("fant", false):                                    # a casa escurece e esfria: quem está ali é que acende
		p = Vector4(0.34, 0.05, 0.50, 0.26)
	else:
		p.w = 0.0
		p = p.lerp(Vector4(0.22, 0.0, 0.0, 1.0), float(e.get("ir_sobe", 0.0)))       # o infravermelho acendendo devagar (a derrota)
	var de_dia: bool = e.get("dia", false) or cam == "dia"
	if de_dia:
		p = Placas._v4(placa.cab.sol) * float(e.get("sol", 1.0))
	var tom := Vector4(float(placa.cab.expo), float(placa.cab.pivo), float(placa.cab.get("suave", 0.88)), 0.0 if e.get("queda", false) else float(e.get("ganho", 1.0)))
	var ce := centro
	var zo := zoom
	if cam == "gira":
		var zg := lerpf(1.0, VIRA, smoothstep(0.0, 9.0, float(e.get("t_camera", 0.0))))
		var m := Vector2(0.5, 0.5) / zg
		ce = (centro - Vector2(0.5, 0.5)) / zg + m + (Vector2.ONE - 2.0 * m) * PORTA.get(comodo, Vector2.ZERO)      # nunca sai da imagem: não aparece borda preta
		zo = zoom * zg
	var ats: Array = e.get("atores", []) if Video.tem_imagem() else []
	_atores.mostra(ats, p, de_dia)
	var imgs := []
	for i in mini(MAXR, recs.size()):
		imgs.append(placa.recorte(recs[i].id, noite, recs[i].q) if recs[i].m > 0.0 and (not mini or placa.pronto(recs[i].id, noite, recs[i].q)) else {})      # a telinha nunca trava o jogo para abrir uma imagem
	if _s != null:
		var ord := range(imgs.size())
		ord.sort_custom(func(x, y): return pri[gr[x]] < pri[gr[y]] or (pri[gr[x]] == pri[gr[y]] and x < y))      # gente na frente de coisa
		_s.pinta({"base": placa.base(noite), "ganho": placa.ganho(), "recs": ord.map(func(i): return [imgs[i], recs[i].m]), "pesos": p, "tom": tom, "centro": ce, "zoom": zo,
			"gente": _atores.textura() if not ats.is_empty() else null, "calor": float(e.get("fig_quente", 1.0)), "term": e.get("term", false), "fant": e.get("fant", false)})
		_passo_simples()                                           # a força de cada recorte chega no mesmo quadro que a imagem dele
		_fantasmas(e.get("fantasmas", []), ce, zo)
		return
	for i in MAXR:
		var r: Dictionary = imgs[i] if i < imgs.size() else {}
		_mat.set_shader_parameter("r%d" % i, r.get("tex", _preto))
		if r.is_empty():
			_mat.set_shader_parameter("inf%d" % i, Vector4.ZERO)
			continue
		_mat.set_shader_parameter("ret%d" % i, r.ret)
		_mat.set_shader_parameter("esc%d" % i, r.esc)
		_mat.set_shader_parameter("lim%d" % i, r.lim)
		_mat.set_shader_parameter("inf%d" % i, Vector4(recs[i].m, 1.0 if i > 0 and gr[i] == gr[i - 1] else 0.0, pri[gr[i]], -1.0 if FRIOS.any(func(k): return String(recs[i].id).begins_with(k)) else 0.0))
	_mat.set_shader_parameter("bulbo", bulbo)
	_mat.set_shader_parameter("pesos", p)
	_mat.set_shader_parameter("tom", tom)
	var graus := Vector4.ZERO
	for i in mini(4, calor.size()):
		_mat.set_shader_parameter("quente%d" % i, Vector4(calor[i][0], calor[i][1], calor[i][2], calor[i][3]))
		graus[i] = float(calor[i][4])
	_mat.set_shader_parameter("graus", graus)
	_mat.set_shader_parameter("modos", Vector4(1.0 if e.get("term", false) else 0.0, float(e.get("fig_quente", 1.0)), 1.0 if zoom > 1.3 else 0.0, 0.0))
	_mat.set_shader_parameter("vista", Vector4(ce.x, ce.y, zo, 0.0 if ats.is_empty() else 1.0))
	_mat.set_shader_parameter("fig", _atores.textura() if not ats.is_empty() else _preto)
	_fantasmas(e.get("fantasmas", []), ce, zo)
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	if mini:
		_cc.set_shader_parameter("chiado", _chiado())
		return
	_cc.set_shader_parameter("t", _q)
	_cc.set_shader_parameter("falha", float(e.get("falha", 0.0)))
	_cc.set_shader_parameter("fant", 1.0 if e.get("fant", false) else 0.0)
	var lente := float(e.get("rosto_lente", 0.0))
	if lente > 0.0 and _cc.get_shader_parameter("rosto") == null and ResourceLoader.exists("res://assets/ela/lente.webp"):
		_cc.set_shader_parameter("rosto", load("res://assets/ela/lente.webp"))
	_cc.set_shader_parameter("lente", lente if _cc.get_shader_parameter("rosto") != null else 0.0)
	_cc.set_shader_parameter("bafo", float(e.get("bafo", 0.0)))
	_cc.set_shader_parameter("desfoco", float(e.get("desfoco", 0.0)))
	_cc.set_shader_parameter("grao", 0.028 * grao_x)
	_cc.set_shader_parameter("zoom", zoom)
	_cc.set_shader_parameter("chiado", _chiado())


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
		if g.has("ret"):
			r = Rect2(g.ret[0], g.ret[1], g.ret[2] - g.ret[0], g.ret[3] - g.ret[1])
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
		f.p({"onde": Vector4(r.position.x, r.position.y, r.end.x, r.end.y), "dist": -1.0 if g.get("livre", false) else (float(g.dist) if g.has("dist") else placa.longe(g.p)), "t": _q, "forca": float(g.get("forca", 1.0)) * (1.0 - _chiado() if _s != null else 1.0) * (0.0 if _estado.get("queda", false) else clampf(float(_estado.get("ganho", 1.0)), 0.0, 1.0)),
			"luz": 0.05 if termica else float(g.get("luz", 1.0)), "corpo": 0.8 if termica else float(g.get("corpo", 0.95)), "desfaz": float(g.get("desfaz", 0.30)),
			"ondula": float(g.get("ondula", 1.0)), "halo": 0.0 if termica else float(g.get("halo", 0.18)), "espelho": 1.0 if g.get("espelho", false) else 0.0})
	for k in _fants.keys():
		if not vivos.has(k):
			_fants[k].queue_free()
			_fants.erase(k)


func _solta_fants() -> void:
	for k in _fants:
		_fants[k].queue_free()
	_fants.clear()


static func _lista_pesos(d: Dictionary) -> Array:
	return [d.get("amb", 1.0), d.get("lamp", 1.0), d.get("out", 1.0), d.get("ir", 0.0)]


## Imagem parada do que está na tela (laudo, Arquivo).
func retrato() -> Image:
	return null if _vp == null else _vp.get_texture().get_image()
