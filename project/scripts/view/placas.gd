class_name Placas
extends RefCounted
## Lê o arquivo de imagens de um cômodo (.vg, feito por tools/empacota.py) e entrega texturas prontas para o shader.

const PASTA := "res://assets/placas/"
const LONGE := 16.0                        # metros que o tom mais claro vale na distância de quem está na cena, onde são vários (o mesmo de tools/empacota.py)
const FIXAS := ["base", "estado", "prof", "ganho"]               # a câmera precisa delas a noite inteira
static var _abertas := {}

var nome := ""
var cab := {}
var _arq := ""
var _ini := 0
var _tex := {}
var _uso := {}                                                   # imagem → quando alguém pediu por ela pela última vez
var _base := {}
var _ind := {}


static func abre(comodo: String) -> Placas:
	if _abertas.has(comodo):
		return _abertas[comodo]
	var p := Placas.new()
	if not p._le(comodo):
		return null
	_abertas[comodo] = p
	return p


static func existe(comodo: String) -> bool:
	return FileAccess.file_exists(PASTA + comodo + ".vg")


static func solta_tudo() -> void:
	for p in _abertas.values():
		p._tex.clear()
		p._uso.clear()
		p._base.clear()


## Tira da memória as imagens que ninguém pede há "parada" segundos: num celular, a noite inteira guardada pesa.
## "fica" são as que ainda vão ser usadas. Devolve o nome das que saíram.
static func solta_paradas(fica: Dictionary, parada := 20.0) -> Dictionary:
	var antes := Time.get_ticks_msec() - int(parada * 1000.0)
	var sairam := {}
	for p in _abertas.values():
		for i in p._tex.keys():
			var id: String = p.cab.imgs[i].id
			if FIXAS.has(id) or id.begins_with("ela_") or fica.has(id) or int(p._uso.get(i, 0)) > antes:
				continue
			p._tex.erase(i)
			p._uso.erase(i)
			sairam[p.nome + "/" + id] = true
	return sairam


## Quanto as imagens abertas ocupam agora, em MB.
static func peso() -> float:
	var n := 0
	for p in _abertas.values():
		for t in p._tex.values() + p._base.values().map(func(b): return b.tex):
			n += t.get_width() * t.get_height() * (2 if t.get_format() == Image.FORMAT_RG8 else 1)
	return n / 1048576.0


