class_name Letreiro
extends Control
## O letreiro da câmera: número e cômodo, hora, data e REC. Faz parte da imagem: sai numa folha pequena que o monitor (em) mistura à fita antes da curva
## da lente, do grão e das linhas, e por isso nunca passa da borda do tubo. No jeito simples de mostrar câmera (ou sem monitor) desenha por cima, no mesmo lugar.

const FOLHA := Vector2i(960, 540)
const MARGEM := Vector2(0.078, 0.092)      # a área segura de um televisor: mais para fora, o canto redondo do tubo come a letra
const LETRA := 0.045                       # a altura da letra, em partes da altura da imagem
const COR := Color(0.95, 0.95, 0.94)
const HORA_X := {"CAM 1": 0.086}           # quanto a hora recua para a esquerda: na Frente ela caía em cima do poste aceso e não se lia

var titulo := ""
var data := ""
var hora := ""                             # pode vir "HH:MM:SS": na tela só entra a hora cheia
var rec := true
var play := false                          # a câmera está passando uma gravação: PLAY no lugar de REC
var extra := ""                            # IR, TÉRMICA
var graus := ""                            # na térmica: a temperatura no meio da imagem, com a mira
var regua := Termico.REGUA                 # e os graus de baixo e de cima da régua de cor: cada cômodo tem a sua
var pe := 0.0                              # quanto a linha de baixo sobe, em partes da altura, para não ficar atrás da legenda
var mon: MonitorCam                        # a câmera em que ele está escrito
var _vp: SubViewport
var _folha: Control
var _t := 0.0
var _ant := ""


## Escreve dentro da imagem desta câmera (nulo: por cima da tela).
func em(m: MonitorCam) -> void:
	if m == mon:
		return
	if is_instance_valid(mon):
		mon.letras(null)
	mon = m
	_ant = ""
	queue_redraw()


func _process(dt: float) -> void:
	_t += dt
	var dentro := is_instance_valid(mon) and mon.aceita_letras()
	var liga := dentro and is_visible_in_tree()
	if is_instance_valid(mon):
		mon.letras(_papel() if liga else null)
	var k := "%s|%s|%s|%s|%s|%s|%d|%.3f|%s|%s" % [titulo, data, so_hora(hora), extra + graus, rec, play, int(_t * 1.4) % 2, pe, dentro, size]
	if k == _ant or not is_visible_in_tree():
		return
	_ant = k
	queue_redraw()
	if liga:
		_folha.queue_redraw()
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


func _exit_tree() -> void:
	if is_instance_valid(mon):
		mon.letras(null)


## A folha das letras: transparente, do formato da câmera.
func _papel() -> Texture2D:
	if _vp == null:
		_vp = SubViewport.new()
		_vp.size = FOLHA
		_vp.disable_3d = true
		_vp.transparent_bg = true
		_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(_vp)
		_folha = Control.new()
		_folha.size = FOLHA
		_folha.draw.connect(func(): _pinta(_folha, Vector2(FOLHA)))
		_vp.add_child(_folha)
	return _vp.get_texture()


func _draw() -> void:
	if not (is_instance_valid(mon) and mon.aceita_letras()):
		_pinta(self, size)


## Só a hora cheia: "3h" ou "3 AM". Os minutos só aparecem num caso: quando o relógio trava às 03:33.
static func so_hora(t: String) -> String:
	if t == "03:33" or not t.contains(":"):
		return t
	var h := int(t.get_slice(":", 0)) % 24
	if TranslationServer.get_locale().begins_with("pt"):
		return "%dh" % h
	return "%d %s" % [12 if h % 12 == 0 else h % 12, "AM" if h < 12 else "PM"]


## O que a câmera com a data ou a hora trocada escreve. n: o número da ocorrência, para ser sempre a mesma enquanto dura.
const DATAS := ["17-12-1998", "11-11-1998", "24-12-1979", "13-08-1951", "02-11-1927"]
static func errado(id: String, n: int, d: String, h: String) -> Array:
	if id == "int_data":
		return [DATAS.filter(func(x): return x != d)[n % 4], h]
	return [d, "%02d:00:00" % ((int(h.get_slice(":", 0)) + 3 + (n * 5) % 16) % 24)]


