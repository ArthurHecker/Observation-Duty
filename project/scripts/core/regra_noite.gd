class_name RegraNoite
extends RefCounted
## "Só por hoje": as regras que valem numa noite só, escritas a lápis no Manual. Cada uma é uma linha de data/night_rules.json: o tipo, que se confere aqui, e os
## números dela. Câmera, cômodo e hora saem da semente: a mesma regra nunca vem igual. Quebrar chama Ela para um passo mais perto; uma hora inteira sem quebrar
## nenhuma a afasta um passo; e cada regra guardada até o fim da noite vale mais vales.

const CARENCIA := 25.0                     # segundos até a mesma regra poder ser cobrada de novo
const LEITURA := 22.0                      # no começo do turno você ainda está lendo o bilhete: nada é cobrado
const CHAMA := 45.0                        # por quanto tempo Ela fica um passo mais perto
var hoje: Array = []                       # [{id, tipo, d, v: {c, de, ate, n, seg}, quebras, ult, visto, conta, espera, feito}]
var _hora := 0
var _limpa := true                         # nenhuma quebrada desde a última hora cheia
var _r := RandomNumberGenerator.new()


func inicia(s: NightSim, quantas: int, pede := []) -> void:
	_r.seed = hash("regra/%d/%d/%d" % [s.semente, s.noite, s.cobertura])
	_hora = int(s.comeca)
	var l := s.db.regras_noite.filter(func(d): return _serve(s, d) and (pede.is_empty() or pede.has(d.id)))
	while hoje.size() < quantas and not l.is_empty():
		var d: Dictionary = _tira(s, l)
		l.erase(d)
		if hoje.any(func(r): return r.d.grupo.any(func(g): return d.grupo.has(g))):      # duas da mesma família se atrapalham
			continue
		hoje.append(_pronta(s, d))
		s.efe.poe(d.get("efe", {}))
		for g in d.get("traz", {}):                                 # a regra de visita precisa de visita
			var q: Array = s.cfg.sorteio.get(g, [0, 0])
			s.cfg.sorteio[g] = [maxi(int(q[0]), int(d.traz[g][0])), maxi(int(q[1]), int(d.traz[g][1]))]
		for m in d.get("marca", []):                                # a luz que vai cair, o telefone que vai tocar: cada um no seu pedaço do turno
			for i in int(m[1]):
				var parte := (s.dura - 180.0) / float(m[1])
				s.guarita.marcados.append({"em": 90.0 + parte * (i + _r.randf_range(0.1, 0.9)), "faz": m[0], "id": "regra"})


func _serve(s: NightSim, d: Dictionary) -> bool:
	if not d.noites.any(func(n): return int(n) == s.noite) or (s.cobertura > 0 and not d.get("cobre", true)):
		return false
	return not d.has("ferramenta") or s.ferramentas.has(d.ferramenta)


func _tira(s: NightSim, l: Array) -> Dictionary:
	var p := func(d): return float(d.get("peso", 1.0)) * s.director.peso("rn_" + String(d.id))
	var x: float = _r.randf() * l.reduce(func(a, d): return a + p.call(d), 0.0)
	for d in l:
		x -= p.call(d)
		if x < 0.0:
			return d
	return l[-1]


