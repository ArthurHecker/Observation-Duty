class_name CenaCam
extends RefCounted
## Da simulação para a imagem: monta o que a câmera aberta precisa mostrar agora. Só lê a noite, nunca muda.

var term := false
var fant := false                          # câmera fantasma: mostra quem morreu nesta casa
var dia_forcado := false
var zoom := 1.0                            # quanto a tela aproximou: a cadeira de balanço para quando alguém chega perto
var forca := 1.0                           # força do balanço (0 a 1)
const PISCO := 0.44                        # mudou na sua frente: um engasgo da fita cobre a troca (segundos)
const FRIO := {"fig": "lavador1", "n": 1, "x": 0.74, "y": 3.2, "z": 0.0, "rz": 180.0, "fase": 0.0, "passo": 0.0, "olha": 1.0, "sombra": false}
var mascara := -1.0                        # o último da fila virando a máscara para a câmera (segundos desde que começou)
var _mascaras := 0
var _viagem := -1.0                        # viagem da equipe em que o dado já foi lançado
const MASCARA := 1.9
const PASSADA := 3.4                                              # radianos do passo por metro: uma volta a cada 1,85 m
var lente := 0.0                           # o rosto na lente: já está lá quando a câmera abre, e não se mexe
const LENTE := 0.42                        # quanto ele aparece: transparente, o cômodo continua à vista por trás
const BAFO := 0.55                         # o vidro embaçado em volta dele
const NA_RUA := 0.84                       # quanto dela aparece na rua, na CAM 0: o resto é a calçada atrás
var _fant_t := 0.0                         # há quanto tempo ela está ligada nesta câmera: as figuras surgem devagar
var _fant_c := ""
var viu_fant := ""                         # a ocorrência que só ela mostra e que está na tela agora
var _mora := {}                            # os da casa que ela mostra agora: figura → {f (a ficha de Moradores.em), quanto}
var _antes := {}                           # o que estava parado nesta câmera no quadro anterior: {onde, q, fixos}
var _velho: Array = []                     # e o que estava antes da última troca
var _troca := -1.0                         # quando alguma coisa entrou ou saiu com a câmera aberta
var engasgou := false                      # acabou de acontecer: a tela toca o som da fita e apaga este aviso
const SOLTOS := ["guarita_inclina", "frente_van_vazia", "frente_lugar_0", "frente_lugar_1", "frente_lugar_2"]      # isto muda o tempo todo e não assusta ninguém
var _t := 0.0
var _rnd := RandomNumberGenerator.new()


func passo(s: NightSim, dt: float, vendo: bool) -> void:
	_t += dt
	_vira_mascara(s, dt, vendo)
	_fant_t = _fant_t + dt if fant and vendo and _fant_c == s.camera else 0.0
	if _fant_c != s.camera or _fant_t <= 0.0:
		_mora.clear()
	_fant_c = s.camera
	if _fant_t > 0.0:
		_moradores(s, dt)
	var na_lente := vendo and s.ativas.any(func(a): return a.id == "int_rosto_lente" and a.comodo == s.camera)
	lente = move_toward(lente, LENTE, dt * LENTE / 1.2) if na_lente else 0.0      # surge em pouco mais de um segundo, e fica
	forca = move_toward(forca, 0.0 if zoom > 1.3 else 1.0, dt / (0.9 if zoom > 1.3 else 1.8))


