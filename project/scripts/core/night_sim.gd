class_name NightSim
extends RefCounted
## Uma noite inteira, sem tela: passo fixo de 0,1 s, gerador com semente, recebe comandos e devolve eventos.
## A mesma semente com os mesmos comandos dá exatamente a mesma noite.

const CALCADA := ["rua", "muro", "portao"]              # perto do interfone: onde a CAM 1 mostra quem está tocando
const DT := 0.1
var db: Dados
var noite := 1
var cfg := {}
var rnd := RandomNumberGenerator.new()
var semente := 0
var t := 0.0
var dura := 0.0                            # segundos reais da noite (sem o minuto final esticado)
var t_escolha := INF
var mexeu := 0.0                           # a última vez que a casa fez alguma coisa
var acabou := ""                           # "" | sol | contaminado | transferencia | lavado | olhos
var cameras: Array = []
var ferramentas: Array = []
var tipos: Array = []
var camera := "vo"
var lado := "monitor"                      # monitor | mesa | janela
var t_cam := 0.0
var ligadas := {}                          # ferramentas ligadas: ir, mic, term, fant
var bateria := 1.0                         # da câmera fantasma
var ativas: Array = []
var eventos: Array = []
var cerco := Cerco.new()
var lavadores := Lavadores.new()
var director := Director.new()
var guarita := Guarita.new()
var roteiro := Roteiro.new()
var ela := Ela.new()
var sem_ajuste := false
var pesadelo := false
var tutorial := 0                          # 0 = não; 1 a 4 = passo
var ja: Array = []                         # acontecimentos que este jogador já viveu em outras partidas (só os que ensinam, as conversas e as cenas da história)
var bloqueio := 0.0
var erros := 0
var erros_t: Array = []
var chamados := 0
var resolvidas := 0
var total := 0
var policia_em := INF
var policia_de := ""
var policia_tarde := false                  # na hora da ligação a casa já tinha pegado quem entrou
var policia_viu := false                    # na hora da ligação havia mesmo alguma coisa à vista, mesmo sem ser aparição
var evidencias: Array = []                 # registradas nesta noite
var arquivo: Array = []                    # páginas de gente (Seu Nelson)
var limpas: Array = []                     # ids já limpos (fichas do Arquivo)
var quebrou: Array = []                    # regras quebradas
var laudos: Array = []                     # {hora, comodo, linha, era: o tipo certo, quando você disse um vizinho}
var vizinhas := 0                          # resolvidas com o tipo vizinho: valem um pouco menos
var _depois := {}                          # tipos que só entram no painel mais tarde: tipo → segundo
var tem_doze := false                      # as 12 evidências
var quinto := false
var _n := 0
var _acc := 0.0


func inicia(dados: Dados, n: int, sem: int, op := {}) -> NightSim:
	db = dados
	noite = n
	semente = sem
	rnd.seed = hash("%d/%d" % [sem, n])
	cfg = db.da_noite(n)
	cameras = cfg.cameras.duplicate()
	ferramentas = cfg.ferramentas.duplicate()
	tipos = cfg.tipos.duplicate()
	for k in cfg.get("tipos_depois", {}):
		_depois[k] = hora_s(cfg.tipos_depois[k])
	dura = 6.0 * float(cfg.segundos_por_hora)
	tem_doze = op.get("doze", false)
	pesadelo = op.get("pesadelo", false)
	if pesadelo:
		cfg.cerco = cfg.cerco.merged({"vidro_seg": float(cfg.cerco.vidro_seg) * float(db.noites.pesadelo.vidro_x)}, true)
		cfg.alucinacao = db.noites.pesadelo.alucinacao
		sem_ajuste = true
	else:                                                         # perdeu esta noite da última vez: um pouco mais de tempo com ela no vidro
		var folga: float = mini(int(op.get("perdeu", 0)), int(cfg.alivio.max)) * float(cfg.alivio.seg)
		cfg.cerco = cfg.cerco.merged({"vidro_seg": float(cfg.cerco.vidro_seg) + folga}, true)
	if op.get("tutorial", false):
		tutorial = 1
	ja = op.get("ja", [])
	cerco.inicia(self)
	director.inicia(self, op.get("recentes", []))
	roteiro.inicia(self)
	if noite == 3:
		dura = hora_s("05:59") + float(cfg.minuto_final)
	return self


