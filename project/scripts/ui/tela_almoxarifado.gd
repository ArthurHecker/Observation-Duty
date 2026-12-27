extends Control
## O Almoxarifado: cinco linhas de material, cada uma com quatro peças pequenas e um poder no fim. Paga-se em vales, um nível por vez, sempre na ordem.

const PODER_IC := {"varredura": "varredura", "sirene": "sirene", "tranca": "tranca", "folego": "folego", "doze": "doze"}
var _sel := "olho"
var _nivel := 0
var _corpo: Control
var _d := {}


func recebe(d: Dictionary) -> void:
	_d = d
	_sel = d.get("linha", _sel)


func _ready() -> void:
	add_child(Tema.fundo(Color("121110")))
	Sfx.laco("tema_menu", 0.3, 2.0)
	tree_exiting.connect(func(): Sfx.laco("tema_menu", 0.0, 1.0))
	_nivel = mini(_tem(_sel), 4)
	_monta()
	resized.connect(_monta)


func _tem(l: String) -> int:
	return int(Profile.d.melhorias.get(l, 0))


func _monta() -> void:
	if _corpo != null:
		_corpo.queue_free()
	_corpo = Control.new()
	Tema.cheio(_corpo)
	_corpo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_corpo)
	var s := Tema.seguro(self)
	var x0 := maxf(70.0, s.x + 40.0)
	var larg := size.x - x0 - maxf(70.0, s.z + 40.0)
	var tit := Tema.coluna(4, [Tema.rotulo(tr("W_TIT"), 62, Tema.CLARO, "cam"), Tema.texto(tr("W_SUB"), minf(larg - 760.0, 1400.0), 27, Tema.CINZA)])
	tit.position = Vector2(x0, 38)
	_corpo.add_child(tit)
	var v := Tema.botao(tr("B_VOLTAR"), volta, false, 34)
	v.custom_minimum_size = Vector2(260, 104)
	v.position = Vector2(x0 + larg - 260, 36)
	_corpo.add_child(v)
	var n := int(Profile.d.vales)
	var sal := Tema.painel(Tema.PAPEL, 12, 18)                    # quantos vales há para gastar
	sal.add_child(Tema.linha(14, [Icone.novo("vale", 50, Tema.TINTA), Tema.rotulo(tr("W_VALES_1") if n == 1 else tr("W_VALES") % n, 36, Tema.TINTA, "maqb")]))
	_corpo.add_child(sal)
	sal.reset_size()
	sal.position = Vector2(x0 + larg - 260 - 24 - sal.get_combined_minimum_size().x, 46)
	# as linhas
	var topo := 196.0
	var ficha := 226.0                                             # a ficha da peça escolhida, embaixo
	var alt := (size.y - topo - ficha - 40.0 - maxf(s.w, 24.0)) / 5.0 - 12.0
	for i in DB.dados.melhorias.linhas.size():
		var l: Dictionary = DB.dados.melhorias.linhas[i]
		var y: float = topo + int(i) * (alt + 12.0)
		var tem := _tem(l.id)
		var ic := Icone.novo(l.icone, 52, Tema.CLARO)
		ic.position = Vector2(x0 + 6, y + (alt - 52) / 2)
		_corpo.add_child(ic)
		var nome := Tema.rotulo(tr("W_L_" + l.id), 36, Tema.CLARO, "uib")
		nome.position = Vector2(x0 + 76, y + (alt - 46) / 2)
		_corpo.add_child(nome)
		var x := x0 + 250.0
		var w := (larg - 250.0 - 4 * 12.0) / 5.3
		for k in 5:
			var ww := w * (1.3 if k == 4 else 1.0)
			_corpo.add_child(_peca(l.id, k, tem, Rect2(x, y, ww, alt)))
			x += ww + 12.0
	_corpo.add_child(_ficha(Rect2(x0, size.y - ficha - maxf(s.w, 24.0) - 14.0, larg, ficha)))


