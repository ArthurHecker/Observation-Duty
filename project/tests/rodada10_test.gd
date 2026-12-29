extends Node
## Rodada 10: a bolinha menor, quem é da casa também se reporta, errar não tem limite, ninguém vira gigante, os Lavadores que caem e o que desiste. Sem janela:
## so=mora,queda roda só esses grupos.

var ruins := 0
var D: Dados


func ok(c: bool, o_que: String) -> void:
	print(("ok " if c else "FALHA ") + o_que)
	if not c:
		ruins += 1


func corre(s: NightSim, seg: float) -> Array:
	var ev := []
	for i in int(round(seg / NightSim.DT)):
		s.tick()
		ev.append_array(s.tira_eventos())
	return ev


func calma(n: int, op := {}) -> NightSim:
	op.merge({"regras": false})
	var s := NightSim.new().inicia(D, n, 7, op)
	s.director.prox = INF
	s.director.vivos = []
	s.director.ondas = []
	s.roteiro.pend = []
	s.guarita.marcados = []
	s.vultos.trechos = []
	s.lavadores.larga_em = INF
	s.t = 30.0
	return s


func _ready() -> void:
	D = Dados.new().abre()
	D.exige_arte = false
	ok(D.erros.is_empty(), "dados sem erro " + str(D.erros))
	var so := []
	for x in OS.get_cmdline_user_args():
		if x.begins_with("so="):
			so = Array(x.trim_prefix("so=").split(","))
	for f in [_bolinha, _mora, _fantasmas, _erros, _tamanho, _queda, _quarto, _larga, _guardado, _termica]:
		if so.is_empty() or so.has(f.get_method().trim_prefix("_")):
			var ini := Time.get_ticks_msec()
			f.call()
			print("medida: grupo %s %.1f s" % [f.get_method().trim_prefix("_"), (Time.get_ticks_msec() - ini) / 1000.0])
	print("resultado: %d falha(s)" % ruins)
	get_tree().quit(1 if ruins else 0)


func _bolinha() -> void:
	ok(Mira.RAIO <= 0.05 and Mira.RAIO >= 0.04, "a bolinha cobre menos de um décimo da largura da imagem (%.0f%%)" % (Mira.RAIO * 200.0))
	var s := calma(1)
	var pin := Alfinete.new()
	pin.sim = s
	pin.toca(Vector2(0.5, 0.5))
	ok(pin.quer.is_empty() and not pin.armado, "com o Reportar desligado, tocar na imagem não faz nada")
	pin.arma(true)
	pin.toca(Vector2(0.5, 0.5))
	ok(not pin.quer.is_empty(), "ligado, a bolinha fica onde foi solta")
	pin.toca(Vector2(0.51, 0.51))
	ok(pin.quer.is_empty() and not pin.armado, "tocar nela desiste")
	pin.free()


## Quem é da casa e a câmera fantasma mostra: apontar nunca dá "não havia nada". A pessoa sai, e volta depois de um tempo.
func _mora() -> void:
	var gente := {}
	for n in [1, 2, 3]:
		for c in D.moradores:
			for m in D.moradores[c]:
				var s := calma(n)
				s.ferramentas = ["registrar", "fant"]
				if not s.cameras.has(c) or not m.noites.any(func(x): return int(x) == n) or c == "guarita" and s.t_escolha < INF:
					continue
				if m.has("desde"):
					s.t = s.hora_s(m.desde[str(n)]) + 5.0
				Moradores._vezes.clear()
				for k in range(floori(s.t / Moradores.VEZ), floori(s.t / Moradores.VEZ) + 40):      # põe esta pessoa aqui nesta vez
					Moradores._vezes[[s.semente, s.noite, k]] = {} if m.get("sempre", false) else {c: m}
				s.olhar(c)
				s.lado = "monitor"
				s.liga("fant", true)
				corre(s, 5.0)
				var v: Array = Moradores.em(s, c).filter(func(f): return f.fig == m.fig)
				if v.is_empty():
					continue
				var r: Array = D.fantasmas[m.fig].q[mini(int(v[0].qs[0]), D.fantasmas[m.fig].q.size() - 1)]
				var fant_ligada := s.reportar(c, Vector2((r[0] + r[2]) / 2, lerpf(r[1], r[3], 0.4)))
				var ev := corre(s, 110.0)
				var laudos := s.laudos.filter(func(l): return l.linha == "LAUDO_MORA_" + m.pessoa)
				if fant_ligada != "" or laudos.size() != 1 or s.erros != 0 or Moradores.em(s, c).any(func(f): return f.fig == m.fig) or not ev.any(func(e): return e.e == "laudo" and e.certo):
					ok(false, "noite %d, %s em %s: %s %s erros %d" % [n, m.pessoa, c, fant_ligada, s.laudos.map(func(l): return l.linha), s.erros])
				gente[m.pessoa] = gente.get(m.pessoa, 0) + 1
	Moradores._vezes.clear()
	ok(gente.size() >= 7, "apontar quem é da casa sempre dá resultado, e a pessoa sai dali: %s" % gente)
	var s := calma(3)
	s.idos["avo"] = s.t + 5.0
	ok(not Moradores.em(s, "vo").any(func(f): return f.pessoa == "avo"), "quem a equipe tirou não está")
	s.t += 6.0
	ok(Moradores.em(s, "vo").any(func(f): return f.pessoa == "avo"), "e um tempo depois está de volta")
	s = calma(2)
	s.ferramentas = ["registrar"]
	s.reportar("sala", Vector2(0.5, 0.5))
	corre(s, 90.0)
	ok(s.erros == 1, "sem ter visto ninguém, apontar o vazio continua sendo à toa (%d)" % s.erros)


