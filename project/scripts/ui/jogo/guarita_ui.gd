class_name GuaritaUI
extends Control
## Fora do monitor: a Mesa e, virando-se, a Janela. Na Janela se vê quanto falta resolver: quanto mais coisa errada na casa, mais perto ela está.
## É o único lugar com cor, e a cor vai sumindo com ela chegando.

signal voltou
signal quer_janela
signal quer_mesa
signal desligou_tudo
signal registrou_foto
const ARTE := "res://assets/guarita/"
const FORA := ["bandido"]                                         # o poste da rua ilumina, não a lâmpada
const ORDEM := ["bandido", "macaneta", "mao", "maozinhas"]        # do fundo para a frente: as marcas de mão estão no vidro
const VISTA := Vector2(2400, 1080)
## Ela, passo a passo: fim da rua · debaixo do poste · no portão · a três passos · no vidro. São recortes da própria cena (tools/blender/guarita_cor.py), com a sombra dela no chão.
const ELA := ["ela1", "ela2", "ela3", "ela4", "ela5"]
const BOCA := "ela6"                                              # no vidro, de boca aberta
const ROSTO := Vector2(0.526, 0.40)                               # onde o rosto dela fica na vista: é para lá que você se inclina no fim
var sim: NightSim
var lado := ""
var dados := {}
var sem_lampada := 0.0                       # segundos que a luz da guarita ainda fica apagada
var interfone: InterfoneUI
var quadro: QuadroUI
var painel: Control                         # manual ou foto abertos
var foto: VisorFoto
var _img: TextureRect
var _mat: ShaderMaterial
var _cam := {}                              # camadas da janela: nome → {no, alvo}
var _pts := {}
var _voltar: Button
var _lado_bt: BotaoIc
var _grava: Segure
var _t := 0.0
var _pisca := 1.0
var _tela_viva: TextureRect                  # a tela grande, vista da mesa
var _telinhas := {}                          # e as oito pequenas: cômodo → TextureRect
var _entra := 1.0                            # afastar-se do monitor: 0 = ainda na frente da tela, 1 = a mesa inteira
var _gira := 1.0                             # girar a cadeira: 0 = ainda de frente para o outro lado, 1 = virou
var _giro := 0.0                             # para que lado: 1 = para a janela, que fica à direita da mesa; -1 = de volta
var _sai: Control                            # cópia do lado que ficou para trás, saindo pela beira da tela
var _quina: TextureRect                      # a quina escura da parede entre a mesa e a janela
var _vultos: Array[TextureRect] = []         # ela na janela; a segunda é a boca se abrindo
var _inclina := 0.0                          # ela no vidro: quanto você já chegou o rosto para perto
var _suave := 0.0                            # há quanto tempo ela está neste lugar
var _vidro := 0.0                            # apagão comprido: 0 = ela onde a conta manda, 1 = o rosto encostado no vidro. Vai e volta devagar
var _boca := 0.0                             # há quantos segundos o rosto está ali: a boca só vai abrindo depois
var _chuva: TextureRect                      # gotas (só na Noite 1, secando) e sujeira no vidro da janela
var posto: Posto                             # quem tem as telas ao vivo (tela_jogo põe)
var mon: MonitorCam
var _onde := 0                               # em que passo ela está sendo mostrada (0 = ninguém)
var _andando := false
var _rua := 1.0                              # o poste, que falha quando ele se aproxima
var _toque0 := Vector2.ZERO
var _mao := false                            # a marca de quem pediu socorro fica até de manhã
var fixas := {}                              # camadas ligadas pelos eventos mesmo com você de costas


func _exit_tree() -> void:
	Legenda.no_alto = false


const PE := 58.0                           # no pé da tela, a linha da legenda: nenhum botão encosta nela


