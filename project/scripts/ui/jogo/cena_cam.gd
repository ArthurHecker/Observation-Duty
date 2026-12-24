class_name CenaCam
extends RefCounted
## Da simulação para a imagem: monta o que a câmera aberta precisa mostrar agora. Só lê a noite, nunca muda.

var ir := false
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
var viu_fant := ""                         # a figura que está na tela agora
const DOZE := "gua_doze"
const DOZE_DE := {1: "02:30", 2: "01:45", 3: "01:00"}      # a partir de que hora ele fica de guarda às suas costas
var _antes := {}                           # o que estava parado nesta câmera no quadro anterior: {onde, q, fixos}
var _velho: Array = []                     # e o que estava antes da última troca
var _troca := -1.0                         # quando alguma coisa entrou ou saiu com a câmera aberta
var engasgou := false                      # acabou de acontecer: a tela toca o som da fita e apaga este aviso
const SOLTOS := ["guarita_inclina", "frente_van_vazia"]      # isto muda o tempo todo e não assusta ninguém
var _t := 0.0
var _rnd := RandomNumberGenerator.new()


func passo(s: NightSim, dt: float, vendo: bool) -> void:
	_t += dt
	_vira_mascara(s, dt, vendo)
	_fant_t = _fant_t + dt if fant and vendo and _fant_c == s.camera else 0.0
	_fant_c = s.camera
	var na_lente := vendo and s.ativas.any(func(a): return a.id == "int_rosto_lente" and a.comodo == s.camera)
	lente = move_toward(lente, LENTE, dt * LENTE / 1.2) if na_lente else 0.0      # surge em pouco mais de um segundo, e fica
	forca = move_toward(forca, 0.0 if zoom > 1.3 else 1.0, dt / (0.9 if zoom > 1.3 else 1.8))


func estado(s: NightSim, c: String, mini := false) -> Dictionary:
	var ve_ir := ir and not mini                                    # as ferramentas são da tela grande
	var ve_term := term and not mini
	var ve_fant := fant and not mini
	var tela: float = s.roteiro.tela(s.t)
	var e := {"anoms": [], "sinal": s.lavadores.limpando(c), "queda": s.guarita.queda or tela <= 0.0, "ganho": tela, "ir": ve_ir, "term": ve_term, "fant": ve_fant, "atores": [], "luz": Vector4.ONE}
	viu_fant = "" if not mini else viu_fant
	for a in s.ativas:
		if a.comodo != c or (a.falsa and ve_ir):
			continue
		if a.ao_vivo and not a.def.vivo and not mini and s.t - a.nasceu < PISCO:
			var u: float = (s.t - a.nasceu) / PISCO
			e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
			if u < 0.5:
				continue
		var quem: Dictionary = s.db.visuais.get(a.id, {}).get("fantasma", {})
		if not quem.is_empty() and ve_fant and not a.falsa:
			_quem(s, a, e)
		if s.db.visuais.get(a.id, {}).get("tipo", "") == "fantasma":
			if not mini and not ve_fant and fposmod(s.t - a.nasceu, 6.0) > 5.4:      # a câmera comum não mostra ninguém: só engasga, e é essa a pista
				e["falha"] = 0.45
			continue
		if a.id == "lav_quarto":
			e.atores.append(parado(s.db, c))
			continue
		if a.id == "cor_frio":                                        # só a térmica vê: um dos nossos, gelado, parado no meio do corredor
			if ve_term:
				e.atores.append(FRIO)
				e["fig_quente"] = -0.95
			continue
		var x := {"id": a.id, "t": s.t - a.nasceu, "sem": a.sem, "passo": a.passo, "n": a.n, "forca": forca, "vivo": a.ao_vivo and a.def.vivo}
		if a.id.begins_with("int_"):
			e["t_camera"] = x.t
			if a.id == "int_repete":
				e["congela"] = true
			if a.id == "int_rosto_lente":
				e["rosto_lente"] = lente * tela                       # apaga e volta junto com a imagem
				e["bafo"] = BAFO * lente / LENTE * tela
		if a.id in ["frente_bandidos", "sala_bandidos"]:
			x["passo"] = 0
			x["quantos"] = a.quantos
		e.anoms.append(x)
	for p in Portas.nesta(s, c, ve_ir):                             # a porta que outra câmera também mostra está igual nas duas
		if not e.anoms.any(func(a): return a.id == p.id):
			e.anoms.append(p)
	if s.ela.visivel_em(s) == c:
		if c == "vo":
			e.anoms.append({"id": Ela.POSES[s.ela.pose], "t": s.t})
		else:
			var u: float = (s.t - s.ela.desde) / PISCO                 # chegou com a câmera aberta: a falha da fita cobre
			if not mini and u < 1.0:
				e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
			if mini or u >= 0.5:
				e.anoms.append({"id": "ela_anda", "t": s.t, "pos": s.ela.ponto % 2})
	if c == "guarita":
		_guarita(s, e)
	if c == "frente":
		_van(s, e)
	_equipe(s, c, e)
	if s.roteiro.band.get("fase", "") == "casa":
		_casa_pega(s, c, e)
	if not mini:
		_cobre(s, c, e)
	return e


