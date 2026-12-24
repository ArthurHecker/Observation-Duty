extends Control
## Entre as noites: as câmeras de dia, em acelerado, e o laudo da limpeza.

var _dia := 1
var _mon: MonitorCam
var _let: Letreiro
var _fim := false


func recebe(d: Dictionary) -> void:
	_dia = int(d.get("dia", 1))


func _ready() -> void:
	add_child(Tema.fundo(Color.BLACK))
	_mon = MonitorCam.new()
	add_child(_mon)
	_let = Letreiro.new()
	_let.em(_mon)
	add_child(_let)
	var arr := func():
		var w := minf(size.x, size.y * 16 / 9)
		for n in [_mon, _let]:
			n.size = Vector2(w, w * 9 / 16)
			n.position = (size - n.size) / 2
	resized.connect(arr)
	arr.call()
	var p := Tema.botao(tr("B_PULAR"), func(): _papel(), false, 32)
	p.custom_minimum_size = Vector2(230, 96)
	p.name = "pula"
	add_child(p)
	var ap := func(): p.position = Vector2(size.x - 270, 30)
	resized.connect(ap)
	ap.call()
	_acelerado()


## O que se vê em cada quadro da gravação acelerada: a Rezadeira (zefa0 derrama o sal, zefa1 ergue a arruda, zefa2 reza) e os
## Lavadores. [figura, x, y, para onde olha x, y] nas medidas do cômodo; "leva" = o espelho coberto com um Lavador em cada ponta
## [ "leva", x, y, direção em graus ]. Os três primeiros quadros são o cômodo da noite que passou; os outros, o da noite seguinte.
const CENAS := {
	1: {
		"frente": [
			[["zefa1", -0.6, 6.1, -0.6, 2.0], ["lavador0", -0.35, 7.5, -0.6, 2.0], ["lavador1", 0.25, 8.2, -0.6, 2.0]],
			[["zefa1", -0.6, 4.5, -0.6, 2.0], ["lavador0", -0.7, 5.6, -0.6, 2.0], ["lavador1", -0.4, 6.6, -0.6, 2.0], ["lavador3", -0.5, 7.7, -0.6, 2.0]],
			[["zefa1", -0.55, 3.1, -0.6, 0.0], ["lavador0", -1.0, 4.1, -0.6, 0.0], ["lavador1", 0.0, 4.4, -0.6, 0.0], ["lavador3", -0.5, 5.3, -0.6, 0.0]],
			[["leva", -0.6, 3.6, 90]],
			[["leva", -0.6, 5.7, 90], ["zefa2", 0.98, 3.7, 5.2, 2.4]]],
		"sala": [
			[["zefa0", 0.80, 0.95, 0.0, 1.0], ["lavador1", 2.0, 1.5, 0.0, 1.1]],
			[["zefa0", 0.68, 1.24, 0.0, 1.30], ["lavador0", 4.35, 3.38, 4.2, 4.0], ["lavador3", 0.80, 2.77, 0.2, 2.7]],
			[["leva", 2.9, 0.74, 176], ["zefa1", 1.82, 1.58, 2.9, 0.8]],
			[["leva", 1.25, 1.10, 180], ["zefa1", 3.52, 1.35, 1.2, 1.1]],
			[["zefa1", 4.45, 3.0, 5.2, 3.2], ["lavador3", 2.82, 2.46, 2.0, 3.2]]],
		"corredor": [
			[["zefa0", 0.62, 5.0, 0.0, 5.0], ["lavador2", 0.95, 2.3, 0.75, 6.8], ["lavador0", 0.55, 0.9, 0.75, 6.8]],
			[["zefa0", 0.85, 3.35, 1.5, 3.4], ["lavador2", 0.60, 1.9, 0.75, 6.8]],
			[["leva", 0.75, 3.6, 270], ["zefa1", 0.80, 0.7, 0.75, 6.8]],
			[["leva", 0.75, 1.5, 270]],
			[["zefa1", 0.70, 2.05, 0.0, 2.0]]],
		"cozinha": [
			[["zefa0", 0.80, 1.25, 0.0, 1.3], ["lavador1", 3.5, 2.77, 2.3, 1.8]],
			[["zefa0", 0.80, 1.65, 0.0, 1.6], ["lavador3", 1.1, 2.75, 1.4, 1.9], ["lavador1", 3.6, 2.3, 2.3, 1.8]],
			[["lavador0", 1.30, 1.06, 2.3, 1.8], ["lavador1", 3.36, 1.10, 2.3, 1.8], ["zefa2", 2.94, 2.64, 2.3, 1.8]],
			[["zefa1", 0.85, 1.3, 0.0, 1.3], ["lavador3", 3.3, 2.8, 2.6, 3.2]],
			[["lavador3", 1.2, 2.8, 4.4, 0.2]]],
		"vo": [
			[["lavador0", 1.45, 3.65, 2.25, 3.75], ["lavador1", 3.10, 3.45, 2.25, 3.75], ["zefa1", 3.95, 1.55, 2.25, 3.75]],
			[["lavador0", 1.58, 3.95, 2.25, 3.80], ["lavador1", 2.95, 3.85, 2.25, 3.80], ["zefa1", 3.30, 2.30, 2.25, 3.75]],
			[["lavador0", 1.40, 3.50, 2.30, 4.0], ["lavador1", 3.05, 3.40, 2.30, 4.0], ["zefa2", 2.9, 2.35, 2.25, 3.75]],
			[["lavador0", 1.40, 3.30, 2.30, 4.0], ["lavador1", 3.20, 3.20, 2.30, 4.0], ["zefa0", 3.95, 1.25, 4.6, 1.3]],
			[["zefa2", 3.95, 1.35, 2.30, 4.0]]]},
	2: {
		"sala": [
			[["zefa0", 4.40, 3.2, 5.2, 3.2], ["lavador0", 1.2, 1.2, 4.6, 3.0], ["lavador2", 2.1, 1.4, 4.6, 3.0]],
			[["zefa0", 4.40, 2.8, 5.2, 2.8], ["lavador0", 2.0, 1.4, 4.6, 3.0], ["lavador2", 3.52, 1.55, 4.6, 3.0]],
			[["zefa1", 0.80, 2.77, 0.2, 2.7], ["lavador0", 3.52, 1.60, 4.8, 3.2], ["lavador2", 4.45, 2.30, 4.8, 3.2]],
			[["zefa1", 1.0, 1.2, 0.0, 1.1], ["lavador3", 4.35, 3.36, 4.2, 4.0]],
			[["zefa2", 1.86, 1.28, 5.0, 0.2]]],
		"corredor": [
			[["zefa1", 0.75, 2.6, 0.75, 6.8], ["lavador0", 0.70, 1.6, 0.75, 6.8], ["lavador1", 0.80, 0.8, 0.75, 6.8]],
			[["zefa1", 0.72, 3.4, 0.75, 6.8], ["lavador0", 0.78, 2.4, 0.75, 6.8], ["lavador1", 0.70, 1.5, 0.75, 6.8], ["lavador3", 0.80, 0.7, 0.75, 6.8]],
			[["zefa1", 0.75, 4.3, 0.0, 5.0], ["lavador0", 0.72, 3.3, 0.75, 6.8], ["lavador1", 0.80, 2.4, 0.75, 6.8], ["lavador3", 0.70, 1.5, 0.75, 6.8]],
			[["zefa2", 0.85, 5.0, 0.0, 5.0], ["lavador1", 0.75, 3.7, 0.0, 5.0], ["lavador3", 0.80, 2.7, 0.0, 5.0]],
			[["lavador1", 0.75, 3.7, 0.75, 6.8]]],
		"davi": [
			[["zefa1", 0.84, 0.75, 1.2, 2.2], ["lavador2", 2.35, 2.2, 1.2, 2.2]],
			[["zefa2", 2.10, 1.00, 1.0, 2.2], ["lavador2", 2.25, 2.20, 1.2, 2.2], ["lavador0", 0.9, 0.7, 1.0, 2.0]],
			[["zefa0", 0.75, 0.55, 0.0, 0.5], ["lavador2", 2.10, 1.80, 1.0, 2.0]],
			[["zefa1", 2.10, 1.00, 2.7, 3.1]],
			[["lavador2", 1.95, 1.9, 3.4, 0.2]]],
		"vo": [
			[["lavador0", 1.95, 2.45, 2.75, 2.8], ["lavador1", 3.55, 2.45, 2.75, 2.8], ["zefa2", 3.95, 1.35, 2.75, 2.8]],
			[["lavador0", 1.95, 2.45, 2.75, 2.8], ["lavador1", 3.55, 2.45, 2.75, 2.8], ["lavador3", 2.75, 1.85, 2.75, 2.8], ["zefa2", 3.95, 1.35, 2.75, 2.8]],
			[["lavador0", 2.05, 2.30, 2.75, 2.8], ["lavador1", 3.45, 2.30, 2.75, 2.8], ["zefa1", 3.60, 1.35, 2.75, 2.8]],
			[["zefa0", 1.60, 3.15, 2.25, 3.75], ["lavador1", 3.75, 2.10, 2.75, 2.8]],
			[["zefa0", 3.05, 3.05, 2.25, 3.75], ["lavador1", 3.90, 1.45, 0.32, 0.3]]],
		"porao": [
			[["lavador1", 0.95, 0.90, 0.2, 0.2]],
			[["lavador1", 1.35, 1.25, 0.2, 0.2], ["lavador0", 3.1, 2.6, 2.3, 1.9]],
			[["lavador0", 3.1, 2.6, 2.3, 1.9], ["lavador1", 1.5, 2.6, 2.3, 1.9]],
			[["lavador0", 2.70, 2.6, 0.2, 0.2], ["lavador1", 1.5, 2.6, 0.2, 0.2]],
			[["lavador0", 3.10, 3.1, 0.2, 0.2]]]}}