## Todo fantasma que é ocorrência, no lugar em que a câmera o desenha agora, em qualquer fase do olhar.
func _fantasmas() -> void:
	var feitos := 0
	var mal := []
	for id in D.visuais:
		if D.visuais[id].get("fantasma", {}).is_empty() or not D.por_id.has(id):
			continue
		var d: Dictionary = D.por_id[id]
		if d.comodo == "*":
			continue
		for n in [1, 2, 3]:
			if not d.get("noites", [1, 2, 3]).any(func(x): return int(x) == n):
				continue
			var s := calma(n)
			s.ferramentas = ["registrar", "fant"]
			if not s.cameras.has(d.comodo):
				continue
			s.ativas = []
			var a := s.nasce(d, d.comodo)
			for passo in 3:
				a.passo = passo
				for fase in ([0, 1, 2] if Encara.percebe(d) == 1 else [0]):
					a["fase"] = fase
					a["olho"] = [0.0, 6.0, 12.0][fase]
					s.t += 1.7
					var e := {}
					CenaCam.quem_esta(e, D, id, n, float(a.get("em", s.t)) - a.nasceu, passo, 1.0, 1.0)
					for f in e.get("fantasmas", []):
						var r: Array = Chega.paira(f.ret, f.dist, fase, s.encara.quanto(a), 0.0, int(a.sem))[0]
						for y in [0.12, 0.5, 0.88]:
							var p := Vector2(clampf((r[0] + r[2]) / 2, 0.02, 0.98), clampf(lerpf(r[1], r[3], y), 0.02, 0.98))
							feitos += 1
							if not Mira.em(s, d.comodo, p).n.has(a.n):
								mal.append([id, n, passo, fase, y])
	ok(feitos > 200 and mal.is_empty(), "%d toques em fantasmas, da cabeça aos pés: todos pegam %s" % [feitos, mal.slice(0, 6)])


func _erros() -> void:
	for n in [1, 3]:
		var s := calma(n)
		var recusas := 0
		for i in 40:
			if s.reportar(s.cameras[1 + i % 5], Vector2(0.03, 0.97)) == "ocupada":
				recusas += 1
			corre(s, 22.0)
			if s.acabou != "":
				break
		ok(s.acabou == "" and recusas == 0 and s.erros >= 12, "noite %d: %d chamados à toa, e nada trava nem acaba a noite (%s)" % [n, s.erros, s.acabou])
	var s := calma(1)
	var tempo := {}
	for q in [1.0, 0.5]:
		s = calma(1)
		if q < 1.0:
			s.efe.fixos.append({"efe": {"toa": 0.5}, "toa": 0.5})
		s.reportar("sala", Vector2(0.03, 0.97))
		while s.lavadores.estado != "limpando":
			s.tick()
		tempo[q] = s.lavadores.dur
	ok(tempo[1.0] > 0.0, "a limpeza à toa dura %.1f s; com o Amigo na Central, %.1f s" % [tempo[1.0], tempo[0.5]])


