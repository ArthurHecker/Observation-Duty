class_name Roteiro
extends RefCounted
## Os eventos marcados da noite (data/events.json), cada um na sua hora.

var pend: Array = []                       # {ev, t}
var janelas: Array = []                    # coisas que esperam a hora certa: {tipo, de, ate, comodo}
var relances: Array = []                   # ela esteve ali e já saiu: reportar logo depois não é erro ({comodo, ini, fim})
var trava := -1.0                          # relógio parado às 03:33
var trava_fim := -1.0
var feitos: Array = []                     # ids do que já aconteceu
var sai_tres := {}
var sai_cinco := {}
var band := {}                             # um roubo em curso: {ev, t0, i, fase: muro | dentro | casa, quantos, n, desde, ids, salas, plano, abertas, foge, medo, casa_em}
var chuvisco_ate := -1.0                    # todas as câmeras chiando
var _chiou := -INF                         # quando o chiado começou
var volta_luz := -1.0                      # Hora Morta: quando as câmeras voltam
var _apagou := -INF                        # quando elas começaram a escurecer
var _voltou := -INF                        # e quando começaram a voltar
var _depois := -1.0                        # o chiado já cobriu tudo: agora a coisa muda
const APAGA := 1.8                         # nada apaga nem volta de uma vez: segundos para escurecer
const CLAREIA := 1.2
const SOBE := 0.7                          # segundos para o chiado cobrir a imagem, e para sair dela
var _no_escuro := 0                      # quantas coisas mudam quando a tela já estiver toda apagada
var _aula := false                         # a aula do Ademar está segurando os acontecimentos


func inicia(s: NightSim) -> void:
	pend = Agenda.new().sorteia(s)
	for p in pend:
		if not p.ev.has("etapas"):                                 # um roubo passa por muitos lugares: só os guarda quando começa
			_reserva_ev(s, p.ev, 1)


## Guarda (1) ou solta (−1) os lugares que um acontecimento vai usar. Um roubo é curto e guarda tudo; os outros não prendem a noite inteira
## os lugares "#", que só dizem quais imagens não cabem juntas (tools/cruza.py).
func _reserva_ev(s: NightSim, e: Dictionary, q: int) -> void:
	for id in Dados.imagens(e):
		_reserva(s, id, q, e.has("etapas"))


func _reserva(s: NightSim, id: String, q: int, tudo := false) -> void:
	var d: Dictionary = s.db.por_id[id]
	if d.comodo == "*":
		return
	for x in Portas.toma(d, d.comodo):
		for l in x[1]:
			if l == "ela" or (not tudo and l.begins_with("#")):   # ela é uma só, mas pode aparecer antes da hora marcada
				continue
			var k: String = x[0] + "/" + l
			s.director.reservados[k] = s.director.reservados.get(k, 0) + q


func passo(s: NightSim, dt: float) -> void:
	if s.tutorial > 0 and s.t <= s.hora_s("01:00"):                # na primeira vez, nada atrapalha a aula do Ademar
		_aula = true
	else:
		if _aula:
			_espalha(s)
		for p in pend.duplicate():
			if s.t < p.t:
				break
			var q := _pode(s, p.ev, p.espera)
			if q == "espera":
				p.espera += dt
				continue
			pend.erase(p)
			if q == "vai":
				_faz(s, p.ev)
			elif not p.ev.has("etapas"):
				_reserva_ev(s, p.ev, -1)
	if _no_escuro > 0 and s.t >= _apagou + APAGA:
		s.nascem(_no_escuro)
		_no_escuro = 0
	if volta_luz > 0.0 and s.t >= volta_luz:
		volta_luz = -1.0
		_voltou = s.t
		s.avisa("hora_morta_fim")
	if _depois > 0.0 and s.t >= _depois:
		_depois = -1.0
		_mudou_no_chiado(s)
	for j in janelas.duplicate():
		_janela(s, j)
	_bandidos(s, dt)


## Quanto a imagem das câmeras ainda aparece (1 = tudo, 0 = tela apagada).
func tela(t: float) -> float:
	if volta_luz > 0.0:
		return clampf(1.0 - (t - _apagou) / APAGA, 0.0, 1.0)
	return clampf((t - _voltou) / CLAREIA, 0.0, 1.0)