func _le(comodo: String) -> bool:
	nome = comodo
	_arq = PASTA + comodo + ".vg"
	var f := FileAccess.open(_arq, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "VG13":
		return false
	var n := f.get_32()
	cab = JSON.parse_string(f.get_buffer(n).get_string_from_utf8())
	_ini = 8 + n
	for i in cab.imgs.size():
		var m: Dictionary = cab.imgs[i]
		var k := "%s/%d" % [m.id, int(m.get("noite", 0))]
		if not _ind.has(k):
			_ind[k] = []
		_ind[k].append(i)
	return true


func _imagem(i: int) -> Image:
	var m: Dictionary = cab.imgs[i]
	var f := FileAccess.open(_arq, FileAccess.READ)
	f.seek(_ini + int(m.o))
	var img := Image.new()
	img.load_webp_from_buffer(f.get_buffer(int(m.t)))
	if m.has("al"):                                                 # com a silhueta de quem está na cena: ela vai no segundo canal
		img.convert(Image.FORMAT_LA8)
		return Image.create_from_data(img.get_width(), img.get_height(), false, Image.FORMAT_RG8, img.get_data())
	img.convert(Image.FORMAT_R8)                                   # um canal, no formato que toda placa de vídeo de celular aceita
	return img


static func _v4(a: Array) -> Vector4:
	return Vector4(a[0], a[1], a[2], a[3]) if a.size() == 4 else Vector4(a[0], a[0], a[0], a[0])


## Até onde ler dentro de cada quarto da imagem, para uma luz não vazar na vizinha.
static func _lim(t: Vector2) -> Vector4:
	# 3,5 pontos para dentro: a compressão mistura os dois primeiros com a luz vizinha, e a lente esticava esse fio na borda da câmera
	return Vector4(3.5 / t.x, 3.5 / t.y, 0.5 - 3.5 / t.x, 0.5 - 3.5 / t.y)


static func _ret(r: Array) -> Vector4:
	return Vector4(r[0] / 1280.0, r[1] / 720.0, r[2] / 1280.0, r[3] / 720.0)


## A imagem das 00:00 daquela noite: a primeira placa mais o que os dias de limpeza mudaram.
func base(noite: int) -> Dictionary:
	if _base.has(noite):
		return _base[noite]
	var i := -1
	for j in cab.imgs.size():
		if cab.imgs[j].id == "base":
			i = j
	var img := _imagem(i)
	for n in range(2, noite + 1):
		for j in _ind.get("estado/%d" % n, []):
			var r: Array = cab.imgs[j].r
			var p := _imagem(j)
			var w := int(r[2] - r[0])
			var h := int(r[3] - r[1])
			for q in 4:
				img.blit_rect(p, Rect2i((q % 2) * w, (q >> 1) * h, w, h), Vector2i(int(r[0]) + (q % 2) * 1280, int(r[1]) + (q >> 1) * 720))
	_base[noite] = {"tex": ImageTexture.create_from_image(img), "esc": _v4(cab.imgs[i].e), "lim": _lim(img.get_size())}
	return _base[noite]


func profundidade() -> Dictionary:
	for i in cab.imgs.size():
		if cab.imgs[i].id == "prof":
			return {"tex": _textura(i), "zmax": float(cab.imgs[i].e[0])}
	return {}


func ganho() -> ImageTexture:
	var l: Array = _ind.get("ganho/0", [])
	return null if l.is_empty() else _textura(l[0])


func _textura(i: int) -> ImageTexture:
	if not _tex.has(i):
		_tex[i] = ImageTexture.create_from_image(_quadro(i))
	_uso[i] = Time.get_ticks_msec()
	return _tex[i]


## Quadro de animação: ou está inteiro no arquivo, ou é um pedaço a colar em cima de outro quadro ("pai").
func _quadro(i: int) -> Image:
	var m: Dictionary = cab.imgs[i]
	if not m.has("pai"):
		return _imagem(i)
	var pai := int(m.pai)
	var img := (_tex[pai] as ImageTexture).get_image() if _tex.has(pai) and not m.has("al") else _imagem(pai)
	var p := _imagem(i)
	var rp: Array = cab.imgs[pai].r
	var w := p.get_width() / 2
	var h := p.get_height() / 2
	var lp := img.get_width() / 2
	var ap := img.get_height() / 2
	var x := roundi((m.r[0] - rp[0]) * lp / (rp[2] - rp[0]))
	var y := roundi((m.r[1] - rp[1]) * ap / (rp[3] - rp[1]))
	for q in 4:
		img.blit_rect(p, Rect2i((q % 2) * w, (q >> 1) * h, w, h), Vector2i(x + (q % 2) * lp, y + (q >> 1) * ap))
	return img


func _ret_de(i: int) -> Array:
	return cab.imgs[int(cab.imgs[i].pai)].r if cab.imgs[i].has("pai") else cab.imgs[i].r


## Os quadros de uma anomalia naquela noite (ou da noite em que a imagem é igual).
func _lista(id: String, noite: int) -> Array:
	var ig: Dictionary = cab.get("iguais", {}).get(id, {})
	if ig.has(str(noite)):
		noite = int(ig[str(noite)])
	var l: Array = _ind.get("%s/%d" % [id, noite], [])
	if l.is_empty():
		for n in [1, 2, 3]:
			if _ind.has("%s/%d" % [id, n]):
				return _ind["%s/%d" % [id, n]]
	return l


func tem(id: String, noite: int) -> bool:
	return not _lista(id, noite).is_empty()


func quadros(id: String, noite: int) -> Array:
	return _lista(id, noite).map(func(i): return float(cab.imgs[i].get("v", 0)))


func recorte(id: String, noite: int, q := 0) -> Dictionary:
	var l := _lista(id, noite)
	if l.is_empty():
		return {}
	var i: int = l[clampi(q, 0, l.size() - 1)]
	var t := _textura(i)
	return {"tex": t, "ret": _ret(_ret_de(i)), "esc": _v4(cab.imgs[i].e), "lim": _lim(t.get_size()), "gente": cab.imgs[i].get("g", {})}


## A ficha de quem está nesta imagem (cabeça, pescoço, olhos, pés). Vazia: não há recorte dela, e ninguém sai do lugar.
func gente(id: String, noite: int, q := 0) -> Dictionary:
	var l := _lista(id, noite)
	return {} if l.is_empty() else cab.imgs[l[clampi(q, 0, l.size() - 1)]].get("g", {})


## Tem corpo em algum quadro? Quem só atravessa o cômodo some entre uma passagem e outra; uma sombra ou um reflexo nunca têm.
func tem_corpo(id: String, noite: int) -> bool:
	return _lista(id, noite).any(func(i): return not cab.imgs[i].get("g", {}).is_empty())


## Esta imagem já está aberta? (as telinhas só mostram o que não custa nada)
func pronto(id: String, noite: int, q := 0) -> bool:
	var l := _lista(id, noite)
	return not l.is_empty() and _tex.has(l[clampi(q, 0, l.size() - 1)])


## Abre uma imagem da anomalia por chamada (uma por vez, para não travar um quadro); devolve false quando todas já estão prontas.
func aquece_uma(id: String, noite: int) -> bool:
	for i in _lista(id, noite):
		if not _tex.has(i):
			_textura(i)
			return true
	return false


## O que a câmera precisa para aparecer: placa da noite, ganho e profundidade.
func aquece_base(noite: int) -> void:
	base(noite)
	ganho()
	profundidade()


## Converte da convenção do Blender (Z para cima) para a do Godot (Y para cima).
static func gd(v: Array) -> Vector3:
	return Vector3(v[0], v[2], -v[1])


func camera_em(c: Camera3D) -> void:
	var r: Array = cab.cam.rot
	var col := func(k: int) -> Vector3: return gd([r[0][k], r[1][k], r[2][k]])
	c.transform = Transform3D(Basis(col.call(0), col.call(1), col.call(2)), gd(cab.cam.pos))
	c.keep_aspect = Camera3D.KEEP_WIDTH
	c.fov = rad_to_deg(2.0 * atan(float(cab.cam.sensor) / (2.0 * float(cab.cam.lente))))
	c.near = 0.05
	c.far = 80.0


## Onde um ponto do cômodo (metros, convenção do Blender) aparece na imagem, de 0 a 1.
## Distância da câmera até o plano do ponto (a mesma medida do mapa de profundidade).
func longe(v: Array) -> float:
	var r: Array = cab.cam.rot
	return -((v[0] - cab.cam.pos[0]) * r[0][2] + (v[1] - cab.cam.pos[1]) * r[1][2] + (v[2] - cab.cam.pos[2]) * r[2][2])


func na_tela(v: Array) -> Vector2:
	var r: Array = cab.cam.rot
	var d := Vector3(v[0] - cab.cam.pos[0], v[1] - cab.cam.pos[1], v[2] - cab.cam.pos[2])
	var x: float = d.x * r[0][0] + d.y * r[1][0] + d.z * r[2][0]
	var y: float = d.x * r[0][1] + d.y * r[1][1] + d.z * r[2][1]
	var z: float = -(d.x * r[0][2] + d.y * r[1][2] + d.z * r[2][2])
	var f := float(cab.cam.lente) / float(cab.cam.sensor)
	return Vector2(-1, -1) if z < 0.05 else Vector2(0.5 + f * x / z, 0.5 - f * y / z * 16.0 / 9.0)
