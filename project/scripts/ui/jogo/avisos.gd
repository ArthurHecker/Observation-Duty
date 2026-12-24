class_name Avisos
extends VBoxContainer
## Tiras curtas no alto da tela: laudo dos Lavadores, recusas da Central, ferramenta nova.

## Com o interfone aberto, nada passa na frente de quem está falando: as tiras esperam a conversa acabar.
var segura := false:
	set(v):
		if v == segura:
			return
		segura = v
		visible = not v
		if not v:
			for q in _fila:
				poe(q[0], q[1], q[2], q[3])
			_fila.clear()
var _fila := []


func _ready() -> void:
	add_theme_constant_override("separation", 10)
	alignment = BoxContainer.ALIGNMENT_BEGIN
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## estilo: "papel" (laudo) | "central" | "novo" | "vermelho"
func poe(tx: String, estilo := "central", dura := 4.5, titulo := "") -> void:
	if segura:
		_fila.append([tx, estilo, dura, titulo])
		return
	while get_child_count() >= 3:
		var v := get_child(0)
		remove_child(v)
		v.queue_free()
	var p := PanelContainer.new()
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var papel := estilo == "papel"
	var cor: Color = {"papel": Tema.PAPEL, "central": Color(0.05, 0.05, 0.055, 0.94), "novo": Color(0.93, 0.93, 0.91), "vermelho": Tema.VERM}[estilo]
	var st := Tema.caixa(cor, Color(1, 1, 1, 0.2) if not papel else Color(0.6, 0.55, 0.45), 10 if papel else 26, 0 if papel else 2)
	st.content_margin_left = 30
	st.content_margin_right = 30
	st.content_margin_top = 12
	st.content_margin_bottom = 12
	p.add_theme_stylebox_override("panel", st)
	var tinta := Tema.TINTA if papel else (Tema.PRETO if estilo == "novo" else Tema.CLARO)
	var ls := []
	if titulo != "":
		ls.append(Tema.rotulo(titulo, 30, tinta, "maqb"))
	var l := Tema.rotulo(tx, 31, tinta, "maq" if papel else "uib")
	if l.get_theme_font("font").get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 31).x > 980:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 980
	ls.append(l)
	p.add_child(Tema.linha(18, ls))
	add_child(p)
	p.modulate.a = 0.0
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.18)
	tw.tween_interval(dura)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)