func _ready() -> void:
	Tema.cheio(self)
	visibility_changed.connect(func(): Legenda.no_alto = is_visible_in_tree())
	var d: Variant = Dados.le("res://data/guarita.json")
	dados = d if d is Dictionary else {}
	_img = TextureRect.new()
	_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_img.stretch_mode = TextureRect.STRETCH_SCALE
	_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://shaders/guarita.gdshader")
	_img.material = _mat
	add_child(_img)
	_tela_viva = TextureRect.new()
	_tela_viva.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_tela_viva.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tela_viva.visible = false
	var tm := ShaderMaterial.new()
	tm.shader = preload("res://shaders/tela_viva.gdshader")
	_tela_viva.material = tm
	add_child(_tela_viva)
	for c in Posto.ORDEM:
		var q := TextureRect.new()
		q.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		q.mouse_filter = Control.MOUSE_FILTER_IGNORE
		q.visible = false
		var qm := ShaderMaterial.new()
		qm.shader = preload("res://shaders/mini.gdshader")
		q.material = qm
		add_child(q)
		_telinhas[c] = q
	for i in 2:
		var v := TextureRect.new()
		v.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.visible = false
		var vm := ShaderMaterial.new()
		vm.shader = _mat.shader
		vm.set_shader_parameter("camada", true)
		vm.set_shader_parameter("fora", 1.0)                       # quem a ilumina é o poste da rua
		v.material = vm
		add_child(v)
		_vultos.append(v)
	_chuva = TextureRect.new()
	_chuva.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_chuva.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chuva.visible = false
	var cm := ShaderMaterial.new()
	cm.shader = preload("res://shaders/chuva_vidro.gdshader")
	_chuva.material = cm
	add_child(_chuva)
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 0.42, 0.58, 1.0])
	gr.colors = PackedColorArray([Color(0, 0, 0, 0), Color(0, 0, 0, 0.94), Color(0, 0, 0, 0.94), Color(0, 0, 0, 0)])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	gt.width = 128
	_quina = TextureRect.new()
	_quina.texture = gt
	_quina.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_quina.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_quina.visible = false
	add_child(_quina)
	_voltar = Tema.botao(tr("J_MONITOR"), func(): voltou.emit())
	_voltar.custom_minimum_size = Vector2(420, 120)
	add_child(_voltar)
	_lado_bt = BotaoIc.novo("dir", tr("J_JANELA"), Vector2(200, 150), func(): (quer_janela if lado == "mesa" else quer_mesa).emit())
	add_child(_lado_bt)
	_grava = Segure.novo(tr("RADIO_GRAVAR"), Vector2(620, 120), 3.2)
	_grava.visible = false
	add_child(_grava)
	interfone = InterfoneUI.new()
	quadro = QuadroUI.new()
	quadro.visible = false
	add_child(quadro)
	add_child(interfone)
	for p in [interfone, quadro]:                                  # com um dos dois aberto, a faixa livre para a legenda é a de baixo
		p.visibility_changed.connect(func(): Legenda.rodape = is_visible_in_tree() and (interfone.visible or quadro.visible))
	tree_exiting.connect(func(): Legenda.rodape = false)
	quadro.fechou.connect(func(): quadro.visible = false)
	quadro.desligou.connect(func(): quadro.visible = false; desligou_tudo.emit())
	resized.connect(_arruma)
	visible = false


