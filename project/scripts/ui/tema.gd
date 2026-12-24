class_name Tema
extends RefCounted
## Cores, letras e peças da interface. Tudo que é botão, papel ou etiqueta nasce aqui, para o jogo inteiro falar a mesma língua.

const PRETO := Color("09090a")
const FUNDO := Color("101012")
const LINHA := Color(1, 1, 1, 0.24)
const CLARO := Color("efeeea")
const CINZA := Color("a3a29e")
const APAGADO := Color("5d5c59")
const VERM := Color("c8202b")
const PAPEL := Color("e9e2d3")
const TINTA := Color("26221d")
const CANETA := Color("23407e")
const PF := "res://assets/fontes/"
static var _f := {}
static var _t: Theme


## ui, uib (negrito), cam (letreiro), maq, maqb (máquina de escrever), velha (máquina gasta), mao, lapis, crianca
static func fonte(n: String) -> Font:
	if _f.has(n):
		return _f[n]
	var f: Font
	match n:
		"ui", "uib":
			var v := FontVariation.new()
			v.base_font = load(PF + "Inter-Variable.ttf")
			v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 760 if n == "uib" else 520}
			f = v
		"cam": f = load(PF + "DejaVuSansMono-Bold.ttf")
		"maq": f = load(PF + "CourierPrime-Regular.ttf")
		"maqb": f = load(PF + "CourierPrime-Bold.ttf")
		"velha": f = load(PF + "SpecialElite-Regular.ttf")
		"mao": f = load(PF + "HomemadeApple-Regular.ttf")
		"lapis": f = load(PF + "ReenieBeanie.ttf")
		"crianca": f = load(PF + "GochiHand-Regular.ttf")
		_: f = ThemeDB.fallback_font
	_f[n] = f
	return f