# ── relógio ──
func hora_s(h: String) -> float:
	var p := h.split(":")
	return (int(p[0]) + int(p[1]) / 60.0) * float(cfg.segundos_por_hora)


## Hora do jogo em horas (0 a 6), já com o relógio lento das 05:59.
func hora() -> float:
	if t_escolha < INF:
		return minf(6.0, 6.0 - 1.0 / 60.0 + (t - t_escolha) / float(cfg.minuto_final) / 60.0)
	return minf(t / float(cfg.segundos_por_hora), 6.0)


## A hora por dentro ("HH:MM:SS"). Quem joga só vê a hora cheia (Letreiro.so_hora); travado, o relógio mostra 03:33.
func relogio() -> String:
	if roteiro.trava >= 0.0:
		return "03:33"
	var s := int(hora() * 3600.0 + 0.0001)
	return "%02d:%02d:%02d" % [s / 3600, s / 60 % 60, s % 60]


# ── andamento ──
func avanca(dt: float) -> void:
	_acc += dt
	while _acc >= DT and acabou == "":
		_acc -= DT
		tick()


func tick() -> void:
	if acabou != "":
		return
	t += DT
	bloqueio = maxf(0.0, bloqueio - DT)
	if ligadas.get("fant", false) and lado == "monitor":
		bateria -= DT / float(cfg.fant_dura)
		if bateria <= 0.0:
			bateria = 0.0
			liga("fant", false)
			avisa("fant_acabou")
	else:
		bateria = minf(1.0, bateria + DT / float(cfg.fant_recarga))
	if not _depois.is_empty():
		_tipos_novos()
	_tutorial()
	roteiro.passo(self, DT)
	guarita.passo(self, DT)
	ela.passo(self, DT)
	director.passo(self)
	lavadores.passo(self)
	if t >= policia_em:
		_policia()
	cerco.anda(self, DT)
	for a in ativas.duplicate():
		if t >= a.fim and not a_vista(a.def, a.comodo):            # nem o que é só da sua cabeça some na sua frente
			ativas.erase(a)
			avisa("some", {"id": a.id, "comodo": a.comodo, "falsa": a.falsa})
	if cerco.entrou():
		_fim("contaminado")
	elif t >= dura:
		_fim("transferencia" if noite == 3 else "sol")


## Na primeira noite o painel começa só com o que tem explicação: o resto entra com a hora.
func _tipos_novos() -> void:
	var novos := _depois.keys().filter(func(k): return t >= _depois[k])
	if novos.is_empty():
		return
	for k in novos:
		_depois.erase(k)
		if not tipos.has(k):
			tipos.append(k)
	avisa("tipos", {"novos": novos})


func _fim(como: String) -> void:
	acabou = como
	avisa("fim", {"como": como})


func avisa(e: String, d := {}) -> void:
	d["e"] = e
	d["t"] = t
	eventos.append(d)


func tira_eventos() -> Array:
	var q := eventos
	eventos = []
	return q


# ── a hora manda ──
## A linha de uma tabela [[hora, …], …] que vale a esta hora.
func _pela_hora(tab: Array, q: float) -> Array:
	var v: Array = tab[0]
	for l in tab:
		if q >= hora_s(l[0]):
			v = l
	return v.slice(1)


## De quanto em quanto tempo alguma coisa muda, agora: [de, até] em segundos.
func intervalo() -> Array:
	return _pela_hora(cfg.intervalo, t) if cfg.intervalo[0] is Array else cfg.intervalo


## Quanto pesa cada força a esta hora: [leve, estranha, medonha]. Peso zero: ainda não pode.
func forcas(q: float) -> Array:
	return _pela_hora(cfg.forca, q)