func abre(s: NightSim, l: String) -> void:
	var de := lado
	var manso: bool = Settings.pega("sem_piscar")
	_larga()
	if l != de and not manso and (de != "" or l == "janela") and size.x > 8.0:      # do monitor para a mesa é outra coisa: você só se afasta da tela
		_giro = 1.0 if l == "janela" else -1.0
		_gira = 0.0
		_sai = _copia() if de != "" else _so_a_mesa()
	sim = s
	quadro.sim = s
	lado = l
	visible = true
	_lado_bt.ic.nome = "dir" if l == "mesa" else "esq"
	_lado_bt.ic.queue_redraw()
	_lado_bt.texto(tr("J_JANELA") if l == "mesa" else tr("J_MESA"))
	_img.texture = _tex(l)
	_mat.set_shader_parameter("escuro", _tex(l + "_escuro"))
	for k in _pts:
		_pts[k].no.queue_free()
	_pts.clear()
	for k in _cam:
		_cam[k].no.queue_free()
	_cam.clear()
	var a: Dictionary = dados.get(l, {})
	var nomes: Array = a.get("camadas", {}).keys().filter(func(x): return l == "mesa" or x in ORDEM)
	nomes.sort_custom(func(x, y): return ORDEM.find(x) < ORDEM.find(y))
	for k in nomes:
		var t := TextureRect.new()
		t.texture = _tex(l + "_" + k)
		if t.texture == null:
			continue
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = _mat.shader
		m.set_shader_parameter("camada", true)
		m.set_shader_parameter("fora", 1.0 if k in FORA else 0.0)
		t.material = m
		t.modulate.a = 0.0
		add_child(t)
		move_child(t, _img.get_index() + 1 + _cam.size())
		_cam[k] = {"no": t, "ret": a.camadas[k], "a": 0.0}
	_chuva.visible = l == "janela" and _tex("janela_vidro") != null
	if _chuva.visible:
		_chuva.texture = _tex("janela_vidro")
		_chuva.material.set_shader_parameter("fundo", _tex(l))
		_chuva.material.set_shader_parameter("escuro", _tex(l + "_escuro"))
		move_child(_chuva, _img.get_index() + _cam.size() + 1)
	for v in _vultos:                                              # ela está do lado de fora: atrás das marcas de mão, da chuva e da sujeira do vidro
		move_child(v, _img.get_index() + 1)
	for k in a.get("pontos", {}):
		_ponto(k, a.pontos[k])
	_entra = 0.0 if l == "mesa" and de == "" and posto != null and not manso else 1.0
	if _sai != null:
		add_child(_sai)
		move_child(_sai, 0)
	move_child(_quina, _chuva.get_index() + 1)
	_ao_abrir()
	move_child(quadro, -1)
	move_child(interfone, -1)
	_arruma()


## O que está à vista agora, parado, para sair de cena enquanto o outro lado entra.
func _copia() -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.size = size
	for n in get_children():
		if n is TextureRect and n.visible and n != _quina:
			var d: TextureRect = n.duplicate(0)
			d.material = n.material.duplicate()
			c.add_child(d)
	return c


## Do monitor direto para a janela: a mesa nunca chegou a aparecer, mas é ela que passa.
func _so_a_mesa() -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.size = size
	var d: TextureRect = _img.duplicate(0)
	d.texture = _tex("mesa")
	d.material = _mat.duplicate()
	d.material.set_shader_parameter("escuro", _tex("mesa_escuro"))
	var k := maxf(size.x / VISTA.x, size.y / VISTA.y)
	d.size = VISTA * k
	d.position = (size - VISTA * k) / 2
	c.add_child(d)
	return c


func _larga() -> void:
	if _sai != null:
		_sai.queue_free()
		_sai = null
	_gira = 1.0
	_giro = 0.0
	_quina.visible = false


## Quanto a vista ainda tem de correr para o lado, em pontos da tela. O que sai e o que entra andam juntos, encostados um no outro.
func _corre() -> float:
	return (size.x + maxf(size.x, size.y * VISTA.x / VISTA.y)) / 2.0


## Onde a vista está neste instante, com a cadeira ainda girando.
func _ret_vivo() -> Rect2:
	var r := _ret_img()
	r.position.x += _giro * _corre() * (1.0 - smoothstep(0.0, 1.0, _gira)) if _gira < 1.0 else 0.0
	return r


## De volta ao monitor: a mesa cresce até a tela grande ficar onde o posto a põe; da janela, a vista corre de volta. É só um desenho por cima, as câmeras já estão valendo.
func despede(pai: Control) -> void:
	if not visible or size.x <= 8.0 or posto == null or Settings.pega("sem_piscar"):
		return
	_larga()
	var c := _copia()
	pai.add_child(c)
	pai.move_child(c, get_index())
	var tw := c.create_tween()
	if lado == "mesa" and _tela_viva.visible:
		var cr := posto.ret(posto.tela)
		var a := _tela_viva.get_rect()
		var k0 := cr.size.x / maxf(1.0, a.size.x)
		tw.tween_method(func(g: float):
			var k := exp(lerpf(0.0, log(k0), g))
			var u: float = (k - 1.0) / (k0 - 1.0) if absf(k0 - 1.0) > 0.001 else g
			c.scale = Vector2(k, k)
			c.position = a.get_center().lerp(cr.get_center(), u) - a.get_center() * k
			c.modulate.a = 1.0 - smoothstep(0.55, 1.0, g), 0.0, 1.0, 0.30).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	else:
		tw.tween_method(func(g: float):
			c.position.x = _corre() * g
			c.modulate.a = 1.0 - smoothstep(0.35, 1.0, g), 0.0, 1.0, 0.30).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(c.queue_free)