func estado(s: NightSim, c: String, mini := false) -> Dictionary:
	var ve_term := term and not mini
	var ve_fant := fant and not mini
	var tela: float = s.roteiro.tela(s.t)
	var e := {"anoms": [], "sinal": s.lavadores.limpando(c), "queda": s.guarita.queda or tela <= 0.0, "ganho": tela, "term": ve_term, "fant": ve_fant, "atores": [], "luz": Vector4.ONE}
	viu_fant = "" if not mini else viu_fant
	if s.fora_do_ar(c):                                            # não há imagem nenhuma, nem com as ferramentas: só chiado, até alguém reportar
		e["fora"] = true
		_antes = {} if not mini else _antes
		return e
	var outra := gemeo(s, c)
	if outra != "":                                                # esta câmera mostra outro cômodo, como a câmera fantasma o vê: o nome no alto continua o dela
		e.merge({"gemeo": outra, "fant": true}, true)
		if not mini:
			_antes = {}
			for k in s.ativas:
				if k.id == "int_gemeo" and k.comodo == c and s.t - k.nasceu < PISCO:
					e["falha"] = 1.0 - (s.t - k.nasceu) / PISCO
		return e
	for a in s.ativas:
		if a.comodo != c or (a.falsa and mini) or a.n == int(s.roteiro.band.get("n", 0)):      # quem entrou para roubar vem de _roubo
			continue
		if a.ao_vivo and not a.def.vivo and not mini and s.t - a.nasceu < PISCO:
			var u: float = (s.t - a.nasceu) / PISCO
			e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
			if u < 0.5:
				continue
		var quem: Dictionary = s.db.visuais.get(a.id, {}).get("fantasma", {})
		if not quem.is_empty() and (ve_fant or ve_term) and not a.falsa:      # na térmica, um vulto gelado; quem mora na casa não aparece nela
			_quem(s, a, e)
		if s.db.visuais.get(a.id, {}).get("tipo", "") == "fantasma":
			if not mini and not ve_fant and fposmod(s.t - a.nasceu, 6.0) > 5.4:      # a câmera comum não mostra ninguém: só engasga, e é essa a pista
				e["falha"] = 0.45
			continue
		if a.id == "lav_quarto":
			_vem(s, c, a, parado(s.db, c), e)
			continue
		if a.id == "cor_frio":                                        # só a térmica vê: um dos nossos, gelado, parado no meio do corredor
			if ve_term:
				_vem(s, c, a, FRIO, e)
				e["fig_quente"] = -0.95
			continue
		var x := {"id": a.id, "t": float(a.get("em", s.t)) - a.nasceu, "sem": a.sem, "passo": a.passo, "n": a.n, "forca": forca, "vivo": a.ao_vivo and a.def.vivo, "olhada": a.olhada}
		if a.id.begins_with("int_"):
			e["t_camera"] = x.t
			if a.id == "int_repete":
				e["congela"] = true
			if a.id == "int_rosto_lente":
				e["rosto_lente"] = lente * tela                       # apaga e volta junto com a imagem
				e["bafo"] = BAFO * lente / LENTE * tela
		_percebeu(s, a, x)
		e.anoms.append(x)
	for p in Portas.nesta(s, c, mini):                             # a porta que outra câmera também mostra está igual nas duas
		if not e.anoms.any(func(a): return a.id == p.id):
			e.anoms.append(p)
	_roubo(s, c, e)
	if s.ela.visivel_em(s) == c:
		if c == "vo":
			e.anoms.append(_percebeu(s, s.encara.dela(), {"id": Ela.POSES[s.ela.pose], "t": s.t}))
		else:
			var u: float = (s.t - s.ela.desde) / PISCO                 # chegou com a câmera aberta: a falha da fita cobre
			if not mini and u < 1.0:
				e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
			if mini or u >= 0.5:
				e.anoms.append(_percebeu(s, s.encara.dela(), {"id": "ela_anda", "t": s.t, "pos": s.ela.ponto % 2}))
	if ve_fant:
		for k in _mora:
			var m: Dictionary = _mora[k]
			for q in Moradores.quadros(m.f, _t):
				_poe_quem(e, m.f, s.db.fantasmas[k].q, [[q[0], q[1], "m%d" % q[0]]], m.quanto * smoothstep(0.1, 1.5, _fant_t))
	if c == "guarita":
		_guarita(s, e)
	if c == "frente":
		_van(s, e)
	_equipe(s, c, e)
	if s.roteiro.band.get("fase", "") == "casa":
		_casa_pega(s, c, e)
	if not mini:
		olhada(s.encara.olhando, e)
		_cobre(s, c, e)
		if s.avo.aqui(s, c):                                          # a avó, parada na frente da lente. Na telinha não há ninguém
			e["rosto_lente"] = 1.0
			e["rosto_qual"] = "avo"
	return e


## Que outro cômodo aparece na câmera de "c" (a ocorrência int_gemeo), ou "": é sempre o mesmo enquanto dura.
static func gemeo(s: NightSim, c: String) -> String:
	for a in s.ativas:
		if a.id == "int_gemeo" and a.comodo == c and not s.lavadores.limpando(c):
			var l: Array = s.cameras.filter(func(x): return x != c and not x in ["guarita", "frente", "jardim"] and Placas.existe(x))
			return "" if l.is_empty() else l[int(a.n) % l.size()]
	return ""


