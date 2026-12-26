extends Node
## Quanto tempo ela passa em cada distância, o que a chama e quais anomalias ficam mais tempo sem ninguém ver:
## godot --headless --path project res://tests/raio_x.tscn -- noite=2 robo=medio q=30


func _ready() -> void:
	var a := {"noite": "2", "robo": "medio", "q": "30"}
	for x in OS.get_cmdline_user_args():
		if x.contains("="):
			a[x.get_slice("=", 0)] = x.substr(x.find("=") + 1)
	var D := Dados.new().abre()
	D.exige_arte = false
	var n := int(a.noite)
	var passos := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var vida := {}
	var nas := {}
	var extra := 0.0
	var fora := 0.0
	var escura := 0.0                                              # com alguma câmera fora do ar
	var olhou := {}                                                # quem matou por ser encarado
	for i in int(a.q):
		var s := NightSim.new().inicia(D, n, i)
		var b := Robo.novo(a.robo, i)
		while s.acabou == "":
			s.tick()
			passos[s.cerco.passo] += NightSim.DT
			extra += NightSim.DT if not s.cerco.extras.is_empty() else 0.0
			fora += NightSim.DT if s.ela.fora_do_quarto() else 0.0
			escura += NightSim.DT if s.cameras.any(func(c): return s.fora_do_ar(c)) else 0.0
			for x in s.ativas:
				if x.conta:
					vida[x.id] = vida.get(x.id, 0.0) + NightSim.DT
			var ev := s.tira_eventos()
			for e in ev:
				if e.e == "nasceu" and not e.falsa:
					nas[e.id] = nas.get(e.id, 0) + 1
			b.passo(s, ev)
		if s.causa == "encarou":
			olhou[s.quem_matou] = olhou.get(s.quem_matou, 0) + 1
	var q := float(a.q)
	print("por noite, segundos com ela em cada lugar: ", passos.map(func(v): return snappedf(v / q, 1.0)))
	print("por noite: %.0f s com regra quebrada, %.0f s com ela andando pela casa, %.0f s com uma câmera fora do ar" % [extra / q, fora / q, escura / q])
	print("mortes por encarar, em %d noites: %s" % [int(q), olhou])
	var l := []
	for k in vida:
		l.append([vida[k] / maxf(1, nas.get(k, 1)), k, nas.get(k, 0) / q, D.por_id[k].grav if D.por_id.has(k) else "?"])
	l.sort_custom(func(x, y): return x[0] * x[2] > y[0] * y[2])
	for x in l.slice(0, 16):
		print("  %-20s %s  vive %4.0f s  aparece %.2f" % [x[1], x[3], x[0], x[2]])
	get_tree().quit()
