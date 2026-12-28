class_name Alfinete
extends Control
## Reportar é apontar. O botão Reportar arma o alfinete; o toque seguinte na imagem o finca em cima do que mudou, a cabeça dele se enche em um segundo
## e o chamado sai sozinho. Tocar no alfinete (ou no botão, de novo) desiste; tocar em outro lugar leva o alfinete para lá.
## Não há anel nenhum: a área que o chamado cobre nunca aparece. Os chamados já feitos ficam com um alfinete pequeno até o laudo chegar.

signal enviou(c: String, p: Vector2)
const FECHA := 1.0                         # segundos até a cabeça encher e o chamado sair
const RESPOSTA := 3.0                      # por quanto tempo o resultado fica marcado na imagem
var sim: NightSim
var mon: MonitorCam
var armado := false                        # o botão Reportar está ligado: o próximo toque na imagem é um chamado
var quer := {}                             # o que está se enchendo agora: {p, u: de 0 a 1}
var feitos: Array = []                     # os chamados que já saíram: [{c, p, gente, est: vai | certo | nada, t}]
var passa := Vector2(-1, -1)               # onde o cursor está na imagem (só com mouse)
var _t := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true


## O mesmo lugar? "vezes" = quantos raios de distância ainda valem.
static func junto(a: Vector2, b: Vector2, vezes := 1.0) -> bool:
	return Vector2(a.x - b.x, (a.y - b.y) * Mira.ASP).length() < Mira.RAIO * vezes


func arma(on: bool) -> void:
	armado = on
	quer = {}


## O dedo (ou o cursor) bateu no próprio alfinete, e não na imagem em volta dele?
func _em_cima(p: Vector2) -> bool:
	if quer.is_empty():
		return false
	var k := _escala()
	var o := _na_tela(quer.p)
	var d := _na_tela(p)
	return Rect2(o + Vector2(-34, -78) * k, Vector2(68, 96) * k).has_point(d)


func toca(p: Vector2) -> void:
	if not armado:
		return
	if _em_cima(p):
		cancela()
		Sfx.toca("clique", 0.35, 0.8)
		return
	quer = {"p": p, "u": 0.0}
	Sfx.toca("clique", 0.5)


func cancela() -> void:
	quer = {}
	armado = false


func saiu(c: String, p: Vector2, gente := false) -> void:
	feitos.append({"c": c, "p": p, "gente": gente, "est": "vai", "t": _t})


## A equipe (ou a polícia) terminou. pontos: [[lugar, achou alguma coisa ali?], …]
func voltou(c: String, pontos: Array) -> void:
	for x in pontos:
		for q in feitos:
			if q.c == c and not q.gente and q.est == "vai" and q.p == x[0]:
				q.est = "certo" if x[1] else "nada"
				q.t = _t


func policia(certo: bool) -> void:
	for q in feitos:
		if q.gente and q.est == "vai":
			q.est = "certo" if certo else "nada"
			q.t = _t


func _process(dt: float) -> void:
	_t += dt
	if not quer.is_empty():
		quer.u += dt / FECHA
		if quer.u >= 1.0:
			var p: Vector2 = quer.p
			quer = {}
			armado = false
			enviou.emit(sim.camera, p)
	feitos = feitos.filter(func(q): return q.est == "vai" or _t - q.t < RESPOSTA)
	if visible:
		queue_redraw()


## Da imagem (0 a 1) para a tela, contando o zoom.
func _na_tela(p: Vector2) -> Vector2:
	return ((p - mon.centro) * mon.zoom + Vector2(0.5, 0.5)) * size


func _escala() -> float:
	return clampf(size.x / 1500.0, 0.6, 1.4)                       # traço proporcional à tela, para celular e monitor grande


func _draw() -> void:
	if sim == null or size.x < 1.0:
		return
	var k := _escala()
	if armado and quer.is_empty() and passa.x >= 0.0:              # só com mouse: uma cruz pequena no lugar do cursor
		var o0 := _na_tela(passa)
		for f in [[5.0, Color(0, 0, 0, 0.6)], [2.4, Color(1, 1, 1, 0.92)]]:
			for v: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				draw_line(o0 + v * 7.0 * k, o0 + v * 20.0 * k, f[1], f[0] * k, true)
	for q in feitos:
		if q.c != sim.camera:
			continue
		var o := _na_tela(q.p)
		if q.est == "vai":
			_pino(o, 0.62 * k, Color(1, 1, 1, 0.55), q.gente)
		else:
			var some := 1.0 - smoothstep(RESPOSTA - 0.8, RESPOSTA, _t - q.t)
			var v: Array = [[-15, 1], [-4, 12], [17, -12]] if q.est == "certo" else [[-12, -12], [12, 12], [0, 0], [12, -12], [-12, 12]]
			var l := PackedVector2Array(v.map(func(x): return o + Vector2(x[0], x[1]) * 1.5 * k))
			draw_polyline(l, Color(0, 0, 0, 0.7 * some), 13.0 * k, true)
			draw_polyline(l, Color(1, 1, 1, 0.95 * some), 7.0 * k, true)
	if not quer.is_empty():
		_pino(_na_tela(quer.p), 1.15 * k, Color.WHITE, false, float(quer.u))


## O alfinete, com a ponta no lugar marcado. O da polícia tem a cabeça quadrada. cheio: quanto da cabeça já se encheu.
func _pino(o: Vector2, k: float, cor: Color, quadrado: bool, cheio := -1.0) -> void:
	for f in [[4.0, Color(0, 0, 0, 0.6 * cor.a)], [0.0, cor]]:
		var g: float = f[0]
		var c := o + Vector2(0, -40) * k
		draw_colored_polygon(PackedVector2Array([o + Vector2(0, g * 0.7), c + Vector2(-14 * k - g, 8 * k), c + Vector2(14 * k + g, 8 * k)]), f[1])
		if quadrado:
			draw_rect(Rect2(c - Vector2(16, 16) * k - Vector2(g, g), Vector2(32, 32) * k + Vector2(g, g) * 2), f[1])
		else:
			draw_circle(c, 17.0 * k + g, f[1], true, -1.0, true)
	var m := o + Vector2(0, -40) * k
	if cheio < 0.0:
		draw_circle(m, 6.5 * k, Color(0, 0, 0, 0.85 * cor.a), true, -1.0, true)
	else:                                                            # vazia no toque, cheia na hora em que o chamado sai
		draw_circle(m, 13.0 * k * (1.0 - smoothstep(0.0, 1.0, cheio)), Color(0, 0, 0, 0.9), true, -1.0, true)
