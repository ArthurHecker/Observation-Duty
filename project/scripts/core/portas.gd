class_name Portas
extends RefCounted
## Uma porta é uma só, mesmo com uma câmera de cada lado (data/rooms.json, "portas"). Quem mexe nela mexe nos dois cômodos: a casa, quem entrou para roubar
## e a equipe que passa. As duas câmeras mostram a mesma coisa, mas ela conta uma vez só, e reportar de qualquer um dos lados resolve.

const ABRE := 0.5                          # a porta que a equipe empurra leva isto para abrir, por mais depressa que eles passem (s)
const SOZINHA := 45.0                      # o que espera você olhar para acontecer: se ninguém olhar, acontece sozinho (s)


## O que esta anomalia mexe em "c", sendo ela do cômodo vizinho: [cômodo, lugares, imagem]. Vazio: nada.
static func lado(d: Dictionary, c: String) -> Array:
	for v in d.get("viz", []):
		if v[0] == c:
			return v
	return []


## O que está na casa agora e mexe, do cômodo vizinho, numa porta que a câmera de "c" mostra.
static func mexidas(s: NightSim, c: String) -> Array:
	return s.ativas.filter(func(a): return not lado(a.def, c).is_empty())


## Todos os lugares que uma coisa toma: os dela e, se ela mexe numa porta, o dessa porta no cômodo do outro lado. [[cômodo, lugares], …]
static func toma(d: Dictionary, c: String) -> Array:
	return [[c, d.lugar]] + d.get("viz", []).map(func(v): return [v[0], v[1]])


## Duas coisas que não podem estar na casa ao mesmo tempo: não cabem no mesmo cômodo (NightSim.cruza), ou uma precisa fechada a porta que a outra abriu.
static func briga(a: Dictionary, ca: String, b: Dictionary, cb: String, na_imagem := true) -> bool:
	for x in toma(a, ca):
		for y in toma(b, cb):
			if x[0] == y[0] and NightSim.cruza({"lugar": x[1]}, {"lugar": y[1]}, na_imagem):
				return true
	return false


## Do outro lado da porta também dá para isto acontecer agora? Ninguém olhando, a equipe fora, o lugar vago e a imagem dela sem se misturar.
static func livre(s: NightSim, d: Dictionary) -> bool:
	for v in d.get("viz", []):
		if s.vendo(v[0]) or s.lavadores.limpando(v[0]) or s.ela.estorva(s, v):
			return false
		if v[1].any(func(l): return s.ocupado(v[0], l) or s.director.reservados.get(v[0] + "/" + l, 0) > 0):
			return false
	return true


## As portas que a equipe segura ao passar: {cômodo: {imagem: quanto (0 a 1)}}. Abre dos dois lados com o primeiro que chega nela, e só fecha depois do último.
static func da_equipe(s: NightSim) -> Dictionary:
	var r := {}
	for p in s.lavadores.posicoes(s):
		var g := Lavadores.passagem(s, p)
		for w in g.get("portas", []):
			if g.f < w[1] or g.f > w[2]:
				continue
			var folga: float = clampf(g.vel * ABRE, (w[2] - w[1]) * 0.12, (w[2] - w[1]) * 0.45)      # abre e fecha aos poucos, menos na ponta do caminho: ali ele continua no cômodo do outro lado
			var q := minf(1.0 if w[1] <= 0.0 else (g.f - w[1]) / folga, 1.0 if w[2] >= 1.0 else (w[2] - g.f) / folga)
			for x in s.db.dois_lados(p.comodo, w[0]):
				if not r.has(x[0]):
					r[x[0]] = {}
				r[x[0]][x[1]] = maxf(r[x[0]].get(x[1], 0.0), minf(1.0, q))
	return r


## Quanto a porta que esta coisa mexe já se abriu: a que se abre devagar está igual nas duas câmeras.
static func quanto(s: NightSim, a: Dictionary) -> float:
	var v: Dictionary = s.db.visuais.get(a.id, {})
	return sequencia(v, s.t - a.nasceu, float(a.olhada)) if v.get("tipo", "") == "sequencia" else 1.0


## Quanto uma cena que se move uma vez só já andou, de 0 a 1. "espera": só começa depois de tantos segundos com você olhando (ou sozinha, bem depois). olhada < 0: não se sabe.
static func sequencia(v: Dictionary, t: float, olhada: float) -> float:
	var conta := t - float(v.get("espera", 0.0))
	if olhada >= 0.0:
		conta = maxf(olhada - float(v.get("espera", 0.0)), t - SOZINHA)
	return clampf(conta / float(v.get("dura", 4.0)), 0.0, 1.0)


## O que a câmera de "c" mostra das portas agora, além do que é do próprio cômodo: [{id, t, abre, n}]. Com "n", foi a casa ou um ladrão que a deixou assim, ou a
## equipe onde a câmera não a mostra passando (−1); sem ele, é a fila que está na imagem. "so_verdade": o infravermelho não mostra o que é da sua cabeça.
static func nesta(s: NightSim, c: String, so_verdade := false) -> Array:
	var out := []
	for a in mexidas(s, c):
		if not (a.falsa and so_verdade) and a.n != int(s.roteiro.band.get("n", 0)):
			out.append({"id": lado(a.def, c)[2], "t": s.t - a.nasceu, "abre": quanto(s, a), "n": a.n})
	var do_roubo := Ladroes.portas(s)
	for p in do_roubo:
		var img: String = s.db.portas[p].get(c, ["", ""])[1]
		if img != "" and do_roubo[p] > 0.0:
			out.append({"id": img, "t": s.t, "abre": do_roubo[p], "n": s.roteiro.band.n})
	var q: Dictionary = da_equipe(s).get(c, {})
	for id in q:
		if not out.any(func(x): return x.id == id):
			out.append({"id": id, "t": s.t, "abre": q[id]})
			if not s.db.caminhos.get(c, {}).has("rota"):
				out[-1]["n"] = -1
	return out
