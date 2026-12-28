class_name NightSim
extends RefCounted
## Uma noite inteira, sem tela: passo fixo de 0,1 s, gerador com semente, recebe comandos e devolve eventos.
## A mesma semente com os mesmos comandos dá exatamente a mesma noite.

const VISITA := "porta_gua"                              # o lugar da CAM 0 em que fica quem toca o interfone
const DT := 0.1
const FORA := "cam_fora"                                 # a câmera que sai do ar e não volta sozinha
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
var camera := "vo"
var lado := "monitor"                      # monitor | mesa | janela
var t_cam := 0.0
var ligadas := {}                          # ferramentas ligadas: mic, caixa, term, fant
var bateria := 1.0                         # da câmera fantasma
var ativas: Array = []
var eventos: Array = []
var cerco := Cerco.new()
var lavadores := Lavadores.new()
var director := Director.new()
var guarita := Guarita.new()
var roteiro := Roteiro.new()
var ela := Ela.new()
var encara := Encara.new()
var efe := Efeitos.new()                   # o que muda as contas desta noite: melhorias, visitas, regra de hoje
var poderes := Poderes.new()
var regra := RegraNoite.new()              # "só por hoje": as regras que valem numa noite só
var cobertura := 0                         # plantão curto: de 1 a 3, a dificuldade. 0 = a noite é sua, e a história anda
var comeca := 0.0                          # a hora em que o turno começa
var sem_ajuste := false
var pesadelo := false
var tutorial := 0                          # 0 = não; 1 a 4 = passo
var colhidas: Array = []                   # as evidências que este jogador já tem, de outras partidas
var bloqueio := 0.0                        # a linha presa por uma visita (s)
var erros := 0
var so_ele := false                        # já saiu o laudo de quando só o quarto trabalhou
var folha := false                         # o Ademar já contou que na folha de pagamento da equipe são três
var perdoes := 0                           # regras quebradas que ainda passam sem que Ela ande
var de_graca := 0                          # chamados à toa que não contam
var _hora_gratis := -1                     # a última hora em que o primeiro chamado à toa saiu de graça
var chamados := 0
var vistos := {}                           # quem é da casa e a câmera fantasma mostrou: pessoa → [cômodo, ficha, quando]
var idos := {}                             # quem a equipe já tirou de lá: pessoa → até quando não volta
var conhecidos: Array = []                 # quantas pessoas da casa você já reportou nesta noite
var resolvidas := 0
var total := 0
var policia_em := INF
var policia_de := ""
var evidencias: Array = []                 # registradas nesta noite
var arquivo: Array = []                    # páginas de gente (Seu Nelson)
var vultos := Vultos.new()
var avo := Avo.new()
var escuta := Escuta.new()
var limpas: Array = []                     # ids já limpos (fichas do Arquivo)
var quebrou: Array = []                    # regras quebradas
var laudos: Array = []                     # {hora, comodo, linha} e, do que foi resolvido: {ficou: segundos até você apontar, visitas: vezes que abriu a câmera antes, lugar, tipo}
var causa := ""                            # de que você morreu: "" (ela entrou) | encarou | chamados (a equipe veio buscar você)
var quem_matou := ""                       # a aparição que você encarou demais
var tem_doze := false                      # as 12 evidências
var quinto := false
var _n := 0
var _acc := 0.0


func inicia(dados: Dados, n: int, sem: int, op := {}) -> NightSim:
	db = dados
	cobertura = int(op.get("cobertura", 0))
	if cobertura > 0:                                              # o plantão curto sabe de que noite é a casa dele
		n = int(db.noites.cobertura[str(cobertura)].noite)
	noite = n
	semente = sem
	rnd.seed = hash("%d/%d/%d" % [sem, n, cobertura] if cobertura > 0 else "%d/%d" % [sem, n])
	cfg = db.da_noite(n, cobertura)
	comeca = float(cfg.get("comeca", 0))
	cameras = cfg.cameras.duplicate()
	ferramentas = cfg.ferramentas.duplicate()
	dura = (6.0 - comeca) * float(cfg.segundos_por_hora)
	tem_doze = op.get("doze", false) and cobertura == 0
	_melhora(op.get("melhorias", {}))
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
	colhidas = op.get("evid", [])
	cerco.inicia(self)
	encara.inicia(self)
	director.inicia(self, op.get("pesos", {}))
	if tutorial == 0 and op.get("regras", true) is bool:          # na primeira vez, só as regras de sempre
		var q: Array = cfg.regras
		if op.get("regras", true):
			regra.inicia(self, rnd.randi_range(int(q[0]), int(q[1])) + (1 if pesadelo else 0))
	elif op.get("regras") is Array:                                # os testes escolhem
		regra.inicia(self, op.regras.size(), op.regras)
	perdoes = int(efe.soma("perdoa_regra"))
	roteiro.inicia(self)
	vultos.inicia(self)
	escuta.inicia(self, op.get("vozes", []))
	avo.inicia(self, op.get("sonhou", false))
	if ultima():
		dura = hora_s("05:59") + float(cfg.minuto_final)
	return self