## Esta coisa já pode acontecer? O tipo dela está no painel e a força dela já entrou.
func cabe(d: Dictionary) -> bool:
	return tipos.has(d.tipo) and float(forcas(t)[int(d.forca) - 1]) > 0.0


## A partir de que segundo ela pode acontecer nesta noite.
func desde(d: Dictionary) -> float:
	var q: float = hora_s(cfg.get("tipos_depois", {}).get(d.tipo, "00:00"))
	for l in cfg.forca:
		if float(l[int(d.forca)]) > 0.0:
			return maxf(q, hora_s(l[0]))
	return INF


# ── consultas ──
## O cômodo está na sua frente agora? Conta também enquanto a tela escurece ou o chiado ainda sobe: nada pode surgir nem sumir à vista.
func vendo(c: String) -> bool:
	return lado == "monitor" and camera == c and not lavadores.limpando(c) and not guarita.queda and roteiro.aparece(t)


## Alguma câmera que mostra isto está na sua frente? (uma porta aparece nos dois cômodos)
func a_vista(d: Dictionary, c: String) -> bool:
	return Portas.toma(d, c).any(func(x): return vendo(x[0]))


func sinal(c: String) -> bool:
	return not lavadores.limpando(c) and not guarita.queda and roteiro.volta_luz < 0.0 and t >= roteiro.chuvisco_ate


func na_sala(c: String) -> Array:
	return ativas.filter(func(a): return a.comodo == c and not a.falsa)


func contam() -> int:
	return ativas.filter(func(a): return a.conta).size()


func na_noite(d: Dictionary) -> bool:
	return d.noites.has(float(noite)) or d.noites.has(noite)


func ocupado(c: String, lugar: String) -> bool:
	for a in ativas:
		if a.comodo == c and (a.def.lugar.has(lugar) or lugar.begins_with("tudo_") or a.def.lugar[0].begins_with("tudo_")):
			return true
		var v := Portas.lado(a.def, c)                              # a porta deste cômodo, mexida pelo vizinho
		if not v.is_empty() and (v[1].has(lugar) or lugar.begins_with("tudo_")):
			return true
	return c == "frente" and CALCADA.has(lugar) and na_calcada()


## Tem gente tocando o interfone, e a CAM 1 mostra quem é.
func na_calcada() -> bool:
	return not guarita.visita.is_empty() and db.visitantes[guarita.visita.id].gente


## O que está no muro ou no portão ficaria embaixo de quem toca o interfone.
func calcada() -> Array:
	return ativas.filter(func(a): return a.comodo == "frente" and a.def.lugar.any(func(l): return CALCADA.has(l)))


## Duas coisas que não cabem juntas no mesmo cômodo: usam o mesmo lugar, ou uma delas toma o cômodo inteiro. Os lugares "#" dizem só que as
## duas imagens se misturam na câmera (tools/cruza.py).
static func cruza(a: Dictionary, b: Dictionary, na_imagem := true) -> bool:
	return a.lugar.any(func(l): return b.lugar.has(l) and (na_imagem or not l.begins_with("#"))) or String(a.lugar[0]).begins_with("tudo_") or String(b.lugar[0]).begins_with("tudo_")


func evento_em_curso() -> bool:
	return guarita.queda or not guarita.visita.is_empty() or roteiro.volta_luz > 0.0 or not roteiro.band.is_empty() or roteiro.trava >= 0.0


# ── nascer e sumir ──
func nasce(d: Dictionary, c: String, op := {}) -> Dictionary:
	_n += 1
	var falsa: bool = op.get("falsa", false)
	var a := {"n": _n, "id": d.id, "def": d, "comodo": c, "tipo": d.tipo, "grav": d.grav, "nasceu": t, "fim": op.get("fim", INF), "falsa": falsa,
		"conta": not falsa, "evidencia": d.get("evidencia", ""), "passo": 0, "visitas": 0, "ao_vivo": op.get("ao_vivo", not falsa and vendo(c)), "quantos": op.get("quantos", 0), "sem": rnd.randi() % 1000, "vista": -1.0}
	ativas.append(a)
	if not falsa:
		director.usadas[d.id] = true
		total += 1
		mexeu = t
	avisa("nasceu", {"id": d.id, "comodo": c, "falsa": falsa, "n": a.n, "tipo": d.tipo, "ao_vivo": a.ao_vivo})
	return a