## Quem percebe você nunca fica maior do que uma pessoa ficaria ali, e a cabeça e os pés crescem juntos.
func _tamanho() -> void:
	var maior := 0.0
	var conta := 0
	for c in D.comodos:
		if not Placas.existe(c):
			continue
		var p := Placas.abre(c)
		for id in p.cab.anoms if p.cab.has("anoms") else D.por_id:
			for n in [1, 2, 3]:
				if not p.tem(id, n):
					continue
				var g := p.gente(id, n, 0)
				if g.is_empty() or not g.has("c3"):
					continue
				for q in [[0, 0.9], [1, 0.9], [2, 0.5], [2, 1.0], [3, 0.05]]:
					var z := Chega.pose(p, g, q[0], q[1], 1.0, 3, true, id)
					if z.is_empty():
						continue
					if id in Chega.PARADAS and not (z.vai_s.x >= 2.0 and z.vai_h.x == z.vai_h.z and z.vai_h.y == z.vai_h.w and z.vai_f.x == z.vai_f.z and z.vai_f.y == z.vai_f.w and z.vai_p.w == 0.0):
						ok(false, "%s está presa ao lugar e saiu dele" % id)
					if id in Chega.SO_PESCOCO and not (z.vai_s.x == 1.25 and z.vai_s.y == 1.0 and is_equal_approx(z.vai_h.x, z.vai_h.z) and is_equal_approx(z.vai_h.y, z.vai_h.w) and z.vai_f.x == z.vai_f.z and z.vai_f.y == z.vai_f.w):
						ok(false, "%s só devia virar a cabeça, e o corpo saiu do lugar" % id)
					conta += 1
					maior = maxf(maior, maxf(z.vai_s.y, z.vai_s.z))
					var antes := Vector2(z.vai_h.x - z.vai_f.x, z.vai_h.y - z.vai_f.y).length()
					var agora := Vector2(z.vai_h.z - z.vai_f.z, z.vai_h.w - z.vai_f.w).length()
					if agora > antes * 1.62 + 0.02:
						ok(false, "%s noite %d fase %d: o corpo esticou %.2f vezes" % [id, n, q[0], agora / maxf(antes, 0.001)])
		Placas.solta_tudo()
	ok(conta > 100 and maior <= 1.31, "%d poses de quem percebeu: a maior cresce %.2f vezes" % [conta, maior])
	var sombra := Chega.pose(null, {}, 2, 0.5, 1.0, 3, true, "cor_sombra")
	ok(sombra.get("vai_s", Vector4.ZERO).x == 4.0, "sombra, reflexo e cabelo não têm corpo para mexer: ficam nítidos onde estão, e é o resto que perde o foco")
	var lugar := Mira.caixa(D, "corredor", "cor_sombra", 1)
	ok(lugar.x > 0.05 and lugar.x < lugar.z and lugar.z < 0.7 and lugar.y < lugar.w, "e só o lugar dela fica nítido (%.2f a %.2f da largura)" % [lugar.x, lugar.z])
	var jeitos: Array = Chega.PARADAS + Chega.INTEIRAS + Chega.SO_PESCOCO
	for id in jeitos:
		if not D.por_id.has(id) or jeitos.count(id) > 1:
			ok(false, "%s está nas listas de como reage ao olhar e não existe, ou está em mais de uma" % id)
	for l in [1.2, 2.0, 3.0, 5.0, 8.0]:
		var ate := Encara.para_em(l)
		ok(ate <= l and l / ate <= 1.36 and (ate >= 2.39 or ate == l), "quem está a %.1f m chega no máximo a %.1f m" % [l, ate])


func _alguem(s: NightSim, c: String) -> Dictionary:
	for d in D.anomalias:
		if d.comodo == c and Encara.percebe(d) == 1 and d.get("noites", [1, 2, 3]).any(func(x): return int(x) == s.noite) and not d.id.begins_with("lav_") and d.id != "cor_frio":
			return s.nasce(d, c)
	return {}