## A data e a hora escritas na câmera de "c": as da noite, ou as erradas (int_data, int_hora). Devolve [data, hora].
static func letras(s: NightSim, c: String) -> Array:
	var r := [s.cfg.data, s.relogio()]
	for a in s.ativas:
		if a.comodo == c and a.id in ["int_data", "int_hora"]:
			r = Letreiro.errado(a.id, int(a.n), r[0], r[1])
	return r


## Quanto quem percebeu você já se mexeu: [fase, de 0 a 1 até a próxima]; "eu": é esta que está percebendo você agora.
static func _percebeu(s: NightSim, q: Dictionary, x: Dictionary) -> Dictionary:
	if float(q.get("olho", 0.0)) > 0.0:
		x["encara"] = [int(q.fase), s.encara.quanto(q)]
		x["eu"] = not s.encara.olhando.is_empty() and s.encara.olhando.n == int(q.get("n", 0))
	return x


## Quem entrou para roubar: os homens, com a lanterna acesa, e o que já reviraram. As portas que abriram vêm de Portas.nesta.
static func _roubo(s: NightSim, c: String, e: Dictionary) -> void:
	var v := s.vultos.em(s, c)                                       # quem atravessa correndo é só um escuro na forma de gente
	if not v.is_empty():
		v["pose"] = Ladrao.pose(v)
		e.atores.append(v)
		if e.atores.size() == 1:                                       # na térmica, um buraco frio na forma de gente
			e["fig_quente"] = -0.95
	for x in Ladroes.bagunca(s, c):
		e.anoms.append({"id": x.id, "t": x.t, "n": x.n, "aos_poucos": true})
	for f in Ladroes.figuras(s, c):
		f["pose"] = Ladrao.pose(f)
		e.atores.append(f)
		if f.has("mirando") and s.encara.olhando.get("n", 0) == s.roteiro.band.n and int(s.encara.olhando.fase) == Encara.LENTE:      # a mão no vidro: a imagem falha antes de morrer
			e["falha"] = maxf(e.get("falha", 0.0), 0.75 * smoothstep(0.45, 1.0, float(s.encara.olhando.u)))


## Quem é de carne (ou de capuz) e percebeu você vem andando de verdade até perto da câmera, aos trancos.
static func _vem(s: NightSim, c: String, a: Dictionary, quem: Dictionary, e: Dictionary) -> void:
	var q := quem.duplicate()
	var p := Placas.abre(c)
	if float(a.get("olho", 0.0)) > 0.0 and p != null:
		var m := Chega.momento(int(a.fase), s.encara.quanto(a))
		if m[2] < 0.5:                                              # já está do lado de cá da lente
			return
		var ida := Vector2(p.cab.cam.pos[0] - q.x, p.cab.cam.pos[1] - q.y)
		var l := ida.length()
		var anda := (l - Encara.para_em(l)) * smoothstep(0.0, 0.78, m[1])
		q.x += ida.x / maxf(l, 0.01) * anda
		q.y += ida.y / maxf(l, 0.01) * anda
		q["fase"] = anda * PASSADA
		q["passo"] = smoothstep(0.0, 0.2, anda)
	e.atores.append(q)


## Há alguém na imagem, e você está olhando: o foco vai fechando nele e o resto embaça. É só nessa hora que a imagem perde a nitidez. Na última fase,
## o rosto encosta na lente. o = Encara.olhando.
static func olhada(o: Dictionary, e: Dictionary) -> void:
	if o.is_empty() or o.quebra:
		return
	e["desfoco"] = [0.08, 0.30, 0.55, 0.70][int(o.fase)] * (0.4 + 0.6 * float(o.u) if int(o.fase) == 0 else 1.0)
	if int(o.fase) == Encara.LENTE:
		e["rosto_lente"] = maxf(e.get("rosto_lente", 0.0), 0.96 * smoothstep(0.045, 0.085, float(o.u)))
		e["falha"] = maxf(e.get("falha", 0.0), 0.8 * (1.0 - absf(clampf((float(o.u) - 0.065) / 0.035, -1.0, 1.0))))      # a fita engasga na chegada
		e["bafo"] = maxf(e.get("bafo", 0.0), 0.55 * smoothstep(0.2, 0.7, float(o.u)))


