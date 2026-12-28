class_name Lavadores
extends RefCounted
## Os quatro. Saem da van quando chamados, andam em fila até o cômodo, limpam e voltam.
## Quem passa por uma assombração que você ainda não apontou cai no chão, e só levanta quando ela for reportada. E, numa noite ou outra, um deles larga
## os outros no meio do caminho e vai embora. Com menos gente, cada limpeza demora mais. O quarto da fila não cai nem desiste: nunca esteve vivo.

const ATRASO := 0.85                       # segundos entre um e outro na fila
const PARADA := 0.62                       # até onde entram no cômodo em que vão trabalhar, na rota dele
var estado := "van"                        # van | indo | limpando | voltando
var onde := "van"                          # último cômodo em que pararam
var destino := ""
var t0 := 0.0
var dur := 0.0
const OLAVO := 3                           # o quarto da fila (contado do zero)
const CAI := 0.46                          # em que ponto da passagem pelo cômodo se cai
const PENSA := 2.4                         # quem desiste fica parado este tempo antes de dar as costas (s)
const DESISTE := [0.30, 0.40, 0.45]        # a chance de um deles ir embora, em cada noite
const MAIS_LENTO := [1.45, 1.32, 1.16, 1.06]  # quantas vezes mais demora a limpeza com nenhum, um, dois e três
const MAIS := 3.0                          # segundos a mais para cada alfinete além do primeiro no mesmo cômodo
var fila: Array = []                       # os alfinetes que esperam: {comodo, p, t}
var atuais: Array = []                     # os do cômodo aonde vão agora, ou em que estão
var quantos := 4                           # quantos descem da van: quatro, ou três e cinco quando a conta falha
var fora: Array = []                       # quem não está com eles agora: caiu em algum cômodo, ou foi embora
var caidos: Array = []                     # [{n, comodo, de, para, f, seg, por (a ocorrência que o derrubou; 0 = Ela), t}]
var larga := {}                            # o que desistiu, voltando sozinho (como "viagem"). Fica até o fim da noite: só um desiste
var larga_em := -1.0                       # a que hora isso pode acontecer hoje (INF: hoje ninguém)
var _ela_em := -1.0                        # a última vez em que Ela derrubou alguém: uma queda por aparição
var trecho: Array = []                     # [{comodo, de, para, ini, fim}] do caminho em curso
var viagem := {}                           # o que as câmeras mostram: {t0, dur, n, trecho, meia}
var rabo := {}                             # a viagem anterior, até o último da fila chegar


## Caminho entre dois lugares, com o tempo de cada cômodo atravessado.
func _rota(s: NightSim, a: String, b: String) -> Array:
	var sobe := func(c: String) -> Array:
		var r := []
		while c != "" and c != "van":
			r.append(c)
			c = s.db.comodos[c].pai
		r.append("van")
		return r
	var ra: Array = sobe.call(a) if a != "van" else ["van"]
	var rb: Array = sobe.call(b) if b != "van" else ["van"]
	var comum := "van"
	for c in ra:
		if rb.has(c):
			comum = c
			break
	var r := ra.slice(0, ra.find(comum) + 1)
	var volta := rb.slice(0, rb.find(comum))
	volta.reverse()
	return r + volta


func _parte(s: NightSim, para: String) -> void:
	var meia := estado == "voltando"                           # meia-volta no caminho: ninguém segue pelo antigo
	rabo = {} if meia else viagem
	var r := _rota(s, onde, para)
	var ida := func(c: String) -> float: return 0.0 if c == "van" else float(s.db.comodos[c].ida)
	var total := absf(ida.call(onde) - ida.call(para))
	if onde != "van" and para != "van":
		total = maxf(3.0, total + 3.0)
	total *= float(s.cfg.ritmo_lavadores) * s.efe.x("ritmo")
	if s.poderes.sirene and para != "van":                          # a sirene: este chamado chega em segundos
		s.poderes.sirene = false
		total = minf(total, 2.5)
	# cada cômodo do caminho fica com a parte dele do tempo, pelos metros que a câmera mostra
	var meio := r.filter(func(c): return c != "van")
	var metros := []
	var tot := 0.0
	for i in meio.size():
		var m := float(s.db.comodos[meio[i]].trecho)
		if i == 0 and onde != "van" or i == meio.size() - 1 and para != "van":
			m *= PARADA
		metros.append(m)
		tot += m
	if para == "van":
		total = maxf(total, tot / float(s.cfg.passo_volta))       # voltam sem pressa
	t0 = s.t
	dur = total
	destino = para
	estado = "voltando" if para == "van" else "indo"
	trecho = []
	var l := quem()
	viagem = {"t0": t0, "dur": dur, "n": l.size(), "quem": l, "sem": {}, "trecho": trecho, "meia": meia}
	var ini := t0
	for i in meio.size():
		var d: float = total * metros[i] / maxf(tot, 0.01)
		var de: String = r[r.find(meio[i]) - 1] if r.find(meio[i]) > 0 else ""
		var pa: String = r[r.find(meio[i]) + 1] if r.find(meio[i]) + 1 < r.size() else ""
		trecho.append({"comodo": meio[i], "de": de, "para": pa, "ini": ini, "fim": ini + d})
		ini += d