## O que já está lá quando você olha.
func _ao_abrir() -> void:
	if lado == "mesa":
		if sim.noite > 1:
			_ja("foto%d" % sim.noite)
		return
	if sim.guarita.portao_marcas:
		_ja("maozinhas")
	if _mao:
		_ja("mao")
	_poe_ela(sim.cerco.passo)
	_andando = false
	_vidro = 1.0 if fixas.has("rosto") else 0.0
	_boca = 0.0
	for k in fixas:
		_ja(k)


func _ja(k: String) -> void:
	if _cam.has(k):
		_cam[k].a = 1.0
		_cam[k].no.modulate.a = 1.0


## Ela mudou de lugar. Ninguém vê andar: o poste falha, e quando a luz volta ela já está lá.
func ela_andou() -> void:
	if lado != "janela" or _andando:
		return
	_andando = true
	var manso: bool = Settings.pega("sem_piscar")
	Sfx.toca("lampada", 0.35, 0.8)
	var tw := create_tween()
	tw.tween_property(self, "_rua", 0.0, 0.9 if manso else 0.24)
	tw.tween_interval(0.35)
	tw.tween_callback(func(): _poe_ela(sim.cerco.passo if lado == "janela" else 0))
	tw.tween_interval(0.15)
	tw.tween_property(self, "_rua", 1.0, 1.1 if manso else 0.45)
	tw.tween_callback(func():
		_andando = false
		if lado == "janela" and sim.cerco.passo != _onde:            # andou de novo enquanto a luz falhava
			ela_andou())


func _poe_ela(p: int) -> void:
	_onde = p
	_suave = 0.0


## Ela do lado de fora: uma pessoa parada, com a rua aparecendo através do corpo. No último passo a boca vai abrindo com o tempo que resta.
## No apagão comprido ela vem encostar o rosto: apaga de onde estava, surge no vidro de boca fechada, e só depois a boca vai abrindo.
func _desenha_ela(dt: float) -> void:
	var cola: bool = fixas.has("rosto")
	_vidro = move_toward(_vidro, 1.0 if cola else 0.0, dt / (4.0 if cola else 1.6))
	_boca = _boca + dt if _vidro >= 1.0 else (0.0 if cola or _vidro <= 0.0 else _boca)
	var p := Cerco.VIDRO if _vidro > 0.35 else _onde
	var ha: float = 1.0 if _onde == Cerco.VIDRO else (smoothstep(0.35, 1.0, _vidro) if _vidro > 0.35 else 1.0 - smoothstep(0.0, 0.35, _vidro))
	for v in _vultos:
		v.visible = false
	var no_vidro := lado == "janela" and p == Cerco.VIDRO
	var z := move_toward(_inclina, 1.0 if no_vidro else 0.0, dt / (26.0 if no_vidro else 3.0))      # você chega o rosto mais perto sem perceber
	if z != _inclina and lado == "janela":
		_inclina = z
		_arruma()
	if lado != "janela":
		_inclina = 0.0
	if lado != "janela" or p == 0:
		return
	_suave += dt
	var r := _ret_vivo()
	var tempo: float = clampf(sim.cerco.tempo / sim.cerco.limite, 0.0, 1.0) if p == Cerco.VIDRO else 0.0
	var abre_ := maxf(smoothstep(1.5, 11.0, _boca), smoothstep(0.42, 0.62, tempo)) if p == Cerco.VIDRO else 0.0
	var tapa: float = _cam.bandido.no.modulate.a if _cam.has("bandido") and p < Cerco.VIDRO else 0.0           # o bandido está colado no vidro: ela fica atrás dele
	var onde: Dictionary = dados.get("janela", {}).get("camadas", {})
	var cresce := 1.0 + (0.0 if p == Cerco.VIDRO else 0.018 * smoothstep(0.0, 9.0, _suave))                    # parada, mas nunca do mesmo tamanho
	for i in 2:
		var nome: String = ELA[p - 1] if i == 0 else BOCA
		var f := 1.0 - smoothstep(0.55, 1.0, abre_) if i == 0 else smoothstep(0.0, 0.60, abre_)
		if f <= 0.01 or not onde.has(nome):
			continue
		var v := _vultos[i]
		if v.texture == null or v.get_meta("nome", "") != nome:
			v.texture = _tex("janela_" + nome)
			v.set_meta("nome", nome)
		v.visible = v.texture != null
		var q: Array = onde[nome]
		var u := Vector2(q[2] - q[0], q[3] - q[1]) * r.size
		v.size = u * cresce
		v.position = r.position + Vector2(q[0], q[1]) * r.size - Vector2(u.x * (cresce - 1.0) / 2.0, u.y * (cresce - 1.0))
		v.modulate.a = f * ha * (1.0 - tapa) * (0.93 + 0.07 * sin(_t * 0.9)) * smoothstep(0.0, 0.5, _rua)      # a transparência respira


