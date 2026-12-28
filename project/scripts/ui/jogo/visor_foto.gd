class_name VisorFoto
extends Control
## A foto de 1979 na mão: arrastar, dar zoom, virar e, com zoom na renda da janela, registrar a E12.

signal registrou
const ALVO := Vector2(0.125, 0.36)            # o rosto atrás da renda da janela, em fração da imagem
var noite := 1
var pode_registrar := false
var verso := false
var _t: TextureRect
var _z := 1.0
var _c := Vector2(0.5, 0.5)
var _seg: Segure
var _dedos := {}
var _d0 := 0.0
var _z0 := 1.0
var _vira := 0.0
var _virando := false
var _lados: Array[Texture2D] = []            # frente e verso já na memória: virar não espera o disco
var _leg: Label                              # o verso é manuscrito em português: em inglês, a tradução vai por baixo
var _alt := -1.0                             # altura livre: no verso, a foto encolhe para a legenda não tapar a frase a lápis
var _pe := INF
var _sem_fala := 9.0


static func imagem(n: int, v := false) -> Texture2D:
	return load("res://assets/foto/" + ("verso" if v else ["frente", "noite2", "noite3", "final"][n - 1]) + ".webp")


func _ready() -> void:
	clip_contents = false
	_t = TextureRect.new()
	_t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_t)
	_seg = Segure.novo(tr("J_REGISTRAR"), Vector2(620, 104), 3.0, Color(0.42, 0.42, 0.43), "registra")
	_seg.visible = false
	_seg.feito.connect(func(): registrou.emit())
	add_child(_seg)
	_leg = Tema.texto(tr("FOTO_VERSO"), 1100, 30, Tema.CLARO, "maq")
	_leg.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.80), Color.TRANSPARENT, 18, 0, 22))
	_leg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_leg.visible = false
	add_child(_leg)
	mostra(noite)


func mostra(n: int) -> void:
	noite = n
	verso = false
	_z = 1.0
	_c = Vector2(0.5, 0.5)
	_lados = [imagem(n), imagem(n, true)]
	_t.texture = _lados[0]


func vira() -> void:
	if _virando:                                                   # dois toques seguidos: uma virada de cada vez
		return
	_virando = true
	Sfx.toca("papel_vira", 0.8)
	var tw := create_tween()
	tw.tween_property(self, "_vira", 1.0, 0.16)
	tw.tween_callback(func():
		verso = not verso
		_t.texture = _lados[1 if verso else 0]
		_z = 1.0
		_c = Vector2(0.5, 0.5))
	tw.tween_property(self, "_vira", 0.0, 0.18)
	tw.tween_callback(func(): _virando = false)


func amplia() -> void:
	_z = 2.8 if _z < 1.5 else 1.0
	_c = ALVO if _z > 1.5 and not verso else Vector2(0.5, 0.5)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			_dedos[e.index] = e.position
			if _dedos.size() == 2:
				var v := _dedos.values()
				_d0 = v[0].distance_to(v[1])
				_z0 = _z
		else:
			_dedos.erase(e.index)
	elif e is InputEventScreenDrag:
		_dedos[e.index] = e.position
		if _dedos.size() >= 2:
			var v := _dedos.values()
			_z = clampf(_z0 * v[0].distance_to(v[1]) / maxf(_d0, 20.0), 1.0, 5.0)
		else:
			_move(e.relative)
	elif e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION:
		_move(e.relative)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_z = minf(5.0, _z * 1.15)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_z = maxf(1.0, _z / 1.15)
		elif e.button_index == MOUSE_BUTTON_LEFT and e.double_click:
			_z = 1.0 if _z > 1.5 else 2.8


func _move(d: Vector2) -> void:
	var r := _area()
	_c = (_c - d / (r.size * _z)).clamp(Vector2(0.05, 0.05), Vector2(0.95, 0.95))


func _area() -> Rect2:
	var tx := _t.texture.get_size()
	var cabe := Vector2(size.x, _alt if _alt > 0.0 else size.y)
	var k := minf(cabe.x / tx.x, cabe.y / tx.y)
	return Rect2((cabe - tx * k) / 2, tx * k)


## Onde a foto pode terminar: acima da legenda da fala e, em inglês, acima da tradução. Entre uma fala e a seguinte ela não fica crescendo e encolhendo.
func _espaco(dt: float) -> void:
	var fala := Legenda.topo < INF
	_sem_fala = 0.0 if fala else _sem_fala + dt
	if fala:
		_pe = Legenda.topo - 16.0 - global_position.y
	elif _sem_fala > 1.6:
		_pe = INF
	var pe := minf(_pe, size.y)
	_leg.position = Vector2((size.x - _leg.size.x) / 2, pe - _leg.size.y - 6)
	if _leg.visible:
		pe -= _leg.size.y + 20
	_alt = pe if _alt < 0.0 else lerpf(_alt, maxf(pe, 240.0), 1.0 - exp(-7.0 * dt))


func _process(dt: float) -> void:
	if _t.texture == null or size.x < 10:
		return
	_leg.visible = verso and _vira < 0.05 and not TranslationServer.get_locale().begins_with("pt")
	_espaco(dt)
	var r := _area()
	var s := r.size * _z
	_t.size = Vector2(s.x * absf(cos(_vira * PI / 2)), s.y)
	var o := size / 2 - _c * s if _z > 1.01 else r.position
	_t.position = o + Vector2((s.x - _t.size.x) / 2, 0)
	var perto := pode_registrar and not verso and _z >= 2.5 and (ALVO - _c).abs().x < 0.16 and (ALVO - _c).abs().y < 0.2
	_seg.visible = perto
	_seg.position = Vector2((size.x - _seg.size.x) / 2, size.y - 150)
