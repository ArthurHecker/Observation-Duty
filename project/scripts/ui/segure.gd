class_name Segure
extends Control
## Botão de segurar: enche até confirmar. Solta antes, volta.

signal feito
signal andou(f: float)
var tempo := 0.7
var cor := Tema.VERM
var f := 0.0
var preso := false
var ativo := true:
	set(v):
		ativo = v
		_l.modulate.a = 1.0 if v else 0.45
		if not v:
			preso = false
		queue_redraw()
var _l: Label
var _som := ""


static func novo(tx: String, tam: Vector2, seg := 0.7, c := Tema.VERM, som := "segura") -> Segure:
	var s := Segure.new()
	s.custom_minimum_size = tam
	s.size = tam
	s.tempo = seg
	s.cor = c
	s._som = som
	s._l = Tema.rotulo(tx, 34, Tema.CLARO, "uib")
	s._l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s._l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Tema.cheio(s._l)
	s.add_child(s._l)
	return s


func texto(t: String) -> void:
	_l.text = t


func _has_point(p: Vector2) -> bool:
	return Toque.area(size).has_point(p)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		preso = e.pressed and ativo
		if preso and _som != "":
			Sfx.toca(_som, 0.5)
		accept_event()


func _notification(o: int) -> void:
	if o == NOTIFICATION_VISIBILITY_CHANGED and not is_visible_in_tree():
		preso = false
		f = 0.0
	elif o == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		preso = false


func _process(dt: float) -> void:
	var a := f
	f = clampf(f + dt / tempo, 0.0, 1.0) if preso else maxf(0.0, f - dt * 3.0)
	if f != a:
		queue_redraw()
		andou.emit(f)
	if f >= 1.0 and preso:
		preso = false
		f = 0.0
		Settings.vibra(35)
		feito.emit()


func _draw() -> void:
	var r := int(minf(size.y / 2, 40))
	draw_style_box(Tema.caixa(Color(0.10, 0.10, 0.11, 0.96), Tema.LINHA, r), Rect2(Vector2.ZERO, size))
	if f > 0.01:
		var w := maxf(size.x * f, r * 2.0)
		draw_style_box(Tema.caixa(cor, cor, r, 0), Rect2(Vector2.ZERO, Vector2(w, size.y)))