## Nada surge nem some num quadro só. O que entrar ou sair com a câmera aberta (quem está no portão, na van ou na sua cadeira, o ladrão que a polícia
## levou, Ela de volta ao quarto) passa por baixo da mesma falha curta da fita: na primeira metade ainda se vê o que havia antes.
func _cobre(s: NightSim, c: String, e: Dictionary) -> void:
	if not s.vendo(c):                                             # sem sinal, no escuro ou de costas, a troca já está coberta
		_antes = {}
		_troca = -1.0
		return
	var fixos: Array = e.anoms.filter(_fixo)
	var q: Array = fixos.map(func(a): return "%s %s %s" % ["frente_quinto" if a.id == "frente_so_quinto" else a.id, a.get("n", ""), a.get("qual", "")])
	q.sort()
	var onde := "%s %s %s %s" % [c, ir, term, fant]
	if _antes.get("onde", "") != onde:
		_troca = -1.0
	elif _antes.q != q and e.get("falha", 0.0) < 0.5:               # acima disso, quem mudou já trouxe a própria falha
		_troca = s.t
		_velho = _antes.fixos
		engasgou = true
	_antes = {"onde": onde, "q": q, "fixos": fixos}
	if _troca >= 0.0 and s.t - _troca < PISCO:
		var u: float = (s.t - _troca) / PISCO
		e["falha"] = maxf(e.get("falha", 0.0), 1.0 - absf(u * 2.0 - 1.0))
		if u < 0.5:
			e.anoms = _velho + e.anoms.filter(func(a): return not _fixo(a))


## Porta que a equipe abre à sua vista e coisa que já nasce se mexendo não contam como troca.
static func _fixo(a: Dictionary) -> bool:
	return not (a.has("abre") and not a.has("n") or a.get("vivo", false) or SOLTOS.has(a.id))


## Ninguém chamou a polícia: a luz do cômodo falha e quem estava ali some. Quando são dois, a do Corredor também apaga, e fica apagada até o corpo aparecer.
func _casa_pega(s: NightSim, c: String, e: Dictionary) -> void:
	var b: Dictionary = s.roteiro.band
	var q: float = s.t - b.casa_em
	if c == b.salas[-1] and q < 1.0:
		e.luz = Vector4(1, 0, 1, 1)
		e["falha"] = maxf(e.get("falha", 0.0), 1.0 - q)
	if c == "corredor" and b.ev.get("arrasta", false) and not b.has("corpo"):
		e.luz = Vector4(1, 0, 1, 1)


## Quem está mexendo, ou só estando ali: as figuras de data/fantasmas.json, que surgem devagar, já olhando para a câmera.
func _quem(s: NightSim, a: Dictionary, e: Dictionary) -> void:
	if quem_esta(e, s.db, a.id, s.noite, s.t - a.nasceu, int(a.passo), forca, smoothstep(0.1, 1.5, _fant_t)):
		viu_fant = a.id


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
	match f.modo:
		"balanca":                                                  # no mesmo ângulo em que a cadeira está agora
			var v: Dictionary = db.visuais[id]
			var ang: float = float(v.amp) * smoothstep(0.0, float(v.get("entrada", 4.0)), t) * forca * sin(TAU * t / float(v.periodo))
			var vs: Array = fig.get("v", [0])
			var k := 0
			for i in vs.size():
				if absf(float(vs[i]) - ang) < absf(float(vs[k]) - ang):
					k = i
			quais = [[vs.size() + k, 1.0, "b"]]
		"passos":
			quais = [[mini(passo_, qs.size() - 1), 1.0, "a"]]
		"parado":
			quais = [[0, 1.0, "a"]]
		_:
			quais = [[int(f.get("quadros", [0, 1])[1]), 1.0, "b"]]      # de frente para quem filma
	_poe_quem(e, f, qs, quais, forte)
	return true


static func _poe_quem(e: Dictionary, f: Dictionary, qs: Array, quais: Array, forte: float) -> void:
	if not e.has("fantasmas"):
		e["fantasmas"] = []
	for q in quais:
		if q[1] > 0.01 and int(q[0]) < qs.size():
			var r: Array = qs[int(q[0])]
			e.fantasmas.append({"id": "%s_%s" % [f.fig, q[2]], "fig": "casa/%s_%d" % [f.fig, int(q[0])], "ret": r, "dist": r[4], "livre": f.get("livre", false),
				"forca": float(q[1]) * forte, "luz": 1.18, "corpo": 0.72, "desfaz": 0.03, "ondula": 0.10, "halo": 0.05})


