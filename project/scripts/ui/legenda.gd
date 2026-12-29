class_name Legenda
extends Control
## Legenda das falas e dos sons: quem fala em cima, frase embaixo. Fica por cima de tudo e não rouba toque.
## Durante o turno ela não encosta na imagem da câmera: cada faixa vira uma linha só, no lugar que a tela do jogo reserva para ela (faixa e faixa2).
## São duas faixas. Na principal vai quem está falando; som nenhum a interrompe: enquanto alguém fala, o que se ouve em volta sai na outra, menor.

const CABE := 90                          # letras de cada vez: a fala longa entra em partes, no ritmo da voz, e o fim não se lê antes de ser dito
var _f: Array = []                        # as duas faixas: {p, q, t, ate, partes, tipo: fala | voz | som, tx}
var _lugar := []
var escuro := false                       # cinza bem escuro, para o final de olhos fechados
static var no_alto := false               # na guarita os botões ficam embaixo: a frase sobe
static var margem := 74.0                  # distância do pé da tela
static var larg := 0.0                      # largura da frase que está na tela
static var topo := INF                     # onde começa a frase que está embaixo da tela (INF: não há): as dicas sobem para não ficar atrás dela
static var fundo := 0.0                    # onde acaba a frase que está no alto (0: não há): os avisos descem para não ficar atrás dela
static var faixa := Rect2()               # no turno: onde cabe a linha de quem está falando, fora da imagem. Sem tamanho: no pé da tela, como nas cenas
static var faixa2 := Rect2()              # no turno: a linha dos sons, quando alguém está falando
static var rodape := false                # com o interfone aberto, a faixa livre é a de baixo: a frase se espalha ali


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Tema.cheio(self)
	for i in 2:
		var p := PanelContainer.new()
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_theme_stylebox_override("panel", Tema.caixa(Color(0, 0, 0, 0.72 if i == 0 else 0.55), Color.TRANSPARENT, 22 if i == 0 else 16, 0, 20 if i == 0 else 12))
		var q := Tema.rotulo("", 23, Tema.CINZA, "uib")
		var t := Tema.rotulo("", 36, Tema.CLARO, "maq")
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		for l in [q, t]:
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var cx := BoxContainer.new()                                    # em pé nas cenas; deitada (nome e frase na mesma linha) durante o turno
		cx.vertical = true
		cx.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cx.add_theme_constant_override("separation", 4)
		cx.add_child(q)
		cx.add_child(t)
		p.add_child(cx)
		add_child(p)
		p.visible = false
		_f.append({"p": p, "q": q, "t": t, "ate": 0.0, "partes": [], "tipo": "", "cx": cx, "linha": false})
	Sfx.legenda.connect(_mostra)


static func quem(id: String) -> String:
	if id.begins_with("CELIA"):
		return "PES_CELIA"
	if ["ADEMAR", "PRO_", "TUT_", "MANHA_", "HIST_"].any(func(k): return id.begins_with(k)):
		return "PES_ADEMAR"
	return ""


## Uma frase maior que a linha se parte no espaço mais perto do meio, de preferência depois de uma vírgula.
static func _racha(f: String, cabe: int) -> Array:
	if f.length() <= cabe:
		return [f]
	var alvo := float(f.length()) / ceilf(float(f.length()) / cabe)
	var onde := -1
	var pior := INF
	for i in range(int(alvo * 0.55), mini(cabe, f.length() - 1) + 1):
		if f[i] == " ":
			var custo := absf(i - alvo) - (16.0 if f[i - 1] in ",;:" else 0.0)
			if custo < pior:
				pior = custo
				onde = i
	return [f] if onde < 0 else [f.left(onde)] + _racha(f.substr(onde + 1), cabe)


