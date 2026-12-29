class_name CamSimples
extends Control
## O jeito simples de mostrar uma câmera (shaders/simples.gdshader), para o aparelho em que o normal sai preto: a placa do cômodo num retângulo
## e cada mudança em outro por cima, só onde ela difere da placa, direto na tela. Perde enfeites (a curva da lente, o respingo de luz da lâmpada);
## as aparições que só existem nesses enfeites saem do sorteio (Video.FORA).

const LUZES := preload("res://shaders/simples.gdshader")
const CALOR := preload("res://shaders/simples_termo.gdshader")      # a mesma imagem, na térmica
var mini := false                            # telinha do posto
var _base: ColorRect
var _recs: Array[ColorRect] = []
var _gente: TextureRect
var _perto: ColorRect                        # quem percebeu você e saiu do lugar
var _rosto: TextureRect                      # e quem já encostou na lente


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_base = _novo()
	for i in MonitorCam.MAXR:
		_recs.append(_novo())
	_gente = TextureRect.new()
	_gente.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_gente.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_gente.material = ShaderMaterial.new()
	_gente.material.shader = preload("res://shaders/simples_gente.gdshader")
	_gente.visible = false
	add_child(_gente)
	_perto = _novo("res://shaders/simples_perto.gdshader")
	_rosto = TextureRect.new()
	_rosto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_rosto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rosto.material = ShaderMaterial.new()
	_rosto.material.shader = preload("res://shaders/simples_rosto.gdshader")
	_rosto.visible = false
	add_child(_rosto)
	_rosto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _novo(qual := "res://shaders/simples.gdshader") -> ColorRect:
	var c := ColorRect.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = ShaderMaterial.new()
	c.material.shader = load(qual)
	c.visible = false
	add_child(c)
	return c


## e: {base, ganho (textura), recs: [[recorte, quanto, 1 se quem estava nele saiu do lugar, 2 se percebeu você sem sair]], vai (Chega.pose), rosto (0 a 1), pesos, tom: (exposição, cinza médio, contraste, ganho), centro, zoom, gente (textura ou nulo), calor, term, fant}
func pinta(e: Dictionary) -> void:
	var luz: Vector4 = e.pesos * e.tom.x * e.tom.w
	var tom := Vector4(0.07 + 0.86 * e.tom.y * (1.0 - e.tom.z), 0.86 * e.tom.z, 0.82 if mini else 1.0, 1.0 if e.term else 0.0)
	var cor := Color(0.80, 0.965, 1.0, 0.96) if e.fant else Color(1.0, 1.0, 1.0, 0.55 if mini else 0.96)
	var par := {"chao": e.base.tex, "lim2": e.base.lim, "luz2": e.base.esc * luz, "tom": tom, "cor": cor}
	if e.term:
		par.mapa = e.mapa
		par.graus = Vector4.ZERO
		for i in mini(4, e.manchas.size()):
			var q: Array = e.manchas[i]
			par["quente%d" % i] = Vector4(q[0], q[1], q[2], q[3])
			par.graus[i] = float(q[4])
		par.merge(_frio(0.0, e, e.base))
	_poe(_base, e.base, Vector4(0, 0, 1, 1), 1.0, 0.0, luz, par, e)
	while _recs.size() < e.recs.size():
		_recs.append(_novo())
		move_child(_recs[-1], _recs.size())
	_perto.visible = false
	for i in _recs.size():
		var tem: bool = i < e.recs.size() and not e.recs[i][0].is_empty() and e.recs[i][1] > 0.0
		_recs[i].visible = tem
		if tem:
			var saiu: float = e.recs[i][2] if e.recs[i].size() > 2 else 0.0
			if e.term:
				par.merge(_frio(e.recs[i][3] if e.recs[i].size() > 3 else 0.0, e, e.recs[i][0]), true)
			_poe(_recs[i], e.recs[i][0], e.recs[i][0].ret, float(e.recs[i][1]), 1.0, luz, par, e)
			_recs[i].material.set_shader_parameter("fura", 1.0 if saiu > 0.0 and saiu < 1.5 else 0.0)
			if saiu > 0.0:
				_poe(_perto, e.recs[i][0], Vector4(0, 0, 1, 1), 1.0, 0.0, luz, {"tom": tom, "cor": cor, "termo": par.get("termo", Vector4.ZERO)}, e)
				_perto.material.set_shader_parameter("ret", e.recs[i][0].ret)
				for k in e.vai:
					_perto.material.set_shader_parameter(k, e.vai[k])
	var ro: float = e.get("rosto", 0.0)
	var qual := "res://assets/ela/%s.webp" % e.get("rosto_qual", "lente")
	_rosto.visible = ro > 0.0 and ResourceLoader.exists(qual)
	if _rosto.visible:
		_rosto.texture = load(qual)
		_rosto.material.set_shader_parameter("lente", ro)
		_rosto.material.set_shader_parameter("termo", 1.0 if e.term else 0.0)
	_gente.visible = e.gente != null
	if e.gente != null:
		var r := _na_tela(Vector4(0, 0, 1, 1), e)
		_gente.texture = e.gente
		_gente.position = Vector2(r.x, r.y) * size
		_gente.size = Vector2(r.z - r.x, r.w - r.y) * size
		var x: float = 0.5 if e.pesos.w > 0.5 else 0.0
		for k in [["gmapa", e.ganho], ["tom", tom], ["cor", cor], ["jeito", Vector4(e.tom.x * e.tom.w, e.calor, 0, 0)], ["lado", Vector4(x + 0.003, 0.003, x + 0.497, 0.997)]]:
			_gente.material.set_shader_parameter(k[0], k[1])


