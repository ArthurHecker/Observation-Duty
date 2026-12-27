class_name Bilhete
extends Control
## As regras de hoje, a lápis, num papel colado na telinha que nunca acende. Com você debruçado na tela, ele fica ao lado da imagem. Tocar nele abre o Manual.

signal abrir
const LAPIS := Color(0.13, 0.12, 0.14)
const ENTRE := 13.0                          # o vão entre duas regras
var sim: NightSim
var _foi := ""
var _t := 0.0
var _treme := 0.0                            # uma regra acabou de quebrar: o papel balança


static func _tr(k: String) -> String:
	return TranslationServer.translate(k)


static func _hora(h: Variant) -> String:
	return Letreiro.so_hora("%02d:00" % int(h))


## A regra escrita, com a câmera, o cômodo e as horas de hoje. curta: a do bilhete; inteira: a do Manual.
static func frase(r: Dictionary, db: Dados, curta := false) -> String:
	var v: Dictionary = r.v
	var c := String(v.get("c", ""))
	var t := _tr("RN_%s%s" % [r.id, "_C" if curta else ""]).format({"cam": int(db.comodos[c].cam) if c != "" else 0, "comodo": _tr("COMODO_" + c) if c != "" else "",
		"de": _hora(v.get("de", 0)), "ate": _hora(v.get("ate", 0)), "n": int(v.get("n", 0)), "seg": int(v.get("seg", 0)), "porque": _tr("RN_PQ_" + c) if c != "" else ""})
	for q in [",", " ", ":", "."]:                                  # uma hora é singular: o plural antes dela perde o "s"
		t = t.replace("s 1h" + q, " 1h" + q)
	return t


## Como a regra está agora: "quebrada" | "feita" | "vale" (é hora dela) | "" (ainda não, ou já passou)
static func jeito(r: Dictionary, s: NightSim) -> String:
	if int(r.quebras) > 0:
		return "quebrada"
	if r.tipo in ["resolve", "primeiro"] and r.feito:
		return "feita"
	return "vale" if s.regra.vale(s, r) and (r.v.has("de") or r.espera) else ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND


func quebrou() -> void:
	_treme = 1.0


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		accept_event()
		abrir.emit()


func _process(dt: float) -> void:
	if not is_visible_in_tree() or sim == null:
		return
	_t += dt
	_treme = maxf(0.0, _treme - dt * 0.8)
	var agora := "|".join(sim.regra.hoje.map(func(r): return jeito(r, sim) + str(r.espera)))
	if agora != _foi or _treme > 0.0:
		_foi = agora
		queue_redraw()


## A altura do texto sem a sobra de baixo da última linha (a letra a lápis não usa).
static func _alto(f: Font, texto: String, larg: float, t: int) -> float:
	return f.get_multiline_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, larg, t).y - f.get_height(t) * 0.14


func _draw() -> void:
	if sim == null or sim.regra.hoje.is_empty():
		return
	var f := Tema.fonte("lapis")
	draw_set_transform(size / 2, -0.022 + 0.03 * _treme * sin(_t * 26.0), Vector2.ONE)
	var r := Rect2(-size / 2, size)
	var st := Tema.caixa(Color("d9cfae"), Color(0.45, 0.40, 0.30, 0.55), 3, 1)
	st.shadow_color = Color(0, 0, 0, 0.5)
	st.shadow_size = 9
	st.shadow_offset = Vector2(2, 4)
	draw_style_box(st, r)
	draw_rect(Rect2(-size.x * 0.17, r.position.y - 9, size.x * 0.34, 19), Color(0.88, 0.86, 0.78, 0.62))      # a fita que o segura
	var larg := size.x - 20.0
	var alto := size.y - 22.0
	var ls := sim.regra.hoje.map(func(q): return [frase(q, sim.db, true), jeito(q, sim)])
	var t := 46
	while t > 17:                                                   # a maior letra com que todas cabem
		var h := 0.0
		for l in ls:
			h += _alto(f, l[0], larg, t) + ENTRE
		if h <= alto:
			break
		t -= 1
	var y := r.position.y + 14.0
	for l in ls:
		var h := _alto(f, l[0], larg, t)
		if l[1] == "vale":                                           # é hora dela: marca-texto por baixo
			draw_rect(Rect2(r.position.x + 5, y - 1, size.x - 10, h + 3), Color(0.98, 0.86, 0.30, 0.55))
		var cor := Color(LAPIS, 0.50) if l[1] in ["quebrada", "feita"] else LAPIS
		for d in [0.0, 0.6]:                                            # dois traços quase juntos: o lápis fica mais grosso
			draw_multiline_string(f, Vector2(r.position.x + 10 + d, y + f.get_ascent(t) * 0.86), l[0], HORIZONTAL_ALIGNMENT_LEFT, larg, t, -1, cor)
		if l[1] == "quebrada":
			draw_line(Vector2(r.position.x + 8, y + h * 0.60), Vector2(r.end.x - 10, y + h * 0.42), LAPIS, 3.0, true)
		elif l[1] == "feita":
			draw_polyline(PackedVector2Array([Vector2(r.end.x - 34, y + h * 0.5), Vector2(r.end.x - 25, y + h * 0.5 + 9), Vector2(r.end.x - 9, y + h * 0.5 - 12)]), LAPIS, 3.5, true)
		y += h + ENTRE
		if l != ls[-1]:                                                 # um risco curto separa uma regra da outra
			draw_line(Vector2(r.position.x + 12, y - ENTRE * 0.62), Vector2(r.position.x + 12 + size.x * 0.26, y - ENTRE * 0.62 - 1.0), Color(LAPIS, 0.55), 1.6, true)