## Divide a fala nas pausas (ponto, interrogação, exclamação), com o tempo de cada parte pelo tamanho dela. "Se... se" não é pausa.
## linha = letras que cabem numa linha só (0: a frase quebra em várias linhas e fica inteira).
static func divide(tx: String, dura: float, linha := 0) -> Array:
	var cabe := CABE if linha <= 0 else linha
	var fr := []
	var ini := 0
	for i in tx.length():
		var fim := i + 1 >= tx.length()
		if fim or (tx[i] in ".?!" and tx[i + 1] == " " and i + 2 < tx.length() and tx[i + 2] != tx[i + 2].to_lower()):
			var f1 := tx.substr(ini, i + 1 - ini).strip_edges()
			fr.append_array(_racha(f1, cabe) if linha > 0 else [f1])
			ini = i + 1
	var r := []
	for f: String in fr:
		if r.is_empty() or r[-1][0].length() + 1 + f.length() > cabe:
			r.append([f, 0.0])
		else:
			r[-1][0] += " " + f
	for q in r:
		q[1] = dura * q[0].length() / maxf(1.0, tx.length() - r.size() + 1)
	return r


## Ainda tem o que dizer nesta faixa? O tipo dela, ou "".
func _ocupa(i: int) -> String:
	return _f[i].tipo if _f[i].p.visible and (_f[i].ate > 0.0 or not _f[i].partes.is_empty()) else ""


## id: de quem é a fala | "voz" (rádio, telefone, interfone: gente que não tem nome na legenda) | "som" (o que se ouve em volta).
func _mostra(tx: String, dura: float, id: String) -> void:
	if tx == "":                                                   # a fala foi cortada: só ela sai da tela
		if _f[0].tipo == "fala":
			_f[0].ate = 0.0
			_f[0].partes = []
		return
	var tipo: String = id if id in ["som", "voz"] else "fala"
	if _ocupa(0) in ["", "som"] and not (tipo == "som" and _ocupa(0) == "som" and _ocupa(1) != ""):
		if tipo != "som" and _ocupa(0) == "som" and _ocupa(1) == "":      # quem começa a falar toma a faixa principal, e o som passa para a outra
			_poe(1, _f[0].t.text, _f[0].ate, "som", "")
		_poe(0, tx, dura, tipo, id)
	elif tipo == "fala":                                           # duas falas não se atropelam (Sfx.fala): aqui só se passa por cima da do rádio, que desce de faixa
		if _ocupa(0) == "voz":
			var resta: Array = [[_f[0].t.text, _f[0].ate]] + _f[0].partes
			_poe(1, resta[0][0], resta[0][1], "voz", "")
			_f[1].partes = resta.slice(1)
		_poe(0, tx, dura, tipo, id)
	elif not (tipo == "som" and _ocupa(1) == "voz"):               # alguém está falando: isto sai na faixa de cima
		_poe(1, tx, dura, tipo, id)


func _poe(i: int, tx: String, dura: float, tipo: String, id: String) -> void:
	var f: Dictionary = _f[i]
	var k := quem(id) if tipo == "fala" else ""
	f.tipo = tipo
	f.q.text = tr(k) if k != "" else ""
	f.q.visible = k != ""
	f.t.add_theme_font_size_override("font_size", _tamanho(i))
	f.t.add_theme_color_override("font_color", Color(0.30, 0.30, 0.30) if escuro else (Tema.CLARO if tipo == "fala" else Tema.CINZA))
	f.partes = divide(tx, dura, _letras(i))
	_proxima(f)
	f.p.visible = true


func _faixa(i: int) -> Rect2:
	return faixa if i == 0 else faixa2


## Quantas letras cabem na linha desta faixa. 0 = não há faixa: a frase pode quebrar.
func _letras(i: int) -> int:
	if _faixa(i).size.y <= 0.0:
		return 0
	var f: Dictionary = _f[i]
	var fonte: Font = f.t.get_theme_font("font")
	var letra := fonte.get_string_size("a", HORIZONTAL_ALIGNMENT_LEFT, -1, _tamanho(i)).x
	return clampi(int((_faixa(i).size.x - 60.0 - _largura_nome(f)) / letra), 34, 110)


func _tamanho(i: int) -> int:
	var t: float = [30, 37, 46][int(Settings.pega("tam_legenda"))] * (1.0 if i == 0 else 0.76)
	return int(t) if _faixa(i).size.y <= 0.0 else int(minf(t, (_faixa(i).size.y - 6.0) / 1.36))


