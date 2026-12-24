class_name Legenda
extends Control
## Legenda das falas e dos sons: quem fala em cima, frase embaixo. Fica por cima de tudo e não rouba toque.

var _p: PanelContainer
var _q: Label
var _t: Label
var _ate := 0.0
const CABE := 90                          # letras de cada vez: a fala longa entra em partes, no ritmo da voz, e o fim não se lê antes de ser dito
var _partes := []                         # [[frase, segundos], …] que ainda faltam desta fala
var _lugar := []
var escuro := false                       # cinza bem escuro, para o final de olhos fechados
static var no_alto := false               # na guarita os botões ficam embaixo: a frase sobe
static var margem := 74.0                  # distância do pé da tela; menor com o painel de reportar aberto
static var larg := 0.0                      # largura da frase que está na tela
static var topo := INF                     # onde começa a frase que está embaixo da tela (INF: não há): as dicas sobem para não ficar atrás dela
static var fundo := 0.0                    # onde acaba a frase que está no alto (0: não há): os avisos descem para não ficar atrás dela
static var rodape := false                # com o interfone aberto, a faixa livre é a de baixo: a frase se espalha ali


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Tema.cheio(self)
	_p = PanelContainer.new()
	_p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_p.add_theme_stylebox_override("panel", Tema.caixa(Color(0, 0, 0, 0.72), Color.TRANSPARENT, 22, 0, 20))
	_q = Tema.rotulo("", 23, Tema.CINZA, "uib")
	_t = Tema.rotulo("", 36, Tema.CLARO, "maq")
	_t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_p.add_child(Tema.coluna(4, [_q, _t]))
	add_child(_p)
	_p.visible = false
	Sfx.legenda.connect(_mostra)


static func quem(id: String) -> String:
	if id.begins_with("CELIA"):
		return "PES_CELIA"
	if ["ADEMAR", "PRO_", "TUT_", "MANHA_", "HIST_"].any(func(k): return id.begins_with(k)):
		return "PES_ADEMAR"
	return ""


## Divide a fala nas pausas (ponto, interrogação, exclamação), com o tempo de cada parte pelo tamanho dela. "Se... se" não é pausa.
static func divide(tx: String, dura: float) -> Array:
	var fr := []
	var ini := 0
	for i in tx.length():
		var fim := i + 1 >= tx.length()
		if fim or (tx[i] in ".?!" and tx[i + 1] == " " and i + 2 < tx.length() and tx[i + 2] != tx[i + 2].to_lower()):
			fr.append(tx.substr(ini, i + 1 - ini).strip_edges())
			ini = i + 1
	var r := []
	for f: String in fr:
		if r.is_empty() or r[-1][0].length() + 1 + f.length() > CABE:
			r.append([f, 0.0])
		else:
			r[-1][0] += " " + f
	for q in r:
		q[1] = dura * q[0].length() / maxf(1.0, tx.length() - r.size() + 1)
	return r


func _mostra(tx: String, dura: float, id: String) -> void:
	_partes = []
	if tx == "":
		_ate = 0.0
		return
	var k := quem(id)
	_q.text = tr(k) if k != "" else ""
	_q.visible = k != ""
	_t.add_theme_font_size_override("font_size", [30, 37, 46][int(Settings.pega("tam_legenda"))])
	_t.add_theme_color_override("font_color", Color(0.30, 0.30, 0.30) if escuro else (Tema.CLARO if id != "som" else Tema.CINZA))
	_partes = divide(tx, dura)
	_proxima()
	_p.visible = true


func _proxima() -> void:
	var q: Array = _partes.pop_front()
	_t.text = q[0]
	_ate = q[1]
	_quebra()


## Onde a frase quebra: depende do lugar, que pode mudar com ela na tela (abrir o Manual ou o interfone no meio da fala).
func _quebra() -> void:
	_lugar = [rodape, no_alto, size.x]
	var w := size.x * 0.84 if rodape else minf(size.x * (0.40 if no_alto else 0.52), 1000.0)   # cabe entre a data e a hora do letreiro; no alto, entre os objetos
	var f := _t.get_theme_font("font")
	var ln := f.get_string_size(_t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, _t.get_theme_font_size("font_size")).x
	_t.custom_minimum_size.x = minf(w, ln + 12.0)
	_t.size = Vector2(_t.custom_minimum_size.x, 0)          # já na largura nova: medida com a antiga, a caixa piscava enorme por um quadro
	_t.get_line_count()                                     # quebra as linhas agora, e não no desenho
	_p.reset_size()


func _process(dt: float) -> void:
	if not _p.visible:
		topo = INF
		fundo = 0.0
		return
	_ate -= dt
	if _ate <= 0.0 and not _partes.is_empty():
		_proxima()
	if _lugar != [rodape, no_alto, size.x]:
		_quebra()
	_p.size = _p.get_combined_minimum_size()                # a altura só fica certa depois que a frase quebra em linhas
	var y := size.y - _p.size.y - margem
	if rodape:
		y = size.y - _p.size.y - 10
	elif no_alto:
		y = maxf(26.0, Tema.seguro(self).y)
	_p.position = Vector2((size.x - _p.size.x) / 2, y)
	topo = y if rodape or not no_alto else INF
	larg = _p.size.x
	fundo = 0.0 if topo < INF else y + _p.size.y
	_p.modulate.a = clampf(_ate / 0.35 + 1.0, 0.0, 1.0)
	if _ate < -0.35:
		_p.visible = false
