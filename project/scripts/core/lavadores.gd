class_name Lavadores
extends RefCounted
## Os quatro. Saem da van quando chamados, andam em fila até o cômodo, limpam e voltam.

const ATRASO := 0.85                       # segundos entre um e outro na fila
const PARADA := 0.62                       # até onde entram no cômodo em que vão trabalhar, na rota dele
var estado := "van"                        # van | indo | limpando | voltando
var onde := "van"                          # último cômodo em que pararam
var destino := ""
var t0 := 0.0
var dur := 0.0
const MAIS := 3.0                          # segundos a mais para cada alfinete além do primeiro no mesmo cômodo
var fila: Array = []                       # os alfinetes que esperam: {comodo, p, t}
var atuais: Array = []                     # os do cômodo aonde vão agora, ou em que estão
var quantos := 4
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
	viagem = {"t0": t0, "dur": dur, "n": quantos, "trecho": trecho, "meia": meia}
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
				dur = s.rnd.randf_range(s.cfg.trabalho[0], s.cfg.trabalho[1]) * s.efe.x("trabalho") + MAIS * (atuais.size() - 1)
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
	var de := _lado(s, p.comodo, p.de)
	var pa := _lado(s, p.comodo, p.para)
	if de == pa:                                                    # de um cômodo de dentro para outro
		return {}
	var ponta: String = p.para if pa == 1.0 else (p.de if de == 1.0 else "*")
	return {"rota": cam.rota.get(ponta, cam.rota.get("*", cam.rota.values()[0])), "portas": cam.get("portas", {}).get(ponta, cam.get("portas", {}).get("*", [])),
		"f": lerpf(de, pa, p.f), "indo": pa > de, "vel": absf(pa - de) / p.seg}                     # quem espera a vez fica mais para dentro, na mesma fila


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
	for v in [rabo, viagem]:
		if v.is_empty():
			continue
		for n in v.n:
			var tt: float = s.t - n * ATRASO
			for i in v.trecho.size():
				var q: Dictionary = v.trecho[i]
				var f: float = (tt - q.ini) / maxf(q.fim - q.ini, 0.1)
				if f >= 1.0:
					continue
				if f >= 0.0 or (i == 0 and q.de == ""):
					out.append({"comodo": q.comodo, "de": q.de, "para": q.para, "f": f, "n": n, "ult": n == v.n - 1, "seg": maxf(q.fim - q.ini, 0.1)})
				break
	return out
