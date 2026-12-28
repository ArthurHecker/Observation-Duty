class_name Video
extends Node
## Ao abrir o jogo, desenha uma câmera de prova do mesmo jeito que as câmeras do jogo, com o filtro do gravador e tudo, e confere se ela saiu.
## Se sair preta (acontece em algumas placas de vídeo de celular), as câmeras passam para o jeito simples (cam_simples.gd).
## O resultado fica em "relatorio"; na prévia web ele vai junto com o nome da placa de vídeo para o próprio servidor da prévia.

const CLARO := 0.05                          # média e contraste mínimos de uma câmera de verdade; a que não saiu é um preto ou um cinza só
const CONTRASTE := 0.07
const PARECIDO := 0.40                       # na tela: o quanto o que aparece tem de acompanhar o desenho da câmera (1 = igual)
## Aparições que o jeito simples não sabe mostrar: não entram no sorteio.
static func nao_mostra() -> Array:
	return ["int_rosto_lente"] + DB.dados.por_id.keys().filter(func(k): return DB.dados.por_id[k].get("ferramenta", "") == "term")


static var modo := ""                        # "" ainda não se sabe | "sub" (normal) | "simples"
static var relatorio := {}
static var falhou := false                   # nem o jeito simples apareceu
static var _tentou := 0
static var _espera := 0
static var _vendo := false


static func simples() -> bool:
	return modo == "simples" or bool(Settings.pega("video_compativel"))


## O aparelho consegue desenhar numa imagem à parte? É assim que se faz quem anda pela câmera: sem isso, o cômodo aparece, mas sem gente.
static func tem_imagem() -> bool:
	return float(relatorio.get("cor", 1.0)) > 0.3


func _ready() -> void:
	if DisplayServer.get_name() == "headless":
		modo = "sub"
		queue_free()
		return
	var cor := _imagem(Vector2i(16, 16))                          # a imagem à parte, sem nada de especial dentro
	var c := ColorRect.new()
	c.size = cor.size
	c.color = Color(0.5, 0.5, 0.5)
	cor.add_child(c)
	var caixa := _imagem(MonitorCam.TAM)                          # e uma câmera inteira, como o jogador vê
	var mon := MonitorCam.new()
	mon.sempre_sub = true
	mon.size = Vector2(MonitorCam.TAM)
	caixa.add_child(mon)
	mon.mostra("vo", false)
	mon.atualiza({"anoms": []})
	await _quadros(3)
	var img := cor.get_texture().get_image()
	relatorio["cor"] = -1.0 if img == null or img.is_empty() else snappedf(img.get_pixel(8, 8).r, 0.001)
	relatorio["cena"] = mede(mon.retrato())
	relatorio["filtro"] = mede(caixa.get_texture().get_image())
	modo = "sub" if mon.placa == null or (saiu(relatorio.cena) and saiu(relatorio.filtro)) else "simples"
	if modo == "simples":
		mon.sempre_sub = false
		mon.refaz()
		await _quadros(3)
		relatorio["simples"] = mede(caixa.get_texture().get_image())
		falhou = tem_imagem() and not saiu(relatorio.simples)
	relatorio["modo"] = modo
	if modo == "simples":
		modo = "sub"
		Settings.poe("video_compativel", true)                     # a chave das opções mostra a verdade, e desligar volta ao normal na hora
	relatorio["toque"] = DisplayServer.is_touchscreen_available()
	relatorio["tela"] = "%dx%d" % [get_window().size.x, get_window().size.y]
	conta("abriu", relatorio)
	queue_free()


func _imagem(tam: Vector2i) -> SubViewport:
	var v := SubViewport.new()
	v.size = tam
	v.disable_3d = true
	v.transparent_bg = true
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(v)
	return v


func _quadros(n: int) -> void:
	for i in n:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw


## Só na prévia web: a página (deploy/web/head.html) junta o nome da placa de vídeo e guarda no servidor da prévia. No jogo publicado, não existe.
static func conta(o_que: String, d: Dictionary) -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.eval("window.conta&&window.conta(%s,%s)" % [JSON.stringify(o_que), JSON.stringify(d)])


## [claridade média, contraste] de uma imagem, sem contar o grão.
static func mede(img: Image) -> Array:
	if img == null or img.is_empty():
		return [-1.0, 0.0]
	img.clear_mipmaps()
	img.convert(Image.FORMAT_RGB8)
	while img.get_width() > 40:
		img.shrink_x2()
	var s := 0.0
	var a := 1.0
	var b := 0.0
	for y in img.get_height():
		for x in img.get_width():
			var v := img.get_pixel(x, y).r
			s += v
			a = minf(a, v)
			b = maxf(b, v)
	return [snappedf(s / (img.get_width() * img.get_height()), 0.001), snappedf(b - a, 0.001)]