## Nada surge nem some num quadro só. O que entrar ou sair com a câmera aberta (quem está na porta, na van ou na sua cadeira, o ladrão que a polícia
## levou, Ela de volta ao quarto) passa por baixo da mesma falha curta da fita: na primeira metade ainda se vê o que havia antes.
func _cobre(s: NightSim, c: String, e: Dictionary) -> void:
	if not s.vendo(c):                                             # sem sinal, no escuro ou de costas, a troca já está coberta
		_antes = {}
		_troca = -1.0
		return
	var fixos: Array = e.anoms.filter(_fixo)
	var tem: Array = e.anoms.map(_nome)
	var onde := "%s %s %s" % [c, term, fant]
	if _antes.get("onde", "") != onde:
		_troca = -1.0
	elif (_troca < 0.0 or s.t - _troca >= PISCO * 0.5) and e.get("falha", 0.0) < 0.5 and (fixos.any(func(a): return not _antes.tem.has(_nome(a))) or _antes.vistos.any(func(a): return not tem.has(_nome(a)))):      # acima disso, quem mudou já trouxe a própria falha. E a segunda mudança dentro da mesma falha não a reinicia: ainda se está vendo a imagem de antes das duas
		_troca = s.t
		_velho = _antes.mostrou                                    # o que estava na tela, e não o que ia aparecer: duas mudanças podem vir quase juntas
		engasgou = true
	_antes = {"onde": onde, "tem": tem, "vistos": e.anoms.filter(func(a): return _fixo(a) or float(a.get("abre", 0.0)) > 0.12)}      # a porta que fecha devagar some já no fim do caminho
	if _troca >= 0.0 and s.t - _troca < PISCO:
		var u: float = (s.t - _troca) / PISCO
		e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
		if u < 0.5:
			var v := _velho.map(_nome)
			e.anoms = _velho + e.anoms.filter(func(a): return not _fixo(a) and not v.has(_nome(a)))
	_antes["mostrou"] = e.anoms.filter(func(a): return _fixo(a) or float(a.get("abre", 0.0)) > 0.12)


static func _nome(a: Dictionary) -> String:
	return "%s %s %s" % ["frente_quinto" if a.id == "frente_so_quinto" else a.id, a.get("n", ""), a.get("qual", "")]


## Porta no meio do caminho, bagunça aparecendo e coisa que já nasce se mexendo não contam como troca: ninguém as vê surgir nem sumir de um quadro para o outro.
static func _fixo(a: Dictionary) -> bool:
	return not (float(a.get("abre", 1.0)) < 1.0 or (a.has("aos_poucos") and float(a.t) < 1.0) or a.get("vivo", false) or SOLTOS.has(a.id))


## Ninguém chamou a polícia: a luz do cômodo falha e quem estava ali some. Quando são dois, a do Corredor também apaga, e fica apagada até o corpo aparecer.
func _casa_pega(s: NightSim, c: String, e: Dictionary) -> void:
	var b: Dictionary = s.roteiro.band
	var q: float = s.t - b.casa_em
	if c == b.salas[-1] and q < 1.0:
		e.luz = Vector4(1, 0, 1, 1)
		e["falha"] = maxf(e.get("falha", 0.0), 1.0 - q)
	if c == "corredor" and b.ev.get("arrasta", false) and not b.has("corpo"):
		e.luz = Vector4(1, 0, 1, 1)


## Os da casa surgem e somem devagar: quando um muda de cômodo, ou quando o lugar dele é tomado.
func _moradores(s: NightSim, dt: float) -> void:
	var estao := Moradores.em(s, s.camera)
	for f in estao:
		if not _mora.has(f.fig):
			_mora[f.fig] = {"f": f, "quanto": 0.0}
		_mora[f.fig].f = f
	for k in _mora.keys():
		var alvo := 0.0
		for f in estao:
			if f.fig == k:
				alvo = f.quanto
		_mora[k].quanto = move_toward(_mora[k].quanto, alvo, dt / 1.2)
		if alvo <= 0.0 and _mora[k].quanto <= 0.0:
			_mora.erase(k)


