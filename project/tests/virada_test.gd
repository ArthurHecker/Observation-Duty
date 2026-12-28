extends Node
## Virar o celular: cada tela aberta deitada, posta em pé e deitada de novo tem de voltar exatamente ao que era; e, trocando de um formato para outro, tem de ficar igual a quem abriu direto nele.
## Vale também para o que abre por cima da noite: mesa, janela, mapa, manual, pausa. so=menu,jogo roda só essas telas.

const A := Vector2(2400, 1080)                 # celular deitado
const B := Vector2(1920, 1080)                 # monitor comum
const PE := Vector2(1920, 4266)                # o mesmo celular em pé
const CASOS := [["menu", {}], ["noites", {}], ["opcoes", {}], ["arquivo", {}], ["almoxarifado", {}], ["cobertura", {}], ["prologo", {}], ["dia", {"dia": 1}], ["laudo", {}], ["gameover", {"noite": 2, "hora": "03:41"}],
	["gameover", {"noite": 2, "hora": "03:41", "causa": "chamados"}], ["jogo", {"noite": 2, "semente": 5}]]
const LAUDO := {"noite": 2, "pesadelo": false, "cobertura": 0, "nota": {"letra": "B", "valor": 71, "total": 14, "resolvidas": 11, "erros": 2, "perto": 4}, "novas": [], "hora": "06:00", "faltam": 1, "onde": ["corredor"], "regras": 1, "guardadas": 1,
	"vales": {"turno": 42, "nota": 10, "regras": 6, "extra": 14, "total": 72}, "camera": "corredor", "laudos": [{"hora": "01:20", "comodo": "sala", "linha": "LAUDO_sala_tv", "ficou": 372.0, "visitas": 2, "lugar": "cortina", "tipo": "presenca"}]}
var ruins := 0
var raiz: Control


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func _ready() -> void:
	Profile.set_block_signals(true)
	raiz = Control.new()
	raiz.theme = Tema.pega()
	add_child(raiz)
	raiz.set_anchors_preset(Control.PRESET_TOP_LEFT)
	Router.raiz = raiz
	var so := []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for c in CASOS:
		if not so.is_empty() and not so.has(c[0]):
			continue
		var d: Dictionary = LAUDO if c[0] == "laudo" else c[1]
		if c[0] == "jogo":
			for p in ["monitor", "mapa", "alfinete", "mesa", "manual", "janela", "pausa"]:
				await _confere(c[0], d, p)
		else:
			await _confere(c[0], d, "")
	if so.is_empty() or so.has("gire"):
		await _gire()
	print("resultado: %d falha(s)" % ruins)
	Router.atual.queue_free()
	await get_tree().process_frame
	get_tree().quit(1 if ruins else 0)


func _q(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _abre(tela: String, d: Dictionary, painel: String, tam: Vector2) -> void:
	raiz.size = tam
	Profile.d = Profile._novo()
	Profile.d.merge({"noite": 3, "prologo": true, "tutorial": true, "aviso": true, "fichas": ["coz_geladeira"], "vales": 40}, true)
	await Router.vai(tela, d.duplicate(true), 0.0)
	while Router.atual.has_method("pronta") and not Router.atual.pronta():
		await get_tree().process_frame
	await _q(4)
	var j = Router.atual
	match painel:
		"mapa": j._abre_mapa(true)
		"alfinete": j.pin.arma(true)
		"mesa": j.vira("mesa")
		"manual": j.vira("mesa"); j.gua.toca("manual")
		"janela": j.vira("janela")
		"pausa": j._pausar(true)
	await _q(6)
	while painel in ["mesa", "manual", "janela"] and (j.gua._entra < 1.0 or j.gua._gira < 1.0):      # a virada da cadeira acaba primeiro
		await get_tree().process_frame
	await _q(2)


## Onde está cada coisa que se vê: {caminho: retângulo}. O que anda sozinho (relógio, chiado, créditos) fica de fora pela segunda medida.
func _mede(n: Node, m := {}, cam := "") -> Dictionary:
	var k := 0
	for f in n.get_children():
		k += 1
		if f is Control and f.visible and f.modulate.a > 0.0:
			var nome := "%s/%d:%s" % [cam, k, f.get_class()]
			if f is Button or f is Label or f is TextureRect or f is Panel or f is PanelContainer or f is ColorRect:
				m[nome + (" '%s'" % f.text.left(24) if f is Button or f is Label else "")] = f.get_global_rect()
			_mede(f, m, nome)
	return m


func _difere(a: Dictionary, b: Dictionary, treme: Dictionary) -> Array:
	var l := []
	for k in a:
		if treme.has(k):
			continue
		if not b.has(k):
			l.append(k + " sumiu")
		elif not (a[k].position.is_finite() and b[k].position.is_finite()) or a[k].position.distance_to(b[k].position) > 3.0 or a[k].size.distance_to(b[k].size) > 3.0:
			l.append("%s %s → %s" % [k, a[k], b[k]])
	return l


func _confere(tela: String, d: Dictionary, painel: String) -> void:
	var nome := tela + ("" if painel == "" else " · " + painel) + (" · " + String(d.causa) if d.has("causa") else "")
	await _abre(tela, d, painel, A)
	var j = Router.atual
	j.set_process(false)
	var a1 := _mede(j)
	await _q(3)
	var a2 := _mede(j)
	var treme := {}
	for k in a1:
		if not a2.has(k) or a2[k].position.distance_to(a1[k].position) > 0.5:
			treme[k] = true
	j.set_process(true)
	raiz.size = PE
	await _q(5)
	raiz.size = A
	await _q(8)
	j.set_process(false)
	var dif := _difere(a2, _mede(j), treme)
	ok(dif.is_empty(), "%s: virou para em pé e voltou, tudo no lugar (%d coisas) %s" % [nome, a2.size(), dif.slice(0, 5)])
	j.set_process(true)
	raiz.size = B
	await _q(8)
	j.set_process(false)
	var de_a := _mede(j)
	j.set_process(true)
	get_tree().paused = false
	await _abre(tela, d, painel, B)
	Router.atual.set_process(false)
	dif = _difere(_mede(Router.atual), de_a, treme)
	ok(dif.is_empty(), "%s: trocar de formato dá no mesmo que abrir nele %s" % [nome, dif.slice(0, 5)])
	get_tree().paused = false


## O celular girado no meio da noite: aparece "Vire o celular de lado", a noite pausa e, ao voltar, o aviso some. Ele ficava preso, porque pausava junto com o jogo.
func _gire() -> void:
	await _abre("jogo", {"noite": 2, "semente": 5}, "monitor", A)
	var j = Router.atual
	var g := Gire.new()
	raiz.add_child(g)
	get_window().size = Vector2i(844, 390)
	await _q(3)
	ok(not g.visible and not get_tree().paused, "deitado: sem aviso e sem pausa")
	for vez in 2:
		get_window().size = Vector2i(390, 844)
		await _q(3)
		ok(g.visible and get_tree().paused, "em pé: o aviso aparece e a noite pausa")
		get_window().size = Vector2i(844, 390)
		await _q(3)
		ok(not g.visible, "deitado de novo: o aviso some, mesmo com a noite pausada")
		ok(j._pausa.visible and get_tree().paused, "e fica o menu de pausa, para voltar quando quiser")
		j.volta()
		await _q(2)
		ok(not get_tree().paused, "voltar tira a pausa")
	g.queue_free()