## A imagem das câmeras ainda está ali? Enquanto a tela escurece, ou o chiado ainda não cobriu tudo, sim.
func aparece(t: float) -> bool:
	return tela(t) > 0.0 and (t < _chiou + SOBE or t >= chuvisco_ate - SOBE)


## O que ficou esperando a aula acabar vem um de cada vez, na mesma ordem, e não tudo junto.
func _espalha(s: NightSim) -> void:
	_aula = false
	var q := s.t + 5.0
	for p in pend:
		if p.t >= q:
			return
		p.t = q
		q += maxf(26.0, float(p.ev.get("ocupa", 0.0)))


## "vai", "espera" (tem outra coisa acontecendo, ou você está olhando bem para lá) ou "desiste".
func _pode(s: NightSim, e: Dictionary, espera: float) -> String:
	if e.acao in ["escolha", "fala", "casa_acorda", "libera", "saem_cinco", "som"]:
		return "vai"
	if e.has("anomalia"):
		var d: Dictionary = s.db.por_id[e.anomalia]
		if (s.a_vista(d, d.comodo) and espera < 20.0) or (Portas.toma(d, d.comodo).any(func(x): return s.lavadores.vem(x[0])) and espera < 60.0):      # nascida no meio da limpeza, a mesma limpeza a levaria sem ninguém ver
			return "espera"
		if _ladrao_ali(s, d) or (espera < 60.0 and _mistura(s, d)):      # quem está roubando não some para dar lugar a outra cena, nem o que você ainda pode resolver
			return "espera"
		if e.get("sempre", false):
			return "vai"
		if s.director.usadas.has(d.id) or s.contam() >= s.max_ativas() or _mistura(s, d):
			return "desiste"
		for a in s.ativas:                                       # o lugar já é de uma evidência: esta cena fica para outra noite
			if a.evidencia != "" and Portas.briga(a.def, a.comodo, d, d.comodo):
				return "desiste" if espera > 25.0 else "espera"
		return "vai"
	if e.acao == "queda" and s.efe.tem("sem_queda"):               # o eletricista passou por aqui
		return "desiste"
	if s.evento_em_curso() or s.t < chuvisco_ate:
		return "espera" if espera < 50.0 or e.get("sempre", false) else "desiste"
	if e.acao in ["outro_na_cadeira", "cadeira_vazia"] and s.vendo("guarita") and espera < 30.0:      # já está lá quando você abre a CAM 0
		return "espera"
	if e.acao == "visita" and espera < (90.0 if s.lavadores.vem("guarita", true) else 45.0) and not s.na_porta().is_empty():      # dá tempo de limpar a porta da guarita antes de alguém tocar
		return "espera"
	return "vai"


## Há no cômodo alguma coisa que não cabe na mesma imagem que esta?
func _mistura(s: NightSim, d: Dictionary) -> bool:
	var meu := Portas.toma(d, d.comodo)
	return s.ativas.any(func(a): return Portas.toma(a.def, a.comodo).any(func(x): return meu.any(func(y): return x[0] == y[0] and x[1].any(func(l): return l.begins_with("#") and y[1].has(l)))))


## Um roubo em curso usa, já usou (a bagunça continua lá) ou ainda vai usar este lugar?
func _ladrao_ali(s: NightSim, d: Dictionary) -> bool:
	if band.is_empty():
		return false
	var l: Array = [] if band.fase == "casa" else band.ev.etapas.map(func(q): return q[0])
	if band.ev.has("corpo") and not band.has("corpo"):
		l.append(band.ev.corpo)
	return l.any(func(id): return Portas.briga(s.db.por_id[id], s.db.por_id[id].comodo, d, d.comodo))