func chama(s: NightSim, c: String, p: Vector2) -> Dictionary:
	var ch := {"comodo": c, "p": p, "t": s.t}
	fila.append(ch)
	if limpando(c):                                                # já estão lá dentro: aproveitam a visita
		dur += MAIS * _junta(c)
	return ch


## Os alfinetes que esperam neste cômodo entram na visita de agora. Devolve quantos eram.
func _junta(c: String) -> int:
	var l := fila.filter(func(q): return q.comodo == c)
	for q in l:
		fila.erase(q)
	atuais.append_array(l)
	return l.size()


func passo(s: NightSim) -> void:
	match estado:
		"van":
			if not fila.is_empty():
				_proximo(s)
				s.avisa("lavadores_saem", {"comodo": destino})
		"voltando":
			if not fila.is_empty():                            # já estavam voltando: dão meia-volta de onde estão
				onde = _aqui(s)
				_proximo(s)
			elif s.t >= t0 + dur:
				estado = "van"
				onde = "van"
				if quantos == 5:
					s.quinto = true
					quantos = 4
				s.avisa("lavadores_van")
		"indo":
			if s.t >= t0 + dur:
				estado = "limpando"
				onde = destino
				t0 = s.t
				_junta(onde)
				dur = s.rnd.randf_range(s.cfg.trabalho[0], s.cfg.trabalho[1]) * s.efe.x("trabalho") * falta_gente() * (s.efe.x("toa") if s.a_toa(atuais) else 1.0) + MAIS * (atuais.size() - 1)
				s.avisa("lavadores_chegam", {"comodo": onde, "dur": dur})
		"limpando":
			if s.t >= t0 + dur:
				var chs := atuais
				atuais = []
				s.termina_limpeza(chs)
				if not fila.is_empty():
					_proximo(s)
				else:
					_parte(s, "van")
	_perigo(s)


## Quem está na equipe agora, na ordem da fila.
func quem() -> Array:
	return range(quantos).filter(func(n): return not fora.has(n))


func falta_gente() -> float:
	var n := quem().size()
	return MAIS_LENTO[n] if quantos == 4 and n < 4 else 1.0


## Só sobrou o quarto?
func so_ele() -> bool:
	return quantos == 4 and quem() == [OLAVO]


## No caminho: o último dos vivos na fila é quem cai, sem ninguém atrás dele para ver. E é ele quem larga tudo.
func _perigo(s: NightSim) -> void:
	if viagem.is_empty() or quantos != 4 or s.tutorial > 0 or s.t_escolha < INF:
		return
	if larga_em < 0.0:
		var r := RandomNumberGenerator.new()
		r.seed = hash([s.semente, s.noite, "larga"])
		larga_em = lerpf(maxf(s.hora_s("01:30"), 150.0), s.hora_s("04:40"), r.randf()) if r.randf() < DESISTE[s.noite - 1] * (0.5 if s.cobertura > 0 else 1.0) else INF      # no plantão curto, que começa às três, também não é logo na primeira viagem
	var vivos: Array = viagem.quem.filter(func(n): return n != OLAVO and not viagem.sem.has(n))
	if vivos.is_empty():
		return
	for p in posicoes(s):
		if p.n != vivos[-1] or not s.db.caminhos.get(p.comodo, {}).has("rota"):
			continue
		if p.f >= CAI and p.f < CAI + 0.25:
			var por := _assombra(s, p.comodo)
			if por >= 0:
				_cai(s, p, por)
				return
		if s.t >= larga_em and larga.is_empty() and estado == "indo" and p.para != "" and p.f >= 0.30 and p.f < 0.60:
			_desiste(s, p)
			return


