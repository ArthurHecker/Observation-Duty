class_name Planta
extends Control
## A planta da casa, com os móveis no lugar, as portas e para onde cada câmera olha (data/planta.json, tirada das medidas das cenas). Toca num cômodo para abrir a
## câmera. Os números seguem o caminho de quem entra pela rua: frente, sala, cozinha, fundos, corredor e as portas dele; por último, o que fica embaixo e em cima.
## Não conta o que está errado: isso, só olhando.

signal escolheu(c: String)
const FOLHA := Vector2(1016, 694)
const ESCONDIDOS := ["porao", "sotao"]                           # ninguém falou deles ainda: só aparecem quando a câmera é instalada
const TINTA := Color(0.92, 0.91, 0.89)
var sim: NightSim


func _ready() -> void:
	custom_minimum_size = FOLHA


func _k() -> Vector3:
	var k := minf(size.x / FOLHA.x, size.y / FOLHA.y)
	return Vector3((size.x - FOLHA.x * k) / 2, (size.y - FOLHA.y * k) / 2, k)


func _p(x: float, y: float) -> Vector2:
	var k := _k()
	return Vector2(k.x, k.y) + Vector2(x, y) * k.z


func _r(r: Array) -> Rect2:
	return Rect2(_p(r[0], r[1]), Vector2(r[2], r[3]) * _k().z)


func _sala(c: String) -> Rect2:
	return _r(sim.db.planta.salas[c].r)