static func caixa(cor: Color, borda := LINHA, raio := 28, larg := 2, margem := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.border_color = borda
	s.set_border_width_all(larg)
	s.set_corner_radius_all(raio)
	s.corner_detail = 8
	s.anti_aliasing_size = 1.2
	if margem > 0:
		s.set_content_margin_all(margem)
	return s


static func pega() -> Theme:
	if _t != null:
		return _t
	_t = Theme.new()
	_t.default_font = fonte("ui")
	_t.default_font_size = 36
	_t.set_color("font_color", "Label", CLARO)
	for e in [["normal", Color(0.055, 0.055, 0.06, 0.94), LINHA], ["hover", Color(0.10, 0.10, 0.11, 0.96), Color(1, 1, 1, 0.42)], ["pressed", Color(0.22, 0.22, 0.23, 0.98), Color(1, 1, 1, 0.6)], ["disabled", Color(0.05, 0.05, 0.05, 0.7), Color(1, 1, 1, 0.10)], ["focus", Color(0, 0, 0, 0), Color(1, 1, 1, 0.0)]]:
		var s := caixa(e[1], e[2])
		s.content_margin_left = 34
		s.content_margin_right = 34
		s.content_margin_top = 14
		s.content_margin_bottom = 14
		_t.set_stylebox(e[0], "Button", s)
	_t.set_font("font", "Button", fonte("uib"))
	_t.set_font_size("font_size", "Button", 36)
	_t.set_color("font_color", "Button", CLARO)
	_t.set_color("font_hover_color", "Button", Color.WHITE)
	_t.set_color("font_pressed_color", "Button", Color.WHITE)
	_t.set_color("font_disabled_color", "Button", APAGADO)
	_t.set_stylebox("slider", "HSlider", caixa(Color(1, 1, 1, 0.16), Color.TRANSPARENT, 5, 0, 5))
	_t.set_stylebox("grabber_area", "HSlider", caixa(Color(1, 1, 1, 0.75), Color.TRANSPARENT, 5, 0, 5))
	_t.set_stylebox("grabber_area_highlight", "HSlider", caixa(Color.WHITE, Color.TRANSPARENT, 5, 0, 5))
	var bola := _bola(46)
	for k in ["grabber", "grabber_highlight", "grabber_disabled"]:
		_t.set_icon(k, "HSlider", bola)
	var vazio := StyleBoxEmpty.new()
	_t.set_stylebox("panel", "ScrollContainer", vazio)
	return _t


static func _bola(t: int) -> ImageTexture:
	var im := Image.create(t, t, false, Image.FORMAT_RGBA8)
	for y in t:
		for x in t:
			var d := Vector2(x + 0.5 - t / 2.0, y + 0.5 - t / 2.0).length()
			im.set_pixel(x, y, Color(0.95, 0.945, 0.93, clampf(t / 2.0 - 1.0 - d, 0.0, 1.0)))
	return ImageTexture.create_from_image(im)


static func rotulo(tx: String, tam := 36, cor := CLARO, f := "ui") -> Label:
	var l := Label.new()
	l.text = tx
	l.add_theme_font_override("font", fonte(f))
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## Texto corrido que quebra linha na largura dada.
static func texto(tx: String, larg: float, tam := 34, cor := CLARO, f := "ui") -> Label:
	var l := rotulo(tx, tam, cor, f)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = larg
	return l


static func botao(tx: String, acao: Callable, cheio := false, tam := 36) -> Button:
	var b := Toque.new()
	b.text = tx
	b.custom_minimum_size = Vector2(0, 104)
	b.add_theme_font_size_override("font_size", tam)
	b.focus_mode = Control.FOCUS_NONE
	if cheio:
		vermelho(b)
	b.pressed.connect(func():
		Sfx.toca("clique", 0.5)
		acao.call())
	return b


static func vermelho(b: Button) -> void:
	for e in [["normal", VERM], ["hover", VERM.lightened(0.10)], ["pressed", VERM.darkened(0.25)]]:
		var s := caixa(e[1], Color(1, 1, 1, 0.14))
		s.content_margin_left = 34
		s.content_margin_right = 34
		b.add_theme_stylebox_override(e[0], s)


## Tecla do painel do monitor: borracha escura, com a borda de baixo mais grossa.
static func tecla(b: Button, cor := Color("1a1a1c")) -> void:
	for e in [["normal", cor], ["hover", cor.lightened(0.10)], ["pressed", cor.darkened(0.30)], ["disabled", cor.darkened(0.25)]]:
		var s := caixa(e[1], Color(1, 1, 1, 0.13), 18, 2)
		s.border_width_bottom = 5 if e[0] != "pressed" else 2
		s.shadow_color = Color(0, 0, 0, 0.55)
		s.shadow_size = 5
		s.shadow_offset = Vector2(0, 3)
		b.add_theme_stylebox_override(e[0], s)


static func painel(cor := Color(0.04, 0.04, 0.045, 0.95), raio := 34, margem := 36) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", caixa(cor, LINHA, raio, 2, margem))
	return p


static func coluna(sep := 20, filhos := []) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	for f in filhos:
		v.add_child(f)
	return v


static func linha(sep := 20, filhos := []) -> HBoxContainer:
	var v := HBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	for f in filhos:
		v.add_child(f)
	return v


static func cheio(c: Control) -> Control:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return c


## Prende no canto de cima à direita, com o tamanho já certo (o preset do Godot põe para fora da tela o que ainda não tem tamanho).
static func canto(c: Control, tam: Vector2, margem := Vector2(30, 30)) -> Control:
	c.anchor_left = 1.0
	c.anchor_right = 1.0
	c.offset_left = -margem.x - tam.x
	c.offset_right = -margem.x
	c.offset_top = margem.y
	c.offset_bottom = margem.y + tam.y
	return c


## Fundo preto com vinheta leve, para telas sem câmera atrás.
static func fundo(cor := PRETO) -> ColorRect:
	var c := ColorRect.new()
	c.color = cor
	cheio(c)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## Margens seguras (furo da câmera, cantos curvos), em unidades da tela do jogo: esquerda, topo, direita, baixo.
static func seguro(no: Control) -> Vector4:
	var v := no.get_viewport_rect().size
	if not OS.has_feature("mobile") or OS.has_feature("web"):
		return Vector4(20, 20, 20, 20)
	var j := DisplayServer.window_get_size()
	var a := DisplayServer.get_display_safe_area()
	var k := v.x / maxf(1.0, j.x)
	var e := maxf(a.position.x, j.x - a.end.x) * k                     # simétrico: a tela pode estar virada para os dois lados
	return Vector4(maxf(24.0, e), maxf(20.0, a.position.y * k), maxf(24.0, e), maxf(20.0, (j.y - a.end.y) * k))
