class_name Planta
extends Control
## A planta da casa: toca num cômodo para abrir a câmera. Não conta o que está errado: isso, só olhando.

signal escolheu(c: String)
const SALAS := {"guarita": Rect2(30, 24, 170, 116), "frente": Rect2(228, 24, 560, 116), "sala": Rect2(110, 168, 330, 178), "cozinha": Rect2(458, 168, 330, 178), "jardim": Rect2(816, 168, 180, 178),
	"davi": Rect2(110, 364, 240, 186), "corredor": Rect2(368, 364, 116, 186), "vo": Rect2(502, 364, 286, 186), "porao": Rect2(826, 392, 160, 130), "banheiro": Rect2(110, 568, 306, 108), "sotao": Rect2(436, 568, 352, 108)}
const PORTAS := {"guarita": Rect2(200, 70, 28, 28), "sala": Rect2(262, 140, 40, 28), "cozinha": Rect2(440, 234, 18, 50), "jardim": Rect2(788, 226, 28, 50), "corredor": Rect2(382, 346, 48, 18), "davi": Rect2(350, 430, 18, 48), "vo": Rect2(484, 436, 18, 48), "porao": Rect2(788, 436, 38, 38), "banheiro": Rect2(374, 550, 36, 18), "sotao": Rect2(442, 550, 36, 18)}      # por onde se chega a cada um
const ABERTOS := ["frente", "jardim", "porao", "sotao"]          # sem parede de tijolo: borda tracejada
const ESCONDIDOS := ["porao", "sotao"]                           # ninguém falou deles ainda: só aparecem quando a câmera é instalada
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
			if not c in ESCONDIDOS:
				draw_rect(r, Color(0.07, 0.07, 0.075))
				draw_rect(r, Color(1, 1, 1, 0.10), false, 2.0 * k)
			continue
		var acesa: bool = sim.poderes.varre.get("onde", []).has(c)
		draw_rect(r, Color(0.27, 0.27, 0.28) if c == sim.camera else Color(0.17, 0.17, 0.175))
		if acesa:                                                       # a varredura
			draw_rect(r, Color(1, 1, 1, 0.24 + 0.10 * sin(Time.get_ticks_msec() * 0.006)))
		if c in ABERTOS:
			for q in [[r.position, Vector2(r.end.x, r.position.y)], [Vector2(r.end.x, r.position.y), r.end], [r.end, Vector2(r.position.x, r.end.y)], [Vector2(r.position.x, r.end.y), r.position]]:
				draw_dashed_line(q[0], q[1], Color(1, 1, 1, 0.4), 2.5 * k, 10.0 * k)
		else:
			draw_rect(r, Color(0.92, 0.91, 0.89, 0.85), false, 4.0 * k)
		if c == sim.camera:
			draw_rect(r.grow(-7 * k), Color.WHITE, false, 3.0 * k)
		var t := int(25 * k)
		var n := tr("CURTO_" + c) if c in ["davi", "vo", "jardim"] else tr("COMODO_" + c)
		var tw := f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		if tw > r.size.x - 10 * k:
			t = int(t * (r.size.x - 10 * k) / tw)
			tw = f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		var meio := r.get_center()
		meio.y -= 12.0 * k
		draw_string(f, meio + Vector2(-tw / 2, 4 * k), n, HORIZONTAL_ALIGNMENT_LEFT, -1, t, Color(0.95, 0.94, 0.92))
		var cn := "CAM %d" % int(sim.db.comodos[c].cam)
		var t2 := int(19 * k)
		draw_string(f, meio + Vector2(-f.get_string_size(cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2).x / 2, 30 * k), cn, HORIZONTAL_ALIGNMENT_LEFT, -1, t2, Color(0.75, 0.74, 0.72))
		if sim.regra.tapada(sim, c):                                   # regra de hoje: agora, esta não
			var x0 := r.grow(-10 * k)
			draw_rect(r, Color(0, 0, 0, 0.55))
			draw_line(x0.position, x0.end, Color(0.85, 0.84, 0.80, 0.55), 4.0 * k, true)
			draw_line(Vector2(x0.end.x, x0.position.y), Vector2(x0.position.x, x0.end.y), Color(0.85, 0.84, 0.80, 0.55), 4.0 * k, true)
	for c in PORTAS:
		if sim.cameras.has(c) or not c in ESCONDIDOS:
			draw_rect(_r(PORTAS[c]), Color(0.10, 0.10, 0.105))
	if sim.lavadores.estado != "van":
		var on := sim.lavadores.onde if sim.lavadores.estado == "limpando" else sim.lavadores._aqui(sim)
		if SALAS.has(on):
			var r2 := _r(SALAS[on])
			for i in sim.lavadores.quantos:
				var o := Vector2(r2.position.x + (18 + i * 19) * k, r2.end.y - 20 * k)
				draw_colored_polygon(PackedVector2Array([o + Vector2(0, -13) * k, o + Vector2(7, -2) * k, o + Vector2(8, 10) * k, o + Vector2(-8, 10) * k, o + Vector2(-7, -2) * k]), Color(0.9, 0.9, 0.88))