## O poste apaga. Quando volta, quem batia no vidro não está mais lá: ficou a marca da mão.
func leva(k: String) -> void:
	var manso: bool = Settings.pega("sem_piscar")
	Sfx.toca("lampada", 0.45, 0.8)
	var tw := create_tween()
	tw.tween_property(self, "_rua", 0.0, 0.7 if manso else 0.24)
	tw.tween_interval(0.2)
	tw.tween_callback(func():
		camada(k, 0.0)
		camada("mao", 1.0)
		if _cam.has(k):
			_cam[k].no.modulate.a = 0.0
		if lado == "janela":
			_ja("mao"))
	tw.tween_interval(1.1)
	tw.tween_property(self, "_rua", 1.0, 0.9 if manso else 0.45)


func fecha() -> void:
	visible = false
	lado = ""
	_larga()
	_fecha_painel()
	quadro.visible = false
	interfone.fecha()


func _tex(n: String) -> Texture2D:
	var p := ARTE + n + ".webp"
	return load(p) if ResourceLoader.exists(p) else null


const NOMES := {"radio": "som", "telefone": "telefone", "interfone": "ir", "manual": "imagem", "pasta": "foto", "quadro": "luz", "monitor": "olho"}


func _ponto(k: String, uv: Array) -> void:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(150, 130)
	for e in ["normal", "hover", "pressed"]:
		b.add_theme_stylebox_override(e, StyleBoxEmpty.new())
	var et := Tema.rotulo(tr("G_" + k.to_upper()), 30, Tema.CLARO, "uib")
	var cx := PanelContainer.new()
	cx.add_theme_stylebox_override("panel", Tema.caixa(Color(0, 0, 0, 0.62), Color(1, 1, 1, 0.22), 24, 2, 0))
	cx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mg := MarginContainer.new()
	mg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for q in ["left", "right"]:
		mg.add_theme_constant_override("margin_" + q, 24)
	for q in ["top", "bottom"]:
		mg.add_theme_constant_override("margin_" + q, 9)
	mg.add_child(et)
	cx.add_child(mg)
	b.add_child(cx)
	b.pressed.connect(func(): Sfx.toca("clique", 0.4); toca(k))
	add_child(b)
	if k == "monitor":                                          # o próprio posto é o botão, sem etiqueta
		cx.visible = false
	_pts[k] = {"no": b, "uv": uv, "cx": cx, "et": et}


func _ret_img() -> Rect2:
	var k := maxf(size.x / VISTA.x, size.y / VISTA.y)
	var r := Rect2((size - VISTA * k) / 2, VISTA * k)
	if _inclina > 0.0 and lado == "janela":
		var z := 1.0 + 0.16 * smoothstep(0.0, 1.0, _inclina)
		var foco := r.position + ROSTO * r.size
		return Rect2(foco - ROSTO * r.size * z, r.size * z)
	if _entra >= 1.0 or not dados.get("mesa", {}).has("tela"):
		return r
	var f := 1.0 - pow(1.0 - _entra, 3.0)                          # a tela grande encolhe do tamanho que tinha até o lugar dela na mesa
	var tl: Array = dados.mesa.tela
	var cr := posto.ret(posto.tela)
	var k0: float = cr.size.x / ((tl[2] - tl[0]) * r.size.x)
	var kf := exp(lerpf(log(k0), 0.0, f))
	var meio := Vector2(tl[0] + tl[2], tl[1] + tl[3]) / 2 * r.size
	var u: float = (kf - k0) / (1.0 - k0) if absf(1.0 - k0) > 0.001 else f
	return Rect2(cr.get_center().lerp(r.position + meio, u) - meio * kf, r.size * kf)


