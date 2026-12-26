extends Node
## Abre todas as telas, nas duas línguas e em três formatos: sem erro, sem chave de texto crua, sem botão fora da tela, alvo de toque grande.
## so=0,2 roda só esses formatos (0: 16:9, 1: celular comprido, 2: tablet), para dividir o teste em partes.

var ruins := 0
var paineis := 0
var telas := 0
const CHEIO := {"noite": 3, "jogadas": 9, "melhor": {"1": {"v": 90, "l": "A"}}, "evidencias": ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E9", "E10", "E11", "E12"], "fichas": ["coz_geladeira"], "gente": ["NELSON_VIVO"],
	"finais": ["contaminado", "transferencia", "lavado", "olhos"], "prologo": true, "tutorial": true, "aviso": true, "opcoes": {"fps": true}}      # fps: a tela Noites abre com os atalhos de teste
const NOTA := {"letra": "B", "valor": 71, "total": 14, "resolvidas": 11, "erros": 2, "perto": 4}
const CASOS := [["aviso", {}], ["menu", {}], ["noites", {}], ["opcoes", {}], ["creditos", {}], ["arquivo", {}], ["prologo", {}], ["laudo", {"noite": 1, "nota": NOTA, "novas": ["E2"], "laudos": [{"hora": "00:12", "comodo": "cozinha", "linha": "LAUDO_coz_geladeira"}]}],
	["dia", {"dia": 1}], ["dia", {"dia": 2}], ["gameover", {"noite": 2, "hora": "03:41"}], ["gameover", {"noite": 1, "hora": "02:10", "causa": "encarou", "quem": "cor_vulto"}], ["gameover", {"noite": 3, "hora": "04:52", "causa": "encarou", "quem": "ela_anda"}], ["final", {"final": "transferencia"}], ["final", {"final": "lavado"}], ["final", {"final": "olhos"}], ["jogo", {"noite": 1, "semente": 3}], ["jogo", {"noite": 3, "semente": 3}], ["jogo", {"noite": 3, "semente": 3, "pesadelo": true}]]


func ok(c: bool, o_que: String) -> void:
	if not c:
		print("FALHA " + o_que)
		ruins += 1


func _ready() -> void:
	Profile.set_block_signals(true)
	var raiz := Control.new()
	raiz.theme = Tema.pega()
	add_child(raiz)
	Router.raiz = raiz
	var rx := RegEx.create_from_string("^[A-Z][A-Z0-9]*_[A-Za-z0-9_]+$")
	var tams := [Vector2(1920, 1080), Vector2(2400, 1080), Vector2(1920, 1440)]   # 16:9, celular comprido, tablet 4:3 (a tela lógica cresce, nunca encolhe)
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			var so := Array(x.trim_prefix("so=").split(","))
			tams = range(tams.size()).filter(func(i): return so.has(str(i))).map(func(i): return tams[i])
	for tam in tams:
		raiz.set_anchors_preset(Control.PRESET_TOP_LEFT)
		raiz.size = tam
		for lg in ["pt_BR", "en"]:
			TranslationServer.set_locale(lg)
			for cheio in [false, true]:
				Profile.d = Profile._novo()
				if cheio:
					Profile.d.merge(CHEIO.duplicate(true), true)
				for c in CASOS:
					if cheio and c[0] in ["aviso", "dia", "final", "gameover"]:
						continue
					await Router.vai(c[0], c[1].duplicate(true), 0.0)
					while Router.atual.has_method("pronta") and not Router.atual.pronta():
						await get_tree().process_frame
					for i in 6:
						await get_tree().process_frame
					var onde := "%s %s %dx%d%s" % [c[0], lg, tam.x, tam.y, " cheio" if cheio else ""]
					_olha(Router.atual, onde, rx, Rect2(Vector2(-2, -2), tam + Vector2(4, 4)))
					telas += 1
					if c[0] == "jogo" and not cheio:
						await _paineis(onde, rx, Rect2(Vector2(-2, -2), tam + Vector2(4, 4)))
					get_tree().paused = false
	print("ok %d painéis abertos por cima da noite" % paineis)
	print("ok %d telas abertas" % telas)
	print("resultado: %d falha(s)" % ruins)
	Router.atual.queue_free()
	await get_tree().process_frame
	get_tree().quit(1 if ruins else 0)


