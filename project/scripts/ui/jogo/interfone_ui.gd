class_name InterfoneUI
extends Control
## Quem está na porta da guarita: rosto, perguntas, abrir ou não. A noite continua enquanto você decide.

signal fechou
signal espiar                                                      # olhar a CAM 0 sem responder
var sim: NightSim
var _rosto: TextureRect
var _mat: ShaderMaterial
var _fala: Label
var _perg: VBoxContainer
var _hora: Label
var _bt := {}
var _t := 0.0
var _vis := ""
var _cara: Texture2D
var _perto := 0.0
var _chega := false
var _cracha := 0.0                                                 # segundos até o crachá sair da frente do rosto


func _ready() -> void:
	Tema.cheio(self)
	var f := ColorRect.new()
	f.color = Color(0.02, 0.02, 0.022, 0.96)
	Tema.cheio(f)
	add_child(f)
	_rosto = TextureRect.new()
	_rosto.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_rosto.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_rosto.custom_minimum_size = Vector2(680, 680)
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/interfone.gdshader")
	_rosto.material = _mat
	_fala = Tema.texto("", 860, 42, Tema.CLARO, "maq")
	_fala.custom_minimum_size.y = 190
	_fala.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_perg = Tema.coluna(16)
	var ab := Tema.botao(tr("V_ABRIR"), func(): _decide("abrir"), true)
	var na := Tema.botao(tr("V_NAO"), func(): _decide("nao"))
	for b in [ab, na]:
		b.custom_minimum_size = Vector2(420, 126)
	var d := Tema.coluna(26, [_fala, _perg, Tema.linha(20, [ab, na])])
	var ver := Tema.botao(tr("V_VER"), func(): espiar.emit())
	ver.name = "ver"
	var l := Tema.linha(70, [Tema.coluna(20, [_rosto, ver]), d])
	var meio := CenterContainer.new()
	Tema.cheio(meio)
	meio.offset_bottom = -110                                      # embaixo fica a legenda: o rádio fala com o interfone aberto
	meio.mouse_filter = Control.MOUSE_FILTER_IGNORE
	meio.add_child(l)
	add_child(meio)
	var x := BotaoIc.novo("x", "", Vector2(120, 110), fecha)           # fecha sem responder: quem está lá fora continua esperando
	add_child(x)
	Tema.canto(x, Vector2(120, 110))
	_hora = Tema.rotulo("", 30, Tema.CLARO, "cam")
	_rosto.add_child(_hora)
	_hora.position = Vector2(26, 20)
	visible = false


func abre(s: NightSim) -> void:
	sim = s
	if s.guarita.visita.is_empty():
		return
	_vis = s.guarita.visita.id
	s.guarita.abre_interfone(s)
	var v: Dictionary = s.db.visitantes[_vis]
	var arq := "res://assets/gente/%s.webp" % v.rosto
	_cara = load(arq) if ResourceLoader.exists(arq) else null
	_mostra("")
	_fala.text = tr("V_" + _vis)
	for c in _perg.get_children():
		c.queue_free()
	_bt.clear()
	for k in v.perguntas:
		var ch := "V_P_%s_%s" % [_vis, k]                              # com o menino e com o homem do crachá, é "você"
		var b := Tema.botao(tr(ch) if tr(ch) != ch else tr("V_P_" + k), _pergunta.bind(k))
		b.custom_minimum_size = Vector2(860, 100)
		_perg.add_child(b)
		_bt[k] = b
	_conta()
	visible = true


## Voltou da CAM 0: o que já perguntou continua perguntado. Sem pergunta sobrando, nenhuma se aperta mais.
func _conta() -> void:
	var v: Dictionary = sim.guarita.visita
	var sobra: int = sim.guarita.perguntas(sim) - v.feitas.size()
	for q in _bt:
		_bt[q].disabled = v.feitas.has(q) or sobra <= 0


func _pergunta(k: String) -> void:
	if sim.guarita.pergunta(sim, k):
		_conta()
		_fala.text = tr("V_%s_%s" % [_vis, k])
		Sfx.toca("interfone_clique", 0.6)
		_mostra(k)


## O crachá enche a lente por alguns segundos. Quando ele sai da frente, o rosto está mais perto.
func _mostra(k: String) -> void:
	var arq := "res://assets/gente/%s_na_lente.webp" % String(sim.db.visitantes[_vis].rosto)
	var tem := k == "CRACHA" and ResourceLoader.exists(arq)
	_rosto.texture = load(arq) if tem else _cara
	_cracha = 5.0 if tem else 0.0
	_perto = 0.0 if tem or k == "" else _perto
	_chega = false


func _decide(q: String) -> void:
	sim.guarita.decide(sim, q)


func fecha() -> void:
	if visible:
		visible = false
		fechou.emit()


func _process(dt: float) -> void:
	if not visible:
		return
	_t += dt
	_mat.set_shader_parameter("t", _t)
	if _cracha > 0.0:
		_cracha -= dt
		if _cracha <= 0.0:
			_rosto.texture = _cara
			_chega = true
	if _chega:
		_perto = move_toward(_perto, 1.0, dt / 4.0)
	_mat.set_shader_parameter("perto", smoothstep(0.0, 1.0, _perto))
	_hora.text = tr("V_TOCANDO").to_upper() + "  " + Letreiro.so_hora(sim.relogio())