func _process(_dt: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		for c in sim.db.planta.salas:
			if sim.cameras.has(c) and _sala(c).grow(4).has_point(e.position):
				Sfx.toca("clique", 0.5)
				escolheu.emit(c)
				accept_event()
				return


## O contorno: parede cheia nos cômodos, tracejado no que é aberto ou fica noutro andar.
func _contorno(r: Rect2, aberto: bool, cor: Color, w: float) -> void:
	if not aberto:
		draw_rect(r, cor, false, w)
		return
	for q in [[r.position, Vector2(r.end.x, r.position.y)], [Vector2(r.end.x, r.position.y), r.end], [r.end, Vector2(r.position.x, r.end.y)], [Vector2(r.position.x, r.end.y), r.position]]:
		draw_dashed_line(q[0], q[1], cor, w * 0.7, w * 2.6)


func _peca(q: Array, k: float) -> void:
	var cor := Color(TINTA, 0.30)
	match q[0]:
		"r":
			draw_rect(_r(q.slice(1)), Color(TINTA, 0.07))
			draw_rect(_r(q.slice(1)), cor, false, 1.6 * k)
		"t":                                                            # tapete, caminho: só a mancha
			draw_rect(_r(q.slice(1)), Color(TINTA, 0.045))
		"c":
			draw_arc(_p(q[1], q[2]), q[3] * k, 0, TAU, 22, cor, 1.6 * k, true)
		"a":                                                            # árvore
			for i in 7:
				draw_arc(_p(q[1], q[2]) + Vector2.from_angle(i * TAU / 7.0) * q[3] * 0.55 * k, q[3] * 0.45 * k, i * TAU / 7.0 - 1.5, i * TAU / 7.0 + 1.5, 10, cor, 1.6 * k, true)
		"x":                                                            # o alçapão
			var r := _r(q.slice(1))
			draw_rect(r, cor, false, 1.6 * k)
			draw_line(r.position, r.end, cor, 1.4 * k, true)
			draw_line(Vector2(r.end.x, r.position.y), Vector2(r.position.x, r.end.y), cor, 1.4 * k, true)
		"e":                                                            # escada
			var r := _r(q.slice(1))
			draw_rect(r, cor, false, 1.6 * k)
			var n := 6
			for i in range(1, n):
				var y := lerpf(r.position.y, r.end.y, float(i) / n) if r.size.y > r.size.x else 0.0
				var x := lerpf(r.position.x, r.end.x, float(i) / n)
				draw_line(Vector2(r.position.x, y) if y > 0.0 else Vector2(x, r.position.y), Vector2(r.end.x, y) if y > 0.0 else Vector2(x, r.end.y), cor, 1.4 * k)


func _draw() -> void:
	if sim == null or sim.db.planta.is_empty():
		return
	var P: Dictionary = sim.db.planta
	var k := _k().z
	var f := Tema.fonte("maqb")
	var rua := _r(P.rua.r)                                             # a rua, com a van parada na porta
	draw_rect(rua, Color(0.055, 0.055, 0.06))
	draw_dashed_line(Vector2(rua.position.x + 14 * k, rua.position.y), Vector2(rua.position.x + 14 * k, rua.end.y), Color(TINTA, 0.22), 2.5 * k, 22 * k)
	if sim.lavadores.estado == "van" or sim.lavadores.na_van(sim):
		var v := _r(P.rua.van)
		draw_rect(v, Color(TINTA, 0.10))
		draw_rect(v, Color(TINTA, 0.35), false, 2.0 * k)
		draw_line(Vector2(v.position.x, v.position.y + v.size.y * 0.24), Vector2(v.end.x, v.position.y + v.size.y * 0.24), Color(TINTA, 0.35), 2.0 * k)
	for c in P.solto:                                                  # por onde se desce ao porão e se sobe ao sótão
		var q: Array = P.solto[c]
		for i in range(0, q.size() - 2, 2) if sim.cameras.has(c) else []:
			draw_dashed_line(_p(q[i], q[i + 1]), _p(q[i + 2], q[i + 3]), Color(TINTA, 0.40), 2.0 * k, 7.0 * k)
	for c in P.salas:
		var tem: bool = sim.cameras.has(c)
		if not tem and c in ESCONDIDOS:
			continue
		var d: Dictionary = P.salas[c]
		var r := _r(d.r)
		var aberto: bool = d.get("aberto", c in ESCONDIDOS) or c in ESCONDIDOS
		if not tem:
			draw_rect(r, Color(0.07, 0.07, 0.075))
			_contorno(r, aberto, Color(1, 1, 1, 0.14), 2.0 * k)
			continue
		draw_rect(r, Color(0.27, 0.27, 0.28) if c == sim.camera else Color(0.145, 0.145, 0.15))
		if sim.poderes.varre.get("onde", []).has(c):                      # a varredura
			draw_rect(r, Color(1, 1, 1, 0.24 + 0.10 * sin(Time.get_ticks_msec() * 0.006)))
		for q in d.pecas:
			_peca(q, k)
		var o := _p(d.cam[0], d.cam[1])                                   # de onde a câmera olha, e para onde
		var al := minf(r.size.x, r.size.y) * 0.62
		draw_colored_polygon(PackedVector2Array([o, o + Vector2.from_angle(d.cam[2] - 0.5) * al, o + Vector2.from_angle(d.cam[2]) * al * 1.1, o + Vector2.from_angle(d.cam[2] + 0.5) * al]), Color(TINTA, 0.055 if c != sim.camera else 0.13))
		draw_circle(o, 5.0 * k, Color(TINTA, 0.85))
		_contorno(r, aberto, Color(TINTA, 0.85 if not aberto else 0.42), 3.6 * k)
		if c == sim.camera:
			draw_rect(r.grow(-6 * k), Color.WHITE, false, 2.6 * k)
	for c in P.salas:                                                     # portas e janelas por cima das paredes dos dois lados
		if sim.cameras.has(c) or not c in ESCONDIDOS:
			for q in P.salas[c].portas:
				draw_line(_p(q[0], q[1]), _p(q[2], q[3]), Color(0.10, 0.10, 0.105), 6.5 * k)
			if sim.cameras.has(c):
				for q in P.salas[c].janelas:
					draw_line(_p(q[0], q[1]), _p(q[2], q[3]), Color(0.10, 0.10, 0.105), 6.5 * k)
					draw_line(_p(q[0], q[1]), _p(q[2], q[3]), TINTA, 1.6 * k)
	for c in P.salas:
		if not sim.cameras.has(c):
			continue
		var r := _sala(c)
		var n := tr("CURTO_" + c) if c in ["davi", "vo", "jardim"] else tr("COMODO_" + c)
		var cn := "%d" % int(sim.db.comodos[c].cam)
		var t := int(23 * k)
		var tw := f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		if tw > r.size.x - 12 * k:
			t = int(t * (r.size.x - 12 * k) / tw)
			tw = f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		var t2 := int(36 * k)
		var w2 := f.get_string_size(cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2).x
		var m := r.get_center()
		var baixo := r.size.y < 80 * k                                    # o corredor: número e nome na mesma linha
		var fundo := Rect2(m - Vector2(maxf(tw, w2) / 2 + 9 * k, 34 * k), Vector2(maxf(tw, w2) + 18 * k, 66 * k)) if not baixo else Rect2(m - Vector2((tw + w2) / 2 + 16 * k, 21 * k), Vector2(tw + w2 + 32 * k, 42 * k))
		draw_rect(fundo, Color(0.27, 0.27, 0.28, 0.82) if c == sim.camera else Color(0.145, 0.145, 0.15, 0.82))
		if baixo:
			draw_string(f, m + Vector2(-(tw + w2) / 2 - 5 * k, 12 * k), cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2, Color.WHITE)
			draw_string(f, m + Vector2(-(tw + w2) / 2 + w2 + 7 * k, 8 * k), n, HORIZONTAL_ALIGNMENT_LEFT, -1, t, Color(0.86, 0.85, 0.83))
		else:
			draw_string(f, m + Vector2(-w2 / 2, 0), cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2, Color.WHITE)
			draw_string(f, m + Vector2(-tw / 2, 24 * k), n, HORIZONTAL_ALIGNMENT_LEFT, -1, t, Color(0.86, 0.85, 0.83))
		if sim.regra.tapada(sim, c):                                      # regra de hoje: agora, esta não
			var x0 := r.grow(-10 * k)
			draw_rect(r, Color(0, 0, 0, 0.55))
			draw_line(x0.position, x0.end, Color(0.85, 0.84, 0.80, 0.55), 4.0 * k, true)
			draw_line(Vector2(x0.end.x, x0.position.y), Vector2(x0.position.x, x0.end.y), Color(0.85, 0.84, 0.80, 0.55), 4.0 * k, true)
	if sim.lavadores.estado != "van":
		var on := sim.lavadores.onde if sim.lavadores.estado == "limpando" else sim.lavadores._aqui(sim)
		if P.salas.has(on):
			var r2 := _sala(on)
			for i in sim.lavadores.quem().size():
				var o := Vector2(r2.position.x + (18 + i * 19) * k, r2.end.y - 18 * k)
				draw_colored_polygon(PackedVector2Array([o + Vector2(0, -13) * k, o + Vector2(7, -2) * k, o + Vector2(8, 10) * k, o + Vector2(-8, 10) * k, o + Vector2(-7, -2) * k]), Color(0.9, 0.9, 0.88))