## Quanto isto é frio ou quente, do jeito que MonitorCam._calor diz: com 2 a mais, existe a silhueta de quem reage; com 4, a de todos; sem nada, vale o que mudou na imagem.
static func _frio(v: float, e: Dictionary, r: Dictionary) -> Dictionary:
	var a := absf(v)
	var k := 0.36 if a > 1.0 and a < 1.5 else 1.0
	return {"termo": Vector4(e.lampada, e.desce, clampf(v - signf(v) * (4.0 if a > 3.5 else (2.0 if a > 1.5 else 0.0)), -1.0, 1.0), 0.5 if a > 3.5 else (0.0 if a > 1.5 else -1.0)),
		"sente": Vector4(0.35 * k, 1.1 * k, r.esc.x, 0.0)}


func _na_tela(r: Vector4, e: Dictionary) -> Vector4:
	var a: Vector2 = (Vector2(r.x, r.y) - e.centro) * float(e.zoom) + Vector2(0.5, 0.5)
	var b: Vector2 = (Vector2(r.z, r.w) - e.centro) * float(e.zoom) + Vector2(0.5, 0.5)
	return Vector4(a.x, a.y, b.x, b.y)


func _poe(c: ColorRect, d: Dictionary, ret: Vector4, quanto: float, so_muda: float, luz: Vector4, par: Dictionary, e: Dictionary) -> void:
	var r := _na_tela(ret, e)
	c.visible = true
	c.position = Vector2(r.x, r.y) * size
	c.size = Vector2(r.z - r.x, r.w - r.y) * size
	var m: ShaderMaterial = c.material
	if c != _perto:
		m.shader = CALOR if e.term else LUZES
	for k in par:
		m.set_shader_parameter(k, par[k])
	m.set_shader_parameter("img", d.tex)
	m.set_shader_parameter("lim", d.lim)
	m.set_shader_parameter("luz", d.esc * luz)
	m.set_shader_parameter("ret", ret)
	m.set_shader_parameter("onde", r)
	c.set_meta("jeito", Vector2(quanto, so_muda))


## A cada quadro: o tempo do grão, o chiado e se a tela está ligada.
func passo(t: float, chiado: float, liga: bool, redondo: bool) -> void:
	visible = liga
	for c in [_base] + _recs + [_perto]:
		if c.visible:
			var j: Vector2 = c.get_meta("jeito", Vector2(1, 0))
			c.material.set_shader_parameter("t", t)
			c.material.set_shader_parameter("jeito", Vector4(j.x, j.y, chiado, 1.0 if redondo else 0.0))
	_gente.modulate.a = 1.0 - chiado
	_rosto.modulate.a = 1.0 - chiado