func _largura_nome(f: Dictionary) -> float:
	return f.q.get_theme_font("font").get_string_size(f.q.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x + 18.0 if f.q.visible else 0.0


func _proxima(f: Dictionary) -> void:
	var q: Array = f.partes.pop_front()
	f.t.text = q[0]
	f.ate = q[1]
	_quebra(f)


## Onde a frase quebra: depende do lugar, que pode mudar com ela na tela (abrir o Manual, chegar perto do monitor, virar para a mesa no meio da fala).
func _quebra(f: Dictionary) -> void:
	_lugar = _onde()
	var i := _f.find(f)
	var linha := _faixa(i).size.y > 0.0
	if linha != f.linha:
		f.linha = linha
		f.cx.vertical = not linha
		f.cx.add_theme_constant_override("separation", 18 if linha else 4)
		var st: StyleBoxFlat = f.p.get_theme_stylebox("panel").duplicate()
		st.set_content_margin_all(20 if i == 0 else 12)
		st.set_corner_radius_all(22 if i == 0 else 16)
		if linha:
			st.content_margin_top = 3
			st.content_margin_bottom = 3
			st.set_corner_radius_all(12)
		f.p.add_theme_stylebox_override("panel", st)
	var t := _tamanho(i)
	f.t.add_theme_font_size_override("font_size", t)
	var fonte: Font = f.t.get_theme_font("font")
	var ln: float = fonte.get_string_size(f.t.text, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
	if linha:                                                      # uma linha só: se ainda assim não couber, a letra diminui
		var w := _faixa(i).size.x - 60.0 - _largura_nome(f)
		if ln > w:
			f.t.add_theme_font_size_override("font_size", maxi(15, int(t * w / ln)))
		f.t.autowrap_mode = TextServer.AUTOWRAP_OFF
		f.t.custom_minimum_size.x = 0.0
		f.t.update_minimum_size()                                  # sem isto vale a altura guardada, a da frase quebrada letra por letra: a caixa piscava enorme por um quadro
		f.p.reset_size()
		return
	f.t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var w := size.x * 0.84 if rodape else minf(size.x * (0.40 if no_alto else 0.52), 1000.0)   # cabe entre a data e a hora do letreiro; no alto, entre os objetos
	f.t.custom_minimum_size.x = minf(w, ln + 12.0)
	f.t.size = Vector2(f.t.custom_minimum_size.x, 0)          # já na largura nova: medida com a antiga, a caixa piscava enorme por um quadro
	f.t.get_line_count()                                      # quebra as linhas agora, e não no desenho
	f.p.reset_size()


func _onde() -> Array:
	return [rodape, no_alto, size.x, faixa.size.round(), faixa2.size.round()]


func _process(dt: float) -> void:
	var muda: bool = _lugar != _onde()
	topo = INF
	fundo = 0.0
	larg = 0.0
	var no_fim := rodape or not no_alto
	var y := size.y - (10.0 if rodape else margem) if no_fim else maxf(26.0, Tema.seguro(self).y)
	for i in _f.size():                                             # a principal fica na ponta; a outra, encostada nela, para dentro da tela
		var f: Dictionary = _f[i]
		if not f.p.visible:
			continue
		f.ate -= dt
		if f.ate <= 0.0 and not f.partes.is_empty():
			_proxima(f)
		if muda:
			_quebra(f)
		f.p.size = f.p.get_combined_minimum_size()              # a altura só fica certa depois que a frase quebra em linhas
		var fx := _faixa(i)
		if fx.size.y > 0.0:
			f.p.position = fx.position + (fx.size - f.p.size) / 2.0
			if fx.position.y > size.y / 2.0:
				topo = minf(topo, f.p.position.y)
			else:
				fundo = maxf(fundo, f.p.position.y + f.p.size.y)
		else:
			if no_fim:
				y -= f.p.size.y
			f.p.position = Vector2((size.x - f.p.size.x) / 2, y)
			if no_fim:
				topo = y
				y -= 10.0
			else:
				y += f.p.size.y + 10.0
				fundo = y - 10.0
		larg = maxf(larg, f.p.size.x)
		f.p.modulate.a = clampf(f.ate / 0.35 + 1.0, 0.0, 1.0)
		if f.ate < -0.35:
			f.p.visible = false
			f.tipo = ""


## Fora do turno não há faixa: a frase volta para o pé da tela.
static func solta() -> void:
	faixa = Rect2()
	faixa2 = Rect2()
