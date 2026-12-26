extends Node
## O jeito normal e o jeito simples de desenhar a câmera contam a mesma coisa? E as provas que escolhem entre eles acertam?
## Precisa de tela: xvfb-run -a -s "-screen 0 1280x720x24" engine/godot --path project --rendering-driver opengl3 --audio-driver Dummy res://tests/video_test.tscn [-- saida=/pasta]

var falhas := 0
var a := {}


func _ready() -> void:
	for x in OS.get_cmdline_user_args():
		a[x.get_slice("=", 0)] = x.get_slice("=", 1)
	get_window().size = Vector2i(1280, 720)
	_medidas()
	await _vidro()
	await _abertura()
	var feitos: Array = DB.dados.ordem.filter(func(c): return Placas.existe(c))
	for id in feitos:
		await _compara(id, 1, {"anoms": []}, "vazia", 0.05)
	await _compara("corredor", 3, {"anoms": [], "ir": true}, "infravermelho", 0.06)
	for id in ["cozinha", "corredor", "vo", "davi"]:
		var q: Array = DB.dados.anomalias.filter(func(d): return d.comodo == id and d.grav == "O" and Placas.abre(id).tem(d.id, 1) and d.noites.has(1.0))
		if not q.is_empty():
			await _compara(id, 1, {"anoms": [{"id": q[0].id, "t": 30.0}]}, q[0].id, 0.05, true)
	await _compara("sala", 1, {"anoms": [], "atores": [{"fig": "lavador1", "n": 1, "x": 1.9, "y": 2.0, "z": 0.0, "rz": 200.0, "olha": 1.0}]}, "com um Lavador", 0.05, true)
	await _compara("sala", 3, {"anoms": [{"id": "int_gira", "t": 30.0}], "t_camera": 30.0}, "a câmera virada", 0.05)
	await _engasgo()
	await _na_tela()
	print("VIDEO: %d falhas" % falhas)
	get_tree().quit(1 if falhas > 0 else 0)


func _medidas() -> void:
	var preto := Image.create(64, 36, false, Image.FORMAT_RGB8)
	_ve("imagem preta é recusada", not Video.saiu(Video.mede(preto.duplicate())))
	var cinza := preto.duplicate()
	cinza.fill(Color(0.06, 0.06, 0.06))
	_ve("cinza chapado é recusado", not Video.saiu(Video.mede(cinza)))
	var x := Image.create(64, 36, false, Image.FORMAT_RGB8)
	var y := Image.create(64, 36, false, Image.FORMAT_RGB8)
	for j in 36:
		for i in 64:
			var v := fposmod(sin(i * 0.21 + j * 0.37) * 43.7, 1.0)
			x.set_pixel(i, j, Color(v, v, v))
			y.set_pixel(i, j, Color(v * 0.4 + 0.1, 0, 0))
	_ve("a mesma imagem mais escura ainda é parecida (%.2f)" % Video.parecido(x, y), Video.parecido(x, y) > 0.95)
	_ve("uma chapada não se parece com nada (%.2f)" % Video.parecido(x, cinza), Video.parecido(x, cinza) < 0.1)


## Atrás da câmera que não foi desenhada fica o vidro do monitor apagado, com um reflexo: ele não pode passar por nenhuma das câmeras em que a prova na tela roda.
func _vidro() -> void:
	var vidro: Image = (load("res://assets/guarita/monitor.webp") as Texture2D).get_image()
	vidro.decompress()
	vidro = vidro.get_region(Rect2i(Vector2i(Vector2(vidro.get_size()) * Vector2(0.33, 0.33)), Vector2i(Vector2(vidro.get_size()) * Vector2(0.34, 0.26))))
	var notas := {}
	for c in DB.dados.ordem.filter(func(x): return Placas.existe(x) and not x in ["guarita", "porao"]):      # guarita e porão ficam fora da prova: o vidro se parece com elas (tela_jogo.gd)
		for n in [1, 3]:
			var mon := _mon(c, n, "sub")
			mon.atualiza({"anoms": []})
			var i := await _foto(mon)
			notas["%s %d" % [c, n]] = snappedf(Video.parecido(vidro, i.get_region(Rect2i(256, 144, 768, 432))), 0.01)
			mon.queue_free()
			await get_tree().process_frame
	_ve("o reflexo no vidro do monitor apagado não passa por câmera: %s" % [notas], notas.values().max() < Video.PARECIDO)


