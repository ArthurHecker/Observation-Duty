class_name Robo
extends RefCounted
## Jogador de mentira: olha as câmeras em volta, percebe com alguma chance, erra às vezes, demora para mandar.
## Os números são os da simulação de bancada (docs/referencias/_ferramentas/sim_balanco.py).

const JOG := {
	"passivo": {},
	"novato": {"olhar": [4.5, 7.5], "ve": [0.12, 0.40, 0.80], "erra": 0.14, "rep": 4.5, "falso": 0.020, "regra": 0.45, "luz": 26.0, "cam0": 0.05, "janela": 75.0},
	"medio": {"olhar": [3.5, 6.0], "ve": [0.22, 0.58, 0.92], "erra": 0.08, "rep": 3.5, "falso": 0.010, "regra": 0.75, "luz": 15.0, "cam0": 0.10, "janela": 50.0},
	"bom": {"olhar": [2.6, 4.2], "ve": [0.42, 0.80, 0.98], "erra": 0.04, "rep": 2.6, "falso": 0.004, "regra": 0.95, "luz": 11.0, "cam0": 0.15, "janela": 36.0}}
var j := {}
var r := RandomNumberGenerator.new()
var troca := 0.0
var ocupado := 0.0
var i_cam := 0
var visto := {}                            # n → tipo que vai mandar
var pedido := {}
var atento := 1.0                          # olhou pela janela: sabe se ainda falta coisa, e procura melhor
var prox_janela := 0.0
var foto := false                          # tenta registrar evidências
var agenda: Array = []                     # [t, chamada]


static func novo(qual: String, sem: int, fotografa := false) -> Robo:
	var x := Robo.new()
	x.j = JOG[qual]
	x.r.seed = hash("robo%d%s" % [sem, qual])
	x.foto = fotografa
	return x


func em(s: NightSim, d: float, f: Callable) -> void:
	agenda.append([s.t + d, f])


func passo(s: NightSim, ev: Array) -> void:
	if j.is_empty():
		return
	for e in ev:
		_reage(s, e)
	for a in agenda.duplicate():
		if s.t >= a[0]:
			agenda.erase(a)
			a[1].call()
	if s.guarita.queda:
		return
	if ocupado > 0.0:
		ocupado -= NightSim.DT
		return
	troca -= NightSim.DT
	if troca <= 0.0:
		_troca(s)
	if s.bloqueio <= 0.0 and s.lavadores.fila.size() < 3:
		_manda(s)


func _troca(s: NightSim) -> void:
	if s.t >= prox_janela and s.guarita.outro.is_empty():
		prox_janela = s.t + float(j.janela) * r.randf_range(0.8, 1.25)
		s.virar("janela")
		troca = r.randf_range(2.0, 3.4)
		atento = [0.85, 1.0, 1.1, 1.2, 1.3, 1.4][s.cerco.passo]
		return
	var cams: Array = s.cameras.filter(func(c): return c != "guarita")
	if r.randf() < j.cam0 / 3.0:
		s.olhar("guarita")
	else:
		i_cam = (i_cam + 1) % cams.size()
		s.olhar(cams[i_cam])
	troca = r.randf_range(j.olhar[0], j.olhar[1])
	if not s.sinal(s.camera):
		return
	for a in s.ativas:
		if a.comodo == s.camera and not pedido.has(a.n) and not visto.has(a.n):
			var v: float = j.ve[["S", "M", "O"].find(a.grav)]
			if a.def.has("ferramenta"):
				v *= 0.55                                       # só com a ferramenta certa ligada
			v = minf(0.99, v * atento)
			if a.falsa and r.randf() < j.regra * 0.8:
				continue                                        # conferiu no infravermelho
			if r.randf() < v:
				visto[a.n] = a.tipo
				if foto and a.evidencia != "":
					var id: String = a.evidencia
					ocupado += 5.0
					em(s, 4.9, func(): s.registra(id))
	if s.ela.visivel_em(s) == s.camera and s.camera != "vo" and r.randf() < 0.55 + 0.45 * j.regra and not pedido.has("ela"):
		visto["ela"] = "presenca"