func _acelerado() -> void:
	Sfx.laco("dia", 0.6, 1.0)
	Sfx.laco("fita_acelerada", 0.35, 0.6)
	_let.rec = true
	var hora := 6.4
	var ordem := {1: ["frente", "sala", "corredor", "cozinha", "vo"], 2: ["sala", "corredor", "davi", "vo", "porao"]}
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 40 + _dia
	for c in ordem[_dia]:
		if not Placas.existe(c):
			continue
		for k in 6:
			if _fim:
				return
			var depois := k >= 3
			_mon.noite = _dia + 1 if depois else _dia
			_mon.mostra(c, k == 0)
			_let.titulo = "CAM %d  %s" % [int(DB.dados.comodos[c].cam), tr("CAM_" + c)]
			_let.data = ["22-12-1998", "23-12-1998"][_dia - 1]
			hora += rnd.randf_range(0.2, 0.45)
			_let.hora = "%02d:%02d:%02d" % [int(hora), int(fmod(hora, 1.0) * 60), rnd.randi_range(0, 59)]
			_mon.atualiza({"anoms": [], "dia": true, "sol": rnd.randf_range(0.85, 1.1), "atores": gente(_dia, c, k)})
			await get_tree().create_timer(0.42).timeout
	if not _fim:
		_papel()