## A prova da abertura, inteira.
func _abertura() -> void:
	Video.modo = ""
	Video.relatorio = {}
	var v := Video.new()
	add_child(v)
	await v.tree_exited
	_ve("a prova da abertura vê a câmera: %s" % Video.relatorio, Video.modo == "sub" and Video.saiu(Video.relatorio.filtro) and Video.saiu(Video.relatorio.cena))


func _mon(id: String, noite: int, modo: String) -> MonitorCam:
	Video.modo = modo
	var mon := MonitorCam.new()
	mon.noite = noite
	mon.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(mon)
	mon.grao_x = 0.0
	mon.mostra(id, false)
	return mon


func _compara(id: String, noite: int, estado: Dictionary, nome: String, tol: float, muda := false) -> void:
	var f := {}
	for modo in ["sub", "simples"]:
		var mon := _mon(id, noite, modo)
		if muda:
			mon.atualiza({"anoms": []})
			f[modo + "0"] = await _foto(mon)
		mon.atualiza(estado)
		f[modo] = await _foto(mon)
		if a.has("saida"):
			f[modo].save_png(a.saida.path_join("%s_%s_%s.png" % [id, nome.validate_filename().replace(" ", "_"), modo]))
		mon.queue_free()
		await get_tree().process_frame
	var dif := _dif(f.sub, f.simples)
	_ve("%s, noite %d, %s: os dois jeitos aparecem e dão quase a mesma imagem (diferença %.3f)" % [id, noite, nome, dif], Video.saiu(Video.mede(f.sub.duplicate())) and Video.saiu(Video.mede(f.simples.duplicate())) and dif < tol)
	if muda:
		var ds := _dif(f.sub0, f.sub)
		var dd := _dif(f.simples0, f.simples)
		_ve("%s, %s: no jeito simples a mudança também se vê (%.4f; no normal, %.4f)" % [id, nome, dd, ds], dd > ds * 0.45)


## O engasgo da fita, que denuncia os fantasmas, também existe no jeito simples; e a força de cada recorte chega junto com a imagem dele.
func _engasgo() -> void:
	var mon := _mon("cozinha", 1, "simples")
	mon.atualiza({"anoms": []})
	await _foto(mon)
	var parada: float = mon._s._base.material.get_shader_parameter("jeito").z
	mon.atualiza({"anoms": [], "falha": 0.45})
	await _foto(mon)
	var forte: float = mon._s._base.material.get_shader_parameter("jeito").z
	_ve("no jeito simples a fita também engasga (%.2f, parada %.2f)" % [forte, parada], forte > 0.25 and parada < 0.01)
	var errados := 0
	for k in 40:                                                    # a louça no ar troca de imagem o tempo todo
		mon.atualiza({"anoms": [{"id": "coz_pratos_voam", "t": 5.0 + 0.1 * k}]})
		mon.redesenha()
		await RenderingServer.frame_post_draw
		for c in mon._s._recs:
			var j: Vector4 = c.material.get_shader_parameter("jeito") if c.visible else Vector4.ZERO
			errados += 1 if c.visible and Vector2(j.x, j.y).distance_to(c.get_meta("jeito")) > 0.001 else 0
	_ve("nenhum recorte sai com a força do quadro anterior (%d em 40)" % errados, errados == 0)
	mon.queue_free()
	await get_tree().process_frame