## Quem está mexendo, ou só estando ali: as figuras de data/fantasmas.json, que surgem devagar. Quem é ocorrência encara a câmera, e é assim que se sabe quem
## reportar; quem só mexe no que a imagem comum também mostra (a cadeira que balança, a televisão) está ocupado com aquilo, e não olha.
func _quem(s: NightSim, a: Dictionary, e: Dictionary) -> void:
	var ja: int = e.get("fantasmas", []).size()
	if quem_esta(e, s.db, a.id, s.noite, float(a.get("em", s.t)) - a.nasceu, int(a.passo), forca, 1.0 if e.term else smoothstep(0.1, 1.5, _fant_t)):
		if s.db.visuais[a.id].get("tipo", "") == "fantasma" and not e.term:
			viu_fant = a.id
		for f in e.fantasmas.slice(ja):
			f["sem"] = a.sem
			_percebeu(s, a, f)


## O mesmo, sem noite nenhuma correndo (é assim que o Arquivo mostra a ocorrência): t = há quanto tempo aconteceu.
static func quem_esta(e: Dictionary, db: Dados, id: String, noite: int, t: float, passo_: int, forca: float, forte: float) -> bool:
	var f: Dictionary = db.visuais.get(id, {}).get("fantasma", {})
	if f.is_empty():
		return false
	if f.get("noites", {}).has(str(noite)):                        # a mesma pessoa, no lugar em que o móvel está nesta noite
		f = f.merged({"fig": f.noites[str(noite)]}, true)
	var fig: Dictionary = db.fantasmas.get(f.fig, {})
	var qs: Array = fig.get("q", [])
	if qs.is_empty():
		return false
	var quais := []                                                # [quadro, quanto, nome do nó]
	var encara: bool = db.visuais[id].get("tipo", "") == "fantasma"
	match f.modo:
		"balanca":                                                  # no mesmo ângulo em que a cadeira está agora
			var v: Dictionary = db.visuais[id]
			var ang: float = float(v.amp) * smoothstep(0.0, float(v.get("entrada", 4.0)), t) * forca * sin(TAU * t / float(v.periodo))
			var vs: Array = fig.get("v", [0])
			var k := 0
			for i in vs.size():
				if absf(float(vs[i]) - ang) < absf(float(vs[k]) - ang):
					k = i
			quais = [[k, 1.0, "b"]]
		"passos":                                                   # quadros: os de cada lugar em que ele para; quem é ocorrência já vem olhando
			var l: Array = f.get("quadros", range(1 if encara else 0, qs.size()))
			quais = [[int(l[mini(passo_, l.size() - 1)]), 1.0, "a"]]
		"parado":
			quais = [[int(f.get("quadros", [0])[0]), 1.0, "a"]]
		"anda":                                                     # o berço que balança, a roda que gira
			for x in Moradores.quadros({"qs": f.quadros, "periodo": float(f.periodo)}, t):
				quais.append([x[0], x[1], "q%d" % x[0]])
		_:
			quais = [[int(f.get("quadros", [0, 1])[1 if encara else 0]), 1.0, "b"]]
	_poe_quem(e, f, qs, quais, forte)
	return true


static func _poe_quem(e: Dictionary, f: Dictionary, qs: Array, quais: Array, forte: float) -> void:
	if not e.has("fantasmas"):
		e["fantasmas"] = []
	for q in quais:
		if q[1] > 0.01 and int(q[0]) < qs.size():
			var r: Array = qs[int(q[0])]
			e.fantasmas.append({"id": "%s_%s" % [f.fig, q[2]], "fig": "casa/%s_%d" % [f.fig, int(q[0])], "ret": r, "dist": r[4], "livre": f.get("livre", false),
				"pesc": r[5] if r.size() > 5 else [0.5, 0.17, 0.16], "forca": float(q[1]) * forte, "luz": 1.18, "corpo": 0.72, "desfaz": 0.03, "ondula": 0.10, "halo": 0.05})


const ALMA := 3                            # o quarto da fila (contado do zero)