func nasce_id(id: String) -> Dictionary:
	var d: Dictionary = db.por_id[id]
	if not cameras.has(d.comodo) or not db.tem_visual(id):
		return {}
	abre_lugar(d)
	return nasce(d, d.comodo)


## O lugar é do evento marcado: o que estiver nele sai. Uma prova da história só sai se o lugar for o mesmo, e não porque as imagens se misturam.
func abre_lugar(d: Dictionary) -> void:
	for a in ativas.duplicate():
		if Portas.briga(a.def, a.comodo, d, d.comodo, a.evidencia == ""):
			if a.conta:                                                # saiu sozinha: não era você quem tinha de resolver
				total -= 1
			tira(a.n)


## Duas (ou mais) mudanças de uma vez, em cômodos diferentes: Hora Morta e volta da luz.
func nascem(q: int) -> void:
	var feitos := []
	for i in q:
		var c := director.candidatas(self, func(d): return not d.has("ferramenta") and d.grav != "S").filter(func(k): return not feitos.has(k.comodo))
		if c.is_empty():
			return
		var k := director.escolhe(self, c)
		feitos.append(k.comodo)
		nasce(k.def, k.comodo)


func tira(n: int) -> void:
	for a in ativas:
		if a.n == n:
			ativas.erase(a)
			return


# ── comandos do jogador ──
func olhar(c: String) -> void:
	if not cameras.has(c):
		return
	if c != camera or lado != "monitor":
		camera = c
		t_cam = t
		for a in ativas:
			if a.comodo == c:
				a.visitas += 1
				if a.def.has("passos") and a.visitas > 1 and a.passo < int(a.def.passos) - 1:
					a.passo += 1
					a.grav = ["S", "M", "O"][a.passo]
					if a.passo == int(a.def.passos) - 1:
						avisa("vulto_perto", {"id": a.id, "comodo": c})
	lado = "monitor"


## A câmera trocou sozinha (com você na mesa ou na janela, você só descobre quando volta).
func mostra_sozinha(c: String) -> void:
	if lado == "monitor":
		olhar(c)
	else:
		camera = c
	avisa("troca_sozinha", {"comodo": c})


func virar(para: String) -> void:
	if lado == para:
		return
	lado = para
	t_cam = t
	if para == "janela" and not guarita.outro.is_empty() and guarita.outro.visto >= 0.0:
		quebrou.append(6)
		cerco.empurra(self, 5, 12.0, true)                       # ela está ali, do outro lado do vidro
		cerco.empurra(self, 1, 45.0)
		guarita.outro = {}
		avisa("virou_errado")


func liga(f: String, on: bool) -> bool:
	if not ferramentas.has(f):
		return false
	ligadas[f] = on
	if on and f == "ir":
		ligadas["term"] = false
	if on and f == "term":
		ligadas["ir"] = false
	if on and f == "fant":
		if bateria < float(cfg.get("fant_minimo", 0.25)):
			ligadas["fant"] = false
			return false
		ligadas["ir"] = false
		ligadas["term"] = false
	elif on and f in ["ir", "term"]:
		ligadas["fant"] = false
	avisa("ferramenta", {"f": f, "on": on})
	return true


