extends Node
## Robôs jogando muitas noites: godot --headless --path project res://tests/balanco.tscn -- q=60 robos=medio,novato noites=1,2,3 ini=0
## robo={"janela":999} muda o robô só nesta medida. regras=0 tira a regra da noite; melhorias={"olho":5} dá material; cobertura=2 joga o plantão curto 2.
## Imprime uma linha por combinação (tools/balance.sh junta tudo em docs/BALANCO.md).

func _ready() -> void:
	var a := {"q": "40", "robos": "passivo,novato,medio,bom", "noites": "1,2,3", "ini": "0"}
	for x in OS.get_cmdline_user_args():
		if x.contains("="):
			a[x.get_slice("=", 0)] = x.substr(x.find("=") + 1)
	var D := Dados.new().abre()
	D.exige_arte = false
	if a.has("sobre"):                                             # experimentar números sem gravar: sobre={"2":{"max_ativas":6}}
		var o: Dictionary = JSON.parse_string(a.sobre)
		for k in o:
			for c in o[k]:
				if o[k][c] is Dictionary:
					D.noites[k][c].merge(o[k][c], true)
				else:
					D.noites[k][c] = o[k][c]
	for n in a.noites.split(","):
		for r in a.robos.split(","):
			var q := int(a.q)
			var v := 0
			var perto := [0, 0, 0, 0, 0, 0]
			var tot := 0
			var res := 0
			var err := 0
			var mortes := []
			var causas := {}                                         # de que morreu
			var olhou := 0                                         # destas, quantas foi por encarar alguém tempo demais
			var letras := {}
			for i in q:
				var x := Robo.joga(D, int(n), r, int(a.ini) + i, {"robo": JSON.parse_string(a.get("robo", "{}")), "regras": a.get("regras", "1") == "1", "melhorias": JSON.parse_string(a.get("melhorias", "{}")), "cobertura": int(a.get("cobertura", "0"))})
				v += 1 if x.venceu else 0
				perto[x.perto] += 1
				tot += x.total
				res += x.resolvidas
				err += x.erros
				letras[x.nota.letra] = letras.get(x.nota.letra, 0) + (1 if x.venceu else 0)
				if x.venceu and a.has("notas"):                        # notas=1: os números de cada noite vencida, para acertar a conta da nota sem jogar tudo de novo
					print("NOTA ", JSON.stringify([int(n), r, x.resolvidas, x.total, x.erros, x.perto]))
				if not x.venceu:
					mortes.append(x.sim.hora())
					olhou += int(x.causa == "encarou")
					causas[x.causa] = causas.get(x.causa, 0) + 1
			mortes.sort()
			print("BAL ", JSON.stringify({"causas": causas, "n": int(n), "r": r, "q": q, "vence": v, "perto": perto, "anom": snappedf(float(tot) / q, 0.1), "resolve": snappedf(100.0 * res / maxf(1, tot), 0.1), "erros": snappedf(float(err) / q, 0.01), "morre": snappedf(mortes[mortes.size() / 2], 0.01) if mortes.size() else 0, "olhou": olhou, "letras": letras}))
	get_tree().quit()
