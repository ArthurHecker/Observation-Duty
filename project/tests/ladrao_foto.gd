extends Node
## Prints dos ladrões andando, sem uma noite inteira: cada um num instante do plano sorteado. album=<json>: [{saida, id, q (segundos da etapa), semente, quantos, noite,
## fase e u (encarando a câmera), medo (segundos), foge (segundos), ir, term, mini, simples}]

func _ready() -> void:
	var album := ""
	for x in OS.get_cmdline_user_args():
		if x.begins_with("album="):
			album = x.substr(6)
	for a in JSON.parse_string(FileAccess.get_file_as_string(album)):
		await _uma(a)
		print("FOTO ", a.saida)
	get_tree().quit()


func _uma(a: Dictionary) -> void:
	Video.modo = "simples" if a.has("simples") else "sub"
	var db: Dados = DB.dados
	var c: String = db.por_id[a.id].comodo
	var n := int(a.get("noite", 2))
	var s := NightSim.new().inicia(db, n, int(a.get("semente", 1)))
	var ev: Dictionary = db.eventos.filter(func(e): return e.has("etapas") and e.etapas.any(func(q): return q[0] == a.id) and (not a.has("ev") or e.id == a.ev))[0].duplicate(true)
	ev.quantos = int(a.get("quantos", ev.quantos))
	var i: int = ev.etapas.find(ev.etapas.filter(func(q): return q[0] == a.id)[0])
	s.olhar(c)
	s.lado = "monitor"
	var pl := Ladroes.plano(db, a.id, db.por_id[ev.etapas[i - 1][0]].comodo if i > 0 else "", db.por_id[ev.etapas[i + 1][0]].comodo if i < ev.etapas.size() - 1 else "", float(ev.etapas[i][1]), int(ev.quantos), int(a.get("semente", 1)), {"frente": 1.0} if i > 0 else {})
	s.t = 1000.0
	var q := float(a.get("q", 10.0))
	s.roteiro.band = {"ev": ev, "t0": 0.0, "i": i, "fase": "muro" if i == 0 else "dentro", "quantos": int(ev.quantos), "n": 0, "desde": 1000.0 - q, "ids": ev.etapas.slice(0, i + 1).map(func(x): return x[0]), "salas": ev.etapas.slice(0, i + 1).map(func(x): return db.por_id[x[0]].comodo), "abertas": {"frente": 1.0} if i > 0 else {}, "plano": pl}
	s.roteiro.band.n = s.nasce(db.por_id[a.id], c, {"quantos": int(ev.quantos)}).n
	if a.has("medo"):
		s.roteiro.band["medo"] = 1000.0 - float(a.medo)
	if a.has("foge"):
		s.t -= float(a.foge)
		var quem := Ladroes.figuras(s, c)
		s.roteiro.band["foge"] = {"t": s.t, "quem": Ladroes.fuga(db, c, quem, pl.volta, 3)}
		s.t = 1000.0
	if a.has("fase"):
		var an: Dictionary = s.ativas[-1]
		var tab: Array = s.cfg.encara.fases
		var f := int(a.fase)
		an.merge({"fase": f, "topo": f, "pressa": 1.0, "em": 1000.0 - 6.0 * f, "olho": lerpf(float(tab[f - 1]), float(tab[f]), float(a.get("u", 0.5)))}, true)
		s.encara.olhando = {"n": an.n, "id": an.id, "fase": f, "olho": an.olho, "u": float(a.get("u", 0.5)), "quebra": true}
	var cc := CenaCam.new()
	cc.ir = a.has("ir")
	cc.term = a.has("term")
	var m := MonitorCam.new()
	m.noite = n
	m.mini = a.has("mini")
	m.sempre_sub = not a.has("simples")
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(m)
	m.mostra(c, false)
	if a.has("zoom"):
		m.zoom = float(a.zoom)
		m.centro = Vector2(a.cx, a.cy)
	m.atualiza(cc.estado(s, c, false))
	if a.has("diz"):
		print(Ladroes.figuras(s, c).map(func(f): return "%s %s %.2f %.2f rz %.0f u %.2f" % [f.fig, f.clipe, f.x, f.y, f.rz, f.u]))
	for k in 4:
		m.redesenha()
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a.saida)
	m.queue_free()
	await get_tree().process_frame