## A regra com o que faltava sortear: que câmera, de que hora a que hora, quantas vezes.
func _pronta(s: NightSim, d: Dictionary) -> Dictionary:
	var v := {}
	var q: Dictionary = d.get("v", {})
	if q.has("c"):
		var l := s.cameras.filter(func(c): return c != "guarita" and not q.get("nao", []).has(c)) if q.c is String else (q.c as Array).filter(func(c): return s.cameras.has(c))
		v["c"] = l[_r.randi_range(0, l.size() - 1)]
	if q.has("horas"):                                             # uma janela de hora em hora: o relógio só mostra hora cheia
		var de := _r.randi_range(int(s.comeca) + 1, 6 - int(q.horas))
		v["de"] = de
		v["ate"] = de + int(q.horas)
	if q.has("ate"):
		v["ate"] = mini(5, int(s.comeca) + _r.randi_range(int(q.ate[0]), int(q.ate[1])))
	for k in ["n", "seg", "par", "tipo", "onde"]:
		if q.has(k):
			v[k] = q[k].get(str(s.noite), q[k].values()[0]) if q[k] is Dictionary else (q[k][_r.randi_range(0, q[k].size() - 1)] if q[k] is Array else q[k])
	return {"id": d.id, "tipo": d.tipo, "d": d, "v": v, "quebras": 0, "ult": -INF, "visto": 0.0, "conta": 0, "espera": false, "feito": false, "ate": 0.0, "antes": "", "ult_c": "", "base": 0.0, "nasceram": 0}


func ids() -> Array:
	return hoje.map(func(r): return "rn_" + String(r.id))


func da(tipo: String) -> Dictionary:
	for r in hoje:
		if r.tipo == tipo:
			return r
	return {}


## Vale agora? As de janela, só dentro dela.
func vale(s: NightSim, r: Dictionary) -> bool:
	if s.t < LEITURA:
		return false
	return not r.v.has("de") or (s.hora() >= float(r.v.de) and s.hora() < float(r.v.ate))


func _num(s: NightSim, c: String) -> int:
	return int(s.db.comodos[c].cam)


# ── quem pergunta antes (o robô, e as telinhas) ──
## Fazer isto agora quebra alguma regra de hoje? acao: olhar (câmera) | virar (lado) | radio (ligar?) | ferramenta (qual) | reportar (cômodo) | pergunta | abrir | nao_abrir
func quebraria(s: NightSim, acao: String, x: Variant = null) -> bool:
	return hoje.any(func(r): return vale(s, r) and _fere(s, r, acao, x))


func _fere(s: NightSim, r: Dictionary, acao: String, x: Variant) -> bool:
	var v: Dictionary = r.v
	match "%s/%s" % [r.tipo, acao]:
		"nao_olha/olhar": return x == v.c
		"vizinhas/olhar": return x != s.camera and s.lado == "monitor" and absi(_num(s, x) - _num(s, s.camera)) == 1
		"volta/olhar": return x == r.antes and x != s.camera
		"primeira/olhar": return r.espera and x != v.c and x != s.camera
		"pares/olhar": return _num(s, x) % 2 != int(v.par)
		"janela_nunca/virar": return x == "janela"
		"janela_max/virar": return x == "janela" and r.conta >= int(v.n)
		"radio_off/radio": return x == true
		"radio_ouve/radio": return x == false and not s.guarita.voz.is_empty()
		"sem_ferramenta/ferramenta": return true
		"sem_mic/ferramenta": return x == "mic"
		"dela/reportar": return x == v.c
		"um_por_vez/reportar": return s.lavadores.estado in ["indo", "limpando"] or not s.lavadores.fila.is_empty()
		"maximo/reportar": return r.conta >= int(v.n)
		"licenca/reportar": return not r.feito
		"nao_repete/reportar": return x == r.ult_c
		"sem_nome/pergunta": return x == "QUEM"
		"ninguem/abrir": return true
		"primeiro/nao_abrir": return not r.feito
		"confere/abrir", "confere/nao_abrir": return not s.guarita.visita.get("viu0", false)
	return false