## O que abre por cima da noite: mapa, alfinete, legenda, pausa e tudo o que se toca na guarita.
func _paineis(onde: String, rx: RegEx, tela: Rect2) -> void:
	var j = Router.atual
	var g: Guarita = j.sim.guarita
	var passos := {
		"mapa": func(): j._abre_mapa(true),
		"alfinete": func(): j._abre_mapa(false); j.pin.toca(Vector2(0.3, 0.6)); j.pin.saiu(j.sim.camera, Vector2(0.7, 0.4)); j.pin.saiu(j.sim.camera, Vector2(0.5, 0.2), true),
		"legenda nas duas linhas": func(): Sfx.legenda.emit(tr("RADIO_DOZE"), 6.0, "voz"); Sfx.legenda_som("S_LUZ"),
		"perto da tela": func(): j.pin.cancela(); j.chega(true); j.posto.perto = 1.0; j._arruma(),
		"alfinete de perto": func(): j.pin.toca(Vector2(0.5, 0.9)),
		"mesa": func(): j.pin.cancela(); j.chega(false); j.posto.perto = 0.0; j.vira("mesa"),
		"manual": func(): j.gua.toca("manual"),
		"manual, como reportar": func():
			for b in j.gua.find_children("*", "Button", true, false):
				if b.text == tr("MANUAL_TIPOS"):
					b.pressed.emit(),
		"foto": func(): j.gua.fecha_painel(); j.gua.toca("pasta"),
		"quadro": func(): j.gua.fecha_painel(); g.apaga(j.sim); j.gua.toca("quadro"),
		"interfone": func(): j.gua.fecha_painel(); g.queda = false; g.chama_interfone(j.sim, "nelson_1"); g.abre_interfone(j.sim); j.gua.toca("interfone"),
		"janela": func(): j.gua.fecha_painel(); j.vira("janela"),
		"pausa": func(): j.vai_monitor(); j._pausar(true),
	}
	for k in passos:
		passos[k].call()
		for i in 5:
			await get_tree().process_frame
		_olha(j, onde + " · " + k, rx, tela)
	paineis += passos.size()


func _olha(n: Node, onde: String, rx: RegEx, tela: Rect2) -> void:
	if n is Control and not n.visible:
		return
	if (n is Label or n is Button) and n.text != "":
		ok(rx.search(n.text) == null, "%s: chave sem tradução %s" % [onde, n.text])
	var rola := false
	var p := n.get_parent()
	while p != null:
		rola = rola or p is ScrollContainer
		p = p.get_parent()
	if n is Button or n is Segure or (n is Label and n.text != ""):
		var r: Rect2 = n.get_global_rect()
		rola = rola or (onde.begins_with("creditos") and n is Label)  # sobe sozinho
		if not rola and r.size.x > 4 and n.is_visible_in_tree() and n.modulate.a > 0.0:
			ok(tela.encloses(r), "%s: fora da tela %s '%s' %s" % [onde, n.get_class(), n.text if n is Label or n is Button else "segure", r])
			if n is Button:
				ok(minf(r.size.x, r.size.y) >= 80.0, "%s: botão pequeno '%s' %s" % [onde, n.text, r.size])
				var t: Vector2 = Toque.area(n.size).size if n is Toque else n.size
				ok(minf(t.x, t.y) >= 129.0, "%s: alvo de toque pequeno '%s' %s" % [onde, n.text, t])
	for f in n.get_children():
		_olha(f, onde, rx, tela)
