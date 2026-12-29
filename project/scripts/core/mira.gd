class_name Mira
extends RefCounted
## Reportar é apontar: um alfinete na imagem, com uma bolinha em volta. Aqui se sabe o que ele toca. Onde cada coisa aparece em
## cada câmera está em data/regioes.json, medido na própria arte (tools/regioes.py): uma grade de 32 × 18 quadradinhos por imagem.

const RAIO := 0.048                        # do alfinete, na largura da imagem
const COL := 32
const LIN := 18
const ASP := 9.0 / 16.0
static var _lidas := {}                    # a grade já lida: texto → [18 linhas de 32 bits]
static var _caixas := {}                   # e o retângulo de cada imagem, já medido


## Onde a imagem aparece naquela câmera, nesta noite: [x, y, grade, grade de quando ela já chegou perto da lente]. Vazio: vale a imagem inteira (luz do cômodo, som, a própria câmera).
static func onde(db: Dados, c: String, img: String, noite: int) -> Array:
	var d: Variant = db.regioes.get(c, {}).get(img)
	if not d is Dictionary:
		return []
	var v: Variant = d.get(str(noite), d.get("*", []))
	return v if v is Array else d.get(str(int(v)), [])


## O melhor lugar para pôr o alfinete nisto (as páginas da pasta Aparicoes, os testes e o robô usam).
static func centro(db: Dados, c: String, img: String, noite: int) -> Vector2:
	var r := onde(db, c, img, noite)
	return Vector2(0.5, 0.5) if r.is_empty() else Vector2(r[0], r[1])


## O mesmo, para uma aparição desta noite: quem anda pela casa muda de lugar, e a porta aberta ou a gaveta no chão também o denunciam.
static func alvo(s: NightSim, a: Dictionary) -> Vector2:
	if a.n != int(s.roteiro.band.get("n", 0)):
		return centro(s.db, a.comodo, a.id, s.noite)
	var p := Ladroes.alvo(s, a.comodo)
	if p.x >= 0.0:
		return p
	for x in Ladroes.bagunca(s, a.comodo) + Portas.nesta(s, a.comodo).filter(func(q): return int(q.get("n", 0)) == a.n):
		return centro(s.db, a.comodo, x.id, s.noite)
	return p


static func _linhas(t: String) -> Array:
	if not _lidas.has(t):
		var l := []
		for i in LIN:
			l.append(t.substr(i * 8, 8).hex_to_int())
		_lidas[t] = l
	return _lidas[t]


## O alfinete em p (0 a 1 na imagem) toca nisto? perto = ela percebeu você e já veio para a lente: ocupa outro lugar, e maior.
static func toca(db: Dados, c: String, img: String, noite: int, p: Vector2, perto := false, raio := RAIO) -> bool:
	var r := onde(db, c, img, noite)
	if r.is_empty():
		return true
	return _pega(_linhas(r[2]), p, raio) or (perto and r.size() > 3 and _pega(_linhas(r[3]), p, raio))      # quem já saiu do lugar vale nos dois: onde estava e onde está


## O retângulo que isto toma na imagem (x0, y0, x1, y1). A luz do cômodo e um som tomam a imagem inteira.
static func caixa(db: Dados, c: String, img: String, noite: int) -> Vector4:
	var k := "%s %s %d" % [c, img, noite]
	if _caixas.has(k):                                              # a câmera pergunta a cada quadro, enquanto alguém encara
		return _caixas[k]
	var r := onde(db, c, img, noite)
	if r.is_empty():
		return Vector4(0.0, 0.0, 1.0, 1.0)
	var v := Vector4(1.0, 1.0, 0.0, 0.0)
	var l := _linhas(r[2])
	for y in LIN:
		for x in COL:
			if l[y] >> (COL - 1 - x) & 1:
				v = Vector4(minf(v.x, float(x) / COL), minf(v.y, float(y) / LIN), maxf(v.z, (x + 1.0) / COL), maxf(v.w, (y + 1.0) / LIN))
	_caixas[k] = v
	return v


## O alfinete em p pega este retângulo da imagem [x0, y0, x1, y1]?
static func no_ret(p: Vector2, ret: Array, raio := RAIO) -> bool:
	return Vector2(maxf(maxf(ret[0] - p.x, p.x - ret[2]), 0.0), maxf(maxf(ret[1] - p.y, p.y - ret[3]), 0.0) * ASP).length() <= raio


## E a figura que a câmera fantasma desenha nesta ocorrência agora? Ela pode estar longe do que se mexe na imagem comum (a cadeira balança; quem balança está sentado nela).
static func _na_figura(s: NightSim, a: Dictionary, p: Vector2, raio: float) -> bool:
	if s.db.visuais.get(a.id, {}).get("fantasma", {}).is_empty() or not s.ferramentas.has("fant"):
		return false
	var e := {}
	CenaCam.quem_esta(e, s.db, a.id, s.noite, float(a.get("em", s.t)) - a.nasceu, int(a.passo), 1.0, 1.0)
	for f in e.get("fantasmas", []):
		if no_ret(p, Chega.paira(f.ret, f.dist, int(a.get("fase", 0)), s.encara.quanto(a), 0.0, int(a.get("sem", 0)))[0], raio):
			return true
	return false