## O que a regra pede que se faça agora: [[acao, x], …]. A primeira é a mais urgente.
func deve(s: NightSim) -> Array:
	var out := []
	for r in hoje:
		if not vale(s, r):
			continue
		match r.tipo:
			"olha_hora":
				if r.visto < 2.0:
					out.append(["olhar", r.v.c])
			"primeira":
				if r.espera:
					out.push_front(["olhar", r.v.c])
			"vira_hora":
				if r.espera:
					out.push_front(["virar", "janela"] if r.v.onde == "janela" else ["olhar", "guarita"])
			"janela_hora":
				if r.visto < 1.0:
					out.append(["virar", "janela"])
			"radio_off":
				if s.guarita.radio:
					out.push_front(["radio", false])
			"van":
				if r.espera:
					out.push_front(["olhar", "frente"])
			"telefone":
				if not s.guarita.toque.is_empty():
					out.push_front(["atender", null])
			"confere":
				if not s.guarita.visita.is_empty() and not s.guarita.visita.get("viu0", false):
					out.push_front(["olhar", "guarita"])
			"licenca":
				if not r.feito:
					out.append(["olhar", r.v.c])
	return out


## A câmera está coberta por uma tira de papel: hoje ninguém olha para ela a esta hora.
func tapada(s: NightSim, c: String) -> bool:
	return hoje.any(func(r): return (r.tipo == "nao_olha" and r.v.c == c or r.tipo == "pares" and c != "guarita" and _num(s, c) % 2 != int(r.v.par)) and vale(s, r))


## A seta de trocar de câmera não para aqui: proibida agora, vizinha, ou a de onde você acabou de sair.
func barra(s: NightSim, c: String) -> bool:
	return hoje.any(func(r): return r.tipo in ["nao_olha", "pares", "vizinhas", "volta"] and vale(s, r) and _fere(s, r, "olhar", c))


# ── o que a regra muda no sorteio e na conta ──
## Esta mudança não conta hoje: o cômodo é dela, ou "hoje porta aberta é normal".
func livra(d: Dictionary, c: String) -> bool:
	return d.tipo != "invasor" and hoje.any(func(r): return (r.tipo == "dela" and r.v.c == c) or (r.tipo == "normal" and r.v.tipo == d.tipo))


## Quanto pesa a mais no sorteio, para a regra ter o que fazer.
func puxa(d: Dictionary, c: String) -> float:
	var p := 1.0
	for r in hoje:
		match r.tipo:
			"corpo": p *= 3.0 if d.tipo == "corpo" else 1.0
			"normal": p *= 2.5 if d.tipo == r.v.tipo else 1.0
			"resolve": p *= 3.0 if c == r.v.c and not r.feito else 1.0
			"dobro": p *= 1.6 if c == r.v.c else 1.0
	return p


## Coisa errada que pesa em dobro no cômodo de hoje.
func a_mais(s: NightSim) -> int:
	var r := da("dobro")
	return 0 if r.is_empty() else s.ativas.filter(func(a): return a.conta and a.comodo == r.v.c).size()


# ── quebrar e cumprir ──
func _quebra(s: NightSim, r: Dictionary) -> void:
	if s.t < LEITURA or s.t - r.ult < CARENCIA or s.acabou != "":
		return
	r.ult = s.t
	r.quebras += 1
	_limpa = false
	var perdoada := false
	if s.perdoes > 0:
		s.perdoes -= 1
		perdoada = true
	else:
		s.cerco.empurra(s, int(r.d.get("passos", 1)), CHAMA)
	s.avisa("regra", {"id": r.id, "como": "perdoada" if perdoada else "quebrou", "v": r.v})


func _cumpre(s: NightSim, r: Dictionary, passos: int, seg: float) -> void:
	r.feito = true
	s.cerco.empurra(s, -passos, seg)
	s.avisa("regra", {"id": r.id, "como": "cumpriu", "v": r.v})


## As que você guardou até o fim: não quebrou nenhuma vez, e a tarefa dela foi feita.
func guardadas() -> Array:
	return hoje.filter(func(r): return r.quebras == 0 and (r.tipo != "resolve" or r.feito))


## Quantos vales elas rendem.
func paga() -> int:
	return guardadas().reduce(func(a, r): return a + int(r.d.get("paga", 5)), 0)


# ── o que acontece ──
func passo(s: NightSim, dt: float) -> void:
	if hoje.is_empty():
		return
	var h := int(s.hora() + 0.0001)
	if h != _hora and h < 6:
		_hora = h
		_virou_hora(s)
	for r in hoje:
		_confere(s, r, dt)