## O que há neste cômodo capaz de derrubar alguém: o número da ocorrência, 0 para Ela, −1 para nada. Cada uma derruba um só, e nunca se já foi apontada.
func _assombra(s: NightSim, c: String) -> int:
	if caidos.any(func(q): return q.comodo == c and s.t - q.t < 30.0):
		return -1
	var sabem := (atuais + fila).filter(func(ch): return ch.comodo == c)
	for a in s.ativas:
		if a.comodo != c or a.falsa or a.livre or a.has("caiu") or Encara.percebe(a.def) != 1 or a.id.begins_with("lav_") or a.id == "cor_frio" or sabem.any(func(ch): return ch.get("n", []).has(a.n)):
			continue
		a["caiu"] = true
		return a.n
	if c != "vo" and s.ela.visivel_em(s) == c and _ela_em != s.ela.desde and not sabem.any(func(ch): return ch.get("ela", false)):
		_ela_em = s.ela.desde
		return 0
	return -1


func _sai(n: int) -> void:
	for v in [rabo, viagem]:
		if not v.is_empty():
			v.sem[n] = true
	fora.append(n)


func _cai(s: NightSim, p: Dictionary, por: int) -> void:
	_sai(p.n)
	caidos.append({"n": p.n, "comodo": p.comodo, "de": p.de, "para": p.para, "f": p.f, "seg": p.seg, "por": por, "t": s.t})
	var h: int = hash([s.semente, p.n, "medo"])
	if larga_em < INF or h % 4 == 0:                               # quem viu o colega cair pensa duas vezes
		larga_em = minf(larga_em, s.t + 50.0 + h % 120)
	s.avisa("caiu", {"comodo": p.comodo, "n": p.n, "por": por})


## Ele para, pensa, dá as costas e volta por onde veio, sozinho.
func _desiste(s: NightSim, p: Dictionary) -> void:
	_sai(p.n)
	var g := passagem(s, p)
	var r := _rota(s, p.comodo, "van")
	var ini := s.t + PENSA
	var tr := []
	for i in r.size() - 1:
		var f0 := float(g.get("f", 1.0)) if i == 0 else 1.0
		var d := maxf(float(s.db.comodos[r[i]].trecho) * f0 / (float(s.cfg.passo_volta) * 1.3), 0.5)
		tr.append({"comodo": r[i], "de": r[i - 1] if i > 0 else "", "para": r[i + 1], "ini": ini, "fim": ini + d})
		if i == 0:
			tr[0]["f0"] = f0
		ini += d
	larga = {"t0": s.t, "dur": ini - s.t, "n": 1, "quem": [p.n], "sem": {}, "trecho": tr, "meia": false}
	s.avisa("desistiu", {"comodo": p.comodo, "n": p.n})


## O que derrubou este ainda está ali?
func preso(s: NightSim, q: Dictionary) -> bool:
	return s.ela.visivel_em(s) == q.comodo if q.por == 0 else s.ativas.any(func(a): return a.n == q.por)


## A equipe acabou de limpar este cômodo: quem estava caído ali levanta e volta com eles, se o que o derrubou já não está.
func recolhe(s: NightSim, c: String) -> int:
	var l := caidos.filter(func(q): return q.comodo == c and not preso(s, q))
	for q in l:
		caidos.erase(q)
		fora.erase(q.n)
	if not l.is_empty():
		s.avisa("levantou", {"comodo": c, "quantos": l.size()})
	return l.size()


## Onde está o corpo de quem caiu: os pés, e o rumo da cabeça (rz). Vazio: a câmera não vê o caminho.
static func caido(s: NightSim, q: Dictionary) -> Dictionary:
	var g := passagem(s, q)
	return {} if g.is_empty() or g.rota.is_empty() else na_rota(g.rota, g.f, g.indo)


## O alfinete em p pega quem está caído?
static func no_corpo(s: NightSim, q: Dictionary, p: Vector2, raio: float) -> bool:
	var k := caido(s, q)
	if k.is_empty() or not s.db.chao.has(q.comodo):
		return false
	var d := Vector2(sin(deg_to_rad(k.rz)), -cos(deg_to_rad(k.rz))) * 1.7
	var a := Ladroes.na_tela(s.db, q.comodo, Vector3(k.x, k.y, k.z + 0.15))
	var b := Ladroes.na_tela(s.db, q.comodo, Vector3(k.x + d.x, k.y + d.y, k.z + 0.15))
	var e := Vector2(1.0, Mira.ASP)
	return a.z > 0.0 and b.z > 0.0 and Geometry2D.get_closest_point_to_segment(p * e, Vector2(a.x, a.y) * e, Vector2(b.x, b.y) * e).distance_to(p * e) <= raio + 0.02


## Ponto da rota em metros percorridos, com a direção: {x, y, z, rz, dist}. A altura (degraus, calçada) é o 3º número do ponto.
static func na_rota(r: Array, f: float, indo: bool) -> Dictionary:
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