static func _pega(l: Array, p: Vector2, raio: float) -> bool:
	var y0 := clampi(int((p.y - raio / ASP) * LIN), 0, LIN - 1)
	var y1 := clampi(int((p.y + raio / ASP) * LIN), 0, LIN - 1)
	for y in range(y0, y1 + 1):
		if l[y] == 0:
			continue
		var dy := maxf(0.0, absf((y + 0.5) / LIN - p.y) - 0.5 / LIN) * ASP      # até a beira do quadradinho, na medida da largura
		if dy > raio:
			continue
		var w := sqrt(raio * raio - dy * dy) + 0.5 / COL
		for x in range(maxi(0, int((p.x - w) * COL)), mini(COL - 1, int((p.x + w) * COL)) + 1):
			if l[y] >> (COL - 1 - x) & 1 and absf((x + 0.5) / COL - p.x) <= w:
				return true
	return false


## Que parte deste retângulo da imagem [x0, y0, x1, y1] ela toma (0 a 1). A imagem inteira (a luz do cômodo, um som) não toma nada.
static func toma(db: Dados, c: String, img: String, noite: int, ret: Array) -> float:
	var r := onde(db, c, img, noite)
	if r.is_empty():
		return 0.0
	var l := _linhas(r[2])
	var dentro := 0
	var tem := 0
	for y in range(clampi(int(ret[1] * LIN), 0, LIN - 1), clampi(ceili(ret[3] * LIN), 1, LIN)):
		for x in range(clampi(int(ret[0] * COL), 0, COL - 1), clampi(ceili(ret[2] * COL), 1, COL)):
			dentro += 1
			tem += l[y] >> (COL - 1 - x) & 1
	return float(tem) / maxi(1, dentro)


## Tudo o que o alfinete toca agora nesta câmera: {n: [números das aparições], ela, gente (ladrão), porta (só o lado de cá de uma porta mexida pelo vizinho),
## visita (quem tocou o interfone e não é gente), mora (quem é da casa e a câmera fantasma mostrou), caido (os Lavadores no chão)}.
static func em(s: NightSim, c: String, p: Vector2) -> Dictionary:
	var r := {"n": [], "ela": false, "gente": false, "porta": false, "visita": "", "mora": [], "caido": []}
	var raio := s.raio()
	for a in s.ativas:                                             # câmera sem imagem: o alfinete só pega ela mesma
		if a.id == NightSim.FORA and a.comodo == c:
			r.n.append(a.n)
			return r
	var ladrao := int(s.roteiro.band.get("n", 0))
	for a in s.ativas:
		if a.falsa or a.n == ladrao:                                 # quem anda pela casa não tem lugar fixo na imagem
			continue
		if a.comodo == c:
			if toca(s.db, c, a.id, s.noite, p, Encara.chegou(a), raio) or _na_figura(s, a, p, raio):
				if a.tipo == "invasor":
					r.gente = true
				else:
					r.n.append(a.n)
		else:
			var v := Portas.lado(a.def, c)
			if not v.is_empty() and toca(s.db, c, v[2], s.noite, p, false, raio):
				if a.tipo == "invasor":
					r.gente = true
				else:
					r.n.append(a.n)
					r.porta = true
	if ladrao > 0 and not r.gente:                                 # um deles, o que reviraram ou a porta que deixaram aberta
		r.gente = Ladroes.toca(s, c, p) or (Ladroes.bagunca(s, c) + Portas.nesta(s, c).filter(func(x): return int(x.get("n", 0)) == ladrao)).any(func(x): return toca(s.db, c, x.id, s.noite, p, false, raio))
	var v: String = s.guarita.visita.get("id", "")
	if c == "guarita" and v != "" and not s.db.visitantes[v].gente:
		var img: String = s.db.visitantes[v].get("cam0", "")          # quem não aparece na câmera não se aponta
		if img != "" and not onde(s.db, c, img, s.noite).is_empty() and toca(s.db, c, img, s.noite, p, false, raio):
			r.visita = v
	r.mora = Moradores.toca(s, c, p, raio)
	r.caido = s.lavadores.caidos.filter(func(q): return q.comodo == c and Lavadores.no_corpo(s, q, p, raio)).map(func(q): return q.n)
	if s.ela.visivel_em(s) == c:
		r.ela = toca(s.db, c, Ela.POSES[s.ela.pose] if c == "vo" else "ela_" + c, s.noite, p, Encara.chegou(s.encara.dela()), raio)
	return r