static func _larg(tx: String, t: int) -> float:
	return Tema.fonte("cam").get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x


## A legenda entrou na frente da data ou do REC? Então a linha sobe para logo acima dela.
func desvia(leg_topo: float, leg_larg: float) -> void:
	var baixo := position.y + size.y * (1.0 - MARGEM.y)
	var livre := size.x * (1.0 - 2.0 * MARGEM.x) - 2.0 * (_larg("22-12-1998", int(size.y * LETRA)) + 12.0)
	pe = clampf((baixo - leg_topo + 14.0) / size.y, 0.0, 0.5) if leg_topo < baixo + 6.0 and leg_larg > livre else 0.0


func _pinta(c: CanvasItem, q: Vector2) -> void:
	var t := int(q.y * LETRA)
	var m := q * MARGEM
	var y := q.y - m.y - pe * q.y
	_txt(c, Vector2(m.x, m.y + t * 0.75), titulo, t)
	if extra != "":
		_txt(c, Vector2(m.x, m.y + t * 2.1), extra, int(t * 0.80))
	if graus != "":                                                  # a mira no meio, e os números da régua de cor (o desenho dela está em cctv.gdshader)
		var o2 := q * 0.5
		for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
			c.draw_line(o2 + d * t * 0.35, o2 + d * t * 1.0, Color(0, 0, 0, 0.55), 4.0)
			c.draw_line(o2 + d * t * 0.35, o2 + d * t * 1.0, COR, 2.0)
		_txt(c, o2 + Vector2(t * 1.0, t * 1.5), graus, int(t * 0.9))
		if c == self:                                              # no jeito simples não há filtro para desenhar a régua
			for i in 32:
				c.draw_rect(Rect2(q.x * 0.906, q.y * (0.30 + 0.42 * i / 32.0), q.x * 0.011, q.y * 0.42 / 32.0 + 1.0), Termico.cor(1.0 - (i + 0.5) / 32.0))
		_txt(c, Vector2(q.x * 0.897, q.y * 0.30 + t * 0.62), "%d°" % int(regua.y), int(t * 0.75), true)
		_txt(c, Vector2(q.x * 0.897, q.y * 0.72), "%d°" % int(regua.x), int(t * 0.75), true)
	_txt(c, Vector2(m.x, y), data, t)
	_txt(c, Vector2(q.x * (1.0 - float(HORA_X.get(titulo.left(5), 0.0))) - m.x, m.y + t * 1.18), so_hora(hora), int(t * 1.6), true)
	if rec or play:
		var o := "PLAY" if play else "REC"
		_txt(c, Vector2(q.x - m.x, y), o, t, true)
		var x := q.x - m.x - _larg(o, t) - t * 0.75
		if play:                                                       # triângulo parado no lugar da bolinha que pisca
			c.draw_colored_polygon(PackedVector2Array([Vector2(x - t * 0.34, y - t * 0.74), Vector2(x + t * 0.36, y - t * 0.36), Vector2(x - t * 0.34, y + t * 0.02)]), COR)
		elif int(_t * 1.4) % 2 == 0:
			c.draw_circle(Vector2(x, y - t * 0.36), t * 0.34, COR, true, -1.0, true)


func _txt(c: CanvasItem, p: Vector2, tx: String, t: int, dir := false) -> void:
	var f := Tema.fonte("cam")
	if dir:
		p.x -= _larg(tx, t)
	c.draw_string_outline(f, p, tx, HORIZONTAL_ALIGNMENT_LEFT, -1, t, maxi(3, int(t * 0.28)), Color(0, 0, 0, 0.55))          # legível também sobre teto e moldura claros
	c.draw_string(f, p, tx, HORIZONTAL_ALIGNMENT_LEFT, -1, t, COR)