## O material do Almoxarifado: {linha: até que nível}.
func _melhora(tem: Dictionary) -> void:
	var quais := []
	for l in db.melhorias.get("linhas", []):
		for i in mini(int(tem.get(l.id, 0)), l.niveis.size()):
			var q: Dictionary = l.niveis[i]
			if q.has("poder"):
				quais.append(q.poder)
			else:
				efe.poe(q)
	poderes.inicia(self, quais)


## É a última noite da história? (o plantão curto usa a casa da Noite 3, mas termina com o sol, como outro qualquer)
func ultima() -> bool:
	return noite == 3 and cobertura == 0


# ── relógio ──
func hora_s(h: String) -> float:
	var p := h.split(":")
	return (int(p[0]) + int(p[1]) / 60.0 - comeca) * float(cfg.segundos_por_hora)


## Hora do jogo em horas (0 a 6), já com o relógio lento das 05:59.
func hora() -> float:
	if t_escolha < INF:
		return minf(6.0, 6.0 - 1.0 / 60.0 + (t - t_escolha) / float(cfg.minuto_final) / 60.0)
	return minf(comeca + t / float(cfg.segundos_por_hora), 6.0)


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
		bateria -= 0.0 if efe.tem("sem_gasto") else DT / (float(cfg.fant_dura) * efe.x("bateria"))
		if floori(t * 2.0) != floori((t - DT) * 2.0):
			Moradores.anota(self)
		if bateria <= 0.0:
			bateria = 0.0
			liga("fant", false)
			avisa("fant_acabou")
	else:
		bateria = minf(1.0, bateria + DT / float(cfg.fant_recarga))
	_tutorial()
	efe.passo(self)
	poderes.passo(self)
	regra.passo(self, DT)
	roteiro.passo(self, DT)
	guarita.passo(self, DT)
	if not poderes.parada(self):                                  # o fôlego: a casa inteira prende a respiração
		ela.passo(self, DT)
		director.passo(self)
		vultos.passo(self)
		avo.passo(self, DT)
		escuta.passo(self)
	lavadores.passo(self)
	if t >= policia_em:
		_policia()
	if acabou != "":
		return
	if not poderes.parada(self):
		cerco.anda(self, DT)
		encara.passo(self, DT)
	if acabou != "":
		return
	for a in ativas:
		if vendo(a.comodo) or a.def.get("viz", []).any(func(v): return vendo(v[0])):      # a porta também se vê do cômodo vizinho
			a.olhada += DT                                             # há coisa que só acontece com alguém olhando
	for a in ativas.duplicate():
		if t >= a.fim and not a_vista(a.def, a.comodo):            # nem o que é só da sua cabeça some na sua frente
			ativas.erase(a)
			avisa("some", {"id": a.id, "comodo": a.comodo, "falsa": a.falsa})
	if cerco.entrou():
		if not poderes.segura(self):
			_fim("contaminado")
	elif t >= dura:
		_fim("transferencia" if ultima() else "sol")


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


## Quantas coisas erradas podem estar na casa ao mesmo tempo, e em cada cômodo, a esta hora.
func max_ativas() -> int:
	return int(_pela_hora(cfg.max_ativas, t)[0])


func por_comodo() -> int:
	return int(_pela_hora(cfg.por_comodo, t)[0])