func _faz(s: NightSim, e: Dictionary) -> void:
	s.mexeu = s.t
	if e.has("id"):
		feitos.append(e.id)
	match e.acao:
		"anomalia":
			_reserva(s, e.anomalia, -1)
			s.nasce_id(e.anomalia)
			s.director.respira(s)
		"recado":
			s.avisa("recado", {"fala": e.fala})
		"fala":
			s.avisa("fala", {"fala": e.fala})
		"folha":                                                       # a virada: na folha de pagamento são três
			s.folha = true
			s.avisa("folha", {"fala": e.fala})
		"visita":
			if s.cfg.get("visitantes", true) or e.visita == "cracha_azul":      # o homem do crachá é da história: fica mesmo com a chave desligada
				for a in s.na_porta():                              # o lugar é da visita: o que ainda estiver na porta sai
					if a.conta:
						s.total -= 1
					s.tira(a.n)
				s.guarita.chama_interfone(s, e.visita)
				s.director.respira(s)
		"libera":
			if not s.ferramentas.has(e.ferramenta):
				s.ferramentas.append(e.ferramenta)
			s.avisa("libera", {"ferramenta": e.ferramenta})
			if e.has("fala"):
				s.avisa("fala", {"fala": e.fala})
		"voz_radio":
			s.guarita.fala_radio(s, e.voz, float(e.dura), e.get("evidencia", ""))
		"hora_morta":
			volta_luz = s.t + float(e.escuro)
			_apagou = s.t
			s.avisa("hora_morta", {"dura": e.escuro, "fala": e.get("fala", "")})
			_no_escuro = int(e.anomalias)
			s.director.respira(s)
		"telefone_tres":
			s.guarita.toque = {"ini": s.t, "vezes": 3, "depois": e.regra5}
			s.avisa("telefone", {"vezes": 3, "falso": false})
		"outro_na_cadeira":
			s.guarita.outro = {"ini": s.t, "dura": float(e.dura), "visto": -1.0, "qual": "outro"}
			s.avisa("outro_na_cadeira")
		"cadeira_vazia":
			s.guarita.vazia = {"ini": s.t, "dura": float(e.dura), "visto": -1.0, "qual": "vazia"}
			s.avisa("cadeira_vazia")
		"bandidos":
			_chegam(s, e)
		"queda":
			s.guarita.apaga(s)
			s.director.respira(s)
		"saem_tres":
			sai_tres = {"ate": s.t + float(e.dura_ate)}                # o que ficou para trás espera, parado, até alguém reportar
		"saem_cinco":
			sai_cinco = {"ate": s.t + float(e.dura_ate)}
			janelas.append({"tipo": "cinco", "de": s.t, "ate": s.t + float(e.dura_ate), "comodo": ""})
		"ela_sai":
			_reserva(s, e.anomalia, -1)
			s.nasce_id(e.anomalia)
			if s.cfg.get("ela_anda", true):
				s.ela.comeca(s)
				s.avisa("ela_sai")
		"trava_relogio":
			trava = s.t
			trava_fim = s.t + float(e.dura)
			s.ela.escondida = true
			s.avisa("trava_relogio", {"dura": e.dura})
			janelas.append({"tipo": "destrava", "de": s.t, "ate": trava_fim, "comodo": ""})
		"casa_acorda":
			s.director.pressa = 0.5
			s.director.ate = s.hora_s(e.ate)
			s.avisa("casa_acorda")
		"som":
			s.avisa("som", {"som": e.som, "legenda": e.legenda, "forca": e.forca})
		"lampada":
			s.avisa("lampada", {"dura": e.dura})
		"radio_sozinho":
			if s.guarita.radio and not s.guarita.voz_ativa():
				s.guarita.radio = false
				s.avisa("radio", {"on": false, "sozinho": true})
		"chuvisco":
			_chuvisca(s, float(e.dura))
		"troca_sozinha":
			_troca_sozinha(s)
		"camera_fora":
			var l := s.cameras.filter(func(c): return c != "guarita" and not s.fora_do_ar(c) and not s.lavadores.vem(c, true) and not band.get("salas", []).has(c))
			if not l.is_empty():
				s.apaga_camera(l[s.rnd.randi_range(0, l.size() - 1)])
		"escolha":
			s.comeca_escolha()


## O sinal some por dois ou três segundos. Quando volta, alguma coisa mudou bem no cômodo que você estava olhando.
func _chuvisca(s: NightSim, dura: float) -> void:
	_chiou = s.t
	chuvisco_ate = s.t + dura
	_depois = s.t + dura * 0.5
	s.avisa("chuvisco", {"dura": dura})