## Quem aparece no quadro k (o último de cada cômodo fica vazio: é o cômodo pronto para a noite).
static func gente(dia: int, c: String, k: int) -> Array:
	var out := []
	if k >= CENAS[dia][c].size():
		return out
	for a in CENAS[dia][c][k]:
		if a[0] == "leva":
			var d := Vector2.RIGHT.rotated(deg_to_rad(a[3]))
			out.append(_poe("espelho", a[1], a[2], a[3], out.size()))
			for i in 2:
				var s: float = 0.68 - 1.36 * i
				out.append(_poe(["lavador0", "lavador1"][i], a[1] + d.x * s, a[2] + d.y * s, a[3] + 90.0, out.size()))
		else:
			out.append(_poe(a[0], a[1], a[2], rad_to_deg(atan2(a[3] - a[1], a[2] - a[4])), out.size()))
	if c == "frente":                                                # o caminho do jardim e a calçada ficam acima do zero
		for q in out:
			q.z = 0.12 if q.y > 7.0 else 0.07
	return out


static func _poe(fig: String, x: float, y: float, rz: float, n: int) -> Dictionary:
	return {"fig": fig, "n": n, "x": x, "y": y, "z": 0.0, "rz": rz, "fase": n * 1.7, "passo": 0.35 if fig.begins_with("lavador") else 0.0}


