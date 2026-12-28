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
