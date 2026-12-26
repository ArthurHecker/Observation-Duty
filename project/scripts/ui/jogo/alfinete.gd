class_name Alfinete
extends Control
## Reportar é apontar. Tocou no lugar da imagem que mudou: um anel do tamanho de um móvel se fecha em volta do toque e o chamado sai sozinho.
## Tocar de novo dentro do anel desiste; tocar em outro lugar leva o alfinete para lá. Os chamados já feitos ficam marcados na câmera até o laudo chegar.

signal enviou(c: String, p: Vector2)
const FECHA := 1.0                         # segundos até o anel fechar e o chamado sair
const RESPOSTA := 3.0                      # por quanto tempo o resultado fica marcado na imagem
var sim: NightSim
var mon: MonitorCam
var quer := {}                             # o que está se fechando agora: {p, u: de 0 a 1}
var feitos: Array = []                     # os chamados que já saíram: [{c, p, gente, est: vai | certo | nada, t}]
var passa := Vector2(-1, -1)               # onde o cursor está na imagem (só com mouse)
var _t := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true


## O mesmo lugar? "vezes" = quantos raios de distância ainda valem.
static func junto(a: Vector2, b: Vector2, vezes := 1.0) -> bool:
	return Vector2(a.x - b.x, (a.y - b.y) * Mira.ASP).length() < Mira.RAIO * vezes


func toca(p: Vector2) -> void:
	if not quer.is_empty() and junto(quer.p, p, 0.7):
		cancela()
		Sfx.toca("clique", 0.35, 0.8)
		return
	quer = {"p": p, "u": 0.0}
	Sfx.toca("clique", 0.5)


func cancela() -> void:
	quer = {}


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
			enviou.emit(sim.camera, p)
	feitos = feitos.filter(func(q): return q.est == "vai" or _t - q.t < RESPOSTA)
	if visible:
		queue_redraw()


## Da imagem (0 a 1) para a tela, contando o zoom.
func _na_tela(p: Vector2) -> Vector2:
	return ((p - mon.centro) * mon.zoom + Vector2(0.5, 0.5)) * size


func _draw() -> void:
	if sim == null or size.x < 1.0:
		return
	var r := Mira.RAIO * size.x * mon.zoom
	var k := clampf(size.x / 1500.0, 0.6, 1.4)                     # traço proporcional à tela, para celular e monitor grande
	if passa.x >= 0.0 and quer.is_empty():
		draw_arc(_na_tela(passa), r, 0.0, TAU, 56, Color(1, 1, 1, 0.20), 2.0 * k, true)
	for q in feitos:
		if q.c != sim.camera:
			continue
		var o := _na_tela(q.p)
		if q.est == "vai":
			var gira := _t * 0.5
			for i in 12:
				_arco(o, r, gira + TAU * i / 12.0, gira + TAU * (i + 0.55) / 12.0, Color(1, 1, 1, 0.50), 2.5 * k)
			_pino(o, 0.8 * k, Color(1, 1, 1, 0.62), q.gente)
		else:
			var some := 1.0 - smoothstep(RESPOSTA - 0.8, RESPOSTA, _t - q.t)
			_arco(o, r, 0.0, TAU, Color(1, 1, 1, 0.75 * some), 3.0 * k)
			var v: Array = [[-15, 1], [-4, 12], [17, -12]] if q.est == "certo" else [[-12, -12], [12, 12], [0, 0], [12, -12], [-12, 12]]
			var l := PackedVector2Array(v.map(func(x): return o + Vector2(x[0], x[1]) * 1.5 * k))
			draw_polyline(l, Color(0, 0, 0, 0.7 * some), 13.0 * k, true)
			draw_polyline(l, Color(1, 1, 1, 0.95 * some), 7.0 * k, true)
	if not quer.is_empty():
		var o2 := _na_tela(quer.p)
		_arco(o2, r, 0.0, TAU, Color(1, 1, 1, 0.30), 3.0 * k)
		_arco(o2, r, -PI / 2, -PI / 2 + TAU * float(quer.u), Color(1, 1, 1, 0.96), 6.0 * k)
		_pino(o2, k, Color.WHITE, false)


## Um arco claro com a beira escura: aparece em cima de qualquer coisa.
func _arco(o: Vector2, r: float, de: float, ate: float, cor: Color, larg: float) -> void:
	var n := maxi(4, int(64.0 * absf(ate - de) / TAU))
	draw_arc(o, r, de, ate, n, Color(0, 0, 0, 0.6 * cor.a), larg + 4.0, true)
	draw_arc(o, r, de, ate, n, cor, larg, true)


## O alfinete, com a ponta no lugar marcado. O da polícia tem a cabeça quadrada.
func _pino(o: Vector2, k: float, cor: Color, quadrado: bool) -> void:
	for f in [[4.0, Color(0, 0, 0, 0.6 * cor.a)], [0.0, cor]]:
		var g: float = f[0]
		var c := o + Vector2(0, -40) * k
		draw_colored_polygon(PackedVector2Array([o + Vector2(0, g * 0.7), c + Vector2(-14 * k - g, 8 * k), c + Vector2(14 * k + g, 8 * k)]), f[1])
		if quadrado:
			draw_rect(Rect2(c - Vector2(16, 16) * k - Vector2(g, g), Vector2(32, 32) * k + Vector2(g, g) * 2), f[1])
		else:
			draw_circle(c, 17.0 * k + g, f[1], true, -1.0, true)
	draw_circle(o + Vector2(0, -40) * k, 6.5 * k, Color(0, 0, 0, 0.85 * cor.a), true, -1.0, true)