## Passou por uma assombração, caiu; reportada, levanta e volta.
func _queda() -> void:
	for n in [1, 2, 3]:
		var s := calma(n)
		s.ativas = []
		var a := _alguem(s, "sala")
		s.reportar("corredor", Vector2(0.03, 0.97))
		var ev := corre(s, 50.0)
		var q: Dictionary = s.lavadores.caidos[0] if not s.lavadores.caidos.is_empty() else {}
		ok(s.lavadores.caidos.size() == 1 and q.comodo == "sala" and q.por == a.n and q.n == 2 and ev.any(func(e): return e.e == "caiu"), "noite %d: quem passou por %s caiu na Sala %s" % [n, a.id, q])
		ok(s.lavadores.quem() == [0, 1, 3] and s.lavadores.falta_gente() > 1.0, "são três até você resolver, e a limpeza demora %.1f vezes mais" % s.lavadores.falta_gente())
		corre(s, 60.0)
		ok(s.lavadores.caidos.size() == 1, "a mesma assombração não derruba outro")
		var k := Lavadores.caido(s, q)
		var d := Vector2(sin(deg_to_rad(k.rz)), -cos(deg_to_rad(k.rz)))
		var m := Ladroes.na_tela(D, "sala", Vector3(k.x + d.x * 0.9, k.y + d.y * 0.9, k.z + 0.15))
		ok(m.x > 0.04 and m.x < 0.96 and m.y > 0.05 and m.y < 0.98 and Mira.em(s, "sala", Vector2(m.x, m.y)).caido == [2], "o corpo está na imagem, e dá para apontar (%.2f, %.2f)" % [m.x, m.y])
		var certo: bool = Mira.em(s, "sala", Vector2(m.x, m.y)).n.has(a.n)
		if not certo:
			s.reportar("sala", Vector2(m.x, m.y))
			corre(s, 90.0)
			ok(s.erros <= 1 and s.lavadores.caidos.size() == 1 and s.laudos.any(func(l): return l.linha == "LAUDO_CAIDO"), "apontar só para ele: respira, mas não levanta")
		s.reportar("sala", Mira.alvo(s, a))
		ev = corre(s, 100.0)
		ok(s.lavadores.caidos.is_empty() and s.lavadores.quem() == [0, 1, 2, 3] and ev.any(func(e): return e.e == "levantou"), "noite %d: reportada a assombração, ele levanta e volta para a equipe" % n)
	var s := calma(2)
	s.ativas = []
	var a := _alguem(s, "corredor")
	s.reportar("corredor", Mira.alvo(s, a))
	corre(s, 90.0)
	ok(s.lavadores.fora.is_empty(), "quem vai buscar o que você já apontou não cai")


## O quarto nunca cai. Com os três no chão, ele trabalha sozinho.
func _quarto() -> void:
	var s := calma(3)
	s.ativas = []
	for c in ["sala", "corredor", "cozinha"]:
		_alguem(s, c)
	for i in 14:
		s.reportar(["corredor", "cozinha", "davi"][i % 3], Vector2(0.03, 0.97))
		corre(s, 60.0)
	ok(s.lavadores.quem().has(Lavadores.OLAVO) and s.lavadores.fora.size() >= 2, "com três assombrações pelo caminho, faltam %s" % str(s.lavadores.fora))
	s.lavadores.fora = [0, 1, 2]
	s.lavadores.caidos = []
	ok(s.lavadores.so_ele() and s.lavadores.falta_gente() < 2.0, "sozinho, ele ainda limpa")
	for x in s.ativas.duplicate():
		if x.comodo == "sala":
			s.reportar("sala", Mira.alvo(s, x))
			break
	corre(s, 150.0)
	ok(s.laudos.any(func(l): return l.linha == "LAUDO_SO_ELE"), "e o laudo estranha quem assinou")


## Um deles larga os outros no meio do caminho, uma vez só, e não volta.
func _larga() -> void:
	var s := calma(2)
	s.ativas = []
	s.lavadores.larga_em = 0.0
	s.reportar("corredor", Vector2(0.03, 0.97))
	var ev := []
	var visto := false
	var fs := []
	for i in int(80.0 / NightSim.DT):
		s.tick()
		ev.append_array(s.tira_eventos())
		if not s.lavadores.larga.is_empty():
			for p in s.lavadores.posicoes(s):
				if p.n == s.lavadores.larga.quem[0]:
					visto = true
					var g := Lavadores.passagem(s, p)
					if not g.is_empty():
						fs.append(g.f)
	ok(ev.filter(func(e): return e.e == "desistiu").size() == 1 and visto, "um deles para no caminho e volta sozinho")
	var pulo := 0.0
	for i in range(1, fs.size()):
		if absf(fs[i] - fs[i - 1]) < 0.5:
			pulo = maxf(pulo, absf(fs[i] - fs[i - 1]))
	ok(fs.size() > 20 and pulo < 0.12, "ele anda sem pular (%d instantes, passo de até %.3f)" % [fs.size(), pulo])
	ok(s.lavadores.quem().size() == 3 and s.lavadores.caidos.is_empty(), "sobram três até o fim da noite")
	s.reportar("sala", Vector2(0.03, 0.97))
	ev = corre(s, 90.0)
	ok(not ev.any(func(e): return e.e == "desistiu") and s.lavadores.quem().size() == 3, "e só um desiste por noite")
	var quantas := [0, 0, 0]
	for n in [1, 2, 3]:
		for i in 60:
			var q := NightSim.new().inicia(D, n, 100 + i, {"regras": false})
			q.lavadores.viagem = {"t0": 0.0, "dur": 1.0, "n": 0, "quem": [0], "sem": {}, "trecho": [], "meia": false}
			q.tutorial = 0
			q.lavadores._perigo(q)
			quantas[n - 1] += int(q.lavadores.larga_em < INF)
	ok(quantas[0] > 8 and quantas[0] < 35 and quantas[2] > quantas[0] and quantas[2] < 45, "não é toda noite: em 60 partidas de cada, %s" % str(quantas))


