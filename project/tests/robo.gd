class_name Robo
extends RefCounted
## Jogador de mentira: olha as câmeras em volta, percebe com alguma chance, vai até a câmera e aponta o lugar em que viu a coisa; erra às vezes, demora
## para mandar. Não encara ninguém: quando alguém se mexe na tela, troca de câmera.
## Os números são os da simulação de bancada (docs/referencias/_ferramentas/sim_balanco.py).

const JOG := {
	"passivo": {},
	"novato": {"olhar": [4.5, 7.5], "ve": [0.12, 0.40, 0.80], "erra": 0.14, "rep": 4.5, "falso": 0.020, "regra": 0.45, "luz": 26.0, "cam0": 0.05, "janela": 75.0},
	"medio": {"olhar": [3.5, 6.0], "ve": [0.22, 0.58, 0.92], "erra": 0.08, "rep": 3.5, "falso": 0.010, "regra": 0.75, "luz": 15.0, "cam0": 0.10, "janela": 50.0},
	"bom": {"olhar": [2.6, 4.2], "ve": [0.42, 0.80, 0.98], "erra": 0.04, "rep": 2.6, "falso": 0.004, "regra": 0.95, "luz": 11.0, "cam0": 0.15, "janela": 36.0}}
const SUSTO := [0.7, 1.8]                  # segundos até desviar de quem percebeu o olhar dele
const EVITA := 10.0                        # e por quanto tempo não volta àquela câmera
var j := {}
var r := RandomNumberGenerator.new()
var troca := 0.0
var ocupado := 0.0
var i_cam := 0
var visto := {}                            # n → {c, p}: a câmera e o lugar da imagem que vai apontar ("ela": Ela)
var pedido := {}
var desvia := INF                          # quando troca de câmera porque alguém o percebeu
var evita := {}                            # câmera → até quando não volta lá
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


# ── onde apontar ──
## O lugar da câmera "c" em que esta aparição está agora: o melhor ponto dela ou, se já veio para perto da lente, o melhor ponto de onde parou.
## O ladrão anda: x negativo quer dizer que neste instante nada dele está na imagem.
static func onde(s: NightSim, a: Dictionary, c := "") -> Vector2:
	if c == "" or c == a.comodo:
		if a.n == int(s.roteiro.band.get("n", 0)):
			return Mira.alvo(s, a)
		return ponto(s.db, a.comodo, a.id, s.noite, Encara.chegou(a))
	return ponto(s.db, c, Portas.lado(a.def, c)[2], s.noite)


static func onde_ela(s: NightSim) -> Vector2:
	var c: String = s.ela.comodo
	return ponto(s.db, c, Ela.POSES[s.ela.pose] if c == "vo" else "ela_" + c, s.noite, Encara.chegou(s.encara.dela()))


static func ponto(db: Dados, c: String, img: String, noite: int, perto := false) -> Vector2:
	var g := Mira.onde(db, c, img, noite)
	if not perto or g.size() < 4:
		return Mira.centro(db, c, img, noite)
	var q := quadros(g[3])
	var meio: Vector2 = q.reduce(func(x, y): return x + y, Vector2.ZERO) / maxf(1.0, q.size())
	return q.reduce(func(x, y): return y if y.distance_squared_to(meio) < x.distance_squared_to(meio) else x, q[0]) if not q.is_empty() else meio


## O meio de cada quadradinho aceso de uma grade de data/regioes.json.
static func quadros(hex: String) -> Array:
	var l := Mira._linhas(hex)
	var q := []
	for y in Mira.LIN:
		for x in Mira.COL:
			if l[y] >> (Mira.COL - 1 - x) & 1:
				q.append(Vector2((x + 0.5) / Mira.COL, (y + 0.5) / Mira.LIN))
	return q


## Um lugar da câmera em que o alfinete não toca nenhuma destas imagens, nem de longe nem de perto (−1: elas tomam tudo).
static func longe(db: Dados, c: String, imgs: Array, noite: int) -> Vector2:
	for y in 9:
		for x in 16:
			var p := Vector2((x + 0.5) / 16.0, (y + 0.5) / 9.0)
			if imgs.all(func(i): return not Mira.toca(db, c, i, noite, p) and not Mira.toca(db, c, i, noite, p, true)):
				return p
	return Vector2(-1, -1)


