class_name BotaoIc
extends Toque
## Botão quadrado de ícone (e nome curto embaixo), alvo de toque grande.

var ic: Icone
var rot: Label
var deitado := false                       # ícone ao lado do nome, para botão largo e baixo
var cresce := false                        # o ícone acompanha a altura do botão
var baixo := false                         # botão baixo: letra menor, e a barra da carga embaixo dela
var _carga := -1.0
var _minimo := 0.0
var _riscos := Vector2i.ZERO               # riscos no pé do botão: quantos de quantos
var claro := false                         # tecla clara, para o botão que mais se usa
var borracha := Color.TRANSPARENT          # tecla do painel do monitor: a cor dela
var aceso := false:
	set(v):
		if aceso != v:
			aceso = v
			_pinta()


static func novo(icone: String, nome := "", tam := Vector2(148, 132), acao := Callable()) -> BotaoIc:
	var b := BotaoIc.new()
	b.custom_minimum_size = tam
	b.size = tam
	b.focus_mode = Control.FOCUS_NONE
	b.ic = Icone.novo(icone, tam.y * (0.44 if nome != "" else 0.50))
	b.add_child(b.ic)
	b.rot = Tema.rotulo(nome, 25, Tema.CLARO, "uib")
	b.rot.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.rot.clip_text = true
	b.add_child(b.rot)
	b.resized.connect(b._arruma)
	b._arruma()
	if acao.is_valid():
		b.pressed.connect(func():
			Sfx.toca("clique", 0.5)
			acao.call())
	return b


func _arruma() -> void:
	var tem := rot.text != ""
	if cresce:
		ic.custom_minimum_size = Vector2.ONE * floorf(size.y * (0.44 if tem else 0.50))
	rot.vertical_alignment = VERTICAL_ALIGNMENT_CENTER if deitado else VERTICAL_ALIGNMENT_TOP
	if deitado:
		var vao := 12.0
		var l := _largura(25) + 6
		var cabe := size.x - 28.0 - ic.custom_minimum_size.x - vao
		rot.add_theme_font_size_override("font_size", 25 if l <= cabe else maxi(17, int(25.0 * cabe / l)))
		l = minf(l, cabe)
		ic.size = ic.custom_minimum_size
		ic.position = Vector2((size.x - ic.size.x - vao - l) / 2, (size.y - ic.size.y) / 2)
		rot.size = Vector2(l + 4, size.y)
		rot.position = Vector2(ic.position.x + ic.size.x + vao, 0)
		return
	ic.size = ic.custom_minimum_size
	ic.position = Vector2((size.x - ic.size.x) / 2, size.y * 0.14 if tem else (size.y - ic.size.y) / 2)
	rot.add_theme_font_size_override("font_size", clampi(int(25.0 * (size.x - 16.0) / maxf(_largura(25), 1.0)), 16, 19 if baixo else 25))
	rot.position = Vector2(6, size.y * (0.58 if baixo else 0.66))
	rot.size = Vector2(size.x - 12, size.y * 0.3)


func _largura(t: int) -> float:
	return rot.get_theme_font("font").get_string_size(rot.text, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x


func texto(t: String) -> void:
	if rot.text != t:
		rot.text = t


func tecla(c := Color("1a1a1c")) -> BotaoIc:
	borracha = c
	cresce = true
	_pinta()
	_arruma()
	return self


## O botão principal do painel: claro no meio dos escuros.
func clara() -> BotaoIc:
	claro = true
	return tecla()


func _pinta() -> void:
	if aceso:
		add_theme_stylebox_override("normal", Tema.caixa(Tema.CLARO, Color.WHITE, 28 if borracha.a == 0.0 else 18))
		add_theme_stylebox_override("hover", Tema.caixa(Color.WHITE, Color.WHITE, 28 if borracha.a == 0.0 else 18))
	elif claro:
		add_theme_stylebox_override("normal", Tema.caixa(Color(0.80, 0.80, 0.78), Color(1, 1, 1, 0.55), 18))
		add_theme_stylebox_override("hover", Tema.caixa(Color(0.90, 0.90, 0.88), Color.WHITE, 18))
	elif borracha.a > 0.0:
		Tema.tecla(self, borracha)
	else:
		remove_theme_stylebox_override("normal")
		remove_theme_stylebox_override("hover")
	ic.cor = Tema.PRETO if aceso or claro else Tema.CLARO
	rot.add_theme_color_override("font_color", ic.cor)


## A bateria da ferramenta: uma barra fina no pé da tecla.
func carga(v: float, minimo: float) -> void:
	if absf(v - _carga) < 0.004:
		return
	_carga = v
	_minimo = minimo
	queue_redraw()


## Uma conta dos dois lados do desenho: "tem" riscos cheios de "de".
func conta(tem: int, de: int) -> void:
	if _riscos != Vector2i(tem, de):
		_riscos = Vector2i(tem, de)
		queue_redraw()


func _draw() -> void:
	if _riscos.x > 0:
		var meio := ceili(_riscos.y / 2.0)
		var passo := minf((size.x * 0.5 - 30.0) / (meio + 0.5), 11.0)
		var tinta := Tema.PRETO if aceso or claro else Tema.CLARO
		for i in _riscos.y:
			var x := size.x / 2.0 - 26.0 - (meio - i) * passo + passo * 0.5 if i < meio else size.x / 2.0 + 26.0 + (i - meio + 0.5) * passo
			draw_line(Vector2(x, size.y * 0.22), Vector2(x, size.y * 0.22 + 15.0), Color(tinta, 1.0 if i < _riscos.x else 0.25), 3.5)
	if _carga < 0.0:
		return
	var r := Rect2(size.x * 0.16, size.y - 11.0, size.x * 0.68, 5.0)
	draw_rect(r, Color(0, 0, 0, 0.45) if not aceso else Color(0, 0, 0, 0.22))
	draw_rect(Rect2(r.position, Vector2(r.size.x * _carga, r.size.y)), Tema.VERM if _carga < _minimo else (Tema.PRETO if aceso else Tema.CLARO))


func trava(t: bool) -> void:
	disabled = t
	modulate.a = 0.45 if t else 1.0