## Esta coisa já pode acontecer? A força dela já entrou.
func cabe(d: Dictionary) -> bool:
	return float(forcas(t)[int(d.forca) - 1]) > 0.0


## A partir de que segundo ela pode acontecer nesta noite.
func desde(d: Dictionary) -> float:
	for l in cfg.forca:
		if float(l[int(d.forca)]) > 0.0:
			return hora_s(l[0])
	return INF


# ── consultas ──
## O cômodo está na sua frente agora? Conta também enquanto a tela escurece ou o chiado ainda sobe: nada pode surgir nem sumir à vista.
func vendo(c: String) -> bool:
	return lado == "monitor" and camera == c and not lavadores.limpando(c) and not guarita.queda and roteiro.aparece(t) and not fora_do_ar(c)


## Alguma câmera que mostra isto está na sua frente? (uma porta aparece nos dois cômodos)
func a_vista(d: Dictionary, c: String) -> bool:
	return Portas.toma(d, c).any(func(x): return vendo(x[0]))


func sinal(c: String) -> bool:
	return not lavadores.limpando(c) and not guarita.queda and roteiro.volta_luz < 0.0 and t >= roteiro.chuvisco_ate and not fora_do_ar(c)


## Esta câmera morreu, e fica assim até alguém reportar.
func fora_do_ar(c: String) -> bool:
	return ativas.any(func(a): return a.id == FORA and a.comodo == c)


## Tira uma câmera do ar. "quebrou": foi alguém lá dentro que a arrebentou.
func apaga_camera(c: String, quebrou := false) -> void:
	if c != "guarita" and cameras.has(c) and not fora_do_ar(c) and db.por_id.has(FORA):
		nasce(db.por_id[FORA], c, {"quebrou": quebrou, "ao_vivo": lado == "monitor" and camera == c})


func na_sala(c: String) -> Array:
	return ativas.filter(func(a): return a.comodo == c and not a.falsa)


func contam() -> int:
	return ativas.filter(func(a): return a.conta).size()


## O quanto chamam Ela. Objeto pequeno fora do lugar pesa meia coisa errada: são muitos, e custam a ser vistos.
func pesam() -> int:
	var n := 0.0
	for a in ativas:
		if a.conta:
			n += 0.5 if a.grav == "S" else 1.0
	return int(n)


func na_noite(d: Dictionary) -> bool:
	return d.noites.has(float(noite)) or d.noites.has(noite)


func ocupado(c: String, lugar: String) -> bool:
	for a in ativas:
		if a.comodo == c and (a.def.lugar.has(lugar) or lugar.begins_with("tudo_") or a.def.lugar[0].begins_with("tudo_")):
			return true
		var v := Portas.lado(a.def, c)                              # a porta deste cômodo, mexida pelo vizinho
		if not v.is_empty() and (v[1].has(lugar) or lugar.begins_with("tudo_")):
			return true
	return c == "guarita" and lugar == VISITA and not guarita.visita.is_empty()


## O que está na porta da guarita, bem onde fica quem toca o interfone.
func na_porta() -> Array:
	return ativas.filter(func(a): return a.comodo == "guarita" and a.def.lugar.has(VISITA))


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
	var livre: bool = not falsa and regra.livra(d, c)              # hoje isto é normal, ou o cômodo é dela: fica aí, e não conta
	var a := {"n": _n, "id": d.id, "def": d, "comodo": c, "tipo": d.tipo, "grav": d.grav, "nasceu": t, "fim": op.get("fim", INF), "falsa": falsa,
		"conta": not falsa and not livre, "livre": livre, "evidencia": d.get("evidencia", ""), "passo": 0, "visitas": 0, "ao_vivo": op.get("ao_vivo", not falsa and vendo(c)), "quantos": op.get("quantos", 0), "sem": rnd.randi() % 1000, "vista": -1.0, "olhada": 0.0, "quebrou": op.get("quebrou", false)}
	ativas.append(a)
	if not falsa:
		director.usadas[d.id] = true
		total += 0 if livre else 1
		mexeu = t
		regra.nasceu(c)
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


## Alguém já foi chamado para isto?
func chamada(n: int) -> bool:
	return (lavadores.fila + lavadores.atuais).any(func(q): return q.get("n", []).has(n))