func _virou_hora(s: NightSim) -> void:
	for r in hoje:
		match r.tipo:
			"olha_hora", "janela_hora":
				if r.visto < (2.0 if r.tipo == "olha_hora" else 1.0) and vale(s, r):
					_quebra(s, r)
				r.visto = 0.0
			"minimo":
				if r.conta < int(r.v.n) and s.hora() > s.comeca + 1.5:      # na primeira hora a casa ainda está quieta
					_quebra(s, r)
				r.conta = 0
			"maximo", "janela_max":
				r.conta = 0
			"primeira":
				r.espera = not (s.lado == "monitor" and s.camera == r.v.c)
			"vira_hora":
				r.espera = true
				r.ate = s.t + float(r.v.seg)
			"resolve":
				if not r.feito and int(s.hora() + 0.0001) >= int(r.v.ate) and r.quebras == 0:
					_quebra(s, r)
	if _limpa and hoje.any(func(r): return r.tipo != "mod"):
		s.cerco.empurra(s, -1, 60.0)
		s.avisa("regra", {"id": "", "como": "hora", "v": {}})
	_limpa = true


func _confere(s: NightSim, r: Dictionary, dt: float) -> void:
	var v: Dictionary = r.v
	var agora := vale(s, r)
	var olhando := s.lado == "monitor" and not s.guarita.queda
	match r.tipo:
		"nao_olha", "pares":
			var proibida: bool = s.camera == v.c if r.tipo == "nao_olha" else _num(s, s.camera) % 2 != int(v.par)
			r.visto = r.visto + dt if agora and olhando and proibida else 0.0
			if r.visto > 1.6:                                          # dá tempo de sair: quem estava nela quando a hora virou, ou o monitor que troca sozinho
				_quebra(s, r)
		"olha_hora":
			if olhando and s.camera == v.c:
				r.visto += dt
		"janela_hora":
			if s.lado == "janela":
				r.visto += dt
		"demora":
			if not olhando:
				r.base = s.t
			elif s.t - maxf(s.t_cam, float(r.base)) > float(v.seg):
				r.base = s.t
				if agora:
					_quebra(s, r)
		"vira_hora":
			if r.espera and (s.lado == "janela" if v.onde == "janela" else s.vendo("guarita")):
				r.espera = false
			elif s.guarita.queda:                                      # no escuro não dá para olhar nada
				r.ate += dt
			elif r.espera and s.t > r.ate:
				r.espera = false
				_quebra(s, r)
		"radio_off":
			r.visto = r.visto + dt if agora and s.guarita.radio else 0.0
			if r.visto > 12.0:
				r.visto = 0.0
				_quebra(s, r)
		"sem_ferramenta":
			r.visto = r.visto + dt if agora and s.ligadas.values().has(true) else 0.0
			if r.visto > 6.0:
				r.visto = 0.0
				_quebra(s, r)
		"corpo":
			for a in s.ativas:
				if a.conta and a.tipo == "corpo" and not a.get("cobrou", false) and s.t - a.nasceu > float(v.seg):
					a["cobrou"] = true
					if not s.chamada(a.n):
						_quebra(s, r)
		"van":
			var e := s.lavadores.estado
			if e == "voltando" and r.antes != "voltando":
				r.espera = true
				r.ate = INF
			elif e == "van" and r.antes == "voltando":
				r.ate = s.t + float(v.seg)
			elif e == "indo":
				r.espera = false
			r.antes = e
			if r.espera and s.vendo("frente"):
				r.espera = false
			elif r.espera and s.t > r.ate:
				r.espera = false
				_quebra(s, r)
		"casa_limpa":
			r.visto = r.visto + dt if agora and s.total > 0 and s.contam() == 0 else 0.0
			if r.visto > float(v.seg):
				r.visto = 0.0
				_quebra(s, r)
		"licenca":
			if s.vendo(v.c):
				r.feito = true
		"resolve":
			_traz(s, r)


