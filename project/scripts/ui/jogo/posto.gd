class_name Posto
extends Control
## O posto do vigia, visto da cadeira: a tela grande no meio, seis telinhas de cada lado, ao vivo, e o painel de botões embaixo. A última é a de reserva: nunca acende.
## "perto" vai de 0 (sentado, vendo tudo) a 1 (debruçado na tela: só a câmera aberta).

const IMG := Vector2(2400, 1800)                 # a imagem do posto: num celular comprido aparece só a faixa do meio
const ARTE := "res://assets/guarita/"
const ORDEM := ["guarita", "frente", "sala", "cozinha", "jardim", "corredor", "banheiro", "davi", "vo", "porao", "sotao"]
const FILA := 6                                  # telinhas em cada coluna
const FAIXA := 88.0                              # debruçado, sobra esta altura acima da imagem: é onde os avisos aparecem
const PE := 98.0                                 # e esta embaixo dela: é onde a legenda aparece
const RESERVA := 11                              # a telinha que nunca acende: é nela que fica colado o bilhete com as regras de hoje
var sim: NightSim
var perto := 0.0
var quer := 0.0
var tela := Rect2(519, 449, 1362, 766)          # a tela grande, em pontos da imagem
var painel := Rect2(479, 1268, 1442, 150)       # a faixa de botões
var minis := {}                                  # cômodo → MonitorCam pequena
var sem_lampada := 0.0
var _lugar := {}                                 # cômodo → Rect2 na imagem
var _reserva := Rect2()
var _vivas: Array = []
var _apagadas := {}                              # cômodo → aviso na telinha de uma câmera que ainda não foi instalada
var _fundo: TextureRect
var _mat: ShaderMaterial
var _marca: Control
var _vez := 0
var _t := 0.0
var _pisca := 1.0
var _dedo_em := ""
var _aberta := ""                                # a câmera que está com a moldura
var _tap := ""                                   # que telinhas estão tapadas (regra de hoje) ou acesas (varredura)