func _arruma() -> void:
	var rp := _ret_img()                                           # os botões não correm com a vista: aparecem no lugar
	var r := _ret_vivo()
	if _gira < 1.0:
		var f := smoothstep(0.0, 1.0, _gira)
		if _sai != null:
			_sai.position.x = -_giro * _corre() * f
		var qx := r.position.x if _giro > 0.0 else r.end.x          # onde um lado encosta no outro
		_quina.visible = true
		_quina.size = Vector2(size.x * 0.34, size.y)
		_quina.position = Vector2(qx - _quina.size.x / 2.0, 0.0)
		_quina.modulate.a = smoothstep(0.0, 0.18, f) * (1.0 - smoothstep(0.82, 1.0, f))
	_img.position = r.position
	_img.size = r.size
	_chuva.position = r.position
	_chuva.size = r.size
	for k in _cam:
		var q: Array = _cam[k].ret
		_cam[k].no.position = r.position + Vector2(q[0], q[1]) * r.size
		_cam[k].no.size = Vector2(q[2] - q[0], q[3] - q[1]) * r.size
	for k in _pts:
		var b: Button = _pts[k].no
		if k == "monitor":
			var u := _posto_na_mesa()
			b.position = rp.position + u.position * rp.size
			b.size = u.size * rp.size
			continue
		b.size = b.custom_minimum_size
		_pts[k].cx.reset_size()
		var p := rp.position + Vector2(_pts[k].uv[0], _pts[k].uv[1]) * rp.size
		b.position = (p - b.size / 2).clamp(Vector2(24, 50), size - b.size - Vector2(24, 24 + PE))
		var cx: Control = _pts[k].cx
		cx.position = (b.size - cx.size) / 2
		cx.position.x = clampf(cx.position.x, 16.0 - b.position.x, size.x - 16.0 - cx.size.x - b.position.x)      # etiqueta mais larga que o alvo, na beira da tela
	var s := Tema.seguro(self)
	_voltar.position = Vector2((size.x - _voltar.size.x) / 2 if lado != "janela" else size.x - s.z - _voltar.size.x, size.y - 136 - PE)      # na janela, ela fica inteira à vista
	_lado_bt.position = Vector2(size.x - s.z - 200 if lado != "janela" else s.x, size.y - 172 - PE)
	_grava.position = Vector2((size.x - 620) / 2, size.y - 286 - PE)
	var pf: Array = dados.get("mesa", {}).get("tela", [])
	_tela_viva.visible = lado == "mesa" and pf.size() == 4
	if _tela_viva.visible:
		_tela_viva.position = r.position + Vector2(pf[0], pf[1]) * r.size
		_tela_viva.size = Vector2(pf[2] - pf[0], pf[3] - pf[1]) * r.size
	var mn: Array = dados.get("mesa", {}).get("minis", [])
	for i in Posto.ORDEM.size():
		var q: TextureRect = _telinhas[Posto.ORDEM[i]]
		q.visible = lado == "mesa" and i < mn.size() and posto != null and posto.minis.has(Posto.ORDEM[i])
		if q.visible:
			q.position = r.position + Vector2(mn[i][0], mn[i][1]) * r.size
			q.size = Vector2(mn[i][2] - mn[i][0], mn[i][3] - mn[i][1]) * r.size


## O posto inteiro, na imagem da mesa: tocar nele é voltar às câmeras.
func _posto_na_mesa() -> Rect2:
	var m: Dictionary = dados.get("mesa", {})
	var u := Rect2(0.38, 0.52, 0.24, 0.30)
	for q in m.get("minis", []) + [m.get("tela", [0.4, 0.55, 0.6, 0.8])]:
		u = u.merge(Rect2(q[0], q[1], q[2] - q[0], q[3] - q[1]))
	return u.grow(0.01)