## Em que câmeras ainda há coisa errada, na ordem delas. Sem dizer o quê.
func onde_falta() -> Array:
	return cameras.filter(func(c): return ativas.any(func(a): return a.conta and a.comodo == c) or (ela.fora_do_quarto() and ela.comodo == c))


# ── comandos do jogador ──
func olhar(c: String, sozinha := false) -> void:
	if not cameras.has(c):
		return
	if c != camera or lado != "monitor":
		if not sozinha and efe.tem("engana") and lado == "monitor" and rnd.randf() < efe.soma("engana"):      # o Doze ainda acha que o posto é dele
			c = cameras[rnd.randi_range(0, cameras.size() - 1)]
			avisa("troca_sozinha", {"comodo": c})
		if not sozinha:
			regra.olhou(self, c, camera, lado == "monitor")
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
		olhar(c, true)
	else:
		camera = c
	avisa("troca_sozinha", {"comodo": c})


func virar(para: String) -> void:
	if lado == para:
		return
	regra.virou(self, para)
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
	if on and f == "fant":
		if bateria < float(cfg.get("fant_minimo", 0.25)):
			ligadas["fant"] = false
			return false
	if on:                                                         # uma imagem de cada vez, e um ouvido de cada vez
		for q in {"fant": ["term"], "term": ["fant"], "mic": ["caixa"], "caixa": ["mic"]}.get(f, []):
			ligadas[q] = false
	if on:
		regra.ligou(self, f)
	avisa("ferramenta", {"f": f, "on": on})
	return true


## Quantos chamados a Central segura de uma vez.
func fila_max() -> int:
	return maxi(1, int(cfg.fila_max) + int(efe.soma("fila")))


## O tamanho do alfinete, na largura da imagem.
func raio() -> float:
	return Mira.RAIO * efe.x("raio")


## Fantasma, só para quem já tem a câmera que o mostra (ou a escuta que o ouve): a ferramenta desta aparição, se houver, já chegou?
func tem_com_que_ver(d: Dictionary) -> bool:
	if d.has("ferramenta"):
		return ferramentas.has(d.ferramenta)
	return d.get("tipo", "") != "fantasma" or ferramentas.has("fant")


## Pode mandar? "" = pode; senão, o motivo. "p" é onde o alfinete caiu na imagem, de 0 a 1.
func impede(c: String, p := Vector2(0.5, 0.5)) -> String:
	if c == "guarita" and t_escolha < INF:                         # às 05:59 a Central aceita sempre, mesmo ocupada ou com a fila cheia
		return ""
	if not cameras.has(c):
		return "ocupada"
	if bloqueio > 0.0:
		return "ocupada"
	if lavadores.fila.size() >= fila_max():
		return "fila"
	for q in lavadores.fila + lavadores.atuais:
		if q.comodo == c and Vector2(q.p.x - p.x, (q.p.y - p.y) * Mira.ASP).length() < raio():
			return "repetido"
	if policia_em < INF and Mira.em(self, c, p).gente:
		return "policia"
	return ""


## Apontar um lugar da imagem: a equipe vai ver o que há ali. Num ladrão, quem vem é a polícia; se havia mais alguma coisa no mesmo lugar, vêm os dois.
func reportar(c: String, p := Vector2(0.5, 0.5)) -> String:
	var m := impede(c, p)
	if m != "":
		avisa("recusado", {"motivo": m, "comodo": c, "p": p})
		return m
	chamados += 1
	if c == "guarita" and t_escolha < INF:                         # você aponta para você mesmo
		_fim("lavado")
		return ""
	var toca := Mira.em(self, c, p)
	if toca.gente:
		policia_em = t + 30.0
		policia_de = c
		avisa("policia_chamada", {"comodo": c, "p": p})
		if toca.n.is_empty() and not toca.ela and toca.mora.is_empty():
			return ""
	var ch := lavadores.chama(self, c, p)
	ch["n"] = toca.n                                               # o que o alfinete tocou na hora: se mudar de lugar até a equipe chegar, vale do mesmo jeito
	ch["ela"] = toca.ela
	ch["visita"] = toca.visita
	ch["caido"] = toca.caido                                       # um dos nossos, no chão
	ch["mora"] = toca.mora                                         # quem é da casa, visto pela câmera fantasma
	ch["viu"] = _se_ve(c)
	ch["gente"] = Ladroes.aqui(self, c)      # os dois homens mudam de cômodo enquanto a equipe não chega
	ch["porta"] = toca.porta                                       # era por uma porta: quando chegarem, um chamado do outro lado pode já ter resolvido
	ch["equipe"] = _porta_da_equipe(c, p)                          # e esta quem abriu foram eles
	for a in ativas:                                               # o laudo conta até a hora em que você apontou, e não até a equipe chegar
		if toca.n.has(a.n) and not a.has("apontou"):
			a["apontou"] = t
	regra.reportou(self, c, toca)
	avisa("chamado", {"comodo": c, "p": p})
	return ""


