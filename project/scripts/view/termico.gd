class_name Termico
## A câmera térmica: o mapa de calor de cada cômodo (assets/termico, feito por tools/arte/termico.py) e quantos graus há no meio da imagem.

const FRIO := 4.0                          # o mapa vai de 4 a 40 graus; a régua da tela, de 8 a 36
const VAO := 36.0
const REGUA := Vector2(8.0, 36.0)
static var _im := {}
static var _tx := {}


static func textura(c: String) -> Texture2D:
	if not _tx.has(c):
		var p := "res://assets/termico/%s.webp" % c
		if ResourceLoader.exists(p):
			_tx[c] = load(p)
		else:
			var i := Image.create(2, 2, false, Image.FORMAT_RGB8)
			i.fill(Color(0.45, 0.0, 0.0))
			_tx[c] = ImageTexture.create_from_image(i)
	return _tx[c]


## A temperatura que a própria câmera mede e escreve na imagem depois que a térmica chega. Quem está morto esfria o cômodo; calor sem dono esquenta.
## Quem mora na casa não muda nada: é assim que se sabe quem é dela e quem não é. E o que a sua cabeça inventa também não.
const COMODO := {"guarita": 16.0, "frente": 15.0, "sala": 21.0, "cozinha": 21.0, "jardim": 14.0, "corredor": 19.0, "banheiro": 18.0, "davi": 20.0, "vo": 20.0, "porao": 13.0, "sotao": 16.0}
static var _de := {}                       # cam0 do visitante → é gente?


## −1 = gelado (não está vivo), 1 = quente (gente, ou o calor que alguém deixou), 0 = coisa.
static func vida(db: Dados, id: String) -> float:
	if id.begins_with("gua_visita_"):
		if _de.is_empty():
			for k in db.visitantes:
				if db.visitantes[k] is Dictionary and db.visitantes[k].has("gente"):
					_de[db.visitantes[k].get("cam0", "")] = 1.0 if db.visitantes[k].gente else -1.0
		return _de.get(id, 0.0)
	var d: Dictionary = db.por_id.get(id, {})
	var v: Dictionary = db.visuais.get(id, {})
	if v.get("tipo", "") == "calor" and id != "cor_frio" or d.get("tipo", "") == "invasor":
		return 1.0
	return -1.0 if id == "cor_frio" or v.has("fantasma") or not d.is_empty() and Encara.percebe(d) == 1 else 0.0


static func ambiente(s: NightSim, c: String) -> float:
	var gelo := 0.0
	var brasa := 0.0
	for a in s.ativas:
		if a.comodo == c and not a.falsa:
			var v := vida(s.db, a.id)
			var u := smoothstep(3.0, 26.0, s.t - float(a.nasceu))
			gelo = maxf(gelo, -v * u)
			brasa = maxf(brasa, v * u if a.def.get("ferramenta", "") == "term" else 0.0)
	if s.ela.visivel_em(s) == c:
		gelo = maxf(gelo, smoothstep(0.0, 18.0, s.t - float(s.ela.desde)) if c != "vo" else 0.85)
	if c == "guarita":                                              # quem está na porta, e quem vem pela rua
		var q: Dictionary = s.guarita.visita
		if not q.is_empty() and not s.db.visitantes.get(q.get("id", ""), {}).get("gente", true):
			gelo = maxf(gelo, smoothstep(1.0, 9.0, s.t - float(q.ini)))
		gelo = maxf(gelo, clampf((float(s.cerco.passo) - 2.0) / 4.0, 0.0, 1.0) * 0.9)
	return lerpf(float(COMODO.get(c, 20.0)) + 5.0 * brasa, 5.0 + float(hash(c) % 4), gelo)


## Os graus do cômodo num ponto da imagem (0 a 1), com a lâmpada acesa (1) ou apagada (0).
static func graus(c: String, p: Vector2, lamp: float) -> float:
	if not _im.has(c):
		var i: Image = textura(c).get_image()
		if i != null and i.is_compressed():
			i.decompress()
		_im[c] = i
	var im: Image = _im[c]
	if im == null:
		return 20.0
	var k := im.get_pixel(clampi(int(p.x * im.get_width()), 0, im.get_width() - 1), clampi(int(p.y * im.get_height()), 0, im.get_height() - 1))
	return FRIO + VAO * (k.r + k.g * lamp)


## O que a mira do meio marca agora: o cômodo, as manchas de calor e de frio, e quem estiver ali. e: o estado que CenaCam devolveu; m: a câmera na tela.
static func mira(c: String, m: MonitorCam, e: Dictionary, gelado: bool) -> float:
	var p := m.centro
	var g := graus(c, p, m.lampada)
	for q in m.calor_agora:
		var d := Vector2((p.x - q[0]) / maxf(q[2], 0.001), (p.y - q[1]) / maxf(q[3], 0.001))
		g = lerpf(g, 22.0 + 14.0 * float(q[4]), absf(q[4]) * exp(-d.length_squared() * 1.6))
	if gelado:
		return 3.6 + fposmod(g, 1.0)
	if m.placa != null:
		for a in e.get("atores", []):
			var pe := m.placa.na_tela([a.x, a.y, a.get("z", 0.0)])
			var alto := m.placa.na_tela([a.x, a.y, float(a.get("z", 0.0)) + 1.75])
			var h := pe.y - alto.y
			if pe.x > 0.0 and h > 0.01 and p.y > alto.y and p.y < pe.y and absf(p.x - lerpf(alto.x, pe.x, (p.y - alto.y) / h)) < h * 0.09:
				return 4.2 if float(e.get("fig_quente", 1.0)) < 0.0 else 33.6 - 3.0 * (p.y - alto.y) / h
	return g