func _mudou_no_chiado(s: NightSim) -> void:
	if s.contam() >= s.max_ativas():
		return
	var serve := func(d): return not d.has("ferramenta") and d.tipo != "interferencia" and d.grav != "S" and not d.has("evidencia")
	var c := s.director.candidatas(s, serve, s.camera, true) if s.lado == "monitor" and s.camera != "guarita" else []
	if c.is_empty():
		c = s.director.candidatas(s, serve)
	if not c.is_empty():
		var k := s.director.escolhe(s, c)
		s.nasce(k.def, k.comodo)


## O monitor muda de câmera por conta própria, e para onde ninguém mandou: tem alguma coisa lá.
func _troca_sozinha(s: NightSim) -> void:
	var la := s.ativas.filter(func(a): return a.conta and a.comodo != s.camera and s.cameras.has(a.comodo) and s.sinal(a.comodo))
	var c := ""
	if not la.is_empty():
		c = la[s.rnd.randi_range(0, la.size() - 1)].comodo
	else:
		var k := s.director.candidatas(s, func(d): return not d.has("ferramenta") and d.grav != "S" and not d.has("evidencia"))
		if k.is_empty():
			return
		var q := s.director.escolhe(s, k)
		s.nasce(q.def, q.comodo)
		c = q.comodo
	s.mostra_sozinha(c)


func _janela(s: NightSim, j: Dictionary) -> void:
	match j.tipo:
		"cinco":
			if s.lavadores.quantos == 5 or s.quinto:
				janelas.erase(j)
			elif s.t >= j.ate and s.lavadores.estado == "van":
				janelas.erase(j)
				sai_cinco = {}
				s.quinto = true
				s.avisa("quinto_na_van")
		"destrava":
			if s.t >= j.ate:
				janelas.erase(j)
				trava = -1.0
				s.ela.escondida = false
				if s.ela.solta:
					s.ela.anda(s)
				s.avisa("destrava_relogio")


## A equipe terminou um cômodo: é aqui que a conta pode falhar.
func ao_sair(s: NightSim, comodo: String) -> void:
	if not sai_tres.is_empty() and not sai_tres.has("n") and s.t <= sai_tres.ate and s.lavadores.quantos == 4 and s.lavadores.fora.is_empty() and s.db.caminhos.get(comodo, {}).has("canto"):
		var a := s.nasce(s.db.por_id["lav_quarto"], comodo)
		sai_tres["n"] = a.n
		s.lavadores.quantos = 3
	elif not sai_tres.is_empty() and not sai_tres.has("n") and s.t > sai_tres.ate:
		sai_tres = {}
	if not sai_cinco.is_empty() and s.lavadores.fila.is_empty() and not s.quinto and s.lavadores.quantos == 4 and s.lavadores.fora.is_empty():
		s.lavadores.quantos = 5
		sai_cinco = {}
		s.avisa("saem_cinco")


# ── os de fora ──
## Um roubo. Eles entram pela Frente e passam de cômodo em cômodo (etapas), andando: cada etapa sorteia o caminho deles (Ladroes). Saem por uma porta e
## entram por ela no cômodo seguinte, com ou sem você olhando. A polícia os leva em qualquer etapa. Quem ninguém denuncia fica: a casa pega, e o corpo
## aparece onde ela quis.
const PREGUICA := 14.0                     # com você olhando, o corpo espera até isto (s) para aparecer

func _chegam(s: NightSim, e: Dictionary) -> void:
	band = {"ev": e, "t0": s.t, "i": -1, "fase": "muro", "quantos": int(e.quantos), "n": 0, "desde": s.t, "ids": [], "salas": [], "abertas": {}}
	_reserva_ev(s, e, 1)
	_etapa(s)
	s.director.respira(s)