## O alfinete caiu numa porta que a própria equipe segura agora?
func _porta_da_equipe(c: String, p: Vector2) -> bool:
	return Portas.da_equipe(self).get(c, {}).keys().any(func(img): return not Mira.onde(db, c, img, noite).is_empty() and Mira.toca(db, c, img, noite, p))


## O que há de verdade à vista neste cômodo: o que é dele e o que o vizinho fez numa porta que aparece aqui.
func _aqui(c: String) -> Array:
	return ativas.filter(func(a): return not a.falsa and (a.comodo == c or not Portas.lado(a.def, c).is_empty()))


## O que a câmera mostra de estranho sem ser aparição: o quinto na van, o chapéu na grade, a visita na porta, Ela na rua, o cômodo que apagou com alguém lá dentro.
## Não há o que limpar, mas avisar disso não é chamar à toa.
func _se_ve(c: String) -> bool:
	if c == "guarita":
		return cerco.passo >= 3 or (not guarita.visita.is_empty() and db.visitantes[guarita.visita.id].gente)
	if c == "frente":
		return quinto or (ultima() and guarita.nelson == "fora" and t >= guarita.chapeu_em)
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
	if e.is_empty() or cobertura > 0 or (int(e.noite) != 0 and int(e.noite) != noite and not e.get("sempre", false)):      # "sempre": o bilhete da cadeira continua lá nas outras noites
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
	if ultima() and not director.usadas.has(d.id) and db.tem_visual(d.id) and not roteiro._ladrao_ali(self, d):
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
## A equipe terminou num cômodo: resolve de uma vez todos os alfinetes que havia ali.
func termina_limpeza(chs: Array) -> void:
	var c: String = chs[0].comodo
	var ids := []
	var linhas := []
	var pontos := []                                               # [[onde, achou alguma coisa ali?], …], para marcar na câmera
	var acertos := 0
	var visitas := []                                              # dois alfinetes na mesma visita são um acerto só
	for ch in chs:
		var agora := Mira.em(self, c, ch.p)
		var certas := ativas.filter(func(a): return not a.falsa and a.conta and a.tipo != "invasor" and (ch.n.has(a.n) or agora.n.has(a.n)))
		for a in certas:                                           # a porta é a mesma: fechada aqui, está fechada lá
			ativas.erase(a)
			ids.append(a.id)
			_laudo(c, "LAUDO_" + a.id, a)
			if not limpas.has(a.id):
				limpas.append(a.id)
			if a.id == "lav_quarto":
				roteiro.sai_tres = {}
				lavadores.quantos = 4
		resolvidas += certas.size()
		if not certas.is_empty():
			regra.limpou(self, c, certas.size())
		var certo := not certas.is_empty()
		var linha := ""
		if ela.solta and ela.comodo == c and (ch.ela or agora.ela):
			if c == "vo":
				if not certo:
					linha = "LAUDO_ELA_JA"
			else:
				ela.levada(self)
				ids.append("ela_anda")
				_laudo(c, "LAUDO_ela_anda")
				if not limpas.has("ela_anda"):
					limpas.append("ela_anda")
				resolvidas += 1
				total += 1
				certo = true
		elif ch.ela and ids.has("ela_anda"):                       # outro alfinete nela: já foi levada nesta visita
			certo = true
		if ch.visita != "":                                        # quem estava na porta não era gente, e você viu
			if not visitas.has(ch.visita):
				visitas.append(ch.visita)
				if guarita.visita.get("id", "") == ch.visita:
					guarita.decide(self, "equipe")
				_laudo(c, "LAUDO_VISITA_FALSA")
				resolvidas += 1
				total += 1
			certo = true
		for f in ch.get("mora", []):                               # não é ocorrência, mas você viu alguém e apontou: a equipe pede licença, e a pessoa sai dali
			certo = true
			if float(idos.get(f.pessoa, 0.0)) > t:
				continue
			for q in f.gente:
				idos[q] = t + Moradores.FICA_FORA
			_laudo(c, "LAUDO_MORA_" + f.pessoa)
			if not conhecidos.has(f.pessoa):                          # a primeira vez de cada um conta na nota
				conhecidos.append(f.pessoa)
				resolvidas += 1
				total += 1
		if not certo and linha == "" and not ch.get("caido", []).is_empty():
			if lavadores.caidos.any(func(q): return q.comodo == c and lavadores.preso(self, q)):
				linha = "LAUDO_CAIDO"                                  # o que o derrubou ainda está ali
			else:
				certo = true
				_laudo(c, "LAUDO_LEVANTOU")
		pontos.append([ch.p, certo])
		if certo:
			acertos += 1
		elif linha == "":
			linha = _porque_nada(c, ch)
		if linha != "" and not linhas.has(linha):
			linhas.append(linha)
			_laudo(c, linha)
	for a in ativas.duplicate():                                   # eles veem que ali não tinha nada
		if a.falsa and (a.comodo == c or not Portas.lado(a.def, c).is_empty()):
			ativas.erase(a)
	if acertos > 0 and lavadores.so_ele() and not so_ele:           # os três estão fora, e mesmo assim alguém limpou
		so_ele = true
		_laudo(c, "LAUDO_SO_ELE")
	lavadores.recolhe(self, c)
	avisa("laudo", {"comodo": c, "certo": acertos > 0, "ids": ids, "linha": linhas[0] if not linhas.is_empty() else "", "pontos": pontos})
	roteiro.ao_sair(self, c)
	if tutorial > 0:
		_passo_tutorial(c, acertos > 0)