func _ready() -> void:
	Tema.cheio(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var d: Variant = Dados.le("res://data/guarita.json")
	var m: Dictionary = d.get("monitor", {}) if d is Dictionary else {}
	if m.has("tela"):
		tela = _pontos(m.tela)
		painel = _pontos(m.painel)
	for i in ORDEM.size():
		var x := 0.0590 if i < FILA else 0.8300
		var y := 0.2010 + 0.1010 * (i % FILA)
		_lugar[ORDEM[i]] = _pontos(m.minis[i]) if m.get("minis", []).size() > i else _pontos([x, y, x + 0.1110, y + 0.0833])
	_reserva = _pontos(m.minis[RESERVA]) if m.get("minis", []).size() > RESERVA else _pontos([0.83, 0.706, 0.941, 0.7893])
	_fundo = TextureRect.new()
	_fundo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_fundo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fundo.texture = _tex("monitor")
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/guarita.gdshader")
	_mat.set_shader_parameter("escuro", _tex("monitor_escuro"))
	_mat.set_shader_parameter("grao", 0.012)
	_fundo.material = _mat
	add_child(_fundo)
	for c in ORDEM:
		if not sim.cameras.has(c):
			var l := Tema.rotulo(tr("J_SEM_CAM"), 20, Color(0.62, 0.62, 0.60, 0.55), "cam")
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
			add_child(l)
			_apagadas[c] = l
			continue
		if not Placas.existe(c):
			continue
		var q := MonitorCam.new()
		q.mini = true
		q.noite = sim.noite
		q.fps = 12.0
		q.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(q)
		minis[c] = q
		_vivas.append(c)
	_marca = Control.new()
	_marca.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Tema.cheio(_marca)
	_marca.draw.connect(_desenha_marca)
	add_child(_marca)
	perto = 1.0 if Settings.pega("tela_perto") else 0.0
	quer = perto


func _tex(n: String) -> Texture2D:
	return load(ARTE + n + ".webp") if ResourceLoader.exists(ARTE + n + ".webp") else null


static func _pontos(q: Array) -> Rect2:
	return Rect2(q[0] * IMG.x, q[1] * IMG.y, (q[2] - q[0]) * IMG.x, (q[3] - q[1]) * IMG.y)


## Abre as telinhas (as placas já estão na memória).
func liga() -> void:
	for c in minis:
		minis[c].mostra(c, false)


# ── onde fica cada coisa ──
func _sentado() -> Rect2:
	var alto := tela.position.y                                                     # da primeira telinha até a faixa de botões: num celular comprido, é isso que tem de caber
	for c in _lugar:
		alto = minf(alto, _lugar[c].position.y)
	var k := minf(maxf(size.x / IMG.x, size.y / IMG.y), (size.y - 62.0) / (painel.end.y - alto))
	var sobra := size.y - (painel.end.y - alto) * k                                   # embaixo do painel fica ao menos uma linha: a legenda dos sons
	var y := minf(sobra / 2.0, maxf(10.0, sobra - 46.0)) - alto * k
	if IMG.y * k >= size.y:
		y = clampf(y, size.y - IMG.y * k, 0.0)
	return Rect2(Vector2((size.x - IMG.x * k) / 2.0, y), IMG * k)


func _debrucado() -> Rect2:
	var s := Tema.seguro(self)
	var k := minf(size.x - maxf(s.x, s.z) * 2 - 174.0 * 2, (size.y - FAIXA - PE) * 16.0 / 9.0) / tela.size.x
	return Rect2(_meio(k) - tela.get_center() * k, IMG * k)


## O centro da imagem com você debruçado: o da tela, desde que a faixa dos avisos caiba em cima e a da legenda embaixo.
func _meio(k: float) -> Vector2:
	var alto := tela.size.y * k
	return Vector2(size.x / 2, maxf(FAIXA + alto / 2, minf(size.y / 2, size.y - PE - alto / 2)))


## A telinha apagada, na tela do jogo.
func reserva() -> Rect2:
	return ret(_reserva)


## A imagem inteira do posto, na tela do jogo.
func quadro() -> Rect2:
	var a := _sentado()
	var b := _debrucado()
	var f := smoothstep(0.0, 1.0, perto)
	var k := exp(lerpf(log(a.size.x), log(b.size.x), f)) / IMG.x
	var ka := a.size.x / IMG.x
	var u := (k - ka) / (b.size.x / IMG.x - ka) if absf(b.size.x / IMG.x - ka) > 0.0001 else f     # o centro anda junto com o tamanho: a tela não escorrega
	var c := (a.position + tela.get_center() * ka).lerp(_meio(b.size.x / IMG.x), u)
	return Rect2(c - tela.get_center() * k, IMG * k)


func ret(r: Rect2) -> Rect2:
	var q := quadro()
	var k := q.size.x / IMG.x
	return Rect2(q.position + r.position * k, r.size * k)


func andando() -> bool:
	return perto != quer


func chega(p: bool) -> void:
	quer = 1.0 if p else 0.0
	if bool(Settings.pega("tela_perto")) != p:
		Settings.poe("tela_perto", p)


## Que telinha está debaixo do dedo ("" = nenhuma). O alvo vai até a etiqueta, que fica do lado de fora.
func em(p: Vector2) -> String:
	if perto > 0.5:
		return ""
	for c in minis:
		var r: Rect2 = _lugar[c]
		var fora := r.get_center().x < IMG.x / 2
		if ret(r.grow_individual(96.0 if fora else 16.0, 15, 16.0 if fora else 96.0, 15)).has_point(p):
			return c
	return ""


func arruma() -> void:
	var q := quadro()
	_fundo.position = q.position
	_fundo.size = q.size
	_mat.set_shader_parameter("beira", clampf((size.x - q.size.x) / 24.0, 0.0, 1.0))
	for c in minis:
		var r := ret(_lugar[c])
		minis[c].position = r.position
		minis[c].size = r.size
	for c in _apagadas:
		var r2 := ret(_lugar[c])
		_apagadas[c].position = r2.position
		_apagadas[c].size = r2.size
		_apagadas[c].visible = perto < 0.5
	_marca.queue_redraw()


func _desenha_marca() -> void:
	if perto >= 0.98 or sim.guarita.queda:
		return
	var varre: Array = sim.poderes.varre.get("onde", [])
	for c in minis:
		var aberta: bool = c == sim.camera
		if varre.has(c):                                                # a varredura: uma moldura clara, acendendo e apagando devagar
			var q := ret(_lugar[c].grow(14.0))
			_marca.draw_style_box(Tema.caixa(Color(1, 1, 1, 0.16), Color(1, 1, 1, 0.65 + 0.35 * sin(_t * 5.0)), 18, 7), q)
		if sim.regra.tapada(sim, c):                                   # regra de hoje: esta não se olha agora
			var q := ret(_lugar[c])
			_marca.draw_rect(q, Color(0.02, 0.02, 0.024, 0.86))
			_marca.draw_line(q.position + q.size * 0.3, q.position + q.size * 0.7, Color(0.85, 0.84, 0.80, 0.7), 5.0, true)
			_marca.draw_line(q.position + q.size * Vector2(0.7, 0.3), q.position + q.size * Vector2(0.3, 0.7), Color(0.85, 0.84, 0.80, 0.7), 5.0, true)
		if not aberta and c != _dedo_em:
			continue
		var r := ret(_lugar[c].grow(9.0))
		var st := Tema.caixa(Color.TRANSPARENT, Color(0.96, 0.95, 0.92, 0.95 if aberta else 0.40), 16, 4 if aberta else 2)
		_marca.draw_style_box(st, r)


## Duas telinhas por quadro: nenhuma custa nada, e todas ficam vivas.
func passo(dt: float, cena: CenaCam, ativo: bool) -> void:
	_t += dt
	perto = move_toward(perto, quer, dt / 0.30)
	for c in minis:
		minis[c].set_process(ativo)
	for i in 2 if ativo and not _vivas.is_empty() else 0:
		_vez = (_vez + 1) % _vivas.size()
		var c: String = _vivas[_vez]
		minis[c].atualiza(cena.estado(sim, c, true))
	if not visible:
		return
	var tap := ("v" if not sim.poderes.varre.is_empty() else "") + ",".join(minis.keys().filter(func(c): return sim.regra.tapada(sim, c)))
	if tap != _tap or tap.begins_with("v"):
		_tap = tap
		_marca.queue_redraw()
	var no := em(get_global_mouse_position()) if not DisplayServer.is_touchscreen_available() else ""
	var ab: String = "" if sim.guarita.queda else sim.camera
	if no != _dedo_em or ab != _aberta:
		_dedo_em = no
		_aberta = ab
		_marca.queue_redraw()
	var g: float = sim.cerco.valor() / 100.0
	_pisca = move_toward(_pisca, GuaritaUI.lampada(sim, sem_lampada, _t, g), dt * 9.0)
	_mat.set_shader_parameter("lampada", _pisca)
	_mat.set_shader_parameter("cor", GuaritaUI.cor(sim, g))
	_mat.set_shader_parameter("t", _t)