func _proximo(s: NightSim) -> void:
	atuais = [fila.pop_front()]
	_junta(atuais[0].comodo)
	_parte(s, atuais[0].comodo)


func _aqui(s: NightSim) -> String:
	for q in trecho:
		if s.t >= q.ini and s.t < q.fim:
			return q.comodo
	return "van" if s.t >= t0 + dur else onde


## Mandaram a equipe embora: o que estava na fila se perde, e quem ia a caminho dá meia-volta. Quem já está limpando termina.
func cancela(s: NightSim) -> Array:
	var foram := fila.duplicate()
	fila.clear()
	if estado == "indo":
		foram += atuais
		atuais = []
		onde = _aqui(s)
		estado = "voltando"
		_parte(s, "van")
	return foram


func limpando(c: String) -> bool:
	return estado == "limpando" and onde == c


## A equipe está neste cômodo ou a caminho dele? Com a fila junto: ou já foi chamada para lá.
func vem(c: String, na_fila := false) -> bool:
	return (estado in ["indo", "limpando"] and destino == c) or (na_fila and fila.any(func(f): return f.comodo == c))


func falta(s: NightSim) -> float:
	return maxf(0.0, t0 + dur - s.t)


## A equipe inteira já está sentada na van? O primeiro chega antes do último.
func na_van(s: NightSim) -> bool:
	return estado == "van" and (viagem.is_empty() or s.t >= viagem.t0 + viagem.dur + (viagem.n - 1) * ATRASO)


## Por onde um deles (de posicoes) passa no cômodo em que está: {rota, portas, f, indo}. "f" vai da entrada (0) ao fundo (1). Onde a câmera não tem caminho para mostrar,
## vêm só as portas; vazio, quando ele cruza o cômodo por fora do quadro. "vel": quanto de "f" ele anda por segundo.
static func passagem(s: NightSim, p: Dictionary) -> Dictionary:
	var cam: Dictionary = s.db.caminhos.get(p.comodo, {})
	if not cam.has("rota"):
		return {"rota": [], "portas": cam.get("portas", {}).get("*", []), "f": p.f, "indo": true, "vel": 1.0 / p.seg}
	var de: float = p.f0 if p.has("f0") else _lado(s, p.comodo, p.de)      # quem desistiu começa a volta de onde parou
	var pa := _lado(s, p.comodo, p.para)
	if de == pa:                                                    # de um cômodo de dentro para outro
		return {}
	var ponta: String = p.para if pa == 1.0 else (p.de if de == 1.0 else "*")
	return {"rota": cam.rota.get(ponta, cam.rota.get("*", cam.rota.values()[0])), "portas": cam.get("portas", {}).get(ponta, cam.get("portas", {}).get("*", [])),
		"f": lerpf(de, pa, maxf(p.f, 0.0) if p.has("f0") else p.f), "indo": pa > de, "vel": absf(pa - de) / p.seg}                     # quem espera a vez fica mais para dentro, na mesma fila


## Em que ponto da rota do cômodo fica quem vem de lá, ou vai para lá: 0 é a entrada; 1, o fundo; PARADA, onde eles trabalham.
static func _lado(s: NightSim, c: String, outro: String) -> float:
	return PARADA if outro == "" else (1.0 if _prof(s, outro) > _prof(s, c) else 0.0)


static func _prof(s: NightSim, c: String) -> int:
	var n := 0
	while c != "" and c != "van" and s.db.comodos.has(c):
		c = s.db.comodos[c].pai
		n += 1
	return n


## Onde cada Lavador está agora: [{comodo, de, para, f, n, ult}]. É o que as câmeras mostram. "f" vai de 0 a 1 na passagem pelo cômodo;
## negativo é quem ainda está lá dentro, esperando a vez de sair. O estado muda quando o primeiro chega: os outros seguem andando.
func posicoes(s: NightSim) -> Array:
	var out := []
	for v in [rabo, viagem, larga]:
		if v.is_empty():
			continue
		for k in v.quem.size():
			var n: int = v.quem[k]
			if v.sem.has(n):
				continue
			var tt: float = s.t - k * ATRASO
			for i in v.trecho.size():
				var q: Dictionary = v.trecho[i]
				var f: float = (tt - q.ini) / maxf(q.fim - q.ini, 0.1)
				if f >= 1.0:
					continue
				if f >= 0.0 or (i == 0 and q.de == ""):
					out.append({"comodo": q.comodo, "de": q.de, "para": q.para, "f": f, "n": n, "ult": k == v.quem.size() - 1, "seg": maxf(q.fim - q.ini, 0.1)})
					if q.has("f0"):
						out[-1]["f0"] = q.f0
				break
	return out