## A equipe foi lá à toa? (com o Amigo na Central, ela percebe logo e sai mais cedo)
func a_toa(chs: Array) -> bool:
	return chs.all(func(ch): return ch.get("n", []).is_empty() and not ch.get("ela", false) and ch.get("visita", "") == "" and ch.get("mora", []).is_empty() and ch.get("caido", []).is_empty() and not ch.get("viu", false) and not ch.get("outro", false))


## O alfinete não achou nada. Por quê? O laudo diz o que houve; só o chamado à toa conta erro.
func _porque_nada(c: String, ch: Dictionary) -> String:
	if ch.get("outro", false):                                       # não foi você quem chamou
		return "LAUDO_OUTRO"
	if ativas.any(func(a): return a.livre and ch.n.has(a.n)):       # hoje isso não era para reportar: a regra já cobrou quando você chamou
		return "LAUDO_HOJE_NAO"
	if ch.ela or roteiro.relances.any(func(r): return r.comodo == c and ch.t <= r.fim + 10.0 and ch.t >= r.ini):      # você apontou Ela, e quando a equipe chegou já não estava lá
		return "LAUDO_ela_relance"
	if ch.get("porta", false) or not ch.n.is_empty():
		return "LAUDO_PORTA_JA"                                    # resolvida enquanto eles vinham: pela câmera do outro lado, ou por outro alfinete
	if _aqui(c).any(func(a): return a.conta and a.tipo != "invasor") or (ela.fora_do_quarto() and ela.comodo == c):
		if noite > 1:                                              # tem coisa errada ali, mas não onde você apontou. Na primeira noite, não vale como erro
			_erra()
		return "LAUDO_LUGAR_ERRADO"
	if ch.get("gente", false) or _aqui(c).any(func(a): return a.tipo == "invasor"):
		return "LAUDO_E_GENTE"                                     # os bandidos: a equipe avisa quem é que resolve, e não conta erro
	if ch.get("equipe", false):
		return "LAUDO_PORTA_NOS"
	if ch.get("viu", false):
		return "LAUDO_NAO_SAI"
	if vultos.recente(c, ch.t):                                      # quem correu por ali não ficou para esperar
		return "LAUDO_VULTO"
	_erra()
	return "LAUDO_NADA_%d" % rnd.randi_range(1, 5)