func _ao_acaso() -> Vector2:
	return Vector2(r.randf_range(0.06, 0.94), r.randf_range(0.08, 0.92))


# ── a noite dele ──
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
	if s.t >= desvia:                                             # larga o que estiver fazendo: quem insiste em olhar não volta
		desvia = INF
		if s.lado == "monitor":
			evita[s.camera] = s.t + EVITA
			_troca(s)
	if ocupado > 0.0:
		ocupado -= NightSim.DT
		return
	troca -= NightSim.DT
	if troca <= 0.0:
		_troca(s)
	_usa_poderes(s)
	if s.bloqueio <= 0.0 and s.lavadores.fila.size() < s.fila_max():
		_manda(s)


## Obedece às regras de hoje? Cada um, com a sua memória.
func _segue(s: NightSim, acao: String, x: Variant = null) -> bool:
	return s.regra.quebraria(s, acao, x) and r.randf() < 0.35 + 0.65 * float(j.regra)


## O que a regra de hoje manda fazer agora. Devolve se fez alguma coisa.
func _cumpre(s: NightSim) -> bool:
	if r.randf() > 0.35 + 0.65 * float(j.regra):
		return false
	for q in s.regra.deve(s):
		match q[0]:
			"olhar":
				if s.camera != q[1] or s.lado != "monitor":
					if q[1] == "guarita" and not s.guarita.visita.is_empty():
						s.guarita.espia(s)
					s.olhar(q[1])
					troca = r.randf_range(2.3, 3.2)
					return true
			"virar":
				if s.guarita.outro.is_empty():
					s.virar("janela")
					troca = r.randf_range(1.6, 2.6)
					return true
			"radio":
				s.guarita.liga_radio(s, false)
				em(s, 60.0, func():
					if not s.regra.quebraria(s, "radio", true):
						s.guarita.liga_radio(s, true))
			"atender":
				s.guarita.atende(s)
	return false


func _usa_poderes(s: NightSim) -> void:
	for k in s.poderes.tem:
		if not Poderes.BOTOES.has(k) or s.poderes.falta(s, k) > 0.0 or r.randf() > NightSim.DT * 0.25:
			continue
		if k == "varredura" and s.cerco.passo >= 2 and s.poderes.usa(s, k):
			for c in s.poderes.varre.onde:                              # vai direto a elas, já sabendo que há o que achar
				for a in s.ativas:
					if a.comodo == c and a.conta and not pedido.has(a.n) and not visto.has(a.n) and r.randf() < minf(0.97, float(j.ve[["S", "M", "O"].find(a.grav)]) * 1.7) and onde(s, a).x >= 0.0:
						visto[a.n] = {"c": c, "p": onde(s, a)}
		elif k == "sirene" and s.cerco.passo >= 3 or k == "folego" and s.cerco.passo >= 4:
			s.poderes.usa(s, k)


func _cams(s: NightSim) -> Array:
	return s.cameras.filter(func(c): return c != "guarita")


func _vai(s: NightSim, c: String) -> void:
	i_cam = maxi(0, _cams(s).find(c))                              # a volta segue daqui
	s.olhar(c)


