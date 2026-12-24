class_name CamSimples
extends Control
## O jeito simples de mostrar uma câmera (shaders/simples.gdshader), para o aparelho em que o normal sai preto: a placa do cômodo num retângulo
## e cada mudança em outro por cima, só onde ela difere da placa, direto na tela. Perde enfeites (a curva da lente, o respingo de luz da lâmpada);
## as aparições que só existem nesses enfeites saem do sorteio (Video.FORA).

var mini := false                            # telinha do posto
var _base: ColorRect
var _recs: Array[ColorRect] = []
var _gente: TextureRect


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


func _novo() -> ColorRect:
	var c := ColorRect.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.material = ShaderMaterial.new()
	c.material.shader = preload("res://shaders/simples.gdshader")
	c.visible = false
	add_child(c)
	return c


## e: {base, ganho (textura), recs: [[recorte, quanto]], pesos, tom: (exposição, cinza médio, contraste, ganho), centro, zoom, gente (textura ou nulo), calor, term, fant}
func pinta(e: Dictionary) -> void:
	var luz: Vector4 = e.pesos * e.tom.x * e.tom.w
	var tom := Vector4(0.07 + 0.86 * e.tom.y * (1.0 - e.tom.z), 0.86 * e.tom.z, 0.82 if mini else 1.0, 1.0 if e.term else 0.0)
	var cor := Color(0.80, 0.965, 1.0, 0.96) if e.fant else Color(1.0, 1.0, 1.0, 0.55 if mini else 0.96)
	var par := {"chao": e.base.tex, "lim2": e.base.lim, "luz2": e.base.esc * luz, "tom": tom, "cor": cor}
	_poe(_base, e.base, Vector4(0, 0, 1, 1), 1.0, 0.0, luz, par, e)
	for i in _recs.size():
		var tem: bool = i < e.recs.size() and not e.recs[i][0].is_empty() and e.recs[i][1] > 0.0
		_recs[i].visible = tem
		if tem:
			_poe(_recs[i], e.recs[i][0], e.recs[i][0].ret, float(e.recs[i][1]), 1.0, luz, par, e)
	_gente.visible = e.gente != null
	if e.gente != null:
		var r := _na_tela(Vector4(0, 0, 1, 1), e)
		_gente.texture = e.gente
		_gente.position = Vector2(r.x, r.y) * size
		_gente.size = Vector2(r.z - r.x, r.w - r.y) * size
		var x: float = 0.5 if e.pesos.w > 0.5 else 0.0
		for k in [["gmapa", e.ganho], ["tom", tom], ["cor", cor], ["jeito", Vector4(e.tom.x * e.tom.w, e.calor, 0, 0)], ["lado", Vector4(x + 0.003, 0.003, x + 0.497, 0.997)]]:
			_gente.material.set_shader_parameter(k[0], k[1])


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
	for c in [_base] + _recs:
		if c.visible:
			var j: Vector2 = c.get_meta("jeito", Vector2(1, 0))
			c.material.set_shader_parameter("t", t)
			c.material.set_shader_parameter("jeito", Vector4(j.x, j.y, chiado, 1.0 if redondo else 0.0))
	_gente.modulate.a = 1.0 - chiado