## Pode mandar? "" = pode; senão, o motivo.
func impede(tipo: String, c: String) -> String:
	if c == "guarita":                                              # às 05:59 a Central aceita sempre, mesmo ocupada ou com a fila cheia
		return "" if t_escolha < INF and camera == "guarita" and tipo == "presenca" else "guarita"
	if bloqueio > 0.0:
		return "ocupada"
	if tipo == "invasor":
		return "policia" if policia_em < INF else ""
	if lavadores.fila.size() >= int(cfg.fila_max):
		return "fila"
	for q in lavadores.fila + ([lavadores.atual] if not lavadores.atual.is_empty() else []):
		if q.comodo == c and q.tipo == tipo:
			return "repetido"
	return ""


func reportar(tipo: String, c: String) -> String:
	var m := impede(tipo, c)
	if m != "":
		avisa("recusado", {"motivo": m})
		return m
	chamados += 1
	if c == "guarita":
		_fim("lavado")
		return ""
	if tipo == "invasor":
		policia_em = t + 30.0
		policia_de = c
		policia_viu = _se_ve(c) or (ela.fora_do_quarto() and ela.comodo == c)
		policia_tarde = roteiro.band.get("fase", "") == "casa" and (c == "corredor" or roteiro.band.salas.has(c))
		avisa("policia_chamada", {"comodo": c})
		return ""
	lavadores.chama(self, c, tipo)
	lavadores.fila[-1]["viu"] = _se_ve(c)
	lavadores.fila[-1]["gente"] = _aqui(c).any(func(a): return a.tipo == "invasor")      # os dois homens mudam de cômodo enquanto a equipe não chega
	lavadores.fila[-1]["porta"] = not Portas.daqui(self, c, tipo).is_empty()      # era por uma porta: quando chegarem, um chamado do outro lado pode já ter resolvido
	lavadores.fila[-1]["equipe"] = Portas.VALE.has(tipo) and Portas.da_equipe(self).has(c)      # e esta quem abriu foram eles
	avisa("chamado", {"comodo": c, "tipo": tipo})
	return ""


## O que há de verdade à vista neste cômodo: o que é dele e o que o vizinho fez numa porta que aparece aqui.
func _aqui(c: String) -> Array:
	return ativas.filter(func(a): return not a.falsa and (a.comodo == c or not Portas.lado(a.def, c).is_empty()))


## O que a câmera mostra de estranho sem ser aparição: o quinto na van, o chapéu na grade, a visita no portão, o cômodo que apagou com alguém lá dentro.
## Não há o que limpar, mas avisar disso não é chamar à toa.
func _se_ve(c: String) -> bool:
	if c == "frente":
		return quinto or (noite == 3 and guarita.nelson == "fora" and t >= guarita.chapeu_em) or (not guarita.visita.is_empty() and db.visitantes[guarita.visita.id].gente)
	return roteiro.band.get("fase", "") == "casa" and (c == "corredor" or roteiro.band.salas.has(c))


func registra(id: String) -> bool:
	if evidencias.has(id) or not evidencia_aqui(id):
		return false
	evidencias.append(id)
	avisa("evidencia", {"id": id})
	return true


## A evidência está à vista agora?
func evidencia_aqui(id: String) -> bool:
	var e: Dictionary = db.evid.get(id, {})
	if e.is_empty() or (int(e.noite) != 0 and int(e.noite) != noite and not e.get("sempre", false)):      # "sempre": o bilhete da cadeira continua lá nas outras noites
		return false
	if e.get("foto", false):
		return true
	if e.get("radio", false):
		return guarita.voz_ativa() and guarita.voz.get("evidencia", "") == id
	if e.get("quinto", false):
		return quinto and t < hora_s(e.ate)
	if e.get("fixa", false):
		return t >= hora_s(e.de)
	return ativas.any(func(a): return a.id == e.anomalia)


## Segurar "registrar" em cima do alçapão fechado (regra 7). Com um ladrão no quarto ele não abre: quem está ali não some para dar lugar.
func olha_alcapao() -> void:
	var d: Dictionary = db.por_id["vo_alcapao_aberto"]
	if noite == 3 and not director.usadas.has(d.id) and db.tem_visual(d.id) and not roteiro._ladrao_ali(self, d):
		quebrou.append(7)
		nasce_id(d.id)
		avisa("alcapao_abre")