## A tarefa pede coisa errada naquele cômodo: se o sorteio não levou nada para lá, a casa leva.
func _traz(s: NightSim, r: Dictionary) -> void:
	if r.feito or r.nasceram >= int(r.v.n):
		return
	var fim := s.hora_s("%02d:00" % int(r.v.ate)) - 100.0
	if s.t < lerpf(minf(70.0, fim * 0.3), fim, float(r.nasceram) / float(r.v.n)):
		return
	var l := s.director.candidatas(s, func(d): return not d.has("ferramenta") and not d.has("evidencia") and d.grav != "S", r.v.c)
	if not l.is_empty():
		var k := s.director.escolhe(s, l)
		s.nasce(k.def, k.comodo)


func nasceu(c: String) -> void:
	for r in hoje:
		if r.tipo == "resolve" and r.v.c == c:
			r.nasceram += 1


## Trocou de câmera por conta própria.
func olhou(s: NightSim, c: String, de: String, do_monitor: bool) -> void:
	for r in hoje:
		if vale(s, r) and do_monitor and _fere(s, r, "olhar", c) and r.tipo in ["vizinhas", "volta"]:
			_quebra(s, r)
		if r.tipo == "primeira" and r.espera:
			r.espera = false
			if c != r.v.c and vale(s, r):
				_quebra(s, r)
		if r.tipo == "volta":
			r.antes = de


func virou(s: NightSim, para: String) -> void:
	for r in hoje:
		if vale(s, r) and _fere(s, r, "virar", para):
			_quebra(s, r)
		if r.tipo == "janela_max" and para == "janela":
			r.conta += 1


func radio(s: NightSim, on: bool) -> void:
	for r in hoje:
		if r.tipo == "radio_ouve" and vale(s, r) and _fere(s, r, "radio", on):
			_quebra(s, r)


func ligou(s: NightSim, f: String) -> void:
	for r in hoje:
		if vale(s, r) and _fere(s, r, "ferramenta", f):
			_quebra(s, r)


## Um chamado saiu. gente: era para a polícia, e isso nunca fere regra nenhuma.
func reportou(s: NightSim, c: String, toca: Dictionary) -> void:
	for r in hoje:
		if vale(s, r) and not (toca.gente and toca.n.is_empty()) and _fere(s, r, "reportar", c):
			_quebra(s, r)
		if r.tipo == "normal" and not toca.n.is_empty() and s.ativas.all(func(a): return not toca.n.has(a.n) or a.livre):
			_quebra(s, r)
		match r.tipo:
			"maximo", "minimo": r.conta += 1
			"licenca": r.feito = false
			"nao_repete": r.ult_c = c


func limpou(s: NightSim, c: String, quantas: int) -> void:
	for r in hoje:
		if r.tipo == "resolve" and r.v.c == c and not r.feito and r.quebras == 0:
			r.conta += quantas
			if r.conta >= int(r.v.n):
				_cumpre(s, r, 2, 120.0)
		elif r.tipo == "dobro" and r.v.c == c and quantas > 0:
			s.cerco.empurra(s, -1, 30.0)


func perguntou(s: NightSim, k: String) -> void:
	for r in hoje:
		if _fere(s, r, "pergunta", k):
			_quebra(s, r)


func decidiu(s: NightSim, oque: String) -> void:
	for r in hoje:
		match r.tipo:
			"ninguem":
				if oque == "abrir":
					_quebra(s, r)
			"primeiro":
				if not r.feito:
					r.feito = true
					if oque != "abrir":
						_quebra(s, r)
			"confere":
				if oque in ["abrir", "nao"] and not s.guarita.visita.get("viu0", false):
					_quebra(s, r)


## O telefone tocou e ninguém atendeu.
func parou_de_tocar(s: NightSim) -> void:
	var r := da("telefone")
	if not r.is_empty():
		_quebra(s, r)