## Com a câmera na tela: a que aparece passa; a que não aparece (só o vidro atrás) troca o jeito, e a troca vale na hora.
func _na_tela() -> void:
	var antes: bool = Settings.pega("video_compativel")
	var tela := get_viewport().get_visible_rect()
	Profile.d.opcoes.video_compativel = false
	var mon := _mon("cozinha", 1, "sub")
	mon.atualiza({"anoms": []})
	await _foto(mon)
	Video.relatorio.erase("na_tela")
	await Video.confere_na_tela(mon, tela)
	_ve("câmera na tela é reconhecida: %s" % [Video.relatorio.get("na_tela")], Video.relatorio.has("na_tela") and not Video.simples())
	for z in [[2.0, Vector2(0.4, 0.55)], [3.0, Vector2(0.7, 0.4)]]:      # com a câmera ampliada também
		mon.zoom = z[0]
		mon.centro = z[1]
		await _foto(mon)
		Video.relatorio.erase("na_tela")
		await Video.confere_na_tela(mon, tela)
		_ve("e ampliada %d vezes também: %s" % [z[0], Video.relatorio.get("na_tela")], Video.relatorio.has("na_tela") and not Video.simples())
	mon.zoom = 1.0
	mon.centro = Vector2(0.5, 0.5)
	var tampa := TextureRect.new()                                  # o filtro que não foi desenhado: fica à vista o monitor apagado
	tampa.texture = load("res://assets/guarita/monitor.webp")
	tampa.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tampa.size = tela.size / Vector2(0.34, 0.26)                     # o vidro do monitor desligado, do tamanho da tela
	tampa.position = -tampa.size * 0.33
	add_child(tampa)
	for some in [true, false]:                                      # com o jeito simples a câmera aparece (o vidro some); e depois o pior caso: nem assim
		tampa.visible = true
		var troca := func(k: String): tampa.visible = not (k == "video_compativel" and some)
		Settings.mudou.connect(troca)
		Video.relatorio.erase("na_tela")
		Video.relatorio.erase("depois")
		Video._tentou = 0
		for i in 3:
			Video._espera = 0
			await _foto(mon)
			await Video.confere_na_tela(mon, tela)
		Settings.mudou.disconnect(troca)
		_ve("câmera que não aparece troca de jeito: %s" % [Video.relatorio.get("na_tela")], Video.simples() and mon._s != null and mon._vp == null)
		_ve("e a segunda conferência %s: %s" % ["vê que apareceu" if some else "vê que nem assim", Video.relatorio.get("depois")], Video.relatorio.has("depois") and Video.falhou == (not some))
		if some:
			Settings.poe("video_compativel", false)
	Video.falhou = false
	tampa.queue_free()
	var i := await _foto(mon)
	_ve("e passa a aparecer", Video.saiu(Video.mede(i)))
	Settings.poe("video_compativel", false)
	_ve("desligar a opção devolve o jeito normal na hora", mon._s == null and mon._vp != null)
	i = await _foto(mon)
	_ve("e ela continua aparecendo", Video.saiu(Video.mede(i)))
	mon.modulate = Color.BLACK
	i = await _foto(mon)
	_ve("escurecer a câmera funciona (%s)" % [Video.mede(i.duplicate())], Video.mede(i)[0] < 0.02)
	Profile.d.opcoes.video_compativel = antes
	mon.queue_free()


func _foto(mon: MonitorCam) -> Image:
	mon.redesenha()
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	return get_viewport().get_texture().get_image()


func _dif(x: Image, y: Image) -> float:
	x = x.duplicate()
	y = y.duplicate()
	for i in [x, y]:
		i.convert(Image.FORMAT_RGB8)
		i.resize(160, 90, Image.INTERPOLATE_TRILINEAR)
	var s := 0.0
	for j in 90:
		for i in 160:
			s += absf(x.get_pixel(i, j).r - y.get_pixel(i, j).r)
	return s / (160.0 * 90.0)


func _ve(o_que: String, bom: bool) -> void:
	print(("  ok     " if bom else "  FALHOU ") + o_que)
	falhas += 0 if bom else 1