func _guarita(s: NightSim, e: Dictionary) -> void:
	if e.term and s.guarita.vazia.is_empty():                       # você, na cadeira. Quem deixou o corpo do 13 entrar passa a se ver frio
		e["voce"] = -0.90 if s.guarita.morto or not s.guarita.outro.is_empty() or s.t_escolha < INF else 0.80
	var quem: String = s.db.visitantes.get(s.guarita.visita.get("id", ""), {}).get("cam0", "")      # quem tocou o interfone espera na porta: aqui dá para ver se é gente
	if quem != "":
		e.anoms.append({"id": quem, "t": s.t})
	var dela := na_rua(s.cerco.passo, s.cerco.tempo / maxf(s.cerco.limite, 0.1)) if s.t_escolha == INF else 0
	if dela > 0:
		e.anoms.append({"id": "gua_ela_%d" % dela, "t": NA_RUA})
	if s.t_escolha < INF or not s.guarita.outro.is_empty():
		e.anoms.append({"id": "guarita_outro", "t": s.t})
	elif not s.guarita.vazia.is_empty():
		e.anoms.append({"id": "guarita_vazia", "t": s.t})
	elif fposmod(s.t, 31.0) > 22.0:                                # você se inclina na cadeira
		e.anoms.append({"id": "guarita_inclina", "t": s.t})


## Ela vista da CAM 0, pelas costas: uma pessoa parada na calçada, com a rua aparecendo através dela, sempre no mesmo lugar em que está na sua janela.
## Quando ela muda de lugar, a fita engasga e ela já está mais perto. No vidro, passada a metade do tempo, o rosto está virado para trás, para a câmera.
static func na_rua(passo_: int, tempo: float) -> int:
	if passo_ < 3:
		return 0
	return 6 if passo_ >= Cerco.VIDRO and tempo > 0.5 else mini(passo_, Cerco.VIDRO)


## A van mostra quem está sentado nela de verdade: quatro, ninguém, ou o quinto que não desce.
func _van(s: NightSim, e: Dictionary) -> void:
	var fora := not s.lavadores.na_van(s)                            # o último ainda está entrando
	var quinto: bool = s.quinto and not (fora and s.lavadores.estado == "van" and s.lavadores.viagem.n == 5)
	var ja: bool = e.anoms.any(func(a): return a.id == "frente_van_vazia")
	if s.noite == 3 and s.t >= s.guarita.chapeu_em and s.guarita.nelson == "fora":
		e.anoms.append({"id": "frente_chapeu", "t": s.t})          # o chapéu do Nelson, na lança da grade
	if quinto:
		e.anoms.append({"id": "frente_so_quinto" if fora or ja else "frente_quinto", "t": s.t})
	elif fora and not ja:
		e.anoms.append({"id": "frente_van_vazia", "t": s.t})
	elif not fora and not ja:
		for n in s.lavadores.fora:                                     # e o lugar de quem ficou caído, ou foi embora
			e.anoms.append({"id": "frente_lugar_%d" % n, "t": s.t})


## O último da fila vira a máscara para a câmera por um instante, sem parar de andar. Na primeira fila da primeira noite, sempre;
## depois, de vez em quando.
func _vira_mascara(s: NightSim, dt: float, vendo: bool) -> void:
	if mascara >= 0.0:
		mascara += dt
		if mascara > MASCARA:
			mascara = -1.0
		return
	if not vendo or _viagem == s.lavadores.viagem.get("t0", -1.0) or not s.camera in ["sala", "corredor"]:
		return
	for p in s.lavadores.posicoes(s):
		if p.ult and p.comodo == s.camera and p.f > 0.22 and p.f < 0.62:
			_viagem = s.lavadores.viagem.t0
			if (s.noite == 1 and _mascaras == 0) or _rnd.randf() < 0.2:
				_mascaras += 1
				mascara = 0.0


## O quarto da fila nunca esteve vivo (é o Olavo, que em 1975 desceu para tampar o poço). Ele não faz sombra em noite nenhuma, a térmica não o acha e a câmera fantasma o denuncia.
## Depois que o Ademar conta da folha de pagamento, a câmera comum também mostra: ele olha para você e se desfaz no meio do caminho. false = não aparece.
static func _alma(s: NightSim, e: Dictionary, q: Dictionary, f: float) -> bool:
	q["sombra"] = false
	if e.term:
		return false
	if e.fant:
		q["alma"] = 0.30
		q["claro"] = 2.1
	elif s.folha:
		q["alma"] = clampf(0.22 + 1.3 * maxf(0.0, f - 0.42), 0.0, 1.0)
		q["olha"] = smoothstep(0.12, 0.34, f)
	return float(q.get("alma", 0.0)) < 0.98