## A lâmpada da guarita (0 a 1): falha com ela chegando, apaga na queda de luz.
static func lampada(s: NightSim, sem: float, t: float, g: float) -> float:
	if s.guarita.queda or sem > 0.0:
		return 0.0
	if g > 0.45 and not Settings.pega("sem_piscar"):
		return 1.0 - 0.55 * g * smoothstep(0.35, 0.6, sin(t * 11.0) * sin(t * 6.1) * sin(t * 2.3))
	return 1.0


## Quanto resta de cor aqui dentro: some com ela chegando.
static func cor(s: NightSim, g: float) -> float:
	var c := (1.0 - smoothstep(0.42, 0.92, g)) if DB.dados.jogo.get("cor_guarita", true) else 0.0
	return minf(c, 0.35) if s.guarita.queda else c


## O que cada objeto da mesa faz.
func toca(k: String) -> void:
	match k:
		"radio": sim.guarita.liga_radio(sim, not sim.guarita.radio)
		"telefone":
			if not sim.guarita.toque.is_empty():
				sim.guarita.atende(sim)
			else:
				Sfx.toca("telefone_gancho", 0.5)
		"interfone":
			if not sim.guarita.visita.is_empty():
				interfone.abre(sim)
			else:
				Sfx.toca("interfone_clique", 0.5)
		"manual":
			_fecha_painel()
			Sfx.toca("papel", 0.8)
			var m := ManualUI.novo(sim.noite, sim.db, sim)
			m.fechou.connect(_fecha_painel)
			painel = m
			add_child(m)
		"pasta": abre_foto()
		"quadro":
			Sfx.toca("quadro_abre", 0.7)
			quadro.visible = true
		"monitor": voltou.emit()


func abre_foto() -> void:
	_fecha_painel()
	Sfx.toca("papel", 0.8)
	var p := Control.new()
	Tema.cheio(p)
	var v := ColorRect.new()
	v.color = Color(0, 0, 0, 0.82)
	Tema.cheio(v)
	p.add_child(v)
	foto = VisorFoto.new()
	foto.noite = sim.noite
	foto.pode_registrar = not Profile.tem("evidencias", "E12")
	foto.registrou.connect(func(): registrou_foto.emit())
	p.add_child(foto)
	foto.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	foto.offset_left = 220
	foto.offset_right = -220
	foto.offset_top = 30
	foto.offset_bottom = -30
	var b := Tema.coluna(18, [BotaoIc.novo("zoom", tr("B_ZOOM"), Vector2(160, 140), foto.amplia), BotaoIc.novo("virar", tr("B_VIRAR"), Vector2(160, 140), foto.vira)])
	p.add_child(b)
	b.position = Vector2(30, 40)
	var x := BotaoIc.novo("x", "", Vector2(140, 120), _fecha_painel)
	p.add_child(x)
	Tema.canto(x, Vector2(140, 120), Vector2(30, 40))
	painel = p
	add_child(p)


func _fecha_painel() -> void:
	if painel != null:
		painel.queue_free()
		painel = null
		foto = null


func tem_painel() -> bool:
	return painel != null or quadro.visible or interfone.visible


func fecha_painel() -> void:
	_fecha_painel()
	quadro.visible = false
	interfone.fecha()


## O que está chamando na mesa: a chave do rótulo, ou "" se nada chama.
static func chama(s: NightSim) -> String:
	if s.guarita.queda:
		return "G_QUADRO"
	if not s.guarita.visita.is_empty():
		return "G_INTERFONE"
	return "G_TELEFONE" if not s.guarita.toque.is_empty() else ""


## O que aparece no vidro. alvo 0 a 1, tempo em segundos.
func camada(k: String, alvo: float) -> void:
	if k == "mao" and alvo > 0.0:
		_mao = true
	elif alvo > 0.0:
		fixas[k] = true
	else:
		fixas.erase(k)
	if _cam.has(k):
		_cam[k].a = alvo