func comeca_escolha() -> void:
	t_escolha = t
	avisa("escolha")


func desligar_tudo() -> bool:
	if t_escolha == INF or not tem_doze:
		return false
	_fim("olhos")
	return true


# ── limpeza e laudo ──
func termina_limpeza(ch: Dictionary) -> void:
	var c: String = ch.comodo
	var certas := ativas.filter(func(a): return a.comodo == c and not a.falsa and a.conta and (a.tipo == ch.tipo or a.def.aceita.has(ch.tipo)) and a.tipo != "invasor")
	certas.append_array(Portas.daqui(self, c, ch.tipo).filter(func(a): return a.comodo != c))      # a porta é a mesma: fechada aqui, está fechada lá
	var ids := []
	var eras := {}
	for a in certas:
		ativas.erase(a)
		ids.append(a.id)
		var nome: String = a.tipo if a.comodo == c else "abertura"      # do outro lado, o que se vê é uma porta que mudou
		if ch.tipo != a.tipo and ch.tipo != nome:                 # era de um tipo parecido: resolve do mesmo jeito, e o laudo ensina o nome certo
			vizinhas += 1
			eras[a.id] = nome
		if not limpas.has(a.id):
			limpas.append(a.id)
		if a.id == "lav_quarto":
			roteiro.sai_tres = {}
			lavadores.quantos = 4
	for a in ativas.duplicate():                                   # eles veem que ali não tinha nada
		if a.falsa and (a.comodo == c or not Portas.lado(a.def, c).is_empty()):
			ativas.erase(a)
	var linha := ""
	var certo := not certas.is_empty()
	resolvidas += certas.size()
	if ela.solta and ela.comodo == c and ch.tipo in ["presenca", "aparicao", "fantasma"]:
		if c == "vo":
			if not certo:
				linha = "LAUDO_ELA_JA"
		else:
			ela.levada(self)
			ids.append("ela_anda")
			if not limpas.has("ela_anda"):
				limpas.append("ela_anda")
			resolvidas += 1
			total += 1
			certo = true
	if not certo and linha == "":
		var rel := roteiro.relances.any(func(r): return r.comodo == c and ch.t <= r.fim + 10.0 and ch.t >= r.ini)
		if rel:
			linha = "LAUDO_ela_relance"
		else:
			# tem coisa errada ali, só não é do tipo que você disse: eles contam, e não vale como chamado à toa
			if ch.get("porta", false):
				linha = "LAUDO_PORTA_JA"                       # resolvida enquanto eles vinham, pela câmera do outro lado
			elif _aqui(c).any(func(a): return a.conta and a.tipo != "invasor") or (ela.fora_do_quarto() and ela.comodo == c):
				linha = "LAUDO_TIPO_ERRADO"
			elif ch.get("gente", false) or _aqui(c).any(func(a): return a.tipo == "invasor"):
				linha = "LAUDO_E_GENTE"                        # os bandidos: a equipe avisa quem é que resolve, e não conta erro
			elif ch.get("equipe", false):
				linha = "LAUDO_PORTA_NOS"
			elif ch.get("viu", false) and ch.tipo in ["presenca", "aparicao", "fantasma", "sombra", "corpo", "sumico", "movimento", "luz"]:
				linha = "LAUDO_NAO_SAI"
			else:
				linha = "LAUDO_NADA_%d" % rnd.randi_range(1, 5)
				_erra(ch.t)
	for i in ids:
		_laudo(c, "LAUDO_" + i, eras.get(i, ""))
	if linha != "":
		_laudo(c, linha)
	avisa("laudo", {"comodo": c, "certo": certo, "ids": ids, "linha": linha, "tipo": ch.tipo})
	roteiro.ao_sair(self, c)
	if tutorial > 0:
		_passo_tutorial(c, certo)


func _laudo(c: String, linha: String, era := "") -> void:
	laudos.append({"hora": relogio(), "comodo": c, "linha": linha, "era": era})