func _etapa(s: NightSim) -> void:
	band.i += 1
	var d: Dictionary = s.db.por_id[band.ev.etapas[band.i][0]]
	if int(band.n) > 0:
		s.tira(band.n)
		s.total -= 1                                               # é a mesma visita, só mudou de cômodo
		if band.plano.porta != "":                                   # a porta por onde passaram fica aberta
			band.abertas[band.plano.porta] = 1.0
	s.abre_lugar(d)
	band.n = s.nasce(d, d.comodo, {"quantos": band.quantos}).n
	band.desde = s.t
	band.fase = "muro" if band.i == 0 else "dentro"
	band.ids.append(d.id)
	band.salas.append(d.comodo)
	var ultima: bool = band.i == band.ev.etapas.size() - 1
	var dura := float(band.ev.etapas[band.i][1]) * s.rnd.randf_range(0.9, 1.2)
	if ultima and band.ev.has("pega"):                             # a hora em que a casa pega é certa
		dura = maxf(20.0, s.hora_s(band.ev.pega) - s.t)
	band["plano"] = Ladroes.plano(s.db, d.id, band.salas[-2] if band.i > 0 else "", "" if ultima else String(s.db.por_id[band.ev.etapas[band.i + 1][0]].comodo), dura, int(band.quantos), int(s.rnd.randi()), band.abertas)
	s.avisa("bandidos", {"fase": band.fase, "comodo": d.comodo, "de": band.salas[-2] if band.i > 0 else "", "i": band.i, "quantos": band.quantos})


func policia(s: NightSim) -> void:
	if band.is_empty():
		return
	var de: String = band.salas[-1]
	s.tira(band.n)
	_larga(s)
	band = {}
	s.avisa("bandidos", {"fase": "fogem", "comodo": de})


## O roubo acabou: os lugares por onde eles passaram, e os que não chegaram a usar, voltam a ser de qualquer coisa.
func _larga(s: NightSim) -> void:
	if band.get("largou", false):
		return
	band["largou"] = true
	for q in band.ev.etapas:
		_reserva(s, q[0], -1, true)
	if band.ev.has("corpo"):
		_reserva(s, band.ev.corpo, -1, true)


func _bandidos(s: NightSim, dt: float) -> void:
	if band.is_empty():
		return
	if band.fase == "casa":
		_casa(s)
		return
	if band.has("foge"):                                           # correndo: a polícia já está na porta
		return
	if s.policia_em - s.t < Ladroes.SIRENE and not band.has("medo"):
		band["foge"] = {"t": s.t, "quem": Ladroes.fuga(s.db, band.salas[-1], Ladroes.figuras(s, band.salas[-1]), band.plano.volta, int(s.rnd.randi()))}
		s.avisa("bandidos", {"fase": "sirene", "comodo": band.salas[-1], "quantos": band.quantos})
		return
	if band.has("medo"):
		if s.t - band.medo >= Ladroes.MEDO:
			s.tira(band.n)
			band.fase = "casa"
			band["casa_em"] = s.t
			s.cerco.empurra(s, 1, 60.0)
			s.avisa("bandidos", {"fase": "casa", "comodo": band.salas[-1], "quantos": band.quantos, "arrasta": band.ev.get("arrasta", false)})
		return
	for a in s.ativas:
		if a.n == band.n and int(a.get("fase", 0)) > 0:              # um deles viu a câmera: o roubo para enquanto ele vem até ela
			band.desde += dt
			return
	if s.t - band.desde < float(band.plano.dura):
		return
	if band.i < band.ev.etapas.size() - 1:
		_etapa(s)
		return
	band["medo"] = s.t                                             # ele ouviu alguma coisa atrás dele
	s.avisa("bandidos", {"fase": "medo", "comodo": band.salas[-1], "quantos": band.quantos})


## A casa pegou quem entrou. O que sobra dele aparece uns segundos depois, e fica até alguém reportar.
func _casa(s: NightSim) -> void:
	var q: float = s.t - band.casa_em
	var e: Dictionary = band.ev
	if e.has("corpo") and not band.has("corpo"):
		var d: Dictionary = s.db.por_id[e.corpo]
		if q >= float(e.get("demora", 9.0)) and not s.lavadores.limpando(d.comodo) and (not s.vendo(d.comodo) or q >= float(e.get("demora", 9.0)) + PREGUICA):
			_larga(s)
			band["corpo"] = true
			s.abre_lugar(d)                                          # daqui em diante o lugar é dele
			s.nasce(d, d.comodo)
			s.avisa("bandidos", {"fase": "corpo", "comodo": d.comodo})
	if q >= 25.0 and (band.has("corpo") or not e.has("corpo") or q >= 60.0):
		_larga(s)
		s.avisa("bandidos", {"fase": "fim", "arrasta": e.get("arrasta", false)})
		band = {}
