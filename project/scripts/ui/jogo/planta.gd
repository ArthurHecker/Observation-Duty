class_name Planta
extends Control
## A planta da casa: toca num cômodo para abrir a câmera. Não conta o que está errado: isso, só olhando.

signal escolheu(c: String)
const SALAS := {"guarita": Rect2(30, 34, 170, 130), "frente": Rect2(228, 34, 560, 130), "sala": Rect2(110, 196, 330, 210), "cozinha": Rect2(458, 196, 330, 210), "davi": Rect2(110, 424, 240, 236), "corredor": Rect2(368, 424, 116, 236), "vo": Rect2(502, 424, 286, 236), "porao": Rect2(826, 484, 160, 130)}
const PORTAS := [[200, 90, 228, 118], [262, 164, 302, 196], [440, 280, 458, 330], [382, 406, 430, 424], [350, 500, 368, 548], [484, 510, 502, 558], [788, 530, 826, 568]]
var sim: NightSim


func _ready() -> void:
	custom_minimum_size = Vector2(1016, 694)


func _k() -> Vector3:
	var k := minf(size.x / 1016.0, size.y / 694.0)
	return Vector3((size.x - 1016 * k) / 2, (size.y - 694 * k) / 2, k)


func _r(r: Rect2) -> Rect2:
	var k := _k()
	return Rect2(Vector2(k.x, k.y) + r.position * k.z, r.size * k.z)


func _process(_dt: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		for c in SALAS:
			if sim.cameras.has(c) and _r(SALAS[c]).grow(6).has_point(e.position):
				Sfx.toca("clique", 0.5)
				escolheu.emit(c)
				accept_event()
				return


func _p(p: Vector2) -> Vector2:
	var k := _k()
	return Vector2(k.x, k.y) + p * k.z


func _draw() -> void:
	if sim == null:
		return
	var k := _k().z
	var f := Tema.fonte("maqb")
	for c in SALAS:
		var tem: bool = sim.cameras.has(c)
		var r := _r(SALAS[c])
		if not tem:
			if c != "porao":
				draw_rect(r, Color(0.07, 0.07, 0.075))
				draw_rect(r, Color(1, 1, 1, 0.10), false, 2.0 * k)
			continue
		draw_rect(r, Color(0.27, 0.27, 0.28) if c == sim.camera else Color(0.17, 0.17, 0.175))
		if c == "frente" or c == "porao":                              # sem parede: borda tracejada
			for q in [[r.position, Vector2(r.end.x, r.position.y)], [Vector2(r.end.x, r.position.y), r.end], [r.end, Vector2(r.position.x, r.end.y)], [Vector2(r.position.x, r.end.y), r.position]]:
				draw_dashed_line(q[0], q[1], Color(1, 1, 1, 0.4), 2.5 * k, 10.0 * k)
		else:
			draw_rect(r, Color(0.92, 0.91, 0.89, 0.85), false, 4.0 * k)
		if c == sim.camera:
			draw_rect(r.grow(-7 * k), Color.WHITE, false, 3.0 * k)
		var t := int(25 * k)
		var n := tr("CURTO_" + c) if c in ["davi", "vo"] else tr("COMODO_" + c)
		var tw := f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		if tw > r.size.x - 10 * k:
			t = int(t * (r.size.x - 10 * k) / tw)
			tw = f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		var meio := r.get_center()
		if c in ["davi", "corredor", "vo", "porao"]:                   # a legenda das falas passa por cima da parte de baixo
			meio.y = r.position.y + r.size.y * 0.27
		draw_string(f, meio + Vector2(-tw / 2, 4 * k), n, HORIZONTAL_ALIGNMENT_LEFT, -1, t, Color(0.95, 0.94, 0.92))
		var cn := "CAM %d" % int(sim.db.comodos[c].cam)
		var t2 := int(19 * k)
		draw_string(f, meio + Vector2(-f.get_string_size(cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2).x / 2, 30 * k), cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2, Color(0.75, 0.74, 0.72))
	for p in PORTAS:
		if p[0] == 788 and not sim.cameras.has("porao"):
			continue
		var q := _r(Rect2(p[0], p[1], p[2] - p[0], p[3] - p[1]))
		draw_rect(q, Color(0.10, 0.10, 0.105))
	if sim.lavadores.estado != "van":
		var on := sim.lavadores.onde if sim.lavadores.estado == "limpando" else sim.lavadores._aqui(sim)
		if SALAS.has(on):
			var r2 := _r(SALAS[on])
			for i in sim.lavadores.quantos:
				var o := Vector2(r2.position.x + (18 + i * 19) * k, r2.end.y - 20 * k)
				draw_colored_polygon(PackedVector2Array([o + Vector2(0, -13) * k, o + Vector2(7, -2) * k, o + Vector2(8, 10) * k, o + Vector2(-8, 10) * k, o + Vector2(-7, -2) * k]), Color(0.9, 0.9, 0.88))