static func saiu(m: Array) -> bool:
	return m[0] >= CLARO and m[1] >= CONTRASTE


## O quanto duas imagens mudam juntas, de -1 a 1, sem ligar para claridade nem contraste. Uma chapada não se parece com nada.
static func parecido(a: Image, b: Image) -> float:
	if a == null or b == null or a.is_empty() or b.is_empty():
		return 0.0
	var v := []
	for i: Image in [a.duplicate(), b.duplicate()]:
		i.clear_mipmaps()
		i.convert(Image.FORMAT_RGB8)
		i.resize(32, 18, Image.INTERPOLATE_TRILINEAR)
		var l := []
		var soma := 0.0
		for y in 18:
			for x in 32:
				l.append(i.get_pixel(x, y).r)
				soma += l[-1]
		v.append(l.map(func(x): return x - soma / l.size()))
	var ab := 0.0
	var aa := 0.0
	var bb := 0.0
	for k in v[0].size():
		ab += v[0][k] * v[1][k]
		aa += v[0][k] * v[0][k]
		bb += v[1][k] * v[1][k]
	return 0.0 if aa < 0.02 or bb < 0.02 else ab / sqrt(aa * bb)


## Uma vez por abertura do jogo, com a câmera na tela: ela está mesmo aparecendo? Atrás dela fica o desenho do monitor apagado, com um reflexo:
## não basta não ser preto, tem de ser parecido com a câmera. Três tentativas ruins seguidas, e todas as câmeras passam para o jeito simples.
static func confere_na_tela(mon: MonitorCam, onde: Rect2) -> void:
	if _vendo or relatorio.has("na_tela") or Time.get_ticks_msec() < _espera or DisplayServer.get_name() == "headless":
		return
	_vendo = true
	await RenderingServer.frame_post_draw
	_vendo = false
	if not is_instance_valid(mon) or not mon.is_visible_in_tree():
		return
	var img := mon.get_viewport().get_texture().get_image()
	var ret := mon.retrato()
	if img == null or img.is_empty():
		relatorio["na_tela"] = [-1.0, 0.0]                         # não dá para saber: fica como está
	else:
		var k := Vector2(img.get_size()) / mon.get_viewport().get_visible_rect().size
		var r := Rect2(onde.position + onde.size * 0.2, onde.size * 0.6)      # o miolo, sem os letreiros
		img = img.get_region(Rect2i(Vector2i(r.position * k), Vector2i(r.size * k)))
		var igual := 1.0
		var miolo: Image
		if ret != null and not ret.is_empty():                       # no jeito simples não há com o que comparar
			miolo = ret.get_region(Rect2i(Vector2i(Vector2(ret.get_size()) * 0.2), Vector2i(Vector2(ret.get_size()) * 0.6)))
			igual = parecido(img, miolo)
		if igual < PARECIDO:
			_tentou += 1
			_espera = Time.get_ticks_msec() + 2500
			if _tentou < 3:
				return
		relatorio["na_tela"] = mede(img) + [snappedf(igual, 0.01)]
		if igual < PARECIDO and not simples():
			relatorio["modo"] = "simples (trocado em jogo)"
			Settings.poe("video_compativel", true)                  # vale para todas as câmeras abertas, e para a próxima vez
			if saiu(mede(miolo.duplicate())):                          # sem um desenho bom para comparar, não dá para concluir nada
				await _confere_o_simples(mon, onde, miolo)
	conta("camera", relatorio)


## Trocou de jeito: e agora, ela apareceu? Se nem assim, o menu avisa e o relato conta.
static func _confere_o_simples(mon: MonitorCam, onde: Rect2, miolo: Image) -> void:
	var antes := [mon.comodo, mon.zoom, mon.centro]
	_vendo = true
	await (Engine.get_main_loop() as SceneTree).create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	_vendo = false
	if not is_instance_valid(mon) or not mon.is_visible_in_tree() or [mon.comodo, mon.zoom, mon.centro] != antes:
		return
	var img := mon.get_viewport().get_texture().get_image()
	if img == null or img.is_empty():
		return
	var k := Vector2(img.get_size()) / mon.get_viewport().get_visible_rect().size
	var r := Rect2(onde.position + onde.size * 0.2, onde.size * 0.6)
	var igual := parecido(img.get_region(Rect2i(Vector2i(r.position * k), Vector2i(r.size * k))), miolo)
	relatorio["depois"] = snappedf(igual, 0.01)
	falhou = igual < PARECIDO