func _guardado() -> void:
	var s := calma(2)
	s.ativas = []
	_alguem(s, "sala")
	s.reportar("corredor", Vector2(0.03, 0.97))
	corre(s, 45.0)
	var b := NightSim.new().inicia(D, 2, 7, {"regras": false})
	Guarda.desempacota(b, Guarda.empacota(s))
	ok(b.lavadores.caidos.size() == 1 and b.lavadores.quem() == s.lavadores.quem(), "sair e voltar: quem estava caído continua caído")
	corre(s, 60.0)
	corre(b, 60.0)
	ok(b.lavadores.posicoes(b).size() == s.lavadores.posicoes(s).size() and b.t == s.t, "e a equipe segue igual")


## A térmica: a temperatura escrita na câmera cai com quem está morto (e só com ele), sobe com calor sem dono, e diz quem é gente na porta.
func _termica() -> void:
	var so_ela := D.por_id.values().filter(func(d): return d.get("ferramenta", "") == "term")
	ok(so_ela.size() == 13, "há %d mudanças que só a térmica mostra" % so_ela.size())
	ok(so_ela.map(func(d): return d.comodo).reduce(func(l, c): return l if c in l else l + [c], []).size() == 11, "em todos os cômodos")
	for d in so_ela:
		if D.visuais[d.id].has("calor"):
			var p := Mira.centro(D, d.comodo, d.id, 3)
			ok(Mira.toca(D, d.comodo, d.id, 3, p) and not Mira.toca(D, d.comodo, d.id, 3, Vector2(fposmod(p.x + 0.5, 1.0), fposmod(p.y + 0.5, 1.0))), "%s se reporta em cima do calor, e só ali" % d.id)
	for c in D.comodos:                                                # cada cômodo tem a sua régua: um corpo gelado (0,06 dela) nunca some na cor da parede, nem no porão
		var soma := 0.0
		for i in 576:
			soma += Termico.graus(c, Vector2((i % 32 + 0.5) / 32.0, (floorf(i / 32.0) + 0.5) / 18.0), 0.0)
		var r := Termico.regua(c)
		var cor := (soma / 576.0 - r.x) / (r.y - r.x)
		ok(cor > 0.40 and cor < 0.52, "%s na térmica: %.2f da régua, de %d° a %d°" % [c, cor, int(r.x), int(r.y)])
	var s := calma(2)
	ok(not s.tem_com_que_ver(D.por_id.sala_calor_sofa), "sem a térmica, elas não entram no sorteio")
	s.ferramentas = ["registrar", "fant", "term"]
	ok(s.tem_com_que_ver(D.por_id.sala_calor_sofa), "com ela, entram")
	var base := Termico.ambiente(s, "sala")
	s.nasce(D.por_id.sala_fant_olavo, "sala")
	corre(s, 30.0)
	ok(Termico.ambiente(s, "sala") < base - 8.0, "um morto na sala: %d °C viram %d" % [roundi(base), roundi(Termico.ambiente(s, "sala"))])
	ok(Termico.ambiente(s, "cozinha") > 18.0, "e a cozinha continua igual")
	s = calma(2)
	s.nasce(D.por_id.sala_calor_sofa, "sala")
	corre(s, 30.0)
	ok(Termico.ambiente(s, "sala") > base + 3.0, "calor sem dono: %d °C viram %d" % [roundi(base), roundi(Termico.ambiente(s, "sala"))])
	for id in D.visitantes:
		var v: Variant = D.visitantes[id]
		if not v is Dictionary or not v.has("gente"):
			continue
		s = calma(3)
		var antes := Termico.ambiente(s, "guarita")
		s.guarita.chama_interfone(s, id)
		s.t += 10.0
		var agora := Termico.ambiente(s, "guarita")
		ok(absf(agora - antes) < 1.0 if v.gente else agora < antes - 6.0, "na porta, %s: %d °C" % [id, roundi(agora)])