## Uma peça: já é sua (papel claro), a próxima (moldura clara) ou trancada.
func _peca(l: String, k: int, tem: int, r: Rect2) -> Button:
	var b := Toque.new()
	b.focus_mode = Control.FOCUS_NONE
	b.position = r.position
	b.custom_minimum_size = r.size
	b.size = r.size
	var tua := k < tem
	var prox := k == tem
	var esc: bool = l == _sel and k == _nivel
	var cor := Tema.PAPEL if tua else (Color(0.16, 0.16, 0.17) if prox else Color(0.09, 0.09, 0.095))
	for q in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(q, Tema.caixa(cor.lightened(0.05) if q == "hover" else cor, Color.WHITE if esc else Color(1, 1, 1, 0.34 if prox else 0.12), 14, 5 if esc else 2))
	var tinta := Tema.TINTA if tua else (Tema.CLARO if prox else Tema.APAGADO.lightened(0.15))
	var nome := tr("W_%s_%d" % [l, k + 1])
	var linhas := []
	if k == 4:
		linhas.append(Icone.novo(PODER_IC.get(_poder(l), "olho"), 38, tinta))
	var t := Tema.rotulo(nome, 29 if nome.length() < 15 else 25, tinta, "uib")
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size.x = r.size.x - (84.0 if k == 4 else 36.0) - (48.0 if tua else 0.0)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	linhas.append(t)
	if tua:
		linhas.append(Icone.novo("certo", 30, tinta))
	var h := Tema.linha(10, linhas)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in h.get_children():
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.add_child(h)
	h.position = Vector2(18, 0)
	h.custom_minimum_size.y = r.size.y
	b.pressed.connect(func():
		Sfx.toca("clique", 0.5)
		_sel = l
		_nivel = k
		_monta())
	return b


func _poder(l: String) -> String:
	return String(Vales.linha(DB.dados, l).niveis[4].get("poder", ""))


## O que a peça escolhida faz, e o botão de trocar.
func _ficha(r: Rect2) -> Control:
	var p := Tema.painel(Color(0.05, 0.05, 0.055, 0.96), 20, 26)
	p.position = r.position
	p.custom_minimum_size = r.size
	p.size = r.size
	var tem := _tem(_sel)
	var nome := tr("W_%s_%d" % [_sel, _nivel + 1])
	var tit := Tema.linha(20, [Tema.rotulo(nome, 42, Tema.CLARO, "uib")])
	if _nivel == 4:
		tit.add_child(Tema.rotulo(tr("W_PODER").to_upper(), 26, Tema.CINZA, "cam"))
	var esq := Tema.coluna(10, [tit, Tema.texto(tr("W_%s_%d_D" % [_sel, _nivel + 1]), r.size.x - 640.0, 32, Tema.CLARO), Tema.texto(tr("W_VALE_SEMPRE") if int(Profile.d.vales) > 0 or not Profile.d.melhorias.is_empty() else tr("W_COMO"), r.size.x - 640.0, 25, Tema.CINZA)])
	esq.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var dir: Control
	var custo := int(DB.dados.melhorias.custo[_nivel])
	if _nivel < tem:
		dir = Tema.rotulo(tr("W_JA"), 32, Tema.CINZA)
	elif _nivel > tem:
		dir = Tema.texto(tr("W_ANTES") % tr("W_%s_%d" % [_sel, tem + 1]), 500, 30, Tema.CINZA)
	elif int(Profile.d.vales) < custo:
		dir = Tema.coluna(6, [Tema.rotulo(tr("W_TROCAR") % custo, 34, Tema.APAGADO.lightened(0.2), "uib"), Tema.rotulo(tr("W_FALTAM") % (custo - int(Profile.d.vales)), 28, Tema.CINZA)])
	else:
		var b := Tema.botao(tr("W_TROCAR") % custo, _troca, true, 36)
		b.custom_minimum_size = Vector2(500, 130)
		dir = b
	dir.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(Tema.linha(40, [esq, dir]))
	return p


func _troca() -> void:
	if Vales.troca(DB.dados, Profile.d, _sel) == 0:
		Sfx.toca("erro", 0.5)
		return
	Profile.salva()
	Sfx.toca("carimbo", 0.9)
	Settings.vibra(50)
	_nivel = mini(_tem(_sel), 4)
	_monta()


func volta() -> void:
	Router.vai(_d.get("de", "menu"))