## a: a aparição resolvida, para dizer quanto tempo ela ficou ali e quantas vezes você passou por ela sem ver.
func _laudo(c: String, linha: String, a := {}) -> void:
	var l := {"hora": relogio(), "comodo": c, "linha": linha}
	if not a.is_empty():
		l.merge({"ficou": float(a.get("apontou", t)) - a.nasceu, "visitas": maxi(0, int(a.visitas) - (0 if a.ao_vivo else 1)), "lugar": a.def.lugar[0] if a.comodo == a.def.comodo or a.def.comodo == "*" else "", "tipo": a.tipo})
	laudos.append(l)


## Um chamado à toa. Não há limite nem trava: o preço é o tempo que a equipe gastou, e meia aparição na nota.
func _erra() -> void:
	if de_graca > 0:                                               # quem abriu a cova três vezes já sabe esperar
		de_graca -= 1
		return
	if efe.tem("perdoa_hora") and int(hora()) != _hora_gratis:       # a mão firme: um engano por hora
		_hora_gratis = int(hora())
		return
	erros += int(efe.x("erro_x"))


func _policia() -> void:
	policia_em = INF
	if not roteiro.band.is_empty() and roteiro.band.fase != "casa":      # eles revistam a casa toda: o laudo diz onde o acharam
		var ladrao: Dictionary = roteiro.band
		var onde: String = ladrao.salas[-1]
		var ids: Array = ladrao.ids.duplicate()
		roteiro.policia(self)
		resolvidas += 1
		_laudo(onde, "LAUDO_" + ladrao.ids[-1] + ("_1" if int(ladrao.quantos) == 1 and ladrao.ids[-1] in ["frente_bandidos", "sala_bandidos"] else ""))
		for i in ids:
			if not limpas.has(i):
				limpas.append(i)
		avisa("policia", {"certo": true, "comodo": onde, "ids": ids})
	else:                                                          # tarde demais: a casa já pegou quem entrou
		_laudo(policia_de, "LAUDO_POLICIA_TARDE")
		avisa("policia", {"certo": false, "comodo": policia_de})


# ── primeira noite, primeira vez ──
func _tutorial() -> void:
	if tutorial > 0 and t >= hora_s("01:00"):                       # quem não achou segue sozinho: a aula não segura a noite
		tutorial = 0
		director.prox = maxf(director.prox, t + 6.0)
		avisa("tutorial", {"passo": 4})
	elif tutorial == 1 and t >= 20.0:
		tutorial = 2
		avisa("tutorial", {"passo": 2, "comodo": _facil()})
	elif tutorial == 3 and t >= director.prox:
		tutorial = 0
		_facil()
		director.prox = t + rnd.randf_range(intervalo()[0], intervalo()[1])
		avisa("tutorial", {"passo": 4})


## Para a aula: uma coisa leve que salta aos olhos, sorteada como todas as outras, num cômodo que você não está vendo. Devolve o cômodo.
func _facil() -> String:
	var c := director.candidatas(self, func(d): return int(d.forca) == 1 and d.grav != "S" and d.comodo != "*" and d.comodo != "guarita" and not d.has("ferramenta") and not d.has("evidencia") and d.tipo != "luz")
	if c.is_empty():
		return ""
	var k := director.escolhe(self, c)
	nasce(k.def, k.comodo)
	return k.comodo


func _passo_tutorial(_c: String, certo: bool) -> void:
	if tutorial == 2 and certo:
		tutorial = 3
		director.prox = t + 14.0
		avisa("tutorial", {"passo": 3})


# ── nota ──
func nota(novas := 0) -> Dictionary:
	var n := 100.0 * (resolvidas - 0.5 * erros) / maxf(1.0, total) - 4.0 * maxi(0, cerco.maior - 1) + 3.0 * novas      # cada chamado à toa tira meia aparição: vale igual numa noite curta e numa cheia
	var l := "D"
	for k in [["S", 95], ["A", 85], ["B", 70], ["C", 50]]:
		if n >= k[1]:
			l = k[0]
			break
	return {"valor": snappedf(n, 0.1), "letra": l, "resolvidas": resolvidas, "total": total, "erros": erros, "perto": cerco.maior}