func _erra(quando: float) -> void:
	erros += 1
	erros_t.append(quando)
	if erros_t.size() >= int(cfg.erros_max) and erros_t[-1] - erros_t[-int(cfg.erros_max)] < float(cfg.erros_janela):
		bloqueio = float(cfg.bloqueio)
		erros_t.clear()
		avisa("bloqueio", {"dura": bloqueio})


func _policia() -> void:
	policia_em = INF
	var ids := []
	var onde := policia_de
	var ladrao := {}                                                # eles revistam a casa toda: o laudo diz onde o acharam
	if not roteiro.band.is_empty() and roteiro.band.fase != "casa":
		ladrao = roteiro.band
		onde = ladrao.salas[-1]
		ids = ladrao.ids.duplicate()
		roteiro.policia(self)
		resolvidas += 1
	for a in ativas.filter(func(q): return q.comodo == policia_de and not q.falsa and q.conta and q.def.aceita.has("invasor")):      # parecia gente viva: eles vão, revistam, e não tem ninguém
		ativas.erase(a)
		ids.append(a.id)
		if a.tipo != "invasor":
			vizinhas += 1
		_laudo(policia_de, "LAUDO_" + a.id, a.tipo if a.tipo != "invasor" else "")
		resolvidas += 1
	if not ladrao.is_empty():
		_laudo(onde, "LAUDO_" + ladrao.ids[-1] + ("_1" if int(ladrao.quantos) == 1 and ladrao.ids[-1] in ["frente_bandidos", "sala_bandidos"] else ""))
	if not ids.is_empty():
		for i in ids:
			if not limpas.has(i):
				limpas.append(i)
		avisa("policia", {"certo": true, "comodo": onde, "ids": ids})
	elif policia_tarde:                                            # tarde demais: a casa já pegou quem entrou
		_laudo(policia_de, "LAUDO_POLICIA_TARDE")
		avisa("policia", {"certo": false, "comodo": policia_de})
	elif policia_viu or _aqui(policia_de).any(func(a): return a.conta):
		_laudo(policia_de, "LAUDO_POLICIA_VIU" if policia_viu else "LAUDO_POLICIA_OUTRO")
		avisa("policia", {"certo": false, "comodo": policia_de})
	else:
		_erra(t - 30.0)
		_laudo(policia_de, "LAUDO_POLICIA_NADA")
		avisa("policia", {"certo": false, "comodo": policia_de})


# ── primeira noite, primeira vez ──
func _tutorial() -> void:
	if tutorial > 0 and t >= hora_s("01:00"):                       # quem não reportou a geladeira segue sozinho: a aula não segura a noite
		tutorial = 0
		director.prox = maxf(director.prox, t + 6.0)
		avisa("tutorial", {"passo": 4})
	elif tutorial == 1 and t >= 20.0:
		tutorial = 2
		nasce_id("coz_geladeira")
		avisa("tutorial", {"passo": 2})
	elif tutorial == 3 and t >= director.prox and (camera != "sala" or lado != "monitor"):
		tutorial = 0
		nasce_id("sala_poltrona_camera")
		director.prox = t + rnd.randf_range(intervalo()[0], intervalo()[1])
		avisa("tutorial", {"passo": 4})


func _passo_tutorial(_c: String, certo: bool) -> void:
	if tutorial == 2 and certo:
		tutorial = 3
		director.prox = t + 14.0
		avisa("tutorial", {"passo": 3})


# ── nota ──
func nota(novas := 0) -> Dictionary:
	var n := 100.0 * (resolvidas - 0.3 * vizinhas) / maxf(1.0, total) - 2.5 * erros - 4.0 * maxi(0, cerco.maior - 1) + 3.0 * novas
	var l := "D"
	for k in [["S", 95], ["A", 85], ["B", 70], ["C", 50]]:
		if n >= k[1]:
			l = k[0]
			break
	return {"valor": snappedf(n, 0.1), "letra": l, "resolvidas": resolvidas, "total": total, "erros": erros, "perto": cerco.maior}