func _troca(s: NightSim) -> void:
	if _cumpre(s):
		return
	if s.t >= prox_janela and s.guarita.outro.is_empty() and not _segue(s, "virar", "janela"):
		prox_janela = s.t + float(j.janela) * r.randf_range(0.8, 1.25)
		s.virar("janela")
		troca = r.randf_range(2.0, 3.4)
		atento = [0.85, 1.0, 1.1, 1.2, 1.3, 1.4][s.cerco.passo]
		return
	var cams := _cams(s)
	if r.randf() < j.cam0 / 3.0:
		s.olhar("guarita")
	else:
		for k in cams.size():
			i_cam = (i_cam + 1) % cams.size()
			if s.t >= evita.get(cams[i_cam], 0.0) and not _segue(s, "olhar", cams[i_cam]):
				break
		s.olhar(cams[i_cam])
	troca = r.randf_range(j.olhar[0], j.olhar[1])
	if s.fora_do_ar(s.camera):                                     # sem imagem nenhuma: isso todo mundo nota
		for a in s.ativas:
			if a.id == NightSim.FORA and a.comodo == s.camera and not pedido.has(a.n):
				visto[a.n] = {"c": s.camera, "p": _ao_acaso()}
	if not s.sinal(s.camera):
		return
	for a in s.ativas:
		if a.comodo == s.camera and not pedido.has(a.n) and not visto.has(a.n):
			var v: float = j.ve[["S", "M", "O"].find(a.grav)]
			if a.def.has("ferramenta"):
				v *= 0.55                                       # só com a ferramenta certa ligada
			elif s.ferramentas.has("term") and Encara.percebe(a.def) == 1:
				v *= 1.15                                       # a temperatura do cômodo caiu: ele procura melhor
			v = minf(0.99, v * atento)
			if a.falsa and r.randf() < j.regra * 0.8:
				continue                                        # conferiu no infravermelho
			if a.livre and r.randf() < 0.35 + 0.65 * float(j.regra):      # hoje isso é normal: está no bilhete
				pedido[a.n] = INF
				continue
			if r.randf() < v and onde(s, a).x >= 0.0:
				visto[a.n] = {"c": a.comodo, "p": onde(s, a)}
				if foto and a.evidencia != "":
					var id: String = a.evidencia
					ocupado += 5.0
					em(s, 4.9, func(): s.registra(id))
	if s.ela.visivel_em(s) == s.camera and s.camera != "vo" and r.randf() < 0.55 + 0.45 * j.regra and not pedido.has("ela"):
		visto["ela"] = {"c": s.camera, "p": onde_ela(s)}


## O que ele viu continua lá? Ela anda, e o que sumiu não se aponta.
func _ainda(s: NightSim, n: Variant) -> bool:
	if n is String:
		return s.ela.visivel_em(s) == visto[n].c
	return s.ativas.any(func(a): return a.n == n)


func _manda(s: NightSim) -> void:
	for n in visto.keys():
		if not _ainda(s, n):
			visto.erase(n)
			continue
		var v: Dictionary = visto[n]
		if s.t < evita.get(v.c, 0.0):                                 # acabou de fugir dali
			continue
		visto.erase(n)
		for a in s.ativas.filter(func(x): return x.tipo == "invasor" and n is int and x.n == n):      # ele anda: vale onde está agora
			v = {"c": a.comodo, "p": onde(s, a)}
		if v.p.x < 0.0:
			continue
		if v.c != "guarita" and _segue(s, "reportar", v.c):               # um por vez, pedir licença, o cômodo que é dela: espera
			visto[n] = v
			ocupado += 1.5
			return
		if s.lado != "monitor" or s.camera != v.c:                    # só se aponta o que está na tela
			_vai(s, v.c)
			troca = maxf(troca, 1.0)
		ocupado += float(j.rep)
		if s.reportar(v.c, _ao_acaso() if r.randf() < j.erra else v.p) in ["", "repetido", "policia"]:
			pedido[n] = s.t
		else:
			visto[n] = v
		return
	if r.randf() < j.falso * NightSim.DT:
		ocupado = float(j.rep)
		if s.camera == "guarita" or s.lado != "monitor":
			_vai(s, "sala")
		s.reportar(s.camera, _ao_acaso())


## Aponta quem entrou para roubar, no cômodo em que ele estiver. Fora da imagem, espera ele aparecer.
func _ladrao(s: NightSim) -> void:
	for a in s.ativas.filter(func(x): return x.tipo == "invasor" and not pedido.has(x.n)):
		var p := onde(s, a)
		if p.x < 0.0:
			em(s, 1.0, func(): _ladrao(s))
			return
		_vai(s, a.comodo)
		if s.reportar(a.comodo, p) in ["", "repetido", "policia"]:
			pedido[a.n] = s.t


## Quem tocou o interfone não é gente, e a CAM 0 mostra: aponta ali.
func _visita(s: NightSim, v: String) -> void:
	var img: String = s.db.visitantes[v].get("cam0", "")
	if s.guarita.visita.get("id", "") != v or img == "" or Mira.onde(s.db, "guarita", img, s.noite).is_empty():
		return
	s.guarita.espia(s)
	s.olhar("guarita")
	s.reportar("guarita", ponto(s.db, "guarita", img, s.noite))