## A fila de capuzes atravessando a câmera.
func _equipe(s: NightSim, c: String, e: Dictionary) -> void:
	var cam: Dictionary = s.db.caminhos.get(c, {})
	if not cam.has("rota"):
		if s.lavadores.destino == c and s.lavadores.estado == "indo" and s.lavadores.falta(s) < 2.0:
			e["falha"] = 1.0 - s.lavadores.falta(s) / 2.0
		return
	var v: Dictionary = s.lavadores.viagem
	if v.get("meia", false) and s.t - v.t0 < 0.5:                   # deram meia-volta: um engasgo da imagem cobre a troca
		e["falha"] = maxf(e.get("falha", 0.0), 1.0 - (s.t - v.t0) / 0.5)
	for p in s.lavadores.posicoes(s):
		var g := Lavadores.passagem(s, p) if p.comodo == c else {}
		if g.is_empty():
			continue
		var q := Lavadores.na_rota(g.rota, g.f, g.indo)
		q["fig"] = "lavador%d" % (4 if p.n == 4 else p.n)
		q["n"] = p.n
		q["passo"] = 1.0 if g.f > 0.0 and g.f < 1.0 else 0.0
		q["fase"] = q.dist * PASSADA
		if p.n == ALMA and not _alma(s, e, q, g.f):
			continue
		_desvia(s, c, q)
		if p.has("f0") and s.lavadores.larga.quem == [p.n]:               # o que desistiu: para, e só depois vira as costas
			q["passo"] = 1.0 if p.f > 0.0 else 0.0
			q.rz += 180.0 * (1.0 - smoothstep(Lavadores.PENSA - 0.9, Lavadores.PENSA, s.t - float(s.lavadores.larga.t0)))
		if p.ult and mascara >= 0.0:
			q["olha"] = smoothstep(0.0, 0.38, mascara) * (1.0 - smoothstep(MASCARA - 0.5, MASCARA, mascara))
		e.atores.append(q)
	for k in s.lavadores.caidos:                                    # quem passou por uma assombração e ficou no chão
		var q := Lavadores.caido(s, k) if k.comodo == c else {}
		if q.is_empty():
			continue
		var u: float = s.t - k.t
		q.merge({"fig": "lavador%d" % k.n, "n": "no_chao%d" % k.n, "passo": 0.0, "fase": 0.0, "cai": pow(clampf((u - 0.08) / 0.50, 0.0, 1.0), 1.7)})
		e.atores.append(q)
		if u < 0.45:
			e["falha"] = maxf(e.get("falha", 0.0), 0.7 * (1.0 - u / 0.45))


## Ninguém anda por dentro de uma assombração: quem ia passar em cima dela passa ao lado.
static func _desvia(s: NightSim, c: String, q: Dictionary) -> void:
	var p := Placas.abre(c)
	if p == null:
		return
	var rumo := Vector2(sin(deg_to_rad(q.rz)), -cos(deg_to_rad(q.rz)))
	var lado := Vector2(-rumo.y, rumo.x)
	for a in s.ativas:
		if a.comodo != c or Encara.percebe(a.def) != 1:
			continue
		var g := p.gente(a.id, s.noite, 0)
		if not g.has("pe"):
			continue
		var d := Vector2(q.x - g.pe[0], q.y - g.pe[1])
		var x := d.dot(lado)
		if absf(x) < 0.55:
			var vai := (1.0 if x >= 0.0 else -1.0) * (0.55 - absf(x)) * exp(-pow(d.dot(rumo), 2.0) / 0.40)
			q.x += lado.x * vai
			q.y += lado.y * vai


## O quarto Lavador que ficou para trás: num canto, de frente para a câmera.
static func parado(db: Dados, c: String) -> Dictionary:
	var q: Array = db.caminhos.get(c, {}).get("canto", [1.0, 1.0])
	var p := Placas.abre(c)
	var cp: Array = p.cab.cam.pos if p != null else [0, 0, 3]
	return {"fig": "lavador1", "n": 1, "x": q[0], "y": q[1], "z": q[2] if q.size() > 2 else 0.0, "rz": rad_to_deg(atan2(cp[0] - q[0], q[1] - cp[1])), "fase": 0.0, "passo": 0.0, "olha": 1.0}