func _papel() -> void:
	if _fim:
		return
	_fim = true
	Sfx.laco("fita_acelerada", 0.0, 0.3)
	get_node("pula").visible = false
	var v := Tema.fundo(Color(0.04, 0.038, 0.035, 0.0))
	add_child(v)
	create_tween().tween_property(v, "color:a", 0.93, 0.6)
	var p: PanelContainer = preload("res://scripts/ui/tela_laudo.gd").papel(1010)
	var c := Tema.coluna(20)
	c.add_child(Tema.rotulo("VÉU · " + tr("D_TIT_%d" % _dia), 50, Tema.TINTA, "velha"))
	c.add_child(Tema.rotulo("O.S. 0413/98 · " + ["22-12-1998", "23-12-1998"][_dia - 1], 27, Color(0.42, 0.37, 0.30), "maq"))
	var t := Tema.texto(tr("D_%d_LAUDO" % _dia), 910, 33, Tema.TINTA, "maq")
	t.add_theme_constant_override("line_spacing", 12)
	c.add_child(t)
	var car := Tema.rotulo(tr("D_CARIMBO"), 46, Tema.VERM, "velha")
	car.add_theme_stylebox_override("normal", Tema.caixa(Color.TRANSPARENT, Color(Tema.VERM, 0.8), 8, 5, 16))
	car.rotation = -0.05
	car.modulate.a = 0.85
	car.size_flags_horizontal = Control.SIZE_SHRINK_END
	c.add_child(car)
	p.add_child(c)
	add_child(p)
	var lado := Tema.coluna(34)
	lado.custom_minimum_size.x = 560
	if _dia == 1:
		var b := PanelContainer.new()
		b.add_theme_stylebox_override("panel", Tema.caixa(Color("f1ead2"), Color("cfc4a0"), 4, 1, 34))
		b.add_child(Tema.texto(tr("ZEFA_BILHETE"), 480, 40, Color("2a2f55"), "mao"))
		b.rotation = 0.03
		lado.add_child(b)
	lado.add_child(Tema.texto(tr("D_ABRE_%d" % _dia), 560, 36, Tema.CLARO, "uib"))
	var s := Tema.botao(tr("B_SEGUIR"), func(): Router.vai("jogo", {"noite": _dia + 1}, 1.0), true, 42)
	s.custom_minimum_size = Vector2(560, 130)
	lado.add_child(s)
	add_child(lado)
	var leg := Legenda.new()
	add_child(leg)
	var arr := func():
		p.position = Vector2((size.x - p.size.x - 640) / 2, (size.y - p.size.y) / 2)
		lado.position = Vector2(p.position.x + p.size.x + 80, (size.y - lado.size.y) / 2)
	p.resized.connect(arr)
	lado.resized.connect(arr)
	resized.connect(arr)
	arr.call()
	Sfx.toca("papel", 0.8)
	if _dia == 2:
		get_tree().create_timer(0.8).timeout.connect(func(): Sfx.fala("ADEMAR_DIA2"))
	tree_exiting.connect(func(): Sfx.laco("dia", 0.0, 1.0))


func volta() -> void:
	Sfx.para_lacos(0.4)
	Router.vai("menu")