func _reage(s: NightSim, e: Dictionary) -> void:
	var certo: bool = r.randf() < float(j.regra)
	match e.e:
		"nasceu":                                                # mudou na frente dele
			if e.get("ao_vivo", false) and s.vendo(e.comodo) and r.randf() < float(j.ve[2]):
				for a in s.ativas:
					if a.n == e.n:
						visto[e.n] = {"c": e.comodo, "p": onde(s, a)}
		"encara":                                                # quem não conhece a regra ainda aguenta o primeiro movimento; de perto, ninguém
			if s.vendo(e.comodo) and (certo or int(e.fase) >= Encara.PERTO):
				desvia = minf(desvia, s.t + r.randf_range(SUSTO[0], SUSTO[1]))
		"caiu":                                                  # o aviso diz o cômodo, e que há alguma coisa ali: ele vai lá procurar
			if int(e.por) > 0:
				em(s, r.randf_range(3.0, 8.0), func():
					for a in s.ativas:
						if a.n == e.por and not pedido.has(a.n) and r.randf() < minf(0.97, 0.35 + float(j.ve[["S", "M", "O"].find(a.grav)])) and onde(s, a).x >= 0.0:
							visto[a.n] = {"c": a.comodo, "p": onde(s, a)})
		"laudo":
			for k in pedido.keys():                              # se ainda está lá, tenta de novo
				if k is String or s.ativas.any(func(a): return a.n == k and a.comodo == e.comodo):
					pedido.erase(k)
		"ela_perto":
			if e.para == Cerco.VIDRO:                             # as batidas no vidro ouvem-se de qualquer câmera
				atento = 1.4
				prox_janela = maxf(prox_janela, s.t + 12.0)
		"voz":
			if s.regra.quebraria(s, "radio", false) and certo:         # hoje é para deixar falar
				pass
			elif certo:
				var d := 3.6 if (e.voz == "DOZE" and foto) else r.randf_range(2.0, 6.0)
				if e.voz == "DOZE" and foto:
					s.guarita.gravando = 0.01
				em(s, d + 0.6, func(): s.guarita.liga_radio(s, false))
				em(s, d + 14.0, func(): s.guarita.liga_radio(s, true))
			else:
				em(s, r.randf_range(9.0, 16.0), func(): s.guarita.liga_radio(s, false))
				em(s, 22.0, func(): s.guarita.liga_radio(s, true))
		"telefone":
			if (not certo and e.falso) or (certo and s.efe.tem("telefone_bom")):
				em(s, 5.0, func(): s.guarita.atende(s))
		"interfone":
			em(s, r.randf_range(3.0, 6.0), func(): s.guarita.abre_interfone(s))
			var v: String = e.visita
			var ab: bool = s.db.visitantes[v].gente == certo          # a CAM 0 mostra quem é gente; quem não olha erra
			if certo and s.regra.quebraria(s, "abrir") and not s.regra.da("ninguem").is_empty():
				ab = false
			elif certo and not s.regra.da("primeiro").is_empty() and not s.regra.da("primeiro").feito:
				ab = true
			if certo:                                                 # olha a CAM 0 antes de responder
				em(s, 6.8, func():
					if s.guarita.visita.get("id", "") == v:
						s.guarita.espia(s)
						s.olhar("guarita"))
			ocupado += 9.0
			if certo and not s.db.visitantes[v].gente and r.randf() < 0.5:
				em(s, 8.0, func(): _visita(s, v))
			em(s, 11.0, func():
				if s.guarita.visita.get("id", "") == v and not s.lavadores.vem("guarita", true):      # a equipe já vem buscar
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
				em(s, r.randf_range(8.0, 34.0), func(): _ladrao(s))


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
	return {"venceu": s.acabou != "contaminado", "fim": s.acabou, "t": s.t, "perto": s.cerco.maior, "tempo": s.cerco.tempo, "total": s.total, "resolvidas": s.resolvidas, "erros": s.erros, "nota": n, "evid": s.evidencias, "causa": s.causa, "sim": s}