func _process(dt: float) -> void:
	sem_lampada = maxf(0.0, sem_lampada - dt)
	if not visible or sim == null:
		return
	_t += dt
	var passo := minf(dt, 0.034)                                     # um quadro atrasado não faz a vista pular
	if _entra < 1.0:
		_entra = minf(1.0, _entra + passo / 0.36)
		_arruma()
	if _gira < 1.0:
		_gira = minf(1.0, _gira + passo / 0.44)
		if _gira >= 1.0:
			_larga()
		_arruma()
	var g: float = sim.cerco.valor() / 100.0
	_pisca = move_toward(_pisca, 0.0 if sim.t_escolha < INF and lado == "janela" else lampada(sim, sem_lampada, _t, g), dt * 9.0)
	var tinta := cor(sim, g)
	for m in [_mat] + _cam.values().map(func(c): return c.no.material) + _vultos.map(func(v): return v.material):
		m.set_shader_parameter("lampada", _pisca)
		m.set_shader_parameter("rua", _rua)
		m.set_shader_parameter("cor", tinta)
		m.set_shader_parameter("t", _t)
	_desenha_ela(dt)
	if _chuva.visible:
		var molhado := clampf(1.0 - sim.t / maxf(1.0, sim.hora_s("03:30")), 0.0, 1.0) if sim.noite == 1 else 0.0
		for p in [["lampada", _pisca * _rua], ["cor", tinta], ["t", _t], ["gotas", molhado]]:
			_chuva.material.set_shader_parameter(p[0], p[1])
	for k in _cam:
		_cam[k].no.modulate.a = move_toward(_cam[k].no.modulate.a, _cam[k].a, dt * 2.2)
	if _tela_viva.visible:
		_tela_viva.texture = mon.textura() if mon != null else null
		_tela_viva.material.set_shader_parameter("liga", 0.0 if sim.guarita.queda or _tela_viva.texture == null else 1.0)
		_tela_viva.material.set_shader_parameter("chiado", 0.0 if sim.sinal(sim.camera) and not Video.simples() else 1.0)      # no jeito simples não há imagem para repetir aqui: chiado
		_tela_viva.material.set_shader_parameter("t", _t)
		for c in _telinhas:
			if _telinhas[c].visible:
				_telinhas[c].texture = posto.minis[c].textura()
				for q in [["liga", 0.0 if sim.guarita.queda else 1.0], ["chiado", 0.0 if sim.sinal(c) and not Video.simples() else 1.0], ["t", _t]]:
					_telinhas[c].material.set_shader_parameter(q[0], q[1])
	_lado_bt.aceso = lado == "janela" and chama(sim) != "" and (Settings.pega("sem_piscar") or fmod(_t, 0.9) < 0.5)
	for k in _pts:
		var liga: bool = (k == "telefone" and not sim.guarita.toque.is_empty()) or (k == "interfone" and not sim.guarita.visita.is_empty()) or (k == "quadro" and (sim.guarita.queda or (sim.t_escolha < INF and sim.tem_doze))) or (k == "radio" and sim.guarita.voz_ativa())
		var p := 0.5 + 0.5 * sin(_t * 7.0)
		_pts[k].cx.modulate = Color(1, 1, 1, 0.82) if not liga else Color(1, 1, 1).lerp(Color(1.7, 1.7, 1.7), p)
		_pts[k].cx.modulate.a *= smoothstep(0.55, 1.0, minf(_entra, _gira))
		if k == "radio":
			_pts[k].et.text = tr("RADIO_LIGADO") if sim.guarita.radio else tr("RADIO_DESLIGADO")
	_grava.visible = lado == "mesa" and sim.guarita.voz_ativa() and sim.guarita.voz.get("evidencia", "") != "" and not Profile.tem("evidencias", sim.guarita.voz.evidencia)
	if _grava.visible:
		if _grava.preso and sim.guarita.gravando <= 0.0:
			sim.guarita.gravando = 0.01
		elif not _grava.preso:
			sim.guarita.gravando = 0.0
	if interfone.visible and sim.guarita.visita.is_empty():
		interfone.fecha()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_toque0 = e.position
		else:
			var d: Vector2 = e.position - _toque0
			if d.y < -140 and absf(d.y) > absf(d.x):
				voltou.emit()
			elif absf(d.x) > 140:
				(quer_janela if lado == "mesa" else quer_mesa).emit()