func _manda(s: NightSim) -> void:
	for n in visto.keys():
		var c := ""
		if n is String:
			c = s.ela.comodo
			if c == "vo":
				visto.erase(n)
				continue
		else:
			for a in s.ativas:
				if a.n == n:
					c = a.comodo
			if c == "":
				visto.erase(n)
				continue
		var tp: String = visto[n]
		visto.erase(n)
		ocupado += float(j.rep)
		if r.randf() < j.erra:
			tp = s.tipos[r.randi_range(0, s.tipos.size() - 1)]
		if s.reportar(tp, c) == "":
			pedido[n] = s.t
		elif not s.impede(tp, c) == "repetido":
			visto[n] = tp
		return
	if r.randf() < j.falso * NightSim.DT:
		ocupado = float(j.rep)
		s.reportar(s.tipos[r.randi_range(0, 5)], s.camera if s.camera != "guarita" else "sala")


func _reage(s: NightSim, e: Dictionary) -> void:
	var certo: bool = r.randf() < float(j.regra)
	match e.e:
		"nasceu":                                                # mudou na frente dele
			if e.get("ao_vivo", false) and s.vendo(e.comodo) and r.randf() < float(j.ve[2]):
				visto[e.n] = e.tipo
		"laudo":
			for k in pedido.keys():                              # se ainda está lá, tenta de novo
				if k is String or s.ativas.any(func(a): return a.n == k and a.comodo == e.comodo):
					pedido.erase(k)
		"ela_perto":
			if e.para == Cerco.VIDRO:                             # as batidas no vidro ouvem-se de qualquer câmera
				atento = 1.4
				prox_janela = maxf(prox_janela, s.t + 12.0)
		"voz":
			if certo:
				var d := 3.6 if (e.voz == "DOZE" and foto) else r.randf_range(2.0, 6.0)
				if e.voz == "DOZE" and foto:
					s.guarita.gravando = 0.01
				em(s, d + 0.6, func(): s.guarita.liga_radio(s, false))
				em(s, d + 14.0, func(): s.guarita.liga_radio(s, true))
			else:
				em(s, r.randf_range(9.0, 16.0), func(): s.guarita.liga_radio(s, false))
				em(s, 22.0, func(): s.guarita.liga_radio(s, true))
		"telefone":
			if not certo and e.falso:
				em(s, 5.0, func(): s.guarita.atende(s))
		"interfone":
			em(s, r.randf_range(3.0, 6.0), func(): s.guarita.abre_interfone(s))
			var v: String = e.visita
			var ab: bool = (v == "nelson_2") == certo
			ocupado += 9.0
			em(s, 11.0, func():
				if s.guarita.visita.get("id", "") == v:
					s.guarita.decide(s, "abrir" if ab else "nao"))
		"queda":
			s.virar("mesa")
			var q: float = float(j.luz) * r.randf_range(0.8, 1.4)
			for k in 5:
				em(s, 3.0 + (q - 3.0) * (k + 1) / 5.0, func():
					if s.guarita.queda:
						s.guarita.disjuntor(s, int(s.guarita.ordem[s.guarita.ligados.size()])))
			em(s, q + 1.0, func(): s.olhar("sala"))
		"outro_na_cadeira":
			if not certo and s.guarita.outro.visto >= 0.0:
				em(s, 2.0, func(): s.virar("janela"))
		"bandidos":
			if e.fase == "muro" and r.randf() < 0.45 + 0.55 * j.regra:
				em(s, r.randf_range(8.0, 34.0), func(): s.reportar("invasor", "frente"))


## Joga uma noite inteira e devolve o resumo.
static func joga(dados: Dados, noite: int, qual: String, sem: int, op := {}) -> Dictionary:
	var s := NightSim.new().inicia(dados, noite, sem, op)
	var b := Robo.novo(qual, sem, op.get("foto", false))
	if op.has("robo"):
		b.j = b.j.merged(op.robo, true)
	while s.acabou == "":
		s.tick()
		b.passo(s, s.tira_eventos())
	var n := s.nota()
	return {"venceu": s.acabou != "contaminado", "fim": s.acabou, "t": s.t, "perto": s.cerco.maior, "tempo": s.cerco.tempo, "total": s.total, "resolvidas": s.resolvidas, "erros": s.erros, "nota": n, "evid": s.evidencias, "sim": s}
