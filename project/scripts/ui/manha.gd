class_name Manha
extends Control
## A manhã de 21 de dezembro: a equipe põe as câmeras na casa e você, no monitor, confere se a imagem chega.
## Cada câmera entra torta e fora de foco, com um Lavador na frente da lente. Depois do corte, o cômodo do jeito que deve ficar. Um toque passa adiante.

signal acabou
const PE := 106.0                          # faixa livre embaixo da imagem: as falas saem ali, fora da câmera
const QUAIS := ["frente", "sala", "cozinha", "banheiro", "corredor", "vo"]
const FALAS := {"frente": ["MANHA_1", "MANHA_2"], "sala": ["MANHA_3"], "cozinha": ["MANHA_4"], "banheiro": ["MANHA_9"], "corredor": ["MANHA_5"], "vo": ["MANHA_6", "MANHA_7"]}
const HORAS := {"frente": 8.62, "sala": 8.81, "cozinha": 8.98, "banheiro": 9.08, "corredor": 9.21, "vo": 9.55}
const AJUSTE := 2.9                        # segundos mexendo na lente
const DESCE := 1.3                         # segundos descendo a escada
const ROSTO := 1.68                        # altura da máscara de quem instala
## Quem mais está no cômodo, antes e depois do corte: [figura, x, y, para onde olha x, y], nas medidas do cômodo.
const GENTE := {
	"frente": [[["zefa1", 0.30, 7.36, -0.6, 2.0], ["lavador1", -0.75, 5.1, -0.6, 0.0]], [["escada", -0.05, 3.55, -0.6, 7.0], ["lavador0", -0.95, 4.25, -0.6, 0.0]]],
	"sala": [[["lavador3", 2.1, 1.05, 0.0, 1.1]], [["escada", 4.42, 2.30, 5.0, 0.2]]],
	"cozinha": [[["zefa0", 0.80, 1.25, 0.0, 1.3]], [["lavador1", 3.35, 2.45, 2.3, 1.8]]],
	"banheiro": [[["zefa0", 1.00, 1.12, 0.1, 0.72]], [["lavador1", 2.36, 2.82, 1.3, 1.5]]],
	"corredor": [[["lavador0", 0.60, 2.4, 0.75, 6.8]], [["escada", 0.62, 2.1, 0.75, 6.8], ["lavador3", 0.98, 4.25, 0.0, 5.0]]],
	"vo": [[], []]}

var _mon: MonitorCam
var _let: Letreiro
var _dica: Label
var _teste: Label
var _avisa: Label                          # "toque de novo para passar"
var _passou := false                       # já pulou uma vez: os toques seguintes passam direto
var _quais := []                           # as que já têm imagem
var _qual := ""
var _t := 0.0                              # segundos nesta câmera
var _depois := false                       # já houve o corte
var _corte := 0.0
var _sai := false
var _adiante := false
var _semente := 0.0


func _ready() -> void:
	Tema.cheio(self)
	_quais = QUAIS.filter(func(c): return Placas.existe(c))
	add_child(Tema.fundo(Color.BLACK))
	var janela := Control.new()
	janela.clip_contents = true
	add_child(janela)
	_mon = MonitorCam.new()
	_mon.noite = 1
	janela.add_child(_mon)
	_let = Letreiro.new()
	_let.data = "21-12-1998"
	_let.visible = false
	add_child(_let)
	_teste = Tema.rotulo("", 34, Tema.CLARO, "cam")
	_teste.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.55), Color.TRANSPARENT, 10, 0, 14))
	add_child(_teste)
	_dica = Tema.rotulo(tr("MANHA_LEG"), 40, Tema.CINZA, "cam")
	add_child(_dica)
	_avisa = Tema.rotulo(tr("MANHA_TOQUE"), 34, Tema.CLARO, "cam")
	_avisa.add_theme_stylebox_override("normal", Tema.caixa(Color(0, 0, 0, 0.72), Color.TRANSPARENT, 10, 0, 14))
	_avisa.visible = false
	add_child(_avisa)
	var b := Button.new()
	for e in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	b.focus_mode = Control.FOCUS_NONE
	Tema.cheio(b)
	b.pressed.connect(_tocou)
	add_child(b)
	var arr := func():
		var h := minf(size.y - PE, size.x * 9 / 16)
		janela.size = Vector2(h * 16 / 9, h)
		janela.position = Vector2((size.x - janela.size.x) / 2, (size.y - PE - h) / 2)
		if _mon.visible:
			Legenda.faixa = Rect2(0, janela.position.y + h + 2.0, size.x, 58.0)
			Legenda.faixa2 = Rect2(0, janela.position.y + h + 61.0, size.x, 44.0)
		_mon.size = janela.size
		_mon.pivot_offset = janela.size / 2
		_let.size = janela.size
		_let.position = janela.position
		_teste.position = Vector2((size.x - _teste.size.x) / 2, janela.position.y + 26)
		_dica.position = (size - _dica.size) / 2
		_avisa.position = Vector2((size.x - _avisa.size.x) / 2, size.y - _avisa.size.y - 40)
	resized.connect(arr)
	tree_exiting.connect(Legenda.solta)
	_teste.resized.connect(arr)
	_dica.resized.connect(arr)
	_avisa.resized.connect(arr)
	arr.call()
	_roda()


