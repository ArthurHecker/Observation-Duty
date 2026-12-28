class_name Visitas
extends RefCounted
## O que muda quando você abre o portão. Gente traz ajuda: café, atestado, uma dica de câmera. Quem não é gente traz prejuízo. Cada visita faz uma coisa que
## nenhuma outra faz; os números estão em data/visitors.json ("abrir"):
## efeito {dura, de: {chave: número}} por um tempo (dura 0 = até o fim da noite) · passos/seg (Ela mais perto, ou mais longe) · calma (s sem nada mudar)
## gratis (chamados à toa que não contam) · repete [[ação, de quantos em quantos segundos, quantas vezes, daqui a quanto]] · cancela (a equipe vai embora) · ocupa (s com a Central muda)


static func entrou(s: NightSim, id: String) -> void:
	var v: Dictionary = s.db.visitantes[id]
	var r: Dictionary = v.abrir
	var bom: bool = v.gente
	var estica := s.efe.x("bom" if bom else "mau")                  # quem escuta bem aproveita mais a ajuda, e sofre menos o resto
	if r.has("efeito"):
		if float(r.efeito.dura) <= 0.0:
			s.efe.poe(r.efeito.de)
		else:
			s.efe.por(s, id, r.efeito.de, float(r.efeito.dura) * estica, bom)
	if r.has("calma"):
		s.director.prox = maxf(s.director.prox, s.t + float(r.calma) * estica)
	if r.has("gratis"):
		s.de_graca += roundi(float(r.gratis) * estica)
	if r.has("ocupa"):
		s.bloqueio = maxf(s.bloqueio, float(r.ocupa) * estica)
	if r.get("cancela", false):
		s.avisa("fila_cancelada", {"foram": s.lavadores.cancela(s)})
	for q in r.get("repete", []):
		for i in maxi(1, roundi(int(q[2]) * estica)):
			s.guarita.marcados.append({"em": s.t + float(q[3]) + i * float(q[1]), "faz": q[0], "id": id})
	if not bom:                                                    # a casa inteira sente quem entrou: uma coisa atrás da outra, em cômodos diferentes
		var quando := s.t + 5.0
		for i in int(s.cfg.mudancas):
			s.guarita.marcados.append({"em": quando, "faz": "mudanca", "id": id, "i": i})
			quando += s.rnd.randf_range(4.0, 9.0)
	if ["efeito", "calma", "gratis", "ocupa", "cancela", "repete"].any(func(k): return r.has(k)) or r.get("avisa", false):
		s.avisa("efeito", {"id": id, "bom": bom, "dura": float(r.get("efeito", {}).get("dura", 0.0)) * estica})


## Espera a hora boa: com a luz caída, um roubo em curso ou alguém no portão, ninguém entenderia de onde veio.
static func pode(s: NightSim, q: Dictionary) -> bool:
	return s.t > float(q.em) + 60.0 or not s.evento_em_curso()


static func faz(s: NightSim, q: Dictionary) -> void:
	match q.faz:
		"dica":                                                       # o carteiro sabe em que casa há carta parada
			var c := Poderes.mais_velha(s)
			s.avisa("sopro", {"de": q.id, "comodo": c})
		"troca":                                                      # o menino brinca com o monitor
			s.roteiro._troca_sozinha(s)
		"fora":                                                       # o velho prega uma tábua em cima da lente
			var l := s.cameras.filter(func(c): return c != "guarita" and not s.fora_do_ar(c) and not s.vendo(c))
			if not l.is_empty():
				s.apaga_camera(l[s.rnd.randi_range(0, l.size() - 1)])
		"queda":
			if not s.guarita.queda and not s.efe.tem("sem_queda"):
				s.guarita.apaga(s)
		"porta", "corpo":                                              # alguma coisa a mais dentro da casa
			var tipo := "abertura" if q.faz == "porta" else "corpo"
			var l := s.director.candidatas(s, func(d): return d.tipo == tipo and not d.has("ferramenta") and not d.has("evidencia"))
			if not l.is_empty():
				var k: Dictionary = l[s.rnd.randi_range(0, l.size() - 1)]
				s.nasce(k.def, k.comodo)
		"mudanca":
			var l := s.director.candidatas(s, func(d): return not d.has("ferramenta") and not d.has("evidencia") and d.comodo != "*")
			var onde: Array = s.guarita.mexidos.get(q.id, [])
			var novos := l.filter(func(k): return not onde.has(k.comodo))      # espalhado: um cômodo de cada vez
			l = novos if not novos.is_empty() else l
			if not l.is_empty():
				var k: Dictionary = l[s.rnd.randi_range(0, l.size() - 1)]
				s.nasce(k.def, k.comodo)
				s.guarita.mexidos[q.id] = onde + [k.comodo]
				s.avisa("casa_mexe", {"i": int(q.get("i", 0)), "de": int(s.cfg.mudancas), "id": q.id})
		"telefone":
			if s.guarita.toque.is_empty():
				s.guarita.toque = {"ini": s.t, "vezes": 8, "falso": true}
				s.avisa("telefone", {"vezes": 8, "falso": true})
		"chama":                                                      # o outro você também chama a equipe, para onde não há nada
			var l := s.cameras.filter(func(c): return c != "guarita" and s.na_sala(c).is_empty() and s.impede(c) == "")
			if not l.is_empty():
				var c: String = l[s.rnd.randi_range(0, l.size() - 1)]
				var ch := s.lavadores.chama(s, c, Vector2(0.5, 0.5))
				ch.merge({"n": [], "ela": false, "visita": "", "viu": false, "gente": false, "porta": false, "equipe": false, "outro": true})
				s.avisa("chamado", {"comodo": c, "p": Vector2(0.5, 0.5), "outro": true})