func _guarita(s: NightSim, e: Dictionary) -> void:
	var dela := na_rua(s.cerco.passo, s.cerco.tempo / maxf(s.cerco.limite, 0.1)) if s.t_escolha == INF else 0
	if dela > 0:
		e.anoms.append({"id": "gua_ela_%d" % dela, "t": NA_RUA})
	if e.fant and s.t > s.hora_s(DOZE_DE[s.noite]) and s.guarita.outro.is_empty() and s.guarita.vazia.is_empty() and s.db.fantasmas.has(DOZE):      # o Doze, de guarda às suas costas: só esta câmera sabe
		_poe_quem(e, {"fig": DOZE, "livre": false}, s.db.fantasmas[DOZE].q, [[1, 1.0, "b"]], smoothstep(0.4, 2.2, _fant_t))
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
	if not s.guarita.visita.is_empty() and s.db.visitantes[s.guarita.visita.id].gente:
		e.anoms.append({"id": "frente_visita", "t": s.t, "qual": maxi(0, ["nelson", "padeiro", "onze"].find(String(s.db.visitantes[s.guarita.visita.id].rosto).get_slice("_", 0)))})      # quem é gente aparece ao lado do interfone
	if quinto:
		e.anoms.append({"id": "frente_so_quinto" if fora or ja else "frente_quinto", "t": s.t})
	elif fora and not ja:
		e.anoms.append({"id": "frente_van_vazia", "t": s.t})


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
		var q := _na_rota(g.rota, g.f, g.indo)
		q["fig"] = "lavador%d" % (4 if p.n == 4 else p.n)
		q["n"] = p.n
		q["passo"] = 1.0 if g.f > 0.0 and g.f < 1.0 else 0.0
		q["fase"] = q.dist * PASSADA
		if p.ult and mascara >= 0.0:
			q["olha"] = smoothstep(0.0, 0.38, mascara) * (1.0 - smoothstep(MASCARA - 0.5, MASCARA, mascara))
		e.atores.append(q)


## Ponto da rota em metros percorridos, com a direção: {x, y, z, rz, dist}. A altura (degraus, calçada) é o 3º número do ponto.
static func _na_rota(r: Array, f: float, indo: bool) -> Dictionary:
	var tot := 0.0
	for i in r.size() - 1:
		tot += Vector2(r[i][0], r[i][1]).distance_to(Vector2(r[i + 1][0], r[i + 1][1]))
	var d := clampf(f, 0.0, 1.0) * tot
	var ac := 0.0
	for i in r.size() - 1:
		var a := Vector2(r[i][0], r[i][1])
		var b := Vector2(r[i + 1][0], r[i + 1][1])
		var l := a.distance_to(b)
		if d <= ac + l or i == r.size() - 2:
			var p := a.lerp(b, clampf((d - ac) / maxf(l, 0.01), 0.0, 1.0))
			var v := (b - a) if indo else (a - b)
			if i < r.size() - 2:                                    # vira o corpo antes da curva
				var prox := Vector2(r[i + 2][0], r[i + 2][1]) - b
				v = v.normalized().lerp((prox if indo else -prox).normalized(), smoothstep(0.7, 1.0, (d - ac) / maxf(l, 0.01)))
			var za: float = r[i][2] if r[i].size() > 2 else 0.0
			var zb: float = r[i + 1][2] if r[i + 1].size() > 2 else 0.0
			return {"x": p.x, "y": p.y, "z": lerpf(za, zb, clampf((d - ac) / maxf(l, 0.01), 0.0, 1.0)), "rz": rad_to_deg(atan2(v.x, -v.y)), "dist": d}
		ac += l
	return {"x": 0.0, "y": 0.0, "z": 0.0, "rz": 0.0, "dist": 0.0}


## O quarto Lavador que ficou para trás: num canto, de frente para a câmera.
static func parado(db: Dados, c: String) -> Dictionary:
	var q: Array = db.caminhos.get(c, {}).get("canto", [1.0, 1.0])
	var p := Placas.abre(c)
	var cp: Array = p.cab.cam.pos if p != null else [0, 0, 3]
	return {"fig": "lavador1", "n": 1, "x": q[0], "y": q[1], "z": q[2] if q.size() > 2 else 0.0, "rz": rad_to_deg(atan2(cp[0] - q[0], q[1] - cp[1])), "fase": 0.0, "passo": 0.0, "olha": 1.0}