func para() -> void:
	_sai = true


## O primeiro toque só avisa que dá para passar: é nesta cena que se conta quem você é. Dali em diante, um toque passa.
func _tocou() -> void:
	if _avisa.visible or _passou:
		_passou = true
		_adiante = true
		_avisa.visible = false
		return
	_avisa.visible = true
	var ate := Time.get_ticks_msec() + 3000
	while is_instance_valid(_avisa) and _avisa.visible and Time.get_ticks_msec() < ate:      # sobe para não ficar por baixo da fala
		_avisa.position.y = minf(size.y - _avisa.size.y - 40, Legenda.topo - _avisa.size.y - 16)
		await get_tree().process_frame
	if is_instance_valid(_avisa):
		_avisa.visible = false


## Espera a fala acabar (ou o toque), e pelo menos "minimo" segundos.
func _segue(minimo: float) -> void:
	var t := 0.0
	while not _sai and not _adiante and (t < minimo or Sfx.falando != ""):
		await get_tree().process_frame
		t += get_process_delta_time()


func _roda() -> void:
	Sfx.laco("dia", 0.55, 1.2)
	Sfx.laco("amb_guarita", 0.22, 1.2)
	await _segue(2.2)
	_dica.visible = false
	for i in _quais.size():
		if _sai:
			return
		_adiante = false
		_abre(i)
		await _segue(0.7)
		var f: Array = FALAS[_qual]
		if not _adiante:
			Sfx.fala(f[0])
		await _segue(AJUSTE + DESCE)
		if _sai:
			return
		if not _adiante:
			_corta()
			if f.size() > 1:
				await _segue(3.4 if _qual == "vo" else 0.5)              # no quarto, primeiro a cadeira; depois ele pergunta
				if not _adiante and not _sai:
					Sfx.fala(f[1])
			await _segue(4.4 if _qual == "vo" else 2.4)
		Sfx.para_fala()
	if _sai:
		return
	_mon.visible = false
	_let.visible = false
	_teste.visible = false
	Legenda.solta()
	Sfx.toca("troca_cam", 0.5)
	Sfx.laco("dia", 0.0, 1.6)
	_adiante = false
	await _segue(0.5)
	if not _sai:
		Sfx.fala("MANHA_8")
	await _segue(1.0)
	Sfx.para_fala()
	if not _sai:
		_sai = true
		acabou.emit()


func _abre(i: int) -> void:
	_qual = _quais[i]
	_t = 0.0
	_depois = false
	_semente = i * 1.7
	_mon.mostra(_qual, true)
	_mon._troca = 0.55
	_let.visible = true
	_let.titulo = "CAM %d  %s" % [int(DB.dados.comodos[_qual].cam), tr("CAM_" + _qual)]
	_teste.text = tr("MANHA_TESTE") % [i + 1, _quais.size()]
	Sfx.toca("troca_cam", 0.7)
	Sfx.toca("parafuso", 0.7, 0.94 + 0.03 * i, 0.0, 0.7)


## O corte: alguns minutos depois, a câmera firme e o cômodo pronto para a noite.
func _corta() -> void:
	_depois = true
	_corte = 0.0
	_mon._troca = 0.3
	Sfx.toca("troca_cam", 0.5)
	if _qual == "vo":
		Sfx.toca("mic_range", 0.22, 0.9, 0.0, 0.4)


func _process(dt: float) -> void:
	if _qual == "":
		return
	_t += dt
	_corte += dt if _depois else 0.0
	var h: float = float(HORAS[_qual]) + (_t + (260.0 if _depois else 0.0)) / 3600.0
	_let.hora = "%02d:%02d:%02d" % [int(h), int(fmod(h, 1.0) * 60.0), int(fmod(h * 60.0, 1.0) * 60.0)]
	_teste.modulate.a = 1.0 if fmod(_t, 1.2) < 0.85 else 0.25
	var mexe := 0.0 if _depois else 1.0 - smoothstep(AJUSTE - 0.7, AJUSTE, _t)
	_mon.rotation = deg_to_rad(mexe * (5.5 * _degrau(_t * 0.9 + _semente) + 0.8 * sin(_t * 21.0) * _degrau(_t * 2.3 + 4.0)))
	_mon.scale = Vector2.ONE * (1.0 + 0.16 * mexe)
	_let.em(_mon if mexe <= 0.0 else null)                        # enquanto a câmera entorta na mão deles, o letreiro continua reto
	var e := {"anoms": [], "dia": true, "sol": 1.0 + 0.55 * mexe * maxf(0.0, _degrau(_t * 1.4 + 9.0)), "desfoco": mexe * (0.45 + 0.55 * absf(_degrau(_t * 1.1 + 2.0))), "atores": []}
	for a in GENTE[_qual][1 if _depois else 0]:
		var z := (0.12 if a[2] > 7.0 else 0.07) if _qual == "frente" else 0.0
		e.atores.append({"fig": a[0], "n": e.atores.size(), "x": a[1], "y": a[2], "z": z, "rz": _vira(a[1], a[2], a[3], a[4]), "fase": a[1] * 3.0, "passo": 0.3 if String(a[0]).begins_with("lavador") else 0.0})
	if _qual == "frente":
		e.anoms.append({"id": "frente_van_vazia", "t": 1.0})          # todo mundo está trabalhando
	if not _depois:
		e.atores.append(_instalador())
	elif _qual == "vo" and _corte < 9.0:                              # todo mundo saiu, e a cadeira ainda mexe um pouco, até parar: alguém deve ter esbarrado nela
		e.anoms.append({"id": "vo_cadeira_balanca", "t": _corte + 4.0, "forca": 0.42 * pow(1.0 - _corte / 9.0, 1.4)})
	_mon.atualiza(e)


## De −1 a 1, aos trancos: a mão que acerta a lente vai, para e corrige.
static func _degrau(x: float) -> float:
	var i := floorf(x)
	var a := sin(i * 12.9898) * 43758.5453
	var b := sin((i + 1.0) * 12.9898) * 43758.5453
	return lerpf((a - floorf(a)) * 2.0 - 1.0, (b - floorf(b)) * 2.0 - 1.0, smoothstep(0.55, 0.95, x - i))


static func _vira(x: float, y: float, px: float, py: float) -> float:
	return rad_to_deg(atan2(px - x, y - py))


## Quem está pondo a câmera: a máscara colada na lente, depois os degraus da escada e o cômodo.
func _instalador() -> Dictionary:
	var cam: Dictionary = _mon.placa.cab.cam
	var p := Vector3(cam.pos[0], cam.pos[1], cam.pos[2])
	var f := Vector2(-float(cam.rot[0][2]), -float(cam.rot[1][2])).normalized()      # para onde a câmera olha, no chão
	var q := -float(cam.rot[2][2]) / maxf(0.2, Vector2(cam.rot[0][2], cam.rot[1][2]).length())      # quanto o olhar desce por metro
	var desce := clampf((_t - AJUSTE) / DESCE, 0.0, 1.0)
	var passo := desce - 0.07 * sin(desce * TAU * 3.0)                # um degrau de cada vez
	var longe := 0.60 + 0.05 * sin(_t * 1.9) * (1.0 - desce) + 0.62 * passo
	var lado := Vector2(f.y, -f.x) * (0.05 * sin(_t * 1.3 + _semente) + 0.16 * desce)
	var alto := p.z + longe * q - ROSTO + 0.04 * sin(_t * 2.7) * (1.0 - desce)
	var x := p.x + f.x * longe + lado.x
	var y := p.y + f.y * longe + lado.y
	return {"fig": "lavador5", "n": 90, "x": x, "y": y, "z": maxf(0.0, lerpf(alto, 0.0, passo)), "rz": _vira(x, y, p.x, p.y), "fase": _t, "passo": 0.25, "olha": 1.0, "sombra": false}
